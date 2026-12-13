# HUE-002: To Hữu, Bà Triệu and Hùng Vương streets, 28 Oct 2025, 11:00

As of 13 Dec 2026. Status: **New** (not reviewed). Link only, no images stored.
Taken from the Kraken crawler ticket `HUEFL-EVT-2025-10-to-huu-ba-trieu-streets`.

## Why this case

| | HUE-001 (pavilion) | HUE-002 (streets) |
|---|---|---|
| Time given in the source | "Monday morning" | **"By 11:00 AM"** (a clock time) |
| Depth | 0.5 m | more than 1 m |
| Photographer named | no | **yes (Quang Thanh)** |
| Type of place | riverbank landmark | **city streets** (water clearly on land) |
| Extra data in the same article | none | river gauge: Perfume River 4.62 m at 09:00 |

HUE-002 adds what HUE-001 is missing: a clock time and water that is clearly on land, not just a
high river.

Other candidates and why they were not picked:
- **Imperial City, 28–29 Oct:** captions give no clock time, or only "afternoon".
- **Cầu Lớn / Bùi Thị Xuân, 27 Oct:** only "morning", and the year is not stated.
- **Đập Đá Bridge, 26 Oct:** only "Sunday night".

## Source

- Page: https://vietnamnet.vn/en/historic-floods-hit-hue-as-perfume-river-breaches-danger-level-2457095.html
- Publisher: VietNamNet (English edition). Photos: Quang Thanh.
- Published: 2025-10-28 13:32 +07:00 (page metadata).
- Checked: 2026-12-13, one direct page fetch (HTTP 200).
- Rights: "© Copyright of VietNamNet Global". No reuse licence. → **link only.**
- Photos with the 11:00 caption (photos 8 and 9 of 10 on the page):
  - https://static-images.vnncdn.net/vps_images_publish/000001/00000Q/2025/10/28/historic-floods-hit-hue-as-perfume-river-breaches-danger-level-ff3ba6a8e97a4c6aa246269dbb88727e-1451.jpg
  - https://static-images.vnncdn.net/vps_images_publish/000001/00000Q/2025/10/28/historic-floods-hit-hue-as-perfume-river-breaches-danger-level-4ee24f40ae5c49978b64a6dbbe550076-1453.jpg

## What the source says

| Statement | Type | Note |
|---|---|---|
| "By 11:00 AM, central streets like To Huu, Ba Trieu, and Hung Vuong were still submerged under over 1 meter of water." | caption (photos 8 + 9) and article text | **same sentence** is used twice, and also in the text |
| Perfume River at 4.62 m at 09:00 on 28 Oct, 1.12 m above alarm level 3 | reported measurement | station not named |
| "Hue remains severely flooded due to slow drainage on the morning of October 28." | caption, photo 2 | context |
| Water over 1 m on the night of 27 Oct | caption, photo 1 | context, no street named |

## Date and time

| Field | Value | How we know |
|---|---|---|
| Date | 2025-10-28 | The caption has no date. It comes from the context: photo 2 says "morning of October 28", and the article was published on 28 Oct 2025 |
| Time | **11:00 (+07)**, or "by 11:00" | In the caption and the text. It is unclear whether the photos were taken **at** 11:00 or earlier that morning |
| Publication | 2025-10-28 13:32 +07:00 | Page metadata; the latest possible time for the photos |

## Place

- Three named streets in central Huế, south of the Perfume River (likely Thuận Hóa ward; **to check**).
  The streets are long, so a street name alone is not a point.
- Which street each photo shows: **unknown**.
- Camera position, viewing direction, footprint: **unknown**.
- Suggestion: take the street lines from OpenStreetMap. Only after looking at the photos, mark the
  part of the street that is visible.

## Proposed label

**flooded** on 28 Oct 2025, late morning (by 11:00 +07). Provisional, based on the caption and the
text only. **The photos have not been looked at by a person yet.**

## Open questions (for the reviewer)

1. Do photos 8 and 9 really show To Hữu, Bà Triệu or Hùng Vương? Look for street signs, shops and
   landmarks.
2. Is the 11:00 the time the photos were taken, or only the time of the situation report?
3. Where was the camera, and which stretch of street is visible?
4. Is there a satellite image close to 28 Oct, 11:00? Check the acquisition list in the
   `hue-flood-2025` repo. The known Sentinel-1 pass was on 27 Oct at 05:43, about 29 hours earlier.
5. Is there an independent second source (another newsroom, Hue-S, authorities) for these streets
   on 28 Oct?

## Short explanation

A news article from 28 Oct 2025 says that by 11 am, three main streets in central Huế were still
under more than one metre of water, and shows two photos with that caption. This is useful because
it gives a clock time and the water is on streets, not just in the river. Before it can be used as
reference data, a person needs to check that the photos really show those streets, find where the
camera stood, and confirm the time.
