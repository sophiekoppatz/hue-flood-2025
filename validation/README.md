# Huế 2025 flood — selected project outputs

This showcase brings together four related experiments: a single-photo geolocation estimate, a review of the photo archive, an audit of the reference-point data, and the flood analysis with its API-based Sentinel-1 workflow and validation dataset.

## Project snapshots

| Study | Result | Browse |
|---|---|---|
| [Experiment 1 — photo geolocation (28 September 2026)](flood-analysis/photo-geolocation-estimate/README.md) | Estimated the location of one oblique reference photo using visible landmarks; produced point and polygon shapefiles with uncertainty. | [Preview map](flood-analysis/photo-geolocation-estimate/preview_map.png) · [GIS package](flood-analysis/photo-geolocation-estimate/) |
| [Experiment 2 — photo archive review](experiments/02-photo-archive-review.md) | Reviewed 21 aerial photographs, grouped the visible flood evidence, and documented what the archive can and cannot establish. | Report |
| [Experiment 3 — reference data audit](experiments/03-reference-data-audit.md) | Compared the supplied CSV with flood and no-flood point shapefiles and documented class, coordinate, and sampling issues. | Audit summary · [validated records](experiments/04-validation/validated_reference_points.csv) |
| [Experiment 4 — flood analysis, validation dataset, and satellite API](experiments/04-validation/README.md) | Compared the supplied CSV and shapefiles, estimated locations for the reference photos, created point/polygon shapefiles, and documented quality on a 0–10 scale. The associated flood analysis retrieves Sentinel-1 scenes through an API and screens October–November 2025 observations. | [Validation preview](experiments/04-validation/preview_map.png) · [Word report](experiments/04-validation/Hue_Validation_Report_2026-10-01.docx) · [Sentinel-1 overview](../outputs/maps/01_hue_inundation_overview.png) · [Flood time series](../outputs/flood_timeseries.csv) |

![Sentinel-1 flood-screen overview](../outputs/maps/01_hue_inundation_overview.png)

Experiment 4's validation package reports that all 88 reference records matched the merged CSV coordinates and expected classes. It includes 21 estimated photo-location points and 21 uncertainty polygons. Its overall task rating is 8.6/10; the mean confidence for the photo-location estimates is 9.3/10. These are documented assessments, not independent statistical accuracy measurements.

The associated Sentinel-1 screen uses 15 event acquisitions and 11 pre-event baseline acquisitions. Its central detected union is 173.37 km² across observation dates. This is a provisional multi-date screening result, not a single-date flood extent.

## Satellite data from APIs

The Sentinel-1 workflow searches Microsoft Planetary Computer's [STAC API](https://planetarycomputer.microsoft.com/api/stac/v1/search) for the `sentinel-1-rtc` collection and requests temporary access signatures from its [SAS token API](https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel1euwestrtc/sentinel1-grd-rtc) before reading the VV and VH cloud-optimized GeoTIFF assets. The search window is August–November 2025; the analysis uses 11 pre-event baseline acquisitions and 15 event acquisitions. No API credentials or signed asset URLs are stored in this showcase.

The reusable code and acquisition records are in the main repository:

- [STAC catalogue search](../scripts/inventory_sentinel.py)
- [Sentinel-1 asset download](../scripts/download_sentinel.py)
- [Selected acquisition manifest](../data/catalogues/selected_acquisitions.json)
- [Recorded STAC search results](../data/catalogues/sentinel1_rtc_stac.json)

These are Sentinel-1 RTC products. The provider-applied radiometric terrain correction is retained; the workflow does not apply a second radiometric calibration.

## How to read the results

- **Experiment 1:** The stadium and bridge identifications are strong visual matches, but the confidence and location estimates are subjective. The photo has no usable EXIF position, time, altitude, or camera data. Estimated points are not surveyed camera locations; the polygons are not measured photo footprints or flood boundaries.
- **Experiment 2:** The 21 photos support qualitative descriptions of inundation and disrupted access. They do not establish exact capture dates, depth, area, duration, or damage. The archive timestamp is not evidence of when the images were taken.
- **Experiment 3:** The coordinates and expected classes match across the 88 records, but class 2 has no documented meaning. Two points lie outside the supplied study boundary, and the flood/no-flood samples are spatially uneven. Matching files does not independently verify the labels on the ground.
- **Experiment 4:** The 8.6/10 task rating and 9.3/10 mean photo-location confidence are qualitative ratings, not measured accuracy. The estimated locations and uncertainty areas need ground control for stronger validation. The API-derived flood screen uses fixed thresholds and has no field validation; it may miss inundated surfaces. Its 173.37 km² union combines detections from multiple dates, and its 20 m grid has about 60 m smoothing support. It cannot establish water depth, flood duration, damage, casualties, or current safety.

## Data and redistribution

The original source photographs are not included because their reuse rights are undocumented. The review and derived reference datasets remain available. Satellite, elevation, land-cover, and map data retain their provider attribution and terms; this showcase does not assign a blanket licence to third-party data. OpenStreetMap data used in the single-photo geolocation package is attributed there under ODbL.

The complete scientific workspace uses Git LFS and is about 7 GB. The selected experiment reports and validation outputs can be browsed directly in GitHub. The satellite scripts and acquisition provenance are included in the repository so the API-based data path is documented and reproducible.
