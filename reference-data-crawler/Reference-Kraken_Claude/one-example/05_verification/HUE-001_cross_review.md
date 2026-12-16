# HUE-001 Cross-Review-Blatt

**Reihenfolge einhalten:** Teil A und B ausfüllen, **bevor** `06_map_check/` geöffnet wird.
So bleibt die Referenz unabhängig von der Karte.

## Teil A – Quelle prüfen (Reviewer 1)

Original: https://e.vnexpress.net/photo/environment/torrential-rain-and-dam-discharge-flood-hue-4956219.html (Foto 1)

| Prüfpunkt | Antwort |
|---|---|
| Ist Foto 1 der Pavillon Nghênh Lương Đình? (ja/nein/unklar) | |
| Ist Wasser **auf Land** zu sehen (Platz, Ufer, Weg, Bauwerk)? | |
| Welche Fläche ist im Bild zu sehen? (kurz beschreiben) | |
| Geschätzter Kamerastandort (Koordinate oder Beschreibung) | |
| Blickrichtung (z. B. nach Norden zur Zitadelle) | |
| Gibt es Hinweise auf die Uhrzeit (Licht, Schatten, Menschen)? | |
| Stimmen Bildunterschrift und Bild überein? | |

## Teil B – Referenz festlegen (Reviewer 1)

| Feld | Eintrag |
|---|---|
| Label (flooded / visibly_dry / unsicher) | |
| Gilt für Datum/Uhrzeit (+07) | |
| Unsicherheit Zeit (z. B. ± Stunden) | |
| Fläche: Punkt oder Polygon (WKT oder OSM-ID) | |
| Räumliche Unsicherheit in m | |
| Verwaltungseinheit laut `Hue_Commune_2025.shp` | |
| Begründung (2–3 Sätze) | |
| Name, Datum | |

## Teil C – Zweitprüfung (Reviewer 2, ohne Teil B zu kennen)

| Feld | Eintrag |
|---|---|
| Label | |
| Zeit | |
| Stimmt mit Reviewer 1 überein? Falls nein: Einigung / bleibt „unsicher“ | |
| Name, Datum | |

## Teil D – Entscheidung

| Feld | Eintrag |
|---|---|
| Entscheidung (Verified / Rejected / On hold / Under review) | |
| In `review_register.csv` eingetragen? | |
| Erst jetzt: Karte geprüft (`06_map_check/`)? Ergebnis | |
