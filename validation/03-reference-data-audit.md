# Experiment 3 — reference data audit

## What was reviewed

The supplied reference package combined one CSV table with two point shapefiles: flood observations and no-flood observations. The working inventory also contained duplicate merged CSVs and two R scripts used to append shapefile coordinates to the table.

## Audit results

| Measure | Result |
|---|---:|
| Original CSV records | 27 |
| Flood shapefile points | 34 |
| No-flood shapefile points | 27 |
| Combined reference points | 88 |
| Coordinates matching the merged CSV | 88 / 88 |
| Expected classes matching | 88 / 88 |
| Records outside the supplied Hue boundary | 2 |

The final 88-point table contains 36 class-1 records, 11 class-2 records, and 41 class-3 records. The supplied processing scripts identify class 1 as no flood and class 3 as flood; the meaning of class 2 is not documented and should be confirmed before model training or accuracy scoring. The flood points are also more spatially concentrated than the no-flood points, which creates a sampling imbalance.

## Interpretation

The coordinate reconciliation supports use of the merged points as a traceable reference sample, with two out-of-boundary records flagged. It does not show that the labels are independently field-verified or representative of all of Huế. The photographs have no geotags and cannot independently validate the point positions.

## Files

The checked CSV and shapefile layers are in the [Experiment 4 validation package](04-validation/README.md). That package includes the point CSVs, shapefile sidecars, preview map, validation summary, and report. The source archive's photos are not republished here because their reuse permission is unknown.
