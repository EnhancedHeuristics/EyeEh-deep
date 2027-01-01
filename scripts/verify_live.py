#!/usr/bin/env python3
"""Geo-aware live smoke verification probe matrix for EyeEh-deep (deep.eyeeh.ca)."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys
import urllib.error
import ssl
import urllib.request
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SITE = "https://deep.eyeeh.ca"
DEFAULT_EYEEH = "https://eyeeh.ca"
DEFAULT_GOVDATA = "https://govdata.eyeeh.ca"
UA = "EyeEh-DeepVerify/1.0 (+https://deep.eyeeh.ca)"
FALLBACK_JUR_CODES = ("ca", "yt", "nt", "nu", "nl", "bc", "ab", "sk", "mb", "on", "qc", "pe", "nb", "ns")
FALLBACK_DIM_IDS = (
    "3d-spatial",
    "geospatial-maps",
    "civic-transit",
    "heritage-archives",
    "environment-climate",
    "culture-community",
    "government-open-data",
    "legal-registries-funding",
    "digital-infra-energy",
    "science-health-education",
    "arts-culture-media",
    "indigenous-language-civic",
)
KEY_COLLECTION_IDS = (
    "toronto-3d",
    "canada-govdata-portals",
    "canada-legal-registries",
    "canada-public-funding",
    "canada-digital-infrastructure",
    "canada-open-science-health",
    "canada-open-education",
    "canada-culture-archives",
    "canada-indigenous-languages",
    "canada-civic-tech-oss",
    "canada-transit-mobility",
    "canada-environment-wildlife",
    "canada-economy-housing",
)


@dataclass(frozen=True)
class Probe:
    name: str
    url: str
    expect_status: int
    check: str


def _load_jur_codes(repo_root: Path = REPO_ROOT) -> list[str]:
    cfg_path = repo_root / "config" / "jurisdictions.json"
    if cfg_path.is_file():
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        return [j["code"].lower() for j in data["jurisdictions"]]
    return list(FALLBACK_JUR_CODES)


def _load_dim_ids(repo_root: Path = REPO_ROOT) -> list[str]:
    cfg_path = repo_root / "config" / "dimensions.json"
    if cfg_path.is_file():
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        return [d["id"] for d in data["dimensions"]]
    return list(FALLBACK_DIM_IDS)


def _present_key_collections(repo_root: Path = REPO_ROOT) -> list[str]:
    cols_dir = repo_root / "data" / "collections"
    return [cid for cid in KEY_COLLECTION_IDS if (cols_dir / cid / "collection.yaml").is_file()]


def build_probes(
    site: str = DEFAULT_SITE,
    eyeeh: str = DEFAULT_EYEEH,
    govdata: str = DEFAULT_GOVDATA,
) -> list[Probe]:
    probes = [
        Probe("deep_home", f"{site}/", 200, "html_csp"),
        Probe("deep_explore", f"{site}/explore/", 200, "html_csp"),
        Probe("deep_collections", f"{site}/collections/", 200, "html_csp"),
        Probe("deep_dimensions", f"{site}/dimensions/", 200, "html_csp"),
    ]
    for dim_id in _load_dim_ids():
        probes.append(Probe(f"deep_dim_{dim_id}", f"{site}/dimensions/{dim_id}/", 200, "html_csp"))
    probes.extend(
        [
            Probe("deep_compare", f"{site}/compare/", 200, "html_csp"),
            Probe("deep_jurisdictions", f"{site}/jurisdictions/", 200, "html_csp"),
        ]
    )
    for code in _load_jur_codes():
        probes.append(Probe(f"deep_jur_{code}", f"{site}/jurisdictions/{code}/", 200, "html_csp"))
    probes.extend(
        [
            Probe("deep_api_docs", f"{site}/api/", 200, "html_csp"),
            Probe("deep_contribute", f"{site}/contribute/", 200, "html_csp"),
            Probe("deep_about", f"{site}/about/", 200, "html_csp"),
            Probe("deep_region_notice", f"{site}/region-unavailable/", 200, "status_only"),
            Probe("deep_openapi", f"{site}/v1/openapi.json", 200, "openapi_json"),
            Probe("deep_catalog_index", f"{site}/v1/catalog/index.json", 200, "api_json"),
            Probe("deep_entries_json", f"{site}/v1/catalog/entries.json", 200, "api_headers"),
        ]
    )
    for cid in _present_key_collections():
        probes.append(Probe(f"deep_col_{cid}_json", f"{site}/v1/collections/{cid}.json", 200, "api_headers"))
    probes.extend(
        [
            Probe("deep_entry_schema", f"{site}/v1/schemas/entry.schema.json", 200, "api_headers"),
            Probe("deep_updates_atom", f"{site}/feeds/updates.xml", 200, "atom_xml"),
            Probe("deep_robots", f"{site}/robots.txt", 200, "status_only"),
            Probe("deep_sitemap", f"{site}/sitemap.xml", 200, "status_only"),
            Probe("deep_security_txt", f"{site}/.well-known/security.txt", 200, "status_only"),
            Probe("eyeeh_regression_home", f"{eyeeh}/", 200, "status_only"),
            Probe("govdata_regression_home", f"{govdata}/", 200, "status_only"),
        ]
    )
    return probes


def _check_api_headers(headers: dict[str, str]) -> str | None:
    cc = headers.get("cache-control", "")
    if "s-maxage" in cc.lower():
        return f"forbidden s-maxage in Cache-Control: {cc!r}"
    if headers.get("access-control-allow-origin") != "*":
        return "missing Access-Control-Allow-Origin: *"
    if headers.get("cross-origin-resource-policy") != "cross-origin":
        return "missing Cross-Origin-Resource-Policy: cross-origin"
    return None


def _run_probe(probe: Probe, timeout: float = 12.0) -> tuple[bool, str]:
    req = urllib.request.Request(probe.url, headers={"User-Agent": UA}, method="GET")
    status = 0
    headers: dict[str, str] = {}
    body = b""
    try:
        ctx = ssl.create_default_context()
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            status = int(resp.status)
            headers = {k.lower(): v for k, v in resp.headers.items()}
            body = resp.read(512 * 1024)
    except urllib.error.HTTPError as err:
        status = int(err.code)
        headers = {k.lower(): v for k, v in (err.headers or {}).items()}
        body = err.read(65536) if err.fp else b""
        err.close()
    except Exception as exc:  # noqa: BLE001
        return False, f"error={exc}"

    if status != probe.expect_status:
        return False, f"expected HTTP {probe.expect_status}, got {status}"

    if probe.check == "html_csp":
        csp = headers.get("content-security-policy", "")
        if "frame-ancestors 'none'" not in csp or "unsafe-inline" in csp:
            return False, f"bad CSP: {csp!r}"
        if headers.get("x-content-type-options", "").lower() != "nosniff":
            return False, "missing X-Content-Type-Options: nosniff"
        if headers.get("x-frame-options", "").upper() != "DENY":
            return False, "missing X-Frame-Options: DENY"
        text = body.decode("utf-8", errors="replace")
        if "/cdn-cgi/l/email-protection" in text:
            return False, "Cloudflare email-obfuscation injected"
    elif probe.check == "api_headers":
        err_msg = _check_api_headers(headers)
        if err_msg:
            return False, err_msg
    elif probe.check == "openapi_json":
        err_msg = _check_api_headers(headers)
        if err_msg:
            return False, err_msg
        data = json.loads(body.decode("utf-8"))
        if data.get("openapi") != "3.1.0":
            return False, f"expected OpenAPI 3.1.0, got {data.get('openapi')!r}"
        return True, f"HTTP 200 openapi=3.1.0 paths={len(data.get('paths') or {})}"
    elif probe.check == "api_json":
        err_msg = _check_api_headers(headers)
        if err_msg:
            return False, err_msg
        data = json.loads(body.decode("utf-8"))
        counts = data.get("counts") or {}
        return True, f"HTTP 200 collections={counts.get('collections')} entries={counts.get('entries')}"
    elif probe.check == "atom_xml":
        err_msg = _check_api_headers(headers)
        if err_msg:
            return False, err_msg
        ET.fromstring(body.decode("utf-8"))

    return True, f"HTTP {status}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify live deep.eyeeh.ca deployment.")
    parser.add_argument("--dry-run", action="store_true", help="Print probe matrix without making network calls.")
    parser.add_argument("--site", default=DEFAULT_SITE)
    parser.add_argument("--timeout", type=float, default=12.0)
    args = parser.parse_args(argv)

    probes = build_probes(site=args.site.rstrip("/"))
    if args.dry_run:
        for p in probes:
            print(f"DRY-RUN {p.name}: GET {p.url} (expect {p.expect_status}, check={p.check})")
        print(f"Dry-run OK ({len(probes)} probes).")
        return 0

    failures = 0
    for p in probes:
        ok, msg = _run_probe(p, timeout=args.timeout)
        status = "PASS" if ok else "FAIL"
        print(f"{status} {p.name}: {msg} ({p.url})")
        if not ok:
            failures += 1
    if failures:
        print(f"FAIL: {failures}/{len(probes)} probe(s) failed.", file=sys.stderr)
        return 1
    print(f"Live verification OK ({len(probes)}/{len(probes)} probes passed).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
