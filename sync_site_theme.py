"""
sync_site_theme.py — One-Click Unified Editorial Newspaper Theme & Category Sync
================================================================================
Automatically fixes ALL pages in sr9429743686/marketmunafa-web in one clean run:
  1. Upgrades old navy-blue header/footer pages (`orders`, `results`, `tools`,
     `about`, `contact`, `privacy`, `disclaimer` — both root `.html` and `/index.html`)
     to the exact new Market Munafa Editorial Newspaper V2 header, slide-out drawer,
     section strip, live Nifty/Sensex ticker, Dark Mode toggle, and footer —
     WITHOUT touching any page's inner tools, charts, filters, or JavaScript!
  2. Removes the redundant `Scorecard` (`/tools#score`) link from `index.html`,
     all static/tool pages, and all existing multilingual post pages.
  3. Fixes the `Order Wins` category bug:
     - Updates `posts/index.json` and `posts.json` so Gold/Silver/Crude/IPO/Macro
       posts keep their proper category and NEVER appear under `Order Wins`, while
       actual corporate order-win posts get the `"ORDER WINS"` label.
     - Updates `index.html` and post nav links so `Order Wins` filters strictly
       `ORDER WINS` (and adds `Gold & Silver` to the section strip).
"""

import glob
import json
import os
import re

SITE_BASE = "https://marketmunafa.com"
LOGO_URL = f"{SITE_BASE}/logo.png?v=2"
TICKER_WORKER_URL = "https://mm-live-tracker.sr9429743686.workers.dev"

CHROME_CSS_START = "<!-- MM_UNIFIED_CHROME_CSS_START -->"
CHROME_CSS_END = "<!-- MM_UNIFIED_CHROME_CSS_END -->"
CHROME_HDR_START = "<!-- MM_UNIFIED_CHROME_HDR_START -->"
CHROME_HDR_END = "<!-- MM_UNIFIED_CHROME_HDR_END -->"
CHROME_FTR_START = "<!-- MM_UNIFIED_CHROME_FTR_START -->"
CHROME_FTR_END = "<!-- MM_UNIFIED_CHROME_FTR_END -->"

