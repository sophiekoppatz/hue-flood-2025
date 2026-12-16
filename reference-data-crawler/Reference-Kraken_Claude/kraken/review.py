"""Review table, unresolved cases and the human-decision template.

Nothing here decides a case. Every ticket leaves this step as 'awaiting_human_review'.
"""
from __future__ import annotations

from pathlib import Path

from .util import read_csv, write_csv

DECISION_FIELDS = ["ticket_id", "decision", "assessed_label", "observation_datetime_confirmed",
                   "lat", "lon", "geometry_wkt", "location_uncertainty_m", "map_fit_note",
                   "rejection_reason", "reviewer", "decided_at", "evidence_hash_at_decision"]
DECISIONS = {"verified", "rejected", "on_hold"}


def _question(t: dict, site: dict, obs: list[dict], items: dict) -> str:
    name = site["name"]
    dates = ", ".join(t["observation_dates"]) or "an unstated date"
    originals = [items[i] for i in t["item_ids"] if items[i]["is_repost"] == "no"]
    if t["label_conflict"] == "yes":
        return f"Sources give different labels for {name} during {t['event_id']}: which one holds, and at what time?"
    if site["kind"] == "area" and site["site_id"] == "hue-city-general":
        return f"The reports only say 'Huế City'. Which streets/wards should this case cover, or should it be rejected as too vague for map validation?"
    if site["kind"] == "gauge":
        return (f"{name} readings ({dates}) carry no flooded/dry label: keep them as timing context for the "
                f"peak, or drop them from the reference set?")
    if not t["proposed_label"]:
        bases = sorted({o["basis"] for o in obs})
        return (f"Only {'/'.join(bases)} evidence for {name} ({dates}); no flooded/dry label can be proposed. "
                f"Keep as context, or reject?")
    if t["label_strength"] != "visible":
        return (f"{name}: '{t['proposed_label']}' rests on text reports only ({dates}). Accept as reference, "
                f"or wait for a dated photo / CEMS product?")
    if not any(it.get("reuse_terms") for it in originals):
        return (f"{name}: photo evidence supports '{t['proposed_label']}' ({dates}), but reuse terms are unknown. "
                f"Is citing the URL (no image reuse) enough for your validation set?")
    return f"{name}: confirm '{t['proposed_label']}' at {dates} and set the point/polygon for map validation?"


