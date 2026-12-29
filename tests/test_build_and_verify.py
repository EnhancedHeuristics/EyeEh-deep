"""Tests for static site builder, OpenAPI 3.1.0, repository invariants, and live probe dry-run."""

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
        self.assertGreaterEqual(catalog["counts"]["collections"], 1)
        self.assertGreaterEqual(catalog["counts"]["entries"], 84)
        entries_payload = json.loads(artifacts["v1/catalog/entries.json"])
        self.assertEqual(len(entries_payload["entries"]), catalog["counts"]["entries"])

        openapi = json.loads(artifacts["v1/openapi.json"])
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertIn("/v1/collections/{id}.json", openapi["paths"])
        self.assertIn("/v1/dimensions/{id}.json", openapi["paths"])
        self.assertIn("/v1/jurisdictions/{code}.json", openapi["paths"])

        dims = json.loads((REPO_ROOT / "config" / "dimensions.json").read_text(encoding="utf-8"))["dimensions"]
        jurs = json.loads((REPO_ROOT / "config" / "jurisdictions.json").read_text(encoding="utf-8"))["jurisdictions"]
        self.assertEqual(len(dims), 12)
        self.assertIn("compare/index.html", artifacts)
        self.assertIn("dimensions/index.html", artifacts)
        self.assertIn("home-collection-filter", artifacts["index.html"])
        self.assertIn("data-collection-region-groups", artifacts["index.html"])
        self.assertIn("Verification Method &amp; Confidence Breakdown", artifacts["compare/index.html"])
        self.assertIn("Verification Method &amp; Confidence Breakdown", artifacts["about/index.html"])
        self.assertIn("12 Open-Content Dimensions", artifacts["index.html"])
        self.assertIn("12 Open-Content Dimensions", artifacts["dimensions/index.html"])
        for d in dims:
            self.assertIn(f"dimensions/{d['id']}/index.html", artifacts)
            self.assertIn(f"v1/dimensions/{d['id']}.json", artifacts)
        for j in jurs:
            code = j["code"].lower()
            self.assertIn(f"jurisdictions/{code}/index.html", artifacts)
            self.assertIn(f"v1/jurisdictions/{code}.json", artifacts)
        for col in catalog["collections"]:
            self.assertIn(f"v1/collections/{col['id']}.json", artifacts)

        headers = artifacts["_headers"]
        self.assertIn("/dimensions/*", headers)
        self.assertIn("/compare/*", headers)
        self.assertIn("/v1/*", headers)
        self.assertNotIn("s-maxage", headers.lower())
        self.assertGreaterEqual(headers.count("script-src 'none'"), 4)
        for noscript_page in ("404.html", "region-unavailable/index.html"):
            self.assertNotIn("<script", artifacts[noscript_page].lower())
            self.assertIn('lang="fr"', artifacts[noscript_page])
        self.assertIn("Page introuvable", artifacts["404.html"])

        ET.fromstring(artifacts["feeds/updates.xml"])
        ET.fromstring(artifacts["sitemap.xml"])

    def test_verify_repo_passes(self) -> None:
        summary = verify_repo(REPO_ROOT)
        self.assertIn("verify_repo OK", summary)

    def test_verify_live_probes_defined(self) -> None:
        probes = build_probes()
        names = {p.name for p in probes}
        self.assertGreaterEqual(len(probes), 30)
        for required in (
            "deep_home",
            "deep_explore",
            "deep_collections",
            "deep_dimensions",
            "deep_compare",
            "deep_api_docs",
            "deep_openapi",
            "deep_catalog_index",
            "deep_entries_json",
            "deep_updates_atom",
            "eyeeh_regression_home",
            "govdata_regression_home",
        ):
            self.assertIn(required, names)
        jurs = json.loads((REPO_ROOT / "config" / "jurisdictions.json").read_text(encoding="utf-8"))["jurisdictions"]
        for j in jurs:
            self.assertIn(f"deep_jur_{j['code'].lower()}", names)
        dims = json.loads((REPO_ROOT / "config" / "dimensions.json").read_text(encoding="utf-8"))["dimensions"]
        self.assertEqual(len(dims), 12)
        for d in dims:
            self.assertIn(f"deep_dim_{d['id']}", names)


if __name__ == "__main__":
    unittest.main()