UNIFIED_CHROME_CSS = f"""{CHROME_CSS_START}
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Merriweather:wght@700;900&display=swap" rel="stylesheet" />
  <style id="mm-unified-chrome-style">
    :root {{
      --mm-paper: #ffffff; --mm-paper-alt: #f7f8fa; --mm-ink: #111827; --mm-ink-soft: #374151;
      --mm-muted: #6b7280; --mm-rule: #e5e7eb; --mm-rule-strong: #111827;
      --mm-accent: #b91c1c; --mm-accent-blue: #1d4ed8; --mm-accent-green: #047857;
      --mm-up: #15803d; --mm-dn: #b91c1c;
      --mm-serif: 'Merriweather', Georgia, serif;
      --mm-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
    }}
    body.dark-mode {{
      --mm-paper: #0f141c; --mm-paper-alt: #161d28; --mm-ink: #f3f4f6; --mm-ink-soft: #d1d5db;
      --mm-muted: #9ca3af; --mm-rule: #253041; --mm-rule-strong: #f3f4f6;
      --mm-accent: #ef4444; --mm-accent-blue: #60a5fa; --mm-accent-green: #34d399;
      --mm-up: #4ade80; --mm-dn: #f87171;
      background: #0f141c !important; color: #f3f4f6 !important;
    }}
    body.dark-mode .card, body.dark-mode .stat-card, body.dark-mode .box, body.dark-mode .panel,
    body.dark-mode .order-card, body.dark-mode .result-card, body.dark-mode .tool-card,
    body.dark-mode .contact-card, body.dark-mode .info-card {{
      background: #161d28 !important; border-color: #253041 !important; color: #f3f4f6 !important;
    }}
    body.dark-mode input, body.dark-mode select, body.dark-mode textarea {{
      background: #0f141c !important; color: #f3f4f6 !important; border-color: #334155 !important;
    }}
    .mm-ed-wrap, .mm-ed-wrap * {{ box-sizing: border-box; }}
    .mm-ed-wrap {{ font-family: var(--mm-sans); color: var(--mm-ink); }}
    .mm-ed-wrap a {{ color: inherit; text-decoration: none; }}
    .mm-ed-bar {{ background: var(--mm-paper-alt); border-bottom: 1px solid var(--mm-rule); font-size: 12px; color: var(--mm-muted); }}
    .mm-ed-bar-in {{ max-width: 1240px; margin: 0 auto; padding: 6px 16px; display: flex; justify-content: space-between; align-items: center; gap: 10px; }}
    .mm-ed-left {{ display: flex; align-items: center; gap: 8px; font-weight: 600; }}
    .mm-dot-live {{ width: 7px; height: 7px; border-radius: 50%; background: #9ca3af; display: inline-block; }}
    .mm-dot-live.open {{ background: #16a34a; box-shadow: 0 0 6px #16a34a; }}
    .mm-ed-mast {{ background: var(--mm-paper); border-bottom: 2px solid var(--mm-rule-strong); position: sticky; top: 0; z-index: 95; }}
    .mm-ed-mast-in {{ max-width: 1240px; margin: 0 auto; padding: 10px 16px; display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 12px; }}
    .mm-icon-btn {{ background: transparent; border: 1px solid var(--mm-rule); color: var(--mm-ink); width: 36px; height: 36px; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center; cursor: pointer; font-size: 17px; font-weight: 700; padding: 0; line-height: 1; }}
    .mm-mast-brand {{ display: inline-flex; align-items: center; justify-content: center; gap: 9px; }}
    .mm-mast-brand img {{ width: 30px; height: 30px; border-radius: 6px; object-fit: cover; display: block; }}
    .mm-mast-name {{ font-family: var(--mm-serif); font-size: 24px; font-weight: 900; letter-spacing: -0.5px; color: var(--mm-ink); line-height: 1; }}
    .mm-mast-name span {{ color: var(--mm-accent); }}
    .mm-mast-right {{ display: flex; align-items: center; gap: 6px; }}
    .mm-sec-strip {{ background: var(--mm-paper); border-bottom: 1px solid var(--mm-rule); }}
    .mm-sec-in {{ max-width: 1240px; margin: 0 auto; padding: 0 16px; display: flex; align-items: center; gap: 2px; overflow-x: auto; scrollbar-width: none; }}
    .mm-sec-in::-webkit-scrollbar {{ display: none; }}
    .mm-sec-in a {{ padding: 10px 11px; font-size: 13px; font-weight: 700; color: var(--mm-ink-soft); white-space: nowrap; border-bottom: 2.5px solid transparent; }}
    .mm-sec-in a:hover {{ color: var(--mm-accent); }}
    .mm-sec-in a.mm-active {{ color: var(--mm-accent); border-bottom-color: var(--mm-accent); }}
    .mm-sec-in a.mm-tool-link {{ color: var(--mm-accent-green); }}
    .mm-sec-in a.mm-tool-link.mm-active {{ color: var(--mm-accent-green); border-bottom-color: var(--mm-accent-green); }}
    .mm-ticker-bar {{ background: var(--mm-paper-alt); border-bottom: 1px solid var(--mm-rule); font-variant-numeric: tabular-nums; }}
    .mm-ticker-in {{ max-width: 1240px; margin: 0 auto; padding: 7px 16px; display: flex; align-items: center; gap: 16px; overflow-x: auto; scrollbar-width: none; font-size: 12.5px; }}
    .mm-ticker-in::-webkit-scrollbar {{ display: none; }}
    .mm-idx-item {{ display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; padding-right: 16px; border-right: 1px solid var(--mm-rule); }}
    .mm-idx-item:last-child {{ border-right: none; }}
    .mm-idx-name {{ font-weight: 800; color: var(--mm-ink); }}
    .mm-idx-val {{ font-weight: 600; color: var(--mm-ink-soft); }}
    .mm-idx-up {{ color: var(--mm-up); font-weight: 700; }}
    .mm-idx-dn {{ color: var(--mm-dn); font-weight: 700; }}
    .mm-drawer-bd {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 900; }}
    .mm-drawer-bd.open {{ display: block; }}
    .mm-side-drawer {{ position: fixed; top: 0; left: -305px; width: 285px; height: 100%; background: var(--mm-paper); color: var(--mm-ink); z-index: 910; padding: 18px; overflow-y: auto; transition: left 0.22s ease; border-right: 1px solid var(--mm-rule); font-family: var(--mm-sans); }}
    .mm-side-drawer.open {{ left: 0; }}
    .mm-drawer-hdr {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 12px; margin-bottom: 14px; border-bottom: 2px solid var(--mm-rule-strong); }}
    .mm-drawer-grp {{ font-size: 11px; font-weight: 800; color: var(--mm-muted); text-transform: uppercase; letter-spacing: 0.7px; margin: 14px 0 6px 0; }}
    .mm-drawer-links {{ list-style: none; margin: 0; padding: 0; }}
    .mm-drawer-links li {{ border-bottom: 1px solid var(--mm-rule); }}
    .mm-drawer-links a {{ display: block; padding: 9px 2px; font-size: 14px; font-weight: 600; color: var(--mm-ink); text-decoration: none; }}
    .mm-drawer-links a:hover {{ color: var(--mm-accent); }}
    footer.mm-ed-footer {{ background: var(--mm-paper-alt) !important; color: var(--mm-muted) !important; border-top: 3px solid var(--mm-rule-strong) !important; margin-top: 36px; padding: 26px 16px 24px !important; font-family: var(--mm-sans); font-size: 13px; text-align: center; }}
    footer.mm-ed-footer .mm-ftr-title {{ font-family: var(--mm-serif); font-size: 19px; font-weight: 900; color: var(--mm-ink); margin-bottom: 6px; }}
    footer.mm-ed-footer .mm-ftr-title span {{ color: var(--mm-accent); }}
    footer.mm-ed-footer .mm-ftr-links {{ margin-top: 10px; display: flex; justify-content: center; flex-wrap: wrap; gap: 14px; }}
    footer.mm-ed-footer .mm-ftr-links a {{ color: var(--mm-ink-soft) !important; font-weight: 600; text-decoration: none; }}
    footer.mm-ed-footer .mm-ftr-links a:hover {{ color: var(--mm-accent) !important; }}
    @media (max-width: 720px) {{ .mm-mast-name {{ font-size: 20px; }} }}
  </style>
{CHROME_CSS_END}"""


