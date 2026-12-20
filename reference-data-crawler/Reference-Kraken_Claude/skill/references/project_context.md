# Project context – Huế floods

Facts as recorded in the project files up to 2026-12-21. Check them against the files before
relying on them; they can change.

## Where things are (relative to the crawler project root `hue_kraken_crawler/`)

| What | Path |
|---|---|
| Crawler code and shared ledger | `kraken_crawler/` (`data/`, `review/`, `config/`) |
| Project config: classes, events, keywords | `kraken_crawler/config/project_hue_floods.json` |
| Site gazetteer (no coordinates on purpose) | `kraken_crawler/config/sites.json` |
| Simple source list (30 sources, access status 2026-12-13) | `kraken_crawler/sources_overview.csv` |
| Source catalogue given by Sophie | `../catalog_from_heterogeneous_sources.txt` |
| Supervisor's workflow diagram | `../Reference-Kraken.pdf` |
| Ukraine workshop (common format origin) | `../workflow_ngoc/20261214_Ukraine_Reference_Data_Workshop/` |
| HUE-001 single case (registers, collector, sealed map check) | `../hue_single_case_HUE-001/hue_single_case/` |
| HUE-002 case note | `../hue_single_case_HUE-002/` |
| New run outputs from this skill | `../reference_kraken_runs/<CASE_ID>/` |

There is an older copy of the crawler under `../hue-crawler/hue_kraken_crawler/`. Use the one
above unless the user says otherwise, and name the copy you used in the run log.

## Classes and evidence basis (from the project config)

- `flooded`: floodwater visible (photo/video) or explicitly reported at the named site at a
  stated time.
- `visibly_dry`: the site is shown without floodwater at a stated time, or an official source
  states it is not flooded at a stated time.
- blank: not enough evidence. Never guessed.
- basis: `visible`, `reported`, `measured`, `forecast` (forecasts are never labelled).

## Events (working windows, not proven flood dates)

| event_id | Name | Window |
|---|---|---|
| EVT-2025-06 | Summer flood after storm Wutip | 2025-06-11 – 06-16 |
| EVT-2025-09 | Typhoon Bualoi flooding | 2025-09-27 – 09-30 |
| EVT-2025-10 | Record Oct–Nov 2025 flood sequence | 2025-10-15 – 11-06 |
| EVT-2025-11 | Fourth flood, mid-November 2025 | 2025-11-16 – 11-22 |
| EVT-2026-10 | October 2026 floods | 2026-10-08 – 10-31 |
| EVT-2026-11 | November 2026 floods | 2026-11-08 – 12-01 |

An observation without a date gets no event; it goes to the unresolved list.

## Known satellite information (times and footprints only)

| Product | Time | Note |
|---|---|---|
| Sentinel-1C, relative orbit 18 (own screening, repo `hue-flood-2025`) | 2025-10-26T22:43:02Z = 27 Oct 2025 05:43 +07 | Own fixed-threshold screen; the report says it under-detects CEMS flooding |
| Copernicus EMS EMSR848 AOI07 (Xu Hue) delineation | Sentinel-1, 2025-10-26 22:43 or 23:43 UTC | Two times in different metadata; inconsistency documented in `data/reference/reference_inventory.json` of that repo |

Other acquisitions are not listed in this project folder. Ask the user for the acquisition list
when a case is far from 27 Oct 05:43. `map_requirements` (assessment unit, acquisition interval,
legend version) in the project config are still empty and must be filled by a human before any
export.

## Current cases (state 2026-12-21, all unreviewed)

| Case | Site | Time in source | Status |
|---|---|---|---|
| HUE-001 | Nghênh Lương Đình pavilion (`nghenh-luong-dinh`), ticket `HUEFL-EVT-2025-10-nghenh-luong-dinh` | "Monday morning" = 27 Oct 2025; publication 10:18 (display) / 11:18 (metadata) +07 | New. Photo not yet looked at; collector v0.1.1 ran twice |
| HUE-002 | Tố Hữu / Bà Triệu / Hùng Vương streets (`to-huu-ba-trieu-streets`), ticket `HUEFL-EVT-2025-10-to-huu-ba-trieu-streets` | "By 11:00 AM", 28 Oct 2025 from context; published 13:32 +07 | New. Caption shared by two photos; date not in the caption |

Crawler ledger (2026-12-13): 57 items (14 reposts), 73 observations, 21 tickets awaiting review,
42 unresolved cases. Every ticket's decision is empty.

Audit with `scripts/kraken_pilot.py --crawler kraken_crawler` (2026-12-21, read-only, two
identical reads):
- 51 of the 57 items were read only as search snippets; 6 as fetched pages.
- 44 items have blank reuse terms.
- 37 observations have `basis = visible`, all without a `media_url`, and 28 of them come from
  search snippets. Read them as caption or text claims, not inspected images.
- Both pilot tickets (HUE-001, HUE-002) exist; there are 0 human decisions.

## Source access (2026-12-13 check from Sophie's machine)

19 sources allowed, 10 blocked, 1 not applicable. Blocked: X, Facebook, Instagram, TikTok (no
approved API); NCHMF, VDDMA, National Civil Defence, Huế civil defence (timeouts/SSL); NOAA (403);
the Đài KTTV Huế Facebook page (robots.txt). Dead feeds: VOV, Huế Ngày Nay (404); ReliefWeb API
(403, probably needs a registered app name). RSS only shows current news, so October 2025 items
need search, sitemaps or archives.

## Search keywords

Place: huế, hue, thừa thiên, sông hương / Perfume River, sông bồ, kim long, phú ốc, hóa châu,
thuận hóa, phú xuân, plus the site name and its aliases in `sites.json`.
Flood: lũ, lụt, ngập, flood, inundat, submerg, báo động / alarm level, mực nước.
Useful Vietnamese date forms: "sáng 27/10" (morning 27/10), "đêm 26/10" (night), "chiều" (afternoon), "trưa" (noon).
