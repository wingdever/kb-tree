# kb-tree 健康度基线（2026-11-29）

本报告由 `tools/kb-health/kb_health.py` 生成，是优化规划的阶段 0 基线。原始 JSON 在 `raw/health/`（不提交）；本文件只记录结论。

> 本报告是阶段 0 快照。“OpenAI Codex 重复标题”已在阶段 1.1（提交 `0039b88`）修复。

## 全库与主树

| 指标 | 全库 | 主树（computer + general） |
|---|---:|---:|
| 节点 | 541 | 500 |
| 问题 | 2,478 | 2,271 |
| 带 aliases 的问题 | 946（38.2%） | 880（38.7%） |
| `object.json` | 107（19.8%） | 77（15.4%） |
| `links.csv` 边 | 575 | 545 |
| 仅表头 links | 232 | 206 |
| 零入边 | 294 | 266 |
| 双向皆零 | 131 | 109 |
| 重复标题 | 1 组 | 1 组 |
| 无 `## 参考资料` | 28 | 18 |
| 高波动候选 | 261 | 242 |
| `.list.csv` | 4 个 / 199 条 | 3 个 / 78 条 |
| review queue | 7 条 | 7 条 |
| 复查逾期 | 0 | 0 |

## 正文长度

主树 500 个节点：

- 平均 2,151 字符，中位 1,624，P90 4,134，最大 9,675。
- `<2k`：295；`2–5k`：186；`5–10k`：19；`≥10k`：0。
- 叶子 391，其中短叶 219。

判断：不是“整体太短”，而是“短卡片和核心节点混在一起”。短卡片应按 Tier C 固定 schema 治理，核心节点才需要加深。

## 核心节点

核心集合 = 入边最多的 30 个节点 + 10 个基础节点，去重后 38 个。

| 指标 | 值 |
|---|---:|
| aliases 达标（至少一半问题带别名） | 8（21.1%） |
| `object.json` 覆盖 | 15（39.5%） |
| 双向皆零 | 1（2.6%） |

核心孤立节点：

- `trees/agentive-perceptual-systems/artificial-intelligence/agent/operations/cloud`

## 明确问题

1. **重复标题 1 组**：`OpenAI Codex` 同时存在于：
   - `trees/agentive-perceptual-systems/artificial-intelligence/free-credit/coding-agents/codex`
   - `trees/engineered-artifacts/computing/software-ecosystem/agent/codex`
2. **核心 aliases 覆盖率 21.1%**，远低于 70% 目标；同义词、英文名、缩写不足。
3. **核心 `object.json` 覆盖率 39.5%**，低于 80% 目标；三界两轴处于半覆盖。
4. **零入边/双向皆零偏高**：主树 266 个零入边、109 个双向皆零。节点自足允许，但核心节点不应只靠目录发现。
5. **高波动面大**：242 个节点提到额度/价格/API，但 review queue 只有 7 条；当前逾期 0，但覆盖面不足。

## strict 结果

按规划阈值：

```text
FAIL
- 重复标题 1 组
- 核心 aliases 覆盖率 21.1% < 70%
- 核心 object 覆盖率 39.5% < 80%
```

核心孤立率 2.6% < 10%，复查逾期 0，这两项通过。

## 下一步

按规划进入阶段 1.1：

1. 保留 `software-ecosystem/agent/codex` 为 canonical。
2. 把 `free-credit/coding-agents/codex` 改为“Codex 免费额度”，只讲额度、入口、限制与风险。
3. 补 links 指向 canonical，跑 `bash tools/check.sh`。

阶段 1.1 完成后再做阶段 1.2（`object.json` 政策）和阶段 1.3（核心节点链接），不抢跑阶段 2。
