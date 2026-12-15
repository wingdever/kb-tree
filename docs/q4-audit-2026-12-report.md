# Q4 全库审计报告（2026-12）

执行日期：2026-12-15。审计对象：`kb-tree` 全库（gtrees / strees / tables / specs）。审计只做检查、重选与修复，不借机扩写内容。

## 结论

四件事都有明确答案：

1. **核心集合该换人，已经换了。** 旧核心以 `trees/computer` 为中心；七层重构后经济系统、安卓意图、软件工程成为新枢纽。按“Top 30 入度 + 10 个基础节点”重选得到 34 个，补齐 aliases 后 strict 从 **FAIL 转 PASS**（核心 aliases 67.6% → 97.1%）。
2. **检索还准。** 55 条评测 recall@5 1.0、MRR 1.0、章节命中 1.0、引用支撑 1.0、失败 0。唯一失败的 H15 是评测集本身写错了期望章节，已修正。
3. **孤立卡片的停损线要上移。** 双向皆零从 16 涨到 56，主因不是内容退步，而是七层重构新增了 6 个没有入边的 gtrees 骨架根节点。本轮修掉 10 张安卓意图卡，剩 46；其中 6 个是树根。用户已确认“根节点不需要入边”，口径落到 `kb_health.py` 后孤立为 **40**。
4. **真正的债务是“有断言却无来源”的 30 个节点**，不是长度、不是重复。这是下一阶段的主攻方向。

## 1. 执行清单

| 项 | 命令 / 动作 | 结果 |
|---|---|---|
| 审计前快照 | `kb_health.py --json > raw/health/2026-12-q4-before.json` | 已生成（12:25:08） |
| 结构校验 | `bash tools/check.sh` | exit 0，各树 0 错；1 条既有警告 |
| 索引一致性 | `python3 tools/kb-index/verify.py` | ok，node_count 714 |
| 检索评测 | `python3 tools/kb-index/evaluate.py --strict` | 55 条，全部绿，failures 0 |
| 重复与近重复 | `python3 tools/routine/near_duplicates.py --top 12` | 正文完全重复 0 组；近重复标题 10 对 |
| 月度报告 | `bash tools/routine/monthly.sh` | `reports/monthly-2026-12.md` 四节完整 |
| 核心集合 diff | 重算 Top 30 入度 + 10 基础节点 | 34 个，见第 4 节 |
| 高波动抽样 | review queue 50 + 全库 volatile 303 | 见第 11 节 |
| 无来源清单 | health `no_references` 61 个 | 分两类，见第 7 节 |
| 生态边界评审 | 并排读两个 Agent 生态节点 | 结论：分工，不合并，见第 10 节 |

## 2. 规模变化

| 时点 | 节点 | 说明 |
|---|---:|---|
| 2026-11-30（docs 基线） | 584 | 阶段 6 收口时 |
| 2026-12-02（`23d21b4`） | 605 | 社调采集子树 |
| 2026-12-15（审计前） | 714 | 本轮起点 |

**增长 130 个节点是结构重构带来的，不是异常膨胀。** `git log --diff-filter=A` 统计：`23d21b4..HEAD` 新增 160 个 md，按顶层分布为 `trees/general` 41（七层重构改名计入新增）、`tables/android-intents` 41、`trees/computer` 18、`gtrees/human-society` 9、`gtrees/biological-world` 7、`gtrees/humanities-artifacts` 6、`strees/android` 5、`strees/agent-dev` 5 等。中间的关键提交是 `01c332f 重构：知识树改为七层架构`（`trees/` → `gtrees/`）、经济系统重构（经济生活 / 经济制度 / 经济空间 / 制度生态位 / 货币资本 / 消费）、`c57ade2 RAG 重构`、`700a719 android dev`、`6f867b8`（android 5 节点 + tables 41 张意图卡）。

## 3. 健康度对比

