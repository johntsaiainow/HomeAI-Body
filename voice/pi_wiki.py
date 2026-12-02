"""Feed Neris-A Markdown records into the installed Pi Wiki MCP server."""
import fcntl
import json
import os
import re
from pathlib import Path
from selectors import DefaultSelector, EVENT_READ
import subprocess
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

from llm_wiki import ROOT, WIKI_DIR, write_page

PRIVATE = ROOT / 'private'
SERVER = PRIVATE / 'pi-llm-wiki/node_modules/@zosmaai/pi-llm-wiki/dist/mcp/index.js'
VAULT = PRIVATE / 'pi-wiki-vault'
PACKAGE_DATA = '.llm-wiki'


class WikiError(RuntimeError):
    pass


class WikiServer:
    def __init__(self, vault):
        self.vault = vault
        self.sequence = 0
        self.buffer = bytearray()

    def __enter__(self):
        self.process = subprocess.Popen(
            ['node', str(SERVER)], cwd=self.vault,
            env={**os.environ, 'WIKI_ROOT': str(self.vault), 'HOME': str(self.vault),
                 'PI_CODING_AGENT_DIR': str(self.vault / 'mcp-agent')},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
        self.selector = DefaultSelector()
        self.selector.register(self.process.stdout, EVENT_READ)
        try:
            self.request('initialize', {
                'protocolVersion': '2025-06-18', 'capabilities': {},
                'clientInfo': {'name': 'neris-a-wiki', 'version': '1'},
            })
            self.send({'method': 'notifications/initialized'})
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_):
        self.selector.close()
        self.process.stdin.close()
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        self.process.stdout.close()

    def send(self, message):
        payload = json.dumps({'jsonrpc': '2.0', **message}, ensure_ascii=False)
        self.process.stdin.write((payload + '\n').encode())
        self.process.stdin.flush()

    def request(self, method, params, timeout=20):
        self.sequence += 1
        self.send({'id': self.sequence, 'method': method, 'params': params})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if b'\n' not in self.buffer:
                if not self.selector.select(max(0, deadline - time.monotonic())):
                    break
                chunk = os.read(self.process.stdout.fileno(), 65536)
                if not chunk:
                    raise WikiError('Pi Wiki server closed the connection')
                self.buffer.extend(chunk)
                continue
            line, _, self.buffer = self.buffer.partition(b'\n')
            response = json.loads(line)
            if response.get('id') == self.sequence:
                if 'error' in response:
                    raise WikiError('Pi Wiki server rejected the request')
                return response['result']
        raise WikiError('Pi Wiki server timed out')

    def tool(self, name, arguments):
        result = self.request(
            'tools/call', {'name': name, 'arguments': arguments},
            timeout=120 if name == 'wiki_ingest' else 20,
        )
        if result.get('isError'):
            raise WikiError(f'{name} failed')
        return '\n'.join(item['text'] for item in result.get('content', [])
                         if item.get('type') == 'text')


def source_files(vault):
    """Yield stable ledger keys and source paths from the approved folders."""
    inbox = vault / 'inbox'
    folders = [
        (WIKI_DIR, 'heard/????-??-??/*.md'),
        (WIKI_DIR, 'seen/????-??-??/*.md'),
        (vault, 'inbox/*.md'),
    ]
    for root, pattern in folders:
        if root == vault and inbox.is_symlink():
            continue
        for path in sorted(root.glob(pattern)):
            if path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root.resolve()):
                yield path.relative_to(root).as_posix(), path


def already_imported(vault, candidates):
    pending = {str(path.resolve()): key for key, path in candidates}
    recovered = {}
    for manifest in (vault / PACKAGE_DATA / 'raw' / 'sources').glob('SRC-*/manifest.json'):
        try:
            data = json.loads(manifest.read_text())
        except (OSError, ValueError):
            continue
        key = pending.get(data.get('file_path'))
        if key and (manifest.parent / 'extracted.md').is_file():
            recovered[key] = manifest.parent.name
    return recovered


