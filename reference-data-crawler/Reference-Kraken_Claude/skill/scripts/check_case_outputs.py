#!/usr/bin/env python3
"""Format checks for the reference-kraken-hue skill (Python 3.9+, standard library only).

  python check_case_outputs.py package          # templates still match the shared originals, links resolve
  python check_case_outputs.py run <run_folder> # outputs of one case run follow the common format
  python check_case_outputs.py selftest         # checks the checker on synthetic good/bad run folders

These checks test structure and conventions only. They cannot tell whether a date, place or
label is true; that is the human reviewer's job. Exit code: 0 ok, 1 errors found, 2 setup problem.
"""
from __future__ import annotations

import csv
import io
import re
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
PROJECT = SKILL.parents[2]          # hue_kraken_crawler/
BASE = PROJECT.parent               # folder that holds the crawler and the single-case folders
TEMPLATES = SKILL / "templates"

ORIGINALS = {
    "observations.csv": PROJECT / "kraken_crawler/data/observations.csv",
    "evidence_register.csv": BASE / "hue_single_case_HUE-001/hue_single_case/05_verification/evidence_register.csv",
    "site_register.csv": BASE / "hue_single_case_HUE-001/hue_single_case/05_verification/site_register.csv",
    "review_register.csv": BASE / "hue_single_case_HUE-001/hue_single_case/05_verification/review_register.csv",
    "source_catalogue.csv": BASE / "hue_single_case_HUE-001/hue_single_case/01_sources/source_catalogue.csv",
}
UKRAINE_CATALOGUE = BASE / "workflow_ngoc/20261214_Ukraine_Reference_Data_Workshop/source_catalogue.csv"

BASIS = {"visible", "reported", "measured", "forecast"}
LABELS = {"", "flooded", "visibly_dry"}
DECISIONS = {"New", "Under review", "Verified", "Rejected", "On hold"}
OUTCOMES = ("supported", "contradictory", "insufficient evidence")
OBS_ID = re.compile(r"^OBS-[A-Z]{2,}-\d{3}-\d{2,}$")
OBS_ID_HISTORICAL = re.compile(r"^OBS-[0-9a-f]{10}$")
DATE = re.compile(r"^(\d{4}|\?{4})-\d{2}-\d{2}$")
VISIBLE_PREFIX = "Visible (inspected by"


def header_of(path: Path) -> tuple[str, bool]:
    raw = path.read_bytes()
    return raw.decode("utf-8-sig").splitlines()[0].strip(), raw.startswith(b"\xef\xbb\xbf")


def read_rows(path: Path) -> tuple[list[str], list[dict]]:
    text = path.read_bytes().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    rows = list(reader)
    return list(reader.fieldnames or []), rows


# ------------------------------------------------------------------ package
def check_package() -> list[str]:
    errors: list[str] = []
    for name, original in ORIGINALS.items():
        tpl = TEMPLATES / name
        if not tpl.exists():
            errors.append(f"template missing: {name}")
            continue
        if not original.exists():
            errors.append(f"original not found (cannot compare): {original}")
            continue
        (th, tbom), (oh, obom) = header_of(tpl), header_of(original)
        if th != oh:
            errors.append(f"{name}: header differs from {original}")
        if tbom != obom:
            errors.append(f"{name}: byte order mark differs from original")
        if len(tpl.read_text(encoding="utf-8-sig").splitlines()) != 1:
            errors.append(f"{name}: template should hold the header row only")
    if UKRAINE_CATALOGUE.exists() and header_of(UKRAINE_CATALOGUE)[0] != header_of(TEMPLATES / "source_catalogue.csv")[0]:
        errors.append("source_catalogue.csv: columns differ from the Ukraine workshop catalogue")

    skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", skill_md, re.S)
    if not m:
        errors.append("SKILL.md: YAML front matter missing")
    else:
        fm = m.group(1)
        name = re.search(r"^name:\s*(\S+)", fm, re.M)
        if not name or name.group(1) != SKILL.name:
            errors.append("SKILL.md: name does not match the folder name")
        if not re.search(r"^description:\s*\S", fm, re.M):
            errors.append("SKILL.md: description missing")
    if len(skill_md.splitlines()) > 500:
        errors.append("SKILL.md: longer than 500 lines")
    for ref in sorted(set(re.findall(r"`((?:references|templates|scripts)/[\w./-]+)`", skill_md))):
        if not (SKILL / ref).exists():
            errors.append(f"SKILL.md links to a missing file: {ref}")
    for md in list((SKILL / "references").glob("*.md")) + list(TEMPLATES.glob("*.md")):
        for ref in re.findall(r"`((?:\.\./)?(?:references|templates|scripts)/[\w./-]+)`", md.read_text(encoding="utf-8")):
            target = (md.parent / ref) if ref.startswith("../") else SKILL / ref
            if not target.exists():
                errors.append(f"{md.relative_to(SKILL)} links to a missing file: {ref}")
    if not (SKILL / "scripts/kraken_pilot.py").exists():
        errors.append("scripts/kraken_pilot.py missing")
    return errors


