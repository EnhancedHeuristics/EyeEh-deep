#!/usr/bin/env python3
"""Zero-dependency repository invariant verifier for EyeEh-deep (D1-D12)."""

from __future__ import annotations

from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.validate import validate_all

REQUIRED_ROOT_FILES = (
    ".gitattributes",
    ".gitignore",
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "NOTICE",
    "README.md",
    "SECURITY.md",
    "config/jurisdictions.json",
    "config/dimensions.json",
    "config/edge-plan.json",
    "schema/collection.schema.json",
    "schema/entry.schema.json",
    "scripts/lib/__init__.py",
    "scripts/lib/yaml_lite.py",
    "scripts/lib/schema_check.py",
    "scripts/validate.py",
    "scripts/build_catalog.py",
    "scripts/build_site.py",
    "scripts/verify_repo.py",
    "scripts/verify_live.py",
    "site/favicon.svg",
    "site/assets/css/deep.css",
    "site/assets/js/deep.js",
    ".github/workflows/ci.yml",
    ".github/workflows/codeql.yml",
    ".github/workflows/deploy-pages.yml",
)

NO_SCRIPT_HTML = frozenset({"404.html", "region-unavailable/index.html"})
EXPECTED_ASSET_VERSION = "5"
ALLOWED_SCRIPT_SRC_RE = re.compile(rf"^/assets/js/deep\.js\?v={EXPECTED_ASSET_VERSION}$")
INLINE_STYLE_TAG_RE = re.compile(r"<style(?:\s|>|/)", re.IGNORECASE)
INLINE_STYLE_ATTR_RE = re.compile(r"<[a-zA-Z][^>]*\s+style\s*=", re.IGNORECASE)
INLINE_EVENT_ATTR_RE = re.compile(r"<[a-zA-Z][^>]*\s+on[a-zA-Z]+\s*=", re.IGNORECASE)
UNSAFE_SINKS = (
    "innerHTML",
    "outerHTML",
    "insertAdjacentHTML",
    "document.write",
    "document.writeln",
    "createContextualFragment",
    "DOMParser",
)
EVAL_CALL_RE = re.compile(r"\beval\s*\(")
NEW_FUNCTION_RE = re.compile(r"\bnew\s+Function\b")
UNSAFE_SET_ATTR_RE = re.compile(
    r"\b(?:setAttribute\s*\(\s*|setAttributeNS\s*\(\s*[^,\n]+,\s*)['\"](?:on[a-zA-Z]+|style)['\"]",
    re.IGNORECASE,
)
S_MAXAGE_RE = re.compile(r"\bs-maxage=\d+", re.IGNORECASE)
UUID_RE = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    re.IGNORECASE,
)
HEX32_RE = re.compile(r"\b[0-9a-f]{32}\b", re.IGNORECASE)
URL_TOKEN_RE = re.compile(r"https?://\S+")
WORKFLOW_USES_RE = re.compile(r"^\s*(?:-\s*)?uses\s*:\s*(.+?)\s*$")
WORKFLOW_FULL_SHA_RE = re.compile(r"^[^@\s]+@(?:[0-9a-f]{40}|[0-9a-f]{64})$")
FORBIDDEN_TITLE_RE = re.compile(
    r"\b(?:" + "eng" + r"ineer\w*|ing" + r"[e\u00e9]nieur\w*|ing" + r"[e\u00e9]nierie\w*)",
    re.IGNORECASE,
)
FORBIDDEN_CROSS_ORG_RE = re.compile(r"\b(?:" + "titan" + r"hold|" + "titan" + r"holdca)\b", re.IGNORECASE)
CURRENCY_RE = re.compile(r"(?<!\\)(?<!`)\$(?=\d)")

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".wrangler", ".cf", "output", ".venv"}
BINARY_EXTS = {".png", ".ico", ".jpg", ".jpeg", ".gif", ".webp", ".woff2", ".pdf"}
MAX_SITE_FILES = 5000
MAX_SITE_FILE_BYTES = 5 * 1024 * 1024


class _ScriptTagCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.scripts: list[tuple[str, list[tuple[str, str | None]], str, bool]] = []
        self.unmatched_end_tags = 0
        self._in_script = False
        self._start_text = ""
        self._attrs: list[tuple[str, str | None]] = []
        self._body_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "script":
            self._in_script = True
            self._start_text = self.get_starttag_text() or ""
            self._attrs = list(attrs)
            self._body_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._body_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script":
            if self._in_script:
                self.scripts.append((self._start_text, self._attrs, "".join(self._body_parts), True))
                self._in_script = False
            else:
                self.unmatched_end_tags += 1


class _HeadingCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.levels: list[int] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.levels.append(int(tag[1]))


