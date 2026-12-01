---
description: "Vertex-edge relations, traversal, topological sort, shortest paths and spanning trees."
描述: "顶点与边的关系、遍历、拓扑排序、最短路与生成树。"
name: "Graph Structures"
名称: "图结构"
---

# 图结构

## 定义

在数据结构中，图由顶点集合与边集合组成，用来表达任意关系：社交网络、依赖、路线、状态转移。边可以有方向、权重、容量与多重边；图可以有环、不连通、带自环。树是没有环的连通图，但一般图不保证这些性质。

## 存储

- **邻接矩阵**：`n × n` 矩阵，`matrix[i][j]` 表示边；查边 O(1)，空间 O(n²)，适合稠密图。
- **邻接表**：每个顶点挂一个边表；空间 O(V+E)，遍历邻居快，适合稀疏图。
- **边列表**：只存 `(u, v, w)`，适合 Kruskal 等按边排序的算法。

## 遍历与排序

**BFS** 用队列按层扩展，能得到无权图的最短边数路径；**DFS** 用栈或递归沿一条路走到底，适合连通分量、环检测、拓扑排序。遍历要维护 `visited`，否则有环图会无限循环。

**拓扑排序**只适用于有向无环图（DAG）：反复取入度为 0 的顶点并删除其出边；若还有顶点剩下，说明有环。它给出一个满足所有前置约束的线性顺序。

## 最短路与生成树

- **Dijkstra**：非负权单源最短路，贪心加优先队列，O((V+E)log V)；负权不适用。
- **Bellman-Ford**：允许负权，做 V-1 轮松弛，能检测负环，O(VE)。
- **A***：Dijkstra 加启发式估价，启发式可采纳时才保证最优。
- **Prim/Kruskal**：连通加权无向图的最小生成树；Prim 从一个点长树，Kruskal 按边权排序并查集合并。
- **强连通分量**：有向图中互相可达的极大顶点集，Tarjan 用一次 DFS 的 lowlink 求。

## 边界

图算法的复杂度依赖 V 与 E 的定义；稠密图用邻接矩阵，稀疏图用邻接表。最短路不等于最快路：边权要按实际代价设计。拓扑排序不唯一；最小生成树不保证任意两点路径最短。

## 参考资料

- NIST Dictionary, graph：https://xlinux.nist.gov/dads/HTML/graph.html
- CP-Algorithms, graph traversal：https://cp-algorithms.com/graph/breadth-first-search.html
- CP-Algorithms, Dijkstra：https://cp-algorithms.com/graph/dijkstra.html