| 指标 | 2026-11-30 基线 | 2026-12-15 审计前 | 2026-12-15 修复后 |
|---|---:|---:|---:|
| 节点 | 584 | 714 | 714 |
| `questions.jsonl` 条目 | 2,691 | 3,297 | 3,297 |
| 带 aliases | 1,113（41.4%） | 1,118（33.9%） | 1,162（35.2%） |
| `object.json` | 260/584（44.5%） | 372/714（52.1%） | 372/714（52.1%） |
| `links.csv` 边 | 873 | 1,173 | 1,183 |
| 仅有表头的 links | 139 | 178 | 168 |
| 零入边 | 263 | 327 | 327 |
| **双向皆零** | **16** | **56** | **40**（根节点豁免 6） |
| 重复标题 | 0 | 0 | 0 |
| 无来源索引 | 28 | 61 | 61 |
| 高波动候选 | 275 | 303 | 303 |
| 叶子 / 短叶 | 460 / 265 | 575 / 381 | 575 / 381 |
| 核心集合 | 32 | 34（aliases 67.6%） | 34（aliases 97.1%） |
| strict | FAIL | **FAIL** | **PASS** |

带 aliases 比例从 41.4% 掉到 33.9% 是分母变大的必然结果：新增 714−584 = 130 个节点里有 96 个（安卓意图卡、新 gtrees 骨架）只写了问题、没写别名。本轮补了 10 个核心节点的别名（+44 条），**非核心的别名欠账没有动**，这是刻意留给常规巡检的。

## 4. 核心集合 diff

选法未变：`kb_health.py` 的 Top 30 入度 + `FOUNDATIONAL` 10 个（交集 6），共 34 个。

| 入度 | 节点 | 与旧核心的关系 |
|---:|---|---|
| 44 | `strees/android/intent` | 新进（本周新增子树，40 张卡全指向它） |
| 22 | `strees/rag/pipeline/embedding` | 延续 |
| 22 | `strees/computer/networking` | 延续 |
| 18 | `strees/agent-dev/interop/tool` | 延续 |
| 17 | `strees/model-engineering` | 延续 |
| 17 | `strees/software-engineering` | 延续 |
| 16 | `gtrees/engineered-artifacts/computing` | 延续（旧 `trees/computer` 改名） |
| 16 | `.../economic-system/economic-life` | **新进** |
| 15 | `strees/rag` | 延续 |
| 15 | `strees/rag/pipeline/ingestion/dedupe` | 延续 |
| 14 | `.../economic-institution` | **新进** |
| 14 | `.../economic-institution/legal-rights` | **新进** |
| 14 | `strees/agent-dev/fundamentals/context` | 延续 |
| 13 | `strees/agent-dev/architecture/multi` | 延续 |
| 13 | `tables/software-products/linux` | 延续（旧 `operating-systems/linux` 迁入 tables） |
| 12 | `gtrees/agentive-perceptual-systems/artificial-intelligence/api` | 延续 |
| 12 | `strees/agent-dev` | 延续（FOUNDATIONAL） |
| 12 | `strees/software-engineering/software-ecosystem` | 延续 |
| 11 | `.../economic-life/production` | **新进** |
| 11 | `.../economic-space` | **新进** |
| 10 | `strees/agent-dev/engineering/eval` | 延续（FOUNDATIONAL） |
| 10 | `strees/agent-dev/engineering/sandbox` | 延续（FOUNDATIONAL） |
| 10 | `strees/rag/pipeline/vdb` | 延续 |
| 10 | `strees/web-crawler/politeness` | 延续 |
| 9 | `strees/agent-dev/interop/protocols` | 延续 |
| 9 | `strees/rag/pipeline/ingestion/parse` | 延续 |
| 9 | `strees/model-engineering/fine-tune/sft` | 延续 |
| 9 | `strees/model-engineering/fine-tune/data` | 延续 |
| 9 | `strees/web-crawler` | 延续 |
| 9 | `strees/web-crawler/discovery` | 延续 |
| — | `strees/agent-dev/architecture/memory` | 仅凭 FOUNDATIONAL 入选 |
| — | `strees/model-engineering/fine-tune` | 仅凭 FOUNDATIONAL 入选 |
| — | `strees/agent-dev/fundamentals/harness` | 仅凭 FOUNDATIONAL 入选 |
| — | `strees/agent-dev/operations/cloud` | 仅凭 FOUNDATIONAL 入选 |

