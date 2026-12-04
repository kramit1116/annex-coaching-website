import unittest
from pathlib import Path
from .helpers import parse_file as parse

ROOT = Path(__file__).resolve().parents[1]

class AssetTests(unittest.TestCase):
    def test_assets_are_local_complete_and_bounded(self):
        tree = parse(ROOT / 'site/index.html')
        self.assertFalse(tree.find_all('script'))
        self.assertFalse(tree.find_all('iframe'))
        refs = set()
        for node in tree.find_all():
            if node.tag in {'img', 'source', 'link', 'script', 'iframe'}:
                for key in ('src', 'href', 'srcset'):
                    value = node.attrs.get(key, '') or ''
                    self.assertFalse(value.startswith(('http:', 'https:', '//')), value)
            if node.tag in {'img', 'source', 'link'}:
                value = node.attrs.get('src') or node.attrs.get('href') or ''
                if value and not value.startswith('#'):
                    path = (ROOT / 'site' / value.split('#')[0].split('?')[0]).resolve()
                    self.assertTrue(path.is_relative_to((ROOT / 'site').resolve()), value)
                    self.assertTrue(path.is_file(), value)
                    refs.add(path)
        images = set((ROOT / 'site/img').rglob('*'))
        images = {p for p in images if p.is_file()}
        self.assertEqual(images, {p for p in refs if p.is_relative_to((ROOT/'site/img').resolve())})
        total = (ROOT/'site/index.html').stat().st_size + (ROOT/'site/css/site.css').stat().st_size
        for image in images:
            self.assertLessEqual(image.stat().st_size, 400000, str(image))
            total += image.stat().st_size
        self.assertLessEqual(total, 3000000)