def build_unified_header_html(active_key=""):
    def cls(key, is_tool=False):
        parts = []
        if is_tool:
            parts.append("mm-tool-link")
        if active_key == key:
            parts.append("mm-active")
        return f' class="{" ".join(parts)}"' if parts else ""

    return f"""{CHROME_HDR_START}
<div class="mm-ed-wrap">
  <div class="mm-drawer-bd" id="mm-drawer-bd"></div>
  <aside class="mm-side-drawer" id="mm-side-drawer" aria-label="All Sections">
    <div class="mm-drawer-hdr">
      <strong style="font-family:var(--mm-serif);font-size:18px;">Market Munafa</strong>
      <button class="mm-icon-btn" id="mm-drawer-close" type="button" aria-label="Close Menu">&times;</button>
    </div>
    <div class="mm-drawer-grp">Live Dashboards &amp; Tools</div>
    <ul class="mm-drawer-links">
      <li><a href="{SITE_BASE}/orders">Corporate Order Wins Tracker</a></li>
      <li><a href="{SITE_BASE}/results">Quarterly Results Dashboard</a></li>
      <li><a href="{SITE_BASE}/tools">Free Stock Market Calculators</a></li>
    </ul>
    <div class="mm-drawer-grp">News Sections</div>
    <ul class="mm-drawer-links">
      <li><a href="{SITE_BASE}/">Top Headlines</a></li>
      <li><a href="{SITE_BASE}/?cat=ORDER%20WINS">Order Wins</a></li>
      <li><a href="{SITE_BASE}/?cat=STOCKS%20RESULT">Quarterly Results</a></li>
      <li><a href="{SITE_BASE}/?cat=INTRADAY">Intraday &amp; Nifty Pivots</a></li>
      <li><a href="{SITE_BASE}/?cat=IPO">IPO &amp; Listings</a></li>
      <li><a href="{SITE_BASE}/?cat=GOLD">Gold &amp; Silver</a></li>
      <li><a href="{SITE_BASE}/?cat=BANK%20CREDIT%20CARDS">Bank / Credit Cards</a></li>
    </ul>
    <div class="mm-drawer-grp">Policies &amp; Info</div>
    <ul class="mm-drawer-links">
      <li><a href="{SITE_BASE}/about">About Us</a></li>
      <li><a href="{SITE_BASE}/contact">Contact Us</a></li>
      <li><a href="{SITE_BASE}/privacy">Privacy Policy</a></li>
      <li><a href="{SITE_BASE}/disclaimer">Disclaimer</a></li>
    </ul>
  </aside>

  <div class="mm-ed-bar">
    <div class="mm-ed-bar-in">
      <div class="mm-ed-left"><span id="mm-mkt-dot" class="mm-dot-live"></span><span id="mm-mkt-status">Markets Desk</span></div>
      <div style="font-size:12px;font-weight:600;">Independent Indian Equity Desk</div>
    </div>
  </div>

  <div class="mm-ed-mast" role="banner">
    <div class="mm-ed-mast-in">
      <button class="mm-icon-btn" id="mm-menu-open" type="button" aria-label="Open Menu">&#9776;</button>
      <a class="mm-mast-brand" href="{SITE_BASE}/">
        <img src="{LOGO_URL}" alt="Market Munafa" />
        <span class="mm-mast-name">Market <span>Munafa</span></span>
      </a>
      <div class="mm-mast-right">
        <a class="mm-icon-btn" href="{SITE_BASE}/" aria-label="Search">&#128269;</a>
        <button class="mm-icon-btn" id="mm-dark-btn" type="button" aria-label="Toggle Dark Mode">&#9790;</button>
      </div>
    </div>
  </div>

  <nav class="mm-sec-strip" aria-label="Main Navigation">
    <div class="mm-sec-in">
      <a href="{SITE_BASE}/">Top News</a>
      <a href="{SITE_BASE}/?cat=ORDER%20WINS">Order Wins</a>
      <a href="{SITE_BASE}/?cat=STOCKS%20RESULT">Results</a>
      <a href="{SITE_BASE}/?cat=INTRADAY">Nifty &amp; Intraday</a>
      <a href="{SITE_BASE}/?cat=IPO">IPO</a>
      <a href="{SITE_BASE}/?cat=GOLD">Gold &amp; Silver</a>
      <a href="{SITE_BASE}/?cat=BANK%20CREDIT%20CARDS">Bank / Credit Cards</a>
      <a{cls("orders", True)} href="{SITE_BASE}/orders">Order Tracker &#8599;</a>
      <a{cls("results", True)} href="{SITE_BASE}/results">Results Hub &#8599;</a>
      <a{cls("tools", True)} href="{SITE_BASE}/tools">Calculators &#8599;</a>
    </div>
  </nav>

  <div class="mm-ticker-bar" id="mm-live-strip" style="display:none;"><div class="mm-ticker-in" id="mm-live-indices"></div></div>
</div>
{CHROME_HDR_END}"""


