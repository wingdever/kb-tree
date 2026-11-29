# kb-index

检索索引与评测工具的目录。当前只有评测集，索引生成尚未实现。

## 评测集

`eval.jsonl` 有 50 条查询，一行一个 JSON 对象：

| 字段 | 含义 |
|---|---|
| `id` | 稳定编号，如 `E01` / `H01` / `C01` / `T01` |
| `type` | `entity` / `how-to` / `compare` / `troubleshooting` |
| `query` | 用户会自然说出的问题，不写成关键词堆 |
| `expected_path` | 必须命中的节点路径 |
| `expected_section` | 期望命中的 H2 或 H3 标题；评分时章节命中算命中 |
| `acceptable_near` | 可接受的近邻节点；命中这些不扣满分，但算部分命中 |
| `must_cite` | 结果是否必须带来源链接；价格、额度、硬件、AIDC 等易变内容为 `true` |

分布：20 条实体名、15 条 how-to、10 条对比、5 条排障。

## 校验

```bash
python3 -m unittest discover -s tools/kb-index/tests -p 'test_*.py'
```

校验会检查：条目数、类型分布、ID/查询唯一性、节点路径存在、章节标题存在、近邻路径存在。

## 指标

索引实现后按以下口径评估：

- `recall@5`：top 5 内命中 expected_path 或 acceptable_near 的比例。
- `MRR`：正确节点首次出现的排名倒数均值。
- 章节命中率：命中节点且返回的章节包含 expected_section。
- 引用支撑率：`must_cite=true` 的查询中，结果带有效来源链接的比例。

## 边界

- 评测集用来比较检索方案，不是用来背答案；不要为了跑分把查询改写成节点标题。
- 新增节点不必立刻加评测；只有会被用户真实问到的主题才加。
- 先 BM25 + 图扩展，不引入向量库；评测不够再升级。
