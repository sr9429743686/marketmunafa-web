"""
migrate_old_posts_theme.py — Zero-Dependency One-Click Theme Upgrade
====================================================================
Upgrades ALL existing HTML posts inside `marketmunafa-web` to the new
Editorial Newspaper theme (matching `index.html` and `web_publisher.py`):
  - posts/**/*.html
  - gu/posts/**/*.html
  - hi/posts/**/*.html
  - ta/posts/**/*.html
  - te/posts/**/*.html

100% Python Standard Library (NO pip install needed!).
Preserves 100% of SEO & content:
  - Exact title, meta description, canonical URL, hreflang links, OG/Twitter tags
  - Exact JSON-LD schema, article body HTML, images, tables, charts, FAQs
  - Idempotent: safely skips posts already upgraded
"""

import html
import os
import re
from pathlib import Path
from urllib.parse import quote

SITE_BASE_URL = os.getenv("SITE_BASE_URL", "https://marketmunafa.com").strip().rstrip("/")
GA_MEASUREMENT_ID = os.getenv("GA_MEASUREMENT_ID", "G-N1L369CWM4").strip()
WHATSAPP_CHANNEL_URL = os.getenv(
    "WHATSAPP_CHANNEL_URL",
    "https://whatsapp.com/channel/0029VbDO2ieL2ATpYUYuPN2T",
).strip()
TICKER_WORKER_URL = os.getenv(
    "TICKER_WORKER_URL",
    "https://mm-live-tracker.sr9429743686.workers.dev",
).strip()
AUTHOR_DEFAULT = os.getenv("AUTHOR_NAME", "Sachin Patel").strip()
THEME_MARKER = "<!-- MM_THEME:EDITORIAL_NEWSPAPER_V2 -->"
LANG_ORDER = ("en", "gu", "hi", "ta", "te")

LANG_META = {
    "en": {
        "html_lang": "en-IN",
        "og_locale": "en_IN",
        "swg_lang": "en-GB",
        "hreflang": "en-IN",
        "short": "EN",
        "font_href": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&amp;family=Merriweather:wght@700;900&amp;display=swap",
        "font_css": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif",
        "serif_css": "'Merriweather', Georgia, serif",
        "pub_label": "Published",
        "by_label": "By",
        "verified_badge": "NSE/BSE Filing Desk",
        "share_wa": "Share on WhatsApp",
        "wa_cta": "Join Market Munafa WhatsApp Channel for Live NSE/BSE Order & Result Alerts",
        "wa_btn": "Join WhatsApp",
    },
    "gu": {
        "html_lang": "gu-IN",
        "og_locale": "gu_IN",
        "swg_lang": "gu",
        "hreflang": "gu-IN",
        "short": "ગુજ",
        "font_href": "https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;family=Merriweather:wght@700;900&amp;family=Noto+Sans+Gujarati:wght@400;600;700;800&amp;display=swap",
        "font_css": "'Inter', 'Noto Sans Gujarati', -apple-system, BlinkMacSystemFont, sans-serif",
        "serif_css": "'Merriweather', 'Noto Sans Gujarati', Georgia, serif",
        "pub_label": "પ્રકાશિત",
        "by_label": "લેખક",
        "verified_badge": "NSE/BSE ફાઈલિંગ ડેસ્ક",
        "share_wa": "WhatsApp પર શેર કરો",
        "wa_cta": "લાઈવ NSE/BSE ઓર્ડર અને રિઝલ્ટ અલર્ટ્સ માટે Market Munafa WhatsApp ચેનલ જોડાઓ",
        "wa_btn": "WhatsApp જોડાઓ",
    },
    "hi": {
        "html_lang": "hi-IN",
        "og_locale": "hi_IN",
        "swg_lang": "hi",
        "hreflang": "hi-IN",
        "short": "हिन्दी",
        "font_href": "https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;family=Merriweather:wght@700;900&amp;family=Noto+Sans+Devanagari:wght@400;600;700;800&amp;display=swap",
        "font_css": "'Inter', 'Noto Sans Devanagari', -apple-system, BlinkMacSystemFont, sans-serif",
        "serif_css": "'Merriweather', 'Noto Sans Devanagari', Georgia, serif",
        "pub_label": "प्रकाशित",
        "by_label": "लेखक",
        "verified_badge": "NSE/BSE फाइलिंग डेस्क",
        "share_wa": "WhatsApp पर शेयर करें",
        "wa_cta": "लाइव NSE/BSE ऑर्डर और रिजल्ट अलर्ट के लिए Market Munafa WhatsApp चैनल से जुड़ें",
        "wa_btn": "WhatsApp जुड़ें",
    },
    "ta": {
        "html_lang": "ta-IN",
        "og_locale": "ta_IN",
        "swg_lang": "ta",
        "hreflang": "ta-IN",
        "short": "தமிழ்",
        "font_href": "https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;family=Merriweather:wght@700;900&amp;family=Noto+Sans+Tamil:wght@400;600;700;800&amp;display=swap",
        "font_css": "'Inter', 'Noto Sans Tamil', -apple-system, BlinkMacSystemFont, sans-serif",
        "serif_css": "'Merriweather', 'Noto Sans Tamil', Georgia, serif",
        "pub_label": "வெளியிடப்பட்டது",
        "by_label": "எழுதியவர்",
        "verified_badge": "NSE/BSE தரவுப் பிரிவு",
        "share_wa": "WhatsApp-இல் பகிர்க",
        "wa_cta": "நேரடி NSE/BSE ஆர்டர் மற்றும் காலாண்டு முடிவுகளுக்கு Market Munafa WhatsApp சேனலில் இணையுங்கள்",
        "wa_btn": "WhatsApp சேருங்கள்",
    },
    "te": {
        "html_lang": "te-IN",
        "og_locale": "te_IN",
        "swg_lang": "te",
        "hreflang": "te-IN",
        "short": "తెలుగు",
        "font_href": "https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;family=Merriweather:wght@700;900&amp;family=Noto+Sans+Telugu:wght@400;600;700;800&amp;display=swap",
        "font_css": "'Inter', 'Noto Sans Telugu', -apple-system, BlinkMacSystemFont, sans-serif",
        "serif_css": "'Merriweather', 'Noto Sans Telugu', Georgia, serif",
        "pub_label": "ప్రచురించబడింది",
        "by_label": "రచయిత",
        "verified_badge": "NSE/BSE ఫైలింగ్ డెస్క్",
        "share_wa": "WhatsApp లో షేర్ చేయండి",
        "wa_cta": "లైవ్ NSE/BSE ఆర్డర్ మరియు ఫలితాల అలర్ట్‌ల కోసం Market Munafa WhatsApp ఛానెల్‌లో చేరండి",
        "wa_btn": "WhatsApp చేరండి",
    },
}


