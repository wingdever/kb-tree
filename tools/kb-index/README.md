# kb-index

从 Markdown 源文件生成检索索引，并提供查询、校验与评测 CLI。索引是生成物，`index/` 不入库。

## 生成

```bash
python3 tools/kb-index/build_index.py
python3 tools/kb-index/verify.py
```

生成以下文件：

| 文件 | 内容 |
|---|---|
| `index/nodes.jsonl` | 一行一个节点，含路径、标题、aliases、章节（带源文件行号）、问题、关键词、链接、来源、object 坐标、复查日期、清单分组、场景归属 |
| `index/fts.sqlite` | SQLite FTS5（trigram）索引，字段权重为标题/问题/aliases/关键词 > 章节 > 正文 |
| `index/graph.json` | 由 `links.csv` 生成的出边/入边图；边带 `status` 与 `cross_tree`，缺失目标/自指进 `unresolved_edges` |
| `index/trees.json` | 按节点路径嵌套出的树结构，含每节点的标题、描述、顺序、关键词、小节标题、问题与 `child_count`；供逐层下探使用 |
| `index/aliases.json` | 标题、问题 aliases、`object.json` 的 canonical、手工 `aliases.csv` 合并结果 |
| `index/scenarios.json` | 由 `scenarios/*.json` 计算出的 include/exclude 闭包，含 `parent`/`inherit` 场景树；每个节点也写入 `scenarios` 字段 |
| `index/manifest.json` | 源文件哈希、节点数、边数、场景数、生成时间、`build_info`（git HEAD、扫描文件数、schema 版本） |

`verify.py` 用源文件哈希判断索引是否过期；修改任一节点的 md、`questions.jsonl`、`keywords.jsonl`、`links.csv`、`object.json`、`.list.csv`，或改动复查队列/手工 alias、`scenarios/*.json` 后，都必须重建。

## 查询

```bash
python3 tools/kb-index/query.py "Agent 是什么" --top 5
python3 tools/kb-index/query.py "Agent 是什么" --top 5 --json
python3 tools/kb-index/query.py "RAG 怎么做" --scenario agent-dev --strict
```

查询流程：

1. 归一化全半角、大小写、标点。
2. FTS5 BM25 分别跑完整查询短语和拆分词项，RRF 合并。
3. 对 `keywords.jsonl`（FTS5 `keywords` 列）单独判定命中并加显著权重，使其优先于仅由正文或其他附属文件命中的节点；结果带 `keyword_hit` 标记命中来源。命中 `questions.jsonl` 的原始问题或 alias、以及关键词精确匹配时也给强加权，并优先定位对应小节。
4. 取前 10 个节点做 `links.csv` 1 跳扩展，扩展项只补位，不压过直接命中。
5. 可选按 `scenario` 软加权或 `strict` 硬过滤；场景闭包（含 parent/child 继承）来自 `index/scenarios.json`。
6. 返回 `节点路径#章节`、命中问题、来源、复查日期、volatility、场景归属与 `keyword_hit`。

## 树结构探查

```bash
python3 tools/kb-index/explore.py roots
python3 tools/kb-index/explore.py children strees/agent-dev
python3 tools/kb-index/explore.py read strees/agent-dev --section 定义
```

三条子命令统一输出 JSON，路径只允许取自 `index/trees.json` 的已知节点，防止越界读取。`read` 不带 `--section` 时返回整篇 md，带 `--section` 时按小节标题精确/包含匹配并只返回该小节正文。

## 评测

```bash
python3 tools/kb-index/evaluate.py --strict
```

`eval.jsonl` 有 55 条查询：22 条实体名、16 条 how-to、11 条对比、6 条排障。每条包含：

| 字段 | 含义 |
|---|---|
| `id` | 稳定编号，如 `E01` / `H01` / `C01` / `T01` |
| `type` | `entity` / `how-to` / `compare` / `troubleshooting` |
| `query` | 用户会自然说出的问题，不写成关键词堆 |
| `expected_path` | 必须命中的节点路径 |
| `expected_section` | 期望命中的 H2 或 H3 标题 |
| `acceptable_near` | 可接受的近邻节点；命中算部分命中 |
| `must_cite` | 结果是否必须带来源链接；价格、额度、硬件、AIDC 等易变内容为 `true` |

指标：`recall@5`、`MRR`、章节命中率、引用支撑率。当前 55 条基线：

```text
recall@5: 1.0
MRR: 0.99
section hit: 1.0
citation support: 1.0
```

## 校验

```bash
python3 -m unittest discover -s tools/kb-index/tests -p 'test_*.py'
```

覆盖：评测集结构与路径、索引构建、哈希过期检测、查询命中、图扩展、alias 合并、场景闭包、父子场景 subset/extend 与 strict 检索。已接入 `tools/check.sh`。

## 边界

- 索引重建后同一查询结果稳定；不做向量库，先确认 BM25 + 图扩展是否够用。
- 评测集用来比较检索方案，不把查询改写成节点标题。
- `aliases.csv` 只收稳定同义词、英文名、缩写；不收错写变体。
- `index/` 是生成物，不入库；换机器后先运行 `build_index.py`。
- 场景配置在 `scenarios/`，不是节点 front matter；口径见 `scenarios/README.md`。
