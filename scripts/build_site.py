#!/usr/bin/env python3
"""Deterministic pure-static site, JSON API, OpenAPI 3.1.0, and Atom builder for EyeEh-deep (deep.eyeeh.ca)."""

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
REPO_URL = "https://github.com/EnhancedHeuristics/EyeEh-deep"
ASSET_VERSION = "5"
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

TIER_LABELS = {
    "federal": ("Federal", "Fédéral"),
    "provincial": ("Provincial", "Provincial"),
    "territorial": ("Territorial", "Territorial"),
}

REGION_GROUPS: tuple[tuple[str, str, str, frozenset[str]], ...] = (
    ("pan-canadian", "Pan-Canadian", "Pancanadien", frozenset({"CA"})),
    ("western", "Western Canada", "Ouest canadien", frozenset({"BC", "AB", "SK", "MB"})),
    ("central", "Central Canada", "Canada central", frozenset({"ON", "QC"})),
    ("atlantic", "Atlantic Canada", "Canada atlantique", frozenset({"NB", "NS", "PE", "NL"})),
    ("northern", "Northern Canada", "Nord canadien", frozenset({"YT", "NT", "NU"})),
)

VERIFICATION_METHODS: tuple[tuple[str, str, str], ...] = (
    ("hands-on-tested", "Hands-on tested", "Testé directement"),
    ("fetched-page", "Fetched page", "Page récupérée"),
    ("github-api", "GitHub API", "API GitHub"),
    ("search-snippet", "Search snippet", "Extrait de recherche"),
    ("community-report", "Community report", "Signalement communautaire"),
)

VERIFICATION_CONFIDENCES: tuple[tuple[str, str, str], ...] = (
    ("high", "High", "Élevée"),
    ("medium", "Medium", "Moyenne"),
    ("low", "Low", "Faible"),
)


def _jurisdiction_region(code: str) -> str:
    upper = str(code).upper()
    for key, _en, _fr, codes in REGION_GROUPS:
        if upper in codes:
            return key
    return "pan-canadian"


def _entries_json(obj: Any) -> str:
    pretty = _canonical_json(obj)
    if len(pretty.encode("utf-8")) > 2_500_000:
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"
    return pretty


def _render_verification_breakdown(entries: list[dict[str, Any]]) -> str:
    total = len(entries)
    matrix: dict[str, dict[str, int]] = {}
    conf_totals: dict[str, int] = {k: 0 for k, _en, _fr in VERIFICATION_CONFIDENCES}
    other_methods: set[str] = set()
    known_methods = {k for k, _en, _fr in VERIFICATION_METHODS}
    for e in entries:
        ver = e.get("verification") or {}
        method = str(ver.get("method") or "unknown")
        conf = str(ver.get("confidence") or "low")
        if method not in known_methods:
            other_methods.add(method)
        row = matrix.setdefault(method, {k: 0 for k, _en, _fr in VERIFICATION_CONFIDENCES})
        if conf in row:
            row[conf] += 1
            conf_totals[conf] += 1
        else:
            row["low"] += 1
            conf_totals["low"] += 1

    def _pct(n: int) -> str:
        return f"{(100.0 * n / total):.1f}%" if total > 0 else "0.0%"

    rows_html: list[str] = []
    method_defs = list(VERIFICATION_METHODS) + [(m, m, m) for m in sorted(other_methods)]
    for m_key, m_en, m_fr in method_defs:
        counts = matrix.get(m_key, {k: 0 for k, _en, _fr in VERIFICATION_CONFIDENCES})
        row_total = sum(counts.values())
        rows_html.append(
            "<tr>"
            f'<th scope="row"><code>{_e(m_key)}</code> — {_bi(m_en, m_fr)}</th>'
            f'<td class="num-col">{counts["high"]}</td>'
            f'<td class="num-col">{counts["medium"]}</td>'
            f'<td class="num-col">{counts["low"]}</td>'
            f'<td class="num-col">{row_total}</td>'
            f'<td class="num-col">{_pct(row_total)}</td>'
            "</tr>"
        )

    conf_chips = "".join(
        f'<span class="badge{" badge-ok" if c_key == "high" else ""}">'
        f'{_bi(c_en, c_fr)}: {conf_totals[c_key]} ({_pct(conf_totals[c_key])})</span>'
        for c_key, c_en, c_fr in VERIFICATION_CONFIDENCES
    )

    return (
        '<section class="section-block">'
        f'<h2>{_bi("Verification Method & Confidence Breakdown", "Répartition par méthode et niveau de confiance")}</h2>'
        f'<p class="card-desc">{_bi("Every indexed resource records how it was checked and its confidence rating. WAF-protected 403/405/429 endpoints are honestly recorded as search-snippet rather than inflated.", "Chaque ressource indexée indique sa méthode de vérification et son niveau de confiance. Les points protégés par WAF (403/405/429) sont inscrits honnêtement comme search-snippet.")}</p>'
        f'<div class="badge-row">{conf_chips}</div>'
        '<div class="table-wrap section-block-tight" role="region" aria-label="Verification method and confidence breakdown" tabindex="0">'
        '<table class="data-table">'
        f'<caption>{_bi(f"Verification transparency matrix across {total} indexed resources", f"Matrice de transparence des vérifications pour {total} ressources indexées")}</caption>'
        "<thead><tr>"
        f'<th scope="col">{_bi("Verification Method", "Méthode de vérification")}</th>'
        f'<th scope="col" class="num-col">{_bi("High", "Élevée")}</th>'
        f'<th scope="col" class="num-col">{_bi("Medium", "Moyenne")}</th>'
        f'<th scope="col" class="num-col">{_bi("Low", "Faible")}</th>'
        f'<th scope="col" class="num-col">{_bi("Total", "Total")}</th>'
        f'<th scope="col" class="num-col">{_bi("Share", "Part")}</th>'
        "</tr></thead>"
        f'<tbody>{"".join(rows_html)}</tbody>'
        "<tfoot><tr>"
        f'<th scope="row">{_bi("All methods total", "Total toutes méthodes")}</th>'
        f'<td class="num-col">{conf_totals["high"]}</td>'
        f'<td class="num-col">{conf_totals["medium"]}</td>'
        f'<td class="num-col">{conf_totals["low"]}</td>'
        f'<td class="num-col">{total}</td>'
        f'<td class="num-col">{_pct(total)}</td>'
        "</tr></tfoot>"
        "</table></div></section>"
    )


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
        ("dimensions", "/dimensions/", "Dimensions", "Dimensions"),
        ("jurisdictions", "/jurisdictions/", "Jurisdictions", "Juridictions"),
        ("compare", "/compare/", "Compare", "Comparer"),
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
        '<a href="/dimensions/" data-en="Dimensions" data-fr="Dimensions">Dimensions</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/compare/" data-en="Compare" data-fr="Comparer">Compare</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/api/" data-en="Static API" data-fr="API statique">Static API</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/v1/openapi.json">OpenAPI 3.1</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/v1/catalog/index.json">catalog/index.json</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="/feeds/updates.xml" data-en="Atom Feed" data-fr="Flux Atom">Atom Feed</a>'
        '<span aria-hidden="true">&middot;</span>'
        '<a href="mailto:security@enhancedheuristics.ca">security@enhancedheuristics.ca</a>'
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


