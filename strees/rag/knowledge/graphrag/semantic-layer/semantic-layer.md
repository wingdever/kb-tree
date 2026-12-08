---
description: "Semantic layer and metric store: governed definitions for deterministic text-to-SQL and KPI answers"
描述: "语义层与指标平台：受治理的指标定义与确定性 Text-to-SQL"
name: "Semantic Layer and Metric Store"
名称: "语义层与指标平台"
---

# 语义层（Semantic Layer）

对结构化数据与 KPI，向量搜索得分接近零——"上季度各地区收入"应走 SQL/语义层，不是向量检索。语义层把指标定义一次、集中治理，让 LLM 查询的是**定义**而非原始表，由定义编译出精确 SQL 交给数据库执行。

## 核心思想：模型查定义，定义查数据

LLM 不直接写 SQL 查原始表，而是把用户问题映射到一个**封闭的、受治理的指标集合**（gross profit、按季度、筛选 West 区），语义层把该请求编译成 SQL，数据库执行。

- **hub-and-spoke**：hub 集中定义指标（dbt 模型旁的代码，如 "Average Order Value"、"Customer Lifetime Value"）；spoke 自动把定义编译成各端点所需 SQL，供 BI、数据科学、LLM/GenAI 消费。
- 一处定义变更，所有 spoke 同步生效。
- 这就是**确定性 AI**：执行是确定的（同一问题同一 SQL 同一结果），不确定的只是意图映射。

## 为什么对 AI 关键

- **消除指标歧义**："Revenue" 在销售部指 gross bookings、在财务部指 ASC 606 确认收入。无治理层时 LLM 同时检索两者，合成自信但错误的答案。治理型业务术语表给每个术语一个 owner、验证过的定义、明确适用范围。
- **失败会"响"**：向原始 text-to-SQL 问一个它不懂的指标，返回自信的错误数字；向语义层问，返回错误——因为该指标未定义。**用"响亮的未答"换掉"静默的错答"**，在财务报告中这是决定性差异。
- **权限按 grant 而非提示**：层只暴露发布的指标与维度，行级规则在查询期应用；敏感列不在模型的词汇表里，而非靠提示词请求它别看。
- **编译出的查询即审计轨迹**，透明性是架构属性，不是事后日志项目。

## 准确率证据

- dbt Labs 2026-04 厂商基准（11 个问题）：语义层 98–100% vs 原始 text-to-SQL 84–90%。基准小、厂商自测，方向一致且差距不小。
- 另一 2026 dbt 基准：某模型 90.0%→98.2%，另一 84.1%→100%。
- 生产系统（维护良好的 YAML 语义模型）text-to-SQL 准确率可达九成上下：Snowflake Cortex Analyst、Databricks Genie、Vanna AI + Defog SQLCoder 在复杂比率查询上均报告相近水平。
- **无语义层时**裸 LLM 对原始 schema 约 57%（Spider 2.0 真实企业任务最佳 Agent 仅 21.3%）——瓶颈是 **schema 误解，不是语言理解**。
- data.world 基准：GPT-4 在原始 SQL 上答对企业问题的比例很低，在同一数据的事实图谱上大幅提高。

## 构建五步（从业务问题出发）

1. **能力问题（competency questions）先行**：写下模型必须回答的问题，它们成为验收测试。
2. **定义指标一次**：每个 measure 声明公式、粒度（grain）、过滤、允许维度，作为版本化定义（代码中的 YAML/DBT，改动走 PR）。
3. **建模实体**：定义实体、关系、粒度。
4. **加约束**：命名规则、治理策略、图约束；用 SHACL 或约束校验。
5. **验证并治理**：用财务/运营已信任的数字校验输出；分配 owner、血缘到术语表、变更控制下演进。

实践建议：**给模型指标 API，而不是 SQL 提示**——把认证指标暴露为可调用函数，模型输出结构化请求，从封闭列表选，无法编造列或误读 join。先用少量核心指标起步，拿历史数据回测，与人工报告基本一致再上线。

## 与向量/图的分工

| 存储 | 装着什么 | 回答什么 |
|---|---|---|
| 向量库 | 文档语义 | "找那段话" |
| 语义层 | 指标、维度、join、过滤、访问规则 | "精确、受治理的数字" |
| 知识图谱 | 实体与类型化关系 | "为什么/关系路径" |

经验法则：**向量找文档、语义层算数字、知识图谱解释关系**。本体让三者说同一种语言。像"为什么 West 区利润率下降？"这样的 Agent 问题，需要语义层的利润率指标 + 图谱的供应商/工厂关系 + 向量检索到的合同条款，三者组合。

