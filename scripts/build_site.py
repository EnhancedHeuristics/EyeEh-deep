#!/usr/bin/env python3
"""Deterministic pure-static site, JSON API, and Atom builder for EyeEh-deep (deep.eyeeh.ca)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import sys
from typing import Any
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_catalog import compute_stats, load_collections

SITE_ORIGIN = "https://deep.eyeeh.ca"
REPO_URL = "https://github.com/TitanHold/EyeEh-deep"
ASSET_VERSION = "1"
SITE_DIR = REPO_ROOT / "site"

BRAND_SVG = (
    '<svg class="brand-mark" width="44" height="28" viewBox="0 0 44 28" aria-hidden="true" focusable="false">'
    '<path class="brand-eye-sclera" d="M2 14C8.2 2.6 35.8 2.6 42 14C35.8 25.4 8.2 25.4 2 14Z"/>'
    '<circle class="brand-eye-iris" cx="22" cy="14" r="6.9"/>'
    '<g transform="translate(22 13.9) scale(0.96)">'
    '<path class="brand-eye-leaf" d="M0-5.1L1.1-3.1L2.3-3.6L1.8-1.1L3.4-2.1L3.7-1.1L5.3-0.8L4.7 0.3L5.2 0.9L2.6 2.1L2.9 2.9L0.4 2.5L0.5 5.1H-0.5L-0.4 2.5L-2.9 2.9L-2.6 2.1L-5.2 0.9L-4.7 0.3L-5.3-0.8L-3.7-1.1L-3.4-2.1L-1.8-1.1L-2.3-3.6L-1.1-3.1Z"/>'
    "</g>"
    '<circle class="brand-eye-glint" cx="25.8" cy="10.2" r="1.05"/>'
    "</svg>"
)

ACCESS_LABELS = {
    "free-open": ("Free / Open", "Gratuit / Ouvert"),
    "free-account": ("Free Account", "Compte gratuit"),
    "freemium": ("Freemium", "Freemium"),
    "paid-commercial": ("Paid / Commercial", "Payant / Commercial"),
    "academic-request": ("Academic Request", "Accès académique"),
    "in-person-free": ("In-Person (Free)", "Sur place (gratuit)"),
    "in-person-ticketed": ("In-Person (Ticketed)", "Sur place (payant)"),
    "archived-offline": ("Archived / Offline", "Archivé / Hors ligne"),
    "source-build-only": ("Source Build Only", "Compilation source"),
}

STATUS_LABELS = {
    "active": ("Active", "Actif"),
    "beta-wip": ("Beta / WIP", "Bêta / En cours"),
    "research-prototype": ("Research Prototype", "Prototype"),
    "static-snapshot": ("Static Snapshot", "Instantané"),
    "archived": ("Archived", "Archivé"),
    "unknown": ("Unknown", "Inconnu"),
}


def _e(value: object) -> str:
    return escape(str(value), quote=True)


def _bi(en: str, fr: str, *, tag: str = "span", cls: str = "") -> str:
    cls_attr = f' class="{_e(cls)}"' if cls else ""
    return f'<{tag}{cls_attr} data-en="{_e(en)}" data-fr="{_e(fr)}">{_e(en)}</{tag}>'


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def _render_header(active_nav: str, *, include_controls: bool = True) -> str:
    nav_items = [
        ("home", "/", "Home", "Accueil"),
        ("explore", "/explore/", "Explore", "Explorer"),
        ("collections", "/collections/", "Collections", "Collections"),
        ("jurisdictions", "/jurisdictions/", "Jurisdictions", "Juridictions"),
        ("api", "/api/", "API", "API"),
        ("contribute", "/contribute/", "Contribute", "Contribuer"),
        ("about", "/about/", "About", "À propos"),
    ]
    nav_html = []
    for key, href, label_en, label_fr in nav_items:
        current = ' aria-current="page"' if key == active_nav else ""
        nav_html.append(
            f'<li><a href="{href}" class="nav-link"{current} data-en="{_e(label_en)}" data-fr="{_e(label_fr)}">{_e(label_en)}</a></li>'
        )

    controls = ""
    if include_controls:
        controls = (
            '<div class="header-actions">'
            '<div id="lang-switch" class="segmented lang-switch" role="group" aria-label="Language">'
            '<button type="button" class="lang-btn" data-lang-choice="en" aria-pressed="true">EN</button>'
            '<button type="button" class="lang-btn" data-lang-choice="fr" aria-pressed="false">FR</button>'
            "</div>"
            '<div id="theme-switch" class="theme-switch" role="group" aria-label="Color theme">'
            '<button type="button" class="theme-btn" data-theme-choice="system" aria-pressed="true" data-en="System" data-fr="Système">System</button>'
            '<button type="button" class="theme-btn" data-theme-choice="light" aria-pressed="false" data-en="Light" data-fr="Clair">Light</button>'
            '<button type="button" class="theme-btn" data-theme-choice="dark" aria-pressed="false" data-en="Dark" data-fr="Sombre">Dark</button>'
            "</div>"
            "</div>"
        )

    return (
        '<a id="skip-link" href="#main-content" class="skip-link visually-hidden" '
        'data-en="Skip to main content" data-fr="Passer au contenu principal">Skip to main content</a>'
        '<header class="site-header">'
        '<div class="container header-inner">'
        '<div class="brand">'
        '<a class="brand-link" href="/">'
        f"{BRAND_SVG}"
        '<span class="brand-wordmark">Eye<span class="brand-wordmark-eh">Eh</span> <span class="brand-sub">deep</span></span>'
        "</a>"
        f'{_bi("Open Canadian Content Repository", "Répertoire ouvert de contenu canadien", tag="p", cls="tagline")}'
        "</div>"
        '<nav id="primary-nav" class="site-nav" aria-label="Primary">'
        '<button type="button" id="nav-menu-btn" class="nav-menu-btn" popovertarget="nav-menu" aria-controls="nav-menu">'
        f'{_bi("Menu", "Menu")}'
        "</button>"
        f'<ul id="nav-menu" class="nav-list" popover="auto">{"".join(nav_html)}</ul>'
        "</nav>"
        f"{controls}"
        "</div>"
        "</header>"
    )


def _render_footer() -> str:
    return (
        '<footer class="site-footer">'
        '<div class="container footer-inner">'
        '<div class="footer-disclosures">'
        '<p class="footer-note">'
        f'{_bi("Non-Affiliation:", "Non-affiliation :", tag="strong")} '
        f'{_bi("EyeEh-deep is an independent public-interest project and is not affiliated with, endorsed by, or sponsored by the Government of Canada, any provincial/territorial/municipal government, or any indexed third-party creator.", "EyeEh-deep est un projet indépendant d\u2019intérêt public et n\u2019est affilié à, approuvé par ni commandité par le gouvernement du Canada, tout gouvernement provincial/territorial/municipal ou tout créateur tiers indexé.")}'
        "</p>"
        '<p class="footer-note">'
        f'{_bi("Privacy:", "Confidentialité :", tag="strong")} '
        f'{_bi("No user accounts, no tracking cookies, and no personal data collection. Cookieless aggregate analytics only.", "Aucun compte utilisateur, aucun témoin de suivi et aucune collecte de données personnelles. Mesures agrégées sans témoin uniquement.")}'
        "</p>"
        '<p class="footer-links">'
        '<a href="/collections/" data-en="Collections" data-fr="Collections">Collections</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/api/" data-en="Static API" data-fr="API statique">Static API</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/v1/catalog/index.json">catalog/index.json</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/feeds/updates.xml" data-en="Atom Feed" data-fr="Flux Atom">Atom Feed</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="mailto:security@titanhold.ca">security@titanhold.ca</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<span>+1 (437) 332-1211 (<a href="https://t.me/TitanHoldCA" rel="noopener noreferrer">Telegram TitanHoldCA</a> / Signal)</span>'
        '<span aria-hidden="true">&middot;</span>'
        f'<a href="{REPO_URL}" rel="noopener noreferrer">GitHub</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="https://eyeeh.ca/" rel="noopener noreferrer" data-en="EyeEh Status" data-fr="Statut EyeEh">EyeEh Status</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="https://govdata.eyeeh.ca/" rel="noopener noreferrer">EyeEh GovData</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="https://eyeeh.ca/privacy/" rel="noopener noreferrer" data-en="Privacy Policy" data-fr="Confidentialité">Privacy Policy</a>'
        '<span aria-hidden="true">&middot;</span>'
        f'<a href="{REPO_URL}/blob/main/SECURITY.md" rel="noopener noreferrer" data-en="Security Policy" data-fr="Politique de sécurité">Security Policy</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<span>Apache-2.0 &copy; 2026 Andrew Paolucci</span>'
        "</p>"
        "</div>"
        "</div>"
        "</footer>"
    )


def _render_page(
    *,
    title: str,
    description: str,
    canonical_path: str,
    active_nav: str,
    body_html: str,
    include_script: bool = True,
    noindex: bool = False,
) -> str:
    robots = '\n  <meta name="robots" content="noindex, nofollow">' if noindex else ""
    canonical = "" if noindex else f'\n  <link rel="canonical" href="{SITE_ORIGIN}{canonical_path}">'
    script_tag = f'\n  <script src="/assets/js/deep.js?v={ASSET_VERSION}" defer></script>' if include_script else ""
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        '  <meta name="color-scheme" content="light dark">\n'
        f"  <title>{_e(title)}</title>\n"
        f'  <meta name="description" content="{_e(description)}">{robots}\n'
        '  <link rel="icon" type="image/svg+xml" href="/favicon.svg">'
        f"{canonical}\n"
        f'  <link rel="stylesheet" href="/assets/css/deep.css?v={ASSET_VERSION}">'
        f"{script_tag}\n"
        "</head>\n"
        "<body>\n"
        f"  {_render_header(active_nav, include_controls=include_script)}\n"
        '  <main id="main-content" class="container main-content" tabindex="-1">\n'
        f"{body_html}\n"
        "  </main>\n"
        f"  {_render_footer()}\n"
        "</body>\n"
        "</html>\n"
    )


def _render_entry_card(entry: dict[str, Any], cat_name: str) -> str:
    ver = entry.get("verification") or {}
    acc = entry.get("access", "")
    acc_en, acc_fr = ACCESS_LABELS.get(acc, (acc, acc))
    st = entry.get("status", "")
    st_en, st_fr = STATUS_LABELS.get(st, (st, st))
    jur = entry.get("_jurisdiction", "")
    tags = entry.get("tags") or []
    search_blob = " ".join(
        [
            str(entry.get("name", "")),
            str(entry.get("id", "")),
            str(entry.get("summary", "")),
            cat_name,
            " ".join(str(x) for x in tags),
            " ".join(str(x) for x in (entry.get("creators") or [])),
            " ".join(str(x) for x in (entry.get("tech_stack") or [])),
            " ".join(str(x) for x in (entry.get("formats") or [])),
        ]
    )

    badges = [
        f'<span class="badge badge-jur">{_e(jur)}</span>',
        f'<span class="badge badge-tier">{_e(cat_name)}</span>',
        f'<span class="badge">{_bi(acc_en, acc_fr)}</span>',
        f'<span class="badge">{_bi(st_en, st_fr)}</span>',
    ]
    if entry.get("open_source") is True:
        badges.append(f'<span class="badge badge-ok">{_bi("Open Source", "Code ouvert")}</span>')

    meta_items = [
        f'<div><dt>{_bi("Scope", "Portée")}</dt><dd><code>{_e((entry.get("coverage") or {}).get("scope", ""))}</code></dd></div>',
        f'<div><dt>{_bi("Verified", "Vérifié")}</dt><dd>{_e(ver.get("confidence", ""))} ({_e(ver.get("method", ""))})</dd></div>',
    ]
    if entry.get("license"):
        meta_items.append(f'<div><dt>{_bi("License", "Licence")}</dt><dd>{_e(entry["license"])}</dd></div>')
    if entry.get("formats"):
        meta_items.append(f'<div><dt>{_bi("Formats", "Formats")}</dt><dd>{_e(", ".join(entry["formats"][:4]))}</dd></div>')

    links = [f'<a class="btn btn-primary btn-small" href="{_e(entry["url"])}" rel="noopener noreferrer">{_bi("Open Resource", "Ouvrir")}</a>']
    if entry.get("demo_url"):
        links.append(f'<a class="btn btn-secondary btn-small" href="{_e(entry["demo_url"])}" rel="noopener noreferrer">{_bi("Demo", "Démo")}</a>')
    if entry.get("repo_url"):
        links.append(f'<a class="btn btn-secondary btn-small" href="{_e(entry["repo_url"])}" rel="noopener noreferrer">{_bi("Repo", "Dépôt")}</a>')

    tags_html = ""
    if tags:
        tags_html = '<ul class="tag-list">' + "".join(f'<li class="tag-chip">{_e(tag)}</li>' for tag in tags[:5]) + "</ul>"

    notes_html = ""
    if entry.get("notes"):
        notes_html = f'<p class="hint-line">{_e(entry["notes"])}</p>'

    return (
        f'<article class="card" data-search-text="{_e(search_blob)}">'
        f'<div class="badge-row">{"".join(badges)}</div>'
        f'<h3><a href="{_e(entry["url"])}" rel="noopener noreferrer">{_e(entry["name"])}</a></h3>'
        f'<p class="card-desc">{_e(entry.get("summary", ""))}</p>'
        f'<dl class="meta-grid">{"".join(meta_items)}</dl>'
        f"{tags_html}{notes_html}"
        f'<div class="card-link-row">{"".join(links)}</div>'
        "</article>"
    )


def _render_cartogram(jurisdictions: list[dict[str, Any]], counts_by_jur: dict[str, tuple[int, int]]) -> str:
    tiles = []
    for jur in jurisdictions:
        code = jur["code"]
        col_count, entry_count = counts_by_jur.get(code, (0, 0))
        tier_cls = f"tile-tier-{jur['tier']}"
        active_cls = " tile-active" if entry_count > 0 else ""
        pos_cls = f"tile-r{jur['row']}-c{jur['col']}"
        label_en = f"{jur['name_en']}: {col_count} collections, {entry_count} resources"
        tiles.append(
            f'<a class="carto-tile {pos_cls} {tier_cls}{active_cls}" href="/jurisdictions/{code.lower()}/" '
            f'data-jur="{_e(code)}" data-en-title="{_e(jur["name_en"])}" data-fr-title="{_e(jur["name_fr"])}" '
            f'aria-label="{_e(label_en)}">'
            f'<span class="carto-code">{_e(code)}</span>'
            f'<span class="carto-meta">{col_count}C / {entry_count}R</span>'
            "</a>"
        )
    return (
        '<div class="cartogram-grid" role="group" aria-label="Canada Federal, Provincial, and Territorial Tile Cartogram">'
        + "".join(tiles)
        + "</div>"
        + f'<p class="cartogram-legend">{_bi("C = collections · R = indexed resources · Active: Ontario (Toronto 3D Index) · All 14 Canadian jurisdictions open for collection PRs.", "C = collections · R = ressources indexées · Actif : Ontario (Index 3D de Toronto) · Les 14 juridictions canadiennes sont ouvertes aux contributions.")}</p>'
    )


def build_artifacts(repo_root: Path = REPO_ROOT) -> dict[str, str]:
    """Return mapping of site-relative POSIX path -> UTF-8 LF string content for all generated files."""
    collections = load_collections(repo_root)
    stats = compute_stats(collections)
    jurs_cfg = json.loads((repo_root / "config" / "jurisdictions.json").read_text(encoding="utf-8"))
    dims_cfg = json.loads((repo_root / "config" / "dimensions.json").read_text(encoding="utf-8"))
    jurisdictions: list[dict[str, Any]] = jurs_cfg["jurisdictions"]
    dimensions: list[dict[str, Any]] = sorted(dims_cfg["dimensions"], key=lambda d: d["order"])

    # Aggregate counts
    col_counts_by_jur: dict[str, set[str]] = {j["code"]: set() for j in jurisdictions}
    entry_counts_by_jur: dict[str, int] = {j["code"]: 0 for j in jurisdictions}
    dim_counts: dict[str, int] = {d["id"]: 0 for d in dimensions}
    flat_entries: list[dict[str, Any]] = []
    all_categories_flat: list[dict[str, Any]] = []

    for col in collections:
        meta = col["meta"]
        cat_map = {c["id"]: c for c in col["categories"]}
        for cat in col["categories"]:
            all_categories_flat.append(
                {
                    "collection": meta["id"],
                    "id": cat["id"],
                    "name": cat["name"],
                    "name_fr": cat.get("name_fr", cat["name"]),
                    "dimension": cat.get("dimension", ""),
                    "count": len(col["by_cat"].get(cat["id"], [])),
                }
            )
        for entry in col["entries"]:
            jur = entry["_jurisdiction"]
            col_counts_by_jur.setdefault(jur, set()).add(meta["id"])
            entry_counts_by_jur[jur] = entry_counts_by_jur.get(jur, 0) + 1
            cat_info = cat_map.get(entry["category"], {})
            dim_id = cat_info.get("dimension", "")
            if dim_id in dim_counts:
                dim_counts[dim_id] += 1
            clean_entry = {k: v for k, v in entry.items() if not k.startswith("_")}
            clean_entry["collection"] = meta["id"]
            clean_entry["collection_name"] = meta["name"]
            clean_entry["jurisdiction"] = jur
            clean_entry["city"] = entry["_city"]
            clean_entry["category_name"] = cat_info.get("name", entry["category"])
            clean_entry["dimension"] = dim_id
            flat_entries.append(clean_entry)

    flat_entries.sort(key=lambda e: (e["name"].lower(), e["collection"], e["id"]))
    counts_by_jur = {j["code"]: (len(col_counts_by_jur.get(j["code"], set())), entry_counts_by_jur.get(j["code"], 0)) for j in jurisdictions}
    active_jur_count = sum(1 for _, (_, ec) in counts_by_jur.items() if ec > 0)

    out: dict[str, str] = {}

    # 1. Home page (/)
    first_col = collections[0]
    first_meta = first_col["meta"]
    dim_cards = "".join(
        f'<article class="card">'
        f'<div class="badge-row"><span class="badge badge-tier">{dim_counts.get(d["id"], 0)} {_bi("resources", "ressources")}</span></div>'
        f'<h3>{_bi(d["name_en"], d["name_fr"])}</h3>'
        f'<p class="card-desc">{_bi(d["description_en"], d["description_fr"])}</p>'
        f'<p class="card-link-row"><a class="btn btn-secondary btn-small" href="/explore/">{_bi("Explore resources", "Explorer")}</a></p>'
        "</article>"
        for d in dimensions
    )
    home_body = (
        '<section class="banner" role="status"><div class="banner-body"><span aria-hidden="true">&#9670;</span><div>'
        f'<p class="banner-title">{_bi("Alpha Launch — Collection #1 Imported: Toronto 3D Index (84 Resources)", "Lancement alpha — Collection n° 1 importée : Index 3D de Toronto (84 ressources)")}</p>'
        f'<p class="banner-detail">{_bi("EyeEh-deep is a layered, multi-dimensional public repository for open content related to Canada. Canada-only access, zero Workers, zero cookies, pure-static JSON & Atom APIs.", "EyeEh-deep est un répertoire public multidimensionnel pour le contenu ouvert lié au Canada. Accès réservé au Canada, zéro Worker, zéro témoin, API JSON et Atom statiques.")}</p>'
        "</div></div></section>"
        '<section class="hero">'
        f'<h1>{_bi("EyeEh-deep — Open Canadian Content Repository", "EyeEh-deep — Répertoire ouvert de contenu canadien")}</h1>'
        f'<p class="hero-lead">{_bi("A curated, schema-validated, multi-collection index of open Canadian 3D models, digital twins, geospatial layers, simulations, archives, and civic resources — built for conflict-free contributions by humans and AI agents.", "Un répertoire organisé, validé par schéma et multicollection de modèles 3D, jumeaux numériques, couches géospatiales, simulations, archives et ressources civiques du Canada — conçu pour les contributions collaboratives humaines et par agents IA.")}</p>'
        '<div class="kpi-strip">'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Collections", "Collections")}</span><span class="kpi-value">{stats["collections"]}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Indexed Resources", "Ressources indexées")}</span><span class="kpi-value">{stats["entries"]}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Free / Open", "Gratuit / Ouvert")}</span><span class="kpi-value">{stats["free_open"]}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Open Source", "Code ouvert")}</span><span class="kpi-value">{stats["open_source"]}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("High-Confidence", "Haute confiance")}</span><span class="kpi-value">{stats["high_conf"]}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Active Jurisdictions", "Juridictions actives")}</span><span class="kpi-value">{active_jur_count} / 14</span></div>'
        "</div></section>"
        '<section class="card search-panel" aria-labelledby="quick-search-heading">'
        f'<h2 id="quick-search-heading">{_bi("Search Across All Indexed Resources", "Rechercher parmi toutes les ressources indexées")}</h2>'
        '<search><form class="filter-bar" action="/explore/" method="get">'
        '<div class="field-group">'
        f'<label for="home-q">{_bi("Keyword", "Mot-clé")}</label>'
        '<input id="home-q" name="q" type="search" placeholder="Toronto, LiDAR, digital twin, PATH, Minecraft...">'
        "</div>"
        '<div class="field-group">'
        f'<label for="home-jur">{_bi("Jurisdiction", "Juridiction")}</label>'
        '<select id="home-jur" name="jur">'
        '<option value="">All jurisdictions</option>'
        + "".join(f'<option value="{j["code"]}">{j["code"]} — {_e(j["name_en"])}</option>' for j in jurisdictions)
        + "</select></div>"
        f'<button type="submit" class="btn btn-primary">{_bi("Explore", "Explorer")}</button>'
        "</form></search></section>"
        '<section class="section-block">'
        '<div class="section-header-row">'
        f'<h2>{_bi("Featured Collection", "Collection en vedette")}</h2>'
        f'<a class="btn btn-secondary btn-small" href="/collections/">{_bi("All collections", "Toutes les collections")}</a>'
        "</div>"
        '<article class="card card-featured">'
        f'<div class="badge-row"><span class="badge badge-jur">{_e(first_meta["jurisdiction"])}</span>'
        f'<span class="badge badge-tier">{len(first_col["entries"])} {_bi("resources", "ressources")}</span>'
        f'<span class="badge">{len(first_col["categories"])} {_bi("categories", "catégories")}</span>'
        f'<span class="badge badge-ok">{_bi("Active", "Actif")}</span></div>'
        f'<h3><a href="/collections/{_e(first_meta["id"])}/">{_bi(first_meta["name"], first_meta["name_fr"])}</a></h3>'
        f'<p class="card-desc">{_bi(first_meta["summary"], first_meta["summary_fr"])}</p>'
        f'<div class="card-link-row"><a class="btn btn-primary btn-small" href="/collections/{_e(first_meta["id"])}/">{_bi("Browse Collection", "Parcourir la collection")}</a>'
        f'<a class="btn btn-secondary btn-small" href="/explore/?collection={_e(first_meta["id"])}">{_bi("Filter in Explorer", "Filtrer dans l\u2019explorateur")}</a>'
        f'<a class="btn btn-secondary btn-small" href="{_e(first_meta.get("imported_from", REPO_URL))}" rel="noopener noreferrer">{_bi("Source Repo", "Dépôt source")}</a></div>'
        "</article></section>"
        '<section class="section-block">'
        f'<h2>{_bi("Explore by Canadian Jurisdiction (CA + 13 P/Ts)", "Explorer par juridiction canadienne (CA + 13 P/T)")}</h2>'
        f"{_render_cartogram(jurisdictions, counts_by_jur)}</section>"
        '<section class="section-block">'
        f'<h2>{_bi("Six Open-Content Dimensions", "Six dimensions de contenu ouvert")}</h2>'
        f'<div class="card-grid">{dim_cards}</div></section>'
    )
    out["index.html"] = _render_page(
        title="EyeEh-deep — Open Canadian Content Repository",
        description="Layered, multi-dimensional public repository for open Canadian content, starting with the Toronto 3D Index (84 curated resources).",
        canonical_path="/",
        active_nav="home",
        body_html=home_body,
    )

    # 2. Interactive Faceted Explorer (/explore/)
    col_options = "".join(f'<option value="{_e(c["meta"]["id"])}">{_e(c["meta"]["name"])}</option>' for c in collections)
    jur_options = "".join(f'<option value="{j["code"]}">{j["code"]} — {_e(j["name_en"])}</option>' for j in jurisdictions)
    cat_options = "".join(
        f'<option value="{_e(cat["id"])}">{_e(cat["name"])}</option>'
        for col in collections
        for cat in col["categories"]
    )
    acc_options = "".join(f'<option value="{k}">{_e(v[0])}</option>' for k, v in ACCESS_LABELS.items())
    st_options = "".join(f'<option value="{k}">{_e(v[0])}</option>' for k, v in STATUS_LABELS.items())
    explore_body = (
        '<section class="hero">'
        f'<h1>{_bi("Explore Open Canadian Content", "Explorer le contenu ouvert canadien")}</h1>'
        f'<p class="hero-lead">{_bi("Filter all indexed resources client-side from the static JSON catalog (/v1/catalog/entries.json). Zero Workers, zero server tracking.", "Filtrez toutes les ressources côté client depuis le catalogue JSON statique (/v1/catalog/entries.json). Zéro Worker, zéro suivi serveur.")}</p>'
        "</section>"
        '<section class="card">'
        '<search><form id="explorer-form" class="filter-bar" action="/explore/" method="get">'
        f'<div class="field-group"><label for="exp-q">{_bi("Search", "Recherche")}</label><input id="exp-q" type="search" placeholder="Name, tag, tech, format..."></div>'
        f'<div class="field-group"><label for="exp-collection">{_bi("Collection", "Collection")}</label><select id="exp-collection"><option value="">All</option>{col_options}</select></div>'
        f'<div class="field-group"><label for="exp-jur">{_bi("Jurisdiction", "Juridiction")}</label><select id="exp-jur"><option value="">All</option>{jur_options}</select></div>'
        f'<div class="field-group"><label for="exp-category">{_bi("Category", "Catégorie")}</label><select id="exp-category"><option value="">All</option>{cat_options}</select></div>'
        f'<div class="field-group"><label for="exp-access">{_bi("Access", "Accès")}</label><select id="exp-access"><option value="">All</option>{acc_options}</select></div>'
        f'<div class="field-group"><label for="exp-status">{_bi("Status", "Statut")}</label><select id="exp-status"><option value="">All</option>{st_options}</select></div>'
        f'<div class="field-group"><label for="exp-confidence">{_bi("Confidence", "Confiance")}</label><select id="exp-confidence"><option value="">All</option><option value="high">High</option><option value="medium">Medium</option><option value="low">Low</option></select></div>'
        f'<div class="field-group"><label for="exp-sort">{_bi("Sort", "Tri")}</label><select id="exp-sort"><option value="name">Name (A–Z)</option><option value="recent">Recently Verified</option><option value="confidence">Confidence</option></select></div>'
        f'<label class="field-check"><input id="exp-os" type="checkbox"> {_bi("Open Source only", "Code ouvert seul")}</label>'
        f'<button type="button" id="exp-reset" class="btn btn-secondary btn-small">{_bi("Reset", "Réinitialiser")}</button>'
        "</form></search>"
        '<p id="explorer-count" class="hint-line" aria-live="polite">Loading catalog...</p>'
        "</section>"
        '<section class="section-block"><div id="explorer-results" class="card-grid-wide"></div></section>'
        '<dialog id="entry-detail-dialog" class="entry-dialog" closedby="any" aria-labelledby="entry-dialog-title">'
        '<div class="dialog-header">'
        '<h2 id="entry-dialog-title">Resource details</h2>'
        f'<button type="button" id="entry-dialog-close" class="btn btn-secondary btn-small">{_bi("Close", "Fermer")}</button>'
        "</div>"
        '<div id="entry-dialog-body"></div>'
        "</dialog>"
    )
    out["explore/index.html"] = _render_page(
        title="Explorer | EyeEh-deep",
        description="Search and filter all curated open Canadian resources in EyeEh-deep.",
        canonical_path="/explore/",
        active_nav="explore",
        body_html=explore_body,
    )

    # 3. Collections Directory (/collections/) & Per-Collection + Category pages
    col_cards = []
    for col in collections:
        m = col["meta"]
        col_cards.append(
            '<article class="card card-featured">'
            f'<div class="badge-row"><span class="badge badge-jur">{_e(m["jurisdiction"])}</span>'
            f'<span class="badge badge-tier">{len(col["entries"])} {_bi("resources", "ressources")}</span>'
            f'<span class="badge">{len(col["categories"])} {_bi("categories", "catégories")}</span></div>'
            f'<h2><a href="/collections/{_e(m["id"])}/">{_bi(m["name"], m["name_fr"])}</a></h2>'
            f'<p class="card-desc">{_bi(m["summary"], m["summary_fr"])}</p>'
            f'<div class="card-link-row"><a class="btn btn-primary btn-small" href="/collections/{_e(m["id"])}/">{_bi("Open Collection", "Ouvrir")}</a>'
            f'<a class="btn btn-secondary btn-small" href="/v1/collections/{_e(m["id"])}.json">JSON API</a></div>'
            "</article>"
        )
    col_dir_body = (
        '<section class="hero">'
        f'<h1>{_bi("Collections", "Collections")}</h1>'
        f'<p class="hero-lead">{_bi("EyeEh-deep organizes Canadian open content into modular, independently curated collections. Start a new collection for your city, province, or domain via pull request.", "EyeEh-deep organise le contenu ouvert canadien en collections modulaires. Lancez une nouvelle collection pour votre ville, province ou domaine par pull request.")}</p>'
        "</section>"
        f'<section class="card-grid-wide">{"".join(col_cards)}</section>'
        '<section class="section-block card">'
        f'<h2>{_bi("Planned Canadian Collections", "Collections canadiennes prévues")}</h2>'
        '<ul class="clean-list">'
        '<li><code>vancouver-3d</code> (BC) — Metro Vancouver LiDAR, sea-level rise, SkyTrain, digital twins</li>'
        '<li><code>montreal-3d</code> (QC) — Maquette 3D officielle, RÉSO underground, Données Québec</li>'
        '<li><code>ottawa-gatineau-3d</code> (ON / QC / CA) — National Capital Region, Carleton CIMS, heritage scans</li>'
        '<li><code>calgary-edmonton-3d</code> (AB) — +15 skyway, LRT corridors, hydrology &amp; open 3D buildings</li>'
        '<li><code>canada-heritage-3d</code> &amp; <code>canada-open-archives</code> (CA) — Historic sites, archives &amp; open media</li>'
        "</ul>"
        f'<p class="card-link-row"><a class="btn btn-secondary btn-small" href="/contribute/">{_bi("Propose a Collection", "Proposer une collection")}</a></p>'
        "</section>"
    )
    out["collections/index.html"] = _render_page(
        title="Collections | EyeEh-deep",
        description="Modular collections of open Canadian content indexed in EyeEh-deep.",
        canonical_path="/collections/",
        active_nav="collections",
        body_html=col_dir_body,
    )

    for col in collections:
        m = col["meta"]
        cid = m["id"]
        cat_cards_html = []
        all_entry_cards_html = []
        for cat in col["categories"]:
            c_entries = col["by_cat"].get(cat["id"], [])
            cat_cards_html.append(
                '<article class="card">'
                f'<div class="badge-row"><span class="badge badge-tier">{len(c_entries)} {_bi("entries", "entrées")}</span></div>'
                f'<h3><a href="/collections/{_e(cid)}/{_e(cat["id"])}/">{_bi(cat["name"], cat.get("name_fr", cat["name"]))}</a></h3>'
                f'<p class="card-desc">{_bi(cat["description"], cat.get("description_fr", cat["description"]))}</p>'
                f'<p class="card-link-row"><a class="btn btn-secondary btn-small" href="/collections/{_e(cid)}/{_e(cat["id"])}/">{_bi("View category", "Voir la catégorie")}</a></p>'
                "</article>"
            )
            cat_body = (
                f'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">{_bi("Home", "Accueil")}</a> / '
                f'<a href="/collections/">{_bi("Collections", "Collections")}</a> / '
                f'<a href="/collections/{_e(cid)}/">{_e(m["name"])}</a> / {_e(cat["short_name"])}</nav>'
                '<section class="hero">'
                f'<h1>{_bi(cat["name"], cat.get("name_fr", cat["name"]))}</h1>'
                f'<p class="hero-lead">{_bi(cat["description"], cat.get("description_fr", cat["description"]))}</p>'
                '<div class="field-group">'
                f'<label for="quick-filter-input">{_bi("Filter this category", "Filtrer cette catégorie")}</label>'
                '<input id="quick-filter-input" type="search" placeholder="Filter by name, tag, format, creator...">'
                "</div>"
                f'<p id="quick-filter-status" class="hint-line" aria-live="polite">{len(c_entries)} resources</p>'
                "</section>"
                '<section class="card-grid-wide" data-filterable-cards="true">'
                + "".join(_render_entry_card(e, cat["name"]) for e in c_entries)
                + "</section>"
            )
            out[f"collections/{cid}/{cat['id']}/index.html"] = _render_page(
                title=f"{cat['name']} | {m['name']} | EyeEh-deep",
                description=cat["description"],
                canonical_path=f"/collections/{cid}/{cat['id']}/",
                active_nav="collections",
                body_html=cat_body,
            )
            for e in c_entries:
                all_entry_cards_html.append(_render_entry_card(e, cat["name"]))

        col_body = (
            f'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">{_bi("Home", "Accueil")}</a> / '
            f'<a href="/collections/">{_bi("Collections", "Collections")}</a> / {_e(m["name"])}</nav>'
            '<section class="hero">'
            f'<div class="badge-row"><span class="badge badge-jur">{_e(m["jurisdiction"])}</span>'
            f'<span class="badge badge-tier">{len(col["entries"])} {_bi("resources", "ressources")}</span>'
            f'<span class="badge">{len(col["categories"])} {_bi("categories", "catégories")}</span></div>'
            f'<h1>{_bi(m["name"], m["name_fr"])}</h1>'
            f'<p class="hero-lead">{_bi(m["summary"], m["summary_fr"])}</p>'
            f'<div class="banner-actions"><a class="btn btn-primary btn-small" href="/explore/?collection={_e(cid)}">{_bi("Open in Explorer", "Ouvrir dans l\u2019explorateur")}</a>'
            f'<a class="btn btn-secondary btn-small" href="/v1/collections/{_e(cid)}.json">JSON API</a>'
            + (
                f'<a class="btn btn-secondary btn-small" href="{_e(m["imported_from"])}" rel="noopener noreferrer">{_bi("Original Repo", "Dépôt d\u2019origine")}</a>'
                if m.get("imported_from")
                else ""
            )
            + "</div></section>"
            '<section class="section-block">'
            f'<h2>{_bi("Categories", "Catégories")}</h2>'
            f'<div class="card-grid">{"".join(cat_cards_html)}</div></section>'
            '<section class="section-block">'
            '<div class="section-header-row">'
            f'<h2>{_bi("All Entries in This Collection", "Toutes les entrées de cette collection")}</h2>'
            f'<p id="quick-filter-status" class="hint-line" aria-live="polite">{len(col["entries"])} resources</p>'
            "</div>"
            '<div class="field-group">'
            f'<label for="quick-filter-input">{_bi("Quick filter", "Filtre rapide")}</label>'
            '<input id="quick-filter-input" type="search" placeholder="Filter all entries in this collection...">'
            "</div>"
            f'<section class="section-block card-grid-wide" data-filterable-cards="true">{"".join(all_entry_cards_html)}</section>'
            "</section>"
        )
        out[f"collections/{cid}/index.html"] = _render_page(
            title=f"{m['name']} | EyeEh-deep",
            description=m["summary"],
            canonical_path=f"/collections/{cid}/",
            active_nav="collections",
            body_html=col_body,
        )

    # 4. Jurisdictions (/jurisdictions/ + 14 pages)
    jur_dir_body = (
        '<section class="hero">'
        f'<h1>{_bi("Canadian Jurisdictions (CA + 13 P/Ts)", "Juridictions canadiennes (CA + 13 P/T)")}</h1>'
        f'<p class="hero-lead">{_bi("Select any federal, provincial, or territorial tile to browse indexed collections and open opportunities for new contributions.", "Sélectionnez une tuile fédérale, provinciale ou territoriale pour parcourir les collections indexées et les possibilités de contribution.")}</p>'
        "</section>"
        f"{_render_cartogram(jurisdictions, counts_by_jur)}"
    )
    out["jurisdictions/index.html"] = _render_page(
        title="Jurisdictions | EyeEh-deep",
        description="Browse EyeEh-deep open Canadian content collections across all 14 federal, provincial, and territorial jurisdictions.",
        canonical_path="/jurisdictions/",
        active_nav="jurisdictions",
        body_html=jur_dir_body,
    )
    for jur in jurisdictions:
        code = jur["code"]
        jur_cols = [c for c in collections if c["meta"]["jurisdiction"] == code]
        col_c, ent_c = counts_by_jur.get(code, (0, 0))
        if jur_cols:
            inner = '<div class="card-grid-wide">' + "".join(
                '<article class="card card-featured">'
                f'<div class="badge-row"><span class="badge badge-jur">{_e(code)}</span>'
                f'<span class="badge badge-tier">{len(c["entries"])} {_bi("resources", "ressources")}</span></div>'
                f'<h3><a href="/collections/{_e(c["meta"]["id"])}/">{_bi(c["meta"]["name"], c["meta"]["name_fr"])}</a></h3>'
                f'<p class="card-desc">{_bi(c["meta"]["summary"], c["meta"]["summary_fr"])}</p>'
                f'<p class="card-link-row"><a class="btn btn-primary btn-small" href="/collections/{_e(c["meta"]["id"])}/">{_bi("Browse Collection", "Parcourir")}</a></p>'
                "</article>"
                for c in jur_cols
            ) + "</div>"
        else:
            inner = (
                '<section class="card">'
                f'<h2>{_bi("Open for Contributions", "Ouvert aux contributions")}</h2>'
                f'<p class="card-desc">{_bi(f"No dedicated collection has been launched for {jur["name_en"]} yet. Help seed the first collection by opening a pull request under data/collections/.", f"Aucune collection dédiée n\u2019est encore lancée pour {jur["name_fr"]}. Proposez la première collection via pull request.")}</p>'
                f'<p class="card-link-row"><a class="btn btn-primary btn-small" href="/contribute/">{_bi("How to Contribute", "Comment contribuer")}</a> '
                '<a class="btn btn-secondary btn-small" href="https://govdata.eyeeh.ca/jurisdictions/'
                + code.lower()
                + '/" rel="noopener noreferrer">EyeEh GovData ('
                + code
                + ")</a></p></section>"
            )
        jur_body = (
            f'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">{_bi("Home", "Accueil")}</a> / '
            f'<a href="/jurisdictions/">{_bi("Jurisdictions", "Juridictions")}</a> / {_e(code)}</nav>'
            '<section class="hero">'
            f'<h1>{_bi(f"{jur["name_en"]} ({code})", f"{jur["name_fr"]} ({code})")}</h1>'
            f'<p class="hero-lead">{col_c} collection(s) · {ent_c} indexed resource(s).</p>'
            "</section>"
            f"{inner}"
        )
        out[f"jurisdictions/{code.lower()}/index.html"] = _render_page(
            title=f"{jur['name_en']} ({code}) | EyeEh-deep",
            description=f"Open Canadian content collections in EyeEh-deep for {jur['name_en']} ({code}).",
            canonical_path=f"/jurisdictions/{code.lower()}/",
            active_nav="jurisdictions",
            body_html=jur_body,
        )

    # 5. API Docs (/api/)
    api_body = (
        '<section class="hero">'
        f'<h1>{_bi("Static JSON API & Atom Feed", "API JSON statique et flux Atom")}</h1>'
        f'<p class="hero-lead">{_bi("All endpoints are pre-generated pure-static files served directly from Cloudflare Pages with CORS enabled and zero Worker invocations.", "Tous les points de terminaison sont des fichiers statiques pré-générés servis directement depuis Cloudflare Pages avec CORS activé et zéro Worker.")}</p>'
        "</section>"
        '<div class="table-wrap"><table class="data-table"><caption>EyeEh-deep Static API Endpoints</caption>'
        '<thead><tr><th scope="col">Endpoint</th><th scope="col">Format</th><th scope="col">Description</th></tr></thead><tbody>'
        '<tr><td><a href="/v1/catalog/index.json"><code>/v1/catalog/index.json</code></a></td><td>JSON</td><td>Counts, collections, dimensions, jurisdictions, and endpoint index</td></tr>'
        '<tr><td><a href="/v1/catalog/entries.json"><code>/v1/catalog/entries.json</code></a></td><td>JSON</td><td>Normalized flat list of all indexed resources across all collections</td></tr>'
        '<tr><td><a href="/v1/collections/toronto-3d.json"><code>/v1/collections/toronto-3d.json</code></a></td><td>JSON</td><td>Full <code>toronto-3d</code> collection metadata, 11 categories, and 84 entries</td></tr>'
        '<tr><td><a href="/v1/schemas/entry.schema.json"><code>/v1/schemas/entry.schema.json</code></a></td><td>JSON Schema</td><td>Draft 2020-12 schema for individual entries</td></tr>'
        '<tr><td><a href="/v1/schemas/collection.schema.json"><code>/v1/schemas/collection.schema.json</code></a></td><td>JSON Schema</td><td>Draft 2020-12 schema for collection metadata</td></tr>'
        '<tr><td><a href="/feeds/updates.xml"><code>/feeds/updates.xml</code></a></td><td>Atom 1.0 XML</td><td>Recently verified resources across EyeEh-deep (<code>&lt;summary type="text"&gt;</code>)</td></tr>'
        "</tbody></table></div>"
        '<section class="section-block card">'
        '<h2>Example</h2>'
        '<pre role="region" aria-label="curl example" tabindex="0"><code>curl -sS https://deep.eyeeh.ca/v1/catalog/index.json</code></pre>'
        "</section>"
    )
    out["api/index.html"] = _render_page(
        title="Static API | EyeEh-deep",
        description="Static JSON API, JSON Schemas, and Atom feed documentation for EyeEh-deep.",
        canonical_path="/api/",
        active_nav="api",
        body_html=api_body,
    )

    # 6. Contribute (/contribute/)
    contrib_body = (
        '<section class="hero">'
        f'<h1>{_bi("Contribute (Humans & AI Agents)", "Contribuer (Humains et agents IA)")}</h1>'
        f'<p class="hero-lead">{_bi("Every resource lives in its own YAML file so parallel pull requests never collide. Read AGENTS.md for full invariants and anti-hallucination verification rules.", "Chaque ressource vit dans son propre fichier YAML afin d\u2019éviter les conflits entre pull requests. Consultez AGENTS.md pour les règles complètes.")}</p>'
        "</section>"
        '<div class="card-grid">'
        '<article class="card">'
        f'<h2>{_bi("1. Add an Entry", "1. Ajouter une entrée")}</h2>'
        '<p class="card-desc">Create one file per resource at <code>data/collections/&lt;collection&gt;/entries/&lt;category&gt;/&lt;id&gt;.yaml</code>.</p>'
        f'<p class="card-link-row"><a class="btn btn-primary btn-small" href="{REPO_URL}/blob/main/docs/PR_WORKFLOW.md" rel="noopener noreferrer">PR Workflow</a></p>'
        "</article>"
        '<article class="card">'
        f'<h2>{_bi("2. Run AI Research", "2. Recherche assistée par IA")}</h2>'
        '<p class="card-desc">Use the channel-specific playbooks for X, Bluesky, Reddit, YouTube, GitHub, LinkedIn, and academic portals.</p>'
        f'<p class="card-link-row"><a class="btn btn-secondary btn-small" href="{REPO_URL}/blob/main/docs/AI_RESEARCH_PLAYBOOK.md" rel="noopener noreferrer">AI Research Playbook</a></p>'
        "</article>"
        '<article class="card">'
        f'<h2>{_bi("3. Open an Issue (No Git)", "3. Ouvrir un ticket (sans Git)")}</h2>'
        '<p class="card-desc">Suggest a Canadian open resource or flag a broken link directly on GitHub.</p>'
        f'<p class="card-link-row"><a class="btn btn-secondary btn-small" href="{REPO_URL}/issues/new/choose" rel="noopener noreferrer">GitHub Issues</a></p>'
        "</article>"
        "</div>"
        '<section class="section-block card">'
        f'<h2>{_bi("Zero-Dependency Local Validation", "Validation locale sans dépendance externe")}</h2>'
        '<pre role="region" aria-label="Validation commands" tabindex="0"><code>python3 scripts/validate.py\npython3 scripts/build_catalog.py --check\npython3 scripts/build_site.py --check\npython3 scripts/verify_repo.py</code></pre>'
        "</section>"
    )
    out["contribute/index.html"] = _render_page(
        title="Contribute | EyeEh-deep",
        description="How humans and AI agents contribute entries and new Canadian open-content collections to EyeEh-deep.",
        canonical_path="/contribute/",
        active_nav="contribute",
        body_html=contrib_body,
    )

    # 7. About (/about/)
    about_body = (
        '<section class="hero">'
        f'<h1>{_bi("About EyeEh-deep", "À propos d\u2019EyeEh-deep")}</h1>'
        f'<p class="hero-lead">{_bi("EyeEh-deep is the layered, multi-dimensional open-content repository inside the EyeEh ecosystem, complementing real-time status monitoring (eyeeh.ca) and official government open-data mirroring (govdata.eyeeh.ca).", "EyeEh-deep est le répertoire multidimensionnel de contenu ouvert de l\u2019écosystème EyeEh, complémentaire à la surveillance de statut (eyeeh.ca) et aux données gouvernementales ouvertes (govdata.eyeeh.ca).")}</p>'
        "</section>"
        '<div class="card-grid">'
        '<article class="card">'
        f'<h2>{_bi("Origin & License", "Origine et licence")}</h2>'
        '<p class="card-desc">Collection #1 (<code>toronto-3d</code>) was imported from <a href="https://github.com/adpaolucci/toronto-3d-index" rel="noopener noreferrer">adpaolucci/toronto-3d-index</a>. Repository metadata, schemas, and tooling are Apache-2.0; indexed third-party works keep their own licenses.</p>'
        "</article>"
        '<article class="card">'
        f'<h2>{_bi("Verification Rubric", "Critères de vérification")}</h2>'
        '<p class="card-desc">Every entry records <code>verification.method</code> (<code>hands-on-tested</code>, <code>fetched-page</code>, <code>github-api</code>, <code>search-snippet</code>, <code>community-report</code>) and <code>confidence</code> (<code>high</code>, <code>medium</code>, <code>low</code>).</p>'
        "</article>"
        '<article class="card">'
        f'<h2>{_bi("Ecosystem", "Écosystème")}</h2>'
        '<ul class="clean-list">'
        '<li><a href="https://eyeeh.ca/" rel="noopener noreferrer">eyeeh.ca</a> — Canadian service &amp; infrastructure status</li>'
        '<li><a href="https://govdata.eyeeh.ca/" rel="noopener noreferrer">govdata.eyeeh.ca</a> — SHA-256 mirrored Canadian open government data</li>'
        f'<li><a href="{REPO_URL}" rel="noopener noreferrer">TitanHold/EyeEh-deep</a> — SHA-256 Git repository</li>'
        "</ul></article>"
        "</div>"
    )
    out["about/index.html"] = _render_page(
        title="About | EyeEh-deep",
        description="Mission, provenance, verification rubric, and EyeEh ecosystem context for EyeEh-deep.",
        canonical_path="/about/",
        active_nav="about",
        body_html=about_body,
    )

    # 8. Region-Unavailable (ZERO <script> tags!)
    region_body = (
        '<section class="card error-card" aria-labelledby="region-heading">'
        '<div class="banner"><p class="banner-title">Canadian Access Only / Accès réservé au Canada</p>'
        '<p class="banner-detail">Availability is restricted by geographic region (CA).</p></div>'
        '<h1 id="region-heading">This website isn\'t meant for your region</h1>'
        "<p>EyeEh-deep serves its curated Canadian open-content explorer and static API exclusively to visitors connecting from Canada.</p>"
        "<p>If you are physically in Canada and see this notice, please disconnect from any non-Canadian VPN, corporate tunnel, or proxy and reload this page.</p>"
        "<hr>"
        '<h2 lang="fr">Ce site Web n\'est pas destiné à votre région</h2>'
        '<p lang="fr">EyeEh-deep diffuse son explorateur de contenu ouvert canadien exclusivement aux visiteurs situés au Canada. Si vous êtes au Canada, désactivez tout VPN ou mandataire hors Canada et rechargez la page.</p>'
        '<div class="banner-actions"><a class="btn btn-primary" href="/">Retry Connection</a>'
        f'<a class="btn btn-secondary" href="{REPO_URL}" rel="noopener noreferrer">GitHub Repository</a></div>'
        "</section>"
    )
    out["region-unavailable/index.html"] = _render_page(
        title="EyeEh-deep — Not Available in Your Region",
        description="EyeEh-deep is intended for Canadian users and organizations.",
        canonical_path="/region-unavailable/",
        active_nav="",
        body_html=region_body,
        include_script=False,
        noindex=True,
    )

    # 9. 404 (ZERO <script> tags!)
    not_found_body = (
        '<section class="card error-card">'
        '<p class="error-code">404</p>'
        "<h1>Page not found</h1>"
        "<p>The requested page does not exist on EyeEh-deep.</p>"
        '<div class="banner-actions"><a class="btn btn-primary" href="/">Return Home</a>'
        '<a class="btn btn-secondary" href="/explore/">Open Explorer</a></div>'
        "</section>"
    )
    out["404.html"] = _render_page(
        title="404 — Not Found | EyeEh-deep",
        description="Page not found on EyeEh-deep.",
        canonical_path="/404.html",
        active_nav="",
        body_html=not_found_body,
        include_script=False,
        noindex=True,
    )

    # 10. Static JSON API & JSON Schemas
    catalog_index = {
        "schema_version": 1,
        "site_origin": SITE_ORIGIN,
        "repository": REPO_URL,
        "geo_policy": "CA_only",
        "counts": {
            "collections": stats["collections"],
            "categories": stats["categories"],
            "entries": stats["entries"],
            "free_open": stats["free_open"],
            "open_source": stats["open_source"],
            "high_confidence": stats["high_conf"],
            "active_jurisdictions": active_jur_count,
        },
        "last_verified": stats["last_verified"],
        "collections": [
            {
                "id": c["meta"]["id"],
                "name": c["meta"]["name"],
                "name_fr": c["meta"]["name_fr"],
                "summary": c["meta"]["summary"],
                "jurisdiction": c["meta"]["jurisdiction"],
                "city": c["meta"].get("city", ""),
                "entry_count": len(c["entries"]),
                "category_count": len(c["categories"]),
                "api_url": f"{SITE_ORIGIN}/v1/collections/{c['meta']['id']}.json",
            }
            for c in collections
        ],
        "dimensions": dimensions,
        "jurisdictions": jurisdictions,
        "endpoints": {
            "catalog_index": f"{SITE_ORIGIN}/v1/catalog/index.json",
            "entries": f"{SITE_ORIGIN}/v1/catalog/entries.json",
            "entry_schema": f"{SITE_ORIGIN}/v1/schemas/entry.schema.json",
            "collection_schema": f"{SITE_ORIGIN}/v1/schemas/collection.schema.json",
            "atom_feed": f"{SITE_ORIGIN}/feeds/updates.xml",
        },
    }
    out["v1/catalog/index.json"] = _canonical_json(catalog_index)
    out["v1/catalog/entries.json"] = _canonical_json(
        {
            "schema_version": 1,
            "last_verified": stats["last_verified"],
            "count": len(flat_entries),
            "categories": all_categories_flat,
            "entries": flat_entries,
        }
    )
    for col in collections:
        m = col["meta"]
        col_entries = [e for e in flat_entries if e["collection"] == m["id"]]
        out[f"v1/collections/{m['id']}.json"] = _canonical_json(
            {
                "schema_version": 1,
                "collection": m,
                "categories": col["categories"],
                "count": len(col_entries),
                "entries": col_entries,
            }
        )
    out["v1/schemas/entry.schema.json"] = (repo_root / "schema" / "entry.schema.json").read_text(encoding="utf-8")
    out["v1/schemas/collection.schema.json"] = (repo_root / "schema" / "collection.schema.json").read_text(encoding="utf-8")

    # 11. Atom 1.0 Feed (/feeds/updates.xml) — <summary type="text"> only (D5)
    updated_date = stats["last_verified"] or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    updated_iso = f"{updated_date}T00:00:00Z"
    feed = ET.Element("feed", {"xmlns": "http://www.w3.org/2005/Atom"})
    ET.SubElement(feed, "id").text = f"{SITE_ORIGIN}/feeds/updates.xml"
    ET.SubElement(feed, "title").text = "EyeEh-deep — Open Canadian Content Updates"
    ET.SubElement(feed, "updated").text = updated_iso
    ET.SubElement(feed, "link", {"href": f"{SITE_ORIGIN}/", "rel": "alternate"})
    ET.SubElement(feed, "link", {"href": f"{SITE_ORIGIN}/feeds/updates.xml", "rel": "self"})
    author_el = ET.SubElement(feed, "author")
    ET.SubElement(author_el, "name").text = "EyeEh-deep"

    feed_entries = sorted(
        flat_entries,
        key=lambda e: (e.get("last_verified", ""), e.get("name", "")),
        reverse=True,
    )[:50]
    for e in feed_entries:
        item = ET.SubElement(feed, "entry")
        ET.SubElement(item, "id").text = f"{SITE_ORIGIN}/collections/{e['collection']}/{e['category']}/#{e['id']}"
        ET.SubElement(item, "title").text = f"[{e['collection']}] {e['name']}"
        ET.SubElement(item, "updated").text = f"{e.get('last_verified', updated_date)}T00:00:00Z"
        ET.SubElement(item, "link", {"href": e["url"], "rel": "alternate"})
        summary_el = ET.SubElement(item, "summary", {"type": "text"})
        summary_el.text = e.get("summary", "")[:400]
    ET.indent(feed, space="  ")
    out["feeds/updates.xml"] = '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(feed, encoding="unicode") + "\n"

    # 12. Discovery files (robots.txt, llms.txt, security.txt, sitemap.xml)
    out["robots.txt"] = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /region-unavailable/\n"
        f"Sitemap: {SITE_ORIGIN}/sitemap.xml\n"
    )
    out["llms.txt"] = (
        "# EyeEh-deep\n\n"
        "> Layered, multi-dimensional public repository for open content related to Canada.\n\n"
        f"- Web Explorer: {SITE_ORIGIN}/\n"
        f"- Catalog Index JSON: {SITE_ORIGIN}/v1/catalog/index.json\n"
        f"- All Entries JSON: {SITE_ORIGIN}/v1/catalog/entries.json\n"
        f"- Toronto 3D Collection JSON: {SITE_ORIGIN}/v1/collections/toronto-3d.json\n"
        f"- Atom Feed: {SITE_ORIGIN}/feeds/updates.xml\n"
        f"- Source Repository: {REPO_URL}\n"
    )
    out[".well-known/security.txt"] = (
        "Contact: mailto:security@titanhold.ca\n"
        f"Contact: {REPO_URL}/security/advisories/new\n"
        f"Policy: {REPO_URL}/blob/main/SECURITY.md\n"
        "Preferred-Languages: en, fr\n"
        "Expires: 2027-12-31T23:59:59.000Z\n"
        f"Canonical: {SITE_ORIGIN}/.well-known/security.txt\n"
    )

    indexable_paths = sorted(
        k for k in out if k.endswith(".html") and k not in ("404.html", "region-unavailable/index.html")
    )
    urlset_lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for rel in indexable_paths:
        loc = f"{SITE_ORIGIN}/" if rel == "index.html" else f"{SITE_ORIGIN}/{rel.removesuffix('index.html')}"
        urlset_lines.append(f"  <url><loc>{_e(loc)}</loc></url>")
    urlset_lines.append("</urlset>\n")
    out["sitemap.xml"] = "\n".join(urlset_lines)

    # 13. Cloudflare Pages _headers (strict CSP, zero s-maxage with SWR per RFC 9111 §4.2.4)
    out["_headers"] = (
        "# EyeEh-deep Pure-Static Pages Security & RFC 9111 Caching Headers\n"
        "/*\n"
        "  Content-Security-Policy: default-src 'self'; script-src 'self' https://static.cloudflareinsights.com; script-src-attr 'none'; style-src 'self'; img-src 'self'; connect-src 'self' https://cloudflareinsights.com; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'\n"
        "  Content-Security-Policy-Report-Only: require-trusted-types-for 'script'; trusted-types 'none'\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: no-referrer\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=()\n"
        "  X-Frame-Options: DENY\n"
        "  Strict-Transport-Security: max-age=63072000; includeSubDomains; preload\n"
        "  Cross-Origin-Opener-Policy: same-origin\n"
        "  Cross-Origin-Resource-Policy: same-site\n"
        "\n"
        "/\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/index.html\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/explore/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/collections/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/jurisdictions/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/api/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/contribute/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/about/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/v1/*\n"
        "  Access-Control-Allow-Origin: *\n"
        "  Cross-Origin-Resource-Policy: cross-origin\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/v1/schemas/*\n"
        "  Content-Type: application/json; charset=utf-8\n"
        "  Access-Control-Allow-Origin: *\n"
        "  Cross-Origin-Resource-Policy: cross-origin\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=3600, stale-while-revalidate=86400, stale-if-error=86400\n"
        "\n"
        "/feeds/*\n"
        "  Access-Control-Allow-Origin: *\n"
        "  Cross-Origin-Resource-Policy: cross-origin\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/assets/css/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/assets/js/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/favicon.svg\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=86400, stale-while-revalidate=604800, stale-if-error=604800\n"
        "\n"
        "/region-unavailable/\n"
        "  ! Cache-Control\n"
        "  Cache-Control: private, no-store\n"
        "\n"
        "/region-unavailable/index.html\n"
        "  ! Cache-Control\n"
        "  Cache-Control: private, no-store\n"
        "\n"
        "/404.html\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=3600, stale-while-revalidate=86400, stale-if-error=86400\n"
    )

    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build pure-static EyeEh-deep site under site/.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if generated site files are stale.")
    args = parser.parse_args(argv)

    artifacts = build_artifacts(REPO_ROOT)
    if args.check:
        stale: list[str] = []
        for rel, expected in sorted(artifacts.items()):
            path = SITE_DIR / rel
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                stale.append(rel)
        if stale:
            print(f"Generated site out of date ({len(stale)} file(s)): {', '.join(stale[:8])}", file=sys.stderr)
            return 1
        print(f"Generated site up to date ({len(artifacts)} artifact(s)).")
        return 0

    for rel, content in sorted(artifacts.items()):
        path = SITE_DIR / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8"))
    print(f"Built {len(artifacts)} static site/API/feed artifacts under site/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
