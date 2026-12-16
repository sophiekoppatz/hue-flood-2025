"""Command line entry point.

  python -m kraken register   # catalogue -> config/sources.json
  python -m kraken access     # access check per source -> data/access_log.csv
  python -m kraken crawl      # feeds/API/sitemaps -> article pages -> data/raw_items.jsonl
  python -m kraken ingest seed/<file>.json   # add manually / tool-collected items
  python -m kraken build      # ledger, repost links, tickets, review table
  python -m kraken export     # only after human decisions in review/human_decisions.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import access, extract, fetch, ledger, register, review
from .export import ExportBlocked, export_verified
from .util import (now_utc, read_csv, read_json, read_jsonl, write_csv, write_json, write_jsonl)

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config"
DATA = ROOT / "data"
REVIEW = ROOT / "review"
CATALOG = ROOT.parent / "catalog_from_heterogeneous_sources"

ACCESS_FIELDS = ["source_id", "name", "url", "checked_at", "login_required", "collection_method",
                 "robots_allows", "http_status", "decision", "restriction", "fallback"]
ITEM_FIELDS = ["item_id", "url", "canonical_url", "publisher", "title", "author", "item_type", "language",
               "published_at", "retrieved_at", "collection_method", "source_id", "reuse_terms",
               "reuse_terms_evidence", "cluster_id", "is_repost", "original_item_id", "repost_reason",
               "repost_of_url", "media_count"]
OBS_FIELDS = ["obs_id", "item_id", "site_id", "event_id", "basis", "observation_date", "observation_time",
              "date_note", "proposed_label", "evidence", "media_url"]
TICKET_FIELDS = ["ticket_id", "project_id", "site_id", "event_id", "proposed_label", "label_conflict",
                 "label_strength", "observation_dates", "n_observations", "n_items", "n_independent_sources",
                 "item_ids", "obs_ids", "evidence_hash", "evidence_changed", "status"]


def cmd_register(a):
    rows = register.build_register(Path(a.catalog), CFG / "sources.json")
    print(f"{len(rows)} sources registered -> config/sources.json")


def cmd_access(a):
    sources = read_json(CFG / "sources.json", [])
    log = [access.check_source(s) for s in sources]
    write_csv(DATA / "access_log.csv", log, ACCESS_FIELDS)
    print({d: sum(1 for r in log if r["decision"] == d) for d in {r["decision"] for r in log}})


def cmd_crawl(a):
    project = read_json(CFG / "project_hue_floods.json")
    sites = read_json(CFG / "sites.json")["sites"]
    log = {r["source_id"]: r for r in read_csv(DATA / "access_log.csv")}
    sources = [s for s in read_json(CFG / "sources.json", []) if log.get(s["source_id"], {}).get("decision") == "allowed"]
    f = fetch.Fetcher()
    kw = project["relevance_keywords"]
    cands = []
    for s in sources:
        try:
            if "reliefweb" in s.get("url", ""):
                cands += fetch.discover_reliefweb(f, project["time_window"]["start"])
            for feed in s.get("feeds", []):
                if "reliefweb" not in feed:
                    cands += fetch.discover_from_feed(f, feed, kw)
            if a.sitemaps and s["group"] == "news_media":
                cands += fetch.discover_sitemap(f, s["url"], kw)
        except Exception as exc:
            print(f"  discovery failed for {s['name']}: {exc}", file=sys.stderr)
    cands = fetch.dedupe(cands)
    # seed items may lack canonical_url: derive it from url, as cmd_ingest does
    known = {r.get("canonical_url") or ledger.canonical_url(r["url"]) for r in read_jsonl(DATA / "raw_items.jsonl")}
    new = []
    for c in cands[: a.limit]:
        try:
            r = f.get(c["url"])
            it = extract.parse_html(r.text, c["url"])
        except Exception as exc:
            print(f"  fetch failed {c['url']}: {exc}", file=sys.stderr)
            continue
        if it["canonical_url"] in known:
            continue
        it.update(collection_method=f"crawler:{c['discovered_via']}", item_type="article", language="")
        it["item_id"] = ledger.stable_id("ITM", it["canonical_url"])
        it["observations"] = extract.draft_observations(it, sites)
        new.append(it)
    write_jsonl(DATA / "raw_items.jsonl", read_jsonl(DATA / "raw_items.jsonl") + new)
    print(f"{len(cands)} candidates, {len(new)} new items")


def cmd_ingest(a):
    seed = read_json(Path(a.seed))
    existing = read_jsonl(DATA / "raw_items.jsonl")
    known = {ledger.canonical_url(r["url"]) for r in existing}
    added = [it for it in seed["items"] if ledger.canonical_url(it["url"]) not in known]
    write_jsonl(DATA / "raw_items.jsonl", existing + added)
    # access notes recorded during manual / tool-based collection
    if seed.get("access_log"):
        log = {r["source_id"]: r for r in read_csv(DATA / "access_log.csv")}
        for r in seed["access_log"]:
            log[r["source_id"]] = r
        write_csv(DATA / "access_log.csv", list(log.values()), ACCESS_FIELDS)
    print(f"ingested {len(added)} new items ({len(seed['items']) - len(added)} already known)")


def cmd_build(a):
    project = read_json(CFG / "project_hue_floods.json")
    sites = read_json(CFG / "sites.json")["sites"]
    raw = read_jsonl(DATA / "raw_items.jsonl")
    screened = [r for r in raw if r.get("screen_reason")]
    items = ledger.prepare_items([r for r in raw if not r.get("screen_reason")], project["project_id"])
    screened = ledger.prepare_items(screened, project["project_id"])
    ledger.link_reposts(items)
    obs = ledger.prepare_observations(items, project["events"])
    previous = read_csv(DATA / "tickets.csv")
    tickets = ledger.build_tickets(items, obs, project["project_id"], previous)
    for it in items:
        it["media_count"] = len(it["media"])
    write_jsonl(DATA / "evidence_ledger.jsonl", [{k: v for k, v in it.items() if k != "observations"} for it in items])
    write_csv(DATA / "evidence_ledger.csv", items, ITEM_FIELDS)
    write_csv(DATA / "observations.csv", obs, OBS_FIELDS)
    write_csv(DATA / "tickets.csv", tickets, TICKET_FIELDS)
    write_json(DATA / "tickets.json", tickets)
    rows, unresolved = review.build_review(tickets, items, obs, sites, REVIEW, screened, project["events"])
    print(f"{len(items)} items ({sum(i['is_repost'] == 'yes' for i in items)} reposts), {len(obs)} observations, "
          f"{len(tickets)} tickets, {len(unresolved)} unresolved cases")


def cmd_export(a):
    project = read_json(CFG / "project_hue_floods.json")
    tickets = read_json(DATA / "tickets.json", [])
    try:
        res = export_verified(project, tickets, REVIEW / "human_decisions.csv", ROOT / "export")
    except ExportBlocked as exc:
        print(f"EXPORT BLOCKED: {exc}")
        sys.exit(2)
    print(res)


def main(argv=None):
    p = argparse.ArgumentParser(prog="kraken")
    sp = p.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("register"); r.add_argument("--catalog", default=str(CATALOG)); r.set_defaults(fn=cmd_register)
    sp.add_parser("access").set_defaults(fn=cmd_access)
    c = sp.add_parser("crawl"); c.add_argument("--limit", type=int, default=300)
    c.add_argument("--sitemaps", action="store_true"); c.set_defaults(fn=cmd_crawl)
    i = sp.add_parser("ingest"); i.add_argument("seed"); i.set_defaults(fn=cmd_ingest)
    sp.add_parser("build").set_defaults(fn=cmd_build)
    sp.add_parser("export").set_defaults(fn=cmd_export)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