def _render_entry_card(
    entry: dict[str, Any],
    cat_name: str,
    *,
    show_collection: bool = False,
    heading_tag: str = "h3",
) -> str:
    ver = entry.get("verification") or {}
    acc = entry.get("access", "")
    acc_en, acc_fr = ACCESS_LABELS.get(acc, (acc, acc))
    st = entry.get("status", "")
    st_en, st_fr = STATUS_LABELS.get(st, (st, st))
    jur = entry.get("_jurisdiction", entry.get("jurisdiction", ""))
    col_name = entry.get("_collection_name", entry.get("collection_name", ""))
    col_id = entry.get("_collection", entry.get("collection", ""))
    tags = entry.get("tags") or []
    pricing = entry.get("pricing") if isinstance(entry.get("pricing"), dict) else {}
    terms = entry.get("terms") if isinstance(entry.get("terms"), dict) else {}
    search_blob = " ".join(
        [
            str(entry.get("name", "")),
            str(entry.get("id", "")),
            str(entry.get("summary", "")),
            cat_name,
            str(col_name),
            str(col_id),
            str(jur),
            str(entry.get("_city", entry.get("city", ""))),
            str(pricing.get("model", "")),
            str(pricing.get("summary", "")),
            str(pricing.get("free_tier", "")),
            str(terms.get("summary", "")),
            str(terms.get("commercial_use", "")),
            str(terms.get("redistribution", "")),
            " ".join(str(x) for x in tags),
            " ".join(str(x) for x in (entry.get("creators") or [])),
            " ".join(str(x) for x in (entry.get("tech_stack") or [])),
            " ".join(str(x) for x in (entry.get("formats") or [])),
        ]
    )

    badges = [f'<span class="badge badge-jur">{_e(jur)}</span>']
    if show_collection and col_name:
        badges.append(f'<span class="badge badge-col">{_e(col_name)}</span>')
    badges.extend(
        [
            f'<span class="badge badge-tier">{_e(cat_name)}</span>',
            f'<span class="badge">{_bi(acc_en, acc_fr)}</span>',
            f'<span class="badge">{_bi(st_en, st_fr)}</span>',
        ]
    )
    if entry.get("open_source") is True:
        badges.append(f'<span class="badge badge-ok">{_bi("Open Source", "Code ouvert")}</span>')

    meta_items = [
        f'<div><dt>{_bi("Scope", "Portée")}</dt><dd><code>{_e((entry.get("coverage") or {}).get("scope", ""))}</code></dd></div>',
        f'<div><dt>{_bi("Verified", "Vérifié")}</dt><dd>{_e(ver.get("confidence", ""))} ({_e(ver.get("method", ""))})</dd></div>',
    ]
    if entry.get("license"):
        meta_items.append(f'<div><dt>{_bi("License", "Licence")}</dt><dd>{_e(entry["license"])}</dd></div>')
    if pricing.get("summary"):
        meta_items.append(f'<div><dt>{_bi("Pricing", "Tarifs")}</dt><dd>{_e(pricing["summary"])}</dd></div>')
    if terms.get("summary"):
        meta_items.append(f'<div><dt>{_bi("Terms", "Conditions")}</dt><dd>{_e(terms["summary"])}</dd></div>')
    if entry.get("formats"):
        meta_items.append(f'<div><dt>{_bi("Formats", "Formats")}</dt><dd>{_e(", ".join(entry["formats"][:4]))}</dd></div>')

    primary_url = entry["url"]
    links = [f'<a class="btn btn-primary btn-small" href="{_e(primary_url)}" rel="noopener noreferrer">{_bi("Open Resource", "Ouvrir")}</a>']
    if entry.get("demo_url"):
        links.append(f'<a class="btn btn-secondary btn-small" href="{_e(entry["demo_url"])}" rel="noopener noreferrer">{_bi("Demo", "Démo")}</a>')
    if entry.get("repo_url"):
        links.append(f'<a class="btn btn-secondary btn-small" href="{_e(entry["repo_url"])}" rel="noopener noreferrer">{_bi("Repo", "Dépôt")}</a>')
    if pricing.get("pricing_url") and pricing["pricing_url"] != primary_url:
        links.append(f'<a class="btn btn-secondary btn-small" href="{_e(pricing["pricing_url"])}" rel="noopener noreferrer">{_bi("Pricing", "Tarifs")}</a>')
    if terms.get("terms_url") and terms["terms_url"] != primary_url:
        links.append(f'<a class="btn btn-secondary btn-small" href="{_e(terms["terms_url"])}" rel="noopener noreferrer">{_bi("Terms", "Conditions")}</a>')

    tags_html = ""
    if tags:
        tags_html = '<ul class="tag-list">' + "".join(f'<li class="tag-chip">{_e(tag)}</li>' for tag in tags[:5]) + "</ul>"

    notes_html = ""
    if entry.get("notes"):
        notes_html = f'<p class="hint-line">{_e(entry["notes"])}</p>'

    return (
        f'<article class="card" data-search-text="{_e(search_blob)}">'
        f'<div class="badge-row">{"".join(badges)}</div>'
        f'<{heading_tag}><a href="{_e(entry["url"])}" rel="noopener noreferrer">{_e(entry["name"])}</a></{heading_tag}>'
        f'<p class="card-desc">{_e(entry.get("summary", ""))}</p>'
        f'<dl class="meta-grid">{"".join(meta_items)}</dl>'
        f"{tags_html}{notes_html}"
        f'<div class="card-link-row">{"".join(links)}</div>'
        "</article>"
    )


def _render_cartogram(jurisdictions: list[dict[str, Any]], counts_by_jur: dict[str, tuple[int, int]]) -> str:
    active_count = sum(1 for _, (_, ec) in counts_by_jur.items() if ec > 0)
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
    legend_en = f"C = collections · R = indexed resources · {active_count} of {len(jurisdictions)} Canadian jurisdictions active · All 14 open for collection PRs."
    legend_fr = f"C = collections · R = ressources indexées · {active_count} sur {len(jurisdictions)} juridictions canadiennes actives · Toutes les 14 ouvertes aux contributions."
    return (
        '<div class="cartogram-grid" role="group" aria-label="Canada Federal, Provincial, and Territorial Tile Cartogram">'
        + "".join(tiles)
        + "</div>"
        + f'<p class="cartogram-legend">{_bi(legend_en, legend_fr)}</p>'
    )


def _render_collection_card(
    col: dict[str, Any],
    *,
    heading_tag: str = "h3",
    filterable: bool = False,
    region: str = "",
) -> str:
    m = col["meta"]
    cid = m["id"]
    c_entries = col["entries"]
    os_count = sum(1 for e in c_entries if e.get("open_source") is True)
    free_count = sum(1 for e in c_entries if e.get("access") == "free-open")
    src_btn = (
        f'<a class="btn btn-secondary btn-small" href="{_e(m["imported_from"])}" rel="noopener noreferrer">{_bi("Source Repo", "Dépôt source")}</a>'
        if m.get("imported_from")
        else ""
    )
    extra_attrs = ""
    if filterable:
        search_blob = " ".join(
            [
                str(cid),
                str(m.get("name", "")),
                str(m.get("name_fr", "")),
                str(m.get("jurisdiction", "")),
                str(m.get("city", "")),
                str(m.get("summary", "")),
                str(m.get("summary_fr", "")),
                " ".join(str(x) for x in (m.get("dimensions") or [])),
                " ".join(str(x) for x in (m.get("tags") or [])),
            ]
        )
        reg = region or _jurisdiction_region(str(m.get("jurisdiction", "")))
        extra_attrs = f' data-collection-search="{_e(search_blob)}" data-region="{_e(reg)}"'
    return (
        f'<article class="card card-featured"{extra_attrs}>'
        f'<div class="badge-row"><span class="badge badge-jur">{_e(m["jurisdiction"])}</span>'
        f'<span class="badge badge-tier">{len(c_entries)} {_bi("resources", "ressources")}</span>'
        f'<span class="badge">{len(col["categories"])} {_bi("categories", "catégories")}</span>'
        f'<span class="badge">{free_count} {_bi("free/open", "ouvert")}</span>'
        f'<span class="badge badge-ok">{os_count} {_bi("open source", "code ouvert")}</span></div>'
        f'<{heading_tag}><a href="/collections/{_e(cid)}/">{_bi(m["name"], m["name_fr"])}</a></{heading_tag}>'
        f'<p class="card-desc">{_bi(m["summary"], m["summary_fr"])}</p>'
        f'<div class="card-link-row"><a class="btn btn-primary btn-small" href="/collections/{_e(cid)}/">{_bi("Browse Collection", "Parcourir")}</a>'
        f'<a class="btn btn-secondary btn-small" href="/explore/?collection={_e(cid)}">{_bi("Filter in Explorer", "Explorer")}</a>'
        f'<a class="btn btn-secondary btn-small" href="/v1/collections/{_e(cid)}.json">JSON API</a>'
        f"{src_btn}</div>"
        "</article>"
    )


