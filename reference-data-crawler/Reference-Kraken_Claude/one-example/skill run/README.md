# HUE-001 – run 2026-12-21 – README

First real run of the `reference-kraken-hue` skill. Status: **New** (not reviewed by a person).

## Question

When was the photo of the Nghênh Lương Đình pavilion (VnExpress, photo 1) taken, and does it
match the Sentinel-1C acquisition on 27 Oct 2025 at 05:43 +07?

## Result in short

- The photo is from **27 Oct 2025, in daylight**: after about **05:45** (sunrise) and before
  **10:18 +07** (first publication).
- The satellite passed at **05:43**, right at sunrise. So the photo was taken at the same time
  or, more likely, a few hours later, while the river was still rising.
- **Satellite time: insufficient evidence.** **Morning: proposed label `flooded`.**
- Place: OSM way 239568224 (16.4648 N, 107.5814 E, Phường Phú Xuân), a candidate location for
  the reviewer to confirm. Camera position, viewing direction and visible area are unknown.
- Map predictions (`06_map_check`) were not opened.

## Files

| File | Content |
|---|---|
| `case_report.md` | Full report: conclusion, sources, time and place tables, open questions |
| `observations.csv` | 4 observations (see below) |
| `run_log.md` | Searches, pages opened, commands, manual steps, limitations |
| `evidence_register.csv` | Proposed update of the HUE-001 row (the original is unchanged) |
| `collector/` | New collector run with a frozen copy of the page HTML |

## Observations

| ID | What | Type |
|---|---|---|
| OBS-HUE-001-01 | English caption: pavilion flooded 0.5 m on Monday morning | claim |
| OBS-HUE-001-02 | Vietnamese text, same claim, same newsroom (not independent) | claim |
| OBS-HUE-001-03 | Water covers the pavilion platform up to the railing | visible (Claude check, **not** a human review) |
| OBS-HUE-001-04 | Kim Long gauge 4.68 m at 14:00 | measured (context, no label) |

## Still to do (by a person)

1. Look at the photo yourself (cross-review sheet).
2. Mark the camera position and the visible area.
3. Find gauge readings for 05:00–07:00 on 27 Oct.
4. Set the map requirements (assessment unit, satellite footprint).
5. Check the place against `Hue_Commune_2025.shp`.
6. Look for an independent second source with a time.

## Quality

The format check passed (`check_case_outputs.py run`). It checks the form only, not whether the
content is true. The original HUE-001 files and the crawler data were not changed.