UNIFIED_FOOTER_HTML = f"""{CHROME_FTR_START}
<footer class="mm-ed-footer">
  <div class="mm-ftr-title">Market <span>Munafa</span></div>
  <p>&copy; 2026 Market Munafa &bull; Independent Indian Equity News &amp; Financial Data</p>
  <div class="mm-ftr-links">
    <a href="{SITE_BASE}/orders">Order Tracker</a>
    <a href="{SITE_BASE}/results">Results Hub</a>
    <a href="{SITE_BASE}/tools">Calculators</a>
    <a href="{SITE_BASE}/about">About Us</a>
    <a href="{SITE_BASE}/contact">Contact</a>
    <a href="{SITE_BASE}/privacy">Privacy Policy</a>
    <a href="{SITE_BASE}/disclaimer">Disclaimer</a>
  </div>
</footer>
<script id="mm-unified-chrome-js">
  (function () {{
    var dr = document.getElementById("mm-side-drawer"), bd = document.getElementById("mm-drawer-bd");
    var openBtn = document.getElementById("mm-menu-open"), closeBtn = document.getElementById("mm-drawer-close");
    function closeDr() {{ if (dr) dr.classList.remove("open"); if (bd) bd.classList.remove("open"); }}
    if (openBtn) openBtn.addEventListener("click", function () {{ if (dr) dr.classList.add("open"); if (bd) bd.classList.add("open"); }});
    if (closeBtn) closeBtn.addEventListener("click", closeDr);
    if (bd) bd.addEventListener("click", closeDr);
    var darkBtn = document.getElementById("mm-dark-btn");
    if (localStorage.getItem("mm_dark") === "1") {{ document.body.classList.add("dark-mode"); if (darkBtn) darkBtn.innerHTML = "&#9728;"; }}
    if (darkBtn) darkBtn.addEventListener("click", function () {{
      document.body.classList.toggle("dark-mode");
      var isDark = document.body.classList.contains("dark-mode");
      localStorage.setItem("mm_dark", isDark ? "1" : "0");
      darkBtn.innerHTML = isDark ? "&#9728;" : "&#9790;";
    }});
    try {{
      var istNow = new Date(new Date().toLocaleString("en-US", {{ timeZone: "Asia/Kolkata" }}));
      var day = istNow.getDay(), mins = istNow.getHours() * 60 + istNow.getMinutes();
      var isOpen = (day >= 1 && day <= 5) && (mins >= 555 && mins <= 930);
      var dot = document.getElementById("mm-mkt-dot"), st = document.getElementById("mm-mkt-status");
      if (dot) dot.classList.toggle("open", isOpen);
      if (st) st.textContent = isOpen ? "Markets Live" : "Markets Desk";
    }} catch (_) {{}}
    function esc(s) {{ return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }}
    fetch("{TICKER_WORKER_URL}").then(function (r) {{ return r.ok ? r.json() : null; }}).then(function (data) {{
      if (!data || !Array.isArray(data.indices) || !data.indices.length) return;
      var box = document.getElementById("mm-live-indices"), strip = document.getElementById("mm-live-strip");
      if (!box || !strip) return;
      box.innerHTML = data.indices.map(function (idx) {{
        var cls = idx.isUp ? "mm-idx-up" : "mm-idx-dn", arrow = idx.isUp ? "&#9650;" : "&#9660;";
        return '<span class="mm-idx-item"><span class="mm-idx-name">' + esc(idx.name) + '</span><span class="mm-idx-val">' + esc(idx.priceStr) + '</span><span class="' + cls + '">' + arrow + ' ' + esc(idx.pctStr) + '</span></span>';
      }}).join("");
      strip.style.display = "block";
    }}).catch(function () {{}});
  }})();
</script>
{CHROME_FTR_END}"""


