# 例行巡检与收口

日期：2026-11-29。阶段 6 把周检、月检、季度审计固化成脚本，不再依赖临时命令。

## 入口

```bash
bash tools/routine/weekly.sh
bash tools/routine/monthly.sh
```

- `weekly.sh`：重建索引 → 索引新鲜度 → 50 条评测 → 四棵树巡检 → 健康度 → 复查队列/截至日期 → 引用可达性。
- `monthly.sh`：先跑周检，再生成重复/近重复、链接图和健康度报告到 `reports/monthly-YYYY-MM.md`。
- `reports/` 已加入 `.gitignore`：报告可从工具重建，不把生成物入库。

## 读接口

```bash
python3 tools/kb-mcp/server.py          # 只读 MCP，stdio
python3 web/server.py --open              # 本地只读 Web
```

两者都读 `index/`，不写源文件。改完节点后先重建索引；`stats` 会报告索引是否过期。MCP 的 `search_nodes`、`get_node`、`get_links`、`get_backlinks`、`list_questions` 与 Web 的 `/api/*` 共用同一套索引口径。

场景是跨树的横向视图，配置在 `scenarios/*.json`，构建时写入 `index/scenarios.json`：

```bash
python3 tools/kb-index/scenario.py check
python3 tools/kb-index/scenario.py list
python3 tools/kb-index/scenario.py show agent-dev
python3 tools/kb-index/query.py "RAG 怎么做" --scenario agent-dev --strict
```

MCP `search_nodes` 的 `scenario` 与 `strict` 参数同口径；`strict` 为 true 时只返回场景内节点。场景可以用 `parent`/`inherit` 组成分类树，`subset` 子场景取交集，`extend` 子场景取并集。详见 `scenarios/README.md`。

## 每周

| 动作 | 命令/口径 | 失败条件 |
|---|---|---|
| 全库巡检 | `bash tools/check.sh` | 任一错误 |
| 场景校验 | `python3 tools/kb-index/scenario.py check` | 未知节点、排除失效、父子循环、subset 越界或场景为空 |
| 子节点扇出 | `python3 tools/kb-health/child_fanout.py --strict` | 超 12 个子节点或例外失效 |
| 健康度 | `python3 tools/kb-health/kb_health.py` | 只记录，不单独阻断 |
| 引用检查 | `python3 tools/ref-check/ref_check.py --strict --timeout 10 --retries 2` | 失效或到期 |
| 复查队列 | `python3 tools/kb-content/stage4_audit.py --strict` | 逾期、缺截至日期、间隔错误 |
| 检索回归 | `python3 tools/kb-index/evaluate.py --strict` | recall/章节/引用任一不达标 |
| 处理节点 | 5–10 个 | 修复、合并、补来源或补链接 |

周检的硬门禁是 `check.sh`、`evaluate.py --strict`、`stage4_audit.py --strict`、`ref_check --strict`。健康度是信号，不是 KPI；核心 aliases/object 本轮已补齐，strict 目前 PASS。

## 每月

1. 跑 `bash tools/routine/monthly.sh`。
2. 看 `near_duplicates.py` 的完全重复正文组；有则合并或拆清边界。
3. 看近重复标题对；只处理语义真的重复，C/C++、Transformer 架构/形态族这类是正常父子关系。
4. 看 `links_graph.py` 的双向皆零；只清理低价值叶子，不把有独立检索价值的节点硬合并。
5. 看 review queue 的 30 天档；到期就重开官方页面，不把“链接能打开”当成“内容仍正确”。
6. 更新健康度基线：记录节点数、aliases/object 覆盖率、零入边/双向皆零、复查逾期。基线是快照，不覆盖旧快照。

## 每季度

- 全库审计：节点数、覆盖率、链接图、时效、清单。
- 重选 Tier A 核心节点，按真实决策依赖而不是入度机械选。
- 更新 `docs/kb-optimization-plan.md` 的执行记录与下一季度目标。
- 检查索引评测集是否仍覆盖真实查询；补充新出现的失败查询。

## 节点处理队列

周检后按优先级取 5–10 个：

1. review queue 逾期或即将到期的高波动节点。
2. 核心节点缺 aliases/object 的。
3. 高价值但零入边的节点，补 `links.csv` 或调整父级入口。
4. 近重复标题对，确认是否应合并或拆分。
5. 无参考资料且内容有断言却无来源的节点。

## 当前基线（2026-12-27）

- 节点 735，配置根 28，links 边 1,233，仅有表头的 links 181；索引 alias 3,541。
- 问题 3,248，带 aliases 1,167（35.9%）。
- `object.json` 378/735（51.4%）；`lineage.json` 21/21（非顶层根全覆盖）。
- 零入边 345；双向皆零 42（根节点豁免 7）。
- 复查队列 50，逾期 0；引用可达 50/50（1 条 308 跳转：`tables/coding-agents/cursor`）。
- 核心 34：aliases 91.2%，object 94.1%，孤立 0。
- 55 条评测：recall@5 1.0，MRR 0.9909，章节命中 1.0，引用支撑 1.0，失败 0。
- 无来源索引 76；高波动候选 326。
- `bash tools/check.sh` 全绿：28 棵树 lint 0 错误 0 警告。

## 历史基线（2026-12-15，Q4 审计后）

- 节点 714，links 边 1,183，仅有表头的 links 168；索引 alias 3,297。
- 问题 3,297，带 aliases 1,162（35.2%）；`object.json` 372/714（52.1%）。
- 零入边 327；双向皆零 40（树根 6 个按口径豁免）。
- 复查队列 50，逾期 0；引用可达 49/50（`tables/coding-agents/cursor` 502）。
- 核心 34：aliases 97.1%，object 100.0%，孤立 0。
- 55 条评测：recall@5 1.0，MRR 1.0，章节命中 1.0，引用支撑 1.0，失败 0。
- 无来源索引 61（导航页 31 + 有断言却无来源 30）；高波动候选 303，其中 253 个在复检队列外。
- 详见 [`docs/q4-audit-2026-12-report.md`](q4-audit-2026-12-report.md)。

## 历史基线（2026-12-01）

- 节点 584，links 边 873；索引 alias 3,107。
- 问题 2,691，带 aliases 1,113（41.4%）。
- `object.json` 260/584（44.5%）。
- 零入边 263，双向皆零 16。
- 复查队列 50，逾期 0。
- 核心 32：aliases 100.0%，object 100.0%，孤立 0。
- 55 条评测：recall@5 1.0，MRR 0.99，章节命中 1.0，引用支撑 1.0。

## 边界

- 周检失败先修，不把红灯带进下一周。
- 月度报告是观察，不是自动改内容；合并/删除节点要人工确认。
- 季度审计才重选核心集合，周检不随意改 Tier A。
- 引用检查依赖网络；断网时写“未校验”，不能当通过。
- 任何自动提交只提交已完成并通过巡检的改动，不提交 `reports/` 与 `index/`。
