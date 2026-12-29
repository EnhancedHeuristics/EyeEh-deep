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
> **Collections:** `1` · **Indexed resources:** `84` · **Free/Open:** `53` · **Open Source:** `33` · **High-confidence verified:** `67` · **Last verified:** `2026-12-28`

### Toronto 3D Index (`toronto-3d` — `ON`)

| Category | Count | Highlights |
| --- | ---: | --- |
| [Official & Open Geospatial Data](docs/CATALOG.md#toronto-3d-official-open-data) | 10 | [City of Toronto 3D Massing](https://open.toronto.ca/dataset/3d-massing/), [City of Toronto Web Map Services (Hillshade & Orthoimagery)](https://open.toronto.ca/dataset/web-map-services/), [Ontario Classified Point Cloud (LiDAR-Derived)](https://geohub.lio.gov.on.ca/maps/mnrf::ontario-classified-point-cloud-lidar-derived/about), *+7 more* |
| [Interactive 3D Web Maps & Viewers](docs/CATALOG.md#toronto-3d-interactive-web-maps) | 16 | [Apple Maps Detailed City Experience (Toronto)](https://en.wikipedia.org/wiki/Detailed_City_Experience), [Awesome Slop Cities (Interactive World Map incl. Toronto)](https://zz85.github.io/slop-cities/map/), [Downtown Toronto · 3D (apanic30)](https://github.com/apanic30/toronto-3d), *+13 more* |
| [Digital Twins & Real-Time City Dashboards](docs/CATALOG.md#toronto-3d-digital-twins) | 10 | [City Digital Twin Ontology (U of T Urban Data Research Centre)](https://github.com/csse-uoft/city-digital-twin-ontology), [Digital Twins for Planning and Construction (TMU BEACON)](https://www.torontomu.ca/beacon/projects/digital-twins-for-planning-and-construction/), [FlowTO (On-Device Traffic & Transit Digital Twin of Toronto)](https://github.com/Lironktf/flowTO), *+7 more* |
| [Simulations & Analytical Models](docs/CATALOG.md#toronto-3d-simulations) | 11 | [6ixth Sense (3D Construction & Traffic Impact Analyzer)](https://github.com/abishanB/6ixthSense), [Envisioning Climate Futures (U of T Flood Modeling)](https://web.cs.toronto.edu/news-events/news/envisioning-climate-futures), [Explore Flood Resilience in Toronto (TMU Spatial)](https://spatial.blog.torontomu.ca/2024/11/26/explore-flood-resilience-in-toronto-an-interactive-mapping-tool/), *+8 more* |
| [LiDAR, Point Clouds, Photogrammetry & Splats](docs/CATALOG.md#toronto-3d-lidar-photogrammetry) | 5 | [3D Pole Detection & Dimensioning (Toronto-3D LiDAR)](https://github.com/Danimannnm/3D-PointCloud-Segmentation-OBB), [EventSplat: 3D Gaussian Splatting (U of T TISL)](https://tisl.cs.toronto.edu/publications/EventSplat%3A%203D%20Gaussian%20Splatting%20from%20Moving%20Event%20Cameras%20for%20Real-time%20Rendering), [Powerline Detection from 3D LiDAR Point Clouds (Toronto-3D)](https://github.com/liuxinren456852/powerline-detection-from-3D-LiDAR-point-clouds), *+2 more* |
| [Historical & Time-Lapse 3D Models](docs/CATALOG.md#toronto-3d-historical-temporal) | 5 | [Mapping Development Changes Along the Eglinton Crosstown Corridor](https://schoolofcities.utoronto.ca/mapping-development-changes-along-the-eglinton-crosstown-corridor/), [Mapping Toronto's Post-War Urban Sprawl & Infill Growth (1945–2021)](https://spatial.blog.torontomu.ca/2025/11/18/mapping-torontos-post-war-urban-sprawl-infill-growth-1945-2021/), [The Evolution of Toronto \| 3D City Timelapse (1700–Now)](https://www.youtube.com/watch?v=J6iIB_KUQZ4), *+2 more* |
| [Underground, PATH, Transit & Indoor 3D](docs/CATALOG.md#toronto-3d-underground-indoor-transit) | 3 | [PATH Map (Mappedin)](https://pathmap.to/), [Pathmap (Toronto PATH + 360° Views)](https://pathmap.ca/), [Toronto Path App](https://torontopathapp.com/) |
| [Downloadable 3D Assets & Printable Models](docs/CATALOG.md#toronto-3d-asset-models-3d-printing) | 5 | [Detailed Printable Model of Toronto (Thangs / r/toronto)](https://than.gs/m/1127876), [Sketchfab: Toronto 3D Models Hub](https://sketchfab.com/tags/toronto), [TerraPrinter: Downtown Toronto 3D Printable City Model](https://terraprinter.com/maps/downtown-toronto/), *+2 more* |
| [Games, Flight Sims & Virtual Worlds](docs/CATALOG.md#toronto-3d-games-virtual-worlds) | 12 | [BuildTheEarth Canada (Toronto 1:1 Minecraft)](https://github.com/BTE-Canada), [Cities: Skylines — Toronto Workshop Collection](https://steamcommunity.com/workshop/filedetails/?id=546394412), [Cities: Skylines — Toronto, Canada 2.0 Refined](https://steamcommunity.com/sharedfiles/filedetails/?id=407345037), *+9 more* |
| [Physical Scale Models & Exhibitions](docs/CATALOG.md#toronto-3d-physical-scale-models) | 2 | [Pocket Planet Canada (formerly Little Canada)](https://pocketplanet.ca/toronto/), [TinyTO — Toronto City Hall Interactive City Model](https://www.toronto.ca/business-economy/partnerships-sponsorships-donations/partner-2/creating-a-new-state-of-the-art-city-model/) |
| [Commercial, AEC & Enterprise Platforms](docs/CATALOG.md#toronto-3d-commercial-aec-platforms) | 5 | [Ecopia AI High-Precision Digital Map of Toronto](https://www.ecopiatech.com/resources/news/ecopia-ai-announces-the-delivery-of-a-high-precision-digital-map-of-the-city-of-toronto-to-support-the-advancement-of-autonomous-vehicles), [Equator Studios — City of Toronto GIS Data](https://gis.equatorstudios.com/gis/canada/ontario_city_of_toronto/), [Google Maps Platform Photorealistic 3D Tiles](https://developers.google.com/maps/documentation/tile/use-renderer), *+2 more* |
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
