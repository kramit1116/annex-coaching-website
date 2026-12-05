"""AC-8: the repository is ready for a static Vercel deploy."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DeployTests(unittest.TestCase):
    def test_vercel_config_points_at_site(self) -> None:
        config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
        self.assertIsInstance(config, dict)
        self.assertEqual(config.get("outputDirectory"), "site")

    def test_index_html_exists_in_the_output_directory(self) -> None:
        self.assertTrue((ROOT / "site" / "index.html").is_file())

    def test_readme_documents_preview_and_deploy(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("http.server", readme)
        self.assertIn("vercel --prod", readme)


if __name__ == "__main__":
    unittest.main()
