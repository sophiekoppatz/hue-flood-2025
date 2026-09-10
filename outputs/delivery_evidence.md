# Delivery evidence

Completed on 9 September 2026.

- Boundary audit: 40 valid, non-overlapping polygons; 4,947.5243 km² in UTM48N. All original file hashes unchanged.
- Acquisition: 97 intersecting catalogue scene records across August–November; selected 26 acquisition mosaics (11 baseline, 15 event) in VV and VH. All 52 downloaded subsets completed, 4,220,395,558 bytes in calibrated gamma0 power. Source catalogue and acquisition IDs retained.
- Ancillary data: Copernicus DEM and ESA WorldCover2021 aligned to the 20 m grid; no missing ancillary pixels within the study area.
- Processing: all 15 dated masks, monthly/combined union, frequency and observation counts, 600 commune/date rows, 40 commune summaries and vector GIS outputs generated.
- Reference analysis: three official CEMS observed flood products downloaded and clipped to the supplied boundaries. 120 commune/date reference rows and explicit assessment coverage generated. Reference maps cover 78.39% of the study area.
- Verification: 1,157 computational checks passed, zero failures. All final local and reference vector geometries valid; raster, polygon and commune areas reconciled. Baseline holdout and radiometry diagnostics completed.
- Visual review: four PNG figures rendered and inspected; labels, Vietnamese fonts, legends, dates, scale and coverage were legible without clipping.
- Scientific limitation: the fixed-threshold screen severely under-detects CEMS mapped flooding. Official source-derived snapshots are the primary reference in the report; the custom 15-date screen is supplementary. No claim of full-area flood completeness, field accuracy, true peak, duration, depth or damage is supported.
- Issues resolved: Windows certificate-store access for secure downloads; explicit vector reprojection before commune rasterization; valid polygon contours at corner-touching raster regions.
- Scope: all writes are within this project; original inputs and installed software preserved. No paid account, deployment, messaging or external data mutation used.

Review analysis_report.md, validation_report.json, cems_reference_summary.json and the source catalogues for details. The analysis scripts retain the method and reproduction steps. Broader software build/UI checks are inapplicable to this batch GIS analysis.
