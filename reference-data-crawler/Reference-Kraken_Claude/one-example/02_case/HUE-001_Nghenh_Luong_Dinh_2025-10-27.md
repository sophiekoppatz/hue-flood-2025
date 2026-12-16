# HUE-001: Nghênh Lương Đình, Morgen des 27. Oktober 2025

Stand: 13. Dezember 2026. Status: **vorläufig, New**. Link-only (keine Bilder gespeichert).

## Warum dieser Fall

Das Repo `hue-flood-2025` hat eine Sentinel-1C-Aufnahme vom **27.10.2025 um 05:43 Vietnamzeit**
(2025-10-26T22:43:02Z, Orbit 18). Für denselben Morgen gibt es ein datiertes Foto mit Ortsangabe
und Wassertiefe. Damit ist dies der Fall mit dem kleinsten bekannten Abstand zwischen Foto und
Satellitenaufnahme. Andere Kandidaten (Imperial City am 29.10. nachmittags) liegen 2–3 Tage von
der nächsten Aufnahme entfernt.

## Quelle

- Originalseite: https://e.vnexpress.net/photo/environment/torrential-rain-and-dam-discharge-flood-hue-4956219.html
  (VnExpress International, Fotostrecke „Torrential rain and dam discharge flood Hue“, Byline Vo Thanh)
- Originalbild (Foto 1 der Strecke): https://vcdn1-vnexpress.vnecdn.net/2025/10/27/1_1761530156-1761531920.jpg
- Herausgeber / Urheber: VnExpress. Byline Vo Thanh; das Standfoto selbst hat keinen Fotografen-Credit
  (nur das Video ist „Video by Vo Thanh“ gekennzeichnet).
- Bildunterschrift (Quelle): Der Pavillon Luong Dinh vor der Imperial City sei am Montagmorgen
  0,5 m überflutet.
- Zweite Seite derselben Redaktion: https://vnexpress.net/lu-bua-vay-do-thi-hue-4956023.html
  (vietnamesisch, veröffentlicht Mo 27.10.2025 10:22 GMT+7). Im Fließtext: Nghênh Lương Đình am
  Morgen des 27.10. 0,5 m überflutet. **Nicht unabhängig** (gleiche Redaktion, gleicher Reporter).
- Repost: Báo Hà Tĩnh, https://baohatinh.vn/lu-bua-vay-do-thi-hue-post298200.html (nur verknüpft).

## Datum und Zeit

| Feld | Wert | Herkunft |
|---|---|---|
| Beobachtung (Datum) | 2025-10-27 | „Monday morning“ in der Bildunterschrift; Sonntag war der 26.10.2025, also Montag = 27.10. Bestätigt durch die vietnamesische Seite („sáng 27/10“, datiert 2025). |
| Beobachtung (Uhrzeit) | **unbekannt** – „Morgen“, spätestens vor Veröffentlichung | Obergrenze: 10:18 (Anzeige in PT umgerechnet) bzw. 11:18 (Metadaten) Vietnamzeit; die vietnamesische Seite erschien 10:22. |
| Hinweis (nicht belegt) | Bild-Dateiname enthält die Unix-Zeiten 1761530156 und 1761531920 = 08:55 und 09:25 Vietnamzeit am 27.10.2025 | Vermutlich Upload-/Verarbeitungszeit im Redaktionssystem, **nicht** Aufnahmezeit. Nur als Hinweis. |
| Veröffentlichung | Anzeige: 26.10.2025 20:18 PT; Metadaten: 27.10.2025 11:18 +07:00 | Widerspruch auf der Seite selbst, festgehalten, nicht aufgelöst. |
| Abruf | 2026-12-12/13 (Seiten-Abrufwerkzeug, gespeicherte Kopie vom 2026-10-10) | Wird beim ersten echten Lauf von `collect_hue001.py` neu und genau protokolliert. |

## Ort

- Benannter Ort: Nghênh Lương Đình (Pavillon am Ufer des Hương; laut Quelle „vor der Imperial
  City“; genaue Lage per OSM bestätigen). Verwaltungseinheit vermutlich **Phường Phú Xuân** – **noch zu prüfen** gegen
  `Hue_Commune_2025.shp`, sobald Koordinaten feststehen.
- Kamerapunkt: **unbekannt** (keine EXIF/GPS gelesen, keine Koordinate in der Quelle).
- Blickrichtung: **unbekannt**.
- Abgebildeter Bereich (Footprint): **unbekannt**. Ohne Sicht auf das Foto lässt sich nicht sagen,
  ob Wasser auf festem Land (Ufer, Platz, Straße) oder nur der erhöhte Fluss zu sehen ist.
- Räumliche Unsicherheit: noch nicht beziffert. Vorschlag für die Prüfung: Pavillon-Polygon aus
  OpenStreetMap + Puffer, Größe vom Reviewer festlegen.

## Beobachtbar vs. berichtet

| Aussage | Art | Status |
|---|---|---|
| Wasser 0,5 m am Pavillon | berichtet (Bildunterschrift, Fließtext) | Quellaussage, nicht unabhängig gemessen |
| Fläche um den Pavillon steht unter Wasser | soll sichtbar sein | **Foto noch nicht angesehen** – muss im Cross-Review am Bild bestätigt werden |
| Wasser in der Imperial City (Mai Thúc Loan, Lê Thánh Tôn) seit Sonntagnacht | berichtet (Fließtext) | anderer Ort, nur Kontext |

## Vorgeschlagenes Label

**flooded** – vorläufig, gestützt auf die Bildunterschrift. Begründung und Gegenfragen stehen in
`04_processing/HUE-001_ai_interpretation_2026-12-13.md`.

## Nutzung

„© Copyright 1997-2026 VnExpress.net. All rights reserved.“ Keine Lizenz. → **link-only**:
Link, Metadaten und eigene Beschreibung speichern; das Bild nicht herunterladen, nicht weitergeben.
Für ein lokales Bild (z. B. zum Ausmessen) vorher Erlaubnis bei VnExpress einholen.

## Was fehlt

1. Menschliche Sichtprüfung des Fotos: Ist Wasser auf Land zu sehen, welcher Ausschnitt?
2. Kamerapunkt, Blickrichtung, Footprint, räumliche Unsicherheit.
3. Uhrzeit der Aufnahme (wichtig: Satellit 05:43, Foto „Morgen“ – das Wasser stieg weiter).
4. Bestätigung der Verwaltungseinheit über das Shapefile.
5. Unabhängige zweite Quelle für denselben Ort am selben Morgen.
6. Reviewer, Datum, Begründung.

## Erklärung für Einsteiger

Das Foto zeigt laut seiner Bildunterschrift einen bekannten Pavillon in Huế, der am Morgen des
27. Oktober 2025 etwa einen halben Meter unter Wasser stand. Nützlich ist es, weil Ort, Tag und
Tageszeit genannt sind und am selben Morgen um 05:43 Uhr ein Radarsatellit über Huế aufgenommen
hat. Noch kann es keinen Kartenpixel bestätigen: Wir kennen weder den genauen Kamerastandort noch
den Bildausschnitt noch die Uhrzeit, und das Wasser stieg an diesem Tag weiter. Wenn das Foto am
Bild selbst bestätigt und der Bereich auf der Karte eingezeichnet ist, kann es einen Einzelfall-
Abgleich für den 27.10.2025 stützen – aber keine Genauigkeit der ganzen Karte messen.
