# Huế flood analysis — October and November 2025

**Data acquisition and spatial analysis are complete. A significant classification limitation was found and is documented below.** This delivery includes official observed flood maps and a supplementary Sentinel-1 screening series; it does not establish water depth, damage, or safety.

## Main flood extent findings — official observed reference

**Use these CEMS observed-product summaries as the primary mapped-extent reference in this delivery. The custom fixed-threshold Sentinel-1 screen substantially under-detects their flooded areas and must not be used as a total-flood-area estimate.** Both products are satellite-derived; neither is field-validated here.

The emergency products were downloaded, checked, clipped to your supplied boundaries, and summarized by commune. Their analysed footprint covers **3,878.47 km², or 78.39% of the 4,947.52 km² study area**. The remaining **1,069.05 km² is unassessed by these reference products**, not confirmed unflooded.

| Observation date, Vietnam (UTC+7) | CEMS observed flooded area inside your boundary (km²) | Analysed study footprint (km²) |
|---|---:|---:|
| 2025-10-27 | 312.39 | 3878.47 |
| 2025-11-02 | 262.87 | 3878.47 |
| 2025-11-04 | 265.60 | 3878.47 |

These are separate snapshots. Do not add their areas; they overlap. The 27 October observation is before the reported late-October crest, so **312.39 km² is not an estimate of the true event maximum**. Reference products only cover these three dates, while the supplementary Sentinel-1 screen spans 15 observations through late November.

![CEMS flood reference maps](maps/04_cems_official_observed_flood_reference.png)

### Communes with the most mapped flooding on 27 October

| Commune | CEMS observed flooded area (km²) | Commune covered by reference assessment |
|---|---:|---:|
| Phú Vang | 30.88 | 100.0% |
| Đan Điền | 28.91 | 100.0% |
| Phú Hồ | 24.88 | 100.0% |
| Quảng Điền | 23.56 | 100.0% |
| Hóa Châu | 17.67 | 100.0% |
| Kim Trà | 17.26 | 100.0% |
| Phong Thái | 14.99 | 100.0% |
| Phú Bài | 13.09 | 100.0% |
| Hương Thủy | 13.02 | 100.0% |
| Thanh Thủy | 12.27 | 100.0% |

Read **cems_commune_summary.csv** for all communes on all three dates. All 40 communes intersect the assessment footprint at least partly. A zero in a partly assessed commune means no mapped flooding **within the assessed part**. The matching **cems_reference_by_date.gpkg** contains observed extents, analysed footprints, commune statistics, and source metadata.

### Why the automated screen is supplementary

The cross-check on common eligible pixels shows that it captures only **39.6%, 13.9%, and 1.25%** of the reference flooded area for the three matching acquisitions. Most disagreement is due to the fixed darkness thresholds, rather than missing image coverage or terrain exclusions.

| Acquisition date (UTC) | Custom screen in common area (km²) | CEMS flood in common eligible area (km²) | Reference flood captured |
|---|---:|---:|---:|
| 2025-10-26 | 117.06 | 292.79 | 39.64% |
| 2025-11-01 | 35.91 | 256.24 | 13.92% |
| 2025-11-04 | 3.30 | 255.90 | 1.25% |

On 1 November UTC, the VH cutoff rejects about 78.5% of eligible reference flooded pixels; on 4 November, the VV cutoff rejects about 95.9%. Historical water itself is frequently brighter than those cutoffs. Radiometry checks found differences strongest over water across platforms/orbits, while non-water background was broadly stable; a gross uniform scaling error is unlikely. **The screening time series therefore cannot establish physical flood recession or duration.** The strict–permissive range also fails to encompass this omission and is not a full uncertainty bound. No thresholds were retrospectively fitted to CEMS labels.

## Custom Sentinel-1 screening results — supplementary

