/* EyeEh-deep — Pure Vanilla JS (Zero-XSS: textContent/createElement only) */
(function () {
  "use strict";

  var LANG_KEY = "eyeeh_deep_lang";
  var THEME_KEY = "eyeeh_deep_theme";
  var ENTRIES_URL = "/v1/catalog/entries.json";
  var PAGE_SIZE = 48;
  var entriesPromise = null;
  var langListeners = [];

  function readPref(key, fallback) {
    try {
      return window.localStorage.getItem(key) || fallback;
    } catch (_err) {
      return fallback;
    }
  }

  function writePref(key, val) {
    try {
      window.localStorage.setItem(key, val);
    } catch (_err) {
      /* ignore storage errors */
    }
  }

  function removePref(key) {
    try {
      window.localStorage.removeItem(key);
    } catch (_err) {
      /* ignore storage errors */
    }
  }

  function currentLang() {
    return document.documentElement.lang === "fr" ? "fr" : "en";
  }

  function t(en, fr) {
    return currentLang() === "fr" ? fr : en;
  }

  function clearNode(node) {
    while (node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }
    return node;
  }

  function applyLang(lang) {
    var safeLang = lang === "fr" ? "fr" : "en";
    document.documentElement.lang = safeLang;

    var nodes = document.querySelectorAll("[data-en][data-fr]");
    for (var i = 0; i < nodes.length; i += 1) {
      var node = nodes[i];
      var nextText = node.getAttribute("data-" + safeLang);
      if (nextText !== null) {
        node.textContent = nextText;
      }
    }

    var tiles = document.querySelectorAll(".carto-tile[data-en-title][data-fr-title]");
    for (var j = 0; j < tiles.length; j += 1) {
      var tile = tiles[j];
      var title = tile.getAttribute("data-" + safeLang + "-title");
      if (title) {
        tile.setAttribute("aria-label", title + " (" + (tile.getAttribute("data-jur") || "") + ")");
      }
    }

    var buttons = document.querySelectorAll(".lang-btn[data-lang-choice]");
    for (var k = 0; k < buttons.length; k += 1) {
      var btn = buttons[k];
      btn.setAttribute("aria-pressed", btn.getAttribute("data-lang-choice") === safeLang ? "true" : "false");
    }

    writePref(LANG_KEY, safeLang);
    for (var l = 0; l < langListeners.length; l += 1) {
      langListeners[l]();
    }
  }

  function applyTheme(theme, persist) {
    var safeTheme = theme === "light" || theme === "dark" ? theme : "system";
    var meta = document.querySelector('meta[name="color-scheme"]');
    if (safeTheme === "system") {
      document.documentElement.removeAttribute("data-theme");
      if (meta) {
        meta.setAttribute("content", "light dark");
      }
      if (persist) {
        removePref(THEME_KEY);
      }
    } else {
      document.documentElement.setAttribute("data-theme", safeTheme);
      if (meta) {
        meta.setAttribute("content", safeTheme);
      }
      if (persist) {
        writePref(THEME_KEY, safeTheme);
      }
    }

    var buttons = document.querySelectorAll(".theme-btn[data-theme-choice]");
    for (var i = 0; i < buttons.length; i += 1) {
      var btn = buttons[i];
      btn.setAttribute("aria-pressed", btn.getAttribute("data-theme-choice") === safeTheme ? "true" : "false");
    }
  }

  function safeHttpUrl(raw) {
    if (typeof raw !== "string") {
      return null;
    }
    if (/[\x00-\x1f\x7f]/.test(raw)) {
      return null;
    }
    var trimmed = raw.trim();
    if (!/^https?:\/\//i.test(trimmed)) {
      return null;
    }
    try {
      var parsed = new URL(trimmed);
      if (parsed.protocol !== "https:" && parsed.protocol !== "http:") {
        return null;
      }
      if (parsed.username || parsed.password) {
        return null;
      }
      return parsed.href;
    } catch (_err) {
      return null;
    }
  }

  var PLAIN_NUM_RE = /^-?\d+(?:\.\d+)?$/;

  function csvCell(value) {
    if (value === undefined || value === null) {
      return "";
    }
    if (typeof value === "number") {
      return isFinite(value) ? String(value) : "";
    }
    var raw = String(value);
    var leadTrim = raw.replace(/^\s+/, "");
    var isFormulaRisk =
      !PLAIN_NUM_RE.test(raw) &&
      (raw.charAt(0) === "\t" ||
        raw.charAt(0) === "\r" ||
        (leadTrim.length > 0 && "=+-@".indexOf(leadTrim.charAt(0)) !== -1));
    if (isFormulaRisk) {
      raw = "'" + raw;
    }
    if (raw.indexOf(",") !== -1 || raw.indexOf('"') !== -1 || raw.indexOf("\n") !== -1 || raw.indexOf("\r") !== -1) {
      return '"' + raw.replace(/"/g, '""') + '"';
    }
    return raw;
  }

  function triggerDownload(content, mimeType, filename) {
    var blob = new Blob([content], { type: mimeType });
    var url = URL.createObjectURL(blob);
    var link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", filename);
    link.setAttribute("rel", "noopener");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1000);
  }

  function buildCsv(entries) {
    var cols = [
      "id",
      "name",
      "collection",
      "jurisdiction",
      "city",
      "dimension",
      "category",
      "access",
      "status",
      "open_source",
      "license",
      "confidence",
      "method",
      "last_verified",
      "url",
      "repo_url",
      "demo_url",
      "pricing_model",
      "pricing_summary",
      "terms_commercial_use",
      "terms_summary",
      "summary"
    ];
    var lines = [cols.join(",")];
    for (var i = 0; i < entries.length; i += 1) {
      var e = entries[i];
      var ver = e.verification || {};
      var pricing = e.pricing || {};
      var terms = e.terms || {};
      var row = [
        e.id,
        e.name,
        e.collection,
        e.jurisdiction,
        e.city,
        e.dimension,
        e.category,
        e.access,
        e.status,
        e.open_source === true ? "true" : "false",
        e.license || "",
        ver.confidence || "",
        ver.method || "",
        e.last_verified || "",
        e.url || "",
        e.repo_url || "",
        e.demo_url || "",
        pricing.model || "",
        pricing.summary || "",
        terms.commercial_use || "",
        terms.summary || "",
        e.summary || ""
      ];
      lines.push(row.map(csvCell).join(","));
    }
    return lines.join("\n") + "\n";
  }

  function loadEntries() {
    if (!entriesPromise) {
      entriesPromise = window
        .fetch(ENTRIES_URL, { method: "GET", signal: (typeof AbortSignal !== "undefined" && typeof AbortSignal.timeout === "function") ? AbortSignal.timeout(15000) : undefined })
        .then(function (r) {
          if (!r.ok) {
            throw new Error("HTTP " + r.status);
          }
          return r.json();
        })
        .catch(function () {
          return null;
        });
    }
    return entriesPromise;
  }

  function initHeaderControls() {
    var langButtons = document.querySelectorAll(".lang-btn[data-lang-choice]");
    for (var i = 0; i < langButtons.length; i += 1) {
      langButtons[i].addEventListener("click", function (ev) {
        applyLang(ev.currentTarget.getAttribute("data-lang-choice") || "en");
      });
    }

    var themeButtons = document.querySelectorAll(".theme-btn[data-theme-choice]");
    for (var j = 0; j < themeButtons.length; j += 1) {
      themeButtons[j].addEventListener("click", function (ev) {
        applyTheme(ev.currentTarget.getAttribute("data-theme-choice") || "system", true);
      });
    }

    window.addEventListener("storage", function (ev) {
      if (ev.key === THEME_KEY) {
        applyTheme(ev.newValue || "system", false);
      } else if (ev.key === LANG_KEY && ev.newValue) {
        applyLang(ev.newValue);
      }
    });

    applyTheme(readPref(THEME_KEY, "system"), false);
    applyLang(readPref(LANG_KEY, "en"));
  }

  function initHomeCollectionFilter() {
    var input = document.getElementById("home-collection-filter");
    var container = document.querySelector("[data-collection-region-groups]");
    var status = document.getElementById("home-collection-filter-status");
    if (!input || !container) {
      return;
    }
    var sections = Array.prototype.slice.call(container.querySelectorAll(".region-section[data-region]"));
    var cards = Array.prototype.slice.call(container.querySelectorAll("[data-collection-search]"));
    var chips = Array.prototype.slice.call(document.querySelectorAll(".region-chip[data-region-choice]"));
    var activeRegion = "all";

    function update() {
      var q = input.value.trim().toLowerCase();
      var shownTotal = 0;

      for (var i = 0; i < cards.length; i += 1) {
        var card = cards[i];
        var hay = (card.getAttribute("data-collection-search") || "").toLowerCase();
        var cardRegion = card.getAttribute("data-region") || "";
        var matchRegion = activeRegion === "all" || cardRegion === activeRegion;
        var matchQuery = !q || hay.indexOf(q) !== -1;
        var show = matchRegion && matchQuery;
        card.hidden = !show;
        if (show) {
          shownTotal += 1;
        }
      }

      for (var j = 0; j < sections.length; j += 1) {
        var section = sections[j];
        var sectionCards = section.querySelectorAll("[data-collection-search]");
        var anyVisible = false;
        for (var k = 0; k < sectionCards.length; k += 1) {
          if (!sectionCards[k].hidden) {
            anyVisible = true;
            break;
          }
        }
        section.hidden = !anyVisible;
      }

      if (status) {
        status.textContent = t(
          "Showing " + shownTotal + " of " + cards.length + " collections",
          "Affichage de " + shownTotal + " sur " + cards.length + " collections"
        );
      }
    }

    for (var c = 0; c < chips.length; c += 1) {
      chips[c].addEventListener("click", function (ev) {
        activeRegion = ev.currentTarget.getAttribute("data-region-choice") || "all";
        for (var m = 0; m < chips.length; m += 1) {
          chips[m].setAttribute("aria-pressed", chips[m] === ev.currentTarget ? "true" : "false");
        }
        update();
      });
    }

    input.addEventListener("input", update);
    langListeners.push(update);
    update();
  }

  function initQuickCardFilter() {
    var input = document.getElementById("quick-filter-input");
    var grid = document.querySelector("[data-filterable-cards]");
    var status = document.getElementById("quick-filter-status");
    if (!input || !grid) {
      return;
    }
    var cards = Array.prototype.slice.call(grid.querySelectorAll("[data-search-text]"));
    function update() {
      var q = input.value.trim().toLowerCase();
      var shown = 0;
      for (var i = 0; i < cards.length; i += 1) {
        var hay = (cards[i].getAttribute("data-search-text") || "").toLowerCase();
        var match = !q || hay.indexOf(q) !== -1;
        cards[i].hidden = !match;
        if (match) {
          shown += 1;
        }
      }
      if (status) {
        status.textContent = t(
          "Showing " + shown + " of " + cards.length + " resources",
          "Affichage de " + shown + " sur " + cards.length + " ressources"
        );
      }
    }
    input.addEventListener("input", update);
    langListeners.push(update);
    update();
  }

  function openEntryDialog(entry) {
    var dialog = document.getElementById("entry-detail-dialog");
    var content = document.getElementById("entry-dialog-body");
    var titleEl = document.getElementById("entry-dialog-title");
    if (!dialog || !content || !titleEl) {
      return;
    }
    titleEl.textContent = entry.name || "";
    clearNode(content);

    var badges = el("div", "badge-row");
    badges.appendChild(el("span", "badge badge-jur", entry.jurisdiction || ""));
    if (entry.collection_name || entry.collection) {
      badges.appendChild(el("span", "badge badge-col", entry.collection_name || entry.collection));
    }
    badges.appendChild(el("span", "badge badge-tier", entry.category_name || entry.category || ""));
    badges.appendChild(el("span", "badge", entry.access || ""));
    badges.appendChild(el("span", "badge", entry.status || ""));
    if (entry.open_source === true) {
      badges.appendChild(el("span", "badge badge-ok", t("Open Source", "Code ouvert")));
    }
    content.appendChild(badges);

    content.appendChild(el("p", "card-desc", entry.summary || ""));

    var dl = el("dl", "meta-grid");
    function addMeta(label, val) {
      if (!val) {
        return;
      }
      var wrap = el("div");
      wrap.appendChild(el("dt", "", label));
      wrap.appendChild(el("dd", "", val));
      dl.appendChild(wrap);
    }
    addMeta(t("Collection", "Collection"), entry.collection_name || entry.collection);
    addMeta(t("Dimension", "Dimension"), entry.dimension || "");
    addMeta(t("Scope", "Portée"), (entry.coverage && entry.coverage.scope) || "");
    addMeta(t("Creators", "Créateurs"), Array.isArray(entry.creators) ? entry.creators.join(", ") : "");
    addMeta(t("License", "Licence"), entry.license || "");
    if (entry.pricing && entry.pricing.summary) {
      var pricingVal = entry.pricing.summary;
      if (entry.pricing.free_tier) {
        pricingVal += t(" (Free tier: ", " (Offre gratuite : ") + entry.pricing.free_tier + ")";
      }
      addMeta(t("Pricing", "Tarifs"), pricingVal);
    }
    if (entry.terms && entry.terms.summary) {
      var termsParts = [];
      if (entry.terms.commercial_use) {
        termsParts.push(t("commercial use: ", "usage commercial : ") + entry.terms.commercial_use);
      }
      if (entry.terms.redistribution) {
        termsParts.push(t("redistribution: ", "redistribution : ") + entry.terms.redistribution);
      }
      var termsVal = entry.terms.summary;
      if (termsParts.length > 0) {
        termsVal += " (" + termsParts.join("; ") + ")";
      }
      addMeta(t("Terms", "Conditions"), termsVal);
    }
    addMeta(t("Formats", "Formats"), Array.isArray(entry.formats) ? entry.formats.join(", ") : "");
    addMeta(t("Tech Stack", "Technologies"), Array.isArray(entry.tech_stack) ? entry.tech_stack.join(", ") : "");
    addMeta(t("Data Sources", "Sources"), Array.isArray(entry.data_sources) ? entry.data_sources.join(", ") : "");
    addMeta(
      t("Verification", "Vérification"),
      entry.verification ? (entry.verification.confidence || "") + " (" + (entry.verification.method || "") + ")" : ""
    );
    addMeta(t("Last Verified", "Dernière vérif."), entry.last_verified || "");
    content.appendChild(dl);

    if (entry.key_metrics) {
      content.appendChild(el("p", "dialog-meta-row", t("Key metrics: ", "Indicateurs : ") + entry.key_metrics));
    }
    if (entry.notes) {
      content.appendChild(el("p", "dialog-notes", entry.notes));
    }

    var links = el("div", "dialog-links");
    function addLink(label, rawUrl, primary) {
      var href = safeHttpUrl(rawUrl);
      if (!href) {
        return;
      }
      var a = el("a", primary ? "btn btn-primary btn-small" : "btn btn-secondary btn-small", label);
      a.setAttribute("href", href);
      a.setAttribute("rel", "noopener noreferrer");
      links.appendChild(a);
    }
    var primaryHref = safeHttpUrl(entry.url);
    addLink(t("Open Primary Resource", "Ouvrir la ressource"), entry.url, true);
    if (entry.demo_url) {
      addLink(t("Live Demo", "Démo"), entry.demo_url, false);
    }
    if (entry.repo_url) {
      addLink(t("Source Repo", "Dépôt source"), entry.repo_url, false);
    }
    if (entry.pricing && entry.pricing.pricing_url) {
      var pricingHref = safeHttpUrl(entry.pricing.pricing_url);
      if (pricingHref && pricingHref !== primaryHref) {
        addLink(t("Pricing", "Tarifs"), entry.pricing.pricing_url, false);
      }
    }
    if (entry.terms && entry.terms.terms_url) {
      var termsHref = safeHttpUrl(entry.terms.terms_url);
      if (termsHref && termsHref !== primaryHref) {
        addLink(t("Terms", "Conditions"), entry.terms.terms_url, false);
      }
    }
    if (Array.isArray(entry.related_urls)) {
      for (var i = 0; i < entry.related_urls.length; i += 1) {
        var r = entry.related_urls[i];
        if (r && r.label && r.url) {
          addLink(r.label, r.url, false);
        }
      }
    }
    content.appendChild(links);

    if (typeof dialog.showModal === "function") {
      dialog.showModal();
    } else {
      dialog.setAttribute("open", "");
    }
  }

  function initExplorer() {
    var form = document.getElementById("explorer-form");
    var grid = document.getElementById("explorer-results");
    var countEl = document.getElementById("explorer-count");
    if (!form || !grid || !countEl) {
      return;
    }

    var qInput = document.getElementById("exp-q");
    var colSel = document.getElementById("exp-collection");
    var jurSel = document.getElementById("exp-jur");
    var dimSel = document.getElementById("exp-dimension");
    var catSel = document.getElementById("exp-category");
    var accSel = document.getElementById("exp-access");
    var statSel = document.getElementById("exp-status");
    var confSel = document.getElementById("exp-confidence");
    var osCheck = document.getElementById("exp-os");
    var sortSel = document.getElementById("exp-sort");
    var resetBtn = document.getElementById("exp-reset");
    var paginationBar = document.getElementById("explorer-pagination");
    var showMoreBtn = document.getElementById("exp-show-more");
    var showAllBtn = document.getElementById("exp-show-all");
    var exportJsonBtn = document.getElementById("exp-export-json");
    var exportCsvBtn = document.getElementById("exp-export-csv");

    var params = new URLSearchParams(window.location.search);
    if (params.get("q")) { qInput.value = params.get("q"); }
    if (params.get("collection")) { colSel.value = params.get("collection"); }
    if (params.get("jur")) { jurSel.value = params.get("jur").toUpperCase(); }
    if (dimSel && params.get("dimension")) { dimSel.value = params.get("dimension"); }
    if (params.get("category")) {
      var catParam = params.get("category");
      catSel.value = catParam;
      if (!catSel.value && catParam.indexOf(":") === -1) {
        var opts = catSel.querySelectorAll("option");
        for (var oi = 0; oi < opts.length; oi += 1) {
          var ov = opts[oi].value || "";
          if (ov.endsWith(":" + catParam)) {
            catSel.value = ov;
            break;
          }
        }
      }
    }
    if (params.get("access")) { accSel.value = params.get("access"); }
    if (params.get("status")) { statSel.value = params.get("status"); }
    if (params.get("confidence")) { confSel.value = params.get("confidence"); }
    if (params.get("os") === "1") { osCheck.checked = true; }
    if (params.get("sort")) { sortSel.value = params.get("sort"); }

    var allEntries = [];
    var lastMatches = [];
    var visibleLimit = PAGE_SIZE;

    function syncUrl() {
      var next = new URLSearchParams();
      if (qInput.value.trim()) { next.set("q", qInput.value.trim()); }
      if (colSel.value) { next.set("collection", colSel.value); }
      if (jurSel.value) { next.set("jur", jurSel.value); }
      if (dimSel && dimSel.value) { next.set("dimension", dimSel.value); }
      if (catSel.value) { next.set("category", catSel.value); }
      if (accSel.value) { next.set("access", accSel.value); }
      if (statSel.value) { next.set("status", statSel.value); }
      if (confSel.value) { next.set("confidence", confSel.value); }
      if (osCheck.checked) { next.set("os", "1"); }
      if (sortSel.value && sortSel.value !== "name") { next.set("sort", sortSel.value); }
      var qs = next.toString();
      var target = window.location.pathname + (qs ? "?" + qs : "");
      window.history.replaceState(null, "", target);
    }

    function render() {
      var q = qInput.value.trim().toLowerCase();
      var col = colSel.value;
      var jur = jurSel.value;
      var dim = dimSel ? dimSel.value : "";
      var cat = catSel.value;
      var acc = accSel.value;
      var st = statSel.value;
      var conf = confSel.value;
      var osOnly = osCheck.checked;
      var sortBy = sortSel.value || "name";

      var matches = allEntries.filter(function (e) {
        if (col && e.collection !== col) { return false; }
        if (jur && e.jurisdiction !== jur) { return false; }
        if (dim && e.dimension !== dim) { return false; }
        if (cat) {
          var composite = (e.collection || "") + ":" + (e.category || "");
          if (cat !== e.category && cat !== composite) { return false; }
        }
        if (acc && e.access !== acc) { return false; }
        if (st && e.status !== st) { return false; }
        if (conf && (!e.verification || e.verification.confidence !== conf)) { return false; }
        if (osOnly && e.open_source !== true) { return false; }
        if (q) {
          var hay = [
            e.name, e.id, e.summary, e.category, e.category_name, e.collection, e.collection_name,
            e.dimension, e.jurisdiction, e.city,
            e.pricing ? (e.pricing.summary || "") : "",
            e.pricing ? (e.pricing.model || "") : "",
            e.pricing ? (e.pricing.free_tier || "") : "",
            e.terms ? (e.terms.summary || "") : "",
            e.terms ? (e.terms.commercial_use || "") : "",
            Array.isArray(e.tags) ? e.tags.join(" ") : "",
            Array.isArray(e.creators) ? e.creators.join(" ") : "",
            Array.isArray(e.tech_stack) ? e.tech_stack.join(" ") : "",
            Array.isArray(e.formats) ? e.formats.join(" ") : ""
          ].join(" ").toLowerCase();
          if (hay.indexOf(q) === -1) { return false; }
        }
        return true;
      });

      var confRank = { high: 3, medium: 2, low: 1 };
      matches.sort(function (a, b) {
        if (sortBy === "recent") {
          return String(b.last_verified || "").localeCompare(String(a.last_verified || "")) ||
            String(a.name || "").localeCompare(String(b.name || ""));
        }
        if (sortBy === "confidence") {
          var ra = confRank[(a.verification && a.verification.confidence) || ""] || 0;
          var rb = confRank[(b.verification && b.verification.confidence) || ""] || 0;
          return (rb - ra) || String(a.name || "").localeCompare(String(b.name || ""));
        }
        return String(a.name || "").localeCompare(String(b.name || ""));
      });

      lastMatches = matches;
      var shownCount = Math.min(visibleLimit, matches.length);

      if (exportJsonBtn) { exportJsonBtn.disabled = matches.length === 0; }
      if (exportCsvBtn) { exportCsvBtn.disabled = matches.length === 0; }

      if (matches.length === 0) {
        countEl.textContent = t(
          "Showing 0 of " + allEntries.length + " indexed resources",
          "Affichage de 0 sur " + allEntries.length + " ressources indexées"
        );
      } else if (shownCount < matches.length) {
        countEl.textContent = t(
          "Showing 1–" + shownCount + " of " + matches.length + " matching (" + allEntries.length + " total indexed)",
          "Affichage de 1 à " + shownCount + " sur " + matches.length + " correspondances (" + allEntries.length + " indexées)"
        );
      } else {
        countEl.textContent = t(
          "Showing " + matches.length + " of " + allEntries.length + " indexed resources",
          "Affichage de " + matches.length + " sur " + allEntries.length + " ressources indexées"
        );
      }

      clearNode(grid);
      if (matches.length === 0) {
        grid.appendChild(
          el("p", "card muted", t("No resources matched your filters.", "Aucune ressource ne correspond à vos filtres."))
        );
        if (paginationBar) { paginationBar.hidden = true; }
        return;
      }

      for (var i = 0; i < shownCount; i += 1) {
        (function (entry) {
          var card = el("article", "card");
          var badges = el("div", "badge-row");
          badges.appendChild(el("span", "badge badge-jur", entry.jurisdiction || ""));
          if (entry.collection_name || entry.collection) {
            badges.appendChild(el("span", "badge badge-col", entry.collection_name || entry.collection));
          }
          badges.appendChild(el("span", "badge badge-tier", entry.category_name || entry.category || ""));
          if (entry.open_source === true) {
            badges.appendChild(el("span", "badge badge-ok", t("Open Source", "Code ouvert")));
          }
          card.appendChild(badges);

          var heading = el("h2");
          var safeHref = safeHttpUrl(entry.url);
          if (safeHref) {
            var a = el("a", "", entry.name || entry.id);
            a.setAttribute("href", safeHref);
            a.setAttribute("rel", "noopener noreferrer");
            heading.appendChild(a);
          } else {
            heading.textContent = entry.name || entry.id;
          }
          card.appendChild(heading);

          card.appendChild(el("p", "card-desc", entry.summary || ""));

          var dl = el("dl", "meta-grid");
          var d1 = el("div");
          d1.appendChild(el("dt", "", t("Access", "Accès")));
          d1.appendChild(el("dd", "", entry.access || ""));
          var d2 = el("div");
          d2.appendChild(el("dt", "", t("Verified", "Vérifié")));
          d2.appendChild(el("dd", "", (entry.verification && entry.verification.confidence) || ""));
          dl.appendChild(d1);
          dl.appendChild(d2);
          if (entry.pricing && entry.pricing.summary) {
            var d3 = el("div");
            d3.appendChild(el("dt", "", t("Pricing", "Tarifs")));
            d3.appendChild(el("dd", "", entry.pricing.summary));
            dl.appendChild(d3);
          }
          card.appendChild(dl);

          var actions = el("div", "card-link-row");
          var detailBtn = el("button", "btn btn-secondary btn-small", t("Details", "Détails"));
          detailBtn.setAttribute("type", "button");
          detailBtn.addEventListener("click", function () {
            openEntryDialog(entry);
          });
          actions.appendChild(detailBtn);
          if (safeHref) {
            var openA = el("a", "btn btn-primary btn-small", t("Open", "Ouvrir"));
            openA.setAttribute("href", safeHref);
            openA.setAttribute("rel", "noopener noreferrer");
            actions.appendChild(openA);
          }
          card.appendChild(actions);
          grid.appendChild(card);
        })(matches[i]);
      }

      if (paginationBar && showMoreBtn && showAllBtn) {
        var remaining = matches.length - shownCount;
        if (remaining > 0) {
          var step = Math.min(PAGE_SIZE, remaining);
          showMoreBtn.textContent = t(
            "Show " + step + " more",
            "Afficher " + step + " de plus"
          );
          showAllBtn.textContent = t(
            "Show all (" + matches.length + ")",
            "Tout afficher (" + matches.length + ")"
          );
          paginationBar.hidden = false;
        } else {
          paginationBar.hidden = true;
        }
      }
    }

    var dialog = document.getElementById("entry-detail-dialog");
    var closeBtn = document.getElementById("entry-dialog-close");
    if (dialog && closeBtn) {
      closeBtn.addEventListener("click", function () {
        if (typeof dialog.close === "function") {
          dialog.close();
        } else {
          dialog.removeAttribute("open");
        }
      });
    }

    if (showMoreBtn) {
      showMoreBtn.addEventListener("click", function () {
        visibleLimit += PAGE_SIZE;
        render();
      });
    }
    if (showAllBtn) {
      showAllBtn.addEventListener("click", function () {
        visibleLimit = lastMatches.length || PAGE_SIZE;
        render();
      });
    }
    if (exportJsonBtn) {
      exportJsonBtn.addEventListener("click", function () {
        if (!lastMatches.length) { return; }
        var payload = JSON.stringify(
          {
            exported_by: "EyeEh-deep",
            count: lastMatches.length,
            entries: lastMatches
          },
          null,
          2
        ) + "\n";
        triggerDownload(payload, "application/json;charset=utf-8", "eyeeh-deep-filtered.json");
      });
    }
    if (exportCsvBtn) {
      exportCsvBtn.addEventListener("click", function () {
        if (!lastMatches.length) { return; }
        triggerDownload(buildCsv(lastMatches), "text/csv;charset=utf-8", "eyeeh-deep-filtered.csv");
      });
    }

    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      visibleLimit = PAGE_SIZE;
      syncUrl();
      render();
    });
    var controls = [qInput, colSel, jurSel, catSel, accSel, statSel, confSel, osCheck, sortSel];
    if (dimSel) {
      controls.push(dimSel);
    }
    for (var i = 0; i < controls.length; i += 1) {
      controls[i].addEventListener("input", function () {
        visibleLimit = PAGE_SIZE;
        syncUrl();
        render();
      });
      controls[i].addEventListener("change", function () {
        visibleLimit = PAGE_SIZE;
        syncUrl();
        render();
      });
    }
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        qInput.value = "";
        colSel.value = "";
        jurSel.value = "";
        if (dimSel) { dimSel.value = ""; }
        catSel.value = "";
        accSel.value = "";
        statSel.value = "";
        confSel.value = "";
        osCheck.checked = false;
        sortSel.value = "name";
        visibleLimit = PAGE_SIZE;
        syncUrl();
        render();
      });
    }

    langListeners.push(render);

    loadEntries().then(function (data) {
      if (!data || !Array.isArray(data.entries)) {
        countEl.textContent = t(
          "Could not load catalog index right now. Try refreshing.",
          "Impossible de charger l'index du catalogue. Veuillez réessayer."
        );
        return;
      }
      allEntries = data.entries;
      render();
    });
  }

  if (typeof globalThis !== "undefined") {
    globalThis.__EYEEH_DEEP_PURE__ = {
      safeHttpUrl: safeHttpUrl,
      csvCell: csvCell,
      buildCsv: buildCsv
    };
  }

  if (typeof document !== "undefined") {
    document.addEventListener("DOMContentLoaded", function () {
      initHeaderControls();
      initHomeCollectionFilter();
      initQuickCardFilter();
      initExplorer();
    });
  }
})();