## Text-to-SQL：自然语言转 SQL

Text-to-SQL 让用户用自然语言查询结构化数据——LLM 针对数据库 schema 生成 SQL。它在管理良好的领域做内部分析已进入生产可用，但成败几乎完全取决于**上下文工程**，而非模型本身：干净基准上问题近乎解决（BIRD 上接近解决），而未经准备的企业 schema 实际成功率只有一到三成——这就是"企业悬崖"。

一个 2026 的重要转向：更强的模式是 **text-to-semantic 而非 text-to-SQL**——Agent 输出结构化请求（measure、dimension、filter、time grain）给语义层，由层确定性地编译出安全 SQL。本页讲生成技术本身，二者互补。

### 五阶段管线

现代 NL2SQL 不是把 schema 一股脑塞进提示词，而是多阶段管线——理解管线是诊断失败的前提：

1. **Schema 检索与链接（Schema Linking）**：找出与问题相关的表和列。小库 trivial，企业仓库数学上无法暴力（LinkedIn 数百万张表）。LinkedIn SQL Bot 用漏斗：按访问热度过滤 → 向量相似检索 → LLM 重排到 7 张最相关表。Uber QueryGPT 用"workspace"按领域（Mobility/Ads）策展表与 SQL 样本，意图分类 Agent 先路由。**Schema linking 是单一最大杠杆**。
2. **上下文组装**：高信号载荷 = 表/列定义 + 已验证的问-SQL 对（few-shot）+ 业务规则与指标定义 + 格式约束。Lloyds Banking Group 给 schema 加同义词、缩写、验证过的示例查询，exact match 从 80% 升到 86.1%——**单一调整胜过换更新模型**。
3. **SQL 生成**：注意方言（多在 SQLite 基准训练，迁到 PostgreSQL/BigQuery/Snowflake  measurable 下降）与非确定性（同提示两次结果不同；Salesforce Horizon 每提示生成 10 个候选、按相似度选最一致的）。
4. **校验**：语法（EXPLAIN/PARSE）、schema（引用的表列真实存在）、自纠正（失败把错误回灌重试）。LinkedIn SQL Bot 首次失败会回退去拉完全不同的表。
5. **执行与结果**：原始表、图表或自然语言摘要（摘要是感知延迟的大头，流式化可隐藏 SQL 生成的往返）。

Agentic 循环优于一次性翻译：schema 探索 → 对活库执行 → 从执行反馈自纠正，**第一次纠正增益最大，之后递减**。

### Schema 增强（不是原始 DDL）

把原始 `CREATE TABLE` 换成带自然语言注释的增强 schema：每列加用途描述、外键指向、取值含义（如 `ship_region -- 交付地理区域 EMEA/AMER/APAC`）。这些注释是引导模型的提示 token，不是装饰。大 schema 下对 schema 描述做检索（"最小可行 schema"），同时对分类列给样本值、标注已知数据陷阱。

跨表上下文（把邻近表的 schema 纳入打分）在多表同名列时降歧义 30–40%。

### 基准与现实差距

| 基准 | 测什么 | 最好成绩（2026-11） |
|---|---|---|
| Spider 1.0 (2018) | 小而干净库上的单查询 | >85%，基本解决 |
| BIRD (2023) | 更脏更大库 + 外部知识 + VES | 83.40%（AT&T AskData）；人类专家上限约 93% |
| Spider 2.0 (2024) | 真实企业工作流，~800–1000 列库，多步 | code-agent 基线 17.0%（o1-preview 17.1%），远低于 Spider 1.0 的 91.2% |
| BIRD-Interact | 歧义问题 | 前沿模型单独用约 33% |
| BIRD-Ent / Spider-Ent | 企业 schema | 39.1% / 60.5% |

**基准准确率常明显高估生产**（schema 更干净、问题歧义更少）。GPT-4 Turbo 在 BIRD 上无增强约六成，加 schema linking + few-shot + 执行反馈后升到七成半上下。

评估用**执行准确率（execution accuracy）而非字符串相似度**：两条返回相同行的 SQL 就是同一答案，EM 因别名/join 顺序不同会冤枉正确答案（常比执行准确率低不少）。同时分别跟踪 SQL 有效率和执行准确率——模型可做到全部有效但只有六成准确，用户感受到的只有后者。

### 失败模式分类（"跑了"不等于"对了"）

