# Hue October–November 2025 flood analysis

Goal: use the supplied commune boundaries and Sentinel-1 radar observations to map observed flood extent and summarize affected area per commune, with source provenance and limitations.

Scope: validate and preserve the original shapefile; inspect acquisition coverage; obtain calibrated radar observations if accessible; compare like orbit/polarization observations against a pre-event baseline; distinguish existing water from newly inundated open surfaces; export GIS layers, tables, and a readable map and report.

Allowed outputs: scripts/, work/, data/, outputs/, and analysis documentation inside this project. Original Hue_Commune_2025 files are read-only inputs. No changes to other projects or installed software.

Acceptance: valid geometry and metric area calculations; recorded imagery identifiers and dates; explicit coverage/no-data masks; reproducible thresholds and exclusions; no unsupported flood-depth, damage, or accuracy claims; area totals checked against spatial extents; visual inspection of final maps. Any external access blocker must be evidenced, with incomplete processing clearly distinguished from completed results.

Dependencies: installed ArcGIS Python GDAL/NumPy/SciPy/Matplotlib; public satellite and ancillary data endpoints. No paid services or new accounts are assumed.

Risks: download authentication; missing peak acquisition; flooded baseline; radar shadow/layover; seasonal rice/wet soil false positives; under-detection in vegetation and urban areas; permanent lagoons/rivers; partial scene coverage.

Verification: run the local boundary audit, data inventory, processing, and independent quantitative checks. Inspect rendered output maps. Keep source URLs, parameters, and evidence with the outputs.

Rollback: generated outputs may be removed individually; source files remain unchanged. Stop dependent analysis only when data access is proven unavailable or inputs cannot support defensible results.
