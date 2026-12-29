"""Tests for static site builder, repository invariants, and live probe dry-run."""

from __future__ import annotations

import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from scripts.build_site import build_artifacts
from scripts.verify_live import build_probes
from scripts.verify_repo import verify_repo

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestBuildAndVerify(unittest.TestCase):
    def test_build_site_deterministic_and_complete(self) -> None:
        artifacts = build_artifacts(REPO_ROOT)
        site_dir = REPO_ROOT / "site"
        for rel, expected in artifacts.items():
            path = site_dir / rel
            self.assertTrue(path.is_file(), f"Missing generated file site/{rel}")
            self.assertEqual(path.read_text(encoding="utf-8"), expected, f"Stale site/{rel}")

        catalog = json.loads(artifacts["v1/catalog/index.json"])
        self.assertEqual(catalog["counts"]["collections"], 1)
        self.assertEqual(catalog["counts"]["entries"], 84)
        entries_payload = json.loads(artifacts["v1/catalog/entries.json"])
        self.assertEqual(len(entries_payload["entries"]), 84)

        ET.fromstring(artifacts["feeds/updates.xml"])
        ET.fromstring(artifacts["sitemap.xml"])

    def test_verify_repo_passes(self) -> None:
        summary = verify_repo(REPO_ROOT)
        self.assertIn("verify_repo OK", summary)

    def test_verify_live_probes_defined(self) -> None:
        probes = build_probes()
        self.assertGreaterEqual(len(probes), 15)
        self.assertTrue(any(p.name == "deep_home" for p in probes))
        self.assertTrue(any(p.name == "deep_catalog_index" for p in probes))


if __name__ == "__main__":
    unittest.main()
