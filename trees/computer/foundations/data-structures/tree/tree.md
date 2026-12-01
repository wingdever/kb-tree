---
description: "Hierarchies, binary tree traversal, search trees, heaps and B-trees."
描述: "层次关系、二叉树遍历、搜索树、堆与 B 树。"
name: "Tree Structures"
名称: "树结构"
---

# 树结构

## 定义

在数据结构中，树是一种层次结构：一个根节点，除根外每个节点恰有一个父节点，没有环。树用来表达包含、分类、语法结构与索引层次；它不是图的特例那么简单，关键区别是树没有环且根到每个节点只有一条路径。

## 二叉树与遍历

二叉树每个节点最多两个子节点。遍历顺序：

- **先序**：根 → 左 → 右，适合复制结构、前缀表达式；
- **中序**：左 → 根 → 右，二叉搜索树的中序序列有序；
- **后序**：左 → 右 → 根，适合释放树、后缀表达式；
- **层序**：按层从左到右，用队列实现。

递归遍历的栈深度等于树高；退化成链的树会达到 O(n)，可能导致栈溢出。Morris 遍历可以用线索把空间降到 O(1)，但会临时改写指针。

## 搜索树与平衡

二叉搜索树（BST）满足左子树 key 小于根、右子树 key 大于根。查找、插入、删除的平均代价 O(log n)，但按有序序列插入会退化成链，最坏 O(n)。AVL 树用高度差旋转保持平衡；红黑树用颜色约束把树高控制在 O(log n)，插入/删除旋转次数更少，常用于有序映射。

**堆**是完全二叉树，满足父节点不小于/不大于子节点（大顶堆/小顶堆）；它只保证堆顶极值，不保证整体有序。数组下标 `i` 的左右孩子是 `2i+1`、`2i+2`，插入上浮、删除堆顶下沉，代价 O(log n)。

**B 树/B+ 树**是多路平衡搜索树，一个节点存多个 key、多个孩子，树高更低，适合磁盘/数据库索引；B+ 树把数据集中在叶子并用链表连接叶子，范围扫描更友好。

## 边界

树的结构选择取决于操作组合：频繁范围查询用 B+ 树或平衡 BST；只要极值用堆；前缀匹配用 trie；层级分类用普通树。树不等于 BST，堆也不是排序结构；把中序遍历当成“自动排序”只在 BST 成立。

## 参考资料

- NIST Dictionary, tree：https://xlinux.nist.gov/dads/HTML/tree.html
- NIST Dictionary, binary search tree：https://xlinux.nist.gov/dads/HTML/binarySearchTree.html
- NIST Dictionary, heap：https://xlinux.nist.gov/dads/HTML/heap.html
