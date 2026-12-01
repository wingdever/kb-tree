---
description: "Applicability boundaries of linear search, binary search, search trees and hash tables."
描述: "线性查找、二分查找、搜索树与哈希表的适用边界。"
name: "Search Structures"
名称: "查找结构"
---

# 查找结构

## 定义

在数据结构中，查找是在数据集合中按 key 定位记录。查找结构的选择取决于数据是否有序、是否频繁更新、是否需要范围查询、内存是否允许索引，以及最坏情况能否接受。

## 基本方法

**线性查找**逐个比较，O(n)，不要求有序，适合小数据或无法建立索引的流式数据。

**二分查找**要求序列按 key 有序。每次取中点，比较后把范围缩小一半，O(log n)。实现时用 `mid = low + (high - low) / 2` 防溢出；边界用左闭右开或闭区间要统一，否则容易死循环或漏掉端点。二分查找适合静态有序数组，不适合频繁插入删除的数组。

**二叉搜索树**把 key 组织成树，平均 O(log n)，但退化后 O(n)。平衡 BST（AVL、红黑树）能保证 O(log n)，并支持有序遍历与范围查询。

**哈希表**用哈希函数把 key 映射到桶，平均 O(1)。冲突处理有链地址法与开放寻址；负载因子过高会退化，需要扩容并重新哈希。哈希表不保留顺序，范围查询要额外索引；最坏情况可能 O(n)，要看哈希函数与对抗输入。

## 选择判断

- 静态有序数组、只查不改：二分查找。
- 频繁插入删除、还要有序：平衡 BST。
- 只按 key 精确查、不在乎顺序：哈希表。
- 小数据或一次性扫描：线性查找足够。
- 范围查询：B+ 树、有序数组或额外索引，不要只用哈希。

## 常见错误

- 对未排序数据做二分。
- 哈希表用可变对象做 key，哈希值变化后找不到。
- 忽略哈希冲突与最坏情况，把平均 O(1) 当保证。
- 二分边界不统一，`low <= high` 与 `high = mid - 1` 混用出错。
- 只比较平均复杂度，不看缓存局部性与常数。

## 参考资料

- NIST Dictionary, binary search：https://xlinux.nist.gov/dads/HTML/binarySearch.html
- NIST Dictionary, hash table：https://xlinux.nist.gov/dads/HTML/hashtab.html