def _build_openapi_spec(
    *,
    collections: list[dict[str, Any]],
    dimensions: list[dict[str, Any]],
    jurisdictions: list[dict[str, Any]],
    stats: dict[str, Any],
) -> dict[str, Any]:
    col_ids = [c["meta"]["id"] for c in collections]
    dim_ids = [d["id"] for d in dimensions]
    jur_codes = [j["code"].lower() for j in jurisdictions]
    version = stats["last_verified"] or "2026.12.28"
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "EyeEh-deep Static Public API",
            "version": f"1.0.0+{version}",
            "summary": "Pure-static JSON API, JSON Schemas, and Atom 1.0 feed for the EyeEh-deep open Canadian content repository.",
            "description": (
                "All endpoints are pre-generated pure-static files served from Cloudflare Pages "
                "with Access-Control-Allow-Origin: *, Cross-Origin-Resource-Policy: cross-origin, "
                "and zero Worker invocations."
            ),
            "contact": {
                "name": "EyeEh-deep",
                "email": "security@enhancedheuristics.ca",
                "url": REPO_URL,
            },
            "license": {
                "name": "Apache-2.0",
                "identifier": "Apache-2.0",
            },
        },
        "servers": [
            {
                "url": SITE_ORIGIN,
                "description": "EyeEh-deep Production (Canada-only pure-static edge)",
            }
        ],
        "paths": {
            "/v1/catalog/index.json": {
                "get": {
                    "operationId": "getCatalogIndex",
                    "summary": "Get catalog summary, counts, collections, dimensions, jurisdictions, and endpoint index",
                    "responses": {
                        "200": {
                            "description": "Catalog index payload",
                            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/CatalogIndex"}}},
                        }
                    },
                }
            },
            "/v1/catalog/entries.json": {
                "get": {
                    "operationId": "getAllEntries",
                    "summary": "Get normalized flat list of all indexed resources across all collections",
                    "responses": {
                        "200": {
                            "description": "Flat catalog entries payload",
                            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/EntriesResponse"}}},
                        }
                    },
                }
            },
            "/v1/collections/{id}.json": {
                "get": {
                    "operationId": "getCollection",
                    "summary": "Get metadata, categories, and entries for a single collection",
                    "parameters": [
                        {
                            "name": "id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string", "enum": col_ids},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Collection payload",
                            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/CollectionResponse"}}},
                        },
                        "404": {"description": "Collection not found"},
                    },
                }
            },
            "/v1/dimensions/{id}.json": {
                "get": {
                    "operationId": "getDimension",
                    "summary": "Get all indexed resources across Canada belonging to one dimension",
                    "parameters": [
                        {
                            "name": "id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string", "enum": dim_ids},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Dimension slice payload",
                            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/DimensionResponse"}}},
                        },
                        "404": {"description": "Dimension not found"},
                    },
                }
            },
            "/v1/jurisdictions/{code}.json": {
                "get": {
                    "operationId": "getJurisdiction",
                    "summary": "Get collections, stats, and entries for a Canadian jurisdiction (CA or P/T)",
                    "parameters": [
                        {
                            "name": "code",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string", "enum": jur_codes},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Jurisdiction slice payload",
                            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/JurisdictionResponse"}}},
                        },
                        "404": {"description": "Jurisdiction not found"},
                    },
                }
            },
            "/v1/schemas/entry.schema.json": {
                "get": {
                    "operationId": "getEntrySchema",
                    "summary": "Get JSON Schema (Draft 2020-12) for catalog entries",
                    "responses": {
                        "200": {
                            "description": "Entry JSON Schema",
                            "content": {"application/json": {"schema": {"type": "object"}}},
                        }
                    },
                }
            },
            "/v1/schemas/collection.schema.json": {
                "get": {
                    "operationId": "getCollectionSchema",
                    "summary": "Get JSON Schema (Draft 2020-12) for collection metadata",
                    "responses": {
                        "200": {
                            "description": "Collection JSON Schema",
                            "content": {"application/json": {"schema": {"type": "object"}}},
                        }
                    },
                }
            },
            "/v1/openapi.json": {
                "get": {
                    "operationId": "getOpenApiSpec",
                    "summary": "Get this OpenAPI 3.1.0 document",
                    "responses": {
                        "200": {
                            "description": "OpenAPI 3.1.0 specification",
                            "content": {"application/json": {"schema": {"type": "object"}}},
                        }
                    },
                }
            },
            "/feeds/updates.xml": {
                "get": {
                    "operationId": "getUpdatesAtomFeed",
                    "summary": "Get Atom 1.0 feed of recently verified resources (summary type='text')",
                    "responses": {
                        "200": {
                            "description": "Atom 1.0 XML feed",
                            "content": {"application/atom+xml": {"schema": {"type": "string"}}},
                        }
                    },
                }
            },
        },
        "components": {
            "schemas": {
                "CatalogCounts": {
                    "type": "object",
                    "required": [
                        "collections",
                        "categories",
                        "entries",
                        "free_open",
                        "open_source",
                        "high_confidence",
                        "active_jurisdictions",
                    ],
                    "properties": {
                        "collections": {"type": "integer", "minimum": 0},
                        "categories": {"type": "integer", "minimum": 0},
                        "entries": {"type": "integer", "minimum": 0},
                        "free_open": {"type": "integer", "minimum": 0},
                        "open_source": {"type": "integer", "minimum": 0},
                        "high_confidence": {"type": "integer", "minimum": 0},
                        "active_jurisdictions": {"type": "integer", "minimum": 0, "maximum": 14},
                    },
                },
                "CatalogIndex": {
                    "type": "object",
                    "required": ["schema_version", "site_origin", "counts", "collections", "dimensions", "jurisdictions", "endpoints"],
                    "properties": {
                        "schema_version": {"type": "integer"},
                        "site_origin": {"type": "string", "format": "uri"},
                        "repository": {"type": "string", "format": "uri"},
                        "geo_policy": {"type": "string"},
                        "last_verified": {"type": "string"},
                        "counts": {"$ref": "#/components/schemas/CatalogCounts"},
                        "collections": {"type": "array", "items": {"type": "object"}},
                        "dimensions": {"type": "array", "items": {"type": "object"}},
                        "jurisdictions": {"type": "array", "items": {"type": "object"}},
                        "endpoints": {"type": "object"},
                    },
                },
                "EntryRecord": {
                    "type": "object",
                    "required": ["id", "name", "url", "collection", "jurisdiction", "category", "dimension", "access", "status"],
                    "properties": {
                        "id": {"type": "string"},
                        "name": {"type": "string"},
                        "url": {"type": "string", "format": "uri"},
                        "summary": {"type": "string"},
                        "collection": {"type": "string"},
                        "collection_name": {"type": "string"},
                        "jurisdiction": {"type": "string"},
                        "city": {"type": "string"},
                        "category": {"type": "string"},
                        "category_name": {"type": "string"},
                        "dimension": {"type": "string"},
                        "access": {"type": "string"},
                        "status": {"type": "string"},
                        "open_source": {"type": "boolean"},
                        "pricing": {
                            "type": "object",
                            "additionalProperties": False,
                            "required": ["model", "summary"],
                            "properties": {
                                "model": {
                                    "type": "string",
                                    "enum": [
                                        "one-time",
                                        "subscription",
                                        "usage-based",
                                        "freemium-tiered",
                                        "enterprise-quote",
                                        "ticket-admission",
                                        "fee-schedule",
                                        "project-internal",
                                    ],
                                },
                                "summary": {"type": "string", "minLength": 10, "maxLength": 260},
                                "currency": {
                                    "type": "string",
                                    "enum": ["CAD", "USD", "EUR", "GBP", "AUD", "mixed", "unspecified"],
                                },
                                "free_tier": {"type": "string", "maxLength": 180},
                                "pricing_url": {"type": "string", "format": "uri"},
                            },
                        },
                        "terms": {
                            "type": "object",
                            "additionalProperties": False,
                            "required": ["summary"],
                            "properties": {
                                "summary": {"type": "string", "minLength": 10, "maxLength": 280},
                                "commercial_use": {
                                    "type": "string",
                                    "enum": [
                                        "allowed",
                                        "paid-license-required",
                                        "restricted",
                                        "prohibited",
                                        "project-only",
                                        "varies-by-item",
                                        "unknown",
                                    ],
                                },
                                "redistribution": {
                                    "type": "string",
                                    "enum": [
                                        "allowed-with-attribution",
                                        "restricted",
                                        "prohibited",
                                        "varies-by-item",
                                        "unknown",
                                    ],
                                },
                                "terms_url": {"type": "string", "format": "uri"},
                            },
                        },
                        "last_verified": {"type": "string"},
                    },
                },
                "EntriesResponse": {
                    "type": "object",
                    "required": ["schema_version", "count", "categories", "entries"],
                    "properties": {
                        "schema_version": {"type": "integer"},
                        "last_verified": {"type": "string"},
                        "count": {"type": "integer", "minimum": 0},
                        "categories": {"type": "array", "items": {"type": "object"}},
                        "entries": {"type": "array", "items": {"$ref": "#/components/schemas/EntryRecord"}},
                    },
                },
                "CollectionResponse": {
                    "type": "object",
                    "required": ["schema_version", "collection", "categories", "count", "entries"],
                    "properties": {
                        "schema_version": {"type": "integer"},
                        "collection": {"type": "object"},
                        "categories": {"type": "array", "items": {"type": "object"}},
                        "count": {"type": "integer", "minimum": 0},
                        "entries": {"type": "array", "items": {"$ref": "#/components/schemas/EntryRecord"}},
                    },
                },
                "DimensionResponse": {
                    "type": "object",
                    "required": ["schema_version", "dimension", "count", "collections", "jurisdictions", "entries"],
                    "properties": {
                        "schema_version": {"type": "integer"},
                        "dimension": {"type": "object"},
                        "count": {"type": "integer", "minimum": 0},
                        "collections": {"type": "array", "items": {"type": "string"}},
                        "jurisdictions": {"type": "array", "items": {"type": "string"}},
                        "entries": {"type": "array", "items": {"$ref": "#/components/schemas/EntryRecord"}},
                    },
                },
                "JurisdictionResponse": {
                    "type": "object",
                    "required": ["schema_version", "jurisdiction", "counts", "collections", "active_dimensions", "entries"],
                    "properties": {
                        "schema_version": {"type": "integer"},
                        "jurisdiction": {"type": "object"},
                        "counts": {"type": "object"},
                        "collections": {"type": "array", "items": {"type": "object"}},
                        "active_dimensions": {"type": "array", "items": {"type": "string"}},
                        "entries": {"type": "array", "items": {"$ref": "#/components/schemas/EntryRecord"}},
                    },
                },
            }
        },
    }


