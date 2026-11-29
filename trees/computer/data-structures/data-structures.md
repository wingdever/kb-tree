---
description: "Abstract structures that organize data to support specific operations and complexity constraints."
描述: "组织数据以支持特定操作与复杂度约束的抽象结构。"
name: "Data Structures"
名称: "数据结构"
---

# 数据结构

## 定义

数据结构是计算机系统中数据元素之间的关系、以及对这组数据允许的操作的集合。它不只是“容器”：选择一种结构，等于同时选择了插入、删除、查找、遍历的代价，以及内存布局与并发访问方式。

## 核心维度

- **逻辑结构**：线性、树、图、集合；描述元素之间是什么关系。
- **物理结构**：连续存储、链式存储、索引、哈希桶；描述关系怎样落到内存。
- **操作契约**：支持哪些操作、操作后不变量是什么、空结构与满结构如何表现。
- **复杂度**：时间与空间随规模怎样增长；平均、最坏与摊还要分开说。
- **不变量**：例如二叉搜索树的中序有序、堆的父子大小关系、哈希表的负载因子范围。

## 选择顺序

先确定访问模式：按位置随机读、按顺序扫描、按 key 查找、按优先级取极值、按范围查询、按关系遍历。再看数据规模、更新频率、内存预算与是否需要并发。最后才比较具体结构；脱离访问模式的“最快结构”没有意义。

## 边界

数据结构的理论复杂度假设基本操作是常数时间；真实机器上缓存局部性、分配器、指针追逐与分支预测会显著改变结果。小规模数据下，数组线性扫描常比复杂结构更快。并发场景还要考虑锁粒度、无锁算法与内存回收，不能只看单线程复杂度。

## 参考资料

- NIST Dictionary of Algorithms and Data Structures：https://xlinux.nist.gov/dads/
- CLRS, Introduction to Algorithms, 4th Edition：https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/
