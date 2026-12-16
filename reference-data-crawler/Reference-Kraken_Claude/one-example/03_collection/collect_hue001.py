#!/usr/bin/env python3
"""Collector for one fixed reference item: HUE-001 (Nghênh Lương Đình, 27 Oct 2025 morning).

What it does
  1. One HTTP GET of the fixed VnExpress International page (or --from-file for an offline copy).
  2. Saves a frozen copy of the HTML (named by its SHA-256) and a metadata JSON of the source fields.
  3. Compares with the collection by three exact keys (evidence_id, canonical URL, source item ID).
       new_record      -> appended to the collection
       duplicate       -> same keys and same tracked source fields: collection unchanged
       source_changed  -> same keys, but a tracked field changed: the new snapshot is added,
                          the record is flagged needs_rereview; nothing earlier is overwritten
  4. Writes a run log for every attempt, also for failures.

What it does NOT do: download the photo (link-only, rights reserved), call any AI, edit the
registers or review decisions, or decide a label.

Only the Python standard library is used (Python 3.9+).

  python collect_hue001.py --output out/metadata_1.json --collection out/collection.json --run-log out/run_1.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

COLLECTOR_VERSION = "0.1.1"   # 0.1.1: captions from data-component-caption, split byline, photo dedupe
EVIDENCE_ID = "HUE-001"
SOURCE_ID = "SRC-HUE-001"
SITE_ID = "SITE-HUE-001"
PAGE_URL = "https://e.vnexpress.net/photo/environment/torrential-rain-and-dam-discharge-flood-hue-4956219.html"
CAPTION_MATCH = "luong dinh"          # selects the target photo by its caption (case-insensitive)
TRACKED_FIELDS = ["title", "byline", "published_display", "published_meta", "caption",
                  "media_url_base", "copyright_text"]
USER_AGENT = "HueFloodReference/0.1 (research collector; contact: {contact})"


# --------------------------------------------------------------------------- parsing
class PageParser(HTMLParser):
    """Collects meta tags, images with their following caption, and short text lines."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, str] = {}
        self.figures: list[dict] = []       # {"src":..., "caption":...}
        self.texts: list[str] = []
        self._in_caption = 0
        self._caption_buf: list[str] = []
        self._skip = 0
        self.title_tag = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self._skip += 1
        elif tag == "meta":
            key = a.get("property") or a.get("name") or a.get("itemprop")
            if key and a.get("content"):
                self.meta.setdefault(key.lower(), a["content"].strip())
        elif tag == "title":
            self._in_title = True
        elif tag == "img":
            src = a.get("data-src") or a.get("data-original") or a.get("src") or ""
            if src and not src.startswith("data:"):
                # VnExpress carries the caption as HTML in an attribute of the <img>
                cap = strip_tags(a.get("data-component-caption") or "")
                self.figures.append({"src": src, "caption": cap})
        elif tag == "figcaption":
            self._in_caption += 1
            self._caption_buf = []

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1
        elif tag == "title":
            self._in_title = False
        elif tag == "figcaption" and self._in_caption:
            self._in_caption -= 1
            cap = " ".join(" ".join(self._caption_buf).split())
            # attach to the last image that has no caption yet
            for f in reversed(self.figures):
                if not f["caption"]:
                    f["caption"] = cap
                    break

    def handle_data(self, data):
        if self._skip:
            return
        if self._in_title:
            self.title_tag += data
        if self._in_caption:
            self._caption_buf.append(data)
        t = " ".join(data.split())
        if t:
            self.texts.append(t)


def strip_tags(fragment: str) -> str:
    """Plain text of an HTML fragment (attribute values are already unescaped by HTMLParser)."""
    if not fragment:
        return ""
    parts: list[str] = []
    p = HTMLParser(convert_charrefs=True)
    p.handle_data = parts.append
    p.feed(fragment)
    p.close()
    return " ".join(" ".join(parts).split())


