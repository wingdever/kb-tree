---
description: "The mathematical and algorithmic foundations of computing: algorithms, data structures and feedback control"
描述: "计算的理论与算法基础：算法、数据结构与反馈控制"
name: "Computing Foundations"
名称: "计算基础"
---

# 计算基础（Computing Foundations）

计算基础回答的是“计算为什么可行、代价有多大、如何保持稳定”。它不直接造系统，而是给系统与软件提供可比较、可证明的语言：问题如何抽象、算法要多少步、数据如何组织、反馈如何让输出跟踪目标。

## 三个基础

| 基础 | 回答的问题 | 关键边界 |
|---|---|---|
| 算法 | 一类问题能否在有限步内求解，代价怎样随规模增长 | 渐近复杂度不是某台机器上的实际耗时 |
| 数据结构 | 数据如何组织，才能支持既定操作与复杂度约束 | 访问模式决定结构，脱离操作谈“最快”没有意义 |
| 控制系统 | 如何用反馈让输出跟踪目标，并在扰动与模型误差下保持稳定 | 线性模型只是工作点附近的近似，饱和与延迟会让结论失效 |

三者不是并列的考试科目：算法与数据结构决定“怎么算”，控制系统决定“算出来的结果如何在有扰动、有延迟的物理系统中保持可用”。真实工程里，三者经常同时出现——调度器要复杂度，缓存要数据结构，机器人要反馈控制。

## 什么时候先看哪一层

- 先问“这个问题有没有可计算的解、代价能不能接受”——先看算法。
- 再问“数据放在哪里、支持哪些操作、内存和缓存是否友好”——先看数据结构。
- 最后问“输出会不会漂、扰动能不能抑制、执行器饱和怎么办”——先看控制系统。

反过来也成立：控制系统里的状态估计会用到滤波与优化，滤波的数值稳定性又依赖数据结构与算法；算法分析里的摊还、并发与缓存效应，最终要在真实系统上验证。

## 一句话主线

**算法给出求解步骤，数据结构给出承载这些步骤的内存形态，控制系统把计算结果变成能在扰动中稳定跟踪目标的动作；三者共同构成计算从“可解”走向“可用”的基础。**

## 参考资料

- Introduction to Algorithms（第 4 版，MIT Press）：https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/
- NIST Dictionary of Algorithms and Data Structures：https://xlinux.nist.gov/dads/
- MIT OCW, Feedback Systems：https://ocw.mit.edu/courses/6-302-feedback-systems-spring-2007/
