"""Tests for scripts.validate and scripts.build_catalog."""

from __future__ import annotations

import json
from pathlib import Path
import re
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
        self.assertGreaterEqual(stats["collections"], 15)
        self.assertGreaterEqual(stats["categories"], 105)
        self.assertGreaterEqual(stats["entries"], 399)

    def test_all_14_jurisdictions_covered(self) -> None:
        jurs_cfg = json.loads((REPO_ROOT / "config" / "jurisdictions.json").read_text(encoding="utf-8"))
        expected_codes = [j["code"] for j in jurs_cfg["jurisdictions"]]
        self.assertEqual(len(expected_codes), 14)

        collections = load_collections(REPO_ROOT)
        cols_by_jur: dict[str, set[str]] = {code: set() for code in expected_codes}
        entries_by_jur: dict[str, int] = {code: 0 for code in expected_codes}
        for col in collections:
            col_id = col["meta"]["id"]
            col_jur = col["meta"]["jurisdiction"]
            cols_by_jur.setdefault(col_jur, set()).add(col_id)
            for entry in col["entries"]:
                jur = entry["_jurisdiction"]
                cols_by_jur.setdefault(jur, set()).add(col_id)
                entries_by_jur[jur] = entries_by_jur.get(jur, 0) + 1

        for code in expected_codes:
            self.assertGreaterEqual(len(cols_by_jur[code]), 1, f"Jurisdiction {code} missing collection")
            self.assertGreaterEqual(entries_by_jur[code], 10, f"Jurisdiction {code} has < 10 entries: {entries_by_jur[code]}")

    def test_catalog_render_matches_committed_file_with_unique_anchors(self) -> None:
        collections = load_collections(REPO_ROOT)
        stats = compute_stats(collections)
        self.assertGreaterEqual(stats["collections"], 15)
        self.assertGreaterEqual(stats["entries"], 399)
        expected = render_catalog(collections)
        anchors = re.findall(r'<a id="([^"]+)"></a>', expected)
        self.assertEqual(len(anchors), len(set(anchors)), "Duplicate anchors found in rendered catalog")
        actual = (REPO_ROOT / "docs" / "CATALOG.md").read_text(encoding="utf-8")
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
