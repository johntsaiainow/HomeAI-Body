"""Manual inbox import and deduplication without a live model."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pi_wiki


class InboxTests(unittest.TestCase):
    def test_inbox_imports_markdown_and_recovers_existing_captures(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            vault = root / 'vault'
            inbox = vault / 'inbox'
            inbox.mkdir(parents=True)
            old = inbox / 'already captured.md'
            old.write_text('# Existing', encoding='utf-8')
            new = inbox / 'new note.md'
            new.write_text('# New', encoding='utf-8')
            (inbox / 'skip.txt').write_text('Unrelated', encoding='utf-8')
            data = vault / '.llm-wiki'
            packet = data / 'raw/sources/SRC-2026-12-01-001'
            packet.mkdir(parents=True)
            (data / 'config.json').touch()
            (packet / 'manifest.json').write_text(json.dumps({'file_path': str(old)}))
            (packet / 'extracted.md').touch()

            with patch.object(pi_wiki, 'SERVER', new),                  patch.object(pi_wiki, 'WIKI_DIR', root / 'records'),                  patch.object(pi_wiki, 'WikiServer') as server:
                tool = server.return_value.__enter__.return_value.tool
                tool.return_value = 'Source captured: SRC-2026-12-01-002'
                self.assertEqual(pi_wiki.sync(vault=vault), (1, 0, ''))
                self.assertEqual(pi_wiki.sync(vault=vault), (0, 0, ''))
                tool.assert_called_once_with('wiki_capture_source', {'file_path': str(new)})
            self.assertEqual(json.loads((vault / 'neris-imported.json').read_text()), {
                'inbox/already captured.md': 'SRC-2026-12-01-001',
                'inbox/new note.md': 'SRC-2026-12-01-002',
            })


if __name__ == '__main__':
    unittest.main()