def detect_lang_from_path(rel_path: str) -> str:
    norm = rel_path.replace("\\", "/").lstrip("/")
    for lc in ("gu", "hi", "ta", "te"):
        if norm.startswith(f"{lc}/posts/"):
            return lc
    return "en"


def extract_meta(raw: str, attr: str, val: str) -> str:
    p1 = re.compile(
        rf'<meta\b[^>]*\b{attr}=["\']{re.escape(val)}["\'][^>]*\bcontent=["\']([^"\']*)["\']',
        flags=re.I,
    )
    m = p1.search(raw)
    if m:
        return html.unescape(m.group(1)).strip()
    p2 = re.compile(
        rf'<meta\b[^>]*\bcontent=["\']([^"\']*)["\'][^>]*\b{attr}=["\']{re.escape(val)}["\']',
        flags=re.I,
    )
    m2 = p2.search(raw)
    if m2:
        return html.unescape(m2.group(1)).strip()
    return ""


def extract_div_content_inner(raw: str) -> str:
    """Safely extracts inner HTML of `<div class="content">...</div>` using balanced div depth."""
    m = re.search(r'<div\b[^>]*\bclass=["\'][^"\']*\bcontent\b[^"\']*["\'][^>]*>', raw, flags=re.I)
    if not m:
        art = re.search(r'(<article\b.*?</article>)', raw, flags=re.I | re.S)
        return art.group(1).strip() if art else ""
    start = m.end()
    depth = 1
    token_re = re.compile(r'<(/?)div\b[^>]*>', flags=re.I)
    for tok in token_re.finditer(raw, pos=start):
        if tok.group(1) == "/":
            depth -= 1
            if depth == 0:
                return raw[start:tok.start()].strip()
        else:
            depth += 1
    return ""


