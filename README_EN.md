# OrganoidSkills

A collection of skills that equips AI to interpret and analyze organoid images and imaging data for scientific research.

[Visit the website](https://zjdevo.github.io/organoidskills/)

[简体中文](README.md) | **English** | [Español](README_ES.md) | [Français](README_FR.md) | [Deutsch](README_DE.md) | [Português (Brasil)](README_PT_BR.md) | [日本語](README_JA.md) | [한국어](README_KO.md)

OrganoidSkills combines Codex skills for evidence-based organoid research with local image analysis. It measures candidate structures in microscopy images and helps assess tissue identity, maturity and function using sample provenance, staining, expression, reference atlases and functional assays.

## Skills

Open this project in Codex and invoke `$organoid-analysis` for unknown or multiple tissue origins. Six organ-specific skills are also available.

| Skill | Research focus |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | Intestinal region, epithelial structure and cell lineages |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | Hepatocyte-like, cholangiocyte-like and mixed models |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | Dorsal forebrain and cortex, progenitors, stress and atlas mapping |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | Nephron segments, collecting system and off-target populations |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | Airway and alveolar lineages and functional evidence |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | Ductal, acinar, endocrine and tumor-origin evidence |

The skills can use images, masks, sample metadata and supplied staining, qPCR, single-cell mapping or functional results. Conclusions identify their sample-level evidence and missing controls. The current skill instructions, evidence matrices and literature index are written in Chinese. See the [shared evidence rules](.agents/skills/organoid-analysis/static/core/evidence.md), [literature index](.agents/skills/organoid-analysis/references/literature-index.md) and [report template](.agents/skills/organoid-analysis/references/report-template.md).

## Installation and image analysis

The following PowerShell commands use Python 3.12 and the locked dependencies. The 2D model download is approximately 2 MB and is verified against its pinned SHA-256 hash. The model is required for automatic 2D segmentation.

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- **2D brightfield** accepts PNG, JPEG and single-plane TIFF or OME-TIFF. `--spacing-um X,Y` supplies calibration. The pinned OrganoID model uses a default foreground threshold of 0.5. `--min-size` is expressed in native image pixels, and `--min-focus` accepts a locally chosen focus threshold. [OrganoID study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- **3D fluorescence** accepts confocal and light-sheet TIFF or OME-TIFF stacks with a channel that covers the whole structure. X, Y and Z calibration are required. Series, channel and time selectors are zero-based. Use `--axes ZYX` for a TIFF with ambiguous axis labels and `--spacing-um X,Y,Z` for missing calibration.
- The 3D workflow applies physical-scale smoothing, Otsu thresholding and connected-component labeling. `--threshold`, `--min-size` and optional `--seed-prominence-um` control segmentation. Reported mask volume is the labeled voxel count multiplied by voxel volume. Review contacts, split objects and cavities in the overlays. [3DCellScope study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- An imported mask must align pixel-for-pixel with the selected image plane or volume. Positive integers identify instances and zero is background. Use `--mask-kind binary` to label connected foreground components.

## Batch inputs

Pass a directory to `--input`. A `--samples samples.csv` file selects its listed images and associates metadata with them. Image paths are relative to the input directory, or to the image's parent for a single input file. Mask paths are relative to the CSV. Nonempty per-row selectors and spacing override global options and must agree with image metadata. Alternatively, `--mask-dir` matches a TIFF or PNG mask by filename stem.

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

## Outputs and review

Each run needs a new or empty output directory. A failed field is recorded while other fields continue, and the command returns a nonzero status.

| Output | Contents |
|---|---|
| `fields.csv` | Field-level counts, calibration, review flags and errors |
| `objects.csv` | Object IDs, coordinates, 2D measurements or 3D mask volumes |
| `field-*/labels.ome.tif` | Integer instance labels on the original grid |
| `field-*/overlay*.png` | 2D outlines or physically scaled YX, ZX and ZY sections |
| `run.json` | Input hashes, selected axes, calibration, parameters, software and output paths |

Review flags include border contact, possible touching objects, low contrast, empty fields and low focus when a threshold is supplied. Check overlays and compare against annotations from matching acquisition conditions.

## Validation

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

The benchmark CSV contains `prediction,reference,domain` paths relative to the CSV. Set `reference_kind=binary` for a binary reference. Matching defaults to IoU ≥ 0.5 and reports object F1, matched IoU, count error, Dice and relative size error by domain.

On 12 annotated human intestinal fields, the default 2D model achieved object F1 of 0.574. In two four-field brain-organoid groups, F1 was 0.087 and 0.000. Use manually reviewed or locally validated masks for these conditions. Native 3D input and output were exercised on public colon and pancreatic examples. Independent whole-organoid 3D ground truth remains needed for a volume-accuracy assessment. The [validation record](validation/README.md) gives datasets, parameters and reproduction details in Chinese.

