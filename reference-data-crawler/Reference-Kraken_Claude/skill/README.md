# reference-kraken-hue – README

A Claude Code skill that checks flood evidence for Huế (photos, articles, posts, reports) and
turns it into traceable observations for human review. Version 0.1.0, 2026-12-21.

## Workflow

Find sources → check dates and locations → separate caption claims from visible observations →
propose an interpretation → flag gaps for human review.

Ngoc has confirmed the workflow and the output format, as reported by Sophie on 2026-12-21.
Each evidence record still needs human review.

## How to use it

Open Claude Code in `hue_kraken_crawler`. Name the skill or simply describe the task:

> Use the reference-kraken-hue skill on HUE-001. Question: when was the photo taken, and does it
> match the Sentinel-1 acquisition of 27 Oct 2025, 05:43 +07? Don't open 06_map_check.

Each run writes to a new folder `../reference_kraken_runs/<CASE_ID>/<date>_run<N>/`.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | Main instructions: inputs, the five steps, outputs, rules |
| `references/workflow.md` | Detailed checks for each step |
| `references/project_context.md` | Huế facts: folders, classes, events, satellite time, case status |
| `references/output_format.md` | Column rules, IDs, missing values, agreement status |
| `references/schema_change_proposals.md` | Suggested new columns (not applied) |
| `templates/` | Shared templates (same columns as the originals), report, run log, cross-review sheet |
| `scripts/check_case_outputs.py` | Format checker: `package`, `run <folder>`, `selftest` |
| `scripts/kraken_pilot.py` | Supervisor's pilot script, unchanged copy |

## Outputs of a run

- `case_report.md`: conclusion (*supported* / *contradictory* / *insufficient evidence*),
  time and place tables, open questions
- `observations.csv`: one row per observation, IDs like `OBS-HUE-001-01`
- `run_log.md`: searches, sources, commands, limitations
- optional register rows (evidence / site / review)

## Rules in short

- Keep publication time apart from capture time; never invent an exact time.
- Camera position is not the area shown in the photo.
- Reading a caption is not looking at the photo. Always say who inspected the image.
- Don't open map predictions before the interpretation is written.
- Decisions stay `New` until a named person decides.
- No scraping of social media. Rights-reserved media stay link-only.

## Checks done (2026-12-21)

- Package check: OK
- Checker self-test: OK (1 good and 9 bad test runs)
- `kraken_pilot.py`: offline check and crawler audit passed
- First real run: HUE-001, see `reference_kraken_runs/HUE-001/2026-12-21_run1/`

## Limitations

- Tested on one real case only.
- `observations.csv` has no `case_id` column yet (see the schema proposals).
- Map requirements (assessment unit, footprint) are still empty in the project config.
- The checker tests format only, not truth.
