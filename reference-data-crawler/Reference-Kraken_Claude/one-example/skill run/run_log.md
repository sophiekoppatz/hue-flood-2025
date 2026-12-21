# Run log HUE-001 – 2026-12-21 run 1

| Field | Value |
|---|---|
| Skill | reference-kraken-hue 0.1.0 |
| Model | Claude Opus 5.5 (claude-opus-5-5), Claude Code desktop app |
| Tools available | PowerShell, Python 3.10.11 (requests, beautifulsoup4, lxml), WebSearch, built-in browser pane |
| Tools missing | pypdf (PDF bulletins could not be read); geopandas (no shapefile overlay) |
| Started / finished (UTC) | 2026-12-20T23:44Z / about 2026-12-21T00:30Z (local date 2026-12-21) |
| Run folder | `reference_kraken_runs/HUE-001/2026-12-21_run1/` |
| Crawler copy used | `hue_kraken_crawler/kraken_crawler/` (not the older copy under `hue-crawler/`) |
| Map predictions known during interpretation | No map predictions consulted. `06_map_check/` was not opened in this or earlier sessions. The analyst knew only that a CEMS product and an own S1 screen exist, plus the acquisition time |

## Inputs

| Input | Given | Value / reference |
|---|---|---|
| Research question | yes | Capture time of photo 1, and whether it shows the area covered by S1C 2025-10-26T22:43:02Z |
| Location / assessment unit | location yes, unit no | Nghênh Lương Đình (`nghenh-luong-dinh`); no pixel or polygon given |
| Observation period(s) | yes | 26–27 Oct 2025 (EVT-2025-10) |
| Sources or discovery request | yes | VnExpress page + existing HUE-001 files; one discovery round added |
| Target map, classes, acquisition | partly | Classes from the project config; acquisition time from `references/project_context.md`; footprint and map version missing |

Missing inputs and what can still be done: without an assessment unit and footprint, no
pixel-level overlap can be stated. Dates, sources and the depicted place were still checked.

## History (before this run)

- `hue_single_case_HUE-001/hue_single_case/`: case file, AI proposal (2026-12-13, photo not
  viewed), registers (status New, reviewers unknown), collector v0.1.1 runs 2026-12-13
  (`03_collection/outputs/run_2026-12-13_v011/`). Unchanged by this run.
- Crawler: ticket `HUEFL-EVT-2025-10-nghenh-luong-dinh` (awaiting_human_review), OBS-52ca8f95e6
  (basis visible, from a search snippet, no media URL), OBS-c40469e8d8 (repost, year unknown).
  No human decision. Unchanged by this run.
- Earlier note `hue_single_case_HUE-002/…` is a different case.

## Searches

| # | Time (UTC) | Tool | Query / URL | Result |
|---|---|---|---|---|
| 1 | 2026-12-20 23:47 | WebSearch (extended) | `Nghênh Lương Đình ngập sáng 27/10/2025` | No independent photo or time for the pavilion; VnExpress "Mưa lũ 2025 qua ảnh" (year review), VietnamPlus, Đà Nẵng portal (other city) |
| 2 | 23:47 | WebSearch | `Nghenh Luong Dinh flooded October 27 2025 Hue` | Only the VnExpress photo story mentions the pavilion; other stories give city-wide context |
| 3 | 23:47 | WebSearch | `mực nước sông Hương trạm Kim Long sáng 27/10/2025 báo động 3 giờ` | Summary mentions Kim Long 3.58 m at 07:00 (VTC morning article) and a peak of 5.05 m at 20:00 (NCHMF). **Snippet only**; not used as evidence |

## Sources opened

