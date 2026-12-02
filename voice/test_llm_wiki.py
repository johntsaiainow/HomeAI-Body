"""Wiki round trips without devices, production files, or an LLM."""
from datetime import datetime, timezone
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import llm_wiki
import model_router


class WikiTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / 'wiki'
        wiki_path = patch.object(llm_wiki, 'WIKI_DIR', self.root)
        wiki_path.start()
        self.addCleanup(wiki_path.stop)
        self.when = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)

    def test_source_layout_and_exact_markdown_round_trip(self):
        text = '明天買杯子\n```\n# [reference](https://example.org)'
        llm_wiki.record('heard', text, self.when)
        llm_wiki.record('seen', '攝影機偵測到杯子。', self.when)
        page, = (self.root / 'heard' / '2026-12-01').glob('*.md')
        self.assertIn('2026-12-01T09:00:00+00:00', page.read_text())
        self.assertTrue((self.root / 'README.md').is_file())
        self.assertEqual(llm_wiki.recall('heard', '杯子'), [('heard', self.when, text)])
        self.assertIn('攝影機偵測到杯子', llm_wiki.reply('回顧看到的事杯子'))
        self.assertNotIn('明天買杯子', llm_wiki.reply('回顧看到的事杯子'))

    def test_recall_is_not_saved_and_summary_can_fall_back(self):
        llm_wiki.record_speech('回顧記憶')
        self.assertFalse(self.root.exists())
        llm_wiki.record_speech('先喝水')
        self.assertIn('先喝水', llm_wiki.reply('回顧記憶'))
        summarize = Mock(return_value='你提到要先喝水。')
        self.assertEqual(llm_wiki.reply('整理記憶', summarize=summarize), summarize.return_value)
        summarize.return_value = None
        self.assertIn('先喝水', llm_wiki.reply('整理記憶', summarize=summarize))

    def test_create_read_and_update_topic_page_with_sources(self):
        llm_wiki.record('heard', '明天買杯子', self.when)
        llm_wiki.record('seen', '攝影機偵測到杯子', self.when)
        summarize = Mock(return_value='你明天要買杯子。攝影機也曾偵測到杯子。')
        self.assertIn('已儲存', llm_wiki.reply('建立主題頁杯子', summarize=summarize))
        self.assertEqual(summarize.call_args.kwargs['topic'], '杯子')
        page = self.root / 'pages' / '杯子.md'
        self.assertIn('](../heard/', page.read_text())
        self.assertIn('](../seen/', page.read_text())
        self.assertIn('明天要買杯子', llm_wiki.reply('讀取主題頁 杯子.md'))
        self.assertIn('已存在', llm_wiki.reply('建立主題頁杯子'))
        self.assertIn('來源摘錄', llm_wiki.reply('更新主題頁杯子'))
        self.assertIn('明天買杯子', llm_wiki.reply('讀取主題頁杯子'))

    def test_reads_manual_markdown_without_overwriting_it(self):
        pages = self.root / 'pages'
        pages.mkdir(parents=True)
        manual = pages / '手寫.md'
        manual.write_text('# 手寫筆記\n\n這是手動放進去的 Markdown。', encoding='utf-8')
        self.assertIn('手動放進去', llm_wiki.reply('讀取主題頁手寫'))
        self.assertIn('手動建立', llm_wiki.reply('更新主題頁手寫'))
        self.assertIn('主題頁名稱', llm_wiki.reply('讀取主題頁 ../outside'))
        self.assertIn('手寫筆記', manual.read_text(encoding='utf-8'))

    def test_summary_requires_local_provider_and_disables_tools(self):
        with patch.object(model_router, 'current', return_value=('online', 'remote', 'model')):
            with self.assertRaises(ValueError):
                model_router.pi_command('private data', local_text_only=True)
        with patch.object(model_router, 'current', return_value=('local', 'neris-a', 'model')):
            command = model_router.pi_command('private data', local_text_only=True)
        self.assertIn('--no-tools', command)
        self.assertIn('--no-mcp', command)


if __name__ == '__main__':
    unittest.main()
