# OrganoidSkills

オルガノイドの画像・イメージングデータを科学研究のために解釈・解析する能力をAIに付与するスキル集です。

[公式サイトを見る](https://zjdevo.github.io/organoidskills/)

[简体中文](README.md) | [English](README_EN.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Deutsch](README_DE.md) | [Português (Brasil)](README_PT_BR.md) | **日本語** | [한국어](README_KO.md)

OrganoidSkills は、オルガノイド研究向けの Codex スキルと、ローカルで動作する顕微鏡画像解析ツールです。画像から候補構造を計測し、試料の由来、染色、遺伝子発現、参照アトラス、機能アッセイの結果をもとに、組織の同定、成熟度、機能を評価します。

## Codex スキル

Codex でこのプロジェクトを開き、組織の由来が不明な場合や複数の組織を扱う場合は `$organoid-analysis` を呼び出します。臓器別に六つのスキルも用意しています。

| スキル | 主な対象 |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | 腸管の部位、上皮構造、細胞系譜 |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | 肝細胞様、胆管上皮細胞様、混合モデル |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | 背側前脳と大脳皮質、前駆細胞、ストレス、アトラスとの照合 |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | ネフロンの各部位、集合管系、標的外の細胞集団 |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | 気道系・肺胞系の細胞系譜と機能を示すデータ |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | 膵管、腺房、内分泌の各系譜と腫瘍由来を示すデータ |

画像、マスク、試料のメタデータに加え、染色、qPCR、単一細胞データのアトラス照合、機能アッセイの結果を利用できます。判定には試料ごとの根拠と不足している対照を記載します。スキル本体、根拠を整理した表、文献索引は中国語です。 [共通の評価基準](.agents/skills/organoid-analysis/static/core/evidence.md) · [文献索引](.agents/skills/organoid-analysis/references/literature-index.md) · [報告書テンプレート](.agents/skills/organoid-analysis/references/report-template.md)

## インストールと画像解析

プロジェクトのルートディレクトリから、以下のコマンドを PowerShell で実行します。Python 3.12 と `uv.lock` に固定された依存関係を使用します。2D モデルのダウンロード容量は約 2 MB で、SHA-256 ハッシュを検証します。このモデルは 2D の自動セグメンテーションで使用します。

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- **2D 明視野画像。** PNG、JPEG、単一面の TIFF または OME-TIFF に対応します。`--spacing-um X,Y` で画素間隔を指定できます。OrganoID モデルの前景しきい値は既定で 0.5 です。`--min-size` の単位は元の画像の画素数です。`--min-focus` には、対象の撮影条件に合わせて決めた焦点評価のしきい値を指定できます。 [OrganoID の論文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- **3D 蛍光画像。** 共焦点顕微鏡またはライトシート顕微鏡で撮影した TIFF、OME-TIFF スタックに対応します。構造全体が写るチャネルと、X・Y・Z の画素間隔が必要です。シリーズ、チャネル、時点の番号は 0 から始まります。TIFF の軸順が不明瞭な場合は `--axes ZYX` で指定し、画素間隔が不足している場合は `--spacing-um X,Y,Z` で補います。
- 3D 解析では物理スケールに基づく平滑化、大津法によるしきい値処理、連結成分のラベリングを行います。`--threshold`、`--min-size`、およびオプションの `--seed-prominence-um` で調整できます。マスクの体積はラベル付きボクセル数と 1 ボクセルの体積の積です。構造同士が接している箇所、分割された構造、空洞は重ね合わせ画像で確認します。 [3DCellScope の論文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- 取り込むマスクは、選んだ画像面またはボリュームと画素単位で一致している必要があります。正の整数が各インスタンスを表し、0 は背景です。バイナリマスクの前景を連結成分ごとにラベリングするには `--mask-kind binary` を使います。

## バッチ処理

`--input` にディレクトリを指定します。`--samples samples.csv` を指定すると、CSV に記載された画像だけを処理し、試料のメタデータを対応づけます。画像パスは入力ディレクトリを基準にし、単一ファイルの場合はその親ディレクトリを基準にします。マスクのパスは CSV の場所を基準とします。各行の軸、シリーズ、チャネル、時点、画素間隔の指定は共通オプションに優先し、画像のメタデータと整合している必要があります。`--mask-dir` を使う場合は、拡張子を除いたファイル名で TIFF または PNG マスクを対応づけます。

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

## 出力と確認

出力先には新規または空のディレクトリを使います。一部の視野で処理が失敗しても、エラーを記録したうえで残りの視野を処理し、コマンドは 0 以外の終了コードを返します。

| 出力 | 内容 |
|---|---|
| `fields.csv` | 視野ごとの個数、校正情報、確認フラグ、エラー |
| `objects.csv` | オブジェクト ID、座標、2D 計測値または 3D マスクの体積 |
| `field-*/labels.ome.tif` | 元のグリッド上で整数を割り当てたインスタンスラベル |
| `field-*/overlay*.png` | 2D の輪郭、または物理スケールで表示した YX・ZX・ZY の断面 |
| `run.json` | 入力ハッシュ、選択した軸、校正情報、パラメーター、ソフトウェア、出力パス |

画像端との接触、構造同士が接している可能性、コントラスト不足、空の視野、しきい値を指定した場合のピント不足などが確認対象になります。重ね合わせ画像を目視し、同等の条件で撮影した画像のアノテーションと比較してください。

## 検証

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

ベンチマークの CSV には `prediction,reference,domain` の列を用意します。最初の二列のパスは CSV を基準とし、`domain` で評価対象のデータ群を区別します。参照マスクがバイナリの場合は `reference_kind=binary` を指定します。既定では IoU ≥ 0.5 で対応づけ、オブジェクト単位の F1、対応した組の IoU、個数誤差、Dice、相対サイズ誤差をデータ群ごとに出力します。

既定の 2D モデルを評価した結果、アノテーション付きのヒト腸管オルガノイド 12 視野ではオブジェクト単位の F1 が 0.574、脳オルガノイドの 4 視野ずつの 2 群では 0.087 と 0.000 でした。この撮影条件では、目視確認済みまたは手元のデータで検証済みのマスクを使用してください。3D 処理は公開されている結腸と膵臓のサンプルで動作を確認しました。体積の精度を評価するには、オルガノイド全体を対象とした独立の 3D アノテーションが必要です。 [データセット、パラメーター、再現手順（中国語）](validation/README.md)