def _has_single_allowed_script(html: str) -> bool:
    lower = html.lower()
    if lower.count("<script") != 1 or lower.count("</script") != 1:
        return False
    parser = _ScriptTagCollector()
    parser.feed(html)
    parser.close()
    if parser.unmatched_end_tags != 0 or len(parser.scripts) != 1:
        return False
    start_text, attrs, body, closed = parser.scripts[0]
    if not closed or body != "" or len(attrs) != 2:
        return False
    (k0, v0), (k1, v1) = attrs
    if k0 != "src" or v0 is None or not ALLOWED_SCRIPT_SRC_RE.fullmatch(v0):
        return False
    if k1 != "defer" or v1 is not None:
        return False
    expected = f'<script src="{v0}" defer>'
    return start_text == expected and f"{expected}</script>" in html


def _parse_headers_blocks(headers_text: str) -> dict[str, list[str]]:
    blocks: dict[str, list[str]] = {}
    current_path: str | None = None
    for raw_line in headers_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw_line.startswith((" ", "\t")):
            if current_path is not None:
                blocks.setdefault(current_path, []).append(stripped)
        else:
            current_path = stripped
            blocks.setdefault(current_path, [])
    return blocks


def find_unescaped_currency(md_text: str) -> list[str]:
    hits: list[str] = []
    in_fence = False
    for line in md_text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        stripped = re.sub(r"`[^`]*`", "", line)
        for m in CURRENCY_RE.finditer(stripped):
            hits.append(stripped[max(0, m.start() - 5) : m.start() + 12])
    return hits


