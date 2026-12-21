# HUE-001: Nghênh Lương Đình pavilion, morning of 27 Oct 2025

As of 2026-12-21. Status: **New** (not reviewed). Storage: link-only (no image saved).
Run: `reference_kraken_runs/HUE-001/2026-12-21_run1` · Skill `reference-kraken-hue 0.1.0` · Model `Claude Opus 5.5 (claude-opus-5-5)`.
Map predictions consulted before this interpretation: no. `06_map_check/`, CEMS layers and the
own S1 screening were not opened. Only the acquisition time from the project files was used.

## Research question

When was photo 1 of the VnExpress story "Torrential rain and dam discharge flood Hue" taken, and
does it show the area covered by the Sentinel-1C acquisition of 2025-10-26T22:43:02Z (27 Oct 2025
05:43 +07)?

Missing inputs: assessment unit (pixel, polygon or commune) and acquisition footprint geometry;
`map_requirements` in the project config are empty. Sources, dates and the depicted place could
still be checked.

## Conclusion

**Outcome:** insufficient evidence, for "the pavilion was flooded at the satellite time (05:43 +07)".
For the photo time itself, the evidence is good. The photo shows the pavilion standing in
floodwater on the morning of 27 Oct 2025. It was taken in full daylight, so **not before about
05:45 (sunrise), and before 10:18 +07** (earliest publication time). The satellite passed at
05:43, at about sunrise, so the photo was taken at the same time as the pass or, more likely,
some time after it. The Hương River kept rising all day (Kim Long 4.68 m at 14:00, above alarm
level 3). A flooded pavilion in the photo therefore does not prove it was already flooded at
05:43. Whether the photo shows the area of a given satellite pixel cannot be said yet: the
camera position, viewing direction and depicted area are not established.

## Sources

| ID | Item (original URL) | Publisher / credit | Published | Retrieved (how) | Reuse | Role |
|---|---|---|---|---|---|---|
| SRC-HUE-001 / ITM-bc98d5e73b | https://e.vnexpress.net/photo/environment/torrential-rain-and-dam-discharge-flood-hue-4956219.html | VnExpress International, byline Vo Thanh; no photo credit | display 2025-10-26 20:18 PT; metadata 2025-10-27 11:18 +07 | 2026-12-20 23:44 UTC (collector v0.1.1, frozen HTML) and viewed in browser | © VnExpress, all rights reserved | primary |
| SRC-HUE-002 / ITM-e3dde694e4 | https://vnexpress.net/lu-bua-vay-do-thi-hue-4956023.html | VnExpress (vi) | 2025-10-27 10:22 +07 (modified 2025-10-28 07:55) | 2026-12-20 23:44 UTC (page fetch) | meta copyright VnExpress; no licence | same newsroom, **not independent**; photo 1 is not in this article |
| SRC-HUE-003 / ITM-5755e66ba1 | https://baohatinh.vn/lu-bua-vay-do-thi-hue-post298200.html | Báo Hà Tĩnh | 2025-10-27 10:39 +07 | 2026-12-20 23:44 UTC (page fetch) | © Báo Hà Tĩnh | repost of SRC-HUE-002, not counted |
| SRC-VTC-20251027-1655 | https://vtcnews.vn/lu-song-huong-vuot-bao-dong-3-hon-1m-mien-trung-van-mua-trang-troi-ar983530.html | VTC News | 2025-10-27 16:55 +07 | 2026-12-20 23:46 UTC (page fetch) | not read | gauge context |

Exact media: photo 1 of 8 captioned photos, `https://vcdn1-vnexpress.vnecdn.net/2025/10/27/1_1761530156-1761531920.jpg`.
The direct file URL returns HTTP 401; the photo was viewed in place on the article page.

Inaccessible sources and manual steps: VTC morning article (HTTP 523), which reportedly gives
Kim Long 3.58 m at 07:00; this value was seen only in a search summary and is not used as
evidence. No NCHMF bulletin PDF for 26–27 Oct was found at the guessed file names. No independent
photo of the pavilion on 27 Oct was found (one search round).

## Date and time

| Field | Value | How we know |
|---|---|---|
| Observation date | 2025-10-27 | "Monday morning" in the caption; "sáng 27/10" in the Vietnamese text; publication on 27 Oct 2025 |
| Observation time | unknown; "morning" | Caption and text give no clock time |
| Time bounds | after about 05:45 (sunrise; civil dawn 05:22) and before 10:18 +07 | Photo shows full daylight; computed sunrise for Huế. Upper bound = earliest publication (display time); the Vietnamese article followed at 10:22 |
| Publication | 2025-10-26 20:18 PT (= 10:18 +07) on the page; 2025-10-27 11:18 +07 in metadata | Conflict kept, not resolved |
| Hints (not evidence) | file name numbers = 08:55 and 09:25 +07 | All four morning photos share 08:55; all four night photos share 22:35 on 26 Oct, although one night caption says "by 11 p.m.". The numbers look like batch upload times. If so, the photo was taken before 08:55, but this is not proven |
| Conflicts | display vs. metadata publication time; "by 11 p.m." (EN) vs. "lúc 23h" (VI) for the night photos | — |
| Gap to satellite acquisition | photo at or after 05:43, up to about 4.5 h later (about 3 h if the 08:55 hint holds) | Water was rising: alarm level 3 reached around the morning, 4.68 m at 14:00 |

