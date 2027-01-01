# Contributing to EyeEh-deep

Thank you for helping build **EyeEh-deep** (`https://deep.eyeeh.ca`), a layered, multi-dimensional public repository for open content related to Canada. Contributions are welcome from **people** and **AI research/coding agents** alike.

## Two Ways to Add Content

### 1. Add or Update an Entry in an Existing Collection

Add one YAML file per resource under:

```text
data/collections/<collection-id>/entries/<category-id>/<entry-id>.yaml
```

For example, the first collection is **`toronto-3d`** (imported from `adpaolucci/toronto-3d-index`), covering 3D models, interactive web maps, digital twins, simulations, LiDAR/point clouds, historical reconstructions, PATH/underground maps, 3D-printable assets, game worlds, physical scale models, and AEC platforms of Toronto, Ontario, Canada.

### 2. Propose a New Canadian Open-Content Collection

To launch a new regional, civic, cultural, heritage, or thematic collection (e.g., `vancouver-3d`, `montreal-3d`, `ottawa-3d`, `canada-heritage-3d`, `canada-open-archives`):

1. Create `data/collections/<new-id>/collection.yaml` matching [`schema/collection.schema.json`](schema/collection.schema.json).
2. Create `data/collections/<new-id>/categories.yaml` with bilingual EN/FR names and primary dimension mappings from [`config/dimensions.json`](config/dimensions.json).
3. Add at least 3 verified entries under `data/collections/<new-id>/entries/<category>/<entry-id>.yaml`.
4. Validate locally with `python3 scripts/validate.py` and open a PR explaining the collection's scope and curation criteria.

## Quality Bar

- **Primary URLs first:** Link to the canonical project, dataset, repo, or download page — never link-shorteners, SEO blogs, or pure screenshot posts. Put discovery posts in `provenance.social_posts`.
- **Honest verification metadata:** Label `verification.method` (`hands-on-tested`, `fetched-page`, `github-api`, `search-snippet`, `community-report`) and `verification.confidence` honestly.
- **No fabricated fields:** Omit unknown optional fields (`license`, `year_published`, `key_metrics`) instead of guessing.
- **Conflict-free data PRs:** Do **not** manually edit `docs/CATALOG.md` or `README.md` in entry-only PRs. Use [`docs/PR_WORKFLOW.md`](docs/PR_WORKFLOW.md).
- **Zero-XSS & Privacy:** Never embed HTML, scripts, personal emails, private invite tokens, or pirated/copyright-infringing rips.
- **Protected title rule (`D12`):** See [`AGENTS.md`](AGENTS.md).

## Local Validation (Zero Third-Party Dependencies)

```bash
python3 scripts/validate.py
python3 scripts/validate.py --check-urls   # optional polite HTTPS reachability probe
python3 scripts/build_catalog.py --check   # or --out-catalog <temp-dir>/catalog-preview.md
python3 scripts/build_site.py --check
python3 scripts/verify_repo.py
python3 -O -m unittest discover -s tests -v
node --test tests/js/deep.test.mjs
```

## Pure-Static Web, Client JS & Python Verifier Best Practices

- **100% Pure-Static Cloudflare Pages (`D1`/`D2`):** `site/` deploys to pure-static Cloudflare Pages with zero `_worker.js`, zero `wrangler.*`, zero Pages Functions (`functions/`), zero Workers/D1/R2/Crons, strictly `< 5,000` files, and `< 5 MiB` per file.
- **Strict CSP & Trusted Types Report-Only (`site/_headers`):** Enforce zero `'unsafe-inline'`, `'unsafe-eval'`, or `'wasm-unsafe-eval'`, keep `script-src-attr 'none'`, `object-src 'none'`, `frame-ancestors 'none'`, `base-uri 'none'`, and `Content-Security-Policy-Report-Only: require-trusted-types-for 'script'; trusted-types 'none'`, lock `404.html` and `/region-unavailable/` to `script-src 'none'`, and follow RFC 9111 caching (never combining `s-maxage` with `stale-while-revalidate`).
- **Single-Script Client JS & DOM-Sink Bans (`D5`):** Interactive HTML pages load a single deferred `/assets/js/deep.js?v=5` module (`0` `<script>` tags on `404.html` and `region-unavailable/index.html`; zero inline `<script>`, `<style>`, `style=`, or `on*=` attributes). `site/assets/js/deep.js` must use `textContent` and `createElement` exclusively — `scripts/verify_repo.py` bans `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `document.writeln`, `createContextualFragment`, `DOMParser`, `eval`, `new Function`, and `setAttribute('on*'|'style')`. Run `node --test tests/js/deep.test.mjs` locally and target **Biome** or **Oxlint** static JS linting in CI.
- **HTML, CSS & Python Verifier Standards:** Run `py scripts/verify_repo.py` (or `python3 scripts/verify_repo.py`) and `python -O` (`py -O -m unittest discover -s tests -v`) so runtime guards never depend on stripped `assert` statements, maintaining BOM-free UTF-8 with Unix LF (`\n`). Target CI quality gates add The Nu Html Checker (`vnu`) or `HTMLHint` for HTML5/ARIA validation, **Stylelint** (`stylelint-config-standard`) for `site/assets/css/deep.css`, **`ruff`** (`ruff check` + `ruff format --check`) for `scripts/` and `tests/`, and **`zizmor`** static workflow auditing across `.github/workflows/*.yml` (with full-SHA action pins and SHA-256 Git per `D9`).

## Licensing & Non-Affiliation

By contributing, you agree that your metadata, schema, tooling, and documentation contributions are licensed under the repository's [Apache License 2.0](LICENSE). Third-party resources retain their own upstream licenses and copyrights.

EyeEh-deep is an independent public-interest project and is not affiliated with, endorsed by, or sponsored by the Government of Canada or any provincial, territorial, regional, or municipal government.
