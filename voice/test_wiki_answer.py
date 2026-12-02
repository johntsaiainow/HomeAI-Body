"""Wiki QA uses only supported passages and emits validated local citations."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'body'))
import wiki_answer
import wiki_links


class AnswerTests(unittest.TestCase):
    def test_cross_language_answer_routes_only_verified_links(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            wiki = root / '.llm-wiki'
            pages = wiki / 'wiki'
            path = pages / 'entities' / 'last-supper.md'
            path.parent.mkdir(parents=True)
            path.write_text('The perspective lines converge near the center.', encoding='utf-8')
            (wiki / 'config.json').touch()
            server_file = root / 'server.js'
            server_file.touch()
            rows = [
                {'score': 40, 'title': 'Last Supper', 'path': str(path)},
                {'score': 40, 'title': 'Outside', 'path': '/tmp/elsewhere.md'},
            ]
            local = Mock(side_effect=['{"keywords":"Leonardo Last Supper perspective"}',
                                      '{"answer":"透視線在中央會合。","citations":[1,2,1]}'])
            with patch.object(wiki_answer, 'SERVER', server_file),                  patch.object(wiki_answer, 'VAULT', root),                  patch.object(wiki_answer, 'WIKI_PAGES', pages),                  patch.object(wiki_links, 'WIKI_PAGES', pages),                  patch.object(wiki_answer, 'WikiServer') as server:
                server.return_value.__enter__.return_value.tool.side_effect = ['[]', json.dumps(rows)]
                result = wiki_answer.answer('最後的晚餐怎麼用透視？', '請用中文。', local)
                self.assertEqual(result.text, '透視線在中央會合。')
                self.assertEqual(result.sources, [{'title': 'Last Supper', 'path': 'entities/last-supper.md'}])
                html = wiki_links.message_html('Neris-A', '<script>', result.sources)
                self.assertIn('&lt;script&gt;', html)
                self.assertIn('href="neris-wiki:entities/last-supper.md"', html)
                self.assertEqual(wiki_links.link_path('neris-wiki:entities/last-supper.md'), path)
                self.assertIsNone(wiki_links.link_path('neris-wiki:../config.md'))
                self.assertIsNone(wiki_links.link_path('https://example.org/file.md'))
                self.assertNotIn('/tmp/elsewhere.md', local.call_args.args[0])

    def test_search_follows_link_to_source_text(self):
        with TemporaryDirectory() as directory:
            pages = Path(directory)
            source = pages / 'sources/SRC-2026-12-01-001.md'
            source.parent.mkdir()
            source.write_text('# Last Supper\n\nThe perspective directs attention to Christ.')
            entity = pages / 'last-supper.md'
            entity.write_text('---\nsources:\n  - resource: /sources/SRC-2026-12-01-001.md\n---\n# Last Supper')
            server = Mock()
            server.tool.return_value = json.dumps([{'score': 40, 'title': 'Last Supper', 'path': str(entity)}])
            with patch.object(wiki_answer, 'WIKI_PAGES', pages), patch.object(wiki_links, 'WIKI_PAGES', pages):
                results = wiki_answer.evidence(server, 'Last Supper perspective')
            self.assertEqual(results[0]['path'], 'sources/SRC-2026-12-01-001.md')
            self.assertIn('directs attention to Christ', results[0]['text'])

    def test_local_completion_sends_schema_only_to_local_model(self):
        import llm_service
        import model_router
        fields = {'answer': {'type': 'string'}}
        with patch.object(llm_service, 'config', return_value={'port': 1234}), \
             patch.object(model_router, 'current', return_value=('local', 'neris-a', 'model')) as selection, \
             patch.object(wiki_answer.http.client, 'HTTPConnection') as connect:
            connection = connect.return_value
            response = connection.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"choices":[{"message":{"content":"{}"}}]}'
            self.assertEqual(wiki_answer.local_completion('fixture', fields), '{}')
            connect.assert_called_once_with('127.0.0.1', 1234, timeout=55)
            sent = json.loads(connection.request.call_args.args[2])
            self.assertEqual(sent['response_format']['json_schema']['schema']['properties'], fields)
            selection.return_value = ('online', 'remote', 'model')
            connect.reset_mock()
            self.assertIsNone(wiki_answer.local_completion('private fixture', fields))
            connect.assert_not_called()

    def test_unavailable_package_leaves_normal_reply_available(self):
        with TemporaryDirectory() as directory,              patch.object(wiki_answer, 'SERVER', Path(directory) / 'missing.js'):
            local = Mock()
            self.assertIsNone(wiki_answer.answer('hello', '', local))
            local.assert_not_called()


if __name__ == '__main__':
    unittest.main()
