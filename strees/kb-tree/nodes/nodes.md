---
description: "Node directory structure, four-field front matter and auxiliary files in kb-tree"
描述: "kb-tree 节点目录结构、四字段 front matter 与附属文件约定"
name: "Node Form and Auxiliary Files"
名称: "节点形态与附属文件"
---

# 节点形态与附属文件

## 目录与正文

每个知识点对应「一个目录 + 目录内同名 md」，根节点同样有同名 md。目录与文件名一律小写英文短名 / kebab-case，中文全称放 front matter 的 `名称` 字段，不进路径。md 顶部固定四个双引号字段：`description`、`描述`、`name`、`名称`。

正文自足陈述，不写相对链接，不写「> 相关」引用行，也不点名其他节点；层级由目录结构表达，深度尽量不超过 4 层，更深的内容改为正文小节或升为根知识点。父目录可放 `children.csv`（表头 `name,order`）声明直接子节点排序，未登记子节点按默认 10，排序键为 `(order, 路径)`。

## 附属文件

- `questions.jsonl`：每行一个 JSON 对象，含 `q`（自然语言问题）与 `section`（答案所在 H2/H3 小节标题），别名问法各占一行或放在 `aliases` 数组里；`role` 可标 `primary` 或 `perspective`。
- `mysteries.jsonl`：每行一个 JSON 对象，含 `q` 与 `context`（查证情况简述），挂在最相关节点目录内；没有明显相关节点时挂在 `gtrees/` 下最贴近的根节点。
- `references.csv`：来源索引，表头固定 `name,url,note`，正文不再保留「## 参考资料」小节；纯归纳或资源索引页确实没有外部来源时只写表头。
- `links.csv`：表头 `term,target`，记录正文出现的词到另一个节点对象的映射，只作对象级索引，不写进正文。
- `object.json`：对象坐标，含 `realm`、`kind`、`generality`，可选 `canonical`、`volatility`、`verify`。
- `tables.csv`（`name,path,note`）声明节点关联的表；`seeds.csv`（`name,path,note`）记录移出后成为根知识点的子知识点；`<节点名>.list.csv` 承载超过 30 行的正文大表或清单条目。

## 一句话主线

节点以「目录 + 同名 md + 四字段 front matter」为骨架，问题、未解之谜、来源、词项链接与对象坐标按固定附属文件挂在目录内，正文保持自足不互引。
