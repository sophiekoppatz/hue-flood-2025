# HUE-001 Kartenabgleich – erst nach Teil B des Cross-Review öffnen

Alle Werte stammen aus Dateien, die schon im Repo liegen (gelesen am 13.12.2026). Nichts davon ist
Bodenwahrheit; geprüft wird hier die Karte, nicht die Referenz.

## Passende Aufnahmen

| Produkt | Aufnahmezeit | Abstand zum Foto (Morgen 27.10., vor ca. 10:18 +07) |
|---|---|---|
| Eigenes Sentinel-1-Screening, `2025-10-26_sentinel-1c_r18` | 2025-10-26T22:43:02Z = **27.10. 05:43 (+07)** | Foto 0 bis ca. 4,5 h **nach** der Aufnahme |
| CEMS EMSR848 AOI07 „Xu Hue“ DEL_PRODUCT v1 (Sentinel-1) | Repo-Katalog: 22:43 UTC; CEMS-Aktivierungs-JSON: **23:43 UTC** (Widerspruch, siehe `data/reference/reference_inventory.json`) | dieselbe Aufnahme |
| Nächste Aufnahme | 2025-11-01T22:43Z = 02.11. 05:43 (+07) | 6 Tage später, nicht vergleichbar |
| Nicht im Repo: CEMS EMSR848 AOI04 DEL_PRODUCT (ICEYE) | 2025-10-31T03:49 UTC laut Aktivierungs-JSON | 4 Tage später; Produkt wurde nicht heruntergeladen |

## Was die Karten auf Ebene der Verwaltungseinheit zeigen

Phường **Phú Xuân** (vermutete Einheit des Pavillons, noch zu bestätigen):

| Produkt, 27.10. 05:43 (+07) | Phú Xuân bewertet | kartierte Flutfläche |
|---|---|---|
| CEMS AOI07 observedEventA | 100 % | **0,0 km²** |
| Eigenes Screening (central) | 7,73 von 10,36 km² bewertet | **0,0 km²** |

Beide Karten zeigen in Phú Xuân zu diesem Zeitpunkt **keine** Überflutung.

## Was das bedeutet – und was nicht

- Bestätigt der Review „flooded“ für einen Bereich in Phú Xuân, wäre das ein **möglicher
  Auslassungsfehler** beider Karten. Das passt zum bekannten Problem, dass Radar überflutete
  bebaute Flächen schlecht erkennt (Hauswände erzeugen helle Rückstreuung statt dunkler
  Wasserflächen). Ob das hier zutrifft, ist **nicht geprüft**.
- Es ist **kein Beweis**, solange (1) die Uhrzeit des Fotos unbekannt ist – das Wasser stieg an
  diesem Tag weiter, um 05:43 kann es niedriger gewesen sein –, (2) der Footprint fehlt und (3) die
  Lage des Pavillons in Phú Xuân nicht bestätigt ist.
- Der Pixel-Abgleich (Footprint gegen Raster bzw. CEMS-Polygone) ist noch nicht gemacht.
  Schritt dafür: Footprint aus `site_register.csv` mit `outputs/rasters/…` (Aufnahme
  2025-10-26_sentinel-1c_r18) und `data/reference/EMSR848_AOI07_DEL_PRODUCT_v1/…observedEventA…`
  verschneiden; auch `post_event_analysis_coverage` und mögliche „nicht analysiert“-Flächen prüfen.
- Ein einzelner Fall misst keine Kartengenauigkeit.
