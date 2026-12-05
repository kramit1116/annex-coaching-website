import json, unittest
from pathlib import Path
from .helpers import parse_file as parse
ROOT = Path(__file__).resolve().parents[1]
class VideoTests(unittest.TestCase):
    def test_all_snapshot_videos_are_linked_once_in_their_sections(self):
        tree = parse(ROOT/'site/index.html')
        fixtures = json.loads((ROOT/'tests/fixtures/videos.json').read_text())
        links = [n for n in tree.find_all() if 'data-video-id' in n.attrs]
        self.assertEqual(len(links), 30)
        by_id = {x['id']: x for x in fixtures}
        self.assertEqual({n.attrs['data-video-id'] for n in links}, set(by_id))
        for n in links:
            vid=n.attrs['data-video-id']; item=by_id[vid]
            self.assertEqual(n.tag, 'a')
            self.assertEqual(n.attrs.get('href'), f'https://www.youtube.com/watch?v={vid}')
            self.assertEqual(n.attrs.get('data-channel'), item['channel'])
            time=n.find('time')
            self.assertIsNotNone(time)
            self.assertEqual(time.attrs.get('datetime'), item['date'])
            if item['has_thumb']:
                img=n.find('img'); self.assertIsNotNone(img); self.assertEqual(img.attrs.get('src'), f'img/yt/{vid}.jpg')
            section=next(a for a in [n.parent, *n.parent.parent.find_all()] if False) if False else None
            cursor=n
            while cursor and cursor.attrs.get('id') is None: cursor=cursor.parent
            expected='intro' if vid=='C_uRIqRAlIU' else 'results' if vid=='BgrQWGnR5NU' else 'events' if item['channel']=='coaching' else 'eduannex'
            self.assertEqual(cursor.attrs.get('id'), expected)
