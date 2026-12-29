"""Tests for scripts.validate and scripts.build_catalog."""

from __future__ import annotations

from pathlib import Path
import unittest

from scripts.build_catalog import compute_stats, load_collections, render_catalog
from scripts.validate import canonicalize_url, validate_all

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestValidateAndCatalog(unittest.TestCase):
    def test_canonicalize_url_strips_tracking_and_www(self) -> None:
        a = canonicalize_url("https://www.example.ca/path/?utm_source=x&b=2&a=1")
        b = canonicalize_url("http://example.ca/path?a=1&b=2&fbclid=zzz")
        self.assertEqual(a, b)

    def test_validate_all_clean(self) -> None:
        errors, _warnings, stats = validate_all(REPO_ROOT)
        self.assertEqual(errors, [], f"Unexpected validation errors: {errors[:5]}")
        self.assertGreaterEqual(stats["collections"], 1)
        self.assertEqual(stats["categories"], 11)
        self.assertEqual(stats["entries"], 84)

    def test_catalog_render_matches_committed_file(self) -> None:
        collections = load_collections(REPO_ROOT)
        stats = compute_stats(collections)
        self.assertEqual(stats["entries"], 84)
        expected = render_catalog(collections)
        actual = (REPO_ROOT / "docs" / "CATALOG.md").read_text(encoding="utf-8")
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
