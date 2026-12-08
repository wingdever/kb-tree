---
description: "Core ideas of describing data, quantifying uncertainty and inferring from samples."
描述: "研究如何描述数据、量化不确定性并从样本推断总体的方法体系。"
name: "Statistics"
名称: "统计学"
---

# 统计学

## 定义

统计学研究如何收集、整理、概括数据，并在不确定性下从样本推断总体。它不只是公式集合，而是一套把“数据 → 证据 → 判断”连接起来的推理规则：先明确总体与变量，再选择抽样与测量方式，最后用估计、区间或检验表达结论及其不确定性。

## 两条任务

- **描述**：把观察到的数据压缩成位置、离散程度、分布形状与分组差异。描述统计只对已观察的数据负责。
- **推断**：用样本估计总体参数、给区间、做检验或预测。推断必须依赖抽样设计与模型假设；样本不是总体的缩小复制品。

## 不确定性

统计结论永远带误差。误差至少有三类：抽样误差（样本随机性）、测量误差（仪器与定义）、非抽样误差（覆盖、无响应、录入与选择）。置信区间和标准误只覆盖其中一部分；设计偏差不会因为公式算得漂亮而消失。

## 常见坑与边界

- 只报均值不报分布：均值会被极端值拉动，偏态数据要看中位数、四分位与直方图。
- 把统计显著当成重要：样本足够大时，微小差异也能显著；要同时看效应量与实际代价。
- 用推断语言描述非概率样本：便利样本、平台用户、志愿者样本不能自动代表总体。
- 先看数据再挑假设：探索性分析可以发现线索，但确认性结论需要独立数据或预注册分析。
- 统计不能修复坏设计：测量定义错误、选择偏差、执行污染，后处理只能有限缓解。

## 一句话主线

**先问“数据怎么来的”，再问“误差有多大”，最后才问“这个数字说明什么”。**

## 参考资料

- OpenStax, Introductory Statistics 2e：https://openstax.org/details/books/introductory-statistics-2e
- NIST/SEMATECH, e-Handbook of Statistical Methods：https://www.itl.nist.gov/div898/handbook/
- Cochrane Handbook for Systematic Reviews of Interventions：https://training.cochrane.org/handbook/current