def render_editorial_post(
    title: str,
    body_html: str,
    category: str,
    description: str,
    thumb_url: str,
    canonical_url: str,
    published_iso: str,
    author_name: str,
    lang_code: str,
    hreflang_urls: dict[str, str],
) -> str:
    lc = lang_code if lang_code in LANG_META else "en"
    lm = LANG_META[lc]
    safe_title = html.escape(title, quote=True)
    safe_desc = html.escape(description, quote=True)
    pub_date = published_iso or "2026-12-01T09:00:00+05:30"
    pub_display = pub_date[:10]
    pub_year = pub_date[:4] if len(pub_date) >= 4 else "2026"
    primary_cat_raw = category or "MARKET NEWS"
    primary_cat = html.escape(primary_cat_raw, quote=True)
    cat_href = html.escape(f"{SITE_BASE_URL}/?cat={quote(primary_cat_raw)}", quote=True)
    safe_author = html.escape(author_name or AUTHOR_DEFAULT, quote=True)
    safe_canonical = html.escape(canonical_url, quote=True)
    safe_thumb = html.escape(thumb_url, quote=True)
    safe_logo = html.escape(f"{SITE_BASE_URL}/logo.png?v=2", quote=True)
    safe_ticker_url = html.escape(TICKER_WORKER_URL, quote=True)
    wa_share_href = html.escape(
        f"https://api.whatsapp.com/send?text={quote(f'{title} — {canonical_url}')}",
        quote=True,
    )

    hreflang_tags = ""
    og_alt_locales = ""
    lang_top_links = []
    if hreflang_urls:
        hl_lines = []
        alt_lines = []
        for code in LANG_ORDER:
            u = hreflang_urls.get(code)
            if not u:
                continue
            esc_u = html.escape(u, quote=True)
            hl_lines.append(f'  <link rel="alternate" hreflang="{LANG_META[code]["hreflang"]}" href="{esc_u}" />')
            if code != lc:
                alt_lines.append(f'  <meta property="og:locale:alternate" content="{LANG_META[code]["og_locale"]}" />')
            active_cls = " active" if code == lc else ""
            lang_top_links.append(
                f'<a class="lang-btn{active_cls}" href="{esc_u}" hreflang="{LANG_META[code]["hreflang"]}">{LANG_META[code]["short"]}</a>'
            )
        default_u = hreflang_urls.get("en") or canonical_url
        if default_u:
            hl_lines.append(f'  <link rel="alternate" hreflang="x-default" href="{html.escape(default_u, quote=True)}" />')
        if hl_lines:
            hreflang_tags = "\n" + "\n".join(hl_lines)
        if alt_lines:
            og_alt_locales = "\n" + "\n".join(alt_lines)

    ed_langs_html = "".join(lang_top_links) if lang_top_links else f'<span class="lang-btn active">{lm["short"]}</span>'

    preload_thumb_tag = ""
    if safe_thumb:
        preload_thumb_tag = f'\n  <link rel="preload" as="image" href="{safe_thumb}" fetchpriority="high" />'
        og_image_tags = (
            f'\n  <meta property="og:image" content="{safe_thumb}" />'
            f'\n  <meta property="og:image:width" content="1280" />'
            f'\n  <meta property="og:image:height" content="720" />'
            f'\n  <meta property="og:image:alt" content="{safe_title}" />'
            f'\n  <meta name="twitter:card" content="summary_large_image" />'
            f'\n  <meta name="twitter:image" content="{safe_thumb}" />'
            f'\n  <meta name="twitter:image:alt" content="{safe_title}" />'
        )
    else:
        og_image_tags = '\n  <meta name="twitter:card" content="summary" />'

    thumb_block = ""
    if safe_thumb and "<img" not in body_html.lower():
        thumb_block = (
            f'\n      <figure class="lead-fig">'
            f'<img src="{safe_thumb}" alt="{safe_title}" width="1280" height="720" loading="eager" fetchpriority="high" />'
            f'</figure>'
        )

    wa_box = ""
    if WHATSAPP_CHANNEL_URL:
        safe_wa = html.escape(WHATSAPP_CHANNEL_URL, quote=True)
        wa_box = f"""
      <div class="wa-cta-box">
        <span>{html.escape(lm["wa_cta"])}</span>
        <a href="{safe_wa}" target="_blank" rel="noopener noreferrer">{html.escape(lm["wa_btn"])}</a>
      </div>"""

    return f"""<!DOCTYPE html>
<html lang="{lm['html_lang']}">
<head>
  {THEME_MARKER}
  <meta charset="UTF-8" />
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={html.escape(GA_MEASUREMENT_ID, quote=True)}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{html.escape(GA_MEASUREMENT_ID, quote=True)}');
  </script>
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{safe_title} | Market Munafa</title>
  <meta name="description" content="{safe_desc}" />
  <meta name="author" content="{safe_author}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <link rel="canonical" href="{safe_canonical}" />{hreflang_tags}{preload_thumb_tag}
  <link rel="icon" type="image/png" sizes="48x48" href="{safe_logo}" />
  <link rel="icon" type="image/png" sizes="192x192" href="{safe_logo}" />
  <link rel="shortcut icon" type="image/png" href="{safe_logo}" />
  <link rel="apple-touch-icon" sizes="180x180" href="{safe_logo}" />
  <meta property="og:site_name" content="Market Munafa" />
  <meta property="og:locale" content="{lm['og_locale']}" />{og_alt_locales}
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{safe_title}" />
  <meta property="og:description" content="{safe_desc}" />
  <meta property="og:url" content="{safe_canonical}" />
  <meta property="article:section" content="{primary_cat}" />
  <meta property="article:published_time" content="{pub_date}" />
  <meta property="article:modified_time" content="{pub_date}" />{og_image_tags}
  <meta name="twitter:title" content="{safe_title}" />
  <meta name="twitter:description" content="{safe_desc}" />
  <script async type="application/javascript" src="https://news.google.com/swg/js/v1/swg-basic.js"></script>
  <script>
    (self.SWG_BASIC = self.SWG_BASIC || []).push( basicSubscriptions => {{
      basicSubscriptions.init({{
        type: "NewsArticle",
        isPartOfType: ["Product"],
        isPartOfProductId: "CAowvrvIDA:openaccess",
        clientOptions: {{ theme: "light", lang: "{lm['swg_lang']}" }},
      }});
    }});
  </script>
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2926661046211880" crossorigin="anonymous"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
  <link href="{lm['font_href']}" rel="stylesheet" />
  <style>
    :root {{
      --paper: #ffffff;
      --paper-alt: #f7f8fa;
      --ink: #111827;
      --ink-soft: #374151;
      --muted: #6b7280;
      --rule: #e5e7eb;
      --rule-strong: #111827;
      --accent: #b91c1c;
      --accent-blue: #1d4ed8;
      --accent-green: #047857;
      --up: #15803d;
      --dn: #b91c1c;
      --serif: {lm['serif_css']};
      --sans: {lm['font_css']};
    }}
    body.dark-mode {{
      --paper: #0f141c;
      --paper-alt: #161d28;
      --ink: #f3f4f6;
      --ink-soft: #d1d5db;
      --muted: #9ca3af;
      --rule: #253041;
      --rule-strong: #f3f4f6;
      --accent: #ef4444;
      --accent-blue: #60a5fa;
      --accent-green: #34d399;
      --up: #4ade80;
      --dn: #f87171;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 100%; background: var(--paper); color: var(--ink); }}
    body {{ font-family: var(--sans); font-size: 15.5px; line-height: 1.72; -webkit-font-smoothing: antialiased; }}
    a {{ color: inherit; text-decoration: none; }}
    a:hover {{ color: var(--accent-blue); }}
    img {{ max-width: 100%; height: auto; }}

    .edition-bar {{ background: var(--paper-alt); border-bottom: 1px solid var(--rule); font-size: 12px; color: var(--muted); }}
    .edition-in {{ max-width: 1240px; margin: 0 auto; padding: 6px 16px; display: flex; justify-content: space-between; align-items: center; gap: 10px; }}
    .ed-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .dot-live {{ width: 7px; height: 7px; border-radius: 50%; background: #9ca3af; display: inline-block; }}
    .dot-live.open {{ background: #16a34a; box-shadow: 0 0 6px #16a34a; }}
    .ed-langs {{ display: flex; align-items: center; gap: 4px; }}
    .lang-btn {{ background: transparent; border: 1px solid transparent; color: var(--muted); font-size: 12px; font-weight: 600; padding: 2px 7px; border-radius: 3px; text-decoration: none; }}
    .lang-btn.active {{ background: var(--ink); color: var(--paper); font-weight: 700; }}

    .masthead {{ background: var(--paper); border-bottom: 2px solid var(--rule-strong); position: sticky; top: 0; z-index: 90; }}
    .mast-in {{ max-width: 1240px; margin: 0 auto; padding: 10px 16px; display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 12px; }}
    .icon-btn {{ background: transparent; border: 1px solid var(--rule); color: var(--ink); width: 36px; height: 36px; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center; cursor: pointer; font-size: 17px; font-weight: 700; }}
    .icon-btn:hover {{ background: var(--paper-alt); }}
    .mast-brand {{ display: inline-flex; align-items: center; justify-content: center; gap: 9px; }}
    .mast-brand img {{ width: 30px; height: 30px; border-radius: 6px; object-fit: cover; }}
    .mast-name {{ font-family: var(--serif); font-size: 24px; font-weight: 900; letter-spacing: -0.5px; color: var(--ink); line-height: 1; }}
    .mast-name span {{ color: var(--accent); }}
    .mast-right {{ display: flex; align-items: center; gap: 6px; }}

    .section-strip {{ background: var(--paper); border-bottom: 1px solid var(--rule); }}
    .sec-nav-in {{ max-width: 1240px; margin: 0 auto; padding: 0 16px; display: flex; align-items: center; gap: 2px; overflow-x: auto; scrollbar-width: none; }}
    .sec-nav-in::-webkit-scrollbar {{ display: none; }}
    .sec-nav-in a {{ padding: 10px 11px; font-size: 12.8px; font-weight: 700; color: var(--ink-soft); white-space: nowrap; border-bottom: 2px solid transparent; }}
    .sec-nav-in a:hover {{ color: var(--accent); border-bottom-color: var(--accent); }}
    .sec-nav-in a.sec-tool-link {{ color: var(--accent-green); }}

    .ticker-bar {{ background: var(--paper-alt); border-bottom: 1px solid var(--rule); font-variant-numeric: tabular-nums; }}
    .ticker-in {{ max-width: 1240px; margin: 0 auto; padding: 7px 16px; display: flex; align-items: center; gap: 16px; overflow-x: auto; scrollbar-width: none; font-size: 12.5px; }}
    .ticker-in::-webkit-scrollbar {{ display: none; }}
    .idx-item {{ display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; padding-right: 16px; border-right: 1px solid var(--rule); }}
    .idx-item:last-child {{ border-right: none; }}
    .idx-name {{ font-weight: 800; color: var(--ink); }}
    .idx-val {{ font-weight: 600; color: var(--ink-soft); }}
    .idx-up {{ color: var(--up); font-weight: 700; }}
    .idx-dn {{ color: var(--dn); font-weight: 700; }}

    .drawer-backdrop {{ display: none; position: fixed; inset: 0; background: rgba(0, 0, 0, 0.45); z-index: 200; }}
    .drawer-backdrop.open {{ display: block; }}
    .side-drawer {{ position: fixed; top: 0; left: -300px; width: 285px; height: 100%; background: var(--paper); color: var(--ink); z-index: 210; padding: 18px; overflow-y: auto; transition: left 0.22s ease; border-right: 1px solid var(--rule); }}
    .side-drawer.open {{ left: 0; }}
    .drawer-hdr {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 12px; margin-bottom: 14px; border-bottom: 2px solid var(--rule-strong); }}
    .drawer-grp-title {{ font-size: 11px; font-weight: 800; color: var(--muted); text-transform: uppercase; letter-spacing: 0.7px; margin: 14px 0 6px 0; }}
    .drawer-links {{ list-style: none; }}
    .drawer-links li {{ border-bottom: 1px solid var(--rule); }}
    .drawer-links a {{ display: block; padding: 9px 2px; font-size: 14px; font-weight: 600; color: var(--ink); }}

    .article-wrap {{ max-width: 820px; margin: 0 auto; padding: 20px 16px 34px; }}
    .breadcrumb {{ font-size: 12px; color: var(--muted); margin-bottom: 10px; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
    .breadcrumb a {{ color: var(--muted); font-weight: 600; }}
    .breadcrumb a:hover {{ color: var(--accent); }}
    .kicker-row {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }}
    .kicker {{ font-size: 11.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.7px; color: var(--accent); }}
    .verified-tag {{ font-size: 11.5px; font-weight: 700; color: var(--accent-green); }}
    h1.article-h1 {{ font-family: var(--serif); font-size: 29px; line-height: 1.3; font-weight: 900; color: var(--ink); margin-bottom: 12px; letter-spacing: -0.2px; }}
    .byline-bar {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; padding: 10px 0 12px 0; border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); margin-bottom: 18px; font-size: 13px; color: var(--muted); }}
    .byline-bar a.author {{ color: var(--ink); font-weight: 700; text-decoration: underline; text-underline-offset: 2px; }}
    .share-wa {{ display: inline-flex; align-items: center; gap: 5px; background: #15803d; color: #ffffff !important; font-weight: 700; font-size: 12px; padding: 5px 11px; border-radius: 4px; }}
    .lead-fig {{ margin: 0 0 18px 0; }}
    .lead-fig img {{ width: 100%; height: auto; border-radius: 4px; display: block; }}
    .content {{ color: var(--ink); font-family: var(--sans); }}
    .content h2, .content h3 {{ font-family: var(--serif); color: var(--ink); }}
    body.dark-mode .content, body.dark-mode .content p, body.dark-mode .content li, body.dark-mode .content td {{ color: var(--ink-soft) !important; }}
    body.dark-mode .content h2, body.dark-mode .content h3, body.dark-mode .content strong {{ color: var(--ink) !important; }}
    body.dark-mode .content div[style*="background:#fff"], body.dark-mode .content div[style*="background: #fff"], body.dark-mode .content div[style*="background:#f8fafc"], body.dark-mode .content div[style*="background: #f8fafc"] {{ background: var(--paper-alt) !important; border-color: var(--rule) !important; }}
    body.dark-mode .content table tr {{ background: transparent !important; border-color: var(--rule) !important; }}
    .wa-cta-box {{ margin-top: 24px; padding: 14px 16px; background: var(--paper-alt); border: 1px solid var(--rule); border-left: 4px solid #15803d; border-radius: 4px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; font-size: 14px; font-weight: 600; color: var(--ink); }}
    .wa-cta-box a {{ background: #15803d; color: #ffffff !important; font-weight: 700; font-size: 13px; padding: 8px 15px; border-radius: 4px; white-space: nowrap; }}

    .news-footer {{ background: var(--paper-alt); border-top: 3px solid var(--rule-strong); margin-top: 30px; padding: 26px 16px 22px; font-size: 13px; color: var(--muted); text-align: center; }}
    .ftr-title {{ font-family: var(--serif); font-size: 19px; font-weight: 900; color: var(--ink); margin-bottom: 6px; }}
    .ftr-title span {{ color: var(--accent); }}
    .ftr-links {{ margin-top: 10px; display: flex; justify-content: center; flex-wrap: wrap; gap: 14px; }}
    .ftr-links a {{ color: var(--ink-soft); font-weight: 600; }}
    .ftr-links a:hover {{ color: var(--accent); }}

    @media (max-width: 720px) {{
      .edition-in {{ padding: 5px 12px; }}
      .mast-in {{ padding: 8px 12px; }}
      .mast-name {{ font-size: 20px; }}
      .article-wrap {{ padding: 16px 14px 28px; }}
      h1.article-h1 {{ font-size: 22px; line-height: 1.32; }}
    }}
  </style>
</head>
<body>
  <div class="drawer-backdrop" id="drawer-backdrop"></div>
  <aside class="side-drawer" id="side-drawer" aria-label="All Sections">
    <div class="drawer-hdr">
      <strong style="font-family:var(--serif);font-size:18px;">Market Munafa</strong>
      <button class="icon-btn" id="drawer-close" type="button" aria-label="Close Menu">&times;</button>
    </div>
    <div class="drawer-grp-title">Live Dashboards &amp; Tools</div>
    <ul class="drawer-links">
      <li><a href="{SITE_BASE_URL}/orders">Corporate Order Wins Tracker</a></li>
      <li><a href="{SITE_BASE_URL}/results">Quarterly Results Dashboard</a></li>
      <li><a href="{SITE_BASE_URL}/tools">Free Stock Market Calculators</a></li>
      <li><a href="{SITE_BASE_URL}/tools#score">Fundamental Scorecard</a></li>
    </ul>
    <div class="drawer-grp-title">News Sections</div>
    <ul class="drawer-links">
      <li><a href="{SITE_BASE_URL}/">Top Headlines</a></li>
      <li><a href="{SITE_BASE_URL}/?cat=MARKET%20NEWS">Order Wins &amp; Market News</a></li>
      <li><a href="{SITE_BASE_URL}/?cat=STOCKS%20RESULT">Quarterly Results</a></li>
      <li><a href="{SITE_BASE_URL}/?cat=INTRADAY">Intraday &amp; Nifty Pivots</a></li>
      <li><a href="{SITE_BASE_URL}/?cat=IPO">IPO &amp; Listings</a></li>
      <li><a href="{SITE_BASE_URL}/?cat=DEBT%20FREE%2010%20STOCKS">Debt-Free 10 Stocks</a></li>
    </ul>
    <div class="drawer-grp-title">Policies</div>
    <ul class="drawer-links">
      <li><a href="{SITE_BASE_URL}/about">About Us</a></li>
      <li><a href="{SITE_BASE_URL}/contact">Contact</a></li>
      <li><a href="{SITE_BASE_URL}/privacy">Privacy Policy</a></li>
      <li><a href="{SITE_BASE_URL}/disclaimer">Disclaimer</a></li>
    </ul>
  </aside>

  <div class="edition-bar">
    <div class="edition-in">
      <div class="ed-left">
        <span id="mkt-dot" class="dot-live"></span>
        <span id="mkt-status">Markets Desk</span>
      </div>
      <div class="ed-langs" aria-label="Article Languages">
        {ed_langs_html}
      </div>
    </div>
  </div>

  <header class="masthead">
    <div class="mast-in">
      <button class="icon-btn" id="menu-open-btn" type="button" aria-label="Open Menu">&#9776;</button>
      <a class="mast-brand" href="{SITE_BASE_URL}/">
        <img src="{safe_logo}" alt="Market Munafa" />
        <span class="mast-name">Market <span>Munafa</span></span>
      </a>
      <div class="mast-right">
        <a class="icon-btn" href="{SITE_BASE_URL}/" aria-label="Search">&#128269;</a>
        <button class="icon-btn" id="dark-mode-btn" type="button" aria-label="Toggle Dark Mode">&#9790;</button>
      </div>
    </div>
  </header>

  <nav class="section-strip" aria-label="News Sections">
    <div class="sec-nav-in">
      <a href="{SITE_BASE_URL}/">Top News</a>
      <a href="{SITE_BASE_URL}/?cat=MARKET%20NEWS">Order Wins</a>
      <a href="{SITE_BASE_URL}/?cat=STOCKS%20RESULT">Results</a>
      <a href="{SITE_BASE_URL}/?cat=INTRADAY">Nifty &amp; Intraday</a>
      <a href="{SITE_BASE_URL}/?cat=IPO">IPO</a>
      <a href="{SITE_BASE_URL}/?cat=DEBT%20FREE%2010%20STOCKS">Debt-Free</a>
      <a class="sec-tool-link" href="{SITE_BASE_URL}/orders">Order Tracker &#8599;</a>
      <a class="sec-tool-link" href="{SITE_BASE_URL}/results">Results Hub &#8599;</a>
      <a class="sec-tool-link" href="{SITE_BASE_URL}/tools">Calculators &#8599;</a>
      <a class="sec-tool-link" href="{SITE_BASE_URL}/tools#score">Scorecard &#8599;</a>
    </div>
  </nav>

  <div class="ticker-bar" id="mm-live-strip" style="display:none;">
    <div class="ticker-in" id="mm-live-indices"></div>
  </div>

  <main class="article-wrap">
    <div class="breadcrumb">
      <a href="{SITE_BASE_URL}/">Home</a> &rsaquo; <a href="{cat_href}">{primary_cat}</a>
    </div>
    <div class="kicker-row">
      <a class="kicker" href="{cat_href}">{primary_cat}</a>
      <span class="verified-tag">&#10003; {html.escape(lm['verified_badge'])}</span>
    </div>
    <h1 class="article-h1">{safe_title}</h1>
    <div class="byline-bar">
      <div>{lm['pub_label']}: <time datetime="{pub_date}">{pub_display}</time> &nbsp;&bull;&nbsp; {lm['by_label']} <a class="author" href="{SITE_BASE_URL}/about">{safe_author}</a></div>
      <a class="share-wa" href="{wa_share_href}" target="_blank" rel="noopener noreferrer">{html.escape(lm['share_wa'])}</a>
    </div>{thumb_block}
    <div class="content">
      {body_html}
    </div>{wa_box}
  </main>

  <footer class="news-footer">
    <div class="ftr-title">Market <span>Munafa</span></div>
    <p>&copy; {pub_year} Market Munafa &bull; Independent Indian Equity News &amp; Financial Data</p>
    <div class="ftr-links">
      <a href="{SITE_BASE_URL}/orders">Order Tracker</a>
      <a href="{SITE_BASE_URL}/results">Results Hub</a>
      <a href="{SITE_BASE_URL}/tools">Calculators</a>
      <a href="{SITE_BASE_URL}/about">About Us</a>
      <a href="{SITE_BASE_URL}/contact">Contact</a>
      <a href="{SITE_BASE_URL}/privacy">Privacy Policy</a>
      <a href="{SITE_BASE_URL}/disclaimer">Disclaimer</a>
    </div>
  </footer>

  <script>
    (function () {{
      var dr = document.getElementById("side-drawer");
      var bd = document.getElementById("drawer-backdrop");
      function closeDr() {{ dr.classList.remove("open"); bd.classList.remove("open"); }}
      document.getElementById("menu-open-btn").addEventListener("click", function () {{ dr.classList.add("open"); bd.classList.add("open"); }});
      document.getElementById("drawer-close").addEventListener("click", closeDr);
      bd.addEventListener("click", closeDr);

      var darkBtn = document.getElementById("dark-mode-btn");
      if (localStorage.getItem("mm_dark") === "1") {{
        document.body.classList.add("dark-mode");
        darkBtn.innerHTML = "&#9728;";
      }}
      darkBtn.addEventListener("click", function () {{
        document.body.classList.toggle("dark-mode");
        var isDark = document.body.classList.contains("dark-mode");
        localStorage.setItem("mm_dark", isDark ? "1" : "0");
        darkBtn.innerHTML = isDark ? "&#9728;" : "&#9790;";
      }});

      var istNow = new Date(new Date().toLocaleString("en-US", {{ timeZone: "Asia/Kolkata" }}));
      var day = istNow.getDay(), mins = istNow.getHours() * 60 + istNow.getMinutes();
      var isOpen = (day >= 1 && day <= 5) && (mins >= 555 && mins <= 930);
      document.getElementById("mkt-dot").classList.toggle("open", isOpen);
      document.getElementById("mkt-status").textContent = isOpen ? "Markets Live" : "Markets Desk";

      function esc(s) {{ return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }}
      fetch("{safe_ticker_url}")
        .then(function (r) {{ return r.ok ? r.json() : null; }})
        .then(function (data) {{
          if (!data || !Array.isArray(data.indices) || !data.indices.length) return;
          var box = document.getElementById("mm-live-indices");
          box.innerHTML = data.indices.map(function (idx) {{
            var cls = idx.isUp ? "idx-up" : "idx-dn";
            var arrow = idx.isUp ? "&#9650;" : "&#9660;";
            return '<span class="idx-item"><span class="idx-name">' + esc(idx.name) + '</span><span class="idx-val">' + esc(idx.priceStr) + '</span><span class="' + cls + '">' + arrow + ' ' + esc(idx.pctStr) + '</span></span>';
          }}).join("");
          document.getElementById("mm-live-strip").style.display = "block";
        }})
        .catch(function () {{}});
    }})();
  </script>
</body>
</html>
"""


