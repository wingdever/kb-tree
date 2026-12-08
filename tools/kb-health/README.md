# kb-health

统计 kb-tree 的健康度。它只读仓库，不修改知识节点。

## 子节点扇出

`child_fanout.py` 检查每个知识节点的直接子节点数量。默认阈值 12；超过阈值的节点应分组，或在 `skills/kb-tree/references/child-fanout-exceptions.json` 登记例外并写明理由。

```bash
python3 tools/kb-health/child_fanout.py              # 只报超限
python3 tools/kb-health/child_fanout.py --all        # 按子节点数排序看全部
python3 tools/kb-health/child_fanout.py --strict     # 超限或例外失效时返回非零
```

它只统计「目录 + 同名 md」的知识节点，普通文件夹不算子节点。`tools/check.sh` 已包含 `--strict` 检查。

## 用法

```bash
# 人类可读摘要（默认统计 computer/general/career/vendor-entity 四棵树）
python3 tools/kb-health/kb_health.py

# 只看主树 computer + general
python3 tools/kb-health/kb_health.py --tree trees/computer --tree trees/society --tree trees/science

# 机器可读
python3 tools/kb-health/kb_health.py --json

# 按规划阈值判失败（适合发布前检查，不适合每次提交阻塞）
python3 tools/kb-health/kb_health.py --strict
```

## 指标口径

- **节点**：`trees/` 下每个同名 `.md` 文件算一个节点。
- **正文长度**：整个 md 字符数（含 front matter），用于观察长短分布，不作为质量分。
- **问题/别名**：`questions.jsonl` 条目总数；`aliases` 非空的条目算带别名。
- **object 覆盖**：节点目录是否有 `object.json`。
- **链接图**：`links.csv` 每行算一条边；`零入边` = 没被任何节点指向；`双向皆零` = 既无出边也无入边。
- **核心节点**：入边最多的 30 个节点 + 10 个基础节点（Agent、上下文、工具、记忆、RAG、评测、微调、Harness、云端、沙箱），去重。
- **核心 aliases 达标**：该节点至少一半的问题带 `aliases`。
- **高波动候选**：正文出现“免费额度/价格/定价/套餐/额度/限流/模型名/API”等词。只是候选，不等于必须复查。
- **复查逾期**：`review-queue.json` 的 `next_review` 早于今天。
- **清单**：`.list.csv` 文件数与数据行数。

## 阈值

`--strict` 检查：

- 重复标题 =0
- 复查逾期 =0
- 核心 aliases 覆盖率 ≥70%
- 核心 object 覆盖率 ≥80%
- 核心孤立率 <10%

阈值是治理信号，不是内容 KPI。不要为了指标给短卡片灌水；短卡片应按 Tier C 固定 schema 治理。

## 输出

- 默认输出 Markdown 摘要，末尾带 `strict` 结果。
- `--json` 输出结构化对象，适合写入 `raw/health/` 或后续看板。
- `--top N` 控制问题清单显示条数，默认 10。