- Supplied boundary: **40 communes, 4,947.52 km²**. All original polygons were valid and had no material overlaps.
- **15 event observations** were processed, with **11 earlier observations** supporting platform- and orbit-specific baselines.
- **173.37 km²** was detected at least once across October–November. This is a union across dates, not a simultaneous flood extent.
- Largest single-observation detection: **128.80 km² on 2025-10-27 05:43 Vietnam time (UTC+7)**.
- October detected union: **150.12 km²**; November: **145.26 km²**. They overlap and must not be added.
- Changing the thresholds gives a union of **130.76–207.70 km²**. This is method sensitivity, **not a statistical confidence interval**. Dropping the VH darkness condition gives **202.60 km²** under the same VV conditions.
- **1,300.78 km²** was eligible for classification on at least one observation. Historical water, steep terrain and other excluded/unobserved pixels are not counted as confirmed dry land.

## Communes with the largest detected union

| Commune | Oct–Nov union (km²) | Largest observation (km²) | Commune peak, Vietnam time |
|---|---:|---:|---|
| Phú Vang | 21.72 | 18.22 | 2025-11-08 05:43 |
| Phú Hồ | 16.21 | 14.64 | 2025-11-08 05:43 |
| Phong Dinh | 15.33 | 12.97 | 2025-11-08 05:43 |
| Quảng Điền | 13.53 | 12.64 | 2025-10-27 05:43 |
| Đan Điền | 11.53 | 8.58 | 2025-10-27 05:43 |
| Hóa Châu | 10.70 | 9.59 | 2025-10-27 05:43 |
| Hương Thủy | 9.64 | 9.23 | 2025-11-08 05:43 |
| Phong Phú | 8.97 | 8.42 | 2025-11-08 05:43 |
| Thanh Thủy | 8.74 | 8.06 | 2025-11-08 05:43 |
| Kim Trà | 8.15 | 7.93 | 2025-10-27 05:43 |

Individual commune peaks can fall on different dates. Adding them does not produce a regional simultaneous peak. All 40 communes and every observation are included in the CSV files and GeoPackage.

## Observation series

| Vietnam time (UTC+7) | Platform / relative orbit | Radar observed (km²) | Evaluated after exclusions (km²) | Central detection (km²) | Strict–permissive (km²) |
|---|---|---:|---:|---:|---:|
| 2025-10-03 05:43 | S1C / 18 | 4935.3 | 1296.4 | 46.03 | 28.33–60.62 |
| 2025-10-09 05:44 | S1A / 18 | 4934.2 | 1300.5 | 4.90 | 0.29–21.17 |
| 2025-10-11 17:56 | S1A / 55 | 4842.8 | 1296.6 | 8.32 | 0.26–32.25 |
| 2025-10-15 05:43 | S1C / 18 | 4935.2 | 1296.4 | 45.10 | 27.22–59.11 |
| 2025-10-21 05:43 | S1A / 18 | 4934.7 | 1300.5 | 11.01 | 0.17–65.72 |
| 2025-10-23 17:56 | S1A / 55 | 4836.4 | 1296.6 | 23.75 | 0.45–84.65 |
| 2025-10-27 05:43 | S1C / 18 | 4934.8 | 1296.4 | 128.80 | 66.25–172.29 |
| 2025-11-02 05:43 | S1A / 18 | 4934.7 | 1300.5 | 42.02 | 3.15–107.95 |
| 2025-11-04 17:56 | S1A / 55 | 4835.8 | 1296.6 | 3.32 | 0.02–28.48 |
| 2025-11-08 05:43 | S1C / 18 | 4935.0 | 1296.4 | 125.66 | 98.49–144.08 |
| 2025-11-14 05:43 | S1A / 18 | 4935.0 | 1300.5 | 7.45 | 0.16–44.28 |
| 2025-11-16 17:56 | S1A / 55 | 4836.3 | 1296.6 | 0.04 | 0.00–0.72 |
| 2025-11-20 05:43 | S1C / 18 | 4934.7 | 1296.4 | 62.87 | 27.87–108.69 |
| 2025-11-26 05:43 | S1A / 18 | 4934.6 | 1300.5 | 18.70 | 1.17–62.91 |
| 2025-11-28 17:56 | S1A / 55 | 4836.4 | 1296.6 | 31.51 | 1.49–84.13 |

