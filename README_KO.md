# OrganoidSkills

과학 연구를 위해 오가노이드 이미지와 영상 데이터를 해석하고 분석하는 능력을 AI에 제공하는 스킬 모음입니다.

[프로젝트 웹사이트 방문](https://zjdevo.github.io/organoidskills/)

[简体中文](README.md) | [English](README_EN.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Deutsch](README_DE.md) | [Português (Brasil)](README_PT_BR.md) | [日本語](README_JA.md) | **한국어**

OrganoidSkills는 오가노이드 연구용 Codex 스킬과 로컬 현미경 이미지 분석 도구를 제공합니다. 이미지에서 후보 구조를 측정하고 시료의 출처, 염색, 유전자 발현, 참조 아틀라스와 기능 분석 결과를 바탕으로 조직 정체성, 성숙도, 기능을 평가합니다.

## Codex 스킬

Codex에서 이 프로젝트를 열고 조직의 출처가 불분명하거나 여러 조직을 함께 분석하는 경우 `$organoid-analysis`를 호출하세요. 장기별로 특화된 스킬도 여섯 가지 제공됩니다.

| 스킬 | 주요 분석 대상 |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | 장의 부위, 상피 구조 및 세포 계통 |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | 간세포 유사 모델, 담관세포 유사 모델 및 혼합 모델 |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | 등쪽 전뇌와 대뇌피질, 전구세포, 스트레스 및 아틀라스 대조 |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | 네프론 분절, 집합관계 및 비표적 세포군 |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | 기도 및 폐포 세포 계통과 기능적 근거 |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | 췌관, 선방 및 내분비 세포 계통과 종양 유래에 대한 근거 |

이미지, 마스크, 시료 메타데이터와 함께 염색, qPCR, 단일세포 아틀라스 매핑 및 기능 분석 결과를 사용할 수 있습니다. 판정에는 시료별 근거와 누락된 대조군이 표시됩니다. 스킬 지침, 근거를 정리한 표, 문헌 색인은 중국어로 작성되어 있습니다. [공통 근거 기준](.agents/skills/organoid-analysis/static/core/evidence.md) · [문헌 색인](.agents/skills/organoid-analysis/references/literature-index.md) · [보고서 양식](.agents/skills/organoid-analysis/references/report-template.md)

## 설치 및 이미지 분석

프로젝트 루트에서 다음 PowerShell 명령을 실행하세요. Python 3.12와 `uv.lock`에 고정된 의존성을 사용합니다. 2D 모델 다운로드 용량은 약 2 MB이며 SHA-256 해시를 검증합니다. 이 모델은 2D 자동 분할에 사용됩니다.

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- **2D 명시야.** PNG, JPEG, 단일 평면 TIFF 또는 OME-TIFF를 지원합니다. `--spacing-um X,Y`로 픽셀 간격을 지정할 수 있습니다. OrganoID 모델의 기본 전경 임계값은 0.5입니다. `--min-size`는 원본 이미지의 픽셀 수를 기준으로 합니다. `--min-focus`에는 촬영 조건에 맞춰 정한 초점 점수 임계값을 지정할 수 있습니다. [OrganoID 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- **3D 형광.** 공초점 현미경 또는 광시트 현미경으로 촬영한 TIFF 및 OME-TIFF 스택을 지원합니다. 구조 전체를 보여 주는 채널과 X, Y, Z축의 보정 정보가 필요합니다. 시리즈, 채널, 시점의 인덱스는 0부터 시작합니다. TIFF의 축 순서가 명확하지 않으면 `--axes ZYX`로 지정하고, 보정 정보가 없으면 `--spacing-um X,Y,Z`로 간격을 입력하세요.
- 3D 처리에서는 물리적 길이 척도를 기준으로 평활화하고 Otsu 임계값을 적용한 뒤 연결 성분에 라벨을 지정합니다. `--threshold`, `--min-size` 및 선택 옵션 `--seed-prominence-um`으로 분할을 조정할 수 있습니다. 마스크 부피는 라벨이 지정된 복셀 수에 복셀 하나의 부피를 곱해 계산합니다. 겹쳐 표시한 이미지에서 서로 맞닿은 구조, 분리된 구조 및 공동을 확인하세요. [3DCellScope 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- 가져오는 마스크는 선택한 이미지 평면이나 볼륨과 픽셀 단위로 일치해야 합니다. 양의 정수는 개별 객체를, 0은 배경을 나타냅니다. 이진 마스크의 전경을 연결 성분별로 라벨링하려면 `--mask-kind binary`를 사용하세요.

## 일괄 처리

`--input`에 디렉터리를 지정합니다. `--samples samples.csv`를 사용하면 CSV에 나열된 이미지만 선택하고 해당 메타데이터를 연결합니다. 이미지 경로는 입력 디렉터리를 기준으로 하며 단일 파일이면 해당 파일이 있는 디렉터리를 기준으로 합니다. 마스크 경로는 CSV 파일의 위치를 기준으로 합니다. 행별로 지정한 선택값과 간격은 공통 옵션보다 우선하며 이미지 메타데이터와 일치해야 합니다. `--mask-dir`을 사용하면 확장자를 제외한 파일명을 기준으로 TIFF 또는 PNG 마스크를 연결합니다.

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

## 출력과 검토

실행마다 새 디렉터리 또는 비어 있는 디렉터리를 출력 위치로 사용합니다. 특정 시야의 처리가 실패하면 오류를 기록하고 나머지 시야를 계속 처리하며, 명령은 0이 아닌 종료 코드를 반환합니다.

| 출력 | 내용 |
|---|---|
| `fields.csv` | 시야별 개수, 보정 정보, 검토 표시 및 오류 |
| `objects.csv` | 객체 ID, 좌표, 2D 측정값 또는 3D 마스크 부피 |
| `field-*/labels.ome.tif` | 원본 격자에 정수로 표시한 개별 객체 라벨 |
| `field-*/overlay*.png` | 2D 윤곽 또는 실제 축 비율을 반영한 YX, ZX, ZY 단면 |
| `run.json` | 입력 해시, 선택한 축, 보정 정보, 매개변수, 소프트웨어 및 출력 경로 |

경계에 닿는 구조, 서로 맞닿았을 가능성이 있는 객체, 낮은 대비, 빈 시야 등을 검토 대상으로 표시합니다. 초점 임계값을 지정하면 초점이 맞지 않는 시야도 표시합니다. 겹쳐 표시한 이미지를 확인하고 같은 촬영 조건에서 얻은 주석과 비교하세요.

## 검증

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

벤치마크 CSV는 `prediction,reference,domain` 열을 사용합니다. 처음 두 열에는 CSV 위치를 기준으로 한 경로를 입력하고, 세 번째 열에는 평가할 데이터 그룹을 지정합니다. 이진 참조 마스크에는 `reference_kind=binary`를 사용합니다. 기본 매칭 조건은 IoU ≥ 0.5이며, 그룹마다 객체 단위 F1, 매칭된 객체의 IoU, 개수 오차, Dice 및 상대 크기 오차를 출력합니다.

기본 2D 모델의 객체 단위 F1은 주석이 있는 인간 장 오가노이드 12개 시야에서 0.574였습니다. 뇌 오가노이드의 4개 시야씩 두 그룹에서는 각각 0.087과 0.000이었습니다. 이 촬영 조건에서는 수동으로 검토했거나 자체 데이터로 검증한 마스크를 사용하세요. 3D 처리는 공개된 결장 및 췌장 예제로 확인했습니다. 부피 정확도를 평가하려면 오가노이드 전체를 대상으로 한 독립적인 3D 주석이 필요합니다. [데이터세트, 매개변수 및 재현 절차(중국어)](validation/README.md)
