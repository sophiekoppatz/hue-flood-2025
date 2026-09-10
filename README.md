# Huế 2025 flood analysis

**For the complete project, clone with Git LFS and run git lfs pull.** About 7 GB of data and results are included. Start with the [continuation guide](docs/HANDOFF.md) for clone commands, runtime setup, reproduction order and the findings your colleague should review first. The pre-existing legacy workflow and repository history are preserved.

**Start here:** [official reference map](outputs/maps/04_cems_official_observed_flood_reference.png), outputs/cems_reference_by_date.gpkg and outputs/cems_commune_summary.csv.

**Important finding:** the custom fixed-threshold Sentinel-1 screen substantially under-detects the CEMS mapped floods. It is supplementary and unsuitable for estimating total flooded area or physical recession. The official reference analysis covers 78.39% of the study area on three dates; unassessed areas are marked explicitly.

For complete reproduction, also run export_cems_reference.py and diagnose_radiometry.py before validate_flood.py, then render_results.py and create_report.py after validation. The final report and all four maps are already generated.

Read [the analysis report](outputs/analysis_report.md) after processing completes. Results and GIS layers are in `outputs/`; original `Hue_Commune_2025` files are unchanged. Satellite and reference data, catalogues and reproducible processing scripts are retained locally.

The executed workflow uses the existing ArcGIS Pro Python environment with GDAL, NumPy, SciPy, Matplotlib, Requests and Pandas. See the [runtime and setup guidance](docs/HANDOFF.md#runtime) for the exact environment and portability caveats. Internet certificate-store access was required for secure GDAL downloads.

Use the [complete reproduction order](docs/HANDOFF.md#reproduction-order). Downloads and expensive preprocessing reuse complete existing outputs. Work in a separate copy and regenerate affected derived files when changing parameters; preserve the original source boundaries.

The workflow estimates provisional newly inundated open surfaces with explicit threshold sensitivity and coverage. See the report for interpretation and limitations. Geospatial outputs use UTM zone 48N, metre units, and a 20 m output grid with approximately 60 m smoothing support.
