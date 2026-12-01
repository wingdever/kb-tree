---
description: "The study of abstract problem representations and efficient solution methods."
描述: "研究问题的抽象表示与高效求解方法。"
name: "Algorithms and Data Structures"
名称: "算法与数据结构"
---

# 算法与数据结构

## 定义

算法是有限步、可执行、能终止的求解过程；数据结构是数据在计算过程中的组织方式。二者共同决定一个计算任务能不能做、要做多少步、占多少空间。

## 复杂度与正确性

复杂度描述输入规模增大时，时间或空间如何增长。常见记号只保留增长阶，忽略常数与低阶项；它回答“规模翻倍会慢多少”，不回答“在这台机器上跑几毫秒”。

正确性要先于复杂度：一个更快的算法如果漏掉边界、溢出或并发冲突，复杂度优势没有意义。工程上通常按三步判断：

1. 先证明或验证算法在定义域内正确；
2. 再比较最坏、平均与摊还复杂度；
3. 最后用真实数据量测常数、缓存与 I/O 成本。

## 边界

复杂度不是性能承诺。真实运行时间还受内存层级、分支预测、并行度、输入分布与实现质量影响；渐近更优的算法在小规模或特定数据上可能更慢。

## 参考资料

- Introduction to Algorithms（第 4 版，MIT Press）：https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/
