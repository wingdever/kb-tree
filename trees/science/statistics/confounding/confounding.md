---
description: "Bias from common causes, mediators and colliders in causal analysis."
描述: "共同原因、中介与碰撞变量造成的因果估计偏差。"
name: "Confounding"
名称: "混杂"
---

# 混杂

## 定义

混杂是处理与结果之间的共同原因造成的偏差：某个变量同时影响“是否接受处理”和“结果”，又不是处理导致结果的中介。它让观察到的组间差异混入非因果成分。混杂不是“所有控制变量”的同义词；控制错变量同样会制造偏差。

## 判定条件

一个变量要成为混杂，通常需要：

1. 与处理相关；
2. 与结果相关（在未处理状态下）；
3. 不在处理 → 结果的因果路径上（不是中介）；
4. 不是处理或结果的 downstream 结果（不是碰撞变量）。

满足这些条件的变量集合若能阻断所有后门路径，就可用后门准则识别因果效应。判定依赖因果图与领域知识，不由数据自动决定。

## 控制方法

- **设计**：随机化、限制、匹配，在收集数据前让组间可比。
- **分析**：分层、回归调整、倾向得分匹配/加权、标准化。
- **敏感度分析**：估计未测量混杂需要多强才能解释掉效应；用 E-value 等工具量化。
- **负向对照**：用不该受处理影响的结局或不该影响处理的暴露，检验残余偏差。

## 常见坑与边界

- 控制一切可观测变量：控制中介会挡住真实效应，控制碰撞变量会引入选择偏差。
- 只调整基线变量：处理后变量可能是中介或碰撞，不能机械当协变量。
- 用代理变量代替混杂：代理只能部分吸收混杂，测量误差还会带来残余偏差。
- 未测量混杂被忽略：观察性研究的因果结论必须带敏感度分析，不能只报调整后的点估计。
- 把统计调整当随机化：再多的回归也不能保证未观测变量平衡。

## 一句话主线

**先画因果图，再决定控什么；控制变量不是越多越好。**

## 参考资料

- Judea Pearl, Causality: Models, Reasoning, and Inference：https://doi.org/10.1017/CBO9780511803161
- Miguel Hernán & James Robins, Causal Inference: What If：https://www.hsph.harvard.edu/miguel-hernan/causal-inference-book/
- Cochrane Handbook for Systematic Reviews of Interventions：https://training.cochrane.org/handbook/current
