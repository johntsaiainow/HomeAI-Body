"""Archive, retrieve, and organize Neris-A memories as local Markdown."""
from datetime import datetime
from html import escape, unescape
import os
from pathlib import Path
import re
import tempfile
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
WIKI_DIR = Path(os.environ.get('HOMEAI_WIKI_DIR', str(ROOT / 'memory' / 'llm-wiki'))).expanduser()
SOURCES = {
    'heard': ('聽到的話', 'Speech'),
    'seen': ('攝影機觀察', 'Camera observations'),
}
OBJECT_NAMES = {
    'person': '人', 'chair': '椅子',
    'bottle': '瓶子', 'cup': '杯子',
    'laptop': '筆記型電腦', 'tv': '螢幕',
    'cell phone': '手機', 'keyboard': '鍵盤',
    'mouse': '滑鼠', 'book': '書',
    'cat': '貓', 'dog': '狗',
    'dining table': '桌子'
}

INDEX = """# Neris-A LLM-Wiki

- [聽到的話](heard/)
- [攝影機觀察](seen/)
- [主題頁](pages/)

來源紀錄以本機日期分組。主題頁包含整理內容及來源連結。
"""


def write_page(destination, content, *, create_only=False):
    with tempfile.NamedTemporaryFile(
        mode='w', encoding='utf-8', dir=destination.parent, delete=False
    ) as stream:
        temporary = stream.name
        try:
            stream.write(content)
            stream.close()
            if create_only:
                os.link(temporary, destination)
            else:
                os.replace(temporary, destination)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)


def ensure_index():
    index = WIKI_DIR / 'README.md'
    try:
        existing = index.read_bytes()
    except FileNotFoundError:
        write_page(index, INDEX)
    else:
        original = """# Neris-A LLM-Wiki

- [聽到的話](heard/)
- [攝影機觀察](seen/)

各目錄下以本機日期分組，每份 Markdown 保存一筆帶時間的來源紀錄。
"""
        if existing == original.encode('utf-8'):
            write_page(index, INDEX)


def record(source, text, when=None):
    """A Wiki write failure must leave voice and camera processing available."""
    when = when or datetime.now().astimezone()
    timestamp = when.isoformat(timespec='seconds')
    folder = WIKI_DIR / source / timestamp[:10]
    try:
        WIKI_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        for category in (*SOURCES, 'pages'):
            (WIKI_DIR / category).mkdir(exist_ok=True, mode=0o700)
        ensure_index()
        folder.mkdir(exist_ok=True, mode=0o700)
        filename = f'{when:%H%M%S}-{when.microsecond:06d}-{uuid4().hex}.md'
        text = text.strip()
        fence = '`' * max(3, 1 + max(map(len, re.findall(r'`+', text)), default=0))
        page = f'# {SOURCES[source][0]}\n\n時間：{timestamp}\n\n{fence}text\n{text}\n{fence}\n'
        write_page(folder / filename, page)
    except OSError as error:
        print(f'LLM-Wiki write failed: {error}', flush=True)


def matching_records(source=None, keyword='', limit=5):
    """Return matching source excerpts ordered by recorded time."""
    folders = (source,) if source else SOURCES
    pages = (
        page for category in folders
        for page in (WIKI_DIR / category).glob('????-??-??/*.md')
    )
    matches = []
    for page in sorted(pages, key=lambda p: (p.parent.name, p.name), reverse=True):
        try:
            _, metadata, excerpt = page.read_text(encoding='utf-8').strip().split('\n\n', 2)
            stamp = datetime.fromisoformat(metadata.removeprefix('時間：'))
            opening, *body, closing = excerpt.splitlines()
            if opening != closing + 'text' or not re.fullmatch(r'`{3,}', closing):
                continue
            text = '\n'.join(body)
        except (OSError, ValueError):
            continue
        if text and keyword.casefold() in text.casefold():
            matches.append((page.parent.parent.name, stamp, text, page))
            if len(matches) == limit:
                break
    return matches


def recall(source=None, keyword='', limit=5):
    return [item[:3] for item in matching_records(source, keyword, limit)]


PAGE_ACTIONS = {
    '建立主題頁': 'create', '更新主題頁': 'update', '讀取主題頁': 'read',
    'create wiki page': 'create', 'update wiki page': 'update', 'read wiki page': 'read',
}
PAGE_COMMAND = re.compile(
    r'^(建立主題頁|更新主題頁|讀取主題頁)[\s：:]*(.*)$'
    r'|^(create wiki page|update wiki page|read wiki page)(?:[\s：:]+(.+))?$',
    re.IGNORECASE,
)
PAGE_MARKER = '<!-- neris-wiki-topic -->'
PAGE_BODY = '\n## 內容\n\n'
PAGE_SOURCES = '\n## 來源\n\n'