Dates are actual acquisition times, not report publication dates. The descending orbit 18 series offers nearly complete geographic coverage. Ascending orbit 55 adds observations but has a different, smaller footprint; compare its totals with that coverage in mind. Other intersecting tracks remain recorded in the full acquisition catalogue but were not used in this analysis.

## Data and method

1. Preserve the supplied `Hue_Commune_2025` files. Recalculate area in **WGS84 / UTM zone 48N (EPSG:32648)**; the source `Shape_Area` field is in square degrees and is unsuitable for area statistics. Existing score/fire/landscape attributes were not treated as flood evidence.
2. Query Microsoft Planetary Computer's Sentinel-1 RTC catalogue for August–November 2025. Process Sentinel-1A and Sentinel-1C separately by relative orbit. Download the VV and VH calibrated gamma0 power subsets and mosaic slices within an acquisition. Source identifiers, unsigned asset URLs and acquisition times are saved in `data/catalogues`.
3. Use the provider's radiometric terrain correction and orthorectification; do not calibrate a second time. Align the scenes onto one 20 m grid with average resampling. Apply a 3×3 mean in linear power with a complete valid neighbourhood, then convert using `10 log10(power)`; saved dB rasters use a ×100 integer scale.
4. For each platform/orbit, form a median baseline from **1 August–15 September 2025**, requiring at least two valid dates per pixel. This avoids assuming the wet late-September/October period was flood-free.
5. Exclude ESA WorldCover 2021 permanent-water class 80 (**369.26 km²**) and persistent dark water in at least two-thirds of baseline observations (VV below −17 dB and VH below −23 dB). Exclude terrain steeper than 5° using Copernicus DEM GLO-30 (**3,302.70 km²**, which can overlap the water exclusion). Missing data and insufficient baseline remain unclassified.
6. Central detection requires **event VV < −16 dB, event VH < −22 dB, and VV at least 3 dB below its baseline**. Keep connected patches of at least 9 pixels (0.36 ha), using eight-neighbour connectivity. Strict thresholds are −17/−23/4 dB; permissive thresholds are −15/−21/2 dB. These are declared screening thresholds, not locally calibrated universal water limits.
7. Compute areas by counting 20×20 m pixel centres within communes. The rasterized study area is 4,947.5488 km² versus the vector area of 4,947.5243 km². Export dated classifications, monthly and combined unions, observation counts and detection frequency. Frequency means detections divided by eligible observations; it does not measure days underwater.

The source pixel spacing is 10 m and native radar resolution approximately 20×22 m. Outputs use a 20 m grid with approximately **60 m smoothing support**; they do not resolve independent 20 m flood details.

## Cross-checks and issues

- CEMS activation **EMSR848** supplies observed flood polygons for 26 October, 1 November and 4 November UTC. They overlap about 78.39% of the supplied boundary. Compare only common analysed/eligible pixels, use observed polygons, and keep modelled flood/depth products separate.
- CEMS uses Sentinel-1 imagery shared with this analysis. Pixel agreement is corroboration between processing methods, **not independent ground-truth accuracy**. A separate ALOS-2 product from 2 November was downloaded but lacks an observation footprint and has repaired invalid geometries; it is supplementary context only.
- Catalogue/source-table timestamps and a copied CEMS XML identifier disagree in places. Native Sentinel catalogue acquisition times were used. These discrepancies are documented in the reference inventory.
- The true late-October flood peak may fall between the available image times. The reported largest observation must not be called the true event maximum.
- Rice cultivation, harvest, wet soil, aquaculture changes and other seasonal changes can resemble inundation. The August–September baseline and threshold sensitivity help assess this issue but do not eliminate it.
- Urban structures and vegetation can brighten over floodwater; a dark-water detector can miss those floods. Wind-roughened water and small/narrow flooded surfaces may also be missed. No detection is not evidence that a place remained dry.
- The 5° terrain screen reduces false detections but is not a complete radar-shadow/layover mask. Excluded mountains, water and unobserved pixels need separate treatment in subsequent studies.
- WorldCover is a **2021** reference. Cropland and built-up overlaps describe historical land-cover classes, not confirmed 2025 crop losses or damaged buildings.
- There are no field observations or calibrated hydraulic depths in this analysis. Do not infer water depth, casualties, property damage or population impacts from these area estimates.

