# OrganoidSkills

赋予AI以类器官图片与影像科学研究解读与分析系列技能

[访问项目网站](https://zjdevo.github.io/organoidskills/)

**简体中文** | [English](README_EN.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Deutsch](README_DE.md) | [Português (Brasil)](README_PT_BR.md) | [日本語](README_JA.md) | [한국어](README_KO.md)

用于类器官研究的 Codex 技能和本地图像分析工具。项目把自动分割与生物身份判断分开。图像工具交付候选掩膜与形态量化，技能结合样本来源、染色、表达、参考图谱和功能数据给出可核查的判断。

## 在 Codex 中使用

从本目录打开项目。用 `$organoid-analysis` 分析来源未知或跨器官的数据，也可以直接使用以下技能。

| 技能 | 主要用途 |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | 肠段、来源、上皮结构与谱系组成 |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | 肝细胞样、胆管样和混合模型 |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | 背侧前脑与皮层、祖细胞组成、应激与脑区映射 |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | 肾单位节段、集合系统和非目标群 |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | 气道样、肺泡样及分区功能 |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | 导管、腺泡、内分泌与肿瘤来源证据 |

输入可以是显微图像、已有掩膜、样本表，或已整理的染色、qPCR、单细胞图谱映射和功能结果。染色和组学判读由技能完成。缺少对照或来源记录时，报告保留可观察结果和相应证据缺项。 [共用判据](.agents/skills/organoid-analysis/static/core/evidence.md) · [文献索引](.agents/skills/organoid-analysis/references/literature-index.md) · [报告模板](.agents/skills/organoid-analysis/references/report-template.md)

## 安装与运行

从项目根目录在 PowerShell 运行。环境使用 Python 3.12 和 `uv.lock`。模型下载约 2 MB，保存在本地缓存中，SHA-256 校验通过后才能加载。`setup-model` 仅用于二维自动推理，其余流程可直接使用本地输入。

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- 二维接受 PNG、JPEG 和单平面 TIFF/OME-TIFF。`--spacing-um X,Y` 可补充标定。模型默认使用 0.5 的前景阈值、相当于模型网格上 100 像素的最小尺寸。`--min-size` 使用原图像素数。`--min-focus` 使用同类图像上已检查的归一化拉普拉斯方差阈值。默认输出焦点评分，由用户结合叠图看失焦和伪影。 [OrganoID](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- 三维接受共聚焦或光片荧光 TIFF/OME-TIFF，输入需要能覆盖整体组织的通道和 X、Y、Z 标定。`--series`、`--channel`、`--time` 从 0 开始；仅在该轴存在时给出对应选择。普通堆栈在 TIFF 轴含糊时可用 `--axes ZYX` 声明实际顺序。`--spacing-um X,Y,Z` 可补足标定，程序会核对与文件已有值是否冲突。
- 三维默认以 1 µm 的物理尺度做平滑，将全堆栈强度归一化后以 Otsu 分割并标注连通对象。`--threshold` 可为 `[0,1]` 中显式设定的强度阈值，`--min-size` 使用原网格体素数，`--seed-prominence-um` 启用可选的距离分水岭。接触和被拆分的区域仍需检查。输出体积为标签中的体素数乘以单体素物理体积，空腔按掩膜保留。 [三维整类器官方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- 导入掩膜时默认将每个正整数视为一个实例，背景为 0。用 `--mask-kind binary` 将二值前景拆成连通对象。TIFF/PNG 标签需已与输入的原始选定平面或堆栈逐像素对齐。其他二维成像方式可通过导入掩膜复用二维测量流程。

### 批次输入

将 `--input` 指向图像目录。加 `--samples samples.csv` 时，仅处理表中列出的图像，`image` 路径相对于输入目录（单文件模式下为图像父目录）。`mask` 路径相对于 CSV。每行非空的轴、系列、通道与标定覆盖对应全局选项，标定仍需与文件元数据相容。也可使用 `--mask-dir`，其中每张图需找到一个同名干的 TIFF 或 PNG 掩膜。

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

### 输出与复核

| 文件 | 内容 |
|---|---|
| `fields.csv` | 逐视野计数、方法、标定、复核提示和失败原因。空白计数字段表示未完成测量。 |
| `objects.csv` | 逐对象 ID 与位置。二维给像素数、等效直径、圆度，以及已标定的投影面积。三维给体素数与掩膜体积。圆度由轮廓面积及轮廓长度计算，面积和体积的计数使用原始网格。 |
| `field-*/labels.ome.tif` | 原始网格上的整数实例标签，含可用采样标定。 |
| `field-*/overlay*.png` | 二维轮廓或三个按物理比例显示的三维正交截面，标为 YX、ZX、ZY。 |
| `run.json` | 输入哈希、已选轴、通道、标定来源、软件、规则参数、输出路径及截面索引。 |

每次运行使用新目录或空目录。批次中某个视野失败时，其余视野继续处理，命令返回非零状态。视野和对象的复核提示包括无对比度、无对象、触边、可能接触、异常连通性，以及配有阈值时的低焦点评分。对象较多或跨成像条件比较时，使用匹配的人工标注查看本地漏检和粘连情况。

## 验收与复现

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

基准表用 `prediction,reference,domain` 三列，路径相对于 CSV。可用 `reference_kind=binary` 指定二值参考。默认用 IoU ≥ 0.5 的一对一匹配，按域报告实例 F1、匹配 IoU、计数误差、Dice 和相对尺寸误差。见 [公开数据验收](validation/README.md) 和 [技能场景](validation/skill-cases.md)。

