# EyeEh-deep Operating Invariants (`D1`–`D12`) & Contributor Rules

Every human contributor, maintainer, and automated AI agent working on **EyeEh-deep** (`https://github.com/EnhancedHeuristics/EyeEh-deep`, live at `https://deep.eyeeh.ca`) MUST uphold these 12 invariants without exception:

1. **`D1` — Zero-Worker Pure-Static Read Plane:**
   - `deep.eyeeh.ca` is served from pure-static Cloudflare Pages project `eyeeh-deep` (`site/`), with **zero** `_worker.js`, **zero** `functions/` directories, **zero** Cloudflare Workers, **zero** D1 databases, **zero** R2 buckets, and **zero** Cloudflare Crons.
   - Public static JSON API (`/v1/*`), JSON Schemas (`/v1/schemas/*`), and Atom feed (`/feeds/updates.xml`) are generated deterministically at build time and served directly from Pages.

2. **`D2` — Free-Tier Deployment Bounds:**
   - Keep Cloudflare Pages deployments strictly below `5,000` files and `5 MiB` per file.
   - Never commit binary model dumps, point clouds, large archives, or raw scraped HTML; index canonical external links and verified metadata only.

3. **`D3` — Multi-Collection Schema & Honest Provenance:**
   - Organize content into modular collections under `data/collections/<collection-id>/` (`collection.yaml`, `categories.yaml`, and `entries/<category>/<id>.yaml`).
   - Every collection validates against `schema/collection.schema.json`; every entry validates against `schema/entry.schema.json` plus its parent collection's `categories.yaml` and `coverage_scopes`.
   - Record honest `verification.method` (`hands-on-tested`, `fetched-page`, `github-api`, `search-snippet`, `community-report`), `verification.confidence`, and `provenance.discovered_via`. Never invent URLs, metrics, dates, or licenses.

4. **`D4` — Polite HTTPS Link Verification:**
   - Optional link checks (`scripts/validate.py --check-urls`) use HTTPS-preferred requests with `User-Agent: EyeEh-DeepLinkCheck/1.0 (+https://deep.eyeeh.ca)` and conservative timeouts; bot-block status codes are reported as warnings rather than bypassing protections.

5. **`D5` — Zero-XSS Output Pipeline (`E7`/`G5` Parity):**
   - Pure-static HTML with a single deferred `/assets/js/deep.js?v=5` module on interactive pages (`0` `<script>` tags on `404.html` and `region-unavailable/index.html`).
   - Zero inline `<script>`, `<style>`, `style=`, or `on*=` attributes.
   - JavaScript uses `textContent` / `createElement` exclusively — zero `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, or `new Function`.
   - Strict CSP with zero `'unsafe-inline'`, `'unsafe-eval'`, or `'wasm-unsafe-eval'`.
   - Atom `<summary type="text">` only (no raw `CDATA` or HTML).

6. **`D6` — Bilingual EN/FR, WCAG 2.2 AA & Theming:**
   - Provide an EN/FR language switcher (`data-en` / `data-fr`), light/dark/system 3-state theme toggle synced with `<meta name="color-scheme">`, semantic landmarks (`<header>`, `<nav>`, `<main>`, `<search>`, `<footer>`), skip links, sequential headings, and WCAG 2.2 AA contrast.

7. **`D7` — `eyeeh.ca` Zone WAF, Cache & SSL Harmony (`E8`/`G7` Parity):**
   - Single-level subdomain `deep.eyeeh.ca` for Free Universal SSL coverage.
   - Respect the Cloudflare Free-plan 5-rule custom WAF cap on the `eyeeh.ca` zone (`ceh_waf_1..5`).
   - Enforce Canada-only access via `ceh_waf_5` + `ceh_rw_eyeeh_geo_notice` + `/region-unavailable/` (exempting `/region-unavailable/`, `/assets/css/deep.css`, `/favicon.svg`, `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/.well-known/security.txt`, and `/cdn-cgi/*`).
   - **Never** combine `s-maxage` with `stale-while-revalidate` (RFC 9111 §4.2.4).
   - Always back up live zone rulesets before any zone mutation.

8. **`D8` — Privacy & Non-PII Hygiene:**
   - Zero user accounts, zero tracking cookies, zero advertising SDKs, and zero personal contact info scraped into entries.
   - Use cookieless Cloudflare Web Analytics only (when enabled). Link to `https://eyeeh.ca/privacy/`.

9. **`D9` — Zero Raw IDs, SHA-256 Git & Supply-Chain Hygiene (`E11`/`G9` Parity):**
   - Zero raw Cloudflare UUIDs or 32-character hex IDs committed in repo config/code/docs.
   - 64-character SHA-256 Git object format (`Git 2.41+`).
   - All GitHub Actions `uses:` references pinned to full 40-character or 64-character commit SHAs.
   - BOM-free UTF-8 encoding with LF (`\n`) line endings across all text files.

10. **`D10` — Conflict-Free Human & AI-Agent PR Workflow:**
    - One resource = one YAML file at `data/collections/<collection>/entries/<category>/<id>.yaml`.
    - Filename stem MUST match `id` (lowercase kebab-case, 3–64 chars); parent directory MUST match `category`.
    - Do **not** manually edit generated files (`docs/CATALOG.md`, `README.md` snapshot block, or `site/`) in entry-only PRs when CI auto-rebuilds them — or rebuild cleanly with `scripts/build_catalog.py` and `scripts/build_site.py` when landing full-stack PRs.
    - Prefer `status: archived` + `access: archived-offline` for historically notable retired resources instead of deleting history.

11. **`D11` — Non-Affiliation & Public Contact Policy:**
    - Display an explicit non-affiliation disclaimer: EyeEh-deep is an independent public-interest project and is not affiliated with, endorsed by, or sponsored by the Government of Canada, any provincial/territorial/municipal government, or any indexed third-party creator.
    - Public contact: `+1 (437) 332-1211` (Telegram `TitanHoldCA` / Signal) and `security@enhancedheuristics.ca` only.

12. **`D12` — Protected Title Restriction:**
    - Never refer to Andrew Paolucci (or use the legally protected Canadian title or any compound/French variant anywhere in repository copy, docs, code, comments, or metadata). Enforced automatically by `scripts/verify_repo.py`.

---

## Quick Workflow for Contributors & AI Agents

1. Inspect [`config/dimensions.json`](config/dimensions.json), [`config/jurisdictions.json`](config/jurisdictions.json), existing collections under `data/collections/`, and [`docs/ROADMAP.md`](docs/ROADMAP.md).
2. Read [`docs/TAXONOMY.md`](docs/TAXONOMY.md) and [`docs/AI_RESEARCH_PLAYBOOK.md`](docs/AI_RESEARCH_PLAYBOOK.md) for scope and verification standards.
3. Add or update one YAML file per resource at `data/collections/<collection>/entries/<category>/<id>.yaml`.
4. Run zero-dependency offline validation:
   ```bash
   python3 scripts/validate.py
   python3 scripts/build_catalog.py --check
   python3 scripts/build_site.py --check
   python3 scripts/verify_repo.py
   python3 -m unittest discover -s tests -v
   ```
5. Never invent URLs, dates, licenses, or metrics. Put social discovery threads (X, Reddit, Bluesky, YouTube, LinkedIn) in `provenance.social_posts` and link the canonical project URL in `url`.
