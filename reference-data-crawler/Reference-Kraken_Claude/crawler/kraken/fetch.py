"""Polite collection: feeds, ReliefWeb API, sitemaps, then individual article pages.

Only sources whose access-log decision is 'allowed' are fetched.
"""
from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

from .access import user_agent
from .util import canonical_url, now_utc

DELAY_S = 3.0  # per-host pause between requests


class Fetcher:
    def __init__(self, timeout: int = 25):
        import requests
        self.s = requests.Session()
        self.s.headers["User-Agent"] = user_agent()
        self.timeout = timeout
        self._last: dict[str, float] = {}

    def get(self, url: str, **kw):
        host = urlsplit(url).netloc
        wait = DELAY_S - (time.time() - self._last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        self._last[host] = time.time()
        r = self.s.get(url, timeout=self.timeout, **kw)
        r.raise_for_status()
        return r


def _matches(text: str, kw: dict) -> bool:
    t = (text or "").lower()
    return any(p in t for p in kw["place"]) and any(f in t for f in kw["flood"])


def discover_from_feed(f: Fetcher, feed_url: str, kw: dict) -> list[dict]:
    root = ET.fromstring(f.get(feed_url).content)
    out = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        desc = item.findtext("description") or ""
        link = (item.findtext("link") or "").strip()
        if link and _matches(title + " " + desc, kw):
            out.append({"url": link, "title_hint": title, "published_hint": item.findtext("pubDate") or "",
                        "discovered_via": feed_url, "discovered_at": now_utc()})
    return out


def discover_reliefweb(f: Fetcher, since: str) -> list[dict]:
    body = {"query": {"value": "(Hue OR Huế) AND flood*"},
            "filter": {"operator": "AND", "conditions": [
                {"field": "country.iso3", "value": "vnm"},
                {"field": "date.created", "value": {"from": since + "T00:00:00+00:00"}}]},
            "fields": {"include": ["title", "url_alias", "date.created", "source.name"]}, "limit": 200}
    r = f.s.post("https://api.reliefweb.int/v2/reports?appname=hue-flood-kraken", json=body, timeout=f.timeout)
    r.raise_for_status()
    return [{"url": d["fields"].get("url_alias", ""), "title_hint": d["fields"].get("title", ""),
             "published_hint": d["fields"].get("date", {}).get("created", ""),
             "discovered_via": "reliefweb_api", "discovered_at": now_utc()}
            for d in r.json().get("data", [])]


def discover_sitemap(f: Fetcher, site_url: str, kw: dict, max_urls: int = 2000) -> list[dict]:
    base = "{0.scheme}://{0.netloc}".format(urlsplit(site_url))
    out, queue, seen = [], [base + "/sitemap.xml"], set()
    while queue and len(seen) < 50:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        try:
            root = ET.fromstring(f.get(sm).content)
        except Exception:
            continue
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        queue += [e.text for e in root.findall(".//s:sitemap/s:loc", ns) if e.text]
        for u in root.findall(".//s:url", ns):
            loc = u.findtext("s:loc", namespaces=ns) or ""
            # URL slugs carry the headline on most Vietnamese news sites
            if _matches(loc.replace("-", " "), kw):
                out.append({"url": loc, "title_hint": "", "published_hint": u.findtext("s:lastmod", namespaces=ns) or "",
                            "discovered_via": sm, "discovered_at": now_utc()})
            if len(out) >= max_urls:
                return out
    return out


def dedupe(cands: list[dict]) -> list[dict]:
    seen, out = set(), []
    for c in cands:
        k = canonical_url(c["url"])
        if k and k not in seen:
            seen.add(k)
            out.append(c)
    return out
