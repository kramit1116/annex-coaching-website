"""Regression tests for layout faults found in the design review."""

import re
import unittest
from pathlib import Path

from .helpers import element_children, parse_file, text_of

ROOT = Path(__file__).resolve().parents[1]


def declarations(css, selector):
    """Merged declarations of every rule whose selector list names ``selector``."""
    found = {}
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", plain):
        if selector in [part.strip() for part in selectors.split(",")]:
            for line in body.split(";"):
                name, separator, value = line.partition(":")
                if separator:
                    found[name.strip()] = value.strip()
    return found


def media_rules(css, min_width):
    """The rules inside the ``@media (min-width: ...)`` block for ``min_width``."""
    start = re.search(r"@media\s*\(min-width:\s*%s\)\s*\{" % re.escape(min_width), css).end()
    depth, end = 1, start
    while depth:
        depth += (css[end] == "{") - (css[end] == "}")
        end += 1
    return css[start:end - 1]


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse_file(ROOT / "site/index.html")
        cls.css = (ROOT / "site/css/site.css").read_text(encoding="utf-8")

    def test_mats_frame_only_the_picture_with_captions_below(self):
        for video in ("C_uRIqRAlIU", "BgrQWGnR5NU"):
            with self.subTest(video=video):
                link = self.doc.find("a", {"data-video-id": video})
                parts = element_children(link)
                self.assertEqual(parts[0].attrs.get("class"), "mat")
                self.assertEqual([c.tag for c in element_children(parts[0])], ["img"])
                self.assertEqual(text_of(parts[0]).strip(), "")
                self.assertTrue(parts[1:])
                for caption in parts[1:]:
                    self.assertEqual(caption.attrs.get("class"), "caption")

    def test_pinned_and_poster_captions_state_the_date_once(self):
        for video, date in (("C_uRIqRAlIU", "31 Dec 2025"), ("BgrQWGnR5NU", "31 Mar 2026")):
            with self.subTest(video=video):
                link = self.doc.find("a", {"data-video-id": video})
                self.assertEqual(text_of(link).count(date), 1)
                self.assertEqual(len(link.find_all("time")), 1)

    def test_result_text_is_one_column_and_the_numeral_block_hugs_its_text(self):
        results = self.doc.by_id("results")
        column = results.find("div", {"class": "result-text"})
        self.assertIsNotNone(column)
        for fact in ("453", "रिशु कुमारी", "436", "409", "401"):
            self.assertIn(fact, text_of(column))
        self.assertEqual(declarations(self.css, ".result-score").get("width"), "fit-content")

    def test_date_chip_is_drawn_on_the_picture_above_the_title(self):
        self.assertEqual(declarations(self.css, ".vcard").get("display"), "flex")
        self.assertEqual(declarations(self.css, ".vcard").get("flex-direction"), "column")
        chip = declarations(self.css, ".vcard time")
        self.assertEqual(chip.get("margin-top"), "-8px")
        title = declarations(self.css, ".vcard-title")
        original = declarations(self.css, ".vcard .original-title")
        self.assertLess(int(chip["order"]), int(title["order"]))
        self.assertLess(int(title["order"]), int(original["order"]))

    def test_unpainted_pictures_show_the_border_colour(self):
        self.assertEqual(declarations(self.css, "img").get("background"), "var(--border)")

    def test_unpainted_video_cards_are_not_filled_with_marigold(self):
        # DESIGN: thumbnails show --border while loading. A marigold mat turned every
        # not-yet-loaded lazy thumbnail into a solid gold block.
        card_image = declarations(self.css, ".vcard img")
        self.assertNotIn("background-color", card_image)
        self.assertNotIn("background", card_image)
        self.assertEqual(declarations(self.css, "img").get("background"), "var(--border)")
        self.assertEqual(card_image.get("border"), "1px solid var(--border)")

    def test_desktop_events_list_sits_beside_the_card_grid(self):
        # DESIGN: at >=64rem the grid takes columns 1-8 and the panel columns 9-12.
        desktop = media_rules(self.css, "64rem")
        layout = declarations(desktop, ".event-layout")
        self.assertEqual(layout.get("grid-template-columns"), "repeat(12, minmax(0, 1fr))")
        self.assertEqual(layout.get("align-items"), "start")
        cards = declarations(desktop, ".event-layout > .video-grid")
        self.assertEqual(cards.get("grid-column"), "1 / 9")
        self.assertNotIn("grid-template-columns", cards)
        panel = declarations(desktop, ".event-layout > .more-videos")
        self.assertEqual(panel.get("grid-column"), "9 / 13")
        tablet = declarations(media_rules(self.css, "40rem"), ".video-grid")
        self.assertEqual(tablet.get("grid-template-columns"), "repeat(3, minmax(0, 1fr))")

    def test_desktop_events_panel_is_sized_to_its_content_at_the_top(self):
        # Stretched to the height of three card rows, the four-row panel was mostly
        # an empty white box. It starts level with the grid and ends after its list.
        desktop = media_rules(self.css, "64rem")
        self.assertEqual(declarations(desktop, ".event-layout").get("align-items"), "start")
        for rules in (self.css.split("@media")[0], desktop):
            for selector in (".more-videos", ".event-layout > .more-videos"):
                panel = declarations(rules, selector)
                with self.subTest(selector=selector):
                    self.assertIn(panel.get("align-self", "start"), ("start", "flex-start"))
                    self.assertNotIn("height", panel)
                    self.assertNotIn("min-height", panel)

    def test_portrait_short_is_as_wide_as_a_poem_card(self):
        # The short and the poems are both 9:16 cards, so they share one size.
        # Poem columns are 2, 3 and 4; the stories grid has 1, 3 and 3.
        selector = ".story-grid > .vcard:not(.vcard--wide)"
        expected = {
            None: "calc((100% - var(--s4)) / 2)",
            "40rem": "100%",
            "64rem": "calc((3 * 100% - var(--s5)) / 4)",
        }
        for width, value in expected.items():
            with self.subTest(width=width):
                rules = media_rules(self.css, width) if width else self.css.split("@media")[0]
                self.assertEqual(declarations(rules, selector), {"width": value})

    def test_portrait_short_stays_one_card_in_one_grid_cell(self):
        # Picture, date and title must not be split across columns at any width.
        selector = ".story-grid > .vcard:not(.vcard--wide)"
        for width in ("40rem", "64rem"):
            rules = media_rules(self.css, width)
            for part in (" img", " time", " .vcard-title"):
                with self.subTest(width=width, part=part):
                    self.assertEqual(declarations(rules, selector + part), {})
        columns = declarations(media_rules(self.css, "40rem"), ".story-grid")
        self.assertEqual(columns.get("grid-template-columns"), "repeat(3, minmax(0, 1fr))")

    def test_follow_rows_use_the_wider_grid_gap_from_tablet_width(self):
        # DESIGN: grid gap is 16px on mobile and 24px from 40rem.
        mobile = self.css.split("@media")[0]
        self.assertEqual(declarations(mobile, ".follow-list").get("gap"), "var(--s4)")
        tablet = declarations(media_rules(self.css, "40rem"), ".follow-list")
        self.assertEqual(tablet.get("gap"), "var(--s5)")

    def test_follow_rows_share_one_height(self):
        self.assertEqual(declarations(self.css, ".follow-row").get("height"), "100%")

    def test_english_story_title_is_not_marked_as_hindi(self):
        link = self.doc.find("a", {"data-video-id": "P1yH2BAKkbc"})
        self.assertNotIn("lang", link.find("span", {"class": "vcard-title"}).attrs)

    def test_teachers_day_alt_text_matches_the_design(self):
        link = self.doc.find("a", {"data-video-id": "Cbvp9OAmbiU"})
        self.assertEqual(
            link.find("img").attrs.get("alt"),
            "A teacher singing on stage at the Teachers' Day function",
        )

    def test_intro_sits_text_and_photo_side_by_side_from_tablet_width(self):
        # DESIGN #intro names mobile (stacked) and >=64rem (12 columns). Between them a
        # stacked photo left most of the row empty, so two columns start at 40rem.
        mobile = self.css.split("@media")[0]
        for selector in ("#intro > .container", "#intro .intro-text", "#intro .pinned-photo"):
            with self.subTest(selector=selector):
                self.assertEqual(declarations(mobile, selector), {})
        tablet = media_rules(self.css, "40rem")
        grid = declarations(tablet, "#intro > .container")
        self.assertEqual(grid.get("display"), "grid")
        self.assertEqual(grid.get("grid-template-columns"), "minmax(0, 3fr) minmax(0, 2fr)")
        self.assertEqual(grid.get("column-gap"), "var(--s5)")
        self.assertEqual(grid.get("align-items"), "start")
        photo = declarations(tablet, "#intro .pinned-photo")
        self.assertEqual(photo.get("margin-top"), "0")
        self.assertEqual(photo.get("justify-self"), "end")
        desktop = media_rules(self.css, "64rem")
        self.assertEqual(
            declarations(desktop, "#intro > .container").get("grid-template-columns"),
            "repeat(12, minmax(0, 1fr))",
        )
        self.assertEqual(declarations(desktop, "#intro .intro-text").get("grid-column"), "1 / 8")
        self.assertEqual(declarations(desktop, "#intro .pinned-photo").get("grid-column"), "8 / 13")

    def test_channel_picture_is_centred_on_its_text_from_tablet_width(self):
        strip = declarations(media_rules(self.css, "40rem"), ".channel-strip")
        self.assertEqual(strip.get("align-items"), "center")

    def test_mobile_nav_is_a_ruled_second_row(self):
        # DESIGN: below 40rem the nav is a second row with 16px gaps; from 40rem it
        # shares the logo's row. Without a rule the two rows read as one crowded block.
        mobile = self.css.split("@media")[0]
        nav = declarations(mobile, ".header-inner nav")
        self.assertEqual(nav.get("flex-basis"), "100%")
        self.assertEqual(nav.get("border-top"), "1px solid var(--border)")
        self.assertEqual(declarations(mobile, ".nav-list").get("gap"), "var(--s4)")
        tablet = declarations(media_rules(self.css, "40rem"), ".header-inner nav")
        self.assertEqual(tablet.get("border-top"), "0")

    def test_results_text_is_level_with_the_middle_of_the_poster(self):
        # Top-aligned, the short result text left most of its column empty below it.
        tablet = media_rules(self.css, "40rem")
        self.assertEqual(declarations(tablet, "#results .result-text").get("align-self"), "center")

    def test_poster_margin_does_not_add_to_the_section_padding_beside_text(self):
        # The stacked layout needs space under the poster. Side by side, that margin
        # made the section's bottom space larger than DESIGN's section rhythm.
        mobile = self.css.split("@media")[0]
        self.assertEqual(declarations(mobile, ".poster").get("margin"), "0 0 var(--s5)")
        tablet = declarations(media_rules(self.css, "40rem"), ".poster")
        self.assertEqual(tablet.get("margin-bottom"), "0")

    def test_poem_panel_fills_the_rest_of_the_last_poem_row(self):
        # Seven poems leave empty cells in a 3 or 4 column row. The panel that follows
        # them takes those cells; on mobile it keeps the full width under the cards.
        grid = self.doc.by_id("eduannex").find("div", {"class": "poem-grid"})
        children = element_children(grid)
        cards, panel = children[:-1], children[-1]
        self.assertEqual((panel.tag, panel.attrs.get("class")), ("aside", "more-videos"))
        self.assertTrue(all(card.attrs.get("class") == "vcard" for card in cards))
        selector = ".poem-grid > .more-videos"
        mobile = self.css.split("@media")[0]
        self.assertEqual(declarations(mobile, selector).get("grid-column"), "1 / -1")
        for width, columns in (("40rem", 3), ("64rem", 4)):
            with self.subTest(width=width):
                rules = media_rules(self.css, width)
                self.assertEqual(
                    declarations(rules, ".poem-grid").get("grid-template-columns"),
                    "repeat(%d, minmax(0, 1fr))" % columns,
                )
                self.assertEqual(
                    declarations(rules, selector).get("grid-column"),
                    "%d / -1" % (len(cards) % columns + 1),
                )
        # A top margin would push the panel out of line with the card beside it.
        self.assertNotIn("margin-top", declarations(self.css, "#eduannex .more-videos"))
        self.assertNotIn("margin-top", declarations(self.css, selector))
