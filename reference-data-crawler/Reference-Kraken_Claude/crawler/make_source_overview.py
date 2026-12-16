"""Write a simple, human-readable source overview: sources_overview.csv

  python make_source_overview.py

Reads config/sources.json (names, URLs, feeds) and data/access_log.csv (latest access check).
Descriptions below are short English summaries of the catalogue entries.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

TYPE = {
    "official_warning_and_gauges": "Official warnings / gauges",
    "civil_protection_authority": "Civil protection authority",
    "news_media": "News media",
    "international": "International organisation",
    "social_media": "Social media",
}

# source_id -> (theme, available data, coverage, language)
INFO = {
    "SRC-hue-s-hueioc": ("Local warnings, rain, water levels, flood reports", "Portal pages, app (Hue-S)", "Huế city", "vi"),
    "SRC-wetterstation-hue-dai-khi-tuong-thuy-van": ("Local weather forecasts, heavy-rain and flood warnings", "Facebook posts", "Huế city", "vi"),
    "SRC-nchmf-national-center-for-hydro-meteorol": ("National weather, storm and flood warnings", "Bulletins, forecasts", "Vietnam", "vi"),
    "SRC-vndms-vietnam-disaster-monitoring-system": ("National hazard and disaster monitoring", "Monitoring portal, maps, gauge data", "Vietnam", "vi"),
    "SRC-ban-chi-huy-phong-thu-dan-su-tp-hue": ("City civil protection: warnings, evacuation, response", "Notices, reports", "Huế city", "vi"),
    "SRC-vietnam-disaster-and-dyke-management-aut": ("National flood, dyke and disaster management", "Reports, damage statistics", "Vietnam", "vi"),
    "SRC-national-civil-defence-steering-committe": ("National civil defence and disaster response", "Reports, directives", "Vietnam", "vi"),
    "SRC-regierung-vietnams": ("Government directives, emergency measures, situation reports", "News articles", "Vietnam", "en"),
    "SRC-notruf-112": ("National emergency number", "Contact only (no data)", "Vietnam", "-"),
    "SRC-vtv1-vtv": ("State TV news, disaster reporting", "Articles, videos", "Vietnam", "en"),
    "SRC-vnews-vietnam-news-agency-vna": ("News agency, official reports", "Articles, photos", "Vietnam", "en"),
    "SRC-vietnamplus": ("News agency: floods, government, regional reports", "Articles, photos, RSS feed", "Vietnam", "en"),
    "SRC-vietnam-news": ("English reporting on Huế and Central Vietnam", "Articles, photos, RSS feed", "Vietnam", "en"),
    "SRC-vov-voice-of-vietnam": ("Radio and online news, disaster updates", "Articles, photos, RSS feed", "Vietnam", "en"),
    "SRC-bao-chinh-phu": ("Government news and official announcements", "Articles", "Vietnam", "vi"),
    "SRC-hue-ngay-nay": ("Local news from Huế incl. weather events", "Articles, photos, RSS feed", "Huế / Thừa Thiên Huế", "vi"),
    "SRC-dan-tri": ("National news, natural disasters", "Articles, photos, videos", "Vietnam", "vi"),
    "SRC-gdacs-global-disaster-alert-and-coordina": ("International flood and cyclone alerts", "Alerts, RSS feed, impact estimates", "Global", "en"),
    "SRC-asean-aha-centre": ("Disaster information for Southeast Asia", "Situation reports, flash updates", "Southeast Asia", "en"),
    "SRC-wmo-world-meteorological-organization": ("International weather and storm warnings", "News, reports", "Global", "en"),
    "SRC-mekong-river-commission": ("River levels and flood forecasts (Mekong basin)", "Forecasts, gauge data", "Mekong basin (not Huế)", "en"),
    "SRC-reliefweb-un-ocha": ("Humanitarian situation reports and impacts", "Reports, maps, API", "Vietnam", "en"),
    "SRC-ifrc-international-federation-of-red-cro": ("Relief operations and disaster reports", "Appeals, operation updates", "Global", "en"),
    "SRC-copernicus-emergency-management-service": ("Satellite-based flood and damage mapping", "Flood extent maps (vector/raster)", "Activations (e.g. EMSR848 Huế)", "en"),
    "SRC-nasa-disasters": ("Satellite observation of large disasters", "Maps, imagery", "Global", "en"),
    "SRC-noaa": ("Satellite and storm observation (Pacific)", "Storm tracks, imagery", "Pacific / global", "en"),
    "SRC-x-twitter": ("Posts from residents, media, agencies", "Posts, photos, videos", "Global", "vi/en"),
    "SRC-facebook-incl-dai-kttv-hue-page": ("Official station page and public group posts", "Posts, photos, videos", "Huế", "vi"),
    "SRC-instagram": ("Public photos/reels with Huế flood hashtags", "Photos, videos", "Global", "vi/en"),
    "SRC-tiktok": ("Public videos with Huế flood hashtags", "Videos", "Global", "vi/en"),
}

NAME_EN = {
    "SRC-wetterstation-hue-dai-khi-tuong-thuy-van": "Huế Hydro-Meteorological Station (Đài Khí tượng Thủy văn TP. Huế)",
    "SRC-regierung-vietnams": "Government of Vietnam (Government News)",
    "SRC-notruf-112": "Emergency number 112",
    "SRC-ban-chi-huy-phong-thu-dan-su-tp-hue": "Huế City Civil Defence Command (Ban Chỉ huy Phòng thủ dân sự TP. Huế)",
}

FIELDS = ["source_id", "source_name", "url", "source_type", "theme", "available_data", "coverage",
          "language", "rss_feed", "access_method", "login_required", "access_status", "access_checked",
          "in_focused_crawl", "access_note"]


def main() -> None:
    sources = json.loads((ROOT / "config" / "sources.json").read_text(encoding="utf-8"))
    log_path = ROOT / "data" / "access_log.csv"
    log = {}
    if log_path.exists():
        with log_path.open(encoding="utf-8-sig", newline="") as fh:
            log = {r["source_id"]: r for r in csv.DictReader(fh)}
    rows = []
    for s in sources:
        theme, media, cov, lang = INFO.get(s["source_id"], ("", "", "", ""))
        a = log.get(s["source_id"], {})
        if s["group"] == "social_media":
            method = s.get("collection_method", "")
        elif s.get("feeds"):
            method = "API" if "api." in s["feeds"][0] else "RSS feed + article pages"
        elif s.get("url"):
            method = "Sitemap / article pages"
        else:
            method = "-"
        rows.append({
            "source_id": s["source_id"], "source_name": NAME_EN.get(s["source_id"], s["name"]), "url": s.get("url", ""),
            "source_type": TYPE.get(s["group"], s["group"]), "theme": theme, "available_data": media,
            "coverage": cov, "language": lang, "rss_feed": "; ".join(s.get("feeds", [])),
            "access_method": method,
            "login_required": a.get("login_required") or s.get("login_required", ""),
            "access_status": a.get("decision", "not checked"),
            "access_checked": (a.get("checked_at") or "")[:10],
            # focused crawl = `python -m kraken crawl` without --sitemaps: allowed sources with feed/API only
            "in_focused_crawl": "yes" if a.get("decision") == "allowed" and s.get("feeds") else "no",
            "access_note": a.get("restriction", ""),
        })
    out = ROOT / "sources_overview.csv"
    # utf-8-sig so Excel shows Vietnamese characters correctly
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} sources -> {out.name}")


if __name__ == "__main__":
    main()
