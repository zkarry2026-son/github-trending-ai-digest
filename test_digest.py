"""Offline checks. Run with python3 -m unittest."""
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import digest as d


class DigestTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        (root / 'template.html').write_bytes((d.ROOT / 'template.html').read_bytes())
        overrides = patch.multiple(d, ROOT=root, CACHE=root / '.sources')
        overrides.start()
        self.addCleanup(overrides.stop)
        self.repo = 'demo/tool'
        self.note = dict.fromkeys(d.FIELDS, '示例')
        self.data = {
            key: {'time': '2026-01-02 09:00', 'rows': [
                dict(repo=self.repo, stars=10, gain=1, lang='Python', created='2026-01-01')
            ]} for key in d.PERIODS
        }

    def test_trending(self):
        page = '<article><a href="/demo/tool/stargazers"><svg></svg>2,345</a> 1 star today</article>'
        self.assertEqual(d.parse(page, 'daily')[0]['stars'], 2345)
        self.assertEqual(d.parse(page.replace('today', 'this week'), 'weekly')[0]['gain'], 1)
        with self.assertRaises(ValueError):
            d.parse('unavailable', 'weekly')

    def test_new_year(self):
        self.assertIn('2027-01-01..2027-01-02', d.annual_url('2027-01-02'))
        self.assertEqual(d.annual(dict(incomplete_results=False, items=[])), [])
        with self.assertRaises(ValueError):
            d.annual(dict(incomplete_results=True, items=[]))

    def test_agent_and_archive(self):
        d.write(d.source_path(self.repo), 'test readme')
        pending = d.prepare(self.data)
        self.assertEqual(pending, [self.repo])
        # Simulate a local stdin/stdout model without network access.
        command = [sys.executable, '-X', 'utf8', '-c',
                   'import sys; assert "test readme" in sys.stdin.read(); print(' +
                   repr(json.dumps(self.note)) + ')']
        d.run_agent(command, pending)
        d.build(d.CACHE)
        self.assertEqual((d.ROOT/'archive/2026-01-02.html').read_bytes(),
                         (d.ROOT/'index.html').read_bytes())
        self.assertEqual(d.prepare(self.data), [])
        d.write(d.source_path(self.repo), 'updated')
        self.assertEqual(d.prepare(self.data), [self.repo])

    def test_bad_notes_keep_previous_html(self):
        d.write(d.ROOT/'index.html', 'old')
        d.prepare(self.data)
        with self.assertRaises(ValueError):
            d.build(d.CACHE)
        self.assertEqual((d.ROOT/'index.html').read_text(), 'old')

    def test_resume_skips_complete_notes(self):
        other = 'more/tools'
        self.data['daily']['rows'].append(dict(repo=other, stars=1, lang='Go'))
        d.prepare(self.data)
        draft = d.load(d.CACHE/'notes.json')
        draft[self.repo] = self.note
        d.save(d.CACHE/'notes.json', draft)
        with patch.object(d, 'get', side_effect=AssertionError):
            self.assertEqual(d.fetch(), [other])
        self.assertEqual(d.load(d.CACHE/'notes.json'), draft)
        draft[other]['headline'] = '部分完成'
        d.save(d.CACHE/'notes.json', draft)
        self.assertEqual(d.resume(), [other])
        self.assertEqual(d.load(d.CACHE/'notes.json'), draft)

    def test_quick_initial_directory(self):
        page = '<article><a href="/demo/tool/stargazers">12</a> 1 star today</article>'
        with patch.multiple(d, MODE='quick', CACHE=d.CACHE/'quick'), patch.object(
                d, 'get', side_effect=[page, 'README example']) as get:
            self.assertEqual(d.fetch(), [self.repo])
            self.assertEqual(get.call_count, 2)
            self.assertEqual(list(d.load(d.CACHE/'ranking.json')), ['daily'])
            d.save(d.CACHE/'notes.json', {self.repo: self.note})
            d.build(d.CACHE)
            self.assertTrue(next((d.ROOT/'archive').glob('*-quick.html')).exists())

    def test_deep_fields(self):
        with patch.object(d, 'MODE', 'deep'):
            with self.assertRaises(ValueError):
                d.check_note(self.repo, self.note)
            note = dict(self.note, mechanism='索引查询', requirements='联网')
            html = d.render(self.data, {self.repo: note})
            self.assertIn('索引查询', html)
            self.assertIn('深度版', html)

    def test_excerpt(self):
        doc = ('<img\nsrc="banner.png">\n' + 'a'*5000 +
               '\n## Features\n重点功能\n## Installation\n需要联网\n'
               '```sh\nhidden\n```\n## License\nignored')
        brief = d.brief(doc, 100)
        self.assertLessEqual(len(brief), 100)
        self.assertIn('重点功能', brief)
        self.assertIn('需要联网', brief)
        for noise in ('banner.png', 'hidden', 'ignored'):
            self.assertNotIn(noise, brief)

    def test_untrusted_text(self):
        self.note['summary'] = '</script><script>alert(1)</script>'
        html = d.render(self.data, {self.repo: self.note})
        self.assertNotIn(self.note['summary'], html)
        self.assertNotIn('/*DATA*/', html)
        with self.assertRaises(ValueError):
            d.source_path('../unsafe')


if __name__ == '__main__':
    unittest.main()
