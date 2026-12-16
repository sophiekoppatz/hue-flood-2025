# HUE-001: aufgezeichneter KI-Vorschlag (13.12.2026)

Dies ist ein gespeicherter Vorschlag, keine Entscheidung. Erstellt von Claude (Opus 5.5) am
13.12.2026 in einer Chat-Sitzung. **Das Foto selbst wurde nicht angesehen**: Es lagen nur der
Seitentext und die Bildunterschriften vor (über ein Seiten-Abrufwerkzeug, gespeicherte Kopie vom
10.10.2026). Die Kartenprodukte wurden für diesen Vorschlag nicht herangezogen.

## Aufgabe (Prompt, sinngemäß)

> Lies nur die Quelle SRC-HUE-001 und die Bildunterschrift von Foto 1. Trenne: was im Foto
> sichtbar sein soll, was die Quelle berichtet, was nur gefolgert ist. Schlage für den Ort
> SITE-HUE-001 ein Label aus {flooded, visibly_dry, leer} mit Zeitpunkt vor. Lass Unbekanntes
> leer. Schau keine Flutkarte an.

Klassen (aus `kraken_crawler/config/project_hue_floods.json`): *flooded* = Wasser am genannten Ort
zur genannten Zeit sichtbar oder ausdrücklich berichtet; *visibly_dry* = Ort sichtbar ohne Wasser.

## Getrennte Aussagen

| # | Aussage | Art | Grundlage | Sicherheit |
|---|---|---|---|---|
| 1 | Am Pavillon Nghênh Lương Đình steht Wasser | soll sichtbar sein | Bildunterschrift Foto 1 | **nicht geprüft** – Bild nicht angesehen |
| 2 | Wassertiefe etwa 0,5 m | berichtet | Bildunterschrift; Fließtext der vietnamesischen Seite | Quellaussage, Messweise unbekannt |
| 3 | Zeit: Montagmorgen = 27.10.2025 | berichtet | „Monday morning“; Sonntag = 26.10.2025; vi-Seite „sáng 27/10“, datiert 27.10.2025 | hoch für das Datum, Uhrzeit unbekannt |
| 4 | Foto vor ca. 10:18–11:18 (+07) aufgenommen | gefolgert | Veröffentlichungszeit | hoch |
| 5 | Foto vor 08:55 (+07) aufgenommen | gefolgert | Unix-Zeiten im Dateinamen | **niedrig** – vermutlich Upload-Zeit, nicht belegt |
| 6 | Das Wasser bedeckt Land (Ufer/Platz), nicht nur den Flussverlauf | gefolgert | „flooded by 0.5 meter“ an einem Uferbauwerk | mittel – am Bild prüfen |
| 7 | Um 05:43 (+07) war der Ort bereits überflutet | gefolgert | Text: Wasser trat schon Sonntagnacht in die Imperial City; Fluss stieg weiter | **niedrig bis mittel** – Uhrzeit des Fotos unbekannt, Wasser stieg |

## Vorschlag

- Label: **flooded** am 27.10.2025, Vormittag (vor ca. 10:18 +07).
- Für den Zeitpunkt 05:43 (+07): **kein Label vorgeschlagen**, nur Hinweis „wahrscheinlich bereits
  überflutet, nicht belegt“.
- Offene Gegenfragen: Zeigt das Foto Wasser auf Land? Wo stand die Kamera? Ist eine unabhängige
  Quelle mit Uhrzeit auffindbar (z. B. Hue-S, Behördenfotos, Social-Media-Beitrag mit Zeitstempel)?
