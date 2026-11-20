# Hue reference-photo geolocation estimate

## Result

The strongest visual match is **Tự Do Stadium (Independence Stadium), Huế, Vietnam**. The oval stadium, the Hương/Perfume River immediately to the north, and the distinctive **Trường Tiền Bridge** align with the supplied oblique aerial photograph.

This package contains two shapefiles because the ESRI Shapefile format supports only one geometry type per layer:

- `hue_photo_points.*` — four landmark/interpretation points.
- `hue_photo_polygons.*` — the mapped stadium outline, an approximate visible-scene envelope, and a camera-position uncertainty area.
- `features.csv` — readable inventory of every feature and its confidence.
- `preview_map.png` — simple visual QA plot without a basemap.
- `provenance/` — source metadata and the OpenStreetMap extract used for the stadium outline.
- `validation_report.json` — structural checks performed without GDAL/OGR.
- `manifest_sha256.txt` — file-integrity hashes.

All GIS layers use **WGS 84 (EPSG:4326)**.

## Accuracy and confidence

`conf_pct` is a transparent, subjective interpretation confidence. `err_m` is a conservative expected horizontal uncertainty for points, or typical boundary uncertainty for polygons. These are not survey statistics and have not been verified with ground control.

| Feature | Confidence | Estimated uncertainty |
|---|---:|---:|
| Tự Do Stadium center | 98% | about 20 m |
| Tự Do Stadium mapped outline | 98% | about 15 m |
| Trường Tiền Bridge center | 95% | about 30 m |
| Approximate photo scene center | 60% | about 300 m |
| Approximate visible scene envelope | 45% | about 350 m at the boundary |
| Estimated drone ground position | 25% | about 500 m |

The mapped stadium polygon has an approximate local-planar area of **28,199 m²**.

## Important limitations

- The JPEG contains **no EXIF metadata**, including no GPS position, timestamp, altitude, camera model, or orientation.
- The photograph is oblique and was not orthorectified; lens parameters, camera altitude, and ground-control points are unknown.
- Floodwater obscures streets and property boundaries.
- The `PHOTO_EXT` polygon is only a conservative scene envelope. It is **not** a mapped flood boundary.
- The `CAM_EST` point and `CAM_UNC` polygon are rough visual estimates and should not be used for navigation, cadastral work, emergency dispatch, or legal decisions.

For higher accuracy, match at least four surveyed ground-control points visible in the original-resolution image, obtain the drone GPS/flight log, and orthorectify the photograph against a recent basemap or orthophoto.

## Sources and attribution

- Source image: `z7174836938657_d06717461cdbf94bb730ad43e7256e9a.jpg` (referenced only; the image was not modified or repackaged).
- Tự Do Stadium: https://www.openstreetmap.org/way/239290087
- Trường Tiền Bridge: https://www.openstreetmap.org/way/174759688
- OpenStreetMap data: © OpenStreetMap contributors, licensed under ODbL 1.0: https://www.openstreetmap.org/copyright

Created on 2026-09-28 in `Hue_Photo_Geolocation_Estimate_2026-09-28`.
