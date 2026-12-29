# Taxonomy & Scope Guidelines

**EyeEh-deep** uses a two-level taxonomy so regional and thematic collections can grow across Canada without colliding.

## 1. Top-Level Canadian Open-Content Dimensions (`config/dimensions.json`)

Every collection category maps to one primary dimension:

| Dimension ID | English Name | Focus |
| --- | --- | --- |
| `3d-spatial` | 3D Models, Digital Twins & Spatial Media | Interactive 3D web viewers, real-time digital twins, printable city models, architectural assets, commercial spatial platforms |
| `geospatial-maps` | Geospatial, LiDAR & Mapping | Official open geospatial data, LiDAR/DTM/DSM, point clouds, photogrammetry, Gaussian splats |
| `civic-transit` | Transit, Infrastructure & Civic Tech | Underground networks, PATH/station models, GTFS/transit visualizations, corridor planning, civic-tech tools |
| `heritage-archives` | Historical Reconstructions & Open Archives | Multi-decade urban timelines, lost-landmark reconstructions, archival imagery, temporal change models |
| `environment-climate` | Environment, Hydrology & Climate Models | Flood, solar, shadow, wind, thermal, mobility, and urban-systems simulations |
| `culture-community` | Open Media, Games, Virtual Worlds & Community | Minecraft builds, city-builder maps, flight-sim scenery, indie virtual worlds, physical scale models |
| `government-open-data` | Government Open Data, Statistics & Legislation | Federal, P/T, and municipal open-data portals, APIs, economic indicators, bills, statutes, recalls, immigration data |
| `legal-registries-funding` | Legal Intelligence, Corporate Registries & Public Funding | Corporate registries, sector regulators, court/privacy feeds, federal & P/T grants, RDAs, R&D tax credits |
| `digital-infra-energy` | Digital Infrastructure, Telecom, Energy & Space | Subsea/long-haul fibre maps, IXPs, routing telemetry, data centres, power grids, satellites, spectrum policy |
| `science-health-education` | Open Science, Public Health & Education | Open scientific portals, public health surveillance, marine/polar research, biodiversity records, open textbooks, university repositories |
| `arts-culture-media` | Canadian Culture, Museums, Libraries & Open Media | Museum collections, digital libraries, film/broadcast archives, public-domain imagery, open audio repositories, cultural heritage portals |
| `indigenous-language-civic` | Indigenous Knowledge, Languages & Open Civic Tech | Indigenous-led language revitalization archives, dictionaries/audio corpora, Treaty mapping, parliamentary trackers, open civic-tech tools |

## 2. Collection #1: `toronto-3d` Coverage Scopes

Each entry in `data/collections/toronto-3d/` declares a `coverage.scope`:

| Scope | Meaning |
| --- | --- |
| `city-of-toronto` | Full City of Toronto (amalgamated 6 former boroughs) or most of it |
| `downtown-core` | Financial District, Entertainment District, Union Station, core downtown |
| `old-toronto` | Pre-1998 City of Toronto (Humber to Beaches / roughly Bloor–St. Clair–Danforth) |
| `neighbourhood-corridor` | Specific street, transit corridor (e.g., Line 5 Eglinton), or neighbourhood |
| `waterfront-portlands` | Waterfront, Port Lands, Villiers Island, Don River mouth, Toronto Islands |
| `landmark-site` | Single landmark, station, campus, or building (only if notable) |
| `gta-gtha` | Greater Toronto / Hamilton Area or GO Transit commuter shed |
| `ontario-provincial` | Province-wide dataset or platform that includes Toronto tiles/coverage |
| `global-with-toronto` | Global 3D map/platform/API with confirmed strong Toronto coverage |

## What Is In Scope vs Out of Scope

**In scope:**
- 3D building massing, elevation/terrain (DTM/DSM/HRDEM), LiDAR, and point clouds
- Interactive 3D web maps, isometric/illustrated city maps, and global 3D globes (major platforms)
- Digital twins & live dashboards overlaying real-time feeds onto Canadian geometry
- Simulations grounded in Canadian data: traffic (SUMO, MATSim), transit (GTFS), pedestrian/crowd, flood/stormwater, wind/CFD, shadow/sun/solar, thermal/heat, zoning feasibility, urban growth
- Photogrammetry, NeRFs, 3D Gaussian Splats, and Blender/GIS pipelines
- Historical/temporal reconstructions, archives, and high-craft timelapse videos
- Multi-level underground/indoor maps (PATH, transit stations, tunnels)
- Downloadable 3D meshes & 3D-printable city/skyline/notable-landmark files
- Game worlds, flight-sim scenery, racing/driving tracks, and indie games depicting real Canadian places
- Public physical scale models and exhibitions

**Out of scope:**
- Purely 2D maps without elevation, multi-level structure, volumetric analysis, or 3D view (for 3D collections)
- Pure photography, drone videos, or stock photos without reconstruction or structured metadata
- Generic service-agency marketing pages with no public model, dataset, demo, or case study
- Duplicate re-uploads, link-aggregator spam, SEO blogs, or pirated rips of proprietary maps
- Personal/private contact info or non-public data

## Access Values

- `free-open` — Freely accessible/downloadable without payment or mandatory login
- `free-account` — Free to download/use, but requires creating an account
- `freemium` — Free tier or free preview, paid upgrades/full sizes/API quotas
- `paid-commercial` — Commercial purchase, subscription, or enterprise license
- `academic-request` — Academic/research release requiring request, citation agreement, or institutional access
- `in-person-free` — Physical model viewable in person for free
- `in-person-ticketed` — Physical model requiring paid admission
- `archived-offline` — No longer live; archived/historical reference
- `source-build-only` — No hosted live demo; must clone/build/run locally from source

## Status Values

- `active` — Live, maintained, or routinely refreshed
- `beta-wip` — Usable but explicitly labeled work-in-progress / beta / incomplete
- `research-prototype` — Hackathon or academic prototype (may lack permanent hosting)
- `static-snapshot` — Complete published snapshot, not actively updated
- `archived` — Deprecated, sunset, or read-only archive
- `unknown` — Status could not be confirmed

## Verification Method & Confidence Rubric

| Method | Meaning | Typical Max Confidence |
| --- | --- | --- |
| `hands-on-tested` | Opened and interacted with live app, dataset, or downloaded file | `high` |
| `fetched-page` | Directly fetched and read the canonical page | `high` |
| `github-api` | Inspected repository metadata & README via GitHub API / `gh` | `high` |
| `search-snippet` | Verified via search-engine result snippet without fetching full page | `medium` (or `high` for major canonical portals confirmed across multiple sources) |
| `community-report` | Seen only in a social post, comment, or article; primary link unverified | `low` (or `medium` if corroborated by reputable news media) |
