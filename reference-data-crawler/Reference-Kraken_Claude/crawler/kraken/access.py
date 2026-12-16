"""Kraken step: Access allowed? -> check login, collection method and rights per source.
If not allowed: write the restriction to the access log and try an approved feed or a supplied export.
"""
from __future__ import annotations

import os
import urllib.robotparser
from urllib.parse import urlsplit

from .util import now_utc

UA = "HueFloodReferenceKraken/0.1 (+research; contact: {contact})"

# Credentials that unlock approved APIs. Nothing is scraped behind a login.
SOCIAL_ENV = {
    "SRC-x-twitter": "X_BEARER_TOKEN",
    "SRC-facebook-incl-dai-kttv-hue-page": "META_CONTENT_LIBRARY_TOKEN",
    "SRC-instagram": "META_CONTENT_LIBRARY_TOKEN",
    "SRC-tiktok": "TIKTOK_RESEARCH_TOKEN",
}


def user_agent() -> str:
    return UA.format(contact=os.environ.get("KRAKEN_CONTACT", "unset"))


def check_source(src: dict, session=None, timeout: int = 20) -> dict:
    """Return one access-log row. Network errors are logged, never retried in a loop."""
    row = {"source_id": src["source_id"], "name": src["name"], "url": src.get("url", ""),
           "checked_at": now_utc(), "login_required": src.get("login_required", ""),
           "collection_method": src.get("collection_method", ""), "robots_allows": "",
           "http_status": "", "decision": "", "restriction": "", "fallback": ""}

    if src.get("group") == "social_media":
        env = SOCIAL_ENV.get(src["source_id"], "")
        if env and os.environ.get(env):
            row.update(decision="allowed", collection_method=src["collection_method"])
        else:
            row.update(decision="blocked",
                       restriction=f"{src.get('terms_note','')} No approved API credential ({env}) configured.",
                       fallback="Account owner exports posts manually (URL list or platform data export) "
                                "into seed/; or apply for the official research API.")
        return row

    if not src.get("url"):
        row.update(decision="not_applicable", restriction="Contact information only (no feed).")
        return row

    import requests
    s = session or requests.Session()
    s.headers["User-Agent"] = user_agent()
    base = "{0.scheme}://{0.netloc}".format(urlsplit(src["url"]))
    try:
        rp = urllib.robotparser.RobotFileParser()
        r = s.get(base + "/robots.txt", timeout=timeout)
        rp.parse(r.text.splitlines() if r.ok else [])
        allowed = rp.can_fetch(user_agent(), src["url"])
        row["robots_allows"] = "yes" if allowed else "no"
        r2 = s.get(src["url"], timeout=timeout, allow_redirects=True)
        row["http_status"] = str(r2.status_code)
        login = any(k in r2.url.lower() for k in ("login", "signin", "dang-nhap"))
        row["login_required"] = "yes" if login else "no"
        if not allowed:
            row.update(decision="blocked", restriction="robots.txt disallows this path",
                       fallback="Use the source's RSS/API if published, or a supplied export.")
        elif login:
            row.update(decision="blocked", restriction="Redirected to a login page",
                       fallback="Request an export or approved feed from the publisher.")
        elif r2.status_code >= 400:
            row.update(decision="blocked", restriction=f"HTTP {r2.status_code}",
                       fallback="Retry later; or use web-search discovery and fetch articles individually.")
        else:
            row.update(decision="allowed", collection_method=src.get("collection_method") or
                       ("feed" if src.get("feeds") else "sitemap+article pages"))
    except Exception as exc:  # network refusal, DNS, TLS ...
        row.update(decision="blocked", restriction=f"Unreachable from crawler host: {type(exc).__name__}",
                   fallback="Run the crawler from a machine with access, or use web-search discovery.")
    return row