def find_byline(texts: list[str], html: str) -> str:
    for i, t in enumerate(texts):
        if re.match(r"^By\s+\S", t):
            return t
        if t == "By" and i + 1 < len(texts):          # "By <a>Name</a>" -> two text nodes
            return "By " + texts[i + 1]
    m = re.search(r'"author"\s*:\s*\{[^{}]*?"name"\s*:\s*"([^"]+)"', html)   # JSON-LD fallback
    return f"By {m.group(1)}" if m else ""


def canonical_url(url: str) -> str:
    p = urlsplit(url.strip())
    host = p.netloc.lower().removeprefix("www.")
    return urlunsplit(("https", host, p.path.rstrip("/"), "", ""))


def parse_page(html: str, page_url: str) -> tuple[dict, list[str]]:
    warnings: list[str] = []
    p = PageParser()
    p.feed(html)
    m = p.meta
    target, seen_media = [], set()
    for f in p.figures:   # the same photo can be embedded twice (inline + slideshow): count it once
        base = f["src"].split("?", 1)[0]
        if CAPTION_MATCH in f["caption"].lower() and base not in seen_media:
            seen_media.add(base)
            target.append(f)
    if not target:
        warnings.append(f"no photo whose caption contains '{CAPTION_MATCH}'")
    elif len(target) > 1:
        warnings.append(f"{len(target)} photos match '{CAPTION_MATCH}'; the first is used")
    fig = target[0] if target else {"src": "", "caption": ""}
    byline = find_byline(p.texts, html)
    display = next((t for t in p.texts if re.search(r"\b20\d\d\s*\|\s*\d{1,2}:\d{2}\s*[ap]m\s*(PT|GMT)", t, re.I)), "")
    copyright_text = next((t for t in reversed(p.texts) if "©" in t or "copyright" in t.lower()), "") \
        or m.get("copyright", "")
    media_base = fig["src"].split("?", 1)[0]
    media_name = media_base.rsplit("/", 1)[-1]
    stamps = [int(x) for x in re.findall(r"(?<!\d)(1[6-9]\d{8})(?!\d)", media_name)]
    hints = [dt.datetime.fromtimestamp(s, dt.timezone.utc).isoformat() for s in stamps]
    item_id = re.search(r"-(\d{6,})\.html", page_url)
    for k, v in {"title": m.get("og:title") or p.title_tag.strip(), "published_meta": m.get("article:published_time")
                 or m.get("pubdate") or m.get("its_publication") or m.get("datepublished", ""), "byline": byline}.items():
        if not v:
            warnings.append(f"{k} not found")
    rec = {
        "title": (m.get("og:title") or p.title_tag).strip(),
        "byline": byline,
        "published_display": display,
        "published_meta": m.get("article:published_time") or m.get("pubdate") or m.get("its_publication")
                          or m.get("datepublished", ""),
        "caption": fig["caption"],
        "media_url": fig["src"],
        "media_url_base": media_base,
        "media_filename_unix_times_utc": hints,
        "media_filename_note": "Numbers in the file name read as Unix times; likely CMS upload/processing "
                               "times, NOT capture time. Hint only." if hints else "",
        "photo_credit": "",
        "copyright_text": copyright_text,
        "source_item_id": item_id.group(1) if item_id else "",
        "og_url": m.get("og:url", ""),
        "n_images_on_page": len(p.figures),
    }
    return rec, warnings