## Place

| Field | Value | How we know |
|---|---|---|
| Named place / site_id | Nghênh Lương Đình (`nghenh-luong-dinh`); OSM way 239568224, 16.464798 N, 107.581398 E, Lê Duẩn street, Phường Phú Xuân | Caption; OSM lookup 2026-12-21 (candidate, for the reviewer to confirm) |
| Camera position | unknown. Estimate: a few tens of metres from the pavilion, roughly level with it, long lens | Claude visual check; the frontal view, no visible ground at the camera |
| Viewing direction | unknown. Possibly south across the Hương River | Far bank with a road, street lights and hills looks like the south bank. Inference only |
| Depicted area (footprint) | the pavilion, its raised platform and balustrade, water in front of and behind it, the far bank | Claude visual check |
| Overlap with assessment unit | unknown | No assessment unit given; acquisition footprint geometry not checked in this run |
| Spatial uncertainty | not quantified | — |

## Claims, observations and interpretation

| # | Statement | Layer | Source or inspector | Confidence |
|---|---|---|---|---|
| 1 | Pavilion flooded about 0.5 m on Monday morning | claim | VnExpress International caption | Source claim; how it was measured is unknown |
| 2 | Morning 27/10, river near alarm level 3, pavilion flooded 0.5 m | claim | VnExpress (vi) text, same newsroom | Not independent of #1 |
| 3 | Floodwater covers the pavilion's raised platform up to the lower balustrade and surrounds the columns; one continuous water surface to the far bank | visible | Claude visual check, 2026-12-21 | Clear in the image; not a human review |
| 4 | Photo taken in daylight, after about 05:45 | visible + calculation | Claude visual check + sunrise computation | High for "daylight", low for any exact time |
| 5 | Photo taken before 08:55 | interpretation | file-name pattern | Low to medium |
| 6 | Pavilion was already flooded at 05:43 | interpretation | rising water overnight, water in the citadel since Sunday evening | Low to medium; not shown by any source |
| 7 | Water at the pavilion sits on a built structure on the bank, not only in the river channel | interpretation | #3 (the platform and balustrade are submerged) | Medium; the ground level under the water is unknown |

Media inspected by: Claude visual check (Opus 5.5), 2026-12-21, viewed in place on the article
page. **No human has inspected the photo yet.**

## Proposed label

**flooded** for 27 Oct 2025, morning (daylight, before 10:18 +07).
Not proposed for 05:43 +07 (satellite time), because no source shows the site at or before that
time and the water was rising.
Strongest counter-argument: a 0.5 m depth on a riverside platform may partly reflect the river's
normal high-flow margin. Whether the satellite sees this as "flood" depends on the map's
definition of permanent water around the pavilion.

## Evidence gaps (for the reviewer)

1. Does a human see the same as the visual check (water on the platform, which side of the
   pavilion)? → Cross-review part A, at the original page.
2. Where was the camera and which way does it look? → Match the roofline, the balustrade and the
   far bank with OSM, satellite imagery or Street View. Record camera point, direction and a
   polygon of the visible area.
3. How deep was the water at 05:43? → Kim Long gauge readings for 05:00–07:00 on 27 Oct (NCHMF
   or Đài KTTV Huế bulletin, or the hue-flood-2025 repo), plus the pavilion platform height.
4. Is there an independent photo or post of the pavilion with a timestamp before about 07:00? →
   Social media posts from residents (supplied manually), Hue-S, Huế heritage centre.
5. What does the assessment unit look like (pixel size, mask for permanent water)? → Fill
   `map_requirements`, then check the overlap.
6. Does the commune shapefile confirm Phường Phú Xuân? → Overlay the OSM point on
   `Hue_Commune_2025.shp`.

## Observations written

`observations.csv`: OBS-HUE-001-01 (caption claim), OBS-HUE-001-02 (Vietnamese text claim,
not independent), OBS-HUE-001-03 (visible, Claude visual check), OBS-HUE-001-04 (Kim Long gauge
14:00, no label). `evidence_register.csv`: proposed update of the HUE-001 row (the original stays
unchanged). Format check: passed (see run log). The check covers format only.

## Short explanation

A news photo shows the Nghênh Lương Đình pavilion in Huế standing in brown floodwater on the
morning of 27 October 2025. The photo is in daylight, so it was taken after sunrise. The
satellite passed at 05:43, right at sunrise, so the photo is from the same time or a few hours
later, while the river was still rising. The photo therefore shows that the pavilion was flooded
that morning, but not that it was already flooded at the moment of the satellite pass. Before
comparing it with the map, a person must check the photo, mark where the camera stood and what
area it shows, and look for river-level readings from early that morning.
