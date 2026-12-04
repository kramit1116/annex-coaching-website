"""AC-1: document metadata, landmarks, section order and headings."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from tests.helpers import Node, parse_file, text_of

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
FOCUSABLE_TAGS = frozenset({"a", "button", "input", "select", "textarea"})


def is_focusable(node: Node) -> bool:
    if node.tag in FOCUSABLE_TAGS:
        if node.tag == "a":
            return "href" in node.attrs
        return True
    return "tabindex" in node.attrs


class StructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.doc = parse_file(SITE / "index.html")

    def test_html_language(self) -> None:
        html = self.doc.find("html")
        self.assertIsNotNone(html)
        self.assertEqual(html.attrs.get("lang"), "en")

    def test_charset(self) -> None:
        self.assertTrue(
            any(
                (meta.attrs.get("charset") or "").lower() == "utf-8"
                for meta in self.doc.find_all("meta")
            )
        )

    def test_viewport(self) -> None:
        self.assertTrue(
            any(
                meta.attrs.get("name") == "viewport"
                and meta.attrs.get("content") == "width=device-width, initial-scale=1"
                for meta in self.doc.find_all("meta")
            )
        )

    def test_description_is_present(self) -> None:
        descriptions = [
            meta
            for meta in self.doc.find_all("meta")
            if meta.attrs.get("name") == "description"
        ]
        self.assertEqual(len(descriptions), 1)
        self.assertTrue((descriptions[0].attrs.get("content") or "").strip())

    def test_title_names_the_site(self) -> None:
        title = self.doc.find("title")
        self.assertIsNotNone(title)
        self.assertIn("Annex Coaching", text_of(title))

    def test_first_focusable_element_is_the_skip_link(self) -> None:
        focusable = [node for node in self.doc.find_all() if is_focusable(node)]
        self.assertTrue(focusable)
        first = focusable[0]
        self.assertEqual(first.tag, "a")
        self.assertEqual(first.attrs.get("href"), "#main")
        self.assertIn("Skip", text_of(first))

    def test_landmarks_exist_once(self) -> None:
        self.assertEqual(len(self.doc.find_all("header")), 1)
        self.assertEqual(
            len(
                [
                    nav
                    for nav in self.doc.find_all("nav")
                    if nav.attrs.get("aria-label") == "Sections"
                ]
            ),
            1,
        )
        main = self.doc.find("main")
        self.assertIsNotNone(main)
        self.assertEqual(main.attrs.get("id"), "main")
        self.assertEqual(len(self.doc.find_all("main")), 1)
        self.assertEqual(len(self.doc.find_all("footer")), 1)

    def test_sections_are_in_order(self) -> None:
        main = self.doc.find("main")
        self.assertIsNotNone(main)
        section_ids = [
            child.attrs.get("id")
            for child in main.children
            if child.tag == "section"
        ]
        self.assertEqual(
            section_ids, ["intro", "results", "events", "eduannex", "follow"]
        )

    def test_nav_links_point_at_existing_sections(self) -> None:
        nav = self.doc.find("nav", {"aria-label": "Sections"})
        self.assertIsNotNone(nav)
        links = nav.find_all("a")
        self.assertEqual(
            [link.attrs.get("href") for link in links],
            ["#results", "#events", "#eduannex", "#follow"],
        )
        for link in links:
            target = (link.attrs.get("href") or "")[1:]
            self.assertIsNotNone(self.doc.by_id(target), target)

    def test_exactly_one_h1_inside_intro(self) -> None:
        headings = self.doc.find_all("h1")
        self.assertEqual(len(headings), 1)
        intro = self.doc.by_id("intro")
        self.assertIsNotNone(intro)
        self.assertEqual(intro.find_all("h1"), headings)

    def test_heading_levels_never_skip(self) -> None:
        headings = [
            node
            for node in self.doc.find_all()
            if node.tag is not None and re.fullmatch(r"h[1-6]", node.tag)
        ]
        self.assertTrue(headings)
        self.assertEqual(headings[0].tag, "h1")
        previous = 1
        for heading in headings[1:]:
            level = int(heading.tag[1])
            self.assertLessEqual(
                level,
                previous + 1,
                f"{heading.tag} on line {heading.line} follows h{previous}",
            )
            previous = level


if __name__ == "__main__":
    unittest.main()