def build_artifacts(repo_root: Path = REPO_ROOT) -> dict[str, str]:
    """Return mapping of site-relative POSIX path -> UTF-8 LF string content for all generated files."""
    collections = load_collections(repo_root)
    stats = compute_stats(collections)
    jurs_cfg = json.loads((repo_root / "config" / "jurisdictions.json").read_text(encoding="utf-8"))
    dims_cfg = json.loads((repo_root / "config" / "dimensions.json").read_text(encoding="utf-8"))
    jurisdictions: list[dict[str, Any]] = jurs_cfg["jurisdictions"]
    dimensions: list[dict[str, Any]] = sorted(dims_cfg["dimensions"], key=lambda d: d["order"])
    dim_by_id = {d["id"]: d for d in dimensions}

    # Aggregate counts & flat normalized entries
    col_counts_by_jur: dict[str, set[str]] = {j["code"]: set() for j in jurisdictions}
    entry_counts_by_jur: dict[str, int] = {j["code"]: 0 for j in jurisdictions}
    jur_stats: dict[str, dict[str, Any]] = {
        j["code"]: {
            "collections": set(),
            "entries": 0,
            "free_open": 0,
            "open_source": 0,
            "high_conf": 0,
            "dimensions": set(),
        }
        for j in jurisdictions
    }
    dim_entries: dict[str, list[dict[str, Any]]] = {d["id"]: [] for d in dimensions}
    jur_entries: dict[str, list[dict[str, Any]]] = {j["code"]: [] for j in jurisdictions}
    flat_entries: list[dict[str, Any]] = []
    all_categories_flat: list[dict[str, Any]] = []

    for col in collections:
        meta = col["meta"]
        cat_map = {c["id"]: c for c in col["categories"]}
        for cat in col["categories"]:
            all_categories_flat.append(
                {
                    "collection": meta["id"],
                    "collection_name": meta["name"],
                    "id": cat["id"],
                    "name": cat["name"],
                    "name_fr": cat.get("name_fr", cat["name"]),
                    "dimension": cat.get("dimension", ""),
                    "count": len(col["by_cat"].get(cat["id"], [])),
                }
            )
        for entry in col["entries"]:
            jur = entry["_jurisdiction"]
            cat_info = cat_map.get(entry["category"], {})
            dim_id = cat_info.get("dimension", "")
            col_counts_by_jur.setdefault(jur, set()).add(meta["id"])
            entry_counts_by_jur[jur] = entry_counts_by_jur.get(jur, 0) + 1

            jstat = jur_stats.setdefault(
                jur,
                {
                    "collections": set(),
                    "entries": 0,
                    "free_open": 0,
                    "open_source": 0,
                    "high_conf": 0,
                    "dimensions": set(),
                },
            )
            jstat["collections"].add(meta["id"])
            jstat["entries"] += 1
            if entry.get("access") == "free-open":
                jstat["free_open"] += 1
            if entry.get("open_source") is True:
                jstat["open_source"] += 1
            if (entry.get("verification") or {}).get("confidence") == "high":
                jstat["high_conf"] += 1
            if dim_id in dim_by_id:
                jstat["dimensions"].add(dim_id)

            clean_entry = {k: v for k, v in entry.items() if not k.startswith("_")}
            clean_entry["collection"] = meta["id"]
            clean_entry["collection_name"] = meta["name"]
            clean_entry["jurisdiction"] = jur
            clean_entry["city"] = entry["_city"]
            clean_entry["category_name"] = cat_info.get("name", entry["category"])
            clean_entry["dimension"] = dim_id
            flat_entries.append(clean_entry)
            if dim_id in dim_entries:
                dim_entries[dim_id].append(clean_entry)
            jur_entries.setdefault(jur, []).append(clean_entry)

    flat_entries.sort(key=lambda e: (e["name"].lower(), e["collection"], e["id"]))
    for d_id in dim_entries:
        dim_entries[d_id].sort(key=lambda e: (e["name"].lower(), e["collection"], e["id"]))
    for j_code in jur_entries:
        jur_entries[j_code].sort(key=lambda e: (e["name"].lower(), e["collection"], e["id"]))

    counts_by_jur = {
        j["code"]: (len(col_counts_by_jur.get(j["code"], set())), entry_counts_by_jur.get(j["code"], 0))
        for j in jurisdictions
    }
    active_jur_count = sum(1 for _, (_, ec) in counts_by_jur.items() if ec > 0)
    active_dim_count = sum(1 for d in dimensions if len(dim_entries.get(d["id"], [])) > 0)

    out: dict[str, str] = {}

    # 1. Home page (/) — Dynamic multi-collection showcase
    banner_en = (
        f"Canada-Wide Index — {stats['collections']} collection(s), {stats['entries']} verified resources, "
        f"{active_jur_count} of {len(jurisdictions)} jurisdictions active"
    )
    banner_fr = (
        f"Index pancanadien — {stats['collections']} collection(s), {stats['entries']} ressources vérifiées, "
        f"{active_jur_count} sur {len(jurisdictions)} juridictions actives"
    )
    dim_cards = "".join(
        f'<article class="card">'
        f'<div class="badge-row">'
        f'<span class="badge badge-tier">{len(dim_entries.get(d["id"], []))} {_bi("resources", "ressources")}</span>'
        f'<span class="badge">{len({e["jurisdiction"] for e in dim_entries.get(d["id"], [])})} {_bi("jurisdictions", "juridictions")}</span>'
        f'</div>'
        f'<h3><a href="/dimensions/{_e(d["id"])}/">{_bi(d["name_en"], d["name_fr"])}</a></h3>'
        f'<p class="card-desc">{_bi(d["description_en"], d["description_fr"])}</p>'
        f'<p class="card-link-row">'
        f'<a class="btn btn-primary btn-small" href="/dimensions/{_e(d["id"])}/">{_bi("Browse dimension", "Parcourir")}</a>'
        f'<a class="btn btn-secondary btn-small" href="/explore/?dimension={_e(d["id"])}">{_bi("Filter in Explorer", "Explorer")}</a>'
        f'</p>'
        "</article>"
        for d in dimensions
    )
    home_region_sections = []
    region_chip_buttons = [
        f'<button type="button" class="region-chip" data-region-choice="all" aria-pressed="true">'
        f'{_bi(f"All ({stats["collections"]})", f"Toutes ({stats["collections"]})")}</button>'
    ]
    for reg_key, reg_en, reg_fr, reg_codes in REGION_GROUPS:
        reg_cols = [c for c in collections if str(c["meta"].get("jurisdiction", "")).upper() in reg_codes]
        if not reg_cols:
            continue
        reg_entries = sum(len(c["entries"]) for c in reg_cols)
        region_chip_buttons.append(
            f'<button type="button" class="region-chip" data-region-choice="{_e(reg_key)}" aria-pressed="false">'
            f'{_bi(f"{reg_en} ({len(reg_cols)})", f"{reg_fr} ({len(reg_cols)})")}</button>'
        )
        reg_cards = "".join(
            _render_collection_card(col, heading_tag="h4", filterable=True, region=reg_key)
            for col in reg_cols
        )
        home_region_sections.append(
            f'<div class="region-section" data-region="{_e(reg_key)}">'
            '<div class="region-section-header">'
            f'<h3 class="region-heading">{_bi(reg_en, reg_fr)}</h3>'
            f'<span class="badge badge-tier">{len(reg_cols)} {_bi("collections", "collections")} · {reg_entries} {_bi("resources", "ressources")}</span>'
            "</div>"
            f'<div class="card-grid-wide">{reg_cards}</div>'
            "</div>"
        )
    home_body = (
        '<section class="banner" role="status"><div class="banner-body"><span aria-hidden="true">&#9670;</span><div>'
        f'<p class="banner-title">{_bi(banner_en, banner_fr)}</p>'
        f'<p class="banner-detail">{_bi("EyeEh-deep is a layered, multi-dimensional public repository for open content related to Canada. Canada-only access, zero Workers, zero cookies, pure-static JSON, OpenAPI 3.1 & Atom APIs.", "EyeEh-deep est un répertoire public multidimensionnel pour le contenu ouvert lié au Canada. Accès réservé au Canada, zéro Worker, zéro témoin, API JSON, OpenAPI 3.1 et Atom statiques.")}</p>'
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
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Active Jurisdictions", "Juridictions actives")}</span><span class="kpi-value">{active_jur_count} / {len(jurisdictions)}</span></div>'
        "</div></section>"
        '<section class="card search-panel" aria-labelledby="quick-search-heading">'
        f'<h2 id="quick-search-heading">{_bi("Search Across All Indexed Resources", "Rechercher parmi toutes les ressources indexées")}</h2>'
        '<search><form class="filter-bar" action="/explore/" method="get">'
        '<div class="field-group">'
        f'<label for="home-q">{_bi("Keyword", "Mot-clé")}</label>'
        '<input id="home-q" name="q" type="search" placeholder="LiDAR, digital twin, transit, archive, Minecraft...">'
        "</div>"
        '<div class="field-group">'
        f'<label for="home-jur">{_bi("Jurisdiction", "Juridiction")}</label>'
        '<select id="home-jur" name="jur">'
        '<option value="">All jurisdictions</option>'
        + "".join(f'<option value="{j["code"]}">{j["code"]} — {_e(j["name_en"])}</option>' for j in jurisdictions)
        + "</select></div>"
        '<div class="field-group">'
        f'<label for="home-dim">{_bi("Dimension", "Dimension")}</label>'
        '<select id="home-dim" name="dimension">'
        '<option value="">All dimensions</option>'
        + "".join(f'<option value="{_e(d["id"])}">{_e(d["name_en"])}</option>' for d in dimensions)
        + "</select></div>"
        f'<button type="submit" class="btn btn-primary">{_bi("Explore", "Explorer")}</button>'
        "</form></search></section>"
        '<section class="section-block">'
        '<div class="section-header-row">'
        f'<h2>{_bi(f"All Indexed Collections ({stats["collections"]})", f"Toutes les collections indexées ({stats["collections"]})")}</h2>'
        '<div class="banner-actions-inline">'
        f'<a class="btn btn-secondary btn-small" href="/collections/">{_bi("Collections Directory", "Répertoire")}</a>'
        f'<a class="btn btn-secondary btn-small" href="/compare/">{_bi("Compare Jurisdictions", "Comparer les juridictions")}</a>'
        "</div>"
        "</div>"
        '<div class="card collection-filter-panel">'
        '<div class="collection-filter-bar">'
        '<div class="field-group">'
        f'<label for="home-collection-filter">{_bi("Quick filter collections", "Filtrer les collections")}</label>'
        '<input id="home-collection-filter" type="search" placeholder="Filter by collection, city, province, topic...">'
        "</div>"
        f'<p id="home-collection-filter-status" class="hint-line" aria-live="polite">{stats["collections"]} collections</p>'
        "</div>"
        '<div class="region-chip-row" role="group" aria-label="Filter collections by region">'
        f'{"".join(region_chip_buttons)}'
        "</div>"
        "</div>"
        f'<div data-collection-region-groups="true">{"".join(home_region_sections)}</div></section>'
        '<section class="section-block">'
        '<div class="section-header-row">'
        f'<h2>{_bi("Explore by Canadian Jurisdiction (CA + 13 P/Ts)", "Explorer par juridiction canadienne (CA + 13 P/T)")}</h2>'
        f'<a class="btn btn-secondary btn-small" href="/compare/">{_bi("Comparison Matrix", "Matrice comparative")}</a>'
        "</div>"
        f"{_render_cartogram(jurisdictions, counts_by_jur)}</section>"
        '<section class="section-block">'
        '<div class="section-header-row">'
        f'<h2>{_bi(f"{len(dimensions)} Open-Content Dimensions", f"{len(dimensions)} dimensions de contenu ouvert")}</h2>'
        f'<a class="btn btn-secondary btn-small" href="/dimensions/">{_bi("All dimensions", "Toutes les dimensions")}</a>'
        "</div>"
        f'<div class="card-grid">{dim_cards}</div></section>'
    )
    out["index.html"] = _render_page(
        title="EyeEh-deep — Open Canadian Content Repository",
        description=(
            f"Layered, multi-dimensional public repository for open Canadian content across "
            f"{stats['collections']} collection(s) and {stats['entries']} verified resources."
        ),
        canonical_path="/",
        active_nav="home",
        body_html=home_body,
    )

    # 2. Interactive Faceted Explorer (/explore/)
    col_options = "".join(f'<option value="{_e(c["meta"]["id"])}">{_e(c["meta"]["name"])}</option>' for c in collections)
    jur_options = "".join(f'<option value="{j["code"]}">{j["code"]} — {_e(j["name_en"])}</option>' for j in jurisdictions)
    dim_options = "".join(f'<option value="{_e(d["id"])}">{_e(d["name_en"])}</option>' for d in dimensions)
    cat_optgroups = "".join(
        f'<optgroup label="{_e(col["meta"]["name"])}">'
        + "".join(
            f'<option value="{_e(col["meta"]["id"])}:{_e(cat["id"])}">{_e(cat["name"])}</option>'
            for cat in col["categories"]
            if len(col["by_cat"].get(cat["id"], [])) > 0
        )
        + "</optgroup>"
        for col in collections
        if any(len(col["by_cat"].get(cat["id"], [])) > 0 for cat in col["categories"])
    )
    acc_options = "".join(f'<option value="{k}">{_e(v[0])}</option>' for k, v in ACCESS_LABELS.items())
    st_options = "".join(f'<option value="{k}">{_e(v[0])}</option>' for k, v in STATUS_LABELS.items())
    explore_body = (
        '<section class="hero">'
        f'<h1>{_bi("Explore Open Canadian Content", "Explorer le contenu ouvert canadien")}</h1>'
        f'<p class="hero-lead">{_bi("Filter all indexed resources client-side from the static JSON catalog (/v1/catalog/entries.json). Export filtered results as JSON or CSV with zero Workers and zero server tracking.", "Filtrez toutes les ressources côté client depuis le catalogue JSON statique (/v1/catalog/entries.json). Exportez les résultats filtrés en JSON ou CSV avec zéro Worker et zéro suivi serveur.")}</p>'
        "</section>"
        '<section class="card">'
        '<search><form id="explorer-form" class="filter-bar" action="/explore/" method="get">'
        f'<div class="field-group"><label for="exp-q">{_bi("Search", "Recherche")}</label><input id="exp-q" type="search" placeholder="Name, tag, tech, format..."></div>'
        f'<div class="field-group"><label for="exp-collection">{_bi("Collection", "Collection")}</label><select id="exp-collection"><option value="">All</option>{col_options}</select></div>'
        f'<div class="field-group"><label for="exp-jur">{_bi("Jurisdiction", "Juridiction")}</label><select id="exp-jur"><option value="">All</option>{jur_options}</select></div>'
        f'<div class="field-group"><label for="exp-dimension">{_bi("Dimension", "Dimension")}</label><select id="exp-dimension"><option value="">All</option>{dim_options}</select></div>'
        f'<div class="field-group"><label for="exp-category">{_bi("Category", "Catégorie")}</label><select id="exp-category"><option value="">All</option>{cat_optgroups}</select></div>'
        f'<div class="field-group"><label for="exp-access">{_bi("Access", "Accès")}</label><select id="exp-access"><option value="">All</option>{acc_options}</select></div>'
        f'<div class="field-group"><label for="exp-status">{_bi("Status", "Statut")}</label><select id="exp-status"><option value="">All</option>{st_options}</select></div>'
        f'<div class="field-group"><label for="exp-confidence">{_bi("Confidence", "Confiance")}</label><select id="exp-confidence"><option value="">All</option><option value="high">High</option><option value="medium">Medium</option><option value="low">Low</option></select></div>'
        f'<div class="field-group"><label for="exp-sort">{_bi("Sort", "Tri")}</label><select id="exp-sort"><option value="name">Name (A–Z)</option><option value="recent">Recently Verified</option><option value="confidence">Confidence</option></select></div>'
        f'<label class="field-check"><input id="exp-os" type="checkbox"> {_bi("Open Source only", "Code ouvert seul")}</label>'
        f'<button type="button" id="exp-reset" class="btn btn-secondary btn-small">{_bi("Reset", "Réinitialiser")}</button>'
        "</form></search>"
        '<div class="explorer-toolbar">'
        '<p id="explorer-count" class="hint-line" aria-live="polite">Loading catalog...</p>'
        '<div class="export-actions">'
        f'<button type="button" id="exp-export-json" class="btn btn-secondary btn-small" disabled>{_bi("Export JSON", "Exporter JSON")}</button>'
        f'<button type="button" id="exp-export-csv" class="btn btn-secondary btn-small" disabled>{_bi("Export CSV", "Exporter CSV")}</button>'
        "</div>"
        "</div>"
        "</section>"
        '<section class="section-block">'
        '<div id="explorer-results" class="card-grid-wide"></div>'
        '<div id="explorer-pagination" class="pagination-bar" hidden>'
        '<button type="button" id="exp-show-more" class="btn btn-primary btn-small">Show 48 more</button>'
        '<button type="button" id="exp-show-all" class="btn btn-secondary btn-small">Show all</button>'
        "</div>"
        "</section>"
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
        description="Search, filter, paginate, and export curated open Canadian resources in EyeEh-deep.",
        canonical_path="/explore/",
        active_nav="explore",
        body_html=explore_body,
    )

    # 3. Collections Directory (/collections/) & Per-Collection + Category pages
    col_cards = [_render_collection_card(col, heading_tag="h2") for col in collections]
    unseeded_jurs = [j for j in jurisdictions if counts_by_jur.get(j["code"], (0, 0))[1] == 0]
    if unseeded_jurs:
        next_block = (
            '<section class="section-block card">'
            f'<h2>{_bi("Jurisdictions Open for New Collections", "Juridictions ouvertes aux nouvelles collections")}</h2>'
            '<p class="card-desc">'
            + _bi(
                "Submit a pull request adding data/collections/<collection-id>/ to launch collections in these Canadian jurisdictions:",
                "Soumettez une pull request ajoutant data/collections/<collection-id>/ pour lancer des collections dans ces juridictions :",
            )
            + "</p><ul class=\"clean-list\">"
            + "".join(
                f'<li><code>{_e(j["code"])}</code> — {_bi(j["name_en"], j["name_fr"])}</li>'
                for j in unseeded_jurs
            )
            + "</ul>"
            f'<p class="card-link-row"><a class="btn btn-secondary btn-small" href="/contribute/">{_bi("Propose a Collection", "Proposer une collection")}</a> '
            f'<a class="btn btn-secondary btn-small" href="{REPO_URL}/blob/main/docs/ROADMAP.md" rel="noopener noreferrer">{_bi("View Roadmap", "Voir la feuille de route")}</a></p>'
            "</section>"
        )
    else:
        next_block = (
            '<section class="section-block card">'
            f'<h2>{_bi("All 14 Canadian Jurisdictions Active", "Les 14 juridictions canadiennes sont actives")}</h2>'
            f'<p class="card-desc">{_bi("Every federal, provincial, and territorial jurisdiction now has indexed resources. Expand existing collections or launch thematic sub-collections via pull request.", "Chaque juridiction fédérale, provinciale et territoriale possède désormais des ressources indexées. Enrichissez les collections existantes ou créez de nouvelles collections thématiques.")}</p>'
            f'<p class="card-link-row"><a class="btn btn-secondary btn-small" href="/compare/">{_bi("Compare All 14 Jurisdictions", "Comparer les 14 juridictions")}</a> '
            f'<a class="btn btn-secondary btn-small" href="/contribute/">{_bi("Contribute Entries", "Contribuer")}</a></p>'
            "</section>"
        )
    col_dir_body = (
        '<section class="hero">'
        f'<h1>{_bi("Collections", "Collections")}</h1>'
        f'<p class="hero-lead">{_bi("EyeEh-deep organizes Canadian open content into modular, independently curated collections across federal, provincial, and territorial jurisdictions.", "EyeEh-deep organise le contenu ouvert canadien en collections modulaires et indépendantes à travers les juridictions fédérales, provinciales et territoriales.")}</p>'
        "</section>"
        f'<section class="card-grid-wide">{"".join(col_cards)}</section>'
        f"{next_block}"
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
                + "".join(_render_entry_card(e, cat["name"], heading_tag="h2") for e in c_entries)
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
                e_with_col = dict(e)
                e_with_col["_collection_name"] = m["name"]
                all_entry_cards_html.append(_render_entry_card(e_with_col, cat["name"]))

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

    # 4. Dimensions Directory (/dimensions/) & All Per-Dimension Pages (/dimensions/<id>/)
    dim_overview_cards = []
    for d in dimensions:
        d_id = d["id"]
        d_list = dim_entries.get(d_id, [])
        d_cols = sorted({e["collection"] for e in d_list})
        d_jurs = sorted({e["jurisdiction"] for e in d_list})
        d_os = sum(1 for e in d_list if e.get("open_source") is True)
        dim_overview_cards.append(
            '<article class="card card-featured">'
            f'<div class="badge-row">'
            f'<span class="badge badge-tier">{len(d_list)} {_bi("resources", "ressources")}</span>'
            f'<span class="badge">{len(d_cols)} {_bi("collections", "collections")}</span>'
            f'<span class="badge badge-jur">{len(d_jurs)} {_bi("jurisdictions", "juridictions")}</span>'
            f'<span class="badge badge-ok">{d_os} {_bi("open source", "code ouvert")}</span>'
            "</div>"
            f'<h2><a href="/dimensions/{_e(d_id)}/">{_bi(d["name_en"], d["name_fr"])}</a></h2>'
            f'<p class="card-desc">{_bi(d["description_en"], d["description_fr"])}</p>'
            f'<div class="card-link-row">'
            f'<a class="btn btn-primary btn-small" href="/dimensions/{_e(d_id)}/">{_bi("View Dimension", "Voir la dimension")}</a>'
            f'<a class="btn btn-secondary btn-small" href="/explore/?dimension={_e(d_id)}">{_bi("Filter in Explorer", "Explorer")}</a>'
            f'<a class="btn btn-secondary btn-small" href="/v1/dimensions/{_e(d_id)}.json">JSON API</a>'
            "</div></article>"
        )

        if d_list:
            d_cards_html = "".join(
                _render_entry_card(
                    e,
                    e.get("category_name", e.get("category", "")),
                    show_collection=True,
                    heading_tag="h2",
                )
                for e in d_list
            )
            dim_grid_html = (
                f'<section class="card-grid-wide" data-filterable-cards="true">{d_cards_html}</section>'
            )
        else:
            dim_grid_html = (
                '<section class="card">'
                f'<h2>{_bi("No entries yet in this dimension", "Aucune entrée pour l\u2019instant dans cette dimension")}</h2>'
                f'<p class="card-desc">{_bi("Help expand this dimension by contributing verified Canadian resources via pull request.", "Aidez à enrichir cette dimension en contribuant des ressources canadiennes vérifiées par pull request.")}</p>'
                f'<p class="card-link-row"><a class="btn btn-primary btn-small" href="/contribute/">{_bi("Contribute", "Contribuer")}</a></p>'
                "</section>"
            )

        dim_page_body = (
            f'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">{_bi("Home", "Accueil")}</a> / '
            f'<a href="/dimensions/">{_bi("Dimensions", "Dimensions")}</a> / {_bi(d["name_en"], d["name_fr"])}</nav>'
            '<section class="hero">'
            f'<div class="badge-row">'
            f'<span class="badge badge-tier">{len(d_list)} {_bi("resources", "ressources")}</span>'
            f'<span class="badge">{len(d_cols)} {_bi("collections", "collections")}</span>'
            f'<span class="badge badge-jur">{len(d_jurs)} {_bi("jurisdictions", "juridictions")}</span>'
            f'<span class="badge badge-ok">{d_os} {_bi("open source", "code ouvert")}</span>'
            "</div>"
            f'<h1>{_bi(d["name_en"], d["name_fr"])}</h1>'
            f'<p class="hero-lead">{_bi(d["description_en"], d["description_fr"])}</p>'
            f'<div class="banner-actions">'
            f'<a class="btn btn-primary btn-small" href="/explore/?dimension={_e(d_id)}">{_bi("Open in Explorer", "Ouvrir dans l\u2019explorateur")}</a>'
            f'<a class="btn btn-secondary btn-small" href="/v1/dimensions/{_e(d_id)}.json">JSON API</a>'
            "</div>"
            '<div class="field-group section-block-tight">'
            f'<label for="quick-filter-input">{_bi("Filter this dimension", "Filtrer cette dimension")}</label>'
            '<input id="quick-filter-input" type="search" placeholder="Filter by name, collection, jurisdiction, tag...">'
            "</div>"
            f'<p id="quick-filter-status" class="hint-line" aria-live="polite">{len(d_list)} resources</p>'
            "</section>"
            f"{dim_grid_html}"
        )
        out[f"dimensions/{d_id}/index.html"] = _render_page(
            title=f"{d['name_en']} | Dimensions | EyeEh-deep",
            description=d["description_en"],
            canonical_path=f"/dimensions/{d_id}/",
            active_nav="dimensions",
            body_html=dim_page_body,
        )

    dim_dir_body = (
        '<section class="hero">'
        f'<h1>{_bi(f"{len(dimensions)} Open-Content Dimensions", f"{len(dimensions)} dimensions de contenu ouvert")}</h1>'
        f'<p class="hero-lead">{_bi("Cross-cutting thematic lenses spanning every collection and Canadian jurisdiction in EyeEh-deep.", "Axes thématiques transversaux couvrant chaque collection et chaque juridiction canadienne d\u2019EyeEh-deep.")}</p>'
        "</section>"
        f'<section class="card-grid-wide">{"".join(dim_overview_cards)}</section>'
    )
    out["dimensions/index.html"] = _render_page(
        title="Dimensions | EyeEh-deep",
        description=f"Browse open Canadian content across all {len(dimensions)} EyeEh-deep thematic dimensions.",
        canonical_path="/dimensions/",
        active_nav="dimensions",
        body_html=dim_dir_body,
    )

    # 5. Jurisdictions (/jurisdictions/ + 14 pages)
    jur_dir_body = (
        '<section class="hero">'
        f'<h1>{_bi("Canadian Jurisdictions (CA + 13 P/Ts)", "Juridictions canadiennes (CA + 13 P/T)")}</h1>'
        f'<p class="hero-lead">{_bi("Select any federal, provincial, or territorial tile to browse indexed collections and open opportunities for new contributions.", "Sélectionnez une tuile fédérale, provinciale ou territoriale pour parcourir les collections indexées et les possibilités de contribution.")}</p>'
        f'<div class="banner-actions"><a class="btn btn-primary btn-small" href="/compare/">{_bi("Open Comparison Matrix", "Ouvrir la matrice comparative")}</a></div>'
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
        j_list = jur_entries.get(code, [])
        col_c, ent_c = counts_by_jur.get(code, (0, 0))
        if jur_cols:
            col_ids_set = {c["meta"]["id"] for c in jur_cols}
            cross_entries = [e for e in j_list if e["collection"] not in col_ids_set]
            inner = '<div class="card-grid-wide">' + "".join(
                _render_collection_card(c, heading_tag="h2") for c in jur_cols
            ) + "</div>"
            if cross_entries:
                inner += (
                    '<section class="section-block">'
                    '<div class="section-header-row">'
                    f'<h2>{_bi(f"Pan-Canadian Resources Tagged {code}", f"Ressources pancanadiennes associées ({code})")}</h2>'
                    f'<p id="quick-filter-status" class="hint-line" aria-live="polite">{len(cross_entries)} resources</p>'
                    "</div>"
                    '<div class="field-group">'
                    f'<label for="quick-filter-input">{_bi("Filter tagged resources", "Filtrer les ressources associées")}</label>'
                    '<input id="quick-filter-input" type="search" placeholder="Filter by name, tag, regulator, portal...">'
                    "</div>"
                    '<section class="section-block card-grid-wide" data-filterable-cards="true">'
                    + "".join(
                        _render_entry_card(e, e.get("category_name", e.get("category", "")), show_collection=True)
                        for e in cross_entries
                    )
                    + "</section></section>"
                )
        elif j_list:
            inner = '<div class="card-grid-wide">' + "".join(
                _render_entry_card(
                    e,
                    e.get("category_name", e.get("category", "")),
                    show_collection=True,
                    heading_tag="h2",
                )
                for e in j_list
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
            f'<div class="banner-actions">'
            f'<a class="btn btn-primary btn-small" href="/explore/?jur={_e(code)}">{_bi("Filter in Explorer", "Explorer")}</a>'
            f'<a class="btn btn-secondary btn-small" href="/v1/jurisdictions/{code.lower()}.json">JSON API</a>'
            f'<a class="btn btn-secondary btn-small" href="/compare/">{_bi("Compare Jurisdictions", "Comparer")}</a>'
            "</div></section>"
            f"{inner}"
        )
        out[f"jurisdictions/{code.lower()}/index.html"] = _render_page(
            title=f"{jur['name_en']} ({code}) | EyeEh-deep",
            description=f"Open Canadian content collections in EyeEh-deep for {jur['name_en']} ({code}).",
            canonical_path=f"/jurisdictions/{code.lower()}/",
            active_nav="jurisdictions",
            body_html=jur_body,
        )

    # 6. Jurisdiction Comparison Matrix (/compare/)
    verification_breakdown_html = _render_verification_breakdown(flat_entries)
    compare_rows = []
    for jur in jurisdictions:
        code = jur["code"]
        js = jur_stats.get(code, {})
        tier_en, tier_fr = TIER_LABELS.get(jur["tier"], (jur["tier"], jur["tier"]))
        col_c = len(js.get("collections", set()))
        ent_c = js.get("entries", 0)
        free_c = js.get("free_open", 0)
        os_c = js.get("open_source", 0)
        hi_c = js.get("high_conf", 0)
        dim_c = len(js.get("dimensions", set()))
        compare_rows.append(
            "<tr>"
            f'<th scope="row"><a href="/jurisdictions/{code.lower()}/"><code>{_e(code)}</code> {_bi(jur["name_en"], jur["name_fr"])}</a></th>'
            f'<td>{_bi(tier_en, tier_fr)}</td>'
            f'<td class="num-col">{col_c}</td>'
            f'<td class="num-col">{ent_c}</td>'
            f'<td class="num-col">{free_c}</td>'
            f'<td class="num-col">{os_c}</td>'
            f'<td class="num-col">{hi_c}</td>'
            f'<td class="num-col">{dim_c} / {len(dimensions)}</td>'
            f'<td><a class="btn btn-secondary btn-small" href="/explore/?jur={_e(code)}">{_bi("Explore", "Explorer")}</a> '
            f'<a class="btn btn-secondary btn-small" href="/v1/jurisdictions/{code.lower()}.json">JSON</a></td>'
            "</tr>"
        )
    compare_body = (
        '<section class="hero">'
        f'<h1>{_bi("Jurisdiction Comparison Matrix", "Matrice comparative des juridictions")}</h1>'
        f'<p class="hero-lead">{_bi("Compare indexed collections, total resources, free/open availability, open-source count, high-confidence verification, and active thematic dimensions across Canada (CA + 13 provinces and territories).", "Comparez les collections indexées, le total des ressources, la disponibilité gratuite/ouverte, les projets à code ouvert, la vérification haute confiance et les dimensions actives partout au Canada (CA + 13 provinces et territoires).")}</p>'
        '<div class="kpi-strip">'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Active Jurisdictions", "Juridictions actives")}</span><span class="kpi-value">{active_jur_count} / {len(jurisdictions)}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Collections", "Collections")}</span><span class="kpi-value">{stats["collections"]}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Total Entries", "Entrées totales")}</span><span class="kpi-value">{stats["entries"]}</span></div>'
        f'<div class="kpi-card"><span class="kpi-label">{_bi("Active Dimensions", "Dimensions actives")}</span><span class="kpi-value">{active_dim_count} / {len(dimensions)}</span></div>'
        "</div></section>"
        '<section class="section-block">'
        '<div class="table-wrap" role="region" aria-label="Jurisdiction comparison table" tabindex="0">'
        '<table class="data-table">'
        f'<caption>{_bi("EyeEh-deep coverage across all 14 Canadian jurisdictions", "Couverture EyeEh-deep des 14 juridictions canadiennes")}</caption>'
        "<thead><tr>"
        f'<th scope="col">{_bi("Jurisdiction", "Juridiction")}</th>'
        f'<th scope="col">{_bi("Tier", "Palier")}</th>'
        f'<th scope="col" class="num-col">{_bi("Collections", "Collections")}</th>'
        f'<th scope="col" class="num-col">{_bi("Entries", "Entrées")}</th>'
        f'<th scope="col" class="num-col">{_bi("Free / Open", "Gratuit / Ouvert")}</th>'
        f'<th scope="col" class="num-col">{_bi("Open Source", "Code ouvert")}</th>'
        f'<th scope="col" class="num-col">{_bi("High Conf.", "Haute conf.")}</th>'
        f'<th scope="col" class="num-col">{_bi("Active Dimensions", "Dimensions actives")}</th>'
        f'<th scope="col">{_bi("Links", "Liens")}</th>'
        "</tr></thead>"
        f'<tbody>{"".join(compare_rows)}</tbody>'
        "<tfoot><tr>"
        f'<th scope="row">{_bi("Canada Total (14 jurisdictions)", "Total Canada (14 juridictions)")}</th>'
        f'<td>{_bi("All tiers", "Tous paliers")}</td>'
        f'<td class="num-col">{stats["collections"]}</td>'
        f'<td class="num-col">{stats["entries"]}</td>'
        f'<td class="num-col">{stats["free_open"]}</td>'
        f'<td class="num-col">{stats["open_source"]}</td>'
        f'<td class="num-col">{stats["high_conf"]}</td>'
        f'<td class="num-col">{active_dim_count} / {len(dimensions)}</td>'
        f'<td><a class="btn btn-primary btn-small" href="/explore/">{_bi("Explore all", "Tout explorer")}</a></td>'
        "</tr></tfoot>"
        "</table></div></section>"
        f"{verification_breakdown_html}"
    )
    out["compare/index.html"] = _render_page(
        title="Compare Jurisdictions | EyeEh-deep",
        description="Bilingual comparison matrix of EyeEh-deep open content coverage across Canada (CA + 13 provinces and territories).",
        canonical_path="/compare/",
        active_nav="compare",
        body_html=compare_body,
    )

    # 7. API Docs (/api/)
    col_api_rows = "".join(
        f'<tr><td><a href="/v1/collections/{_e(c["meta"]["id"])}.json"><code>/v1/collections/{_e(c["meta"]["id"])}.json</code></a></td>'
        f'<td>JSON</td><td>{_e(c["meta"]["name"])} ({_e(c["meta"]["jurisdiction"])}) — {len(c["entries"])} entries</td></tr>'
        for c in collections
    )
    dim_api_links = ", ".join(
        f'<a href="/v1/dimensions/{_e(d["id"])}.json"><code>{_e(d["id"])}</code></a>'
        for d in dimensions
    )
    jur_api_links = ", ".join(
        f'<a href="/v1/jurisdictions/{j["code"].lower()}.json"><code>{j["code"].lower()}</code></a>'
        for j in jurisdictions
    )
    api_body = (
        '<section class="hero">'
        f'<h1>{_bi("Static JSON API, OpenAPI 3.1 & Atom Feed", "API JSON statique, OpenAPI 3.1 et flux Atom")}</h1>'
        f'<p class="hero-lead">{_bi("All endpoints are pre-generated pure-static files served directly from Cloudflare Pages with CORS enabled and zero Worker invocations.", "Tous les points de terminaison sont des fichiers statiques pré-générés servis directement depuis Cloudflare Pages avec CORS activé et zéro Worker.")}</p>'
        "</section>"
        '<div class="table-wrap"><table class="data-table"><caption>EyeEh-deep Static API Endpoints</caption>'
        '<thead><tr><th scope="col">Endpoint</th><th scope="col">Format</th><th scope="col">Description</th></tr></thead><tbody>'
        '<tr><td><a href="/v1/openapi.json"><code>/v1/openapi.json</code></a></td><td>OpenAPI 3.1.0</td><td>Machine-readable OpenAPI 3.1.0 specification for all static endpoints</td></tr>'
        '<tr><td><a href="/v1/catalog/index.json"><code>/v1/catalog/index.json</code></a></td><td>JSON</td><td>Counts, collections, dimensions, jurisdictions, and endpoint index</td></tr>'
        '<tr><td><a href="/v1/catalog/entries.json"><code>/v1/catalog/entries.json</code></a></td><td>JSON</td><td>Normalized flat list of all indexed resources across all collections</td></tr>'
        f"{col_api_rows}"
        f'<tr><td><code>/v1/dimensions/{{id}}.json</code></td><td>JSON</td><td>Per-dimension resource slices ({dim_api_links})</td></tr>'
        f'<tr><td><code>/v1/jurisdictions/{{code}}.json</code></td><td>JSON</td><td>Per-jurisdiction slices across all 14 codes ({jur_api_links})</td></tr>'
        '<tr><td><a href="/v1/schemas/entry.schema.json"><code>/v1/schemas/entry.schema.json</code></a></td><td>JSON Schema</td><td>Draft 2020-12 schema for individual entries</td></tr>'
        '<tr><td><a href="/v1/schemas/collection.schema.json"><code>/v1/schemas/collection.schema.json</code></a></td><td>JSON Schema</td><td>Draft 2020-12 schema for collection metadata</td></tr>'
        '<tr><td><a href="/feeds/updates.xml"><code>/feeds/updates.xml</code></a></td><td>Atom 1.0 XML</td><td>Recently verified resources across EyeEh-deep (<code>&lt;summary type="text"&gt;</code>)</td></tr>'
        "</tbody></table></div>"
        '<section class="section-block card">'
        '<h2>Example</h2>'
        '<pre role="region" aria-label="curl examples" tabindex="0"><code>curl -sS https://deep.eyeeh.ca/v1/openapi.json\n'
        'curl -sS https://deep.eyeeh.ca/v1/catalog/index.json\n'
        'curl -sS https://deep.eyeeh.ca/v1/dimensions/3d-spatial.json\n'
        'curl -sS https://deep.eyeeh.ca/v1/jurisdictions/on.json</code></pre>'
        "</section>"
    )
    out["api/index.html"] = _render_page(
        title="Static API | EyeEh-deep",
        description="OpenAPI 3.1.0 specification, static JSON API, JSON Schemas, and Atom feed documentation for EyeEh-deep.",
        canonical_path="/api/",
        active_nav="api",
        body_html=api_body,
    )

    # 8. Contribute (/contribute/)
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

    # 9. About (/about/)
    about_body = (
        '<section class="hero">'
        f'<h1>{_bi("About EyeEh-deep", "À propos d\u2019EyeEh-deep")}</h1>'
        f'<p class="hero-lead">{_bi("EyeEh-deep is the layered, multi-dimensional open-content repository inside the EyeEh ecosystem, complementing real-time status monitoring (eyeeh.ca) and official government open-data mirroring (govdata.eyeeh.ca).", "EyeEh-deep est le répertoire multidimensionnel de contenu ouvert de l\u2019écosystème EyeEh, complémentaire à la surveillance de statut (eyeeh.ca) et aux données gouvernementales ouvertes (govdata.eyeeh.ca).")}</p>'
        "</section>"
        '<div class="card-grid">'
        '<article class="card">'
        f'<h2>{_bi("Origin & License", "Origine et licence")}</h2>'
        '<p class="card-desc">Collection #1 (<code>toronto-3d</code>) was imported from <a href="https://github.com/adpaolucci/toronto-3d-index" rel="noopener noreferrer">adpaolucci/toronto-3d-index</a> and expanded across Canadian jurisdictions. Repository metadata, schemas, and tooling are Apache-2.0; indexed third-party works keep their own licenses.</p>'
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
        f'<li><a href="{REPO_URL}" rel="noopener noreferrer">EnhancedHeuristics/EyeEh-deep</a> — SHA-256 Git repository</li>'
        "</ul></article>"
        "</div>"
        f"{verification_breakdown_html}"
    )
    out["about/index.html"] = _render_page(
        title="About | EyeEh-deep",
        description="Mission, provenance, verification rubric, and EyeEh ecosystem context for EyeEh-deep.",
        canonical_path="/about/",
        active_nav="about",
        body_html=about_body,
    )

    # 10. Region-Unavailable (ZERO <script> tags!)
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

    # 11. 404 (ZERO <script> tags!)
    not_found_body = (
        '<section class="card error-card">'
        '<p class="error-code">404</p>'
        "<h1>Page not found</h1>"
        "<p>The requested page does not exist on EyeEh-deep.</p>"
        "<hr>"
        '<h2 lang="fr">Page introuvable</h2>'
        '<p lang="fr">La page demandée n\u2019existe pas sur EyeEh-deep.</p>'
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

    # 12. Static JSON API, OpenAPI 3.1.0 & JSON Schemas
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
            "active_dimensions": active_dim_count,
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
        "dimensions": [
            {
                **d,
                "entry_count": len(dim_entries.get(d["id"], [])),
                "api_url": f"{SITE_ORIGIN}/v1/dimensions/{d['id']}.json",
            }
            for d in dimensions
        ],
        "jurisdictions": [
            {
                **j,
                "collection_count": len(jur_stats.get(j["code"], {}).get("collections", set())),
                "entry_count": jur_stats.get(j["code"], {}).get("entries", 0),
                "free_open_count": jur_stats.get(j["code"], {}).get("free_open", 0),
                "open_source_count": jur_stats.get(j["code"], {}).get("open_source", 0),
                "high_confidence_count": jur_stats.get(j["code"], {}).get("high_conf", 0),
                "active_dimensions": sorted(jur_stats.get(j["code"], {}).get("dimensions", set())),
                "api_url": f"{SITE_ORIGIN}/v1/jurisdictions/{j['code'].lower()}.json",
            }
            for j in jurisdictions
        ],
        "endpoints": {
            "openapi": f"{SITE_ORIGIN}/v1/openapi.json",
            "catalog_index": f"{SITE_ORIGIN}/v1/catalog/index.json",
            "entries": f"{SITE_ORIGIN}/v1/catalog/entries.json",
            "collection_template": f"{SITE_ORIGIN}/v1/collections/{{id}}.json",
            "dimension_template": f"{SITE_ORIGIN}/v1/dimensions/{{id}}.json",
            "jurisdiction_template": f"{SITE_ORIGIN}/v1/jurisdictions/{{code}}.json",
            "compare_page": f"{SITE_ORIGIN}/compare/",
            "entry_schema": f"{SITE_ORIGIN}/v1/schemas/entry.schema.json",
            "collection_schema": f"{SITE_ORIGIN}/v1/schemas/collection.schema.json",
            "atom_feed": f"{SITE_ORIGIN}/feeds/updates.xml",
        },
    }
    out["v1/catalog/index.json"] = _canonical_json(catalog_index)
    out["v1/catalog/entries.json"] = _entries_json(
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
    for d in dimensions:
        d_id = d["id"]
        d_list = dim_entries.get(d_id, [])
        out[f"v1/dimensions/{d_id}.json"] = _canonical_json(
            {
                "schema_version": 1,
                "dimension": d,
                "count": len(d_list),
                "collections": sorted({e["collection"] for e in d_list}),
                "jurisdictions": sorted({e["jurisdiction"] for e in d_list}),
                "entries": d_list,
            }
        )
    for j in jurisdictions:
        code = j["code"]
        js = jur_stats.get(code, {})
        j_list = jur_entries.get(code, [])
        j_col_summaries = [
            {
                "id": c["meta"]["id"],
                "name": c["meta"]["name"],
                "name_fr": c["meta"]["name_fr"],
                "city": c["meta"].get("city", ""),
                "entry_count": len(c["entries"]),
                "api_url": f"{SITE_ORIGIN}/v1/collections/{c['meta']['id']}.json",
            }
            for c in collections
            if c["meta"]["jurisdiction"] == code
        ]
        out[f"v1/jurisdictions/{code.lower()}.json"] = _canonical_json(
            {
                "schema_version": 1,
                "jurisdiction": j,
                "counts": {
                    "collections": len(js.get("collections", set())),
                    "entries": js.get("entries", 0),
                    "free_open": js.get("free_open", 0),
                    "open_source": js.get("open_source", 0),
                    "high_confidence": js.get("high_conf", 0),
                    "active_dimensions": len(js.get("dimensions", set())),
                },
                "collections": j_col_summaries,
                "active_dimensions": sorted(js.get("dimensions", set())),
                "entries": j_list,
            }
        )
    out["v1/openapi.json"] = _canonical_json(
        _build_openapi_spec(
            collections=collections,
            dimensions=dimensions,
            jurisdictions=jurisdictions,
            stats=stats,
        )
    )
    out["v1/schemas/entry.schema.json"] = (repo_root / "schema" / "entry.schema.json").read_text(encoding="utf-8")
    out["v1/schemas/collection.schema.json"] = (repo_root / "schema" / "collection.schema.json").read_text(encoding="utf-8")

    # 13. Atom 1.0 Feed (/feeds/updates.xml) — <summary type="text"> only (D5)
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

    # 14. Discovery files (robots.txt, llms.txt, security.txt, sitemap.xml)
    out["robots.txt"] = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /region-unavailable/\n"
        f"Sitemap: {SITE_ORIGIN}/sitemap.xml\n"
    )
    llms_col_lines = "".join(
        f"- {c['meta']['name']} ({c['meta']['jurisdiction']}): {SITE_ORIGIN}/v1/collections/{c['meta']['id']}.json\n"
        for c in collections
    )
    out["llms.txt"] = (
        "# EyeEh-deep\n\n"
        "> Layered, multi-dimensional public repository for open content related to Canada.\n\n"
        f"- Web Explorer: {SITE_ORIGIN}/\n"
        f"- Dimensions: {SITE_ORIGIN}/dimensions/\n"
        f"- Jurisdiction Comparison Matrix: {SITE_ORIGIN}/compare/\n"
        f"- OpenAPI 3.1.0 Spec: {SITE_ORIGIN}/v1/openapi.json\n"
        f"- Catalog Index JSON: {SITE_ORIGIN}/v1/catalog/index.json\n"
        f"- All Entries JSON: {SITE_ORIGIN}/v1/catalog/entries.json\n"
        f"{llms_col_lines}"
        f"- Atom Feed: {SITE_ORIGIN}/feeds/updates.xml\n"
        f"- Source Repository: {REPO_URL}\n"
    )
    out[".well-known/security.txt"] = (
        "Contact: mailto:security@enhancedheuristics.ca\n"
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

    # 15. Cloudflare Pages _headers (strict CSP, zero s-maxage with SWR per RFC 9111 §4.2.4)
    noscript_csp = (
        "default-src 'self'; script-src 'none'; script-src-attr 'none'; style-src 'self'; "
        "img-src 'self'; connect-src 'none'; object-src 'none'; frame-ancestors 'none'; "
        "base-uri 'none'; form-action 'none'"
    )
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
        "/dimensions/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/jurisdictions/*\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=3600, stale-if-error=86400\n"
        "\n"
        "/compare/*\n"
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
        "  ! Content-Security-Policy\n"
        f"  Content-Security-Policy: {noscript_csp}\n"
        "  ! Cache-Control\n"
        "  Cache-Control: private, no-store\n"
        "\n"
        "/region-unavailable/index.html\n"
        "  ! Content-Security-Policy\n"
        f"  Content-Security-Policy: {noscript_csp}\n"
        "  ! Cache-Control\n"
        "  Cache-Control: private, no-store\n"
        "\n"
        "/404\n"
        "  ! Content-Security-Policy\n"
        f"  Content-Security-Policy: {noscript_csp}\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=3600, stale-while-revalidate=86400, stale-if-error=86400\n"
        "\n"
        "/404.html\n"
        "  ! Content-Security-Policy\n"
        f"  Content-Security-Policy: {noscript_csp}\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=3600, stale-while-revalidate=86400, stale-if-error=86400\n"
        "\n"
        "/robots.txt\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=3600, stale-while-revalidate=86400, stale-if-error=86400\n"
        "\n"
        "/sitemap.xml\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=3600, stale-while-revalidate=86400, stale-if-error=86400\n"
        "\n"
        "/llms.txt\n"
        "  Content-Type: text/plain; charset=utf-8\n"
        "  ! Cache-Control\n"
        "  Cache-Control: public, max-age=3600, stale-while-revalidate=86400, stale-if-error=86400\n"
        "\n"
        "/.well-known/security.txt\n"
        "  Content-Type: text/plain; charset=utf-8\n"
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
