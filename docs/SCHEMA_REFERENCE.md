# Schema Reference

EyeEh-deep validates both **collections** and **entries** with JSON Schema Draft 2020-12 and zero-dependency Python checks (`scripts/validate.py`).

## Collection Schema (`schema/collection.schema.json`)

Every collection lives at:

```text
data/collections/<collection-id>/
  collection.yaml
  categories.yaml
  entries/<category-id>/<entry-id>.yaml
```

Required fields in `collection.yaml`:

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string | Lowercase kebab-case, 3–48 chars; must match folder name |
| `name` / `name_fr` | string | Bilingual collection titles |
| `summary` / `summary_fr` | string | Concise bilingual descriptions |
| `jurisdiction` | enum | `'CA'` or one of the 13 provincial/territorial codes (`BC`–`NU`). Quote `'ON'` in YAML so YAML 1.1 parsers do not coerce it to boolean `true`. |
| `dimensions` | list[enum] | One or more IDs from `config/dimensions.json` |
| `status` | enum | `active`, `beta`, `archived` |
| `coverage_scopes` | list[string] | Allowed `coverage.scope` values for entries inside this collection |
| `created_date` | string | ISO date `YYYY-MM-DD` |

Optional fields: `city`, `imported_from`, `maintainer`, `roadmap_doc`, `tags`.

## Entry Schema (`schema/entry.schema.json`)

Every entry lives at `data/collections/<collection>/entries/<category>/<id>.yaml`. Unknown keys are rejected (`additionalProperties: false`).

### Required Fields

| Field | Type | Constraints & Notes |
| --- | --- | --- |
| `id` | string | Lowercase kebab-case (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), 3–64 chars. **Must match filename without `.yaml`.** |
| `name` | string | 2–140 chars. Official or widely recognized title. |
| `category` | string | Must exist in the parent collection's `categories.yaml` and **match parent directory name**. |
| `entry_type` | list[enum] | >= 1 unique values (`dataset`, `web-app`, `simulation`, `digital-twin`, `point-cloud`, `mesh-model`, `3d-print`, `game-world`, `flight-sim`, `physical-model`, `video-timelapse`, `research-paper`, `source-code`, `platform`, `api-tiles`, `archive`, `document`, `audio-media`, `tool-library`, `registry`, `funding-program`, `legal-feed`, `open-data-portal`, `infrastructure-directory`, `open-textbook`, `museum-archive`, `language-resource`, `civic-tool`, `telemetry-feed`, `scientific-portal`). |
| `url` | string | Canonical `http://` or `https://` URL (prefer `https://`). Duplicate canonicalized URLs fail validation. |
| `summary` | string | 25–600 chars. Neutral, factual 1–3 sentence description. |
| `coverage` | object | `{ scope: <string>, area_notes?: string }`. `scope` must be in the parent collection's `coverage_scopes`. |
| `access` | enum | `free-open`, `free-account`, `freemium`, `paid-commercial`, `academic-request`, `in-person-free`, `in-person-ticketed`, `archived-offline`, `source-build-only`. |
| `status` | enum | `active`, `beta-wip`, `research-prototype`, `archived`, `static-snapshot`, `unknown`. |
| `last_verified` | string | ISO date `YYYY-MM-DD` (cannot be in the future). |
| `verification` | object | `{ method: <enum>, confidence: high\|medium\|low, notes?: string }`. |
| `provenance` | object | `{ discovered_via: <enum>, added_by: string, added_date: YYYY-MM-DD, social_posts?: [url] }`. |

### Optional Fields (Add Only When Verified)

`jurisdiction`, `city`, `creators`, `year_published`, `last_updated`, `repo_url`, `demo_url`, `related_urls`, `license`, `open_source`, `tech_stack`, `formats`, `data_sources`, `key_metrics`, `tags`, `notes`.
