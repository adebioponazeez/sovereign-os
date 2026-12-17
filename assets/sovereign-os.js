window.__SOV_PAGES__ = [{"label":"00 Foundry Command","href":"/00-foundry-command"},{"label":"Planetary Command","href":"/planetary-command"},{"label":"Capital, Policy \u0026 Convexity","href":"/capital,-policy-\u0026-convexity"},{"label":"Demand \u0026 Pain Archaeology","href":"/demand-\u0026-pain-archaeology"},{"label":"Hyperscaler, Energy \u0026 Space","href":"/hyperscaler,-energy-\u0026-space"},{"label":"HackerTube \u0026 Research","href":"/hackertube-\u0026-research"},{"label":"Frontier AI \u0026 Labs","href":"/frontier-ai-\u0026-labs"},{"label":"Global TV \u0026 Sports","href":"/global-tv-\u0026-sports"},{"label":"Planetary Earth \u0026 Local Ops","href":"/planetary-earth-\u0026-local-ops"},{"label":"Web Terminals \u0026 Cloud","href":"/web-terminals-\u0026-cloud"},{"label":"01 Dark Factories \u0026 Vibe","href":"/01-dark-factories-\u0026-vibe"},{"label":"02 AI-Native OS","href":"/02-ai-native-os"},{"label":"03 Kernels \u0026 Off-GitHub","href":"/03-kernels-\u0026-off-github"},{"label":"04 AI ERPs \u0026 Org Singularity","href":"/04-ai-erps-\u0026-org-singularity"},{"label":"05 Design, WebGPU \u0026 Glass","href":"/05-design,-webgpu-\u0026-glass"},{"label":"06 Motion, Rive \u0026 DESIGN.md","href":"/06-motion,-rive-\u0026-design.md"},{"label":"07 Frontier AI Protocols","href":"/07-frontier-ai-protocols"},{"label":"08 Agentic Fintech \u0026 DeFAI","href":"/08-agentic-fintech-\u0026-defai"},{"label":"09 Sovereign L0-L6 \u0026 Proof","href":"/09-sovereign-l0-l6-\u0026-proof"},{"label":"10 Mesh, Energy \u0026 Trade","href":"/10-mesh,-energy-\u0026-trade"},{"label":"11 Bio, Robotics \u0026 Worlds","href":"/11-bio,-robotics-\u0026-worlds"},{"label":"12 Elite Discords \u0026 OSINT","href":"/12-elite-discords-\u0026-osint"},{"label":"13 Frontier Evals \u0026 Operators","href":"/13-frontier-evals-\u0026-operators"},{"label":"14 Infinite Agentic \u0026 Liquid","href":"/14-infinite-agentic-\u0026-liquid"}];
(function () {
  "use strict";

  const IS_EMBED = (window.self !== window.top) || (window.location.search.indexOf("sov_embed=1") !== -1);
  if (IS_EMBED) {
    document.documentElement.classList.add("sov-embedded");
    return;
  }

  const STORAGE_MRU       = "sov_mru_v4";
  const STORAGE_SPLIT_URL = "sov_split_url_v4";
  const STORAGE_SPLIT_ON  = "sov_split_on_v4";
  const STORAGE_ZEN       = "sov_zen_v4";
  const STORAGE_PROJ      = "sov_proj_v4";
  const STORAGE_TELEMETRY = "sov_telemetry_cache_v4";

  const QUICK_ACTIONS = [
    { label: "Cloud Action: Run Tier 2 Deep Harvest & Foundry", href: "https://github.com/adebioponazeez/sovereign-os/actions/workflows/foundry_cycle.yml", group: "Action", ext: true },
    { label: "Cloud Action: Run Tier 1 30-Min Trade Pulse", href: "https://github.com/adebioponazeez/sovereign-os/actions/workflows/event_pulse.yml", group: "Action", ext: true },
    { label: "Cloud Action: Option 12 Spawn A2A + x402 Asset", href: "https://github.com/adebioponazeez/sovereign-os/actions/workflows/foundry_spawn.yml", group: "Action", ext: true },
    { label: "24/7 Cloud Hub (Phone & Projector Mirror)", href: "https://adebioponazeez.github.io/sovereign-os/", group: "Cloud", ext: true },
    { label: "Master SOT Table (All Harvested Verticals)", href: "https://adebioponazeez.github.io/sovereign-os/sovereign_master_sot.html", group: "Cloud", ext: true },
    { label: "Terminal: World Monitor Live Map", href: "https://www.worldmonitor.app/dashboard", group: "Terminal", ext: true },
    { label: "Terminal: Gloom Bloomberg Web Terminal", href: "https://term.gloom.sh", group: "Terminal", ext: true },
    { label: "Benchmark: METR Autonomy Time Horizons", href: "https://metr.org/time-horizons/", group: "Eval", ext: true },
    { label: "Benchmark: ARC-AGI-2 & ARC-AGI-3 Leaderboard", href: "https://arcprize.org/leaderboard", group: "Eval", ext: true },
    { label: "Odds: Polymarket Live Regime Markets", href: "https://polymarket.com", group: "Macro", ext: true }
  ];

  function classify(label, href) {
    const s = (label + " " + href).toLowerCase();
    if (/foundry|planetary-command|capital|demand|pain|hyperscaler/.test(s)) return "I. Command";
    if (/infinite|evals|dark|native-os|kernel|erp|frontier-ai|hackertube/.test(s)) return "II. Foundry & AI";
    if (/protocol|fintech|defai|sovereign-l0|design|motion|rive|mesh|bio|discord/.test(s)) return "III. Frontier";
    return "IV. Ops & Media";
  }

  function injectSpeculationRules() {
    try {
      if (!(window.HTMLScriptElement && HTMLScriptElement.supports && HTMLScriptElement.supports("speculationrules"))) return;
      const sc = document.createElement("script");
      sc.type = "speculationrules";
      sc.textContent = JSON.stringify({
        prerender: [{
          where: { and: [{ href_matches: "/*" }, { not: { href_matches: "/*sov_embed=1*" } }, { not: { selector_matches: "[target=_blank]" } }] },
          eagerness: "moderate"
        }]
      });
      document.head.appendChild(sc);
    } catch {}
  }

  function discoverPagesAndHideNativeBar() {
    const pages = [];
    const seen = new Set();
    let nativeBar = null;

    // 1. Scrape Glance's actual top navigation bar regardless of class naming
    const candidates = Array.from(document.querySelectorAll('header a, .header a, .header-container a, nav a, [class*="nav"] a, [class*="header"] a'));
    candidates.forEach((a) => {
      try {
        if (!a.href) return;
        const u = new URL(a.href, window.location.origin);
        if (u.origin !== window.location.origin) return;
        if (u.pathname.startsWith("/assets")) return;
        const label = (a.textContent || "").replace(/\s+/g, " ").trim();
        if (!label || label.length > 60) return;
        if (seen.has(u.pathname)) return;
        seen.add(u.pathname);
        pages.push({ label, href: u.pathname, group: classify(label, u.pathname), ext: false });
        if (!nativeBar) {
          nativeBar = a.closest('.header-container') || a.closest('header') || a.closest('.header') || a.closest('nav');
        }
      } catch {}
    });

    // 2. Merge with build-time manifest fallback so dock ALWAYS mounts 100% of cockpits
    if (Array.isArray(window.__SOV_PAGES__)) {
      window.__SOV_PAGES__.forEach((p) => {
        if (!p || !p.href || seen.has(p.href)) return;
        seen.add(p.href);
        pages.push({ label: p.label, href: p.href, group: classify(p.label, p.href), ext: false });
      });
    }

    if (nativeBar) nativeBar.classList.add("sov-native-hidden");
    return pages;
  }

  function getMRU() {
    try { return JSON.parse(localStorage.getItem(STORAGE_MRU) || "[]"); } catch { return []; }
  }
  function recordMRU(href) {
    const cur = getMRU().filter((u) => u !== href);
    cur.unshift(href);
    try { localStorage.setItem(STORAGE_MRU, JSON.stringify(cur.slice(0, 8))); } catch {}
    return cur;
  }

  function bindSpecularCards() {
    let raf = 0;
    document.addEventListener("pointermove", (e) => {
      if (raf) return;
      raf = requestAnimationFrame(() => {
        raf = 0;
        const card = e.target && e.target.closest ? e.target.closest(".widget-content, .card") : null;
        if (!card) return;
        const r = card.getBoundingClientRect();
        card.style.setProperty("--mx", (e.clientX - r.left).toFixed(1) + "px");
        card.style.setProperty("--my", (e.clientY - r.top).toFixed(1) + "px");
      });
    }, { passive: true });
  }

  function initTelemetryBeacon(beaconEl, foundryHref) {
    beaconEl.href = foundryHref;
    const now = Date.now();
    try {
      const cached = JSON.parse(sessionStorage.getItem(STORAGE_TELEMETRY) || "null");
      if (cached && (now - cached.ts) < 180000) {
        renderBeacon(beaconEl, cached.shocks, cached.verdict, cached.skills);
        return;
      }
    } catch {}
    Promise.all([
      fetch("https://adebioponazeez.github.io/sovereign-os/data/live_events.json").then((r) => r.ok ? r.json() : null).catch(() => null),
      fetch("https://adebioponazeez.github.io/sovereign-os/data/foundry_live.json").then((r) => r.ok ? r.json() : null).catch(() => null)
    ]).then(([ev, fn]) => {
      const shocks = (ev && typeof ev.shock_count === "number") ? ev.shock_count : 0;
      const verdict = (fn && fn.council && fn.council.verdict) ? fn.council.verdict : "LIVE";
      const skills = (fn && fn.calibration && typeof fn.calibration.total_skills === "number") ? fn.calibration.total_skills : 0;
      try { sessionStorage.setItem(STORAGE_TELEMETRY, JSON.stringify({ ts: now, shocks, verdict, skills })); } catch {}
      renderBeacon(beaconEl, shocks, verdict, skills);
    });
  }

  function renderBeacon(el, shocks, verdict, skills) {
    if (shocks > 0) {
      el.classList.add("alert");
      el.innerHTML = '<span class="sov-pulse-dot"></span><span>' + shocks + ' DELTA' + (shocks > 1 ? 'S' : '') + '</span>';
    } else {
      el.classList.remove("alert");
      el.innerHTML = '<span class="sov-pulse-dot"></span><span>' + verdict + (skills ? ' Â· ' + skills + ' SKL' : '') + '</span>';
    }
  }

  function init() {
    if (document.getElementById("sov-dock")) return;
    injectSpeculationRules();
    bindSpecularCards();

    const pages = discoverPagesAndHideNativeBar();
    if (!pages.length) return;

    const currentPath = decodeURIComponent(window.location.pathname).replace(/\/$/, "") || "/";
    let activeIdx = pages.findIndex((p) => (decodeURIComponent(p.href).replace(/\/$/, "") || "/") === currentPath);
    if (activeIdx < 0) activeIdx = 0;

    const activePage = pages[activeIdx];
    const mruList    = recordMRU(activePage.href);
    const flipHref   = mruList.find((u) => u !== activePage.href) || pages[(activeIdx + 1) % pages.length].href;
    const prevPage   = pages[(activeIdx - 1 + pages.length) % pages.length];
    const nextPage   = pages[(activeIdx + 1) % pages.length];

    const groupsOrder = ["I. Command", "II. Foundry & AI", "III. Frontier", "IV. Ops & Media"];
    const grouped = {};
    groupsOrder.forEach((g) => (grouped[g] = []));
    pages.forEach((p) => {
      if (!grouped[p.group]) grouped[p.group] = [];
      grouped[p.group].push(p);
    });

    if (localStorage.getItem(STORAGE_ZEN) === "1") document.documentElement.classList.add("sov-zen");
    if (localStorage.getItem(STORAGE_PROJ) === "1") document.documentElement.classList.add("sov-projector");

    let openSplitView = function () {};
    let toggleSplitView = function () {};
    let openMatrix = function () {};
    let openPalette = function () {};

    // ----------------------------------------------------------------------
    // 1. FLOATING HYPERGRAPH DOCK
    // ----------------------------------------------------------------------
    const dock = document.createElement("div");
    dock.id = "sov-dock";

    const brand = document.createElement("a");
    brand.className = "sov-brand";
    brand.href = pages[0].href;
    brand.innerHTML = '<span class="sov-orb"></span><span>Sovereign</span>';
    dock.appendChild(brand);

    const beacon = document.createElement("a");
    beacon.id = "sov-beacon";
    beacon.innerHTML = '<span class="sov-pulse-dot"></span><span>SYNC</span>';
    dock.appendChild(beacon);
    initTelemetryBeacon(beacon, pages[0].href);

    const d1 = document.createElement("span");
    d1.className = "sov-divider";
    dock.appendChild(d1);

    const pillarWraps = [];
    groupsOrder.forEach((gName) => {
      const items = grouped[gName];
      if (!items || !items.length) return;
      const wrap = document.createElement("div");
      wrap.className = "sov-pillar-wrap";
      const hasActive = items.some((it) => it.href === activePage.href);

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "sov-pillar-btn" + (hasActive ? " has-active" : "");
      btn.innerHTML = `<span>${gName}</span><span class="sov-cnt">${items.length}</span>`;

      const pop = document.createElement("div");
      pop.className = "sov-popover";
      pop.innerHTML = `<div class="sov-pop-head"><span>${gName}</span><span>Open / Split</span></div>`;

      items.forEach((it) => {
        const row = document.createElement("div");
        row.className = "sov-pop-row";

        const link = document.createElement("a");
        link.className = "sov-pop-link" + (it.href === activePage.href ? " active" : "");
        link.href = it.href;
        link.textContent = it.label;

        const spBtn = document.createElement("button");
        spBtn.type = "button";
        spBtn.className = "sov-pop-split-btn";
        spBtn.textContent = "SPLIT";
        spBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          wrap.classList.remove("open");
          openSplitView(it.href);
        });

        row.appendChild(link);
        row.appendChild(spBtn);
        pop.appendChild(row);
      });

      let closeTimer = null;
      wrap.addEventListener("mouseenter", () => {
        clearTimeout(closeTimer);
        pillarWraps.forEach((w) => { if (w !== wrap) w.classList.remove("open"); });
        wrap.classList.add("open");
      });
      wrap.addEventListener("mouseleave", () => {
        closeTimer = setTimeout(() => wrap.classList.remove("open"), 140);
      });
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const isOpen = wrap.classList.contains("open");
        pillarWraps.forEach((w) => w.classList.remove("open"));
        if (!isOpen) wrap.classList.add("open");
      });

      wrap.appendChild(btn);
      wrap.appendChild(pop);
      dock.appendChild(wrap);
      pillarWraps.push(wrap);
    });

    const d2 = document.createElement("span");
    d2.className = "sov-divider";
    dock.appendChild(d2);

    const flipBtn = document.createElement("a");
    flipBtn.className = "sov-icon-btn";
    flipBtn.href = flipHref;
    flipBtn.title = "Flip-Flop to Previous Cockpit (Alt + `)";
    flipBtn.textContent = "FLIP";
    dock.appendChild(flipBtn);

    const splitBtn = document.createElement("button");
    splitBtn.type = "button";
    splitBtn.className = "sov-icon-btn";
    splitBtn.title = "Dual-Cockpit Live Split View (Alt + S)";
    splitBtn.textContent = "SPLIT";
    dock.appendChild(splitBtn);

    const matrixBtn = document.createElement("button");
    matrixBtn.type = "button";
    matrixBtn.className = "sov-icon-btn";
    matrixBtn.title = "2D Constellation Matrix (Ctrl + M)";
    matrixBtn.innerHTML = '<span>MAP</span><span class="sov-kbd">^M</span>';
    dock.appendChild(matrixBtn);

    const cmdBtn = document.createElement("button");
    cmdBtn.type = "button";
    cmdBtn.className = "sov-cmdk-btn";
    cmdBtn.title = "Command Palette (Ctrl + K or /)";
    cmdBtn.innerHTML = '<span>JUMP</span><span class="sov-kbd">^K</span>';
    dock.appendChild(cmdBtn);

    document.body.appendChild(dock);
    document.documentElement.classList.add("sov-dock-ready");

    // ----------------------------------------------------------------------
    // 2. SWISS-EDITORIAL COCKPIT MASTHEAD (INSTRUMENT SERIF + LIVE TELEMETRY)
    // ----------------------------------------------------------------------
    const mainTarget = document.querySelector("main, .page-content, .page-columns-container, .content-bounds");
    if (mainTarget && !document.getElementById("sov-masthead")) {
      const mast = document.createElement("section");
      mast.id = "sov-masthead";
      mast.innerHTML =
        '<div>' +
          '<div class="sov-mast-eyebrow">' + activePage.group.toUpperCase() + ' // COCKPIT ' + String(activeIdx + 1).padStart(2, "0") + ' OF ' + pages.length + '</div>' +
          '<h1 class="sov-mast-title">' + activePage.label + '</h1>' +
        '</div>' +
        '<div class="sov-mast-right">' +
          '<div class="sov-mast-clock" id="sov-mast-clock">SYNCING TELEMETRY...</div>' +
          '<div class="sov-mast-actions">' +
            '<a class="sov-icon-btn" href="' + prevPage.href + '" title="Previous (Alt+Left)">â€¹ PREV</a>' +
            '<a class="sov-icon-btn" href="' + nextPage.href + '" title="Next (Alt+Right)">NEXT â€º</a>' +
            '<button type="button" class="sov-icon-btn" id="sov-mast-split">SPLIT LENS</button>' +
            '<button type="button" class="sov-icon-btn" id="sov-mast-map">ALL ' + pages.length + ' COCKPITS</button>' +
          '</div>' +
        '</div>';
      mainTarget.parentNode.insertBefore(mast, mainTarget);

      const clk = document.getElementById("sov-mast-clock");
      function tickClock() {
        const d = new Date();
        clk.textContent = "UTC " + d.toISOString().slice(11, 19) + "  |  LAGOS " + d.toLocaleTimeString([], { hour12: false });
      }
      tickClock();
      setInterval(tickClock, 1000);
      document.getElementById("sov-mast-split").addEventListener("click", () => toggleSplitView());
      document.getElementById("sov-mast-map").addEventListener("click", () => openMatrix());
    }

    // ----------------------------------------------------------------------
    // 3. DUAL-COCKPIT LIVE SPLIT-VIEW DRAWER (ALT+S)
    // ----------------------------------------------------------------------
    const splitDrawer = document.createElement("aside");
    splitDrawer.id = "sov-split-drawer";
    splitDrawer.innerHTML =
      '<div id="sov-split-resizer" title="Drag to resize"></div>' +
      '<div class="sov-split-bar">' +
        '<span class="sov-split-lbl">SPLIT LENS</span>' +
        '<select id="sov-split-select"></select>' +
        '<button type="button" class="sov-icon-btn" id="sov-split-swap">SWAP</button>' +
        '<button type="button" class="sov-icon-btn" id="sov-split-close">ESC</button>' +
      '</div>' +
      '<iframe id="sov-split-frame" loading="lazy"></iframe>';
    document.body.appendChild(splitDrawer);

    const splitSelect = document.getElementById("sov-split-select");
    const splitFrame  = document.getElementById("sov-split-frame");
    const splitSwap   = document.getElementById("sov-split-swap");
    const splitClose  = document.getElementById("sov-split-close");
    const splitResize = document.getElementById("sov-split-resizer");

    pages.forEach((p) => {
      const opt = document.createElement("option");
      opt.value = p.href;
      opt.textContent = p.label;
      splitSelect.appendChild(opt);
    });

    function toEmbedUrl(href) { return href + (href.indexOf("?") === -1 ? "?sov_embed=1" : "&sov_embed=1"); }

    openSplitView = function (targetHref) {
      const url = targetHref || sessionStorage.getItem(STORAGE_SPLIT_URL) || flipHref || pages[0].href;
      splitSelect.value = url;
      if (splitFrame.getAttribute("data-src") !== url) {
        splitFrame.setAttribute("data-src", url);
        splitFrame.src = toEmbedUrl(url);
      }
      document.documentElement.classList.add("sov-split-open");
      splitBtn.classList.add("active");
      sessionStorage.setItem(STORAGE_SPLIT_ON, "1");
      sessionStorage.setItem(STORAGE_SPLIT_URL, url);
    };

    function closeSplitView() {
      document.documentElement.classList.remove("sov-split-open");
      splitBtn.classList.remove("active");
      sessionStorage.setItem(STORAGE_SPLIT_ON, "0");
    }

    toggleSplitView = function () {
      if (document.documentElement.classList.contains("sov-split-open")) closeSplitView();
      else openSplitView();
    };

    splitBtn.addEventListener("click", toggleSplitView);
    splitClose.addEventListener("click", closeSplitView);
    splitSelect.addEventListener("change", () => openSplitView(splitSelect.value));
    splitSwap.addEventListener("click", () => {
      const sec = splitSelect.value;
      sessionStorage.setItem(STORAGE_SPLIT_URL, activePage.href);
      sessionStorage.setItem(STORAGE_SPLIT_ON, "1");
      window.location.href = sec;
    });

    let resizing = false;
    splitResize.addEventListener("mousedown", (e) => { resizing = true; e.preventDefault(); splitFrame.style.pointerEvents = "none"; });
    window.addEventListener("mousemove", (e) => {
      if (!resizing) return;
      const pct = Math.min(72, Math.max(26, ((window.innerWidth - e.clientX) / window.innerWidth) * 100));
      document.documentElement.style.setProperty("--sov-split-w", pct.toFixed(1) + "vw");
    });
    window.addEventListener("mouseup", () => { if (resizing) { resizing = false; splitFrame.style.pointerEvents = "auto"; } });
    if (sessionStorage.getItem(STORAGE_SPLIT_ON) === "1") openSplitView(sessionStorage.getItem(STORAGE_SPLIT_URL) || flipHref);

    // ----------------------------------------------------------------------
    // 4. 2D SPATIAL CONSTELLATION MATRIX (CTRL+M)
    // ----------------------------------------------------------------------
    const matrixBg = document.createElement("div");
    matrixBg.id = "sov-matrix-backdrop";
    matrixBg.innerHTML =
      '<div class="sov-matrix-top">' +
        '<div><div class="sov-matrix-sub">Spatial Hypergraph // Method of Loci</div><div class="sov-matrix-title">Sovereign Constellation Matrix</div></div>' +
        '<input id="sov-matrix-filter" type="text" autocomplete="off" placeholder="Filter cockpits (Enter: Open | Shift+Enter: Split Lens)..." />' +
      '</div>' +
      '<div class="sov-matrix-grid" id="sov-matrix-grid"></div>' +
      '<div class="sov-matrix-foot"><span>Active: ' + activePage.label + '</span><span>Arrows / D-Pad Â· Enter: Jump Â· Shift+Enter: Split Â· Alt+Z: Zen Â· Alt+P: Projector Â· Esc</span></div>';
    document.body.appendChild(matrixBg);

    const matrixFilter = document.getElementById("sov-matrix-filter");
    const matrixGrid   = document.getElementById("sov-matrix-grid");
    let matrixTiles = [];
    let matrixFocusIdx = 0;

    function renderMatrix(query) {
      const q = (query || "").trim().toLowerCase();
      matrixGrid.innerHTML = "";
      matrixTiles = [];
      groupsOrder.forEach((gName) => {
        const items = (grouped[gName] || []).filter((it) => !q || (it.label + " " + gName).toLowerCase().includes(q));
        if (!items.length) return;
        const quad = document.createElement("div");
        quad.className = "sov-quad";
        quad.innerHTML = `<div class="sov-quad-head"><span>${gName}</span><span>${items.length}</span></div>`; items.forEach((it) => { const tile = document.createElement("a"); tile.className = "sov-tile" + (it.href === activePage.href ? " active" : ""); tile.href = it.href; const mruPos = mruList.indexOf(it.href); const meta = (it.href === activePage.href) ? "ACTIVE" : (mruPos > 0 && mruPos <= 3 ? "RECENT" : ""); tile.innerHTML = `<span>${it.label}</span><span class="sov-tile-meta">${meta}</span>`; tile.addEventListener("click", (e) => { if (e.shiftKey) { e.preventDefault(); closeMatrix(); openSplitView(it.href); } }); quad.appendChild(tile); matrixTiles.push(tile); }); matrixGrid.appendChild(quad); }); matrixFocusIdx = 0; if (matrixTiles[0]) matrixTiles[0].classList.add("focused"); }  openMatrix = function () { closePalette(); pillarWraps.forEach((w) => w.classList.remove("open")); matrixBg.classList.add("open"); matrixFilter.value = ""; renderMatrix(""); setTimeout(() => matrixFilter.focus(), 20); }; function closeMatrix() { matrixBg.classList.remove("open"); }  matrixBtn.addEventListener("click", openMatrix); matrixBg.addEventListener("click", (e) => { if (e.target === matrixBg) closeMatrix(); }); matrixFilter.addEventListener("input", () => renderMatrix(matrixFilter.value));  // ---------------------------------------------------------------------- // 5. CTRL+K COMMAND PALETTE & CHORDED GO-TO GRAMMAR // ---------------------------------------------------------------------- const allItems = pages.concat(QUICK_ACTIONS); const palBg = document.createElement("div"); palBg.id = "sov-palette-backdrop"; palBg.innerHTML = '<div id="sov-palette" role="dialog" aria-modal="true">' + '<input id="sov-pal-input" type="text" autocomplete="off" placeholder="Jump to any cockpit, terminal, or Foundry action (Shift+Enter: Split Lens)..." />' + '<div id="sov-pal-list"></div>' + '<div class="sov-pal-foot"><span>Active: ' + activePage.label + '</span><span>Enter: Jump Â· Shift+Enter: Split Â· Ctrl+M: Matrix Â· Esc</span></div>' + '</div>'; document.body.appendChild(palBg);  const palInput = document.getElementById("sov-pal-input"); const palList  = document.getElementById("sov-pal-list"); let filtered = allItems.slice(); let selIdx = 0;  function renderPal() { palList.innerHTML = ""; filtered.forEach((item, idx) => { const a = document.createElement("a"); a.className = "sov-pal-item" + (idx === selIdx ? " selected" : ""); a.href = item.href; if (item.ext) { a.target = "_blank"; a.rel = "noreferrer"; } a.innerHTML = `<span>${item.label}</span><span class="sov-pal-tag">${item.group}</span>`;
        a.addEventListener("mouseenter", () => { selIdx = idx; updatePalSel(); });
        a.addEventListener("click", (e) => { if (e.shiftKey && !item.ext) { e.preventDefault(); closePalette(); openSplitView(item.href); } });
        palList.appendChild(a);
      });
    }
    function updatePalSel() {
      Array.from(palList.children).forEach((el, i) => {
        el.classList.toggle("selected", i === selIdx);
        if (i === selIdx) el.scrollIntoView({ block: "nearest" });
      });
    }
    openPalette = function () {
      closeMatrix();
      pillarWraps.forEach((w) => w.classList.remove("open"));
      palBg.classList.add("open");
      palInput.value = "";
      filtered = allItems.slice();
      selIdx = 0;
      renderPal();
      setTimeout(() => palInput.focus(), 20);
    };
    function closePalette() { palBg.classList.remove("open"); }

    cmdBtn.addEventListener("click", openPalette);
    palBg.addEventListener("click", (e) => { if (e.target === palBg) closePalette(); });
    document.addEventListener("click", () => pillarWraps.forEach((w) => w.classList.remove("open")));
    palInput.addEventListener("input", () => {
      const q = palInput.value.trim().toLowerCase();
      filtered = q ? allItems.filter((it) => (it.label + " " + it.group).toLowerCase().includes(q)) : allItems.slice();
      selIdx = 0;
      renderPal();
    });

    const chordHud = document.createElement("div");
    chordHud.id = "sov-chord-hud";
    chordHud.innerHTML = "GO TO: <b>[F]</b> Foundry Â· <b>[P]</b> Planetary Â· <b>[D]</b> Demand Â· <b>[E]</b> Evals Â· <b>[I]</b> Infinite AI Â· <b>[H]</b> Hyperscaler Â· <b>[M]</b> Matrix";
    document.body.appendChild(chordHud);
    let chordArmed = false, chordTimer = null;
    function disarmChord() { chordArmed = false; clearTimeout(chordTimer); chordHud.classList.remove("show"); }
    function findPage(rx) { const h = pages.find((p) => rx.test((p.label + " " + p.href).toLowerCase())); return h ? h.href : null; }

    document.addEventListener("keydown", (e) => {
      const inField = /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || "");
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); palBg.classList.contains("open") ? closePalette() : openPalette(); return; }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "m") { e.preventDefault(); matrixBg.classList.contains("open") ? closeMatrix() : openMatrix(); return; }
      if (e.altKey && e.key.toLowerCase() === "s") { e.preventDefault(); toggleSplitView(); return; }
      if (e.altKey && (e.key === "`" || e.code === "Backquote")) { e.preventDefault(); window.location.href = flipHref; return; }
      if (e.altKey && e.key.toLowerCase() === "z") { e.preventDefault(); const on = document.documentElement.classList.toggle("sov-zen"); localStorage.setItem(STORAGE_ZEN, on ? "1" : "0"); return; }
      if (e.altKey && e.key.toLowerCase() === "p") { e.preventDefault(); const on = document.documentElement.classList.toggle("sov-projector"); localStorage.setItem(STORAGE_PROJ, on ? "1" : "0"); return; }

      if (matrixBg.classList.contains("open")) {
        if (e.key === "Escape") { closeMatrix(); return; }
        if ((e.key === "ArrowDown" || e.key === "ArrowRight") && matrixTiles.length) { e.preventDefault(); matrixTiles[matrixFocusIdx].classList.remove("focused"); matrixFocusIdx = (matrixFocusIdx + 1) % matrixTiles.length; matrixTiles[matrixFocusIdx].classList.add("focused"); matrixTiles[matrixFocusIdx].scrollIntoView({ block: "nearest" }); return; }
        if ((e.key === "ArrowUp" || e.key === "ArrowLeft") && matrixTiles.length) { e.preventDefault(); matrixTiles[matrixFocusIdx].classList.remove("focused"); matrixFocusIdx = (matrixFocusIdx - 1 + matrixTiles.length) % matrixTiles.length; matrixTiles[matrixFocusIdx].classList.add("focused"); matrixTiles[matrixFocusIdx].scrollIntoView({ block: "nearest" }); return; }
        if (e.key === "Enter" && matrixTiles[matrixFocusIdx]) { e.preventDefault(); const href = matrixTiles[matrixFocusIdx].getAttribute("href"); closeMatrix(); e.shiftKey ? openSplitView(href) : (window.location.href = href); return; }
        return;
      }
      if (palBg.classList.contains("open")) {
        if (e.key === "Escape") { closePalette(); return; }
        if (e.key === "ArrowDown") { e.preventDefault(); selIdx = Math.min(selIdx + 1, filtered.length - 1); updatePalSel(); return; }
        if (e.key === "ArrowUp")   { e.preventDefault(); selIdx = Math.max(selIdx - 1, 0); updatePalSel(); return; }
        if (e.key === "Enter" && filtered[selIdx]) { e.preventDefault(); const c = filtered[selIdx]; closePalette(); if (e.shiftKey && !c.ext) openSplitView(c.href); else if (c.ext) window.open(c.href, "_blank", "noreferrer"); else window.location.href = c.href; return; }
        return;
      }
      if (inField) return;
      if (chordArmed) {
        const k = e.key.toLowerCase(); disarmChord();
        if (k === "m") { e.preventDefault(); openMatrix(); return; }
        const map = { f: /00-foundry|foundry-command/, p: /planetary-command/, d: /demand|pain/, e: /frontier-evals|operators/, i: /infinite-agentic|liquid/, h: /hyperscaler|energy/, c: /capital|policy/, l: /frontier-ai|labs/ };
        if (map[k]) { const dest = findPage(map[k]); if (dest) { e.preventDefault(); window.location.href = dest; } }
        return;
      }
      if (e.key === "g" && !e.ctrlKey && !e.metaKey && !e.altKey) { chordArmed = true; chordHud.classList.add("show"); chordTimer = setTimeout(disarmChord, 2000); return; }
      if (e.key === "/") { e.preventDefault(); openPalette(); return; }
      if (e.altKey && e.key === "ArrowLeft")  { e.preventDefault(); window.location.href = prevPage.href; return; }
      if (e.altKey && e.key === "ArrowRight") { e.preventDefault(); window.location.href = nextPage.href; return; }
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();