def upgrade_static_or_tool_page(filepath, active_key=""):
    if not os.path.exists(filepath):
        return False
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()

    orig = text
    # 1. Inject or update unified chrome CSS before </head>
    if CHROME_CSS_START in text and CHROME_CSS_END in text:
        text = re.sub(
            re.escape(CHROME_CSS_START) + r".*?" + re.escape(CHROME_CSS_END),
            lambda _: UNIFIED_CHROME_CSS,
            text,
            count=1,
            flags=re.S,
        )
    elif "</head>" in text:
        text = text.replace("</head>", f"{UNIFIED_CHROME_CSS}\n</head>", 1)

    # 2. Replace old <header>...</header> (or existing unified header block)
    new_hdr = build_unified_header_html(active_key)
    if CHROME_HDR_START in text and CHROME_HDR_END in text:
        text = re.sub(
            re.escape(CHROME_HDR_START) + r".*?" + re.escape(CHROME_HDR_END),
            lambda _: new_hdr,
            text,
            count=1,
            flags=re.S,
        )
    elif re.search(r"<header\b[^>]*>.*?</header>", text, flags=re.I | re.S):
        text = re.sub(r"<header\b[^>]*>.*?</header>", lambda _: new_hdr, text, count=1, flags=re.I | re.S)
    elif re.search(r"<body\b[^>]*>", text, flags=re.I):
        text = re.sub(r"(<body\b[^>]*>)", lambda m: f"{m.group(1)}\n{new_hdr}", text, count=1, flags=re.I)

    # 3. Replace old <footer>...</footer> (or existing unified footer block)
    if CHROME_FTR_START in text and CHROME_FTR_END in text:
        text = re.sub(
            re.escape(CHROME_FTR_START) + r".*?" + re.escape(CHROME_FTR_END),
            lambda _: UNIFIED_FOOTER_HTML,
            text,
            count=1,
            flags=re.S,
        )
    elif re.search(r"<footer\b[^>]*>.*?</footer>", text, flags=re.I | re.S):
        # Replace the LAST footer tag
        matches = list(re.finditer(r"<footer\b[^>]*>.*?</footer>", text, flags=re.I | re.S))
        last_m = matches[-1]
        text = text[:last_m.start()] + UNIFIED_FOOTER_HTML + text[last_m.end():]
    elif "</body>" in text:
        text = text.replace("</body>", f"{UNIFIED_FOOTER_HTML}\n</body>", 1)

    if text != orig:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)
        return True
    return False


def fix_homepage_index_html(filepath="index.html"):
    if not os.path.exists(filepath):
        return False
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    orig = text

    # 1. Remove redundant Scorecard links (/tools#score)
    text = re.sub(r'\s*<li[^>]*>\s*<a[^>]*href="[^"]*tools#score"[^>]*>.*?</a>\s*</li>', "", text, flags=re.I | re.S)
    text = re.sub(r'\s*<a[^>]*href="[^"]*tools#score"[^>]*>.*?</a>', "", text, flags=re.I | re.S)

    # 2. Switch "Order Wins" button/link from MARKET NEWS -> ORDER WINS
    text = re.sub(
        r'(<button\b[^>]*data-cat=["\'])MARKET NEWS(["\'][^>]*>\s*Order Wins\s*</button>)',
        r'\1ORDER WINS\2',
        text,
        flags=re.I,
    )
    text = re.sub(
        r'(<a\b[^>]*href=["\'][^"\']*\?cat=)MARKET(?:%20|\s)NEWS(["\'][^>]*>[^<]*Order Wins[^<]*</a>)',
        r'\1ORDER%20WINS\2',
        text,
        flags=re.I,
    )
    text = re.sub(
        r'setCategory\(\s*["\']MARKET NEWS["\']\s*\)([^>]*>\s*Order Wins)',
        r"setCategory('ORDER WINS')\1",
        text,
        flags=re.I,
    )
    # Also update drawer link text if it says "Order Wins & Market News"
    text = text.replace("Order Wins &amp; Market News", "Order Wins")

    # 3. Ensure Gold & Silver tab exists in section strip if IPO button/link exists
    if 'data-cat="GOLD"' not in text and "data-cat='GOLD'" not in text:
        text = re.sub(
            r'(<button\b[^>]*data-cat=["\']IPO["\'][^>]*>.*?</button>)',
            r'\1\n      <button type="button" data-cat="GOLD">Gold &amp; Silver</button>',
            text,
            count=1,
            flags=re.I | re.S,
        )

    # 4. Add "Bank / Credit Cards" option to index.html section strip (button or anchor) & side drawer
    if 'BANK CREDIT CARDS' not in text and 'BANK%20CREDIT%20CARDS' not in text:
        # 4a. Top section strip <button data-cat="GOLD"> or <button data-cat="IPO">
        if re.search(r'<button\b[^>]*data-cat=["\']GOLD["\'][^>]*>.*?</button>', text, flags=re.I | re.S):
            text = re.sub(
                r'(<button\b[^>]*data-cat=["\']GOLD["\'][^>]*>.*?</button>)',
                r'\1\n      <button type="button" data-cat="BANK CREDIT CARDS">Bank / Credit Cards</button>',
                text,
                count=1,
                flags=re.I | re.S,
            )
        elif re.search(r'<button\b[^>]*data-cat=["\']IPO["\'][^>]*>.*?</button>', text, flags=re.I | re.S):
            text = re.sub(
                r'(<button\b[^>]*data-cat=["\']IPO["\'][^>]*>.*?</button>)',
                r'\1\n      <button type="button" data-cat="BANK CREDIT CARDS">Bank / Credit Cards</button>',
                text,
                count=1,
                flags=re.I | re.S,
            )
        elif re.search(r'<a\b[^>]*href=["\'][^"\']*\?cat=GOLD["\'][^>]*>.*?</a>', text, flags=re.I | re.S):
            text = re.sub(
                r'(<a\b[^>]*href=["\'][^"\']*\?cat=GOLD["\'][^>]*>.*?</a>)',
                lambda m: m.group(1) + f'\n      <a href="{SITE_BASE}/?cat=BANK%20CREDIT%20CARDS">Bank / Credit Cards</a>',
                text,
                count=1,
                flags=re.I | re.S,
            )

        # 4b. Side drawer link (supports setCategory('GOLD'), setCategory('IPO'), or href="?cat=GOLD" / "?cat=IPO")
        if re.search(r'<li[^>]*>\s*<a[^>]*setCategory\(\s*["\']GOLD["\']\s*\)[^>]*>.*?</a>\s*</li>', text, flags=re.I | re.S):
            text = re.sub(
                r'(<li[^>]*>\s*<a[^>]*setCategory\(\s*["\']GOLD["\']\s*\)[^>]*>.*?</a>\s*</li>)',
                lambda m: m.group(1) + "\n      <li><a href=\"#feed\" onclick=\"setCategory('BANK CREDIT CARDS');return false;\">Bank / Credit Cards</a></li>",
                text,
                count=1,
                flags=re.I | re.S,
            )
        elif re.search(r'<li[^>]*>\s*<a[^>]*setCategory\(\s*["\']IPO["\']\s*\)[^>]*>.*?</a>\s*</li>', text, flags=re.I | re.S):
            text = re.sub(
                r'(<li[^>]*>\s*<a[^>]*setCategory\(\s*["\']IPO["\']\s*\)[^>]*>.*?</a>\s*</li>)',
                lambda m: m.group(1) + "\n      <li><a href=\"#feed\" onclick=\"setCategory('BANK CREDIT CARDS');return false;\">Bank / Credit Cards</a></li>",
                text,
                count=1,
                flags=re.I | re.S,
            )
        elif re.search(r'<li[^>]*>\s*<a[^>]*href=["\'][^"\']*\?cat=(?:GOLD|IPO)["\'][^>]*>.*?</a>\s*</li>', text, flags=re.I | re.S):
            text = re.sub(
                r'(<li[^>]*>\s*<a[^>]*href=["\'][^"\']*\?cat=(?:GOLD|IPO)["\'][^>]*>.*?</a>\s*</li>)',
                lambda m: m.group(1) + f'\n      <li><a href="{SITE_BASE}/?cat=BANK%20CREDIT%20CARDS">Bank / Credit Cards</a></li>',
                text,
                count=1,
                flags=re.I | re.S,
            )

    if text != orig:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)
        return True
    return False

