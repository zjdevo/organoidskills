---
name: organoid-analysis
description: Analyze organoid microscopy, masks, and sample-linked identity evidence. Use for 类器官识别、分割、计数、二维形态、三维体积、跨器官分析, or when the organ of origin is unknown. Select a dedicated organoid skill for a known organ.
---

# 类器官分析

1. 读 [清单](manifest.yaml) 和 [共用证据规则](static/core/evidence.md)。先形成样本清单，核对图像、标注、分子或功能读数是否来自同一样本或可解释的独立重复。
2. 根据来源记录或用户明确给出的器官选择专属技能，跨器官任务按样本分别加载。来源未知时保留 `unknown`。若有相互重叠的分子线索，可按共用规则比较少量有依据的假设，按需查相应文献或矩阵的鉴别条目。只有支持身份的证据才能把假设升级为判断。
3. 只读实际需要的参考。图像和掩膜走 [图像分析](references/image-analysis.md)。已知器官的染色、表达、图谱映射和功能读数走专属矩阵。遇到互相冲突的来源或读数时，保留冲突并定位到对应样本和数据层级。按文献编号在 [文献索引](references/literature-index.md) 查原始证据和适用范围。
4. 用 [报告模板](references/report-template.md) 并列给出图像质量、器官或亚型身份、成熟度、功能四项结果。图像单独输入时可以报告计数、形态和待复核候选，身份标为「证据不足」。

