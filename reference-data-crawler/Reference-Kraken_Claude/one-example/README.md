# Huế-Einzelfall HUE-001 – Nghênh Lương Đình, 27.10.2025 morgens

Nach dem Muster des Ukraine-Workflows (Ngoc): ein Fall, vollständig belegt, menschlich geprüft,
bevor mehr gesammelt wird.

**Stand 13.12.2026:** 1 Fall, Status `New`, 0 Verified, kein Export.
Collector offline getestet (5 Tests bestanden). Am 13.12.2026 lief er gegen die echte Seite
(v0.1.1, `03_collection/outputs/run_2026-12-13_v011/`): Lauf 1 `new_record`, Lauf 2 `duplicate`,
keine Parser-Warnungen. Details stehen in `00_UEBERSICHT_2026-12-13.md`.

## Ablauf

Quelle → Original-Link und Metadaten (`03_collection`) → Duplikat-/Änderungsprüfung →
getrennter KI-Vorschlag (`04_processing`) → Registers und Cross-Review (`05_verification`) →
erst dann Kartenabgleich (`06_map_check`) → Entscheidung durch Menschen.

| Ordner | Inhalt |
|---|---|
| `01_sources/source_catalogue.csv` | Quellen im Format von Ngoc (Zugang, Metadaten, Nutzungsrechte, Grenzen) |
| `02_case/` | Fallbeschreibung mit Einsteiger-Erklärung |
| `03_collection/collect_hue001.py` | Collector für genau dieses Foto (nur Python-Standardbibliothek) |
| `03_collection/tests/` | Offline-Abnahmetest mit **synthetischer** Testseite |
| `04_processing/` | Aufgezeichneter KI-Vorschlag, Sichtbares/Berichtetes/Gefolgertes getrennt |
| `05_verification/` | Evidence-, Site-, Review-Register; Cross-Review-Blatt |
| `06_map_check/` | Kartenabgleich – **erst nach dem Review öffnen** |

## Nächste Schritte mit Claude Code (auf deinem Rechner)

Ordner `hue-flood-2025` in Claude Code öffnen und z. B. sagen:

1. „Führe in `reference-data-crawler/hue_single_case/03_collection/tests` die Tests aus.“
   Befehl: `python test_collect_hue001.py -v`
2. „Lass den Collector zweimal gegen die echte Seite laufen, jeweils in einen neuen Ordner unter
   `03_collection/outputs/`, und prüfe: Lauf 1 `new_record`, Lauf 2 `duplicate`, Sammlung
   unverändert (SHA-256 gleich).“ Befehl pro Lauf:
   ```
   python collect_hue001.py --output outputs/<lauf>/metadata_1.json --collection outputs/<lauf>/collection.json --run-log outputs/<lauf>/run_1.json --timeout 20
   ```
3. Wenn der Parser auf der echten Seite Warnungen meldet (`parser_warnings`), Claude Code den
   Parser anpassen lassen – die Testseite ist nur nachgebaut.
4. Danach Cross-Review (Teil A/B) von Hand, dann `06_map_check`.

Hinweis PowerShell: Befehle in PowerShell eingeben (`PS C:\...>`), **nicht** in Python (`>>>`).
