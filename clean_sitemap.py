"""
clean_sitemap.py — MarketMunafa.com (Local Repo Sitemap-Only Rebuilder)
Scans live HTML files inside `marketmunafa-web` and rebuilds ONLY `sitemap.xml`
(never modifies `news-sitemap.xml`, `rss.xml`, or `posts.json`).
"""

import html
import json
import os
import re
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

IST_TZ = timezone(timedelta(hours=5, minutes=30))
SITE_BASE_URL = (os.getenv("SITE_BASE_URL") or "https://marketmunafa.com").strip().rstrip("/")
CLEAN_LANGS = {
    x.strip().lower()
    for x in (os.getenv("CLEAN_LANGS") or "en,gu,hi,ta,te").split(",")
    if x.strip()
} or {"en", "gu", "hi", "ta", "te"}
CLEAN_LANGS.add("en")

CORE_PAGES = [
    ("index.html", "/", "1.0"),
    ("market-outlook.html", "/market-outlook", "0.9"),
    ("ipo-fundamental.html", "/ipo-fundamental", "0.9"),
    ("live-buying.html", "/live-buying", "0.9"),
    ("orders.html", "/orders", "0.8"),
    ("results.html", "/results", "0.8"),
    ("tools.html", "/tools", "0.9"),
    ("about.html", "/about", "0.7"),
    ("contact.html", "/contact", "0.7"),
    ("privacy.html", "/privacy", "0.5"),
    ("disclaimer.html", "/disclaimer", "0.5"),
]

POST_PATH_RE = re.compile(
    r"^(?:(?P<lang>gu|hi|ta|te)/)?posts/(?P<year>\d{4})/(?P<month>\d{2})/(?P<slug>[a-z0-9][a-z0-9\-]*)\.html$",
    flags=re.IGNORECASE,
)
EXCLUDED_KEYWORDS = ("test-post", "draft-", "sample-", "dummy-")
LANG_ORDER = {"en": 0, "gu": 1, "hi": 2, "ta": 3, "te": 4}


def clean_url(raw_url):
    s = str(raw_url or "").strip()
    if not s:
        return ""
    if s.startswith("/"):
        s = SITE_BASE_URL + s
    path = urllib.parse.urlsplit(s).path or "/"
    if path.endswith("/index.html"):
        path = path[:-10] or "/"
    elif path.endswith(".html"):
        path = path[:-5]
    if path != "/":
        path = path.rstrip("/")
    return f"{SITE_BASE_URL}{path}"


def parse_dt(raw_val):
    s = str(raw_val or "").strip()
    if not s:
        return None
    s_norm = s.replace("Z", "+00:00")
    for fmt in (None, "%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d %b %Y"):
        try:
            dt = datetime.fromisoformat(s_norm) if fmt is None else datetime.strptime(s[:19], fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=IST_TZ)
            return dt.astimezone(IST_TZ)
        except Exception:
            continue
    return None


def load_posts_dates():
    """Reads `posts.json` (read-only) to fetch exact dates for all 5 languages."""
    date_map = {}
    for candidate in ("posts.json", "data/posts.json"):
        if not os.path.isfile(candidate):
            continue
        try:
            with open(candidate, "r", encoding="utf-8") as f:
                parsed = json.load(f)
            items = parsed if isinstance(parsed, list) else (parsed.get("posts") or parsed.get("items") or [])
            for p in items:
                if not isinstance(p, dict):
                    continue
                dt = parse_dt(
                    p.get("iso_date")
                    or p.get("updated")
                    or p.get("published")
                    or p.get("date")
                    or p.get("isoDate")
                )
                if not dt:
                    continue
                primary_u = clean_url(p.get("url") or p.get("link") or "")
                if primary_u:
                    date_map[primary_u] = dt
                for lobj in (p.get("langs") or {}).values():
                    if isinstance(lobj, dict):
                        cu = clean_url(lobj.get("url") or "")
                        if cu:
                            date_map[cu] = dt
                for lu in (p.get("urls") or {}).values():
                    cu = clean_url(lu)
                    if cu:
                        date_map[cu] = dt
            print(f"Loaded dates for {len(date_map)} URLs from {candidate}")
            break
        except Exception as exc:
            print(f"Warning: could not parse {candidate}: {exc}")
    return date_map


def scan_repo_files():
    paths = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for fn in files:
            if not fn.lower().endswith(".html"):
                continue
            rel = os.path.relpath(os.path.join(root, fn), ".").replace("\\", "/")
            paths.append(rel)
    return paths


def main():
    now_ist = datetime.now(IST_TZ)
    today_iso = now_ist.strftime("%Y-%m-%d")
    date_map = load_posts_dates()
    repo_files = set(scan_repo_files())

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    seen = set()

    # 1. Core pages
    core_count = 0
    for fname, clean_path, prio in CORE_PAGES:
        if fname not in repo_files:
            continue
        url = f"{SITE_BASE_URL}{clean_path}" if clean_path != "/" else f"{SITE_BASE_URL}/"
        if url in seen:
            continue
        seen.add(url)
        core_count += 1
        lines.extend([
            "  <url>",
            f"    <loc>{html.escape(url)}</loc>",
            f"    <lastmod>{today_iso}</lastmod>",
            f"    <priority>{prio}</priority>",
            "  </url>",
        ])

    # 2. Live posts across selected languages (newest first, en -> gu -> hi -> ta -> te)
    post_items = []
    for rel_path in repo_files:
        m = POST_PATH_RE.match(rel_path)
        if not m:
            continue
        lang = (m.group("lang") or "en").lower()
        year, month, slug = m.group("year"), m.group("month"), m.group("slug").lower()
        if lang not in CLEAN_LANGS:
            continue
        if any(bad in slug for bad in EXCLUDED_KEYWORDS):
            continue

        clean_path = f"/{lang}/posts/{year}/{month}/{slug}" if lang != "en" else f"/posts/{year}/{month}/{slug}"
        url = f"{SITE_BASE_URL}{clean_path}"
        if url in seen:
            continue
        seen.add(url)

        dt = date_map.get(url)
        lastmod = dt.strftime("%Y-%m-%d") if dt else f"{year}-{month}-01"
        sort_ts = dt.timestamp() if dt else datetime(int(year), int(month), 1, tzinfo=IST_TZ).timestamp()

        post_items.append({
            "loc": url,
            "lastmod": lastmod,
            "priority": "0.8" if lang == "en" else "0.7",
            "lang": lang,
            "slug": slug,
            "sort_ts": sort_ts,
        })

    # Sort newest first, keeping same post's 5 languages together
    slug_latest_ts = {}
    for item in post_items:
        slug_latest_ts[item["slug"]] = max(slug_latest_ts.get(item["slug"], 0.0), item["sort_ts"])

    post_items.sort(key=lambda x: (-slug_latest_ts[x["slug"]], x["slug"], LANG_ORDER.get(x["lang"], 9)))

    for item in post_items:
        lines.extend([
            "  <url>",
            f"    <loc>{html.escape(item['loc'])}</loc>",
            f"    <lastmod>{item['lastmod']}</lastmod>",
            f"    <priority>{item['priority']}</priority>",
            "  </url>",
        ])

    lines.append("</urlset>")
    xml_out = "\n".join(lines) + "\n"
    ET.fromstring(xml_out.encode("utf-8"))  # Verify valid XML before writing

    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(xml_out)

    print(f"Done! Wrote sitemap.xml with {core_count + len(post_items)} clean URLs ({core_count} core + {len(post_items)} posts).")


if __name__ == "__main__":
    main()
