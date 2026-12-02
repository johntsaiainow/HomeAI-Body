"""Resolve and render structured citations to the local Pi Wiki."""
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote

WIKI_PAGES = Path(__file__).resolve().parents[1] / 'private/pi-wiki-vault/.llm-wiki/wiki'
PREFIX = 'neris-wiki:'


def wiki_path(value):
    if not isinstance(value, str) or '\\' in value or len(value) > 400:
        return None
    relative = PurePosixPath(value)
    if relative.is_absolute() or '..' in relative.parts or relative.suffix != '.md':
        return None
    root = WIKI_PAGES.resolve()
    try:
        path = (root / relative).resolve()
        return path if path.is_relative_to(root) and path.is_file() else None
    except (OSError, RuntimeError, ValueError):
        return None


def normalize_sources(value):
    if not isinstance(value, list):
        return []
    return [
        {'title': item['title'].strip()[:160], 'path': item['path']}
        for item in value[:5]
        if isinstance(item, dict) and isinstance(item.get('title'), str)
        and item['title'].strip() and wiki_path(item.get('path'))
    ]


def link_path(url):
    return wiki_path(unquote(url.removeprefix(PREFIX))) if url.startswith(PREFIX) else None


def message_html(label, text, sources=None):
    body = escape(f'{label}：{text}').replace('\n', '<br>')
    links = [f'<a href="{PREFIX}{quote(item["path"])}">{escape(item["title"])}</a>'
             for item in normalize_sources(sources)]
    return body + ('<br>' + ' · '.join(links) if links else '') + '<br>'
