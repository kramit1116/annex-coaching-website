"""Checks for scripts/lint_html.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "lint_html.py"


def run_lint(html: str, filename: str = "sample.html") -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / filename
        path.write_text(html, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )


class LintTests(unittest.TestCase):
    def test_real_page_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(ROOT / "site" / "index.html")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_misnested_tags_fail(self) -> None:
        result = run_lint("<div><span></div>")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("span", result.stdout)

    def test_unclosed_section_fails(self) -> None:
        result = run_lint("<section><p>Text</p>")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("section", result.stdout)

    def test_duplicate_id_fails(self) -> None:
        result = run_lint('<div id="a"></div><p id="a"></p>')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("duplicate id", result.stdout)

    def test_void_elements_need_no_closing_tag(self) -> None:
        result = run_lint('<img src="x.jpg" alt="x"><br><meta charset="utf-8">')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_self_closing_void_element_is_accepted(self) -> None:
        result = run_lint('<img src="x.jpg" alt="x" />')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_balanced_page_passes(self) -> None:
        result = run_lint(
            '<!DOCTYPE html><html lang="en"><head><title>X</title></head>'
            '<body><main><h1>X</h1></main></body></html>'
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
