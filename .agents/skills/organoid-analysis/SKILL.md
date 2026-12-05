---
name: organoid-analysis
description: Analyze organoid microscopy, masks, and sample-linked identity evidence. Use for 类器官识别、分割、计数、二维形态、三维体积、跨器官分析, or when the organ of origin is unknown. Select a dedicated organoid skill for a known organ.
---

# 类器官分析

1. 读 [清单](manifest.yaml) 和 [共用证据规则](static/core/evidence.md)。先锁定用户要回答的主张，再建立最小样本清单，关联对象或视野、孔、样本、供体或细胞系、批次和时间。只在关联有据时合并异质材料。唯一阻断结论的缺项可在完成其他可做分析后单独提出。
2. 用声明来源选择专属技能，跨器官请求按样本路由。一个对象内有多组织来源时按区室核对。来源未知保留 `unknown`，有重叠的分子线索时可加载能区分假设的条目。仅有图像可完成质控与形态报告，器官身份写「证据不足」。
3. 图像或掩膜加载 [图像分析](references/image-analysis.md)，已有定量优先核对运行元数据和复核图。已知器官的染色、表达、图谱和功能证据加载相应矩阵。对跨批次、不同样本层级或分母不一致的材料，先核对可比性，再作对应粒度的判断。按文献编号查原始证据及适用范围。 [文献索引](references/literature-index.md)
4. 按 [报告模板](references/report-template.md) 给出观察、结论、判定状态和证据定位。四项都被请求时，分别报告分割与形态、身份、成熟度及功能。只问一项时聚焦该项，并指出与判断直接相关的缺口。每个未解主张优先给一项最能区分解释的证据。

