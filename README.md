# EyeEh-deep

> [!WARNING]
> **Status: Alpha — Active Development.** `EyeEh-deep` (`https://deep.eyeeh.ca`) is a pure-static, Canada-only public repository for layered, multi-dimensional open content related to Canada. Collection #1 (`toronto-3d`) is imported from [`adpaolucci/toronto-3d-index`](https://github.com/adpaolucci/toronto-3d-index).

**EyeEh-deep** organizes Canadian open content into modular, schema-validated **collections** — starting with the **Toronto 3D Index** (`84` resources across `11` categories) — with conflict-free one-YAML-per-entry pull-request workflows for both humans and AI research/coding agents.

- **Live Explorer (Canada-only):** [https://deep.eyeeh.ca](https://deep.eyeeh.ca)
- **Static JSON API:** `https://deep.eyeeh.ca/v1/catalog/index.json` · `https://deep.eyeeh.ca/v1/catalog/entries.json`
- **Atom Feed:** `https://deep.eyeeh.ca/feeds/updates.xml`
- **Companion Ecosystem:** [EyeEh Status (`eyeeh.ca`)](https://eyeeh.ca) · [EyeEh GovData (`govdata.eyeeh.ca`)](https://govdata.eyeeh.ca)

## Repository Snapshot

<!-- CATALOG:START -->
> **Collections:** `19` · **Jurisdictions:** `14/14` · **Indexed resources:** `585` · **Free/Open:** `531` · **Open Source:** `87` · **High-confidence verified:** `560` · **Last verified:** `2026-12-29`

| Collection | Jurisdiction | Entries | Free/Open | Open Source | Highlights |
| --- | --- | ---: | ---: | ---: | --- |
| [Canada Federal & Pan-Canadian Open Geospatial](docs/CATALOG.md#col-canada-open-deep) (`canada-open-deep`) | `CA` | 31 | 31 | 5 | [Archives Canada](https://archivescanada.ca/), [ArcticDEM (Polar Geospatial Center)](https://www.pgc.umn.edu/data/arcticdem/), *+29 more* |
| [Canadian Corporate Registries, Regulators & Legal Intelligence](docs/CATALOG.md#col-canada-legal-registries) (`canada-legal-registries`) | `CA` | 68 | 59 | 2 | [AGCO Alcohol, Gaming & Cannabis Public Search](https://www.agco.ca/), [Alberta Corporate Registry — Find Corporation Details](https://www.alberta.ca/find-corporation-details), *+66 more* |
| [Canadian Digital Infrastructure, Telecom, Energy & Space](docs/CATALOG.md#col-canada-digital-infrastructure) (`canada-digital-infrastructure`) | `CA` | 50 | 50 | 4 | [5C Data Centers (5C Group)](https://www.5c.ai/), [AESO — Alberta Grid & Connection Queue](https://www.aeso.ca/), *+48 more* |
| [Canadian Open Government Data Portals & Flagship Datasets](docs/CATALOG.md#col-canada-govdata-portals) (`canada-govdata-portals`) | `CA` | 18 | 18 | 1 | [Bank of Canada Valet & RPAA APIs](https://www.bankofcanada.ca/valet/docs), [BC Data Catalogue](https://catalogue.data.gov.bc.ca/), *+16 more* |
| [Canadian Public Funding, Grants & R&D Tax Credits](docs/CATALOG.md#col-canada-public-funding) (`canada-public-funding`) | `CA` | 50 | 50 | 1 | [ACOA (Atlantic Canada RDA)](https://www.canada.ca/en/atlantic-canada-opportunities.html), [Alberta Innovates (Vouchers, AICE, Digital Health & AI)](https://albertainnovates.ca/), *+48 more* |
| [Alberta, Calgary & Edmonton 3D Index](docs/CATALOG.md#col-alberta-calgary-edmonton-3d) (`alberta-calgary-edmonton-3d`) | `AB` | 32 | 29 | 6 | [AGS 3D Property Models of Alberta](https://ags.aer.ca/our-science/geological-framework/3d-property-modelling), [AGS Dinosaur Provincial Park Campground in Minecraft](https://ags.aer.ca/public-geoscience/dinosaur-provincial-park-campground-minecraft), *+30 more* |
| [BC & Vancouver 3D Index](docs/CATALOG.md#col-bc-vancouver-3d) (`bc-vancouver-3d`) | `BC` | 28 | 26 | 9 | [BC Trail Islands LiDAR Point Cloud Sample](https://github.com/fatiando-data/british-columbia-lidar), [BC Wildfire Pre-Fire LiDAR Structure & Burn Severity](https://github.com/seidumohammed/wildfire-lidar-severity), *+26 more* |
| [Manitoba & Winnipeg 3D, Geospatial & Heritage Index](docs/CATALOG.md#col-manitoba-winnipeg-3d) (`manitoba-winnipeg-3d`) | `MB` | 25 | 25 | 3 | [Aerial Photogrammetry Point Cloud Time Series (Future Elements Studio)](https://festudio.ca/research/pointcloud), [Archives of Manitoba](https://www.gov.mb.ca/chc/archives/), *+23 more* |
| [New Brunswick Open & Geospatial Index](docs/CATALOG.md#col-new-brunswick-open-deep) (`new-brunswick-open-deep`) | `NB` | 18 | 18 | 1 | [Biomass-DL (New Brunswick Point Cloud Biomass Estimation)](https://github.com/harryseely/Biomass-DL), [City of Fredericton Flooding & Preparedness Hub](https://www.fredericton.ca/flooding), *+16 more* |
| [Newfoundland & Labrador Open & Marine Index](docs/CATALOG.md#col-newfoundland-labrador-open-deep) (`newfoundland-labrador-open-deep`) | `NL` | 18 | 17 | 0 | [City of Corner Brook Construction Map](https://www.cornerbrook.com/construction-map/), [City of St. John's Cycling Interactive Map](https://map.stjohns.ca/cycling/), *+16 more* |
| [Nova Scotia & Halifax 3D & Open Data Index](docs/CATALOG.md#col-nova-scotia-halifax-3d) (`nova-scotia-halifax-3d`) | `NS` | 20 | 18 | 3 | [Canadian Museum of Immigration at Pier 21](https://pier21.ca/), [CIOOS Atlantic Ocean Observing System](https://cioosatlantic.ca/), *+18 more* |
| [Northwest Territories Open Geospatial & Heritage Index](docs/CATALOG.md#col-nwt-open-deep) (`nwt-open-deep`) | `NT` | 14 | 14 | 1 | [Aurora Research Institute (Aurora College)](https://nwtresearch.com/), [AuroraMAX Yellowknife Aurora Observatory](https://auroramax.com/), *+12 more* |
| [Nunavut Open Geospatial, Ice & Heritage Index](docs/CATALOG.md#col-nunavut-open-deep) (`nunavut-open-deep`) | `NU` | 16 | 15 | 2 | [Arctic Corridors Research Project](https://www.arcticcorridors.ca/), [Canada-Nunavut Geoscience Office (CNGO)](https://cngo-bgcn.ca/), *+14 more* |
| [Ottawa-Gatineau & Regional Ontario 3D Index](docs/CATALOG.md#col-ontario-ottawa-3d) (`ontario-ottawa-3d`) | `ON` | 20 | 18 | 3 | [Canadian Parliament Buildings Low-Polygon 3D Models](https://github.com/davidmegginson/parliament-model), [Carleton Immersive Media Studio (CIMS)](https://cims.carleton.ca/), *+18 more* |
| [Toronto 3D Index](docs/CATALOG.md#col-toronto-3d) (`toronto-3d`) | `ON` | 84 | 52 | 33 | [3D Pole Detection & Dimensioning (Toronto-3D LiDAR)](https://github.com/Danimannnm/3D-PointCloud-Segmentation-OBB), [6ixth Sense (3D Construction & Traffic Impact Analyzer)](https://github.com/abishanB/6ixthSense), *+82 more* |
| [Prince Edward Island Open & Coastal Index](docs/CATALOG.md#col-pei-open-deep) (`pei-open-deep`) | `PE` | 14 | 14 | 4 | [charlottetown-zoning (Planning Maps Archive)](https://github.com/reinvented/charlottetown-zoning), [CHRIS — PEI Climate Hazard & Risk Information System](https://chris.peiclimate.ca/), *+12 more* |
| [Québec & Montréal 3D Index](docs/CATALOG.md#col-quebec-montreal-3d) (`quebec-montreal-3d`) | `QC` | 41 | 39 | 7 | [Accessibilité au transport collectif à Montréal (STM GTFS Analysis)](https://github.com/hishamboulifa/accessibilite-transport-montreal), [ARTM — Pôle de données en mobilité (GTFS & GTFS-RT)](https://donnees.artm.quebec/), *+39 more* |
| [Saskatchewan Open Geospatial & Heritage Index](docs/CATALOG.md#col-saskatchewan-open-deep) (`saskatchewan-open-deep`) | `SK` | 22 | 22 | 2 | [Buskatoon — Live Bus Map for Saskatoon](https://github.com/paigeruten/buskatoon), [City of Regina 1-Meter LiDAR Contours (2016)](https://opengis.regina.ca/arcgis/rest/services/OpenData/Contours/MapServer), *+20 more* |
| [Yukon Open Geospatial & Heritage Index](docs/CATALOG.md#col-yukon-open-deep) (`yukon-open-deep`) | `YT` | 16 | 16 | 0 | [511 Yukon Live Highway & Traffic Map](https://511yukon.ca/), [City of Whitehorse Open Data & GIS Portal](https://data.whitehorse.ca/), *+14 more* |
<!-- CATALOG:END -->

## Architecture (Zero-Worker, Pure-Static)

- **Frontend & Static API (`deep.eyeeh.ca`):** Pure-static Cloudflare Pages project `eyeeh-deep` (`site/`), **zero** `_worker.js`, **zero** `functions/`, **zero** R2 buckets, **zero** D1 databases, and **zero** Cloudflare Crons.
- **Regional Access:** Canada-only via the `eyeeh.ca` zone `ceh_waf_5` rule + `/region-unavailable/` static bilingual notice (preserving the Free-plan 5-rule custom WAF cap).
- **Security & Accessibility:** Zero-XSS vanilla JS (`textContent`/`createElement` only), strict CSP (`script-src-attr 'none'`, zero `'unsafe-inline'`), bilingual EN/FR, light/dark/system themes, and WCAG 2.2 AA.
- **Zero-Dependency Tooling:** All validation, catalog generation, static site building, and invariant checks use Python 3.12+ standard library only.

## Repository Layout

| Path | Description |
| :--- | :--- |
| [`AGENTS.md`](AGENTS.md) | Operating invariants `D1`–`D12` and contributor/AI-agent rules |
| [`config/`](config/) | `jurisdictions.json` (`CA` + 13 P/Ts), `dimensions.json` (6 dimensions), `edge-plan.json` |
| [`schema/`](schema/) | JSON Schema Draft 2020-12: `collection.schema.json` and `entry.schema.json` |
| [`data/collections/`](data/collections/) | Modular collections (`toronto-3d/` with `collection.yaml`, `categories.yaml`, 84 `entries/`) |
| [`docs/`](docs/) | `CATALOG.md`, `TAXONOMY.md`, `SCHEMA_REFERENCE.md`, `ROADMAP.md`, `PR_WORKFLOW.md`, `AI_RESEARCH_PLAYBOOK.md`, `SOCIAL_DISCOVERY_SOURCES.md` |
| [`scripts/`](scripts/) | Zero-dependency validator, catalog generator, static site builder, invariant verifier, live smoke checker, and `scripts/lib/` |
| [`tests/`](tests/) | Python `unittest` suite covering YAML parsing, schema/catalog checks, build determinism, and `D1`–`D12` invariants |
| [`.github/workflows/`](.github/workflows/) | Full-SHA pinned `ci.yml`, `codeql.yml`, and `deploy-pages.yml` |

## Git Format & Offline Verification

This repository uses **64-character SHA-256 Git object format** (`Git 2.41+`).

```bash
python3 scripts/validate.py
python3 scripts/build_catalog.py --check
python3 scripts/build_site.py --check
python3 scripts/verify_repo.py
python3 -m unittest discover -s tests -v
python3 -O -m unittest discover -s tests
python3 scripts/verify_live.py --dry-run
```

## Non-Affiliation, Contact & Security

EyeEh-deep is an independent public-interest project and is **not affiliated with, endorsed by, or sponsored by** the Government of Canada, any provincial, territorial, regional, or municipal government, or any indexed third-party creator.

- **Privacy Policy:** [https://eyeeh.ca/privacy/](https://eyeeh.ca/privacy/)
- **Security Advisories:** [GitHub Private Vulnerability Reporting](https://github.com/TitanHold/EyeEh-deep/security/advisories/new) or `security@titanhold.ca` (see [SECURITY.md](SECURITY.md))
- **Direct Messaging:** `+1 (437) 332-1211` via Telegram ([`TitanHoldCA`](https://t.me/TitanHoldCA)) or Signal
- **License:** Apache License 2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE))
