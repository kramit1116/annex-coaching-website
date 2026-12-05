import re, unittest
from pathlib import Path
from .helpers import parse_file as parse, text_of
ROOT=Path(__file__).resolve().parents[1]
class PlaceholderTests(unittest.TestCase):
 def test_forbidden_copy_and_contact_links_are_absent(self):
  t=parse(ROOT/'site/index.html'); values=[text_of(t)]
  for n in t.find_all():
   values.extend(n.attrs.get(k,'') or '' for k in ('alt','title','aria-label'))
   if n.tag=='a': self.assertFalse((n.attrs.get('href','') or '').lower().startswith(('tel:','mailto:')))
  text=' '.join(values).lower()
  for term in ['lorem','ipsum','coming soon','to be added','placeholder','example.com','instagram','testimonial']:
   self.assertNotIn(term,text)
  self.assertIsNone(re.search(r'\btbd\b|\btodo\b',text))
  self.assertNotIn('+91',text)
  self.assertIsNone(re.search(r'\d{10,}',text))
