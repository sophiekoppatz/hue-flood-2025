"""Kraken AI-extraction steps done with transparent rules:
Read the original (separate visible facts in captions from reported claims in text),
Draft a record (extract place and time, propose a label, flag missing details).

Rules are deliberately conservative: when in doubt, the label stays blank.
"""
from __future__ import annotations

import json
import re

from .util import canonical_url, find_dates, now_utc, stable_id

FORECAST = re.compile(r"\b(forecast|expected|could|may|warn|dự báo|cảnh báo|có khả năng|nguy cơ|sẽ)\b", re.I)
GAUGE = re.compile(r"(\d+[.,]\d+)\s?m\b.*?(alarm|alert|warning|báo động|bđ)|(alarm|alert|warning|báo động|bđ).*?(\d+[.,]\d+)\s?m\b", re.I)
FLOODED = re.compile(r"(flood|inundat|submerg|underwater|under water|ngập|lụt|nước lũ|chest-deep|waist-deep|by boat|bằng thuyền)", re.I)
DRY = re.compile(r"(receded completely|water has drained|no longer flooded|dry again|nước đã rút hết|hết ngập|khô ráo)", re.I)


def parse_html(html: str, url: str) -> dict:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")

    def meta(*names):
        for n in names:
            tag = soup.find("meta", attrs={"property": n}) or soup.find("meta", attrs={"name": n}) \
                or soup.find("meta", attrs={"itemprop": n})
            if tag and tag.get("content"):
                return tag["content"].strip()
        return ""

    published = meta("article:published_time", "datePublished", "pubdate", "date")
    author = meta("author", "article:author")
    for ld in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(ld.string or "")
        except Exception:
            continue
        for d in data if isinstance(data, list) else [data]:
            if isinstance(d, dict):
                published = published or d.get("datePublished", "")
                a = d.get("author")
                if not author and isinstance(a, dict):
                    author = a.get("name", "")
    media = []
    for fig in soup.find_all("figure"):
        img = fig.find("img")
        cap = fig.find("figcaption")
        if img:
            media.append({"url": img.get("data-src") or img.get("src", ""),
                          "caption": cap.get_text(" ", strip=True) if cap else "", "credit": ""})
    if not media and meta("og:image"):
        media.append({"url": meta("og:image"), "caption": "", "credit": ""})
    copyright_txt = " ".join(t.strip() for t in soup.find_all(string=re.compile(r"©|copyright|bản quyền", re.I)))[:400]
    body = " ".join(p.get_text(" ", strip=True) for p in soup.find_all("p"))
    return {
        "url": url, "canonical_url": canonical_url(meta("og:url") or url),
        "title": meta("og:title") or (soup.title.get_text(strip=True) if soup.title else ""),
        "publisher": meta("og:site_name"), "author": author, "published_at": published,
        "retrieved_at": now_utc(), "media": media, "body": body,
        "reuse_terms": "", "reuse_terms_evidence": copyright_txt,
    }


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text or "") if len(s.strip()) > 20]


def match_sites(text: str, sites: list[dict]) -> list[str]:
    t = (text or "").lower()
    return [s["site_id"] for s in sites if any(a in t for a in s["aliases"])]


def draft_observations(item: dict, sites: list[dict]) -> list[dict]:
    """One draft observation per (sentence/caption, site). Year is never inferred here."""
    obs = []
    units = [("visible", m.get("caption", ""), m.get("url", "")) for m in item.get("media", [])]
    units += [("reported", s, "") for s in sentences(item.get("body", ""))]
    for basis, text, media_url in units:
        site_ids = match_sites(text, sites)
        if not site_ids or not (FLOODED.search(text) or DRY.search(text) or GAUGE.search(text)):
            continue
        b = basis
        if GAUGE.search(text):
            b = "measured"
        if FORECAST.search(text) and basis != "visible":
            b = "forecast"
        label = ""
        if b in ("visible", "reported"):
            label = "visibly_dry" if DRY.search(text) else ("flooded" if FLOODED.search(text) else "")
        dates = find_dates(text)
        d = dates[0] if dates else None
        obs_date = ""
        if d and d["year"]:
            obs_date = f"{d['year']:04d}-{d['month']:02d}-{d['day']:02d}"
        elif d:
            obs_date = f"????-{d['month']:02d}-{d['day']:02d}"
        for sid in site_ids:
            obs.append({
                "obs_id": stable_id("OBS", item["canonical_url"], sid, text[:120]),
                "item_id": item["item_id"], "site_id": sid, "basis": b,
                "observation_date": obs_date, "observation_time": "", "date_note": "from text" if d else "not stated",
                "proposed_label": label, "evidence": text[:300], "media_url": media_url,
                "missing": [k for k, v in {"observation_date": obs_date, "label": label}.items() if not v],
            })
    return obs