# ------------------------------------------------------------------ run folder
def check_run(folder: Path) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for required in ("case_report.md", "run_log.md", "observations.csv"):
        if not (folder / required).exists():
            errors.append(f"missing {required}")
    if errors:
        return errors, warnings

    tpl_header = header_of(TEMPLATES / "observations.csv")[0].split(",")
    fields, rows = read_rows(folder / "observations.csv")
    if fields != tpl_header:
        errors.append("observations.csv: columns differ from the shared template")
        return errors, warnings
    seen = set()
    for i, r in enumerate(rows, start=2):
        where = f"observations.csv line {i}"
        oid = r["obs_id"].strip()
        if not (OBS_ID.match(oid) or OBS_ID_HISTORICAL.match(oid)):
            errors.append(f"{where}: obs_id '{oid}' is not OBS-<CASE_ID>-<NN>")
        if oid in seen:
            errors.append(f"{where}: duplicate obs_id {oid}")
        seen.add(oid)
        for col in ("item_id", "site_id", "evidence"):
            if not r[col].strip():
                errors.append(f"{where}: {col} is empty")
        if r["basis"] not in BASIS:
            errors.append(f"{where}: basis '{r['basis']}' not in {sorted(BASIS)}")
        if r["proposed_label"] not in LABELS:
            errors.append(f"{where}: proposed_label '{r['proposed_label']}' not allowed")
        if r["basis"] == "forecast" and r["proposed_label"]:
            errors.append(f"{where}: a forecast must not carry a label")
        d = r["observation_date"].strip()
        if d and not DATE.match(d):
            errors.append(f"{where}: observation_date '{d}' is not YYYY-MM-DD or ????-MM-DD")
        if not d and r["event_id"].strip():
            errors.append(f"{where}: event_id set although the observation date is unknown")
        if r["proposed_label"] and not d:
            errors.append(f"{where}: label proposed without an observation date")
        if r["basis"] == "visible" and not r["evidence"].startswith(VISIBLE_PREFIX):
            errors.append(f"{where}: basis 'visible' needs evidence starting '{VISIBLE_PREFIX} …)'")
        if d.startswith("????") and not r["date_note"].strip():
            warnings.append(f"{where}: year unknown but date_note is empty")

    for name in ("evidence_register.csv", "site_register.csv", "review_register.csv", "source_catalogue.csv"):
        p = folder / name
        if not p.exists():
            continue
        f, reg_rows = read_rows(p)
        if f != header_of(TEMPLATES / name)[0].split(","):
            errors.append(f"{name}: columns differ from the shared template")
            continue
        if name == "review_register.csv":
            for i, r in enumerate(reg_rows, start=2):
                if r["decision"] not in DECISIONS:
                    errors.append(f"{name} line {i}: decision '{r['decision']}' not allowed")
                if r["decision"] != "New" and r["reviewer_1"] in ("", "unknown"):
                    errors.append(f"{name} line {i}: decision '{r['decision']}' without a named reviewer")

    report = (folder / "case_report.md").read_text(encoding="utf-8")
    outcome = re.search(r"\*\*Outcome:\*\*\s*([^,\n]+)", report)
    if not outcome or outcome.group(1).strip().lower() not in OUTCOMES:
        errors.append(f"case_report.md: Outcome must be one of {OUTCOMES}")
    if "Map predictions consulted" not in report:
        errors.append("case_report.md: disclosure of map predictions missing")
    for name in ("case_report.md", "run_log.md"):
        left = re.findall(r"<(?:CASE_ID|YYYY-MM-DD|version|model|run folder)>", (folder / name).read_text(encoding="utf-8"))
        if left:
            warnings.append(f"{name}: unfilled placeholders {sorted(set(left))}")
    log = (folder / "run_log.md").read_text(encoding="utf-8")
    if not re.search(r"\|\s*Skill\s*\|\s*reference-kraken-hue \S+", log):
        errors.append("run_log.md: skill version not recorded")
    return errors, warnings


