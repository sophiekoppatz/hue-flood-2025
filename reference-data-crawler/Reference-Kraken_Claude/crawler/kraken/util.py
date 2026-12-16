"""Shared helpers: stable IDs, URL canonicalisation, hashing, date handling."""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
                   "fbclid", "gclid", "igshid", "ref", "ref_src", "s", "t"}


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def canonical_url(url: str) -> str:
    """Lower-case host, drop tracking params, fragments, 'www.', 'amp.' and print views."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    host = parts.netloc.lower()
    for prefix in ("www.", "amp."):
        if host.startswith(prefix):
            host = host[len(prefix):]
    query = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() not in TRACKING_PARAMS]
    path = re.sub(r"/+$", "", parts.path) or "/"
    return urlunsplit(("https", host, path.lower(), urlencode(query), ""))


def stable_id(prefix: str, *parts: str, n: int = 10) -> str:
    h = hashlib.sha1("|".join(p or "" for p in parts).encode("utf-8")).hexdigest()[:n]
    return f"{prefix}-{h}"


def slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "").replace("đ", "d").replace("Đ", "D")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def average_hash(image_bytes: bytes, size: int = 8) -> str:
    """Perceptual hash (aHash) so resized/re-encoded reposts of the same photo match."""
    from io import BytesIO
    from PIL import Image
    img = Image.open(BytesIO(image_bytes)).convert("L").resize((size, size))
    px = list(img.getdata())
    avg = sum(px) / len(px)
    bits = "".join("1" if p >= avg else "0" for p in px)
    return f"{int(bits, 2):0{size * size // 4}x}"


def hamming_hex(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def title_key(title: str) -> str:
    """Normalised title used to spot reposts that copy a headline."""
    return " ".join(slug(title).split("-")[:12])


def read_json(path: Path, default=None):
    if not Path(path).exists():
        return default
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            out = {}
            for k in fields:
                v = r.get(k)
                if isinstance(v, list):
                    v = " | ".join(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in v)
                out[k] = "" if v is None else v
            w.writerow(out)


def read_csv(path: Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


# ---- dates -----------------------------------------------------------------
VI_DM = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?:/(\d{4}))?(?![\d/])")
EN_MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"], 1)}
EN_MD = re.compile(r"\b(" + "|".join(EN_MONTHS) + r")\s+(\d{1,2})(?:,?\s+(\d{4}))?", re.I)


def find_dates(text: str) -> list[dict]:
    """Return day/month(/year) mentions. Year stays None unless written in the text:
    the publication year is NOT silently used to date a scene."""
    out = []
    for d, m, y in VI_DM.findall(text or ""):
        d, m = int(d), int(m)
        if 1 <= d <= 31 and 1 <= m <= 12:
            out.append({"day": d, "month": m, "year": int(y) if y else None})
    for mon, d, y in EN_MD.findall(text or ""):
        out.append({"day": int(d), "month": EN_MONTHS[mon.lower()], "year": int(y) if y else None})
    return out


def event_for_date(date_str: str, events: list[dict]) -> str:
    if not date_str or len(date_str) < 10:
        return ""
    for e in events:
        if e["start"] <= date_str[:10] <= e["end"]:
            return e["event_id"]
    return ""