## Files to use

- **Start with cems_reference_by_date.gpkg and cems_commune_summary.csv** for the official observed-reference analysis.
- **maps/04_cems_official_observed_flood_reference.png**: the main three-date reference map.
- `hue_flood_2025.gpkg`: commune summaries and vector polygons of the combined detected union; open in ArcGIS Pro or QGIS.
- `commune_flood_summary.csv`: all 40 communes, observed maxima, October/November unions, sensitivity, coverage and historical land-cover overlap.
- `flood_by_commune_and_date.csv`: one row per commune per observation.
- `flood_timeseries.csv`: region-wide observation totals.
- `rasters/`: dated class maps, monthly/combined unions, observation counts and detection frequency.
- `cems_comparison.csv` and `validation_report.json`: numerical cross-checks and verification evidence.
- `baseline_holdout_diagnostic.csv`: background-change diagnostic using the last baseline date as a held-out observation.
- `maps/`: presentation maps and charts, when rendered.
- `../data/processed/sentinel1/`: the 52 downloaded VV/VH acquisition mosaics in calibrated gamma0 power, before the spatial filtering used in classification.

Daily raster classes: **0 outside study area; 1 evaluated/no detection; 2 inundation detected; 3 historical or baseline water; 4 steep terrain; 5 insufficient baseline/ancillary data; 6 no event observation**. Combined union raster classes differ: 0 outside, 1 ever evaluated/no detection, 2 detected at least once, 3 never eligible. Monthly binary rasters use 1 detection, 0 no detection including exclusions, 255 outside: read them with daily coverage layers.

## Sources

- [Microsoft Planetary Computer Sentinel-1 RTC metadata](https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-1-rtc) and [RTC documentation](https://planetarycomputer.microsoft.com/docs/tutorials/customizable-rtc-sentinel1/).
- [Copernicus DEM GLO-30 collection](https://planetarycomputer.microsoft.com/api/stac/v1/collections/cop-dem-glo-30) and [ESA WorldCover collection](https://planetarycomputer.microsoft.com/api/stac/v1/collections/esa-worldcover).
- [Copernicus EMS activation EMSR848](https://mapping.emergency.copernicus.eu/activations/EMSR848/) and [Sentinel Asia October 2025 activation](https://sentinel-asia.org/EO/2025/article20251026VN.html).
- [CDSE SAR flood change tutorial](https://documentation.dataspace.copernicus.eu/APIs/openEO/openeo-community-examples/python/FloodNDWI/flood_SAR.html) and [UN-SPIDER flood-mapping limitations](https://un-spider.org/advisory-support/recommended-practices/recommended-practice-flood-mapping/in-detail).

Prepared from the supplied boundaries and downloaded data on 9 September 2026. This is an observed-extent analysis, not a flood forecast.

## Baseline stability diagnostic

The last pre-event observation was classified against the remaining baseline dates. Detections below show background change and possible baseline instability; these dates are not independently known to be dry, so this is not a false-positive-rate or accuracy estimate.

| Platform / orbit | Held-out date (UTC) | Background detection (km²) | Share of eligible area |
|---|---|---:|---:|
| sentinel-1a / 18 | 2025-09-14 | 0.00 | 0.00% |
| sentinel-1a / 55 | 2025-09-05 | 0.08 | 0.01% |
| sentinel-1c / 18 | 2025-09-08 | 0.52 | 0.04% |

## Verification

1,157 computational checks passed; 0 failed. Original shapefile hashes are unchanged. Raster area totals, commune sums, coverage masks, date counts, and GIS geometry were checked. Vector corner-touch artefacts were repaired without changing detected area. Computational consistency does not establish flood-mapping accuracy; the reference comparison above documents the substantial omission issue.