| # | URL | Method | HTTP / outcome | Retrieved (UTC) | Notes |
|---|---|---|---|---|---|
| 1 | e.vnexpress.net/…-4956219.html | collector `collect_hue001.py` v0.1.1 | 200, new_record, 0 warnings | 2026-12-20 23:44:28 | HTML sha256 318774bd…; frozen copy in `collector/snapshots/` |
| 2 | same | page fetch (python) | 200 | 23:46 | Caption ↔ file name mapping for all 8 photos |
| 3 | vnexpress.net/lu-bua-vay-do-thi-hue-4956023.html | page fetch | 200 | 23:44:45 | sha256 397b4fff…; photo 1 not in the article |
| 4 | baohatinh.vn/…-post298200.html | page fetch | 200 | 23:44:48 | sha256 e096caca…; published 10:39 +07; repost |
| 5 | vtcnews.vn/…-ar983420.html (morning) | page fetch | **523** | 23:46:06 | Not accessible |
| 6 | vneconomy.vn/…-bao-dong-iii.htm | page fetch | 200 | 23:46:06 | No gauge value for the morning |
| 7 | vtcnews.vn/…-ar983530.html | page fetch | 200 | 23:46:08 | Kim Long 4.68 m at 14:00 |
| 8 | kttv.gov.vn/upload/thuyvan{1,2}/2025/10/{26,27}/dbqg_lulu_*.pdf (18 guessed names) | page fetch | none found | ~23:50 | No bulletin at these names |
| 9 | vcdn1-vnexpress.vnecdn.net/…/1_1761530156-1761531920.jpg | browser | 401 | ~00:05 | Direct file needs a signed URL |
| 10 | e.vnexpress.net/…-4956219.html | browser (viewed in place) | 200 | ~00:06 | Visual check of photo 1; privacy notice closed with "×" (no consent given) |
| 11 | nominatim.openstreetmap.org (query "Nghênh Lương Đình, Huế") | API | 200 | ~00:20 | OSM way 239568224, 16.464798, 107.581398 |

## Commands and scripts

```
python ../hue_single_case_HUE-001/hue_single_case/03_collection/collect_hue001.py --output <run>/collector/metadata_1.json --collection <run>/collector/collection.json --run-log <run>/collector/run_1.json --timeout 20
-> new_record: records=1 appended=True snapshot_added=True (collector sha256 C05B1B3D…)
python scratchpad/hue001_pages.py <VI article> <repost>        -> metadata, text lines on the pavilion
python scratchpad/hue001_images.py <3 pages>                   -> file names, decoded Unix numbers
python scratchpad/hue001_captions.py                           -> EN caption per file; photo 1 absent from VI page
python scratchpad/hue001_gauge.py <3 gauge pages>              -> Kim Long 4.68 m 14:00; one page 523
python scratchpad/hue001_nchmf.py                              -> no bulletin found; pypdf missing
python -c "<NOAA sunrise equations, 16.4698 N 107.5786 E>"     -> sunrise 05:45 +07, civil dawn 05:22 +07
python -c "<Nominatim search>"                                 -> OSM way 239568224
python scratchpad/hue001_write_csv.py                          -> observations.csv (4 rows), evidence_register.csv (1 row)
python .claude/skills/reference-kraken-hue/scripts/check_case_outputs.py run <run>   -> see Format check
```

Scratchpad scripts are in the session scratchpad (temporary). Their logic is summarised above.

## Format check

`check_case_outputs.py run` on this folder (2026-12-21): **OK**, 0 errors, 0 warnings. Format only, not truth.

## Manual steps needed

- Human cross-review of photo 1 (part A/B of `HUE-001_cross_review.md`). The Claude visual
  check does not replace it.
- Camera point, viewing direction and depicted-area polygon (reviewer, using OSM / imagery).
- Kim Long gauge values for 05:00–07:00 on 27 Oct (official bulletin or the hue-flood-2025 repo).
- Assessment unit and acquisition footprint (`map_requirements`).
- Overlay on `Hue_Commune_2025.shp`.
- Optional: ask VnExpress for the original file with EXIF, and for permission if a local copy is
  needed.

## Untrusted instructions found in sources

None. Page text contained only news content, ads and a privacy notice.

## Limitations

- The photo was inspected by AI only. Its description may be wrong about direction and
  distances.
- The sunrise is computed for the city centre and does not allow for cloud. "Daylight" gives a
  lower bound only.
- The filename hint rests on one site's naming pattern (8 photos); not verified with VnExpress.
- One discovery round; no social media (not permitted without supplied exports).
- The 07:00 gauge value and the 20:00 peak come from search summaries only and are not used.
- `item_id` SRC-VTC-20251027-1655 is a new source ID; this source is not yet in the crawler ledger.

## Files written in this run

| File | SHA-256 (first 16) |
|---|---|
| case_report.md | 92DC5914D1DDC33E |
| observations.csv | 1E737C50EF3B8E2B |
| evidence_register.csv | 36847DD1097BEC7C |
| collector/metadata_1.json | 5CB089C01AE472B3 |
| collector/run_1.json | D3BC7696DF4D7EDE |
| collector/collection.json | 031B1181E563BC7A |
| collector/snapshots/318774bd….html | 318774BDCE564CD9 |