| 错误类 | 症状 | 修复 |
|---|---|---|
| 错误 join 路径 | 重复行、SUM 膨胀（fan-out：订单×3 明细×2 支付 = 6 行） | FK 提示 + 显式 join 链 few-shot；声明关系基数、批准 join 路径；每次 join 前后测行数 |
| 幻觉列 | "column X does not exist" | 对活 catalog 校验标识符；裁剪 schema 块 |
| 错误聚合粒度 | 平均的平均、缺 GROUP BY | 标注 grain 的 few-shot 示例 |
| 指标歧义 | revenue 指 gross/net/booked/recognized 中哪个？ | 先查受治理指标定义，再生成 SQL |
| 日期误判 | "上季度"解析到训练时代 | 注入当前日期、时区、财年规则 |
| 静默空结果 | 明明有数据却返回 0 行 | 零行重试 + 重过滤提示 |
| 越界 | 查询碰到非白名单表 | allow-list 拒绝，再问澄清 |
| 方言不兼容 | PostgreSQL/BigQuery 函数报错 | 目标方言的 EXPLAIN dry-run |

最危险的是**看似合理的错误数字**：查询无错运行、结果看着对，但错误 join 或缺过滤悄悄扭曲——验证 SQL 的人若只看答案不看 SQL，就会把错误带上董事会。

### 提高准确率的工程手段（有证据）

- **DIN-SQL**（schema-link → 分类 → 生成 → 自纠正）：Spider 85.3%，比朴素 few-shot 高约 10 分。
- **RAG over schema + values**：向量 schema 检索 +3.85%（BIRD）/+2.67%（Spider）；Vanna 打包 DDL/文档/SQL 检索。
- **DAIL-SQL**（遮蔽问题 + 查询相似度选例）：Spider 86.6%，第一。
- **自纠正/重试**：第一次纠正增益最大（+4 pts 量级），之后递减；执行反馈修复 40–60% 初始失败。
- **执行引导解码**：中途剪枝错误部分程序，WikiSQL 83.8%。
- **候选生成 + 排序**（CHASE-SQL 多策略候选 + 成对选择器）：BIRD 73.0%。
- **CoT / SQL-of-Thought**：复杂多表查询显式推理降逻辑错误约 40%；查询分解对嵌套/相关子查询尤有效。
- **执行准确率 RL**（ExCoT 只用执行准确率作 DPO 信号，无需奖励模型）。

### 安全护栏（纵深防御）

最危险的误判是"提示词里写只读就够了"——**提示是建议，数据库角色 + AST 级校验才是强制**（只读 role 对策展视图的 SELECT 已被实践绕过，如某 Postgres MCP server）。

- 数据库层强制只读：专用 role 只 SELECT 策展视图，读副本让写入不可能。
- 行级安全在数据库层、传递用户身份实现，而非让 LLM 在 WHERE 里请求。
- 把数据库内容和 schema 注释当作**不可信输入**——检索到的行可能带来提示注入。
- 执行前：EXPLAIN/dry-run、行数限制、超时；执行后：合理性检查、向用户展示生成的 SQL 与解释。
- 歧义时反问用户而非猜测——一行澄清问题比一个错误数字便宜且可信。**注入当前日期/时区/财年**——这一个遗漏比其它所有原因合计造成更多日期错误。

### 成本与延迟

输入 token 主导成本：schema 块通常是每请求最大组件且每轮重发，所以**检索式裁剪既是准确率手段也是成本手段**。结构化输出（JSON schema）去掉 markdown 围栏与解析代码。积极缓存：规范化问题（小写、去标点停用词）哈希后缓存 SQL，仪表盘重复问同样二十个问题，多数请求可命中；结果用短 TTL 单独缓存。按难度路由：小模型判"能否回答"+摘要，中模型写 SQL，失败修复后才升级前沿模型。

### 工具生态

- **Vanna**（MIT）：对问-SQL 对做 RAG，2.0 起 agent-based，带用户身份/审计；领域库上 50–100 个示例后达 80–90%。
- **Wren AI**：开源 GenBI，自带语义层，适合受治理的企业 BI。
- **Snowflake Cortex Analyst**：维护良好的 YAML 语义模型下 85–90%（DABStep Hard 89.9%）。
- **Databricks Genie**：借 Unity Catalog 上下文，企业查询 90%。
- **LangChain / MAC-SQL / MCP DB 工具**：工具箱抽象、多 Agent 协作、直连数据库的 MCP server（Google MCP Toolbox for Databases 等）。

Vanna 2.0 适合嵌入式开发工具，Wren AI 适合受治理企业 BI——解决不同问题，不是同一定价档。
