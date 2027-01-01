# Multi-Frontier Public-Readiness & Security Audit — `EyeEh-deep`

| Field | Value |
| --- | --- |
| **Repository** | `EnhancedHeuristics/EyeEh-deep` (`https://deep.eyeeh.ca`) |
| **Visibility & License** | Public · Apache License 2.0 |
| **Audit Date** | `2027-01-01` |
| **Baseline SHA-256 OID** | `191beef8bf21ce0d4702845ebbf8f80e50c7311e226eb4d7232cf3a7cc7d15f4` |
| **Participating Models** | `stream-carbon` (Security/CI/Segregation), `stream-neon` (Architecture/Tests/Contracts), `stream-hydrogen` (Public Visibility/Docs/Wikis), `stream-helium` (Static-Web CSP/A11y/SEO/EN-FR/Hygiene/Legal) |
| **Scope** | Repository + companion wiki `wikis/EyeEh-deep.wiki` |

---

## 1. Per-Model Findings & Remediation Status

### 1.1 `stream-carbon` — Security, Hardening, Org Segregation & CI/Workflows

| ID | Severity | Location | Finding | Status |
| --- | :---: | --- | --- | --- |
| `CARBON-DEEP-01` | P1 | `scripts/build_site.py:278`, `AGENTS.md:56`, `README.md:90`, `SECURITY.md:13`, 220 `site/**/*.html`, `wikis/EyeEh-deep.wiki` | Public `<legacy-handle>` leak propagated across all 220 generated HTML pages, docs, and companion wiki (`Roadmap-and-Governance.md:64`, `_Footer.md:1`). | **FIXED** — Replaced with `+1 (437) 332-1211 (Signal / Telegram)` / `Enhanced Heuristics`, regenerated `site/` (284 artifacts), and scrubbed `wikis/EyeEh-deep.wiki`. |
| `CARBON-DEEP-02` | P1 | `.github/workflows/deploy-pages.yml` | Unlocked `npx --yes wrangler@4.173.1` executed with production `CLOUDFLARE_API_TOKEN` in `env:`. | **FIXED** — Split into an isolated, secret-free install step (`NPM_CONFIG_IGNORE_SCRIPTS: "true"`, `${RUNNER_TEMP}/wrangler-bin`, `--ignore-scripts`) and a deploy step calling `${RUNNER_TEMP}/wrangler-bin/node_modules/.bin/wrangler`. |
| `CARBON-DEEP-03` | P2 | `site/assets/js/deep.js:251`, `.gitignore`, `scripts/validate.py:65`, `scripts/verify_live.py:146` | Missing `AbortSignal.timeout` on frontend `fetch()`, incomplete `.gitignore`, and missing explicit `TLSVersion.TLSv1_2` floor in Python HTTP calls. | **FIXED** — Added `AbortSignal.timeout(15000)` guard in `deep.js`, added `.env*`/`.dev.vars*`/`*.pem`/`*.key`/`node_modules/` to `.gitignore`, and enforced `ssl.TLSVersion.TLSv1_2` in `validate.py` and `verify_live.py`. |
| `CARBON-DEEP-04` | P3 | `.github/workflows/auto-assign-issue.yml`, `scripts/verify_repo.py` | Missing `auto-assign-issue.yml` and cross-org guard in `verify_repo.py`. | **FIXED** — Added `auto-assign-issue.yml` pinned to `64`-char SHA-256 `0919cb1b70ffc3b64c9149d931772dbd218f1a68af4cc96ebca86e85c53b5c95` and added `FORBIDDEN_CROSS_ORG_RE` to `scripts/verify_repo.py`. |

### 1.2 `stream-neon` — Architecture, Tests, Validators & Cross-Repo Contracts

| ID | Severity | Location | Finding | Status |
| --- | :---: | --- | --- | --- |
| `NEON-P2-11` | P2 | `scripts/build_site.py:278`, `AGENTS.md:56`, `README.md:90`, `SECURITY.md:13`, 220 HTML files | Legacy `Telegram <legacy-handle>` handle across 224 tracked files. | **FIXED** — Replaced and rebuilt all 220 HTML pages. |
| `NEON-P3-12` | P3 | `scripts/build_site.py` (2,088 LOC), `CLAUDE.md` | Monolithic generator script and repo-unique `CLAUDE.md`. | **DEFERRED** — Non-blocking maintenance refactor; offline tests and determinism checks pass cleanly. |

### 1.3 `stream-hydrogen` — Public Visibility, Docs, Onboarding, Branding & Wiki