def fix_posts_index_categories():
    """
    Cleans posts/index.json and posts.json so:
      - Gold/Silver/Crude/Macro/IPO/Wrap/FII-DII posts NEVER carry `"MARKET NEWS"` or `"ORDER WINS"`
      - True Corporate Order Win posts carry `"ORDER WINS"` as primary category/label
    """
    banking_card_re = re.compile(
        r"\b(rbi|reserve\s+bank|repo\s+rate|credit\s+card|home\s+loan|mclr|fd\s+rate|"
        r"bank\s+merger|loan\s+waiver|banking\s+updates?|hdfc\s+bank|icici\s+bank|sbi\b|"
        r"bank\s+of\s+baroda|pnb\b|union\s+bank|indian\s+bank|idfc\s+first|central\s+bank|"
        r"axis\s+bank|kotak\s+mahindra\s+bank|gujarat\s+gramin\s+bank)\b",
        flags=re.I,
    )
    non_order_re = re.compile(
        r"\b(gold|silver|crude|bullion|usd/inr|pre-market|gift nifty|closing bell|"
        r"fii|dii|bulk deal|block deal|dividend|bonus|stock split|buyback|ipo|allotment|subscription|q[1-4]\s*fy\d{2}|quarterly results?)\b",
        flags=re.I,
    )
    order_win_re = re.compile(
        r"\b(wins?\b|bags?\b|bagged|secures?\b|secured|order\s+worth|contract\s+worth|work\s+order|"
        r"purchase\s+order|loa\b|l1\s+bidder|hospital\s+contract|epc\s+order|new\s+order|order\s+win)\b",
        flags=re.I,
    )

    updated_files = []
    for path in ("posts/index.json", "posts.json"):
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            items = json.load(f)
        if not isinstance(items, list):
            continue

        changed = False
        for p in items:
            if not isinstance(p, dict):
                continue
            blob = f"{p.get('title', '')} {p.get('slug', '')}"
            labels = [str(x).strip() for x in (p.get("labels") or []) if str(x).strip()]
            cat = str(p.get("category") or (labels[0] if labels else "")).strip()

            if banking_card_re.search(blob) and not order_win_re.search(blob):
                new_labels = ["BANK CREDIT CARDS"] + [
                    l for l in labels if l.upper() not in ("BANK CREDIT CARDS", "MARKET NEWS", "ORDER WINS")
                ]
                if new_labels != labels or cat.upper() != "BANK CREDIT CARDS":
                    p["labels"] = new_labels[:4]
                    p["category"] = "BANK CREDIT CARDS"
                    changed = True
            elif non_order_re.search(blob):
                new_labels = [l for l in labels if l.upper() not in ("MARKET NEWS", "ORDER WINS")]
                if not new_labels:
                    low = blob.lower()
                    if any(w in low for w in ("gold", "silver", "crude", "bullion")):
                        new_labels = ["GOLD", "SILVER"]
                    elif any(w in low for w in ("ipo", "allotment", "subscription")):
                        new_labels = ["IPO"]
                    elif any(w in low for w in ("q1", "q2", "q3", "q4", "quarterly result")):
                        new_labels = ["STOCKS RESULT"]
                    elif any(w in low for w in ("gift nifty", "pre-market", "intraday", "nifty")):
                        new_labels = ["INTRADAY"]
                    else:
                        new_labels = ["MARKET PULSE"]
                if new_labels != labels or cat.upper() in ("MARKET NEWS", "ORDER WINS"):
                    p["labels"] = new_labels
                    p["category"] = new_labels[0]
                    changed = True
            elif order_win_re.search(blob):
                new_labels = ["ORDER WINS"] + [l for l in labels if l.upper() != "ORDER WINS"]
                if new_labels != labels or cat.upper() != "ORDER WINS":
                    p["labels"] = new_labels[:4]
                    p["category"] = "ORDER WINS"
                    changed = True

        if changed:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
            updated_files.append(path)
    return updated_files