def page_reply(match, english, summarize):
    zh_phrase, zh_title, en_phrase, en_title = match.groups()
    title = (zh_title or en_title or '').strip().removesuffix('.md')
    if not re.fullmatch(r'[\w -]{1,64}', title) or not title.strip(' -_'):
        return ('Give me a page title using letters, numbers, spaces, hyphens or underscores.'
                if english else '請提供主題頁名稱，可用文字、數字、空格、連字號或底線。')
    path = WIKI_DIR / 'pages' / (title + '.md')
    action = PAGE_ACTIONS[(zh_phrase or en_phrase).casefold()]
    try:
        if path.is_symlink():
            return 'Choose a Markdown file in the Wiki pages folder.' if english else '請選擇 Wiki 主題資料夾內的 Markdown 檔案。'
        if action == 'read':
            with path.open(encoding='utf-8') as stream:
                text = stream.read(12_000)
            if PAGE_MARKER in text and PAGE_BODY in text:
                text = unescape(text.split(PAGE_BODY, 1)[1].split(PAGE_SOURCES, 1)[0])
                text = text.replace('\\[', '[').replace('\\]', ']')
            text = text.strip()
            return f'{title}\n\n{text[:2000]}' + ('…' if len(text) > 2000 else '')

        if action == 'create' and path.exists():
            return ('This page already exists. Say “update wiki page” and the title.'
                    if english else '主題頁已存在。請說「更新主題頁」加上主題名稱。')
        if action == 'update':
            with path.open(encoding='utf-8') as stream:
                if stream.readline().strip() != PAGE_MARKER:
                    return ('This page was written manually.' if english else '這個主題頁是手動建立的，請直接編輯檔案。')

        records = matching_records(keyword=title)
        if not records:
            return ('I found no source records for this topic.' if english else '找不到這個主題的來源紀錄。')

        lines = [event_line(source, stamp, text, english) for source, stamp, text, _ in reversed(records)]
        summary = summarize(lines, topic=title) if summarize else None
        body = (summary or '\n\n'.join(lines)).strip()[:4000]
        body = escape(body).replace('[', r'\[').replace(']', r'\]')
        links = [
            f'- [{stamp:%Y-%m-%d %H:%M} {SOURCES[source][english]}](../{page.relative_to(WIKI_DIR).as_posix()})'
            for source, stamp, _, page in reversed(records)
        ]
        content = f'{PAGE_MARKER}\n# {title}\n{PAGE_BODY}{body}\n{PAGE_SOURCES}' + '\n'.join(links) + '\n'
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        ensure_index()
        write_page(path, content, create_only=action == 'create')
        message = f'Saved Wiki page {title}.' if english else f'已儲存主題頁「{title}」。'
        if not summary:
            message += ' I used source excerpts.' if english else '這一版使用來源摘錄。'
        return message
    except FileExistsError:
        return 'This page already exists.' if english else '主題頁已存在。'
    except FileNotFoundError:
        return 'I could not find that Wiki page.' if english else '找不到這個主題頁。'
    except (OSError, UnicodeError):
        return 'I could not read or save the Wiki page.' if english else '目前無法讀取或儲存主題頁。'


COMMAND = re.compile(
    r'^(?:(回顧記憶|回顧聽到的話|回顧看到的事|整理記憶)[\s：:]*(.*)'
    r'|(recall memory|recall speech|recall observations|summarize memory)(?:[\s：:]+(.+))?)$', re.IGNORECASE
)


def match_command(command):
    return COMMAND.fullmatch(command)


def record_speech(text):
    command = text.strip().rstrip('。！？?!')
    if not (match_command(command) or PAGE_COMMAND.fullmatch(command)):
        record('heard', text)


def event_line(category, stamp, text, english):
    excerpt = ' '.join(text.split())
    if len(excerpt) > 280:
        excerpt = excerpt[:280] + '…'
    label = SOURCES[category][english]
    date = stamp.strftime('%Y-%m-%d %H:%M') if english else f'{stamp.month}月{stamp.day}日 {stamp:%H:%M}'
    return f'{date}，{label}：「{excerpt}」' if not english else f'{date}, {label}: “{excerpt}”'


def reply(command, english=False, summarize=None):
    command = command.strip().rstrip('。！？?!')
    page = PAGE_COMMAND.fullmatch(command)
    if page:
        return page_reply(page, english, summarize)
    match = match_command(command)
    if not match:
        return None
    zh_phrase, zh_keyword, en_phrase, en_keyword = match.groups()
    phrase = zh_phrase or en_phrase
    keyword = (zh_keyword or en_keyword or '').strip()
    source = {
        '回顧聽到的話': 'heard', 'recall speech': 'heard',
        '回顧看到的事': 'seen', 'recall observations': 'seen',
    }.get(phrase.casefold())
    try:
        events = recall(source, keyword)
    except OSError:
        return 'I could not read the Wiki.' if english else '目前無法讀取 Wiki。'
    if not events:
        return 'I found no matching Wiki records.' if english else 'Wiki 裡沒有符合的紀錄。'

    lines = [event_line(category, stamp, text, english) for category, stamp, text in reversed(events)]
    if phrase.casefold() in ('整理記憶', 'summarize memory') and summarize:
        summary = summarize(lines)
        if summary:
            return summary
        intro = ('The local summary is unavailable. Here are the matching records.'
                 if english else '目前無法使用在地模型摘要。以下是符合的紀錄。')
        return '\n'.join([intro, *lines])

    intro = 'Here are the latest matching records.' if english else '這是最近符合的紀錄。'
    return '\n'.join([intro, *lines])
