import re
import unittest
from pathlib import Path

from .helpers import ancestors, parse_file as parse, text_nodes

ROOT = Path(__file__).resolve().parents[1]


class AccessibilityTests(unittest.TestCase):
    def test_images_have_alternative_text_dimensions_and_lazy_loading(self):
        tree = parse(ROOT / "site/index.html")
        for image in tree.find_all("img"):
            with self.subTest(src=image.attrs.get("src")):
                self.assertTrue((image.attrs.get("alt") or "").strip())
                self.assertRegex(image.attrs.get("width", ""), r"^\d+$")
                self.assertRegex(image.attrs.get("height", ""), r"^\d+$")
                context = [image, *ancestors(image)]
                in_header_or_intro = any(
                    node.tag == "header" or node.attrs.get("id") == "intro"
                    for node in context
                )
                if not in_header_or_intro:
                    self.assertEqual(image.attrs.get("loading"), "lazy")

    def test_links_are_named_and_external_links_open_safely(self):
        tree = parse(ROOT / "site/index.html")
        for link in tree.find_all("a"):
            with self.subTest(href=link.attrs.get("href")):
                named = bool((link.attrs.get("aria-label") or "").strip())
                named |= bool("".join(n.text for n in text_nodes(link)).strip())
                named |= any((img.attrs.get("alt") or "").strip() for img in link.find_all("img"))
                self.assertTrue(named)
                if (link.attrs.get("href") or "").startswith("http"):
                    self.assertEqual(link.attrs.get("target"), "_blank")
                    self.assertIn("noopener", (link.attrs.get("rel") or "").split())

    def test_every_devanagari_text_node_has_hindi_language(self):
        tree = parse(ROOT / "site/index.html")
        for node in text_nodes(tree):
            if re.search(r"[\u0900-\u097f]", node.text):
                context = [node, *ancestors(node)]
                self.assertTrue(
                    any((item.attrs.get("lang") or "").lower().startswith("hi") for item in context),
                    f"Unmarked Devanagari text at line {node.line}: {node.text!r}",
                )
