import json
import os
import re

BASE_URL = "https://marketmunafa.com"
STATIC_PAGES = r"(?:orders|results|tools|about|contact|privacy|disclaimer)"

WORKERS_RE = re.compile(r"https?://[a-zA-Z0-9.-]*workers\.dev", re.I)
OLD_LOGO_RE = re.compile(r"https?://marketmunafa\.com/assets/logo\.png", re.I)
INDEX_URL_RE = re.compile(r"(https?://marketmunafa\.com)/index\.html(?=$|[\"'#?\s<>])", re.I)
POST_URL_RE = re.compile(
    r"(https?://marketmunafa\.com/(?:(?:gu|hi|ta|te)/)?posts/[^\"'\s<>?#]+)\.html(?=$|[\"'#?\s<>])",
    re.I,
)
REL_POST_RE = re.compile(
    r"([\"']/(?:(?:gu|hi|ta|te)/)?posts/[^\"'\s<>?#]+)\.html(?=$|[\"'#?])",
    re.I,
)
STATIC_URL_RE = re.compile(
    rf"(https?://marketmunafa\.com/{STATIC_PAGES})\.html(?=$|[\"'#?\s<>])",
    re.I,
)
REL_STATIC_RE = re.compile(
    rf"([\"']/{STATIC_PAGES})\.html(?=$|[\"'#?])",
    re.I,
)
BARE_STATIC_RE = re.compile(
    rf"(href=[\"'])({STATIC_PAGES})\.html(?=[#?\"'])",
    re.I,
)


def clean_html_text(text: str) -> str:
    text = WORKERS_RE.sub(BASE_URL, text)
    text = OLD_LOGO_RE.sub(f"{BASE_URL}/logo.png", text)
    text = INDEX_URL_RE.sub(r"\1/", text)
    text = POST_URL_RE.sub(r"\1", text)
    text = REL_POST_RE.sub(r"\1", text)
    text = STATIC_URL_RE.sub(r"\1", text)
    text = REL_STATIC_RE.sub(r"\1", text)
    text = BARE_STATIC_RE.sub(r"\1/\2", text)
    return text


def clean_single_url(url: str) -> str:
    if not url or not isinstance(url, str):
        return url
    u = WORKERS_RE.sub(BASE_URL, url.strip())
    u = INDEX_URL_RE.sub(r"\1/", u)
    u = POST_URL_RE.sub(r"\1", u)
    u = STATIC_URL_RE.sub(r"\1", u)
    if re.fullmatch(rf"/{STATIC_PAGES}\.html", u, re.I):
        u = u[:-5]
    elif re.fullmatch(r"/(?:(?:gu|hi|ta|te)/)?posts/[^?#]+\.html", u, re.I):
        u = u[:-5]
    return u


def fix_all_html_files() -> int:
    skip_dirs = {".git", ".github", "node_modules", "assets", "thumbnails"}
    updated = 0
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for fname in files:
            if not fname.lower().endswith(".html"):
                continue
            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                orig = f.read()
            fixed = clean_html_text(orig)
            if fixed != orig:
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(fixed)
                updated += 1
    return updated


def fix_sitemap_xml(path: str) -> tuple[int, int]:
    if not os.path.exists(path):
        return 0, 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        raw = f.read()

    m_open = re.search(r"^(.*?<urlset[^>]*>)", raw, flags=re.S | re.I)
    if not m_open or "</urlset>" not in raw:
        return 0, 0

    header = m_open.group(1)
    blocks = re.findall(r"<url>.*?</url>", raw, flags=re.S | re.I)
    seen = {}
    order = []

    for blk in blocks:
        cleaned_blk = clean_html_text(blk)
        loc_m = re.search(r"<loc>(.*?)</loc>", cleaned_blk, flags=re.S | re.I)
        if not loc_m:
            continue
        loc_val = clean_single_url(loc_m.group(1).strip())
        cleaned_blk = re.sub(
            r"<loc>.*?</loc>",
            f"<loc>{loc_val}</loc>",
            cleaned_blk,
            count=1,
            flags=re.S | re.I,
        )
        key = loc_val.rstrip("/").lower()
        if key not in seen:
            order.append(key)
            seen[key] = cleaned_blk
        else:
            # નવી lastmod/publication_date હોય તો અપડેટ રાખો
            old_dt = re.search(r"<(?:lastmod|news:publication_date)>(.*?)</", seen[key])
            new_dt = re.search(r"<(?:lastmod|news:publication_date)>(.*?)</", cleaned_blk)
            if new_dt and (not old_dt or new_dt.group(1) > old_dt.group(1)):
                seen[key] = cleaned_blk

    rebuilt = header + "\n" + "\n".join("  " + seen[k].strip() for k in order) + "\n</urlset>\n"
    if rebuilt != raw:
        with open(path, "w", encoding="utf-8") as f:
            f.write(rebuilt)
    return len(blocks), len(order)


def fix_posts_index_json(path: str) -> tuple[int, int]:
    if not os.path.exists(path):
        return 0, 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        data = json.load(f)
    if not isinstance(data, list):
        return 0, 0

    cleaned = []
    seen = set()
    for item in data:
        if not isinstance(item, dict):
            continue
        u = clean_single_url(item.get("url", ""))
        key = u.rstrip("/").lower()
        if not key or key in seen:
            continue
        seen.add(key)
        item["url"] = u
        if isinstance(item.get("langs"), dict):
            for lc, lv in item["langs"].items():
                if isinstance(lv, dict) and lv.get("url"):
                    lv["url"] = clean_single_url(lv["url"])
        cleaned.append(item)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, ensure_ascii=False, indent=2)
    return len(data), len(cleaned)


def fix_tracker_json(path: str) -> int:
    if not os.path.exists(path):
        return 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        data = json.load(f)
    if not isinstance(data, list):
        return 0
    changed = 0
    for item in data:
        if not isinstance(item, dict):
            continue
        for k in ("article_url", "url"):
            if item.get(k):
                new_u = clean_single_url(item[k])
                if new_u != item[k]:
                    item[k] = new_u
                    changed += 1
    if changed:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    return changed


def main():
    html_count = fix_all_html_files()
    print(f"✅ Cleaned HTML files (canonicals, og:url, JSON-LD & links): {html_count}")

    for sm in ("sitemap.xml", "news-sitemap.xml"):
        before, after = fix_sitemap_xml(sm)
        if before:
            print(f"✅ Cleaned {sm}: {before} entries -> {after} unique clean URLs")

    for idx_f in ("posts/index.json", "posts.json"):
        before, after = fix_posts_index_json(idx_f)
        if before:
            print(f"✅ Cleaned {idx_f}: {before} items -> {after} unique clean URLs")

    for tr_f in ("orders/data.json", "results/data.json"):
        ch = fix_tracker_json(tr_f)
        if ch:
            print(f"✅ Cleaned {tr_f}: updated {ch} URLs")

    print("🎉 Clean URL migration complete!")


if __name__ == "__main__":
    main()