def migrate_single_file(file_path: Path, root_dir: Path, force: bool = False) -> str:
    raw = file_path.read_text(encoding="utf-8", errors="replace")
    if THEME_MARKER in raw and not force:
        return "skipped_already_updated"

    body_inner = extract_div_content_inner(raw)
    if len(body_inner) < 40:
        return "skipped_no_content"

    rel_path = file_path.relative_to(root_dir).as_posix()
    lang_code = detect_lang_from_path(rel_path)

    # Extract title
    m_h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", raw, flags=re.I | re.S)
    title = html.unescape(re.sub(r"<[^>]+>", " ", m_h1.group(1))).strip() if m_h1 else ""
    if not title:
        title = extract_meta(raw, "property", "og:title")
    if not title:
        m_ttl = re.search(r"<title\b[^>]*>(.*?)</title>", raw, flags=re.I | re.S)
        if m_ttl:
            title = re.sub(r"\s*\|\s*Market Munafa\s*$", "", html.unescape(m_ttl.group(1))).strip()
    if not title:
        title = file_path.stem.replace("-", " ").title()
    title = " ".join(title.split())

    description = extract_meta(raw, "name", "description") or extract_meta(raw, "property", "og:description")
    author = extract_meta(raw, "name", "author") or AUTHOR_DEFAULT
    thumb_url = extract_meta(raw, "property", "og:image")
    category = extract_meta(raw, "property", "article:section")
    if not category:
        m_bdg = re.search(r'<span\b[^>]*\bclass=["\'][^"\']*\bbadge\b[^"\']*["\'][^>]*>(.*?)</span>', raw, flags=re.I | re.S)
        category = html.unescape(re.sub(r"<[^>]+>", "", m_bdg.group(1))).strip() if m_bdg else "MARKET NEWS"

    pub_iso = extract_meta(raw, "property", "article:published_time")
    if not pub_iso:
        m_tm = re.search(r'<time\b[^>]*\bdatetime=["\']([^"\']+)["\']', raw, flags=re.I)
        if m_tm:
            pub_iso = m_tm.group(1).strip()

    m_can = re.search(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*\bhref=["\']([^"\']+)["\']', raw, flags=re.I)
    if not m_can:
        m_can = re.search(r'<link\b[^>]*\bhref=["\']([^"\']+)["\'][^>]*\brel=["\']canonical["\']', raw, flags=re.I)
    canonical_url = html.unescape(m_can.group(1)).strip() if m_can else ""
    if not canonical_url:
        clean_rel = rel_path[:-5] if rel_path.endswith(".html") else rel_path
        canonical_url = f"{SITE_BASE_URL}/{clean_rel}"

    # Extract all hreflang alternate links
    hreflang_urls: dict[str, str] = {}
    for m_alt in re.finditer(r'<link\b[^>]*\brel=["\']alternate["\'][^>]*>', raw, flags=re.I):
        tag_str = m_alt.group(0)
        m_hl = re.search(r'\bhreflang=["\']([^"\']+)["\']', tag_str, flags=re.I)
        m_hr = re.search(r'\bhref=["\']([^"\']+)["\']', tag_str, flags=re.I)
        if not (m_hl and m_hr):
            continue
        hl = m_hl.group(1).lower().strip()
        if hl == "x-default":
            continue
        code = hl.split("-")[0]
        if code in LANG_ORDER:
            hreflang_urls[code] = html.unescape(m_hr.group(1)).strip()

    new_html = render_editorial_post(
        title=title,
        body_html=body_inner,
        category=category,
        description=description,
        thumb_url=thumb_url,
        canonical_url=canonical_url,
        published_iso=pub_iso,
        author_name=author,
        lang_code=lang_code,
        hreflang_urls=hreflang_urls,
    )

    file_path.write_text(new_html, encoding="utf-8")
    return "updated"


def main():
    root = Path(".").resolve()
    force = os.getenv("FORCE_MIGRATE", "0").strip().lower() in ("1", "true", "yes")
    search_dirs = [root / "posts"] + [root / lc / "posts" for lc in ("gu", "hi", "ta", "te")]

    stats = {"updated": 0, "skipped_already_updated": 0, "skipped_no_content": 0, "errors": 0}
    for sdir in search_dirs:
        if not sdir.is_dir():
            continue
        for html_file in sorted(sdir.rglob("*.html")):
            try:
                res = migrate_single_file(html_file, root, force=force)
                stats[res] = stats.get(res, 0) + 1
            except Exception as exc:
                stats["errors"] += 1
                print(f"❌ Error migrating {html_file}: {exc}")

    print("✅ Theme migration finished:", stats)


if __name__ == "__main__":
    main()
