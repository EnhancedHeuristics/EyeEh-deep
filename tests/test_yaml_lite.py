"""Tests for zero-dependency YAML loader (scripts.lib.yaml_lite)."""

from __future__ import annotations

from pathlib import Path
import unittest

from scripts.lib.yaml_lite import load_yaml, loads

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestYamlLite(unittest.TestCase):
    def test_basic_types_and_nesting(self) -> None:
        doc = """
        # comment
        id: sample-item
        count: 42
        ratio: 3.14
        enabled: true
        disabled: false
        empty: null
        items:
          - alpha
          - 'single''quoted'
          - "double\\nquoted"
        nested:
          key: value
        """
        data = loads(doc)
        self.assertEqual(data["id"], "sample-item")
        self.assertEqual(data["count"], 42)
        self.assertAlmostEqual(data["ratio"], 3.14)
        self.assertIs(data["enabled"], True)
        self.assertIs(data["disabled"], False)
        self.assertIsNone(data["empty"])
        self.assertEqual(data["items"], ["alpha", "single'quoted", "double\nquoted"])
        self.assertEqual(data["nested"], {"key": "value"})

    def test_multiline_folded_and_inline_map_seq(self) -> None:
        doc = """
summary: First line of summary
  wrapped cleanly onto line two.
related_urls:
- label: Docs Page
  url: https://example.ca/docs
- label: Mirror
  url: https://example.ca/mirror
"""
        data = loads(doc)
        self.assertEqual(data["summary"], "First line of summary wrapped cleanly onto line two.")
        self.assertEqual(len(data["related_urls"]), 2)
        self.assertEqual(data["related_urls"][0]["label"], "Docs Page")
        self.assertEqual(data["related_urls"][1]["url"], "https://example.ca/mirror")

    def test_loads_all_toronto_3d_files(self) -> None:
        col_dir = REPO_ROOT / "data" / "collections" / "toronto-3d"
        meta = load_yaml(col_dir / "collection.yaml")
        cats = load_yaml(col_dir / "categories.yaml")
        self.assertEqual(meta["id"], "toronto-3d")
        self.assertEqual(len(cats["categories"]), 11)
        entry_files = sorted((col_dir / "entries").rglob("*.yaml"))
        self.assertEqual(len(entry_files), 84)
        for p in entry_files:
            entry = load_yaml(p)
            self.assertIsInstance(entry, dict)
            self.assertEqual(entry["id"], p.stem)


if __name__ == "__main__":
    unittest.main()
