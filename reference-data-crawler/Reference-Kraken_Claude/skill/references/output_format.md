# Output format

## Agreement status

The workflow and these common templates come from the Ukraine workshop material (handout of
14 Dec 2026, where the workflow and next milestone were still described as *proposed*) and the
Huế single-case files of 13 Dec 2026. **Sophie reported on 2026-12-21 that Ngoc has confirmed
the workflow and format.** The date of Ngoc's confirmation itself is not recorded. The original
files were not edited; this note is the record. The confirmation covers workflow and format,
not any individual evidence record.

## Templates and where they come from

The CSV templates hold only the header row, copied byte-for-byte (including a byte order mark
where the original has one). `scripts/check_case_outputs.py package` checks that they still match
the originals.

| Template | Original | Used for |
|---|---|---|
| `templates/observations.csv` | `kraken_crawler/data/observations.csv` (UTF-8 with BOM) | One row per observation |
| `templates/evidence_register.csv` | `hue_single_case/05_verification/evidence_register.csv` | One row per case (evidence item) |
| `templates/site_register.csv` | `hue_single_case/05_verification/site_register.csv` | One row per site |
| `templates/review_register.csv` | `hue_single_case/05_verification/review_register.csv` | One row per case review |
| `templates/source_catalogue.csv` | `hue_single_case/01_sources/source_catalogue.csv` (same columns as the Ukraine `source_catalogue.csv`) | One row per source |
| `templates/case_report.md` | Structure of `02_case/HUE-001_…md` plus conclusion and outcome | Readable report |
| `templates/cross_review.md` | `05_verification/HUE-001_cross_review.md` (translated) | Human review sheet |
| `templates/run_log.md` | New (process record, so the CSVs stay unchanged) | Run log |

## observations.csv

Columns: `obs_id,item_id,site_id,event_id,basis,observation_date,observation_time,date_note,proposed_label,evidence,media_url`

| Column | Rule |
|---|---|
| `obs_id` | `OBS-<CASE_ID>-<NN>` (e.g. `OBS-HUE-001-01`) for skill runs. Keep the same ID for the same observation in later runs. Older crawler IDs (`OBS-<hash>`) stay as they are; cite them in `evidence` or the report when a row repeats one |
| `item_id` | Crawler `ITM-…` ID if the item is in the ledger, otherwise the case `source_id` (e.g. `SRC-HUE-001`) |
| `site_id` | From `config/sites.json`; a new site gets a lowercase slug and a `site_register.csv` row |
| `event_id` | From the project events; blank if the date is unknown |
| `basis` | `visible` (media inspected, say by whom), `reported` (text or caption only), `measured`, `forecast` |
| `observation_date` | `YYYY-MM-DD`; `????-MM-DD` if the year is not stated; blank if unknown |
| `observation_time` | As precise as the source: `11:00`, `morning`, `night`, `by 11:00`; blank if unknown |
| `date_note` | How the date was derived, and any conflict |
| `proposed_label` | `flooded`, `visibly_dry`, or blank. Blank for forecasts and for weak evidence |
| `evidence` | Starts with the layer: `Caption claim:`, `Text claim:`, `Visible (inspected by …):`, `Gauge:`. Short paraphrase or a short quote |
| `media_url` | Exact media URL without resize parameters; blank for text-only evidence |

## Registers (single-case format)

Use the columns exactly as in the templates. Follow the conventions of the existing HUE-001 rows:

- `camera_point`, `footprint_ref`: `unknown` until established.
- `reviewer_1`, `review_date_1`, `reviewer_2`, `review_date_2`: `unknown` until a person reviews.
- `decision`: `New`. Allowed later: `New`, `Under review`, `Verified`, `Rejected`, `On hold`, set
  only by a named human.
- `lat`, `lon`, `geometry_wkt`, `spatial_uncertainty_m`, `observation_time`: blank when unknown.
- `admin_unit_checked`, `map_checked_after_review`, `needs_rereview`: `yes` / `no`.
- `status` in the evidence register: `New`.

## Missing values, in short

- Crawler files (`observations.csv`, ledger, `human_decisions.csv`): blank = unknown or not
  decided.
- Single-case registers: `unknown` for the fields above, blank for numbers and geometry.
- Never use `0`, `none` or `dry` for missing evidence. Never add a row for evidence that does not
  exist; describe the gap in the report.

## Process metadata

Model, tools, commands, searches, retrieval methods, inspection records and history go in
`run_log.md` and `case_report.md`. Proposed new columns go in
`references/schema_change_proposals.md`, not in the CSV files.
