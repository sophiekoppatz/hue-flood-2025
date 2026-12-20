# Recommended future schema changes (not applied)

These are suggestions for Sophie and Ngoc. The shared templates stay unchanged until both agree.
Until then, the information goes in the case report or run log, as noted.

| # | File | Proposed change | Why | Meanwhile |
|---|---|---|---|---|
| 1 | `observations.csv` | Add `case_id` | Observations cannot be linked to a case ID such as HUE-001 without the report | Case ID in the `obs_id` (`OBS-HUE-001-01`) and in the report |
| 2 | `observations.csv` | Add `media_inspected_by` and `inspected_at` | The crawler used `visible` for captions that were read without opening the image | Stated at the start of `evidence`, and in the report |
| 3 | `observations.csv` | Add `observation_time_bounds` (as in the evidence register) | "Before 10:22" cannot be stored next to "morning" | In `date_note` |
| 4 | `observations.csv` | Add `claim_layer` (`claim` / `visible` / `interpretation`) | Today the layer is only a text prefix in `evidence` | Text prefix |
| 5 | `evidence_register.csv` | Add `viewing_direction` and `depicted_area_ref`, separate from `camera_point` and `footprint_ref` | Camera point, direction and depicted area are different things | In `notes` and the report |
| 6 | all | Add `run_id` | Shows which run produced a row | Run folder name and run log |
| 7 | crawler `observations.csv` | Document that historical `visible` rows are caption-only | Avoids reading them as inspected photos | Noted in reports |