def sync(*, vault=VAULT, ingest=False, limit=50):
    """Capture unseen Markdown files. Only an explicit request invokes synthesis."""
    if not SERVER.is_file():
        raise WikiError('Pi Wiki package is unavailable')
    vault.mkdir(parents=True, exist_ok=True, mode=0o700)
    (vault / 'inbox').mkdir(exist_ok=True, mode=0o700)
    with (vault / 'neris-sync.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ledger = vault / 'neris-imported.json'
        captured = json.loads(ledger.read_text()) if ledger.exists() else {}
        pending = [(key, path) for key, path in source_files(vault) if key not in captured]
        if pending:
            recovered = already_imported(vault, pending)
            if recovered:
                captured.update(recovered)
                write_page(ledger, json.dumps(captured, ensure_ascii=False, indent=2) + '\n')
                pending = [(key, path) for key, path in pending if key not in recovered]
        selected = pending[:limit]
        initialized = (vault / PACKAGE_DATA / 'config.json').is_file()
        if initialized and not selected and not ingest:
            return 0, len(pending), ''
        with WikiServer(vault) as server:
            if not initialized:
                server.tool('wiki_bootstrap', {'topic': 'Neris-A 的語音與攝影機紀錄'})
                if not (vault / PACKAGE_DATA / 'config.json').is_file():
                    raise WikiError('Pi Wiki did not initialize the dedicated vault')
            for key, path in selected:
                result = server.tool('wiki_capture_source', {'file_path': str(path.resolve())})
                source_id = result.removeprefix('Source captured: ').strip()
                if not re.fullmatch(r'SRC-[0-9-]+', source_id):
                    raise WikiError('Unexpected source receipt')
                captured[key] = source_id
                write_page(ledger, json.dumps(captured, ensure_ascii=False, indent=2) + '\n')
            report = server.tool('wiki_ingest', {'batch_size': 1}) if ingest else ''
        return len(selected), len(pending) - len(selected), report


SYNC = ('同步知識庫', 'sync wiki')
INGEST = ('整理知識庫', 'ingest wiki')
QUERY = re.compile(r'^(?:查詢知識庫[\s：:]*|search wiki[\s：:]+)(.*)$', re.IGNORECASE)


def command(text):
    text = text.strip().rstrip('。！？?!').casefold()
    if text in SYNC:
        return 'sync', ''
    if text in INGEST:
        return 'ingest', ''
    match = QUERY.fullmatch(text)
    return ('query', match[1].strip()) if match else None


def local_model_ready():
    try:
        with build_opener(ProxyHandler({})).open('http://127.0.0.1:1234/v1/models', timeout=3):
            return True
    except (OSError, URLError):
        return False


def reply(text, english=False):
    match = command(text)
    if not match:
        return None
    action, query = match
    try:
        ingest = action == 'ingest' and local_model_ready()
        imported, pending, report = sync(ingest=ingest)
        if action == 'query':
            if not query:
                return 'Give me a search term.' if english else '請說要查詢的關鍵字。'
            with WikiServer(VAULT) as server:
                response = server.tool('wiki_recall', {'query': query, 'max_results': 3})
            items, _ = json.JSONDecoder().raw_decode(response.lstrip())
            hits = [f"{item.get('title', '')}\n{item.get('preview', '')[:400]}"
                    for item in items if item.get('preview')]
            return '\n\n'.join(hits) if hits else ('No matching Wiki pages.' if english else '找不到符合的知識庫頁面。')
        status = (f'Imported {imported} records. {pending} still need capture.' if english
                  else f'已匯入 {imported} 筆紀錄，還有 {pending} 筆待匯入。')
        if action == 'ingest':
            if not ingest:
                status += (' Local LM Studio is offline.' if english else ' 在地模型目前離線，保留來源等候整理。')
            elif report:
                status += '\n' + report[:1200]
        return status
    except (OSError, ValueError, WikiError) as error:
        print(f'Pi Wiki request failed: {type(error).__name__}', flush=True)
        return 'Pi Wiki is unavailable.' if english else '目前無法使用 Pi 知識庫。'


def background_sync(interval=60):
    """Pick up microphone and camera records without blocking capture."""
    while SERVER.is_file():
        try:
            sync()
        except (OSError, ValueError, WikiError) as error:
            print(f'Pi Wiki sync failed: {type(error).__name__}', flush=True)
        time.sleep(interval)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ingest', action='store_true')
    args = parser.parse_args()
    imported, pending, report = sync(ingest=args.ingest)
    print(f'Imported {imported}; pending {pending}')
    if report:
        print(report)