# --------------------------------------------------------------------------- io helpers
def now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def write_json_atomic(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def fetch(url: str, timeout: int) -> tuple[bytes, dict]:
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT.format(contact=os.environ.get("KRAKEN_CONTACT", "unset")),
        "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read()
        return body, {"http_status": r.status, "final_url": r.geturl(),
                      "content_type": r.headers.get("Content-Type", "")}


# --------------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--output", required=True, type=Path, help="metadata JSON for this run (must not exist)")
    ap.add_argument("--collection", required=True, type=Path, help="collection JSON (created if missing)")
    ap.add_argument("--run-log", required=True, type=Path, help="run log JSON for this run (must not exist)")
    ap.add_argument("--snapshot-dir", type=Path, default=None, help="where frozen HTML copies go "
                    "(default: <collection folder>/snapshots)")
    ap.add_argument("--timeout", type=int, default=20)
    ap.add_argument("--from-file", type=Path, help="parse a saved HTML file instead of fetching (offline test)")
    a = ap.parse_args(argv)

    for p in (a.output, a.run_log):
        if p.exists():
            print(f"Refusing to overwrite {p}. Use a new file name for each run.", file=sys.stderr)
            return 3

    log = {"collector": "collect_hue001.py", "collector_version": COLLECTOR_VERSION, "started_at": now(),
           "evidence_id": EVIDENCE_ID, "page_url": PAGE_URL, "mode": "file" if a.from_file else "http",
           "status": "", "collection_record_count": None, "record_appended": False, "snapshot_added": False,
           "warnings": [], "error": ""}
    try:
        if a.from_file:
            body, http = a.from_file.read_bytes(), {"http_status": None, "final_url": str(a.from_file),
                                                    "content_type": "text/html (local file)"}
        else:
            body, http = fetch(PAGE_URL, a.timeout)
        html = body.decode("utf-8", errors="replace")
        rec, warnings = parse_page(html, PAGE_URL)
    except Exception as exc:
        log.update(status="failed", error=f"{type(exc).__name__}: {exc}", finished_at=now())
        write_json_atomic(a.run_log, log)
        print(f"FAILED: {log['error']}", file=sys.stderr)
        return 2

    html_hash = sha256(body)
    snap_dir = a.snapshot_dir or a.collection.parent / "snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    snap_path = snap_dir / f"{html_hash}.html"
    if not snap_path.exists():
        snap_path.write_bytes(body)

    retrieved_at = now()
    meta = {"evidence_id": EVIDENCE_ID, "source_id": SOURCE_ID, "site_id": SITE_ID,
            "page_url": PAGE_URL, "canonical_url": canonical_url(PAGE_URL), "retrieved_at_utc": retrieved_at,
            **http, "html_sha256": html_hash, "html_snapshot": str(snap_path), **rec,
            "parser_warnings": warnings,
            "fixed_by_collector": {"capture_date": "", "capture_time": "", "camera_point": "", "footprint": "",
                                   "note": "Not in the source. Filled only by a human reviewer."}}
    write_json_atomic(a.output, meta)

    coll = json.loads(a.collection.read_text(encoding="utf-8")) if a.collection.exists() else \
        {"collection": "hue_single_case", "created_at": retrieved_at, "records": []}
    tracked = {k: meta.get(k, "") for k in TRACKED_FIELDS}
    keys = (EVIDENCE_ID, meta["canonical_url"], meta["source_item_id"])
    match = next((r for r in coll["records"]
                  if r["evidence_id"] == keys[0] or r["canonical_url"] == keys[1]
                  or (keys[2] and r["source_item_id"] == keys[2])), None)
    snapshot = {"retrieved_at_utc": retrieved_at, "html_sha256": html_hash, "metadata_file": str(a.output),
                "tracked": tracked}
    if match is None:
        coll["records"].append({"evidence_id": EVIDENCE_ID, "source_id": SOURCE_ID, "site_id": SITE_ID,
                                "canonical_url": keys[1], "source_item_id": keys[2], "needs_rereview": False,
                                "snapshots": [snapshot]})
        status, appended, snap_added = "new_record", True, True
    elif match["snapshots"][-1]["tracked"] == tracked:
        status, appended, snap_added = "duplicate", False, False
    else:
        changed = [k for k in TRACKED_FIELDS if match["snapshots"][-1]["tracked"].get(k) != tracked.get(k)]
        snapshot["changed_fields"] = changed
        match["snapshots"].append(snapshot)
        match["needs_rereview"] = True
        status, appended, snap_added = "source_changed", False, True
        warnings.append("tracked source fields changed: " + ", ".join(changed) + " -> re-review needed")
    if snap_added:
        coll["updated_at"] = retrieved_at
        write_json_atomic(a.collection, coll)

    log.update(status=status, collection_record_count=len(coll["records"]), record_appended=appended,
               snapshot_added=snap_added, warnings=warnings, html_sha256=html_hash, finished_at=now())
    write_json_atomic(a.run_log, log)
    print(f"{status}: records={len(coll['records'])} appended={appended} snapshot_added={snap_added}"
          + (f" warnings={warnings}" if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
