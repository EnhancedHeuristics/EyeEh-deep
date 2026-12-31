# EyeEh-deep

> [!WARNING]
> **Status: Alpha — Active Development.** `EyeEh-deep` (`https://deep.eyeeh.ca`) is a pure-static, Canada-only public repository for layered, multi-dimensional open content related to Canada. Collection #1 (`toronto-3d`) is imported from [`adpaolucci/toronto-3d-index`](https://github.com/adpaolucci/toronto-3d-index).

**EyeEh-deep** organizes Canadian open content into modular, schema-validated **collections** — `1,371` resources across `27` collections and `14/14` Canadian jurisdictions (starting with the **Toronto 3D Index**, `353` resources across `11` categories) — with conflict-free one-YAML-per-entry pull-request workflows for both humans and AI research/coding agents.

- **Live Explorer (Canada-only):** [https://deep.eyeeh.ca](https://deep.eyeeh.ca)
- **Static JSON API:** `https://deep.eyeeh.ca/v1/catalog/index.json` · `https://deep.eyeeh.ca/v1/catalog/entries.json`
- **Atom Feed:** `https://deep.eyeeh.ca/feeds/updates.xml`
- **Companion Ecosystem:** [EyeEh Status (`eyeeh.ca`)](https://eyeeh.ca) · [EyeEh GovData (`govdata.eyeeh.ca`)](https://govdata.eyeeh.ca)

## Repository Snapshot

<!-- CATALOG:START -->
> **Collections:** `27` · **Jurisdictions:** `14/14` · **Indexed resources:** `1371` · **Free/Open:** `1207` · **Open Source:** `182` · **High-confidence verified:** `1312` · **Last verified:** `2026-12-29`

| Collection | Jurisdiction | Entries | Free/Open | Open Source | Highlights |
| --- | --- | ---: | ---: | ---: | --- |
| [Canada Federal & Pan-Canadian Open Geospatial](docs/CATALOG.md#col-canada-open-deep) (`canada-open-deep`) | `CA` | 31 | 31 | 5 | [Archives Canada](https://archivescanada.ca/), [ArcticDEM (Polar Geospatial Center)](https://www.pgc.umn.edu/data/arcticdem/), *+29 more* |
| [Canada Open Education, Publishing & Repositories](docs/CATALOG.md#col-canada-open-education) (`canada-open-education`) | `CA` | 49 | 46 | 1 | [Archipel (UQAM)](https://archipel.uqam.ca/), [Athabasca University Press (AU Press)](https://www.aupress.ca/), *+47 more* |
| [Canadian Civic Tech, Open Government Tooling & Public Cybersecurity](docs/CATALOG.md#col-canada-civic-tech-oss) (`canada-civic-tech-oss`) | `CA` | 45 | 45 | 31 | [Algorithmic Impact Assessment (AIA / EIA) Tool](https://canada-ca.github.io/aia-eia-js/), [Assemblyline 4 — Open-Source Malware Triage](https://cybercentrecanada.github.io/assemblyline4_docs/), *+43 more* |
| [Canadian Corporate Registries, Regulators & Legal Intelligence](docs/CATALOG.md#col-canada-legal-registries) (`canada-legal-registries`) | `CA` | 68 | 59 | 2 | [AGCO Alcohol, Gaming & Cannabis Public Search](https://www.agco.ca/), [Alberta Corporate Registry — Find Corporation Details](https://www.alberta.ca/find-corporation-details), *+66 more* |
| [Canadian Culture, Museums, Libraries & Open Media](docs/CATALOG.md#col-canada-culture-archives) (`canada-culture-archives`) | `CA` | 51 | 51 | 1 | [Aga Khan Museum Online Collection](https://collections.agakhanmuseum.org/collection/index.html), [Archeion (Ontario Archival Information Network)](https://www.archeion.ca/), *+49 more* |
| [Canadian Digital Infrastructure, Telecom, Energy & Space](docs/CATALOG.md#col-canada-digital-infrastructure) (`canada-digital-infrastructure`) | `CA` | 50 | 50 | 4 | [5C Data Centers (5C Group)](https://www.5c.ai/), [AESO — Alberta Grid & Connection Queue](https://www.aeso.ca/), *+48 more* |
| [Canadian Economy, Housing, Energy & Trade Open Data](docs/CATALOG.md#col-canada-economy-housing) (`canada-economy-housing`) | `CA` | 43 | 43 | 0 | [AAFC Annual Crop Inventory](https://open.canada.ca/data/en/dataset/ba2645d5-4458-414d-b196-6303ac06c1c9), [Alberta Economic Dashboard](https://economicdashboard.alberta.ca/), *+41 more* |
| [Canadian Environment, Wildfire, Hydrology & Wildlife](docs/CATALOG.md#col-canada-environment-wildlife) (`canada-environment-wildlife`) | `CA` | 41 | 41 | 4 | [Air Quality Health Index (AQHI)](https://www.canada.ca/en/environment-climate-change/services/air-quality-health-index.html), [Atlantic DataStream](https://atlanticdatastream.ca), *+39 more* |
| [Canadian Open Government Data Portals & Flagship Datasets](docs/CATALOG.md#col-canada-govdata-portals) (`canada-govdata-portals`) | `CA` | 18 | 18 | 1 | [Bank of Canada Valet & RPAA APIs](https://www.bankofcanada.ca/valet/docs), [BC Data Catalogue](https://catalogue.data.gov.bc.ca/), *+16 more* |
| [Canadian Open Science, Health, Marine & Agricultural Data](docs/CATALOG.md#col-canada-open-science-health) (`canada-open-science-health`) | `CA` | 54 | 49 | 1 | [AAFC Open Data Catalogue (Open Government Portal)](https://search.open.canada.ca/opendata/?owner_org=aafc-aac), [ArcticNet](https://arcticnet.ca/), *+52 more* |
| [Canadian Public Funding, Grants & R&D Tax Credits](docs/CATALOG.md#col-canada-public-funding) (`canada-public-funding`) | `CA` | 50 | 50 | 1 | [ACOA (Atlantic Canada RDA)](https://www.canada.ca/en/atlantic-canada-opportunities.html), [Alberta Innovates (Vouchers, AICE, Digital Health & AI)](https://albertainnovates.ca/), *+48 more* |
| [Canadian Transit, Aviation, Marine, Rail & 511 Mobility](docs/CATALOG.md#col-canada-transit-mobility) (`canada-transit-mobility`) | `CA` | 41 | 36 | 4 | [511 Alberta & Developer API](https://511.alberta.ca/), [511 Newfoundland and Labrador](https://511nl.ca/), *+39 more* |
| [Indigenous Knowledge, Languages, Treaties & Archives](docs/CATALOG.md#col-canada-indigenous-languages) (`canada-indigenous-languages`) | `CA` | 51 | 51 | 1 | [Aboriginal and Treaty Rights Information System (ATRIS)](https://sidait-atris.rcaanc-cirnac.gc.ca/SIDAIT-GEO-ATRIS/), [Aboriginal Lands of Canada Legislative Boundaries](https://open.canada.ca/data/en/dataset/522b07b9-78e2-4819-b736-ad9208eb1067), *+49 more* |
| [Alberta, Calgary & Edmonton 3D Index](docs/CATALOG.md#col-alberta-calgary-edmonton-3d) (`alberta-calgary-edmonton-3d`) | `AB` | 44 | 41 | 6 | [AGS 3D Property Models of Alberta](https://ags.aer.ca/our-science/geological-framework/3d-property-modelling), [AGS Dinosaur Provincial Park Campground in Minecraft](https://ags.aer.ca/public-geoscience/dinosaur-provincial-park-campground-minecraft), *+42 more* |
| [BC & Vancouver 3D Index](docs/CATALOG.md#col-bc-vancouver-3d) (`bc-vancouver-3d`) | `BC` | 42 | 40 | 13 | [BC Ferries Unofficial Public API](https://github.com/samuel-pratt/bc-ferries-api), [BC Parks, Ecological Reserves, and Protected Areas Dataset](https://catalogue.data.gov.bc.ca/dataset/bc-parks-ecological-reserves-and-protected-areas), *+40 more* |
| [Manitoba & Winnipeg 3D, Geospatial & Heritage Index](docs/CATALOG.md#col-manitoba-winnipeg-3d) (`manitoba-winnipeg-3d`) | `MB` | 37 | 37 | 3 | [Aerial Photogrammetry Point Cloud Time Series (Future Elements Studio)](https://festudio.ca/research/pointcloud), [Archives of Manitoba](https://www.gov.mb.ca/chc/archives/), *+35 more* |
| [New Brunswick Open & Geospatial Index](docs/CATALOG.md#col-new-brunswick-open-deep) (`new-brunswick-open-deep`) | `NB` | 26 | 23 | 1 | [Biomass-DL (New Brunswick Point Cloud Biomass Estimation)](https://github.com/harryseely/Biomass-DL), [City of Fredericton Flooding & Preparedness Hub](https://www.fredericton.ca/flooding), *+24 more* |
| [Newfoundland & Labrador Open & Marine Index](docs/CATALOG.md#col-newfoundland-labrador-open-deep) (`newfoundland-labrador-open-deep`) | `NL` | 26 | 25 | 0 | [City of Corner Brook Construction Map](https://www.cornerbrook.com/construction-map/), [City of St. John's Cycling Interactive Map](https://map.stjohns.ca/cycling/), *+24 more* |
| [Nova Scotia & Halifax 3D & Open Data Index](docs/CATALOG.md#col-nova-scotia-halifax-3d) (`nova-scotia-halifax-3d`) | `NS` | 28 | 25 | 3 | [Art Gallery of Nova Scotia](https://agns.ca/), [Canadian Museum of Immigration at Pier 21](https://pier21.ca/), *+26 more* |
| [Northwest Territories Open Geospatial & Heritage Index](docs/CATALOG.md#col-nwt-open-deep) (`nwt-open-deep`) | `NT` | 22 | 22 | 1 | [Aurora Research Institute (Aurora College)](https://nwtresearch.com/), [AuroraMAX Yellowknife Aurora Observatory](https://auroramax.com/), *+20 more* |
| [Nunavut Open Geospatial, Ice & Heritage Index](docs/CATALOG.md#col-nunavut-open-deep) (`nunavut-open-deep`) | `NU` | 24 | 23 | 2 | [Arctic Corridors Research Project](https://www.arcticcorridors.ca/), [Auyuittuq National Park (Parks Canada)](https://parks.canada.ca/pn-np/nu/auyuittuq), *+22 more* |
| [Ottawa-Gatineau & Regional Ontario 3D Index](docs/CATALOG.md#col-ontario-ottawa-3d) (`ontario-ottawa-3d`) | `ON` | 38 | 36 | 3 | [Brampton GeoHub](https://geohub.brampton.ca/), [Canadian Parliament Buildings Low-Polygon 3D Models](https://github.com/davidmegginson/parliament-model), *+36 more* |
| [Toronto 3D Index](docs/CATALOG.md#col-toronto-3d) (`toronto-3d`) | `ON` | 353 | 231 | 78 | [1958 Toronto City Hall Competition Model (Viljo Revell Archive)](https://www.toronto.ca/explore-enjoy/history-art-culture/online-exhibits/web-exhibits/web-exhibits-local-government/a-step-forward-in-time-torontos-new-city-hall/a-step-forward-in-time-viljo-revells-winning-design/), [3D Pole Detection & Dimensioning (Toronto-3D LiDAR)](https://github.com/Danimannnm/3D-PointCloud-Segmentation-OBB), *+351 more* |
| [Prince Edward Island Open & Coastal Index](docs/CATALOG.md#col-pei-open-deep) (`pei-open-deep`) | `PE` | 22 | 22 | 5 | [charlottetown-zoning (Planning Maps Archive)](https://github.com/reinvented/charlottetown-zoning), [CHRIS — PEI Climate Hazard & Risk Information System](https://chris.peiclimate.ca/), *+20 more* |
| [Québec & Montréal 3D Index](docs/CATALOG.md#col-quebec-montreal-3d) (`quebec-montreal-3d`) | `QC` | 59 | 57 | 9 | [Accessibilité au transport collectif à Montréal (STM GTFS Analysis)](https://github.com/hishamboulifa/accessibilite-transport-montreal), [ARTM — Pôle de données en mobilité (GTFS & GTFS-RT)](https://donnees.artm.quebec/), *+57 more* |
| [Saskatchewan Open Geospatial & Heritage Index](docs/CATALOG.md#col-saskatchewan-open-deep) (`saskatchewan-open-deep`) | `SK` | 34 | 34 | 2 | [Buskatoon — Live Bus Map for Saskatoon](https://github.com/paigeruten/buskatoon), [City of Moose Jaw Maps Portal](https://moosejaw.ca/maps/), *+32 more* |
| [Yukon Open Geospatial & Heritage Index](docs/CATALOG.md#col-yukon-open-deep) (`yukon-open-deep`) | `YT` | 24 | 21 | 0 | [511 Yukon Live Highway & Traffic Map](https://511yukon.ca/), [City of Whitehorse Open Data & GIS Portal](https://data.whitehorse.ca/), *+22 more* |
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
| [`config/`](config/) | `jurisdictions.json` (`CA` + 13 P/Ts), `dimensions.json` (12 dimensions), `edge-plan.json` |
| [`schema/`](schema/) | JSON Schema Draft 2020-12: `collection.schema.json` and `entry.schema.json` |
| [`data/collections/`](data/collections/) | Modular collections (`27` collections, `1,371` entries; `toronto-3d/` has `353` entries) |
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
node --test tests/js/deep.test.mjs
python3 -m unittest discover -s tests -v
python3 -O -m unittest discover -s tests
python3 scripts/verify_live.py --dry-run
```

## Non-Affiliation, Contact & Security

EyeEh-deep is an independent public-interest project and is **not affiliated with, endorsed by, or sponsored by** the Government of Canada, any provincial, territorial, regional, or municipal government, or any indexed third-party creator.

- **Privacy Policy:** [https://eyeeh.ca/privacy/](https://eyeeh.ca/privacy/)
- **Security Advisories:** [GitHub Private Vulnerability Reporting](https://github.com/EnhancedHeuristics/EyeEh-deep/security/advisories/new) or `security@enhancedheuristics.ca` (see [SECURITY.md](SECURITY.md))
- **Direct Messaging:** `+1 (437) 332-1211` via Telegram ([`TitanHoldCA`](https://t.me/TitanHoldCA)) or Signal
- **License:** Apache License 2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE))