**掉出 Top 30 的 5 个（内容未删，只是被新高入度节点挤出 / 迁到 tables）：**

| 入度 | 节点 | 说明 |
|---:|---|---|
| 8 | `tables/free-credit` | 从 `trees/computer/ai/free-credit` 迁入 tables，入度未丢，只是第 30 名门槛升到 9 |
| 8 | `strees/model-engineering/fine-tune/eval` | 同上，门槛效应 |
| 6 | `tables/agent-jobs/proof` | 从 `trees/career` 迁入 tables |
| 9 | `strees/web-crawler/social-survey/quality` | 并列第 9，按字典序被挤出 |
| — | `strees/rag/retrieval/agentic-rag` | RAG 重构后拆成 retrieval/agentic-rag 支，父节点入度下降 |

**新入核心的 6 个节点都补齐了 aliases**（新入核心判据：入度 ≥11 且结构上是枢纽；另有 4 个既有核心 aliases 不达标一并补）：

| 节点 | 补前 aliases | 补后 |
|---|---|---|
| `gtrees/engineered-artifacts/computing` | 0/3 | 2/3 |
| `.../economic-institution` | 0/9 | 5/9 |
| `.../economic-institution/legal-rights` | 0/7 | 4/7 |
| `.../economic-life` | 0/6 | 4/6 |
| `.../economic-life/production` | 0/15 | 8/15 |
| `.../economic-space` | 0/6 | 4/6 |
| `strees/android/intent` | 0/5 | 3/5 |
| `strees/rag` | 6/17 | 14/17 |
| `strees/web-crawler` | 0/4 | 3/4 |
| `strees/web-crawler/politeness` | 0/4 | 3/4 |

补法：只加稳定同义词、英文名、缩写，不加错写变体。补齐后核心 34 个中 33 个达成 aliases ≥50%（97.1%）、object 34/34、孤立 0，`--strict` PASS。

## 5. 检索评测

修复后：total 55、recall@5 1.0、MRR 1.0、section_hit 1.0、citation 1.0、failures 0。

**H15 的失败原因是评测集写错，不是检索错。** `eval.jsonl` 里 H15（“找工作或招人时怎么用 AI 岗位地图？”）期望 `career` 节点的 `## AI 行业岗位全景`，但检索命中 `career` 的 `## 怎么用这张图`——而 `career/questions.jsonl` 里同一条问题的 `section` 正是“怎么用这张图”。也就是说检索把问题落到了它自己登记的小节，期望值抄错了。已把 `expected_section` 改为“怎么用这张图”。

顺带发现 `career.md` 有一处结构冗余：`## AI 行业岗位`（第 26 行，一段话，本质是导语）与 `## AI 行业岗位全景`（第 34 行，完整小节）撞名，且前者自称“完整的岗位族收在 **AI 行业岗位全景**”——等于正文点名其他小节，违反“正文不互指”的写法。已删除该导语小节，把 `questions.jsonl` 里 `section` 为“AI 行业岗位”的那条改挂到“AI 行业岗位全景”。

## 6. 结构检查

| 检查 | 结果 |
|---|---:|
| 单个目录缺同名 md | 0 |
| 空目录 | 0 |
| 异名 md（md 文件名 ≠ 目录名） | 0 |

`check.sh` 唯一警告仍是既有问题：`strees/agent-dev/ecosystem/ecosystem.md:103` 出现树结构元话术（“本页……树……”这类自我指涉）。属写法问题，不是错误。

## 7. 内容债：61 个无来源节点

判据：`references.csv` 只有表头。61 个分两类：

**A. 导航 / 父页，31 个（不需要来源索引）**：6 个 gtrees 骨架根（`formal-structure`、`physical-world`、`biological-world`、`agentive-perceptual-systems`、`engineered-artifacts`、`humanities-artifacts`）、`gtrees/engineered-artifacts/computing`、`gtrees/humanities-artifacts/discipline-system`、`strees/software-engineering`（339 字符）、`strees/rag/pipeline`、`strees/rag/knowledge`、`tables/agent-jobs` 等。

