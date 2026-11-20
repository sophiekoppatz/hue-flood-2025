# Hue Validation Dataset

## Purpose

This package reconciles the supplied CSV records with the two supplied point shapefiles and adds transparent, best-guess locations for all 21 reference photographs. All output layers use WGS 84 geographic coordinates (EPSG:4326).

## Main results

- Base CSV records: 27
- Flood shapefile points: 34
- No-flood shapefile points: 27
- Validated merged records: 88
- Coordinate matches to the merged CSV: 88 of 88
- Class matches: 88 of 88
- Maximum coordinate discrepancy: 0.000000055 m
- Records inside the supplied Hue commune boundary layer: 86 of 88
- Photo estimates: 21
- Mean photo confidence: 9.30 of 10

## Files

- `validated_reference_points.*`: 88 validated source records with source, sequence, class, match result, boundary result and nearest cross-source observation.
- `validated_reference_points.csv`: full tabular version of the validated reference layer.
- `photo_location_estimates_points.*`: one visible-scene reference point for each photograph.
- `photo_location_uncertainty_polygons.*`: one circular uncertainty area for each photograph.
- `photo_location_estimates.csv`: full photo evidence, method, confidence, uncertainty, source URL and nearest reference observation.
- `validation_summary.json`: machine-readable counts, checks and source-file limitations.
- `preview_map.png`: two-panel overview for visual inspection.
- `Hue_Validation_Report_2026-10-01.docx`: documented methods, accuracy ratings, results, difficulties and uncertainties.
- `manifest_sha256.txt`: SHA-256 checksums for package contents.

## Interpretation rules

The photo points are visible-scene reference points. They are not camera GPS positions. The polygons are uncertainty areas around those points; they are not orthorectified image footprints and are not flood boundaries. Confidence values describe the reliability of the landmark or district identification, while `err_m` records a practical uncertainty radius.

The source shapefile DBF tables are not reliable identifiers. The flood DBF stores asterisks in its `id` field, and the no-flood DBF stores zero for every `Id`. The validated layer therefore assigns stable IDs `R001` through `R088` from the verified row order.
