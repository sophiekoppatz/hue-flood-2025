"""Kraken Python checks: Previous records -> Link reposts -> Create or update tickets.

* Evidence ledger: every collected item with stable ID and full provenance.
* Repost linking: same item URL (print/gallery/amp variants), declared syndication,
  identical headline across outlets, or near-identical media hash.
* Tickets: exactly one per (project, site, event). Recomputed on every run; a ticket whose
  evidence changed is flagged so an earlier human decision is re-checked.
"""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict

from .util import canonical_url, event_for_date, hamming_hex, stable_id, title_key

URL_VARIANTS = [
    # (pattern, key template) - same story served under several paths
    (re.compile(r"dtinews\.dantri\.com\.vn/(?:print/|.*-)(\d{17})"), "dtinews:{0}"),
    (re.compile(r"vietnamnews\.vn/(?:gallery|society|video)/(\d+)/"), "vietnamnews:{0}"),
    (re.compile(r"jems\.com/(?:\?p=222482|news/vietnam-mobilizes-rescue-forces)"), "jems:ap-2026-10"),
]


def story_key(url: str) -> str:
    cu = canonical_url(url)
    for pat, tpl in URL_VARIANTS:
        m = pat.search(cu)
        if m:
            return tpl.format(*m.groups())
    return cu


def prepare_items(raw_items: list[dict], project_id: str) -> list[dict]:
    items = []
    for r in raw_items:
        it = dict(r)
        it["canonical_url"] = canonical_url(it["url"])
        it["item_id"] = stable_id("ITM", it["canonical_url"])
        it["project_id"] = project_id
        it.setdefault("repost_of_url", "")
        it.setdefault("media", [])
        items.append(it)
    return items


def link_reposts(items: list[dict]) -> None:
    """Sets it['cluster_id'], it['is_repost'], it['repost_reason']. The original is the
    declared source, else the earliest published item in the cluster."""
    parent = {it["item_id"]: it["item_id"] for it in items}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    reasons = defaultdict(set)
    by_story, by_title, by_url = defaultdict(list), defaultdict(list), {}
    for it in items:
        by_story[story_key(it["url"])].append(it)
        by_url[it["canonical_url"]] = it
        if it.get("title"):
            by_title[title_key(it["title"])].append(it)
    for group, why in [(by_story, "same story URL variant"), (by_title, "identical headline")]:
        for members in group.values():
            for m in members[1:]:
                union(m["item_id"], members[0]["item_id"])
                reasons[m["item_id"]].add(why)
                reasons[members[0]["item_id"]].add(why)
    for it in items:
        src = canonical_url(it.get("repost_of_url", ""))
        if src and src in by_url:
            union(it["item_id"], by_url[src]["item_id"])
            reasons[it["item_id"]].add("declared repost/syndication")
    # media hash (only when images were downloaded and hashed)
    hashed = [(it, m["ahash"]) for it in items for m in it["media"] if m.get("ahash")]
    for i in range(len(hashed)):
        for j in range(i + 1, len(hashed)):
            if hashed[i][0] is not hashed[j][0] and hamming_hex(hashed[i][1], hashed[j][1]) <= 6:
                union(hashed[i][0]["item_id"], hashed[j][0]["item_id"])
                reasons[hashed[i][0]["item_id"]].add("near-identical image hash")
                reasons[hashed[j][0]["item_id"]].add("near-identical image hash")

    clusters = defaultdict(list)
    for it in items:
        clusters[find(it["item_id"])].append(it)
    for members in clusters.values():
        declared = [m for m in members if not m.get("repost_of_url")]
        pool = declared or members
        original = sorted(pool, key=lambda m: (m.get("published_at") or "9999", m["item_id"]))[0]
        cid = stable_id("CLU", *sorted(m["item_id"] for m in members))
        for m in members:
            m["cluster_id"] = cid
            m["is_repost"] = "yes" if (m is not original and len(members) > 1) else "no"
            m["original_item_id"] = original["item_id"]
            m["repost_reason"] = sorted(reasons.get(m["item_id"], []))


def prepare_observations(items: list[dict], events: list[dict]) -> list[dict]:
    obs = []
    for it in items:
        for o in it.get("observations", []):
            row = dict(o)
            row["item_id"] = it["item_id"]
            row["obs_id"] = stable_id("OBS", it["item_id"], o["site_id"], o.get("observation_date", ""),
                                      o.get("evidence", "")[:80])
            d = row.get("observation_date", "")
            row["event_id"] = "" if (not d or d.startswith("?")) else event_for_date(d, events)
            if not row.get("event_id") and row.get("event_hint"):
                row["event_id"] = row["event_hint"] if row.get("event_hint_confirmed") else ""
            obs.append(row)
    return obs


def _evidence_hash(obs_rows: list[dict]) -> str:
    key = "|".join(sorted(f"{o['obs_id']}:{o.get('proposed_label','')}:{o.get('basis','')}" for o in obs_rows))
    return hashlib.sha1(key.encode()).hexdigest()[:12]


def build_tickets(items: list[dict], obs: list[dict], project_id: str, previous: list[dict]) -> list[dict]:
    it_by_id = {it["item_id"]: it for it in items}
    prev = {p["ticket_id"]: p for p in previous}
    groups = defaultdict(list)
    for o in obs:
        if o["event_id"] and o["site_id"]:
            groups[(o["site_id"], o["event_id"])].append(o)
    tickets = []
    for (site, event), rows in sorted(groups.items()):
        tid = f"HUEFL-{event}-{site}"
        labels = {o["proposed_label"] for o in rows if o["basis"] in ("visible", "reported") and o.get("proposed_label")}
        visible = [o for o in rows if o["basis"] == "visible" and o.get("proposed_label")]
        label = labels.pop() if len(labels) == 1 else ""
        conflict = "yes" if len({o["proposed_label"] for o in rows if o.get("proposed_label")}) > 1 else "no"
        dated = sorted(o["observation_date"] + (" " + o["observation_time"] if o.get("observation_time") else "")
                       for o in rows if o.get("observation_date"))
        item_ids = sorted({o["item_id"] for o in rows})
        clusters = {it_by_id[i]["cluster_id"] for i in item_ids}
        independent = len(clusters)
        ev_hash = _evidence_hash(rows)
        p = prev.get(tid, {})
        changed = "yes" if p and p.get("evidence_hash") != ev_hash else ("new" if not p else "no")
        tickets.append({
            "ticket_id": tid, "project_id": project_id, "site_id": site, "event_id": event,
            "proposed_label": label, "label_conflict": conflict,
            "label_strength": ("visible" if visible else "reported only") if label else "",
            "observation_dates": sorted(set(dated)),
            "n_observations": len(rows), "n_items": len(item_ids), "n_independent_sources": independent,
            "item_ids": item_ids, "obs_ids": sorted(o["obs_id"] for o in rows),
            "evidence_hash": ev_hash, "evidence_changed": changed,
            "status": "awaiting_human_review" if changed != "no" else p.get("status", "awaiting_human_review"),
        })
    return tickets
