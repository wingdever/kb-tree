# 表组织重构映射表

映射表用于按「主维度 + 共享比较轴」口径重整 `tables/`，并同步重绑词项链接、复查队列与检索索引。

## 判据

- 每个父节点能用一句话说清分类轴。
- 同层子节点同属一个分类轴。
- 同表刻度共用一套比较轴，刻度粒度齐整。
- 层级不超过 4 层，单节点扇出不超过 12。
- 薄节点按是否有独立检索价值判留并，不按体积一刀切；七层概念树只并重复与空标题，保留领域骨架。

## 试点：tables/free-credit

对象根是「平台免费额度」，共享比较轴为来源、抵扣范围、有效期、并发限流、换取条件与隐性成本。根下按三个子容器组织，主维度分别是服务类别、平台厂商与非刻度的方法边界；错挂节点归入七层概念体系。

### 按服务类别的刻度

目标容器 `tables/free-credit/categories`。

| 当前路径 | 目标路径 |
|---|---|
| `tables/free-credit/cicd` | `tables/free-credit/categories/cicd` |
| `tables/free-credit/cloud-computer` | `tables/free-credit/categories/cloud-computer` |
| `tables/free-credit/database` | `tables/free-credit/categories/database` |
| `tables/free-credit/domains` | `tables/free-credit/categories/domains` |
| `tables/free-credit/fine-tuning` | `tables/free-credit/categories/fine-tuning` |
| `tables/free-credit/gen-apis` | `tables/free-credit/categories/gen-apis` |
| `tables/free-credit/map-data` | `tables/free-credit/categories/map-data` |
| `tables/free-credit/notify` | `tables/free-credit/categories/notify` |
| `tables/free-credit/observability` | `tables/free-credit/categories/observability` |
| `tables/free-credit/pcb-fab` | `tables/free-credit/categories/pcb-fab` |
| `tables/free-credit/python-hosting` | `tables/free-credit/categories/python-hosting` |
| `tables/free-credit/sandbox` | `tables/free-credit/categories/sandbox` |
| `tables/free-credit/search-apis` | `tables/free-credit/categories/search-apis` |
| `tables/free-credit/storage` | `tables/free-credit/categories/storage` |
| `tables/free-credit/tool-apis` | `tables/free-credit/categories/tool-apis` |
| `tables/free-credit/vector` | `tables/free-credit/categories/vector` |
| `tables/free-credit/web-hosting` | `tables/free-credit/categories/web-hosting` |

### 按平台厂商的刻度

目标容器 `tables/free-credit/vendors`。

| 当前路径 | 目标路径 |
|---|---|
| `tables/free-credit/ark` | `tables/free-credit/vendors/ark` |
| `tables/free-credit/bailian` | `tables/free-credit/vendors/bailian` |
| `tables/free-credit/cloudflare` | `tables/free-credit/vendors/cloudflare` |
| `tables/free-credit/spark` | `tables/free-credit/vendors/spark` |
| `tables/free-credit/tokenhub` | `tables/free-credit/vendors/tokenhub` |
| `tables/free-credit/zhihu` | `tables/free-credit/vendors/zhihu` |

### 方法、规则与资格

目标容器 `tables/free-credit/practices`，收录不属于刻度、但对使用免费额度必需的通用判断。

| 当前路径 | 目标路径 |
|---|---|
| `tables/free-credit/compliance` | `tables/free-credit/practices/compliance` |
| `tables/free-credit/ledger` | `tables/free-credit/practices/ledger` |
| `tables/free-credit/qualification` | `tables/free-credit/practices/qualification` |

### 错挂归位

| 当前路径 | 目标路径 | 归位理由 |
|---|---|---|
| `tables/free-credit/cross-border-network` | `gtrees/human-society/economic-system/economic-space/information-circulation-media/cross-border-network` | 内容是跨境网络访问的合规通道与法律边界，属于信息流通媒介的制度层，不是免费额度刻度 |

## 引用重绑

路径迁移后同步更新以下引用源：

- 各节点目录的 `links.csv` 中指向旧路径的条目。
- `skills/kb-tree/references/review-queue.json` 中的 `path` 字段。
- 本地检索索引由 `tools/kb-index/build_index.py` 重建。

## 批次二：结构补全与同构复核

### 补全根文档

`tables/software-products` 缺同名根文档，补齐 `software-products.md` 与配套的 `links.csv`、`references.csv`、`questions.jsonl`、`object.json`，给出「软件产品」的主维度与产品形态、来源许可、外部接入方式、适用边界四项共用比较轴。

### 同构复核结论

按五条判据逐表复核，其余表的主维度与刻度均同层同轴，无需迁移：

| 表 | 主维度 | 刻度数 | 结论 |
|---|---|---|---|
| `tables/vendor-entity` | 厂商与经营主体 | 26 | 共用三层主体比较轴，同构 |
| `tables/coding-agents` | C 端编码 Agent 产品 | 20 | 共用免费额度与接入性比较轴，同构 |
| `tables/llm-hardware` | 硬件家族 | 14 | 共用算力与部署比较轴，同构 |
| `tables/platforms` | 采集平台 | 8 | 共用通道与完整性比较轴，同构 |
| `tables/android-intents` | 标准意图动作 | 40 | 共用契约字段，同构 |
| `tables/mobile-sim` | 运营商与手机卡 | 1 | 共用网络、卡形态、计费、漫游、保号比较轴，同构 |

