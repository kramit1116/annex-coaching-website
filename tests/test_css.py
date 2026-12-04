import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("--bg", "--surface", "--text", "--muted", "--border", "--accent", "--accent-ink", "--marigold")


def contrast(first, second):
    def luminance(value):
        channels = [int(value[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in channels]
        return sum(weight * channel for weight, channel in zip((0.2126, 0.7152, 0.0722), linear))
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def outside_media(css):
    result = list(css)
    index = 0
    while True:
        match = re.search(r"@media\b[^\{]*\{", css[index:])
        if not match:
            break
        start = index + match.start()
        brace = index + match.end() - 1
        depth, end = 1, brace + 1
        while end < len(css) and depth:
            depth += (css[end] == "{") - (css[end] == "}")
            end += 1
        result[start:end] = " " * (end - start)
        index = end
    return "".join(result)


class CssTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = (ROOT / "site/css/site.css").read_text(encoding="utf-8")
        cls.root = re.search(r":root\s*\{([^}]*)\}", cls.css).group(1)

    def test_design_tokens_and_required_contrast_pairs(self):
        tokens = dict(re.findall(r"(--[\w-]+)\s*:\s*(#[0-9a-fA-F]{6})\s*;", self.root))
        for name in REQUIRED:
            self.assertIn(name, tokens)
        for foreground, background in (("--text", "--bg"), ("--text", "--surface"), ("--muted", "--bg"), ("--muted", "--surface"), ("--accent", "--bg"), ("--accent-ink", "--accent"), ("--text", "--marigold")):
            with self.subTest(pair=(foreground, background)):
                self.assertGreaterEqual(contrast(tokens[foreground], tokens[background]), 4.5)

    def test_media_queries_are_mobile_first(self):
        for condition in re.findall(r"@media\s*\(([^)]*)\)", self.css):
            self.assertIn("min-width", condition)
            self.assertNotIn("max-width", condition)

    def test_no_large_fixed_widths_outside_media_queries(self):
        css = re.sub(r"/\*.*?\*/", "", outside_media(self.css), flags=re.S)
        for match in re.finditer(r"\b(?:min-width|width)\s*:\s*([\d.]+)px", css):
            self.assertLessEqual(float(match.group(1)), 360, match.group(0))
