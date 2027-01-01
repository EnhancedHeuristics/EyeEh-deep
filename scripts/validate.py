#!/usr/bin/env python3
"""Zero-dependency validator for EyeEh-deep collections and YAML entries."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import ssl
import urllib.request
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib.schema_check import validate_against_schema
from scripts.lib.yaml_lite import YamlError, load_yaml

COLLECTION_SCHEMA_PATH = REPO_ROOT / "schema" / "collection.schema.json"
ENTRY_SCHEMA_PATH = REPO_ROOT / "schema" / "entry.schema.json"
COLLECTIONS_DIR = REPO_ROOT / "data" / "collections"
DIMENSIONS_PATH = REPO_ROOT / "config" / "dimensions.json"
JURISDICTIONS_PATH = REPO_ROOT / "config" / "jurisdictions.json"

TRACKING_PARAMS_PREFIX = ("utm_", "fbclid", "gclid", "mc_cid", "mc_eid")
PLACEHOLDER_TOKENS = ("TODO", "TBD", "FIXME", "example.com", "example.org")
PAID_ACCESS_TYPES = frozenset({"paid-commercial", "freemium", "in-person-ticketed"})
USER_AGENT = "EyeEh-DeepLinkCheck/1.0 (+https://deep.eyeeh.ca)"


def canonicalize_url(raw: str) -> str:
    """Normalize URL for duplicate detection (lowercase host, strip www, trailing slash, tracking params)."""
    parsed = urllib.parse.urlsplit(raw.strip())
    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = parsed.path.rstrip("/") or "/"
    query_items = [
        (k, v)
        for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=False)
        if not k.lower().startswith(TRACKING_PARAMS_PREFIX)
    ]
    query_items.sort()
    query = urllib.parse.urlencode(query_items)
    return urllib.parse.urlunsplit(("https", host, path, query, ""))


def parse_iso_date(value: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def probe_url(url: str, timeout: float = 10.0) -> tuple[int | None, str]:
    """Perform a polite HTTP reachability check without bypassing bot protections."""
    headers = {"User-Agent": USER_AGENT}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            ctx = ssl.create_default_context()
            ctx.minimum_version = ssl.TLSVersion.TLSv1_2
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.status, "ok"
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405, 406):
                continue
            return exc.code, str(exc.reason)
        except Exception as exc:  # noqa: BLE001
            if method == "HEAD":
                continue
            return None, str(exc)
    return None, "unreachable"


def validate_all(
    repo_root: Path = REPO_ROOT,
    *,
    check_urls: bool = False,
    timeout: float = 10.0,
) -> tuple[list[str], list[str], dict[str, Any]]:
    """Validate all collections and entries. Returns (errors, warnings, stats)."""
    collection_schema = json.loads((repo_root / "schema" / "collection.schema.json").read_text(encoding="utf-8"))
    entry_schema = json.loads((repo_root / "schema" / "entry.schema.json").read_text(encoding="utf-8"))
    dimensions_cfg = json.loads((repo_root / "config" / "dimensions.json").read_text(encoding="utf-8"))
    valid_dimensions = {d["id"] for d in dimensions_cfg["dimensions"]}
    jurs_cfg = json.loads((repo_root / "config" / "jurisdictions.json").read_text(encoding="utf-8"))
    valid_jurs = {j["code"] for j in jurs_cfg["jurisdictions"]}

    collections_dir = repo_root / "data" / "collections"
    errors: list[str] = []
    warnings: list[str] = []
    today = dt.date.today()

    if not collections_dir.is_dir():
        return ["Missing data/collections/ directory"], warnings, {}

    collection_dirs = sorted(p for p in collections_dir.iterdir() if p.is_dir())
    if not collection_dirs:
        return ["No collections found under data/collections/"], warnings, {}

    total_entries = 0
    total_categories = 0
    seen_global_ids: dict[str, Path] = {}
    seen_urls: dict[str, tuple[str, Path]] = {}

    for col_dir in collection_dirs:
        col_id_dir = col_dir.name
        col_meta_path = col_dir / "collection.yaml"
        cats_path = col_dir / "categories.yaml"
        entries_dir = col_dir / "entries"

        if not col_meta_path.is_file():
            errors.append(f"[{col_id_dir}] missing collection.yaml")
            continue
        if not cats_path.is_file():
            errors.append(f"[{col_id_dir}] missing categories.yaml")
            continue
        if not entries_dir.is_dir():
            errors.append(f"[{col_id_dir}] missing entries/ directory")
            continue

        try:
            col_meta = load_yaml(col_meta_path)
        except YamlError as exc:
            errors.append(f"[{col_meta_path.relative_to(repo_root).as_posix()}] YAML parse error: {exc}")
            continue

        for err in validate_against_schema(col_meta, collection_schema):
            errors.append(f"[{col_meta_path.relative_to(repo_root).as_posix()}] {err}")

        if not isinstance(col_meta, dict):
            continue
        if col_meta.get("id") != col_id_dir:
            errors.append(f"[{col_id_dir}] collection id {col_meta.get('id')!r} does not match folder name")
        if col_meta.get("jurisdiction") not in valid_jurs:
            errors.append(f"[{col_id_dir}] unknown jurisdiction {col_meta.get('jurisdiction')!r}")
        for dim in col_meta.get("dimensions", []):
            if dim not in valid_dimensions:
                errors.append(f"[{col_id_dir}] unknown dimension {dim!r}")
        valid_scopes = set(col_meta.get("coverage_scopes", []))

        try:
            cats_data = load_yaml(cats_path)
        except YamlError as exc:
            errors.append(f"[{cats_path.relative_to(repo_root).as_posix()}] YAML parse error: {exc}")
            continue

        if not isinstance(cats_data, dict) or not isinstance(cats_data.get("categories"), list):
            errors.append(f"[{cats_path.relative_to(repo_root).as_posix()}] expected mapping with 'categories' list")
            continue

        valid_categories: set[str] = set()
        for cat in cats_data["categories"]:
            if not isinstance(cat, dict):
                errors.append(f"[{col_id_dir}] category item must be a mapping")
                continue
            cid = cat.get("id")
            if not isinstance(cid, str) or not cid:
                errors.append(f"[{col_id_dir}] category missing string id")
                continue
            if cid in valid_categories:
                errors.append(f"[{col_id_dir}] duplicate category id {cid!r}")
            valid_categories.add(cid)
            if "dimension" in cat and cat["dimension"] not in valid_dimensions:
                errors.append(f"[{col_id_dir}/{cid}] unknown dimension {cat['dimension']!r}")
            for req_key in ("name", "short_name", "description", "order"):
                if req_key not in cat:
                    errors.append(f"[{col_id_dir}/{cid}] category missing {req_key!r}")
        total_categories += len(valid_categories)

        entry_files = sorted(entries_dir.rglob("*.yaml"))
        if not entry_files:
            errors.append(f"[{col_id_dir}] no entry YAML files found under entries/")
            continue

        for path in entry_files:
            rel = path.relative_to(repo_root).as_posix()
            try:
                entry = load_yaml(path)
            except YamlError as exc:
                errors.append(f"[{rel}] YAML parse error: {exc}")
                continue
            if not isinstance(entry, dict):
                errors.append(f"[{rel}] entry root must be a YAML mapping")
                continue

            for err in validate_against_schema(entry, entry_schema):
                errors.append(f"[{rel}] {err}")

            entry_id = entry.get("id")
            category = entry.get("category")
            if entry_id and entry_id != path.stem:
                errors.append(f"[{rel}] id {entry_id!r} does not match filename stem {path.stem!r}")
            if category and category not in valid_categories:
                errors.append(f"[{rel}] unknown category {category!r} for collection {col_id_dir!r}")
            if category and path.parent.name != category:
                errors.append(f"[{rel}] category {category!r} does not match parent folder {path.parent.name!r}")

            coverage = entry.get("coverage")
            if isinstance(coverage, dict):
                scope = coverage.get("scope")
                if scope and scope not in valid_scopes:
                    errors.append(f"[{rel}] coverage.scope {scope!r} not allowed in collection {col_id_dir!r}")

            if entry_id:
                global_key = f"{col_id_dir}:{entry_id}"
                if global_key in seen_global_ids:
                    errors.append(f"[{rel}] duplicate id {entry_id!r} (also in {seen_global_ids[global_key].relative_to(repo_root).as_posix()})")
                else:
                    seen_global_ids[global_key] = path

            url = entry.get("url")
            if isinstance(url, str):
                canon = canonicalize_url(url)
                if canon in seen_urls:
                    prev_id, prev_path = seen_urls[canon]
                    errors.append(
                        f"[{rel}] duplicate canonical URL {canon} (matches {prev_id!r} in {prev_path.relative_to(repo_root).as_posix()})"
                    )
                else:
                    seen_urls[canon] = (str(entry_id or path.stem), path)
                if url.startswith("http://"):
                    warnings.append(f"[{rel}] primary URL uses http:// rather than https://: {url}")
                for token in PLACEHOLDER_TOKENS:
                    if token in url:
                        warnings.append(f"[{rel}] URL contains placeholder token {token!r}: {url}")
                if check_urls:
                    code, msg = probe_url(url, timeout=timeout)
                    if code is None or code >= 400:
                        warnings.append(f"[{rel}] URL probe {code or 'ERR'} ({msg}): {url}")

            access = entry.get("access")
            pricing = entry.get("pricing")
            terms = entry.get("terms")
            if access in PAID_ACCESS_TYPES:
                if not isinstance(pricing, dict):
                    errors.append(f"[{rel}] access {access!r} requires a 'pricing' object")
                if not isinstance(terms, dict):
                    errors.append(f"[{rel}] access {access!r} requires a 'terms' object")

            for field_name, field_url in (
                ("pricing.pricing_url", pricing.get("pricing_url") if isinstance(pricing, dict) else None),
                ("terms.terms_url", terms.get("terms_url") if isinstance(terms, dict) else None),
            ):
                if not isinstance(field_url, str):
                    continue
                if field_url.startswith("http://"):
                    warnings.append(f"[{rel}] {field_name} uses http:// rather than https://: {field_url}")
                for token in PLACEHOLDER_TOKENS:
                    if token in field_url:
                        warnings.append(f"[{rel}] {field_name} contains placeholder token {token!r}: {field_url}")
                if check_urls:
                    code, msg = probe_url(field_url, timeout=timeout)
                    if code is None or code >= 400:
                        warnings.append(f"[{rel}] {field_name} probe {code or 'ERR'} ({msg}): {field_url}")

            last_verified = entry.get("last_verified")
            if isinstance(last_verified, str):
                lv = parse_iso_date(last_verified)
                if lv is None:
                    errors.append(f"[{rel}] invalid last_verified date {last_verified!r}")
                elif lv > today:
                    errors.append(f"[{rel}] last_verified date {last_verified!r} is in the future")
                elif (today - lv).days > 365:
                    warnings.append(f"[{rel}] last_verified date {last_verified!r} is older than 365 days")

            prov = entry.get("provenance")
            if isinstance(prov, dict) and isinstance(prov.get("added_date"), str):
                ad = parse_iso_date(prov["added_date"])
                if ad is None:
                    errors.append(f"[{rel}] invalid provenance.added_date {prov['added_date']!r}")
                elif ad > today:
                    errors.append(f"[{rel}] provenance.added_date {prov['added_date']!r} is in the future")

            total_entries += 1

    stats = {
        "collections": len(collection_dirs),
        "categories": total_categories,
        "entries": total_entries,
    }
    return errors, warnings, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate EyeEh-deep collections and entries.")
    parser.add_argument("--check-urls", action="store_true", help="Politely probe primary URLs over HTTP/HTTPS.")
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds when --check-urls is enabled.")
    args = parser.parse_args(argv)

    errors, warnings, stats = validate_all(REPO_ROOT, check_urls=args.check_urls, timeout=args.timeout)
    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        print(f"FAIL: {len(errors)} validation error(s), {len(warnings)} warning(s).", file=sys.stderr)
        return 1
    print(
        f"validate OK ({stats.get('collections', 0)} collection(s), "
        f"{stats.get('categories', 0)} categories, {stats.get('entries', 0)} entries, "
        f"{len(warnings)} warning(s))"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
