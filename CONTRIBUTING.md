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
python3 scripts/build_catalog.py --out-catalog /tmp/catalog-preview.md
python3 scripts/build_site.py --check
python3 scripts/verify_repo.py
python3 -m unittest discover -s tests -v
```

## Licensing & Non-Affiliation

By contributing, you agree that your metadata, schema, tooling, and documentation contributions are licensed under the repository's [Apache License 2.0](LICENSE). Third-party resources retain their own upstream licenses and copyrights.

EyeEh-deep is an independent public-interest project and is not affiliated with, endorsed by, or sponsored by the Government of Canada or any provincial, territorial, regional, or municipal government.
