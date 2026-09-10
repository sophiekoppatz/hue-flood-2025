# Continuation guide — Huế October–November 2025

This handoff adds the complete local analysis prepared on 9 September 2026 to the existing repository. The existing legacy reproduction document, Earth Engine workflow and repository history are preserved.

## Read these results first

- [Analysis report](../outputs/analysis_report.md)
- [Official CEMS reference map](../outputs/maps/04_cems_official_observed_flood_reference.png)
- [CEMS commune table](../outputs/cems_commune_summary.csv)
- [CEMS reference GIS layers](../outputs/cems_reference_by_date.gpkg)
- [Computational validation](../outputs/validation_report.json)

The original study boundary contains 40 communes, with total area 4,947.52 km². CEMS observed flood extents clipped to it are 312.39 km² on 27 October, 262.87 km² on 2 November and 265.60 km² on 4 November 2025 (Vietnam local dates). These three reference assessments cover 78.39% of the supplied boundary; outside coverage is unassessed.

**The custom fixed-threshold Sentinel-1 screen substantially under-detects the CEMS mapped floods.** It is supplementary, not a total-flood-area estimate or a physical flood-recession record. Conditional agreement recall is 39.6%, 13.9% and 1.25% on the three matching acquisitions. The report explains the radiometry, thresholds and exclusions. The 1,157 passed checks demonstrate computational consistency, not independent field accuracy.

The pre-existing [legacy reproduction record](legacy_reproduction.md) contains earlier workflow material and reference-photo/point links. Those materials were not used to validate the September 2026 analysis. They may help future calibration after their labels, dates and provenance are reviewed.

## Get the complete data

Install Git and Git LFS. With access to the private repository:

    git lfs install
    git clone https://github.com/sophiekoppatz/hue-flood-2025.git
    cd hue-flood-2025
    git lfs pull
    git lfs fsck
    python scripts/audit_handoff.py --verify

A browser ZIP download may contain LFS pointers instead of raster data. Use the clone/pull workflow above. The scientific working files occupy about 7 GB; allow at least 16 GB locally for the working copy, Git/LFS objects and overhead. Extra space is needed for reruns or changed datasets. GitHub LFS usage belongs to the repository owner; repeated complete downloads consume download bandwidth. See [GitHub's LFS billing documentation](https://docs.github.com/en/billing/concepts/product-billing/git-lfs) for included limits.

## Contents

| Location | Included content |
|---|---|
| Hue_Commune_2025.* | Original shapefile and all scientific sidecars/metadata |
| data/catalogues/ | Unsigned source catalogues, acquisition selection, ancillary provenance |
| data/processed/sentinel1/ | 52 calibrated VV/VH mosaics: 26 acquisitions, including 15 event and 11 baseline acquisitions |
| data/processed/backscatter_db/ | 52 derived filtered backscatter rasters |
| data/processed/baselines/ | Platform/orbit-specific median, variability, count and water-mask rasters |
| data/processed/ancillary/ | Elevation, slope and WorldCover2021 |
| data/processed/ | Study boundaries, grid, commune IDs and geometry audit |
| data/reference/ | Original CEMS/ALOS-2 reference ZIPs, extracted products, metadata and diagnostic log |
| outputs/ | All GIS layers, dated rasters, tables, maps, reports and diagnostics |
| scripts/ | Local processing, validation and handoff utilities |
| docs/legacy_reproduction.md, gee/ | Earlier repository material retained as received |

Raster, ZIP and GeoPackage files use Git LFS. All scientific intermediates are included. Only Python bytecode, temporary GIS lock files, partial downloads, database journals and local plotting caches are excluded. GIS auxiliary XML files and reference geometry-warning logs are retained.

## Runtime

The executed environment is recorded in [runtime_versions.json](../outputs/runtime_versions.json). It used Python 3.13.7 and the existing ArcGIS Pro Python distribution with GDAL 3.11, NumPy 2.2.0, SciPy 1.14.1, Matplotlib 3.9.4 and Requests 2.32.5. Pandas is also required for rendering.

The scripts use GDAL/OGR directly and do not invoke arcpy. A compatible environment needs GDAL with GeoPackage, GeoTIFF, GEOS and PROJ support, plus NumPy, SciPy, Matplotlib, Requests and Pandas. The known local interpreter was:

    C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe

Choose the matching interpreter on your computer; this path is machine-specific. The scripts derive the project root from their own location. No new dependency environment on another computer has been validated.

## Reproduction order

Run from the repository root with that environment's Python:

    python scripts/inspect_aoi.py
    python scripts/inventory_sentinel.py
    python scripts/prepare_grid.py
    python scripts/download_ancillary.py
    python scripts/get_reference.py
    python scripts/download_sentinel.py --workers 3
    python scripts/analyze_flood.py
    python scripts/style_outputs.py
    python scripts/baseline_diagnostic.py
    python scripts/export_cems_reference.py
    python scripts/diagnose_radiometry.py
    python scripts/validate_flood.py
    python scripts/render_results.py
    python scripts/create_report.py

The downloaded products are already included, so a review does not require running the download stages. Existing complete downloads, filtered rasters and baseline files are reused. If changing preprocessing or baseline parameters, use a separate working copy and regenerate affected derived files; otherwise cached outputs can become stale. The vector-export helper is called by analyze_flood.py.

The download scripts request temporary public access signatures at runtime; no account credentials are provided in the repository. Network access and a functioning certificate store are needed only when fetching new data. Preserve original source files, UTC/local-date distinctions, no-data/coverage masks and source attribution.

## Continue the scientific work

Review the documented omission problem before interpreting any custom screening totals. Useful next work includes independent validation of the legacy observations, locally justified water/change discrimination that accounts for platform/orbit conditions, and comparison on common coverage. Keep frozen September 2026 outputs separate from newly calibrated results. Do not infer depth, building damage, crop loss or duration from the existing detection masks.

The upstream LICENSE and CITATION placeholders remain unchanged. Source products retain their provider metadata; no new blanket licence is asserted for third-party data.