七层概念树的 36 个薄节点均为领域概念骨架，无重复正文或空标题，按判据保留。

### 次序固定

`tables/free-credit/children.csv` 登记 `categories`、`vendors`、`practices` 的展示顺序。

## 批次三：机制树与刻度表对称收口

### 表根收敛

| 表 | 机制承接节点 | 收敛内容 |
|---|---|---|
| `tables/platforms` | `strees/web-crawler/access-channels` | 四条通道、选择顺序、平台差异与数据单元完整性迁入机制树，表根只留七组比较轴与判断顺序 |
| `tables/android-intents` | `strees/android/intent/contract` | 七节契约卡与比较判据迁入机制树，表根只留七组比较轴、收录口径与判断顺序 |

### 容器错配归位

| 旧路径 | 新路径 | 理由 |
|---|---|---|
| `tables/agent-jobs` | `strees/agent-jobs` | 9 个节点是求职流程环节，按树而非刻度表组织 |

路径重绑覆盖词项链接、来源备注、关联表声明、评测集、核心集与工具链清单。

### 商用流程的骨架与执行知识点归位

流程骨架压成叶子节点 `strees/agent-dev/advanced/product/zero-to-one-flow`，保留七阶段顺序、输入输出契约、素材收集案例与可复用边界；流程执行中各阶段用到的知识点按主题植入 10 个机制节点：需求发现与筛选进 `advanced/product`、SOP 与节点契约进 `fundamentals/workflow`、平台与工具选型进 `engineering/frameworks`、按节点选模型进 `engineering/model-routing`、提示词契约进 `fundamentals/prompt`、插件契约与工具优先级进 `interop/tool`、字段映射进 `interop/tool/result-contract`、外部写入幂等进 `architecture/durability`、入口装配进 `fundamentals/harness`、渠道与上线信号进 `operations/prod`。

### 课程内容的机制归位

17 节 Harness 工程课的最小实现与运行观察按机制归入 `strees/agent-dev` 的 15 个节点：循环与集成进 `fundamentals/harness`、工具分发进 `interop/tool`、权限闸门进 `engineering/authz`、hook 事件表进 `architecture/hooks`、计划锚点进 `architecture/patterns/plan-exec`、子循环隔离进 `architecture/multi/building`、技能按需加载进 `interop/skill`、压缩管线进 `fundamentals/context`、记忆召回进 `architecture/memory`、任务图进 `architecture/durability`、后台与定时进 `operations/scheduling`、团队运行时进 `architecture/multi/frameworks`、工具池并入进 `interop/mcp`、脚本编排进 `fundamentals/workflow`、独立判断器进 `architecture/autonomy`。课程作为教程资源由 `strees/agent-dev/advanced/learning/tutorials` 收录。

### 企业邮箱机制补强

`strees/mail/enterprise` 承接组织身份生命周期、认证与域名治理、合规留存与数据驻留、协议迁移四类机制，`tables/enterprise-mail-providers` 表根只保留比较轴与判断顺序。

### SIM 两轴整理

`strees/sim` 以「SIM 凭证与移动服务」为母题，第一层按形态轴与用途轴分开：`forms` 收实体 SIM 与 eUICC，`consumer` 收面向人的网络、计费、漫游、保号、实名与跨境实操，`iot-sim` 收面向设备的物联网连接。形态与用途交叉而非并列，消费级服务商刻度表保留在 `tables/mobile-sim`。

## 根来源归属登记

`strees/`、`tables/`、`specs/` 下 21 个根全部在根目录放 `lineage.json` 登记类属来源，字段为 `parent`、`relation`、`reason`，双归属根可附 `alternatives`。登记只作类属坐标，不参与场景闭包、词项链接与索引传播，正文与目录结构保持不变。

| 母节点 | 归属根 | 关系 |
|---|---|---|
| `gtrees/human-society/economic-system/economic-space/information-circulation-media` | `strees/mail`、`strees/sim`、`tables/mobile-sim`、`tables/mail-providers`、`tables/enterprise-mail-providers` | aspect-of / instance-of |
| `gtrees/engineered-artifacts/computing/software` | `strees/software-engineering`、`strees/android`、`strees/web-crawler`、`tables/software-products`、`tables/coding-agents`、`tables/android-intents` | aspect-of / instance-of |
| `gtrees/agentive-perceptual-systems/artificial-intelligence` | `strees/model-engineering`、`strees/agent-dev`、`specs/deepseek-api` | aspect-of / instance-of |
| `gtrees/agentive-perceptual-systems/artificial-intelligence/nlp/knowledge-system` | `strees/rag` | aspect-of |
| `gtrees/human-society/economic-system/economic-space/career` | `strees/agent-jobs` | aspect-of |
| `gtrees/human-society/economic-system/economic-space/monetary-capital` | `tables/vendor-entity` | instance-of |
| `gtrees/human-society/economic-system/economic-institution/market` | `tables/free-credit` | aspect-of |
| `gtrees/human-society/economic-system/economic-resources/information-resources` | `tables/platforms` | instance-of |
| `gtrees/engineered-artifacts/computing` | `strees/computer`、`tables/llm-hardware` | aspect-of / instance-of |
