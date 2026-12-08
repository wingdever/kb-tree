# 正文大表盘点（2026-11-29）

盘点口径：正文 Markdown 表格的数据行超过 30 行，才进入清单外置候选。表头与分隔行不计，代码块内的竖线不计。

## 结论

- 超过 30 行的表格：0 个。
- 当前最大的正文表：20 行，属于产品额度对比与 API 字段表。
- 本轮不新增 `.list.csv`；API 字段表、参数表按规范继续留在正文。

## 最大的几张表

| 节点 | 数据行 | 类型 | 处理 |
|---|---:|---|---|
| `trees/agentive-perceptual-systems/artificial-intelligence/free-credit/coding-agents` | 20 | 产品额度对比 | 保留正文，已由产品卡与清单索引分担 |
| `trees/agentive-perceptual-systems/artificial-intelligence/api/deepseek/chat-completions-ref/request` | 20 | API 请求字段 | 保留正文 |
| `trees/agentive-perceptual-systems/artificial-intelligence/agent/fundamentals/knowledge-strategy` | 19 | 策略对比 | 保留正文 |
| `trees/agentive-perceptual-systems/artificial-intelligence/hardware` | 14 | 硬件类别 | 保留正文 |
| `trees/agentive-perceptual-systems/artificial-intelligence/agent/advanced/learning` | 13 | 学习路线 | 保留正文，已有清单文件 |

巡检入口：`python3 tools/kb-content/table_audit.py --strict`。回归测试会在任何正文表超过 30 行时失败，提示改为 `.list.csv`。
