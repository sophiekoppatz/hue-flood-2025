# Huế 2025 flood — selected project outputs

This folder brings together four representative pieces of work from the Hue flood project: a qualitative photo review, an audit of the reference points, a validated geospatial dataset, and an API-backed Sentinel-1 flood analysis. It also includes the latest photo-location estimate from the related Hue flood task.

## Project snapshots

| Study | Result | Browse |
|---|---|---|
| [Experiment 1 — photo geolocation](flood-analysis/photo-geolocation-estimate/README.md) | Estimated the location of one oblique photograph using visible landmarks and mapped the uncertainty. | [Preview map](flood-analysis/photo-geolocation-estimate/preview_map.png) |
| [Experiment 2 — photo archive review](experiments/02-photo-archive-review.md) | Classified 21 aerial photographs by the flood evidence they show and documented what the images cannot measure. | Report |
| [Experiment 3 — reference data audit](experiments/03-reference-data-audit.md) | Reconciled the CSV and flood/no-flood point layers and documented class and sampling limitations. | Audit summary and the validated records in the next study |
| [Experiment 4 — validation dataset](experiments/04-validation/README.md) | Packaged the checked 88-point reference set and estimates for the 21 reference photographs. | [Preview map](experiments/04-validation/preview_map.png) · [Word report](experiments/04-validation/Hue_Validation_Report_2026-10-01.docx) |

## How to read the results

- CEMS observed extents are the primary mapped-reference comparison in this package. They cover 78.39% of the supplied study boundary; the remaining area is unassessed, not confirmed dry.
- The three CEMS dates are separate, overlapping snapshots. Do not add their areas or treat 27 October as the event peak.
- The custom fixed-threshold Sentinel-1 screen misses much of the CEMS-mapped flooding. It is supplementary and cannot establish physical flood recession or duration.
- The photo locations and uncertainty areas are visual estimates, not camera GPS positions, surveyed coordinates, orthorectified footprints, or flood boundaries.
- Reference-point class 2 is undocumented in the supplied materials. Two records also fall outside the supplied study boundary and are flagged for review.
- None of these outputs establishes flood depth, damage, casualties, or present-day safety. No field validation is included.

## Data and redistribution

The original source photographs are not included here because their reuse rights are not documented. The photo review and derived reference datasets remain available. Third-party products retain their source attribution and terms; this showcase does not assign a blanket licence to them. See the individual package READMEs and [analysis sources](../outputs/analysis_report.md#sources) before reuse.

The complete scientific workspace uses Git LFS and is about 7 GB. Follow the [continuation guide](../docs/HANDOFF.md) for a full clone and reproducibility notes. The selected packages in this folder are much smaller and can be browsed directly in GitHub.