**B. 有断言却无来源，30 个（真实债务）**：按正文长度排前几名 `strees/software-engineering/vibe-coding`（2,420 字符 / 6 个断言小节）、`backend`（1,942）、`devops`（1,601）、`architecture`（1,575）、`learning`（1,446）、`strees/rag/pipeline/engineering/learning`（1,284）、`tables/agent-jobs/internship-eligibility`（1,253）、`quality`（1,176）、`strees/rag/knowledge/llm-wiki/lifecycle`（1,097）、`tables/agent-jobs/skills`（999）、`llm-wiki/practice`（970）、`tables/agent-jobs/role-map`（957）、`sdlc/requirements`（942）、`tables/agent-jobs/market`（902）、`sdlc`（873）、`methodology`（846）、`tables/agent-jobs/interview`（846）。

旧基线里“28 个多为父节点”的判断已经不成立：新增债务集中在七层重构新树（software-engineering 子枝、gtrees 学科页）和 `tables/agent-jobs`。**处理方式：本轮只列出、不批量补**，因为补来源必须逐条核对事实，属于内容工作，不在审计范围内。

## 8. 孤立节点：56 → 46 → 40（根节点豁免）

修掉的 10 个是 `tables/android-intents` 卡片：`action-insert`、`action-edit`、`action-locale-changed`、`action-open-document-tree`、`action-video-capture`、`action-create-document`、`action-open-document`、`action-user-present`、`action-call`、`action-sendto`。成因：生成脚本只在正文出现“意图”二字时才写 links 行，这 10 张卡正文恰好没有该词，`links.csv` 只剩表头。已给正文补一句“……，是跨应用的标准意图动作。”并加 `意图,strees/android/intent`；`lint.py tables/android-intents` 复检 0 错 0 警，links 条目 31 → 41。

剩余 46 个分布：

| 树 / 目录 | 数量 | 性质 |
|---|---:|---|
| `tables/free-credit`（bailian、cicd、compliance、ledger、map-data、pcb-fab、sandbox、tokenhub、vector） | 9 | Tier C 卡片停损，无真实上游关系 |
| `gtrees/biological-world`（根 + cells、cell-tissue、organelles、organ-system、molecules、genetics-evolution、ecology） | 8 | 新骨架，父级尚未接线 |
| `tables/vendor-entity`（baichuan、stepfun、lingyiwanwu、kunlun-tech、oppo、vivo、kingsoft-office） | 7 | 厂商卡停损 |
| `gtrees/humanities-artifacts`（根、discipline-system、law、media-content、erotica、public-opinion-content） | 6 | 新骨架 |
| `gtrees/physical-world`（根、astronomy、physics/nuclear-reaction、physics/object-interaction） | 4 | 新骨架 |
| `gtrees/agentive-perceptual-systems`（根、pre-mind、animal-consciousness、human-intelligence） | 4 | 新骨架 |
| `gtrees/engineered-artifacts`（根、infrastructure） | 2 | 新骨架 |
| `gtrees/formal-structure`（根、algebra-geometry） | 2 | 新骨架 |
| `gtrees/human-society`（ethics、political-system） | 2 | 新骨架 |
| `strees/agent-dev`（agent-functions、community-agent） | 2 | 功能页未接线 |

结论：46 里 **34 个来自七层重构的新骨架**，9 + 7 = 16 个是早已停损的 Tier C 卡片。所以“孤立从 16 涨到 56”不是治理退步，而是基线口径没跟上结构变化。

**口径已定（2026-12-15 用户确认）**：树根是入口，由 Web / MCP / 索引直达，不需要 `links.csv` 入边。`kb_health.py` 新增 `root_paths` 判定与 `isolated_roots_exempt` 字段，并从 `isolated` 中扣除，孤立数 46 → **40**。豁免的 6 个是 `gtrees/formal-structure`、`gtrees/physical-world`、`gtrees/biological-world`、`gtrees/agentive-perceptual-systems`、`gtrees/engineered-artifacts`、`gtrees/humanities-artifacts`。剩下 40 个是真实的“未接线”节点，仍然要按 Tier C 停损线管理。

