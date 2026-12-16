"""Source register: turn the heterogeneous source catalogue into one table.

Kraken step: Source access -> Source register (news, official reports, social posts, dated archives).
"""
from __future__ import annotations

import re
from pathlib import Path

from .util import canonical_url, slug, write_json

GROUPS = {
    "1": "official_warning_and_gauges",
    "2": "civil_protection_authority",
    "3": "news_media",
    "4": "international",
}

# Candidate machine-readable entry points. GDACS RSS and the ReliefWeb API are documented
# public endpoints; the news RSS paths are UNVERIFIED guesses - the access check logs whether
# each one answers. Anything else falls back to sitemap discovery.
FEEDS = {
    "gdacs.org": ["https://www.gdacs.org/xml/rss.xml"],
    "reliefweb.int": ["https://api.reliefweb.int/v2/reports?appname=hue-flood-kraken"],
    "en.vietnamplus.vn": ["https://en.vietnamplus.vn/rss/home.rss"],
    "vietnamnews.vn": ["https://vietnamnews.vn/rss/society.rss"],
    "english.vov.vn": ["https://english.vov.vn/rss/society.rss"],
    "huengaynay.vn": ["https://huengaynay.vn/rss/home.rss"],
}

SOCIAL = [
    {"name": "X (Twitter)", "url": "https://x.com", "group": "social_media",
     "role": "Posts, photos and videos from residents, media and agencies",
     "collection_method": "X API v2 (paid tier, bearer token)",
     "login_required": "yes", "terms_note": "Automated scraping is prohibited by X terms; use the official API only."},
    {"name": "Facebook (incl. Đài KTTV Huế page)", "url": "https://www.facebook.com/ThoitietHue", "group": "social_media",
     "role": "Official station page posts; public group posts",
     "collection_method": "Meta Content Library / API (researcher application) or manual export by account owner",
     "login_required": "yes", "terms_note": "Automated collection without Meta permission is prohibited."},
    {"name": "Instagram", "url": "https://www.instagram.com", "group": "social_media",
     "role": "Public photos/reels tagged with Huế flood hashtags",
     "collection_method": "Meta Content Library / API (researcher application)",
     "login_required": "yes", "terms_note": "Automated collection without Meta permission is prohibited."},
    {"name": "TikTok", "url": "https://www.tiktok.com", "group": "social_media",
     "role": "Public videos tagged with Huế flood hashtags",
     "collection_method": "TikTok Research API (academic application)",
     "login_required": "yes", "terms_note": "Scraping is prohibited; Research API needs approval."},
]

LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")


def parse_catalog(path: Path) -> list[dict]:
    text = Path(path).read_text(encoding="utf-8")
    group = ""
    rows = []
    for line in text.splitlines():
        m = re.match(r"^##\s+\**(\d)\.", line)
        if m:
            group = GROUPS.get(m.group(1), "other")
            continue
        if not line.startswith("|") or set(line.replace("|", "").strip()) <= {"-", " "}:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3 or cells[0].lower() in {"quelle", "stelle", "sender / medium", "organisation"}:
            continue
        name = re.sub(r"\*+", "", cells[0]).strip()
        link = LINK.search(cells[2])
        url = canonical_url(link.group(2)) if link else ""
        rows.append({
            "source_id": "SRC-" + slug(name)[:40],
            "name": name,
            "group": group,
            "role": cells[1],
            "url": url,
            "catalog_link_text": link.group(1) if link else cells[2],
            "feeds": FEEDS.get(url.split("/")[2] if url else "", []),
            "collection_method": "",
            "login_required": "",
            "terms_note": "",
            "origin": "catalog",
        })
    # Hue-S appears twice in the catalogue with the same URL: keep one entry, note the alias.
    seen, out = {}, []
    for r in rows:
        key = r["url"] or r["name"]
        if key in seen:
            seen[key]["name"] += f" / {r['name']}"
            seen[key]["role"] += f" | {r['role']}"
            continue
        seen[key] = r
        out.append(r)
    for s in SOCIAL:
        out.append({"source_id": "SRC-" + slug(s["name"])[:40], "feeds": [], "origin": "user_request",
                    "catalog_link_text": "", **s})
    return out


def build_register(catalog: Path, out: Path) -> list[dict]:
    rows = parse_catalog(catalog)
    write_json(out, rows)
    return rows
