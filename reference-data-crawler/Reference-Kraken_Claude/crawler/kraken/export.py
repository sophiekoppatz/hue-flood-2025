"""Results step. Exports ONLY tickets a human marked 'verified', whose evidence has not changed
since the decision, with a confirmed label, time and geometry, and only after the project's
map requirements (assessment unit, acquisition interval, legend version) are filled in."""
from __future__ import annotations

from pathlib import Path

from .review import DECISIONS
from .util import read_csv, write_csv


class ExportBlocked(RuntimeError):
    pass


def export_verified(project: dict, tickets: list[dict], decisions_path: Path, out_dir: Path) -> dict:
    req = project.get("map_requirements", {})
    missing_req = [k for k in ("assessment_unit", "acquisition_interval", "legend_version") if not req.get(k)]
    if missing_req:
        raise ExportBlocked(f"Map requirements not set in project config: {', '.join(missing_req)}")
    decisions = read_csv(decisions_path)
    if not any(d.get("decision") for d in decisions):
        raise ExportBlocked("No human decisions recorded in human_decisions.csv - nothing is exported.")
    tix = {t["ticket_id"]: t for t in tickets}
    verified, rejected, on_hold, problems = [], [], [], []
    for d in decisions:
        dec = (d.get("decision") or "").strip().lower()
        if not dec:
            continue
        if dec not in DECISIONS:
            problems.append(f"{d['ticket_id']}: unknown decision '{dec}'")
            continue
        t = tix.get(d["ticket_id"])
        if t is None:
            problems.append(f"{d['ticket_id']}: ticket no longer exists")
            continue
        if d.get("evidence_hash_at_decision") and d["evidence_hash_at_decision"] != t["evidence_hash"]:
            problems.append(f"{d['ticket_id']}: evidence changed after the decision - re-review needed")
            continue
        if dec == "verified":
            need = [k for k in ("assessed_label", "observation_datetime_confirmed") if not d.get(k)]
            if not (d.get("geometry_wkt") or (d.get("lat") and d.get("lon"))):
                need.append("lat/lon or geometry_wkt")
            if need:
                problems.append(f"{d['ticket_id']}: verified but missing {', '.join(need)}")
                continue
            verified.append({**d, "project_id": t["project_id"], "event_id": t["event_id"], "site_id": t["site_id"],
                             "item_ids": t["item_ids"], "legend_version": req["legend_version"],
                             "assessment_unit": req["assessment_unit"]})
        elif dec == "rejected":
            rejected.append({"ticket_id": d["ticket_id"], "item_ids": t["item_ids"],
                             "rejection_reason": d.get("rejection_reason", "")})
        else:
            on_hold.append({"ticket_id": d["ticket_id"], "note": d.get("map_fit_note", "")})
    out_dir.mkdir(parents=True, exist_ok=True)
    pid = project["project_id"]
    vf = ["ticket_id", "project_id", "event_id", "site_id", "assessed_label", "observation_datetime_confirmed",
          "lat", "lon", "geometry_wkt", "location_uncertainty_m", "assessment_unit", "legend_version",
          "item_ids", "reviewer", "decided_at", "map_fit_note"]
    write_csv(out_dir / f"{pid}_verified.csv", verified, vf)
    write_csv(out_dir / f"{pid}_rejected.csv", rejected, ["ticket_id", "item_ids", "rejection_reason"])
    write_csv(out_dir / f"{pid}_on_hold.csv", on_hold, ["ticket_id", "note"])
    gpkg = ""
    try:  # optional GeoPackage
        import geopandas as gpd
        from shapely import wkt
        from shapely.geometry import Point
        geoms = [wkt.loads(v["geometry_wkt"]) if v.get("geometry_wkt") else Point(float(v["lon"]), float(v["lat"]))
                 for v in verified]
        if verified:
            gdf = gpd.GeoDataFrame([{k: (";".join(v[k]) if isinstance(v.get(k), list) else v.get(k)) for k in vf}
                                    for v in verified], geometry=geoms, crs="EPSG:4326")
            gpkg = str(out_dir / f"{pid}_verified.gpkg")
            gdf.to_file(gpkg, layer="reference_points", driver="GPKG")
    except ImportError:
        pass
    return {"verified": len(verified), "rejected": len(rejected), "on_hold": len(on_hold),
            "problems": problems, "gpkg": gpkg}
