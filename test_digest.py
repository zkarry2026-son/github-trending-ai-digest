"""Offline checks. Run with python3 -m unittest."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from package_skill import package

from digest import engine as d


class DigestTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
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
            self.assertIn('["深度", data]', html)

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

    def test_history_reads_legacy_and_ignores_broken_files(self):
        archive = d.ROOT / 'archive'
        payload = json.dumps(d.assemble(self.data, {self.repo: self.note}))
        d.write(archive/'2026-01-02.html', 'const data = ' + payload + ';\nalert("NOT_IMPORTED");')
        d.write(archive/'2026-01-04.html', 'bad')
        d.write(archive/'2026-01-03.html', 'const data = ' + payload)
        self.assertEqual(len(d.history()), 1)
        d.rebuild_history()
        html = (d.ROOT/'index.html').read_text(encoding='utf-8')
        self.assertNotIn('NOT_IMPORTED', html)
        self.assertIn('2026-01-02', html)

    def test_history_has_separate_dates_and_modes(self):
        for day, mode in [('02','standard'), ('02','quick'), ('03','standard')]:
            with patch.object(d, 'MODE', mode):
                for group in self.data.values():
                    group['time'] = f'2026-01-{day} 09:00'
                d.save(d.CACHE/'ranking.json', self.data)
                d.save(d.CACHE/'notes.json', {self.repo: self.note})
                d.build(d.CACHE)
        self.assertEqual(len(d.history()), 3)
        homepage = (d.ROOT/'index.html').read_text(encoding='utf-8')
        self.assertIn('2026-01-02', homepage)
        self.assertIn('2026-01-03', homepage)
        latest = (d.ROOT/'archive/2026-01-03.html').read_text(encoding='utf-8')
        self.assertNotIn('2026-01-02', latest)
        self.assertIn('快速', homepage)
        self.assertNotIn('快速', latest)

    def test_installed_skill_in_an_empty_workspace(self):
        bundle = d.ROOT / 'skill.zip'
        package(bundle)
        with ZipFile(bundle) as z:
            z.extractall(d.ROOT / 'installed')
        skill = d.ROOT / 'installed/github-trending-digest'
        script = skill / 'scripts/trending_digest.py'
        workspace = d.ROOT / '用户 空间'
        output = workspace / 'github-trending-digest'
        payload = json.dumps(d.assemble(self.data, {self.repo: self.note}))
        d.write(output/'archive/2026-01-02.html', 'const data = ' + payload)
        command = [sys.executable, str(script), 'history']
        subprocess.run(command, cwd=workspace, check=True)
        self.assertIn('demo/tool', (output/'index.html').read_text(encoding='utf-8'))
        self.assertFalse((skill/'index.html').exists())
        d.write(output/'index.html', 'unrelated page')
        result = subprocess.run(command, cwd=workspace, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((output/'index.html').read_text(), 'unrelated page')

    def test_history_deep_mode_is_independent_of_current_mode(self):
        note = dict(self.note, mechanism='离线生成', requirements='需要本地文件')
        payload = d.assemble(self.data, {self.repo: note}, mode='deep')
        payload['daily']['rows'][0]['extra'] = 'PRIVATE_FIELD'
        d.write(d.ROOT/'archive/2026-01-02-deep.html', 'const data = ' + json.dumps(payload))
        d.rebuild_history()
        html = (d.ROOT/'index.html').read_text(encoding='utf-8')
        self.assertIn('离线生成', html)
        self.assertNotIn('PRIVATE_FIELD', html)

    def test_empty_history_preserves_home(self):
        d.write(d.ROOT/'index.html', 'old')
        with self.assertRaises(ValueError):
            d.rebuild_history()
        self.assertEqual((d.ROOT/'index.html').read_text(), 'old')

    def test_untrusted_text(self):
        self.note['summary'] = '</script><script>alert(1)</script>'
        html = d.render(self.data, {self.repo: self.note})
        self.assertNotIn(self.note['summary'], html)
        self.assertNotIn('/*DATA*/', html)
        with self.assertRaises(ValueError):
            d.source_path('../unsafe')


if __name__ == '__main__':
    unittest.main()