## 9. 近重复

正文完全重复 0 组；近重复标题对 10 对，判读如下：

| 相似度 | 一对节点 | 判读 |
|---:|---|---|
| 0.950 | Programming Languages ↔ C | 正常父子 |
| 0.933 | Agent 生态 ↔ Agent 子生态 | 分工，非重复（见第 10 节） |
| 0.909 | Send ↔ Sendto Intent | 同构兄弟，假阳 |
| 0.905 | Programming Languages ↔ C++ | 正常父子 |
| 0.903 | Nfc Settings ↔ Settings Intent | 同构兄弟，假阳 |
| 0.900 | Open Document ↔ Open Document Tree | 同构兄弟，假阳 |
| 0.897 | Transformer 架构 ↔ 形态族 | 正常父子 |
| 0.889 | Search ↔ Web Search Intent | 同构兄弟，假阳 |

**原第 1 名 `Law ↔ Law`（1.000）已修**：`gtrees/human-society/political-system/law`（名称“法律”，2,049 字符）与 `gtrees/humanities-artifacts/discipline-system/law`（名称“法学”，1,000 字符）内容并不重复，撞的是 front matter 的 `name` 字段（两个都写 `"Law"`）。已把学科侧改为 `name: "Legal Studies"`，复检后该对从列表消失，`重复标题` 仍为 0 组。

4 对安卓意图卡的相似是 40 张同构卡片的必然产物（`action-send`/`action-sendto`、`action-settings`/`action-nfc-settings` 等），按“不合并”处理。

## 10. 生态边界评审：保留，不合并

并排读完两页：

| | `strees/agent-dev/ecosystem/ecosystem.md` | `strees/software-engineering/software-ecosystem/agent/agent.md` |
|---|---|---|
| 视角 | **价值网分析** | **品类地图** |
| 骨架 | 六层价值网表、七类角色、三条价值链、竞争的三个锚点、开放协议、四种生态位、判断五问、常见误判、三要素（H2 共 10 节） | 生态版图（编码 / 通用 / 知识 / 渠道 / 开放栈 / 基础设施）、共有维度表、治理与收敛、“与其他子生态的关系” |
| 回答的问题 | 这个生态里谁赚谁的钱、位置怎么选 | 这个品类有哪些玩家、怎么分层 |

结论：**不是重复，保留两页并明确分工**（价值网 vs 厂商/框架目录）。旧页有独立的治理与维度判断，不降级成厂商名单。

同时发现旧页正文一处残句：第 103 行附近“……讲这个品类怎么组织起来；本页不重复。”句尾缺宾语（原意应为“不重复价值网分析”）。因“正文不点名其他节点”的规则，这里不能补成互指，只能在后续单独修句子；已在第 13 节列为待办。

## 11. 时效

| 项 | 值 |
|---|---:|
| `review-queue.json` 条目 | 50 |
| 逾期 | 0 |
| 全部有“截至”日期 | 50/50 |
| `ref_check` 可达 | 49/50 |
| 不可达 | `tables/coding-agents/cursor`（502 Bad Gateway，next=2026-12-29） |

302 之外的覆盖缺口：全库 `volatile_like` **303** 个，只有 50 个在复检队列里，**253 个在队列外**，其中绝大多数正文没有“截至”日期（抽样：`gtrees/agentive-perceptual-systems/artificial-intelligence/*`、`gtrees/engineered-artifacts/agricultural-engineering`）。按 routine“不单独阻断”处理，只记录。**不扩队列**是旧决策（不为凑数扩），本轮维持。

`cursor` 的 502 属隧道/站点侧问题，不是内容过期，无需改文，下次复检自动重试。

## 12. 工具修复（本轮重点，全部是 bug）

审计跑出“全绿”时必须先确认工具本身没骗人。本轮抓到 4 个：

