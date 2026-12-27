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
| `tables/zero-to-one` | `strees/zero-to-one` | 7 个阶段加案例，表根为完整流程叙述 |
| `tables/learn-claude-code` | `strees/learn-claude-code` | 17 节课程按序展开，属教程序列 |

路径重绑覆盖词项链接、来源备注、关联表声明、评测集、核心集与工具链清单。

### 企业邮箱机制补强

`strees/mail/enterprise` 承接组织身份生命周期、认证与域名治理、合规留存与数据驻留、协议迁移四类机制，`tables/enterprise-mail-providers` 表根只保留比较轴与判断顺序。
