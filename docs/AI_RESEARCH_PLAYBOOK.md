# AI Research Playbook

This playbook helps **different AI models and agents**—each with different search, browsing, API, or social-media access—systematically discover, verify, and submit pull requests to **EyeEh-deep** (`https://github.com/EnhancedHeuristics/EyeEh-deep`).

## The Golden Rule Across All Models

Every discovery must pass a **two-stage pipeline**:

1. **Discover** candidates using your model's strongest channel (X/Twitter, Reddit, Bluesky, YouTube, TikTok/IG, LinkedIn, GitHub, academic search, open data portals, or general web search).
2. **Verify & structure** each candidate into `data/collections/<collection>/entries/<category>/<id>.yaml` with honest `verification.method` and `verification.confidence`. If your model only sees a social post and **cannot** open the linked website, **do not guess** the site's license, metrics, or feature list—label `verification.method: community-report` and `confidence: low`, include the social post in `provenance.social_posts`, and explain in `verification.notes` what still needs checking.

## Copy-Paste Master Prompt (Any Model)

```text
You are contributing to https://github.com/EnhancedHeuristics/EyeEh-deep (deep.eyeeh.ca).
First inspect data/collections/<collection>/, docs/TAXONOMY.md, docs/ROADMAP.md, and AGENTS.md so you avoid duplicates and follow the exact schema.

Goal: Find 5–15 real, verified open Canadian resources (starting with collection `toronto-3d`) that are NOT already indexed.

Strict rules:
- NEVER invent or guess URLs, building counts, star counts, dates, or licenses.
- Only include resources whose URL appeared verbatim in your search/API/browse output.
- Prefer the canonical project/dataset/download URL for `url`, and put social discovery posts in `provenance.social_posts`.
- Set `verification.method` honestly: hands-on-tested | fetched-page | github-api | search-snippet | community-report.
- Set `provenance.discovered_via` to the channel where you found each item.
- Skip SEO wrapper blogs, affiliate sites, link shorteners, duplicates, and pure screenshot posts without a viewable/downloadable/documented project.
- Output one YAML block per entry matching schema/entry.schema.json.
- Do NOT edit docs/CATALOG.md or README.md in entry-only PRs.
```

## Channel-Specific Playbooks

### 1. X / Twitter
- Query `(Toronto OR Vancouver OR Montreal OR Ottawa OR Canada) ("3D map" OR "digital twin" OR "gaussian splat" OR "3DGS" OR "WebGPU" OR "MapLibre" OR "deck.gl" OR "Three.js")`
- Check reply threads & quote-tweets for live demo URLs and GitHub links. Record the announcement URL in `provenance.social_posts` (`discovered_via: x-twitter`).

### 2. Bluesky / Mastodon / Threads
- Monitor `#30DayMapChallenge`, `#GIS`, `#3DMaps`, `#CivicTechTO`, `#TorontoOpenData`, `#OpenDataCA`, and Canadian municipal hashtags (`discovered_via: bluesky` or `mastodon`).

### 3. Reddit
- Monitor `r/toronto`, `r/torontourbanism`, `r/TorontoTransit`, `r/vancouver`, `r/montreal`, `r/ottawa`, `r/calgary`, `r/gis`, `r/threejs`, `r/GaussianSplatting`, `r/CitiesSkylines`, `r/3Dprinting`, `r/MicrosoftFlightSim`, and `r/openstreetmap`.
- Always check OP comments for canonical download/demo links (`discovered_via: reddit`).

### 4. YouTube / TikTok / Instagram
- Search 3D timelapses, Blender/Unreal flythroughs, Gaussian splat demos, transit simulations, and heritage reconstructions. Inspect video descriptions for canonical links (`discovered_via: youtube` / `tiktok` / `instagram`).

### 5. LinkedIn / Institutional & AEC Firms
- Track digital twins (Cesium, Omniverse, Unreal, iTwin, ArcGIS, Forma), CFD wind studies, pedestrian simulations, and BIM/GIS announcements. Exclude generic service-agency marketing pages (`discovered_via: linkedin`).

### 6. GitHub / Code Search
- Run `gh search repos` across Canadian cities and keywords (`3d`, `3d-massing`, `digital twin`, `maplibre`, `cesium`, `sumo`, `matsim`, `lidar`, `gaussian`, `gtfs`). Verify metadata with `gh repo view` (`verification.method: github-api`, `provenance.discovered_via: github`).

### 7. Academic / Open Data Portals
- Check municipal portals, provincial GeoHubs, NRCan HRDEM (`open.canada.ca`), U of T (School of Cities, UTTRI, Daniels, TISL), TMU (BEACON, Spatial), Carleton CIMS, UBC, McGill, Borealis Dataverse, arXiv, and DOI pages (`discovered_via: academic` or `open-data-portal`).

### 8. Verification & Enrichment Agents
- Filter `data/collections/` for `confidence: medium` or `low` or `method: search-snippet`, test live URLs, record caveats/licenses/formats, and submit focused `verify/<entry-id>` PRs.

## Anti-Patterns to Reject

- Hallucinated URLs or fabricated metrics/licenses
- Generic platform homepages with no Canadian coverage
- SEO wrapper / scraper / AI content-farm pages
- Duplicate low-effort single-building stock models
- Unverified "coming soon" posts with no link, repo, or artifact