1. **`tools/routine/near_duplicates.py` 扫错根目录**：写死 `trees/`，而目录早已改名 `gtrees/`，导致永远输出“节点 0、完全重复 0、近重复 0”的**假绿**。新增 `meta_files()` 遍历 `gtrees/strees/tables/specs` 后，恢复真实输出（714 节点、10 对近重复）。
2. **`tools/links-graph/links_graph.py` 根目录不存在**：同样写死 `trees/`，直接报“根目录不存在”退出。改为 `DEFAULT_ROOTS = ("gtrees","strees","tables","specs")`，`node_dirs(roots)` / `load_graph(roots)` 支持多根，`_scan_links()` 同时返回 `edges, broken`，CLI 位置参数改 `default=None`，JSON 的 `root` 字段变列表。修后正常输出（节点 714、边 1,183、双向皆零 46、目标异常 0）。
3. **`tools/kb-content/table_audit.py` 恒真断言**：测试里 `audit(ROOT) == []` 因为扫不到任何树而永远成立，等于没有测试。新增 `KNOWLEDGE_ROOTS` 与 `EXEMPT_PREFIXES = ("tables/",)` + `is_exempt()`，扫四类根但豁免 `tables/`；`--strict` 输出 `over_limit: 0`，4 个测试通过。
4. **`tools/routine/monthly.sh` 会截断月报**：`set -e` 下 `weekly.sh` 因 `ref_check` 非 0（cursor 502）整体中断，月报只剩“## 周检”一节。改为 `bash tools/routine/weekly.sh || echo ...` 并给三个统计调用加 `|| true`。重跑后 `reports/monthly-2026-12.md` 恢复四节（周检 / 重复与近重复 / 链接图 / 健康度）。

另外修了两处内容缺陷：`career.md` 撞名小节（第 5 节）、`discipline-system/law` 的 `name` 撞车（第 9 节）。

**这 4 个 bug 说明一件事：tools 里的路径写死是系统性风险**，以后新增/改名根目录必须先跑一遍工具自检，否则“全绿”可能是工具没扫到东西。

## 13. 待确认事项（本轮未自动执行）

| # | 事项 | 我的建议 | 影响面 |
|---|---|---|---|
| 1 | `tables/android-intents/android-intents.md` 第 21 行的 40 行总表超出“表格 ≤30 行”阈值 | 按 `tables/` 已豁免处理（用户此前明确认可“表根页写满 40 行”）；若坚持阈值则迁到 `list.csv` | 1 个文件 |
| 2 | ~~gtrees 根节点算不算孤立~~ | **已确认：根节点不需要入边**；已实现到 `kb_health.py`，孤立 46 → 40，并补单测 | 已闭环 |
| 3 | ~~是否给 gtrees 新骨架补根级 `links.csv`~~ | 由 #2 的口径直接派生：**不补**。只补有真实上游关系的子节点 | 已闭环 |
| 4 | 剩余 30 个“有断言却无来源”节点是否纳入下一阶段 | 建议纳入，优先 `strees/software-engineering/*` 五页 + `tables/agent-jobs/*` 五页 | 内容工作，非审计 |
| 5 | `strees/software-engineering/software-ecosystem/agent/agent.md` 残句“本页不重复。” | 单独一次提交修句子，改成“不重复价值网分析”这类不带节点名的写法 | 1 行 |
| 6 | 303 个高波动中 253 个在复检队列外 | 维持不扩队列；只要求“正文提到价格/额度/API 就必须写截至日期” | 全库写法约束 |

## 14. 下一阶段建议

1. **先定口径再动手**：#2 和 #3 是同一件事，定完“根节点算不算孤立”，孤立数才能作为指标使用。
2. **内容债优先于指标**：30 个无来源断言节点比“短叶 381 个”重要得多，下一阶段只做这批的来源。
3. **工具先自检**：所有 routine 工具加一条“扫到 0 个节点就报错”的断言，杜绝假绿。
4. **别名欠账分批补**：非核心节点 35.2% 的别名覆盖率偏低，但不必一轮补齐，按子树上新时顺带补。

## 一句话主线

Q4 审计的结论不是“指标变差”，而是**结构先动了、基线没跟上**：节点涨了 130、孤立涨了 30、核心换了一批，但检索仍全绿；真正要治的是 30 个“说了话却拿不出出处”的节点，和 4 个会骗人的工具。