# ------------------------------------------------------------------ self-test
def _write_run(folder: Path, obs_rows: list[str], outcome: str = "insufficient evidence", decision: str = "New") -> None:
    folder.mkdir(parents=True)
    head = (TEMPLATES / "observations.csv").read_text(encoding="utf-8-sig")
    (folder / "observations.csv").write_text(head + "".join(r + "\n" for r in obs_rows), encoding="utf-8-sig")
    (folder / "case_report.md").write_text(
        f"# T\nMap predictions consulted before this interpretation: no.\n\n**Outcome:** {outcome}, for x.\n", encoding="utf-8")
    (folder / "run_log.md").write_text("| Skill | reference-kraken-hue 0.1.0 |\n", encoding="utf-8")
    rev = (TEMPLATES / "review_register.csv").read_text(encoding="utf-8")
    (folder / "review_register.csv").write_text(
        rev + f"REV-T-001,T-001,site,EVT-2025-10,{decision},,,unknown,unknown,unknown,unknown,,no,no,\n", encoding="utf-8")


def selftest() -> list[str]:
    good = ['OBS-HUE-001-01,SRC-HUE-001,nghenh-luong-dinh,EVT-2025-10,reported,2025-10-27,morning,"Monday + publication 27 Oct 2025",flooded,"Caption claim: pavilion flooded 0.5 m on Monday morning",https://example.org/1.jpg',
            'OBS-HUE-001-02,SRC-HUE-001,gauge-huong-unnamed,,forecast,,,,,"Text claim: river expected to rise",']
    bad_cases = {
        "visible without inspector": ['OBS-HUE-001-01,SRC-HUE-001,s,EVT-2025-10,visible,2025-10-27,morning,,flooded,"Caption: water",'],
        "forecast with label": ['OBS-HUE-001-01,SRC-HUE-001,s,,forecast,2025-10-27,,,flooded,"Text claim: warning",'],
        "label without date": ['OBS-HUE-001-01,SRC-HUE-001,s,,reported,,,,flooded,"Text claim: flooded",'],
        "bad date": ['OBS-HUE-001-01,SRC-HUE-001,s,EVT-2025-10,reported,27.10.2025,,,flooded,"Text claim: x",'],
        "duplicate id": [good[0], good[0]],
        "event without date": ['OBS-HUE-001-01,SRC-HUE-001,s,EVT-2025-10,reported,,,,,"Text claim: x",'],
        "bad label": ['OBS-HUE-001-01,SRC-HUE-001,s,EVT-2025-10,reported,2025-10-27,,,dry,"Text claim: x",'],
    }
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        _write_run(t / "good", good)
        e, _ = check_run(t / "good")
        if e:
            problems.append(f"good run rejected: {e}")
        for i, (label, rows) in enumerate(bad_cases.items()):
            _write_run(t / f"bad{i}", rows)
            if not check_run(t / f"bad{i}")[0]:
                problems.append(f"bad run accepted: {label}")
        _write_run(t / "badoutcome", good, outcome="probably flooded")
        if not check_run(t / "badoutcome")[0]:
            problems.append("bad run accepted: outcome word")
        _write_run(t / "baddecision", good, decision="Verified")
        if not check_run(t / "baddecision")[0]:
            problems.append("bad run accepted: Verified without reviewer")
    print(f"selftest: 1 good and {len(bad_cases) + 2} bad synthetic runs checked")
    return problems


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("package", "run", "selftest") or (argv[0] == "run" and len(argv) != 2):
        print(__doc__)
        return 2
    if argv[0] == "package":
        errors, warnings = check_package(), []
    elif argv[0] == "selftest":
        errors, warnings = selftest(), []
    else:
        folder = Path(argv[1])
        if not folder.is_dir():
            print(f"not a folder: {folder}")
            return 2
        errors, warnings = check_run(folder)
    for w in warnings:
        print("WARNING", w)
    for e in errors:
        print("ERROR", e)
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