POST_POLISH_START = "<!-- MM_POST_POLISH_V1_START -->"
POST_POLISH_END = "<!-- MM_POST_POLISH_V1_END -->"

POST_POLISH_CSS = f"""{POST_POLISH_START}
  <style id="mm-post-polish-style">
    /* 1. Clean Newspaper Tables (Bordered, Dark Header, Zebra Striping, Mobile Scroll) */
    .content .mm-table-wrap, article .mm-table-wrap {{
      width: 100% !important; overflow-x: auto !important; -webkit-overflow-scrolling: touch;
      margin: 18px 0 22px 0 !important; border: 1px solid #cbd5e1 !important;
      border-radius: 8px !important; background: var(--paper, #ffffff);
    }}
    .content table, article table {{
      width: 100% !important; min-width: 460px; border-collapse: collapse !important;
      font-size: 14px !important; margin: 0 !important; line-height: 1.5 !important;
    }}
    .content th, article th {{
      background: #111827 !important; color: #ffffff !important;
      padding: 10px 12px !important; border: 1px solid #334155 !important;
      text-align: left !important; font-weight: 700 !important;
    }}
    .content td, article td {{
      padding: 10px 12px !important; border: 1px solid #e2e8f0 !important;
      color: var(--ink, #111827); vertical-align: top;
    }}
    .content tbody tr:nth-child(even) td, article tbody tr:nth-child(even) td {{
      background: var(--paper-alt, #f8fafc) !important;
    }}
    body.dark-mode .content td, body.dark-mode article td {{
      border-color: #253041 !important; color: #e5e7eb !important;
    }}
    /* 2. Fix Clipped Numbered & Bullet Lists (1., 2., 3., 4.) on Mobile */
    .content ol, .content ul, article ol, article ul {{
      margin: 0 0 18px 0 !important;
      padding-left: 28px !important;
      list-style-position: outside !important;
    }}
    .content li, article li {{
      margin-bottom: 8px !important;
      padding-left: 2px !important;
    }}
    /* 3. Uniform Editorial Red (#b91c1c) Vertical Accent Bars */
    .content h2, article h2 {{
      border-left-color: #b91c1c !important;
    }}
  </style>
{POST_POLISH_END}"""


def _wrap_bare_tables(html_text):
    # Temporarily protect already-wrapped tables
    protected = []
    def _save(m):
        idx = len(protected)
        protected.append(m.group(0))
        return f"__MM_TBL_PROTECTED_{idx}__"
    tmp = re.sub(
        r'<div\b[^>]*class=["\'][^"\']*mm-table-wrap[^"\']*["\'][^>]*>\s*<table\b.*?</table>\s*</div>',
        _save,
        html_text,
        flags=re.I | re.S,
    )
    tmp = re.sub(
        r'(<table\b.*?</table>)',
        r'<div class="mm-table-wrap">\1</div>',
        tmp,
        flags=re.I | re.S,
    )
    for idx, blk in enumerate(protected):
        tmp = tmp.replace(f"__MM_TBL_PROTECTED_{idx}__", blk)
    return tmp


