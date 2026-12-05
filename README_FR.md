# OrganoidSkills

Une collection de compétences permettant à l’IA d’interpréter et d’analyser les images et les données d’imagerie d’organoïdes pour la recherche scientifique.

[Visiter le site web](https://zjdevo.github.io/organoidskills/)

[简体中文](README.md) | [English](README_EN.md) | [Español](README_ES.md) | **Français** | [Deutsch](README_DE.md) | [Português (Brasil)](README_PT_BR.md) | [日本語](README_JA.md) | [한국어](README_KO.md)

OrganoidSkills réunit des compétences Codex pour la recherche sur les organoïdes et des outils locaux d’analyse d’images. Il mesure les structures détectées en microscopie et aide à évaluer leur identité tissulaire, leur maturité et leur fonction à partir de la provenance des échantillons, des marquages, de l’expression génique, des atlas de référence et des essais fonctionnels.

## Compétences Codex

Ouvrez le projet dans Codex et invoquez `$organoid-analysis` lorsque l’origine tissulaire est inconnue ou lorsque plusieurs tissus sont étudiés. Six compétences spécialisées sont également disponibles.

| Compétence | Champ d’analyse |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | Région intestinale, organisation épithéliale et lignages cellulaires |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | Modèles de type hépatocytaire, cholangiocytaire et mixte |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | Prosencéphale dorsal et cortex, progéniteurs, stress et comparaison aux atlas |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | Segments du néphron, système collecteur et populations cellulaires non ciblées |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | Lignages des voies aériennes et alvéolaires et données fonctionnelles |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | Lignages canalaires, acinaires et endocrines et données sur l’origine tumorale |

Les compétences exploitent les images, les masques, les métadonnées et les résultats fournis de marquage, de qPCR, de cartographie unicellulaire ou d’essais fonctionnels. Les conclusions indiquent les données disponibles pour chaque échantillon et les contrôles manquants. Les instructions des compétences, les matrices de preuves et l’index bibliographique sont en chinois. [Critères communs](.agents/skills/organoid-analysis/static/core/evidence.md) · [Index bibliographique](.agents/skills/organoid-analysis/references/literature-index.md) · [Modèle de rapport](.agents/skills/organoid-analysis/references/report-template.md)

## Installation et analyse d’images

Exécutez ces commandes PowerShell depuis la racine du projet. Elles utilisent Python 3.12 et les versions de dépendances fixées dans `uv.lock`. Le modèle 2D pèse environ 2 Mo et son empreinte SHA-256 est vérifiée après téléchargement. Il est requis pour la segmentation automatique en 2D.

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- **Fond clair 2D.** Le programme accepte les fichiers PNG, JPEG et TIFF ou OME-TIFF à un seul plan. L’option `--spacing-um X,Y` fournit la calibration. Par défaut, le seuil de détection des objets est de 0,5. `--min-size` est exprimé en pixels de l’image d’origine. `--min-focus` permet d’appliquer un seuil de netteté adapté aux conditions d’acquisition. [Étude OrganoID](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- **Fluorescence 3D.** Le programme accepte les piles TIFF ou OME-TIFF issues de microscopie confocale ou à feuille de lumière. Le canal choisi doit montrer l’ensemble de la structure et les axes X, Y et Z doivent être calibrés. L’indexation des séries, canaux et temps commence à zéro. Utilisez `--axes ZYX` pour préciser un ordre d’axes ambigu et `--spacing-um X,Y,Z` pour compléter la calibration.
- Le traitement 3D applique un lissage à l’échelle physique, un seuillage d’Otsu et un étiquetage des composantes connexes. Les options `--threshold`, `--min-size` et `--seed-prominence-um` ajustent la segmentation. Le volume du masque correspond au nombre de voxels étiquetés multiplié par le volume d’un voxel. Vérifiez les contacts, les séparations et les cavités sur les images superposées. [Étude 3DCellScope](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- Un masque importé doit être aligné pixel par pixel sur le plan ou le volume sélectionné. Les entiers positifs identifient les instances et zéro représente le fond. L’option `--mask-kind binary` étiquette les composantes connexes d’un masque binaire.

## Traitement par lots

Indiquez un répertoire avec `--input`. L’option `--samples samples.csv` sélectionne les images du CSV et leur associe les métadonnées. Les chemins d’images sont relatifs au répertoire d’entrée ou au dossier parent d’une image unique. Les chemins de masques sont relatifs au CSV. Les sélecteurs et espacements renseignés dans une ligne remplacent les options globales et doivent rester compatibles avec les métadonnées de l’image. L’option `--mask-dir` associe les masques TIFF ou PNG d’après le nom du fichier sans extension.

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

## Résultats et contrôle

Chaque exécution utilise un répertoire de sortie neuf ou vide. Si un champ échoue, le programme consigne l’erreur, poursuit le traitement des autres champs et renvoie un statut non nul.

| Sortie | Contenu |
|---|---|
| `fields.csv` | Dénombrement, calibration, alertes et erreurs par champ |
| `objects.csv` | Identifiants, coordonnées, mesures 2D ou volumes des masques 3D |
| `field-*/labels.ome.tif` | Étiquettes entières des instances sur la grille d’origine |
| `field-*/overlay*.png` | Contours 2D ou coupes YX, ZX et ZY à l’échelle physique |
| `run.json` | Empreintes des entrées, axes, calibration, paramètres, logiciels et chemins de sortie |

Les alertes signalent notamment les contacts avec le bord, les objets possiblement contigus, les faibles contrastes, les champs vides et le manque de netteté si un seuil est défini. Comparez les superpositions à des annotations obtenues dans les mêmes conditions d’acquisition.

## Validation

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

Le CSV d’évaluation contient les colonnes `prediction,reference,domain`. Les deux premières donnent des chemins relatifs au CSV et la troisième identifie le domaine. Indiquez `reference_kind=binary` pour une référence binaire. Le seuil d’appariement par défaut est IoU ≥ 0,5. Les résultats comprennent le F1 par objet, l’IoU des paires appariées, l’erreur de comptage, le Dice et l’erreur relative de taille par domaine.

Avec les paramètres par défaut, le F1 par objet atteint 0,574 sur 12 champs annotés d’organoïdes intestinaux humains. Il atteint 0,087 et 0,000 sur deux groupes de quatre champs d’organoïdes cérébraux. Dans ces conditions, utilisez des masques vérifiés manuellement ou validés sur des données locales. Le flux 3D a été testé sur des exemples publics de côlon et de pancréas. L’évaluation de la précision volumique nécessite des annotations 3D indépendantes de l’organoïde entier. [Données, paramètres et procédure de reproduction en chinois](validation/README.md)