def build_review(tickets, items_list, obs_list, sites, out_dir: Path, screened: list[dict], events: list[dict]):
    items = {it["item_id"]: it for it in items_list}
    site_by_id = {s["site_id"]: s for s in sites}
    obs_by_id = {o["obs_id"]: o for o in obs_list}
    rows = []
    for t in tickets:
        site = site_by_id[t["site_id"]]
        obs = [obs_by_id[i] for i in t["obs_ids"]]
        its = [items[i] for i in t["item_ids"]]
        originals = [i for i in its if i["is_repost"] == "no"]
        reposts = [i for i in items_list if i["original_item_id"] in {o["item_id"] for o in originals}
                   and i["is_repost"] == "yes"]
        evidence = [f"[{o['basis']}] {o.get('observation_date') or 'date not stated'}"
                    f"{(' ' + o['observation_time']) if o.get('observation_time') else ''}: {o['evidence']}"
                    for o in sorted(obs, key=lambda o: o.get('observation_date') or '9')]
        unknowns = []
        if not t["proposed_label"]:
            unknowns.append("label")
        if any(not o.get("observation_date") for o in obs):
            unknowns.append("observation date (some items)")
        if not any(o.get("observation_time") for o in obs):
            unknowns.append("observation time")
        unknowns.append("coordinates")
        if not any(i.get("reuse_terms") for i in originals):
            unknowns.append("reuse terms")
        rows.append({
            "ticket_id": t["ticket_id"], "event_id": t["event_id"], "site": site["name"], "site_kind": site["kind"],
            "proposed_label": t["proposed_label"], "label_basis": t["label_strength"],
            "observation_dates": t["observation_dates"],
            "evidence": evidence,
            "source_links": [i["url"] for i in originals],
            "publishers": sorted({i.get("publisher", "") for i in originals}),
            "publication_dates": [i.get("published_at", "") for i in originals],
            "retrieval_dates": sorted({i.get("retrieved_at", "") for i in its}),
            "reuse_terms": sorted({i.get("reuse_terms", "") for i in originals if i.get("reuse_terms")}),
            "linked_reposts": [i["url"] for i in reposts],
            "independent_sources": t["n_independent_sources"],
            "unknown": unknowns, "status": t["status"], "evidence_changed": t["evidence_changed"],
            "question": _question(t, site, obs, items),
        })
    fields = ["ticket_id", "event_id", "site", "site_kind", "proposed_label", "label_basis", "observation_dates",
              "evidence", "source_links", "publishers", "publication_dates", "retrieval_dates", "reuse_terms",
              "linked_reposts", "independent_sources", "unknown", "status", "evidence_changed", "question"]
    write_csv(out_dir / "review_table.csv", rows, fields)

    # unresolved: observations that cannot be tied to an event. Grouped into one case per
    # (site, candidate event) so the reviewer answers one question per open case.
    from collections import defaultdict
    from .util import event_for_date, stable_id
    groups = defaultdict(list)
    for o in obs_list:
        if o["event_id"]:
            continue
        it = items[o["item_id"]]
        cand = o.get("event_hint") or event_for_date((it.get("published_at") or "")[:10], events)
        groups[(o["site_id"], cand)].append(o)
    unresolved = []
    for (sid, cand), group in sorted(groups.items(), key=lambda kv: (kv[0][1] or "~", kv[0][0])):
        its = [items[o["item_id"]] for o in group]
        origs = [i for i in its if i["is_repost"] == "no"] or its
        labels = sorted({o.get("proposed_label", "") for o in group if o.get("proposed_label")})
        yearless = any((o.get("observation_date") or "").startswith("?") for o in group)
        specific = [o["question"] for o in group if o.get("question")]
        name = site_by_id[sid]["name"]
        if specific and len(group) == 1:
            q = specific[0]
        elif specific:
            q = specific[0] + f" (applies to {len(group)} related observations)"
        elif cand and yearless:
            dm = ", ".join(sorted({o["observation_date"][5:] for o in group if o.get("observation_date")}))
            q = (f"{len(group)} observation(s) at {name} give day/month {dm} but no year (likely {cand}): "
                 f"confirm the year from the original page?")
        elif cand:
            q = (f"{len(group)} observation(s) at {name} were published during {cand} but give no capture date: "
                 f"can a date be established (caption, EXIF, another source), or keep them as context only?")
        else:
            q = f"Which flood event and date do these observations at {name} belong to?"
        unresolved.append({
            "case_id": stable_id("UNRES", sid, cand), "kind": "undated_observations",
            "reason": "year not stated" if yearless else "observation date not stated",
            "site": name, "candidate_event": cand, "n_observations": len(group),
            "observation_date": " | ".join(sorted({o.get("observation_date", "") for o in group if o.get("observation_date")})),
            "proposed_label": " / ".join(labels),
            "evidence": [f"[{o['basis']}] {o['evidence']}" for o in group],
            "source_link": sorted({i["url"] for i in origs}), "publisher": sorted({i.get("publisher", "") for i in origs}),
            "published_at": sorted({i.get("published_at", "") for i in origs}),
            "retrieved_at": sorted({i.get("retrieved_at", "") for i in its}),
            "linked_reposts": sorted({i["url"] for i in its if i["is_repost"] == "yes"}),
            "question": q,
        })
    for s in screened:
        unresolved.append({"case_id": "SCREEN-" + s["item_id"][4:], "kind": "screened_item", "reason": s["screen_reason"],
                           "site": "", "candidate_event": "", "n_observations": 0,
                           "observation_date": "", "proposed_label": "", "evidence": s.get("summary", ""),
                           "source_link": s["url"], "publisher": s.get("publisher", ""),
                           "published_at": s.get("published_at", ""), "retrieved_at": s.get("retrieved_at", ""),
                           "question": s.get("question", "Confirm exclusion?")})
    write_csv(out_dir / "unresolved_cases.csv", unresolved,
              ["case_id", "kind", "reason", "site", "candidate_event", "n_observations", "observation_date",
               "proposed_label", "evidence", "source_link", "publisher", "published_at", "retrieved_at",
               "linked_reposts", "question"])

    dec_path = out_dir / "human_decisions.csv"
    existing = {r["ticket_id"]: r for r in read_csv(dec_path)}
    dec_rows = [existing.get(t["ticket_id"], {"ticket_id": t["ticket_id"]}) for t in tickets]
    write_csv(dec_path, dec_rows, DECISION_FIELDS)
    return rows, unresolved