def clean_existing_post_pages():
    patterns = [
        "posts/**/*.html",
        "gu/posts/**/*.html",
        "hi/posts/**/*.html",
        "ta/posts/**/*.html",
        "te/posts/**/*.html",
    ]
    count = 0
    for pat in patterns:
        for fp in glob.glob(pat, recursive=True):
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            orig = text

            # 1. Remove redundant Scorecard links (/tools#score)
            text = re.sub(r'\s*<li[^>]*>\s*<a[^>]*href="[^"]*tools#score"[^>]*>.*?</a>\s*</li>', "", text, flags=re.I | re.S)
            text = re.sub(r'\s*<a[^>]*href="[^"]*tools#score"[^>]*>.*?</a>', "", text, flags=re.I | re.S)

            # 2. Point Order Wins nav links to /?cat=ORDER%20WINS & add Gold & Silver
            text = text.replace(f'{SITE_BASE}/?cat=MARKET%20NEWS">Order Wins</a>', f'{SITE_BASE}/?cat=ORDER%20WINS">Order Wins</a>')
            text = text.replace(f'{SITE_BASE}/?cat=MARKET%20NEWS">Order Wins &amp; Market News</a>', f'{SITE_BASE}/?cat=ORDER%20WINS">Order Wins</a>')
            if f'{SITE_BASE}/?cat=IPO">IPO</a>' in text and f'{SITE_BASE}/?cat=GOLD">Gold' not in text:
                text = text.replace(
                    f'{SITE_BASE}/?cat=IPO">IPO</a>',
                    f'{SITE_BASE}/?cat=IPO">IPO</a>\n      <a href="{SITE_BASE}/?cat=GOLD">Gold &amp; Silver</a>',
                )
            if 'cat=BANK%20CREDIT%20CARDS' not in text:
                text = text.replace(
                    f'<a href="{SITE_BASE}/?cat=GOLD">Gold &amp; Silver</a>',
                    f'<a href="{SITE_BASE}/?cat=GOLD">Gold &amp; Silver</a>\n      <a href="{SITE_BASE}/?cat=BANK%20CREDIT%20CARDS">Bank / Credit Cards</a>',
                )
                text = text.replace(
                    f'<li><a href="{SITE_BASE}/?cat=GOLD">Gold &amp; Silver</a>\n      <a href="{SITE_BASE}/?cat=BANK%20CREDIT%20CARDS">Bank / Credit Cards</a></li>',
                    f'<li><a href="{SITE_BASE}/?cat=GOLD">Gold &amp; Silver</a></li>\n      <li><a href="{SITE_BASE}/?cat=BANK%20CREDIT%20CARDS">Bank / Credit Cards</a></li>',
                )

            # 3. Unify ALL green/teal vertical accent bars (border-left) to Editorial Red (#b91c1c)
            text = re.sub(
                r'border-left\s*:\s*4px\s+solid\s+(?:#047857|#0f766e|#15803d|#059669|var\(--accent-green[^)]*\))',
                'border-left:4px solid #b91c1c',
                text,
                flags=re.I,
            )

            # 4. Wrap any bare <table> in .mm-table-wrap for clean mobile horizontal scrolling
            text = _wrap_bare_tables(text)

            # 5. Inject/update unified post polish CSS (crisp bordered tables + unclipped <ol>/<ul> numbers)
            if POST_POLISH_START in text and POST_POLISH_END in text:
                text = re.sub(
                    re.escape(POST_POLISH_START) + r".*?" + re.escape(POST_POLISH_END),
                    lambda _: POST_POLISH_CSS,
                    text,
                    count=1,
                    flags=re.S,
                )
            elif "</head>" in text:
                text = text.replace("</head>", f"{POST_POLISH_CSS}\n</head>", 1)

            if text != orig:
                with open(fp, "w", encoding="utf-8") as f:
                    f.write(text)
                count += 1
    return count


def main():
    static_targets = [
        ("orders.html", "orders"),
        ("orders/index.html", "orders"),
        ("results.html", "results"),
        ("results/index.html", "results"),
        ("tools.html", "tools"),
        ("tools/index.html", "tools"),
        ("about.html", "about"),
        ("about/index.html", "about"),
        ("contact.html", "contact"),
        ("contact/index.html", "contact"),
        ("privacy.html", "privacy"),
        ("privacy/index.html", "privacy"),
        ("disclaimer.html", "disclaimer"),
        ("disclaimer/index.html", "disclaimer"),
    ]
    upgraded_pages = []
    for path, key in static_targets:
        if upgrade_static_or_tool_page(path, active_key=key):
            upgraded_pages.append(path)

    hp_changed = fix_homepage_index_html("index.html")
    idx_updated = fix_posts_index_categories()
    posts_cleaned = clean_existing_post_pages()

    print(f"✅ Upgraded theme on {len(upgraded_pages)} static/tool pages: {upgraded_pages}")
    print(f"✅ Updated homepage index.html: {hp_changed}")
    print(f"✅ Cleaned categories in JSON indexes: {idx_updated}")
    print(f"✅ Cleaned Scorecard & Order Wins nav links in {posts_cleaned} post pages.")


if __name__ == "__main__":
    main()
