# Workflow details

The agreed workflow is: find sources → check dates and locations → separate caption claims from
visible observations → propose an interpretation → flag gaps for human review. It is the
practical form of the supervisor's Reference Kraken diagram (`Reference-Kraken.pdf`: project
scope → source access → AI extraction → Python checks → human review → results) and its rules:
provenance, observation time ≠ publication time, evidence gaps, independent testing.

## A. Find and inspect sources

1. Start from what the user gave you. For discovery, search in Vietnamese and English (see the
   keywords in `references/project_context.md`). Prefer the original publisher over aggregators.
2. For each item record: original URL, canonical URL, publisher, creator/credit (photographer,
   "Photo: …", video credit), item ID (from the URL or page), title, language, publication time
   (both the displayed time and the metadata time, if they differ), retrieval time (UTC) and how
   it was retrieved (`web_search_snippet` = only the search extract was read; `web_fetch_page` =
   page text read; `browser_view` = page viewed; `collector` = local script with frozen HTML).
3. Identify the **exact media**: gallery position, media URL without resize parameters, video URL
   and frame time. If a caption is shared by several photos, note that it is shared.
4. Reuse terms: copy the notice you actually read on the page. Blank if you did not read one.
   Rights reserved → link-only.
5. Reposts and duplicates: the same story under another URL, a declared syndication, an identical
   headline, or the same image file. Link them (`related_items`, `is_repost`,
   `repost_of_url`). The same newsroom in another language is **not independent**.
6. Access problems: write the source, the error or restriction, and the fallback (e.g. "user opens
   the post and exports a screenshot") in the run log. Social media: no scraping. Use approved
   APIs (X API, Meta Content Library, TikTok Research API) only when credentials exist; otherwise
   take user-supplied links, exports or screenshots.

## B. Check dates and locations

Dates:
- Separate `observation_date`/`observation_time` (when the scene existed) from
  `published_at`/upload time.
- Keep the source's precision. Relative words become dates only with stated reasoning ("Monday"
  + publication on Mon 27 Oct 2025 → 2025-10-27). If the year is not stated in the caption or
  text, write `????-MM-DD` and say so in `date_note`.
- Give bounds when you can: "before 10:22 +07 (publication)". Filename or CMS timestamps are
  hints, not capture times. EXIF is a claim by the file, not proof.
- Conflicts (display vs. metadata time, two sources disagreeing) are recorded, not resolved.
- Satellite comparison: write the time gap and the direction ("photo is at least 3 h after the
  05:43 +07 acquisition"), and whether water could have risen or fallen in between.

Locations:
- Camera position, viewing direction and depicted area are three different things. Record each
  as known / estimated (how) / unknown.
- Named place ≠ footprint. A street, ward or landmark name gives a candidate area; only image
  inspection (landmarks, signs, skyline) narrows it to the visible stretch.
- Explain the overlap with the assessment unit (pixel, commune, polygon): inside, partly,
  unknown. For paired observations (two times), state whether they show the same area.
- Use geospatial tools (OSM, commune shapefile `Hue_Commune_2025.shp`, acquisition footprints)
  only when the question needs them. Coordinates are added by a reviewer or with a stated
  method, never guessed.

## C. Separate claims from observations

Use these layers in the report table and in the evidence text:

| Layer | Example | Who |
|---|---|---|
| Source claim | Caption: "flooded by 0.5 meter on Monday morning" | publisher |
| Visible observation | "Water covers the paved area in front of the pavilion" | whoever inspected the media, named |
| Proposed interpretation | `flooded` for 27 Oct 2025 morning | Claude (this run) |
| Human decision | Verified / Rejected / On hold | named reviewer only |

`basis` values in `observations.csv` (from `config/project_hue_floods.json`):
- `visible`: only if the media itself was inspected. Say by whom in the evidence text.
- `reported`: claims in text, **including captions** that were read without inspecting the image.
- `measured`: gauge or station reading with a time.
- `forecast`: warnings; never labelled.

Note: older crawler rows used `visible` for captions read without opening the image. Treat those
as caption claims unless an inspection is documented. Don't edit the old rows; say so in the
report.

Inspection record: "Media inspected: none" / "Claude visual check (model, date), not a human
review" / "<name>, <date>". AI viewing is useful for proposals but never counts as the human
cross-review.

## D. Propose an interpretation

- Label from the classes only: `flooded`, `visibly_dry`, or blank. State the time it applies to
  and the time it does **not** apply to (e.g. "not for 05:43").
- Give the reasoning in 2–4 sentences, then the strongest counter-argument.
- Change questions (e.g. flooded on day 1, receded on day 3): both periods need their own
  evidence, the same depicted area, a comparable season and a resolution the map can resolve.
- Map predictions and differences between maps are hypotheses to test, not evidence. Looking at
  the Sentinel-1 or optical input image is not independent of the map.
- Record whether map predictions were known while interpreting (default: "not consulted").

## E. Flag gaps for human review

- Write each gap as a question plus the evidence that would answer it ("Where was the camera? →
  match the pavilion roof line to OSM / Street View").
- Outcome options: `supported`, `contradictory`, `insufficient evidence`. Use only these words in
  the report conclusion.
- Absence of evidence is not evidence of absence: an empty search never gives `visibly_dry`.
- Keep `decision` = `New` in `review_register.csv` and blank in crawler `human_decisions.csv`.
  Never fill reviewer names or dates yourself.
- If evidence changes after a human decision, flag `needs_rereview` and keep the old decision.