def verify_repo(repo_root: Path = REPO_ROOT) -> str:
    # 1. Required files
    for rel in REQUIRED_ROOT_FILES:
        if not (repo_root / rel).is_file():
            raise AssertionError(f"Missing required file: {rel}")

    # 2. D1 Zero-Worker & D2 deployment bounds
    site_dir = repo_root / "site"
    if (site_dir / "_worker.js").exists():
        raise AssertionError("Forbidden site/_worker.js found (D1)")
    if (site_dir / "functions").exists():
        raise AssertionError("Forbidden site/functions/ found (D1)")
    site_files = [p for p in sorted(site_dir.rglob("*")) if p.is_file()]
    if len(site_files) >= MAX_SITE_FILES:
        raise AssertionError(f"Too many site files ({len(site_files)} >= {MAX_SITE_FILES}) (D2)")
    for p in site_files:
        sz = p.stat().st_size
        if sz >= MAX_SITE_FILE_BYTES:
            raise AssertionError(f"Site file exceeds 5 MiB: {p.relative_to(site_dir).as_posix()} ({sz} bytes)")

    # 3. D9 SHA-256 Git check
    if (repo_root / ".git").exists():
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--show-object-format"],
            capture_output=True,
            text=True,
            check=True,
        )
        if proc.stdout.strip() != "sha256":
            raise AssertionError(f"Git object format must be sha256, got {proc.stdout.strip()!r} (D9)")

    # 4. Collections & entries schema validation
    val_errors, _val_warnings, val_stats = validate_all(repo_root)
    if val_errors:
        raise AssertionError(f"Catalog validation failed: {val_errors[0]}")

    # 5. Generated pages & API coverage (OpenAPI 3.1.0, Compare, Dimensions, Jurisdictions, Collections)
    dims_cfg = json.loads((repo_root / "config" / "dimensions.json").read_text(encoding="utf-8"))
    jurs_cfg = json.loads((repo_root / "config" / "jurisdictions.json").read_text(encoding="utf-8"))
    dimensions = dims_cfg["dimensions"]
    jurisdictions = jurs_cfg["jurisdictions"]

    for required_rel in ("compare/index.html", "dimensions/index.html", "v1/openapi.json"):
        if not (site_dir / required_rel).is_file():
            raise AssertionError(f"Missing generated artifact: site/{required_rel}")
    for d in dimensions:
        d_id = d["id"]
        if not (site_dir / f"dimensions/{d_id}/index.html").is_file():
            raise AssertionError(f"Missing dimension page: site/dimensions/{d_id}/index.html")
        if not (site_dir / f"v1/dimensions/{d_id}.json").is_file():
            raise AssertionError(f"Missing dimension API file: site/v1/dimensions/{d_id}.json")
    for j in jurisdictions:
        code = j["code"].lower()
        if not (site_dir / f"jurisdictions/{code}/index.html").is_file():
            raise AssertionError(f"Missing jurisdiction page: site/jurisdictions/{code}/index.html")
        if not (site_dir / f"v1/jurisdictions/{code}.json").is_file():
            raise AssertionError(f"Missing jurisdiction API file: site/v1/jurisdictions/{code}.json")
    for col_dir in sorted(p for p in (repo_root / "data" / "collections").iterdir() if p.is_dir()):
        cid = col_dir.name
        if not (site_dir / f"collections/{cid}/index.html").is_file():
            raise AssertionError(f"Missing collection page: site/collections/{cid}/index.html")
        if not (site_dir / f"v1/collections/{cid}.json").is_file():
            raise AssertionError(f"Missing collection API file: site/v1/collections/{cid}.json")

    openapi = json.loads((site_dir / "v1/openapi.json").read_text(encoding="utf-8"))
    if openapi.get("openapi") != "3.1.0":
        raise AssertionError(f"Expected OpenAPI 3.1.0, got {openapi.get('openapi')!r}")
    required_paths = {
        "/v1/catalog/index.json",
        "/v1/catalog/entries.json",
        "/v1/collections/{id}.json",
        "/v1/dimensions/{id}.json",
        "/v1/jurisdictions/{code}.json",
        "/v1/openapi.json",
        "/feeds/updates.xml",
    }
    missing_paths = required_paths - set((openapi.get("paths") or {}).keys())
    if missing_paths:
        raise AssertionError(f"OpenAPI spec missing required paths: {sorted(missing_paths)}")

    # 6. D5 Zero-XSS HTML + JS checks
    html_files = sorted(site_dir.rglob("*.html"))
    if not html_files:
        raise AssertionError("No HTML files found under site/")
    for html_path in html_files:
        rel = html_path.relative_to(site_dir).as_posix()
        html = html_path.read_text(encoding="utf-8")
        if INLINE_STYLE_TAG_RE.search(html):
            raise AssertionError(f"Inline <style> found in site/{rel} (D5)")
        if INLINE_STYLE_ATTR_RE.search(html):
            raise AssertionError(f"Inline style= attribute found in site/{rel} (D5)")
        if INLINE_EVENT_ATTR_RE.search(html):
            raise AssertionError(f"Inline on*= handler found in site/{rel} (D5)")
        if rel in NO_SCRIPT_HTML:
            if "<script" in html.lower() or "</script" in html.lower():
                raise AssertionError(f"Forbidden <script> tag in site/{rel} (D5)")
        elif not _has_single_allowed_script(html):
            raise AssertionError(
                f"site/{rel} must have exactly one deferred /assets/js/deep.js?v={EXPECTED_ASSET_VERSION} script tag (D5)"
            )
        hc = _HeadingCollector()
        hc.feed(html)
        hc.close()
        if not hc.levels or hc.levels[0] != 1:
            raise AssertionError(f"site/{rel} must start with an <h1> heading (D6)")
        for prev_lvl, next_lvl in zip(hc.levels, hc.levels[1:]):
            if next_lvl > prev_lvl + 1:
                raise AssertionError(
                    f"Heading level skip h{prev_lvl}->h{next_lvl} in site/{rel} (D6)"
                )

    js_text = (site_dir / "assets" / "js" / "deep.js").read_text(encoding="utf-8")
    for sink in UNSAFE_SINKS:
        if sink in js_text:
            raise AssertionError(f"Unsafe DOM sink {sink!r} found in deep.js (D5)")
    if EVAL_CALL_RE.search(js_text) or NEW_FUNCTION_RE.search(js_text):
        raise AssertionError("Unsafe eval/Function found in deep.js (D5)")
    if UNSAFE_SET_ATTR_RE.search(js_text):
        raise AssertionError("Unsafe setAttribute(on*/style) found in deep.js (D5)")

    # 7. _headers CSP, route coverage & RFC 9111 checks
    headers_text = (site_dir / "_headers").read_text(encoding="utf-8")
    if "'unsafe-inline'" in headers_text or "'unsafe-eval'" in headers_text or "'wasm-unsafe-eval'" in headers_text:
        raise AssertionError("Weak CSP directive found in site/_headers (D5)")
    if "script-src-attr 'none'" not in headers_text or "frame-ancestors 'none'" not in headers_text:
        raise AssertionError("Missing strict CSP directives in site/_headers (D5)")
    if S_MAXAGE_RE.search(headers_text) and "stale-while-revalidate" in headers_text.lower():
        raise AssertionError("Forbidden s-maxage alongside stale-while-revalidate in site/_headers (D7)")
    if "Cache-Control: private, no-store" not in headers_text:
        raise AssertionError("Missing private, no-store on /region-unavailable/ in site/_headers")

    header_blocks = _parse_headers_blocks(headers_text)
    for route in ("/dimensions/*", "/compare/*", "/v1/*", "/feeds/*"):
        if route not in header_blocks:
            raise AssertionError(f"Missing {route} rule in site/_headers")
    for cors_route in ("/v1/*", "/feeds/*"):
        lines = header_blocks[cors_route]
        if "Access-Control-Allow-Origin: *" not in lines:
            raise AssertionError(f"Missing Access-Control-Allow-Origin: * on {cors_route} in site/_headers")
        if "Cross-Origin-Resource-Policy: cross-origin" not in lines:
            raise AssertionError(f"Missing Cross-Origin-Resource-Policy: cross-origin on {cors_route} in site/_headers")
    for noscript_route in ("/404", "/404.html", "/region-unavailable/", "/region-unavailable/index.html"):
        lines = header_blocks.get(noscript_route) or []
        if not any("script-src 'none'" in ln for ln in lines):
            raise AssertionError(f"Missing script-src 'none' CSP override on {noscript_route} in site/_headers (D5)")

    # 8. sitemap.xml & Atom feed checks
    sitemap_root = ET.fromstring((site_dir / "sitemap.xml").read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {el.text.strip() for el in sitemap_root.findall("sm:url/sm:loc", ns) if el.text}
    expected_locs = {
        "https://deep.eyeeh.ca/"
        if p.relative_to(site_dir).as_posix() == "index.html"
        else f"https://deep.eyeeh.ca/{p.relative_to(site_dir).as_posix().removesuffix('index.html')}"
        for p in html_files
        if p.relative_to(site_dir).as_posix() not in NO_SCRIPT_HTML
    }
    if locs != expected_locs:
        raise AssertionError(f"sitemap.xml mismatch: extra={locs - expected_locs}, missing={expected_locs - locs}")

    atom_root = ET.fromstring((site_dir / "feeds" / "updates.xml").read_text(encoding="utf-8"))
    atom_ns = {"a": "http://www.w3.org/2005/Atom"}
    atom_entries = atom_root.findall("a:entry", atom_ns)
    if not atom_entries:
        raise AssertionError("Atom feed has zero entries")
    for ae in atom_entries:
        s_el = ae.find("a:summary", atom_ns)
        if s_el is None or s_el.attrib.get("type") != "text":
            raise AssertionError("Atom entry summary must have type='text' (D5)")

    # 9. GitHub workflows full-SHA pin check
    for wf in sorted((repo_root / ".github" / "workflows").glob("*.yml")):
        for line_no, line in enumerate(wf.read_text(encoding="utf-8").splitlines(), start=1):
            m = WORKFLOW_USES_RE.match(line)
            if not m:
                continue
            ref = m.group(1).split("#", 1)[0].strip().strip('"').strip("'")
            if not WORKFLOW_FULL_SHA_RE.fullmatch(ref):
                raise AssertionError(f"{wf.name}:{line_no} action not pinned by full SHA: {ref!r} (D9)")

    # 10. Repo-wide UTF-8 BOM, LF, currency, UUID/HEX32, and D12 checks
    for path in sorted(repo_root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts) or not path.is_file():
            continue
        if path.suffix.lower() in BINARY_EXTS:
            continue
        raw = path.read_bytes()
        rel = path.relative_to(repo_root).as_posix()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise AssertionError(f"UTF-8 BOM found in {rel} (D9)")
        if b"\r" in raw:
            raise AssertionError(f"CRLF/CR line ending found in {rel} (D9)")
        text = raw.decode("utf-8")
        if FORBIDDEN_TITLE_RE.search(text):
            raise AssertionError(f"Forbidden protected title term found in {rel} (D12)")
        if FORBIDDEN_CROSS_ORG_RE.search(text):
            raise AssertionError(f"Forbidden cross-org reference found in {rel}")
        if path.suffix.lower() == ".md":
            hits = find_unescaped_currency(text)
            if hits:
                raise AssertionError(f"Unescaped currency in {rel}: {hits[:3]}")
        if not rel.startswith(".github/workflows/"):
            scrub = (
                URL_TOKEN_RE.sub("", text)
                if (rel == "README.md" or rel.startswith(("data/collections/", "docs/CATALOG.md", "site/")))
                else text
            )
            if UUID_RE.search(scrub):
                raise AssertionError(f"Raw UUID found in {rel} (D9)")
            if HEX32_RE.search(scrub):
                raise AssertionError(f"Raw 32-char hex ID found in {rel} (D9)")

    return (
        f"verify_repo OK ({val_stats['collections']} collection(s), "
        f"{val_stats['categories']} categories, {val_stats['entries']} entries, "
        f"{len(html_files)} HTML pages, {len(site_files)} site files, OpenAPI 3.1.0, "
        f"sha256 git, Zero-XSS, CSP, D1-D12 clean)"
    )


def main() -> int:
    try:
        summary = verify_repo(REPO_ROOT)
    except (AssertionError, ValueError, ET.ParseError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
