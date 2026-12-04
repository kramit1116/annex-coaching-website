import unittest
from pathlib import Path
from .helpers import parse_file as parse, text_of
ROOT=Path(__file__).resolve().parents[1]
class ContentTests(unittest.TestCase):
 def test_required_facts_and_links(self):
  t=parse(ROOT/'site/index.html'); intro=t.by_id('intro'); results=t.by_id('results'); follow=t.by_id('follow')
  self.assertIn('Bartara',text_of(intro)); self.assertIn('Gaya',text_of(intro)); self.assertIn('Chandan Moser',text_of(intro))
  self.assertTrue(any(a.attrs.get('href')=='https://www.facebook.com/chandan.moser.2025' and 'Chandan Moser' in text_of(a) for a in intro.find_all('a')))
  for url in ['https://www.facebook.com/chandan.moser.2025','https://www.youtube.com/@annexcoachingonline-hx6xm','https://www.youtube.com/@eduannex']:
   self.assertTrue(any(a.attrs.get('href')==url for a in follow.find_all('a')),url)
  for text in ['453','रिशु कुमारी','436','409','401','2025']: self.assertIn(text,text_of(results))
