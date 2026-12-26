import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import publish as p


class PublicSite(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.site = self.root / 'site'
        d = p.engine
        row = dict(repo='demo/tool', stars=1, lang='Python', created='2026-01-01',
                   **dict.fromkeys(d.FIELDS, '示例'))
        self.data = {k: dict(time='2026-01-02 10:30', rows=[row]) for k in d.PERIODS}

    def test_only_public_history_and_retry(self):
        p.render_site(self.site, '2026-01-02', self.data)
        for g in self.data.values():
            g['time'] = '2026-01-03 10:30'
        for _ in range(2):
            p.render_site(self.site, '2026-01-03', self.data)
        self.assertEqual(len(list(self.site.rglob('*.html'))), 3)
        self.assertIn('2026-01-02', (self.site/'index.html').read_text())
        self.assertNotIn('2026-01-02', (self.site/'archive/2026-01-03.html').read_text())
        with self.assertRaises(ValueError):
            p.render_site(self.site, '2026-01-02', self.data)

    def test_incomplete_or_mixed_dates_block_publication(self):
        with patch.object(p, 'ROOT', self.site):
            p.render_site(self.site, '2026-01-02', self.data)
            p.issue('2026-01-02')
            self.data['weekly']['time'] = '2026-01-01 10:30'
            p.render_site(self.site, '2026-01-02', self.data)
            with self.assertRaises(ValueError):
                p.issue('2026-01-02')
            p.engine.write(self.site/'.sources/active.json', '{}')
            with self.assertRaises(ValueError):
                p.issue('2026-01-02')