| ID | Severity | Location | Finding | Status |
| --- | :---: | --- | --- | --- |
| `HYD-P2-01` | P2 | `docs/PR_WORKFLOW.md:10,34`, `CONTRIBUTING.md:40` | `.git` suffix on clone URL and Unix-only `/tmp/catalog-preview.md` path. | **FIXED** — Removed `.git` suffix and showed cross-platform `--check` / `<temp-dir>`. |
| `HYD-P2-02` | P2 | `README.md:90`, `SECURITY.md:13`, `scripts/build_site.py:278` | `<legacy-handle>` Telegram branding across repo and site. | **FIXED** — Replaced and rebuilt `site/`. |
| `HYD-P2-03` | P2 | `README.md:4`, `CONTRIBUTING.md:15` | `adpaolucci/toronto-3d-index` attribution in banner. | **VERIFIED CLEAN** — Accurate historical provenance matching `NOTICE:7-9` (MIT import credit). |
| `HYD-WIKI-01` | P0/P1/P2 | `wikis/EyeEh-deep.wiki/*.md` | `_Footer.md` linked `https://<legacy-domain>`; `Roadmap-and-Governance.md:64` named `<legacy-org>`; missing Alpha banner on `Home.md`; backtick `\$` in `Contributing-...md`. | **FIXED** — Scrubbed all `<legacy-org>`/`<legacy-handle>` refs, added Alpha banner on `Home.md`, fixed backtick `\$`, and updated `_Footer.md` copyright to `2026-2027`. |

### 1.4 `stream-helium` — Static-Web Strict CSP, A11y, SEO, EN/FR, File Hygiene & Legal

| ID | Severity | Location | Finding | Status |
| --- | :---: | --- | --- | --- |
| `HEL-HYG` | — | Repo root (`git ls-files`) | `sha256` 64-char OID, `core.autocrlf=false`, `.gitattributes` present, 1,753 tracked files, 0 BOM/CRLF/lCR/noNL/badUTF8/stray. | **VERIFIED CLEAN** |
| `HEL-CSP-I18N` | — | `site/` (220 HTML, 1 JS, `site/_headers`) | Zero forbidden files, zero inline scripts/styles/`on*` handlers, zero JS DOM sinks; **220/220** HTML pages have **34,499/34,499** paired `data-en`/`data-fr` attributes (`0` untranslated strings > 25 chars). | **VERIFIED CLEAN** |
| `HEL-P2-01` | P2 | `LICENSE:189`, `NOTICE:2`, `scripts/build_site.py` | Stale `2026` copyright year. | **FIXED** — Updated to `2026-2027 Andrew D. Paolucci / EnhancedHeuristics.ca`. |
| `HEL-P2-02` | P2 | `scripts/build_site.py:278`, 220 HTML pages | `<legacy-handle>` Telegram handle. | **FIXED** — Replaced and rebuilt `site/`. |
| `HEL-P2-03` | P2 | `site/**/*.html`, `site/sitemap.xml` | Missing `og:title`/`og:description`/`og:image` and sitemap `<lastmod>`. | **DEFERRED** — Non-blocking SEO enhancement for follow-up release polish. |
| `HEL-P3-01` | P3 | `site/robots.txt`, `site/**/*.html` | Optional `Content-Signal` parity and `lang="en-CA"`. | **DEFERRED** — Minor consistency polish. |

---

## 2. Post-Edit Verification Outputs

| Command | Exit | Summary |
| --- | ---: | --- |
| `scripts/build_site.py` | `0` | `Built 284 static site/API/feed artifacts under site/.` |
| `scripts/verify_repo.py` | `0` | `verify_repo OK (27 collection(s), 156 categories, 1371 entries, 220 HTML pages, 287 site files, OpenAPI 3.1.0, sha256 git, Zero-XSS, CSP, D1-D12 clean)` |
| `python -O -m unittest discover -s tests` | `0` | `Ran 12 tests in 12.263s — OK` |
| `bun test tests/js/deep.test.mjs` | `0` | `6 pass, 0 fail` |

---

## 3. Public-Visibility Readiness Rubric

| Criterion | Status | Evidence |
| --- | :---: | --- |
| Git SHA-256 (64-char) & BOM-free LF hygiene | PASS | `verify_repo.py` + `core.autocrlf=false` + `.gitattributes` |
| Complete segregation from `<legacy-org>` | PASS | `0` unauthorized hits; `FORBIDDEN_CROSS_ORG_RE` enforced |
| Protected title compliance (Andrew D. Paolucci) | PASS | `0` violations enforced by `FORBIDDEN_TITLE_RE` |
| Governance files (`README`, `LICENSE`, `NOTICE`, `SECURITY`, `CONTRIBUTING`) | PASS | All present at repo root (`2026-2027` Apache-2.0) |
| Strict CSP, Zero-XSS & EN/FR parity | PASS | 220/220 HTML pages, 34,499/34,499 paired EN/FR strings |
| Deploy pipeline supply-chain isolation | PASS | Secret-free isolated `wrangler` install (`NPM_CONFIG_IGNORE_SCRIPTS=true`) |
| Offline test & static verification suites green | PASS | `verify_repo=0`, `12/12` Python `-O`, `6/6` JS |
| Companion wiki parity (`wikis/EyeEh-deep.wiki`) | PASS | `0` `<legacy-org>` hits; Alpha banner present |
