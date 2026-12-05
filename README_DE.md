# OrganoidSkills

Eine Sammlung von Fähigkeiten, mit denen KI Organoidbilder und bildgebende Daten für die wissenschaftliche Forschung interpretieren und analysieren kann.

[Website besuchen](https://zjdevo.github.io/organoidskills/)

[简体中文](README.md) | [English](README_EN.md) | [Español](README_ES.md) | [Français](README_FR.md) | **Deutsch** | [Português (Brasil)](README_PT_BR.md) | [日本語](README_JA.md) | [한국어](README_KO.md)

OrganoidSkills verbindet Codex-Skills für die evidenzbasierte Organoidforschung mit lokaler Bildanalyse. Es vermisst mögliche Organoidstrukturen in Mikroskopiebildern und hilft, Gewebeidentität, Reife und Funktion anhand von Probenherkunft, Färbung, Genexpression, Referenzatlanten und Funktionsassays zu beurteilen.

## Codex-Skills

Öffnen Sie das Projekt in Codex und rufen Sie `$organoid-analysis` auf, wenn die Gewebeherkunft unbekannt ist oder mehrere Gewebe untersucht werden. Für sechs Organe stehen eigene Skills zur Verfügung.

| Skill | Schwerpunkt |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | Darmabschnitt, Epithelstruktur und Zellabstammung |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | Hepatozytenähnliche, cholangiozytenähnliche und gemischte Modelle |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | Dorsales Vorderhirn und Kortex, Vorläuferzellen, Stress und Atlasabgleich |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | Nephronsegmente, Sammelrohrsystem und unerwünschte Zellpopulationen |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | Zelltypen der Atemwege und Alveolen sowie Funktionsnachweise |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | Duktale, azinäre und endokrine Zelltypen sowie Nachweise zur Tumorherkunft |

Die Skills nutzen Bilder, Masken, Probenmetadaten und bereitgestellte Ergebnisse aus Färbungen, qPCR, Einzelzellanalysen oder Funktionsassays. Die Schlussfolgerungen führen die Belege pro Probe und fehlende Kontrollen auf. Die Skill-Anleitungen, Evidenzmatrizen und der Literaturindex liegen auf Chinesisch vor. [Gemeinsame Evidenzkriterien](.agents/skills/organoid-analysis/static/core/evidence.md) · [Literaturindex](.agents/skills/organoid-analysis/references/literature-index.md) · [Berichtsvorlage](.agents/skills/organoid-analysis/references/report-template.md)

## Installation und Bildanalyse

Führen Sie die folgenden PowerShell-Befehle im Projektverzeichnis aus. Sie verwenden Python 3.12 und die in `uv.lock` festgelegten Abhängigkeiten. Beim Herunterladen des etwa 2 MB großen 2D-Modells wird die SHA-256-Prüfsumme kontrolliert. Das Modell ist für die automatische Segmentierung in 2D erforderlich.

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- **2D-Hellfeld.** Unterstützt PNG, JPEG und TIFF oder OME-TIFF mit einer Bildebene. Geben Sie die Kalibrierung mit `--spacing-um X,Y` an. Das OrganoID-Modell verwendet standardmäßig einen Vordergrundschwellenwert von 0,5. `--min-size` bezieht sich auf Pixel im Originalbild. Mit `--min-focus` lässt sich ein für die Bildaufnahme gewählter Schärfeschwellenwert vorgeben. [OrganoID-Studie](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- **3D-Fluoreszenz.** Unterstützt konfokale und Lichtblatt-Aufnahmen als TIFF- oder OME-TIFF-Stapel. Der gewählte Kanal muss die gesamte Struktur zeigen. X, Y und Z müssen kalibriert sein. Die Indizes für Serie, Kanal und Zeitpunkt beginnen bei null. Geben Sie unklare TIFF-Achsen mit `--axes ZYX` und fehlende Kalibrierung mit `--spacing-um X,Y,Z` an.
- Der 3D-Workflow glättet auf einer physikalischen Skala, wendet die Otsu-Schwellenwertmethode an und markiert zusammenhängende Komponenten. `--threshold`, `--min-size` und optional `--seed-prominence-um` steuern die Segmentierung. Das Maskenvolumen ergibt sich aus der Anzahl markierter Voxel multipliziert mit dem Volumen eines Voxels. Prüfen Sie Berührungen, geteilte Objekte und Hohlräume in den Überlagerungsbildern. [3DCellScope-Studie](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- Importierte Masken müssen pixelgenau zur gewählten Ebene oder zum Volumen passen. Positive Ganzzahlen kennzeichnen Instanzen und null steht für den Hintergrund. `--mask-kind binary` markiert die zusammenhängenden Vordergrundkomponenten einer Binärmaske.

## Stapelverarbeitung

Übergeben Sie ein Verzeichnis an `--input`. Mit `--samples samples.csv` werden die im CSV aufgeführten Bilder verarbeitet und den Metadaten zugeordnet. Bildpfade sind relativ zum Eingabeverzeichnis oder bei einem Einzelbild zu dessen übergeordnetem Ordner. Maskenpfade sind relativ zur CSV-Datei. In einer Zeile angegebene Auswahlwerte und Abstände haben Vorrang vor den globalen Optionen und müssen zu den Bildmetadaten passen. `--mask-dir` ordnet TIFF- oder PNG-Masken anhand der Dateinamen ohne Erweiterung zu.

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

## Ausgaben und Prüfung

Für jeden Lauf ist ein neues oder leeres Ausgabeverzeichnis erforderlich. Tritt bei einem Bildfeld ein Fehler auf, protokolliert das Programm den Fehler, verarbeitet die übrigen Felder und liefert einen Rückgabewert ungleich null.

| Ausgabe | Inhalt |
|---|---|
| `fields.csv` | Objektzahlen, Kalibrierung, Prüfhinweise und Fehler pro Bildfeld |
| `objects.csv` | Objekt-IDs, Koordinaten, 2D-Messwerte oder 3D-Maskenvolumina |
| `field-*/labels.ome.tif` | Ganzzahlige Instanzlabels im ursprünglichen Raster |
| `field-*/overlay*.png` | 2D-Konturen oder maßstabsgetreue YX-, ZX- und ZY-Schnitte |
| `run.json` | Eingabeprüfsummen, gewählte Achsen, Kalibrierung, Parameter, Software und Ausgabepfade |

Prüfhinweise markieren unter anderem Randkontakt, möglicherweise aneinanderliegende Objekte, geringen Kontrast, leere Felder und bei gesetztem Schärfeschwellenwert unscharfe Aufnahmen. Vergleichen Sie die Überlagerungen mit Annotationen aus vergleichbaren Aufnahmebedingungen.

## Validierung

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

Die Benchmark-CSV enthält `prediction,reference,domain`. Die ersten beiden Spalten sind Pfade relativ zur CSV-Datei, die dritte benennt die Domäne. Verwenden Sie `reference_kind=binary` für eine binäre Referenz. Die Zuordnung verwendet standardmäßig IoU ≥ 0,5. Ausgegeben werden Objekt-F1, IoU der zugeordneten Objekte, Zählfehler, Dice und relativer Größenfehler je Domäne.

Mit Standardeinstellungen erreichte das 2D-Modell auf 12 annotierten Feldern menschlicher Darmorganoide einen Objekt-F1 von 0,574. Für zwei Gruppen mit je vier Hirnorganoidfeldern betrug er 0,087 und 0,000. Verwenden Sie unter diesen Bedingungen manuell geprüfte oder anhand lokaler Daten validierte Masken. Der 3D-Workflow wurde mit öffentlichen Dickdarm- und Pankreasbeispielen getestet. Zur Beurteilung der Volumengenauigkeit fehlen noch unabhängige 3D-Annotationen ganzer Organoide. [Datensätze, Parameter und Reproduktionsschritte auf Chinesisch](validation/README.md)
