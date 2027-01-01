# Pull Request Workflow

Designed so dozens of humans and AI agents can contribute across Canadian collections **in parallel without merge conflicts**.

## Step-by-Step Guide

### 1. Fork & Branch

```bash
git clone https://github.com/EnhancedHeuristics/EyeEh-deep
cd EyeEh-deep
git checkout -b add/<collection>-<entry-id>
```

Suggested branch prefixes:
- `add/<slug>` — adding one or more new entries
- `collection/<id>` — launching a new Canadian collection
- `update/<slug>` — enriching/correcting an existing entry
- `verify/<batch-name>` — re-verifying stale URLs / upgrading confidence scores
- `docs/<topic>` — improving playbooks, taxonomy, or docs
- `tooling/<topic>` — schema, validator, site builder, or workflow improvements

### 2. Add or Update YAML Files

- New entry: `data/collections/<collection>/entries/<category>/<id>.yaml`.
- Updating entry: edit its existing file in place.
- Moving category: `git mv` into the new category folder and update `category:`.
- Removing dead/duplicate entry: prefer `status: archived` + `access: archived-offline` for historically notable projects.

### 3. Validate Locally (Zero Third-Party Packages)

```bash
python3 scripts/validate.py
python3 scripts/validate.py --check-urls   # optional polite HTTPS probe
python3 scripts/build_catalog.py --check   # or --out-catalog <temp-dir>/catalog-preview.md
python3 scripts/build_site.py --check
python3 scripts/verify_repo.py
python3 -m unittest discover -s tests -v
```

### 4. Commit & Push

Use clear commit messages (`add: <entry-id>`, `collection: <id>`, `update: <entry-id>`, `verify: <scope>`, `docs: <scope>`). Note that `EnhancedHeuristics/EyeEh-deep` uses **64-character SHA-256 Git object format** (`Git 2.41+`).

### 5. Automated Checks

Every PR runs:
1. **`CI` (`.github/workflows/ci.yml`)**: `validate.py`, `build_catalog.py --check`, `build_site.py --check`, `verify_repo.py`, Zero-Worker assertions, and `unittest` (standard and `-O`).
2. **`CodeQL` (`.github/workflows/codeql.yml`)**: Python, Actions, and JavaScript/TypeScript static analysis.
