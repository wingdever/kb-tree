# 知识库原子操作集

本文定义 kb-tree 的写操作模型：把「添加一个知识点」「更新一个知识点」这类语义变更拆成明确的操作集合，并给出常用复合操作。操作面向节点与对象，不面向单个文件的零散改写。

## 操作模型

知识库的第一原语是对象，`canonical` 是对象的身份，路径只是对象的落盘位置。同一个对象可以有多个切面节点，切面各自自足、允许重复；`canonical` 用于对象层聚合与路径迁移时的身份保持，不设内容一致性自动校验。

一次原子操作是最小语义变更：以变更集落盘，全部通过才生效，任一步失败整体回滚。原子性覆盖的是「知识层面的一次变动」，不是单文件写入不损坏。

操作层承担结构性硬约束：路径合法、命名合规、同名 md 存在、front matter 四字段齐全、附属文件表头与字段取值合法、链接目标存在、`canonical` 身份登记正确。内容质量（断言是否成立、来源是否充分、切面是否口径冲突）由巡检报告与人工判断承担，不阻断落盘。

## 路径与文件基线

写操作的目标根目录为 `gtrees/`、`strees/`、`tables/`、`specs/`，场景配置根为 `scenarios/`。跨出这些目录的写入一律拒绝；拒绝空段、`.`、`..` 与非法文件名。

一个节点目录由同名 md 与 C 层附属文件构成：

| 文件 | 语义 | 写操作 |
|---|---|---|
| `<节点名>.md` | 节点正文与四字段 front matter | `replace_body`、`update_front_matter` |
| `object.json` | 对象身份与坐标 | `set_object` |
| `questions.jsonl` | 检索意图夹具 | `set_questions` |
| `links.csv` | 正文词形到节点对象的词项边 | `set_links` |
| `references.csv` | 来源索引 | `set_references` |
| `children.csv` | 直接子目录展示次序 | `set_children` |
| `tables.csv` | 节点关联的表 | `set_tables` |
| `seeds.csv` | 从本节点移出的根知识点记录 | `set_seeds` |
| `<节点名>.list.csv` | 外置条目清单 | `set_list` |

`index/` 是派生层，由源文件全量重建，任何操作都不直接修改。场景配置不属于知识节点，不写节点 front matter。

## 原子操作集合

### 节点生命周期

| 操作 | 语义 | 落盘内容 | 前置校验 |
|---|---|---|---|
| `create_node` | 建立节点目录与初始骨架 | 目录、同名 md（四字段 + H1 + 定义与边界小节）、`references.csv` 与 `links.csv` 表头、空 `questions.jsonl`；可选 `object.json` | 父节点存在；路径全小写 kebab-case；容器合法；同名 md 不冲突；目录不存在；给出 `canonical` 时按对象身份登记 |
| `replace_body` | 替换节点正文 | 同名 md 的 front matter 以下部分，front matter 逐字节保留 | 节点存在；front matter 四字段齐全且闭合；正文无相对链接与跨节点点名 |
| `update_front_matter` | 改四字段中的一个或多个 | 同名 md 的 front matter 段，正文逐字节保留 | `description` / `描述` / `name` / `名称` 齐全，值用双引号；只保留这四个字段 |
| `move_node` | 节点迁移，身份不变 | 目录 relocated；同步重写全库 `links.csv` 的 target、`children.csv` 的 name、`tables.csv` 与 `seeds.csv` 的 path、`scenarios/` 中的路径、指向旧路径的配置 | 新路径合法且无冲突；不是根容器本身；迁移后子目录结构不变；`canonical` 保持原值 |
| `delete_node` | 删除节点 | 移除节点目录 | 无子节点；无 `links.csv` 入边；无场景 include 命中；无 `children.csv` 登记；任一阻塞项存在即拒绝并列出来源 |

### 附属文件维护

每项操作均为单文件原子替换，替换前校验表头与字段，文件缺失时按允许缺失的语义创建，不允许内容质量阻断。

| 操作 | 文件 | 校验要点 |
|---|---|---|
| `set_object` | `object.json` | `realm` 取 `logical` / `material` / `symbolic`，`kind` 取 `thing` / `event` / `relation`，`generality` 取 `particular` / `type`；`canonical` 为纯标识，别名不放进该字段；`volatility` 与 `verify` 符合枚举；同 `canonical` 已存在时登记为同对象切面，不视为冲突 |
| `set_questions` | `questions.jsonl` | 每行可解析，`q` 与 `section` 齐全；`section` 与同名 md 的 H2/H3 标题逐字一致；`role` 取 `primary`（默认）或 `perspective`，同一问题全树最多一个 `primary`，`perspective` 必填 `owner` 且路径存在；`aliases` 为可选同义问法数组 |
| `set_links` | `links.csv` | 表头 `term,target`；单个词或词形组内至少一个词形在正文出现；target 指向已存在节点且非自身；无重复项 |
| `set_references` | `references.csv` | 表头 `name,url,note`；`name` 非空；`url` 为空或 `http(s)`；无重复来源；纯归纳页只保留表头 |
| `set_children` | `children.csv` | 表头 `name,order`；`name` 为直接子目录名且 kebab-case；`order` 为数字；无重名；允许尚未建立的子目录占位 |
| `set_tables` | `tables.csv` | 表头 `name,path,note`；`path` 指向 `tables/` 下已存在目录；一行一表 |
| `set_seeds` | `seeds.csv` | 表头 `name,path,note`；`path` 指向已存在节点；一行一个移出知识点 |
| `set_list` | `<节点名>.list.csv` | 表头 `name,group,source,url,note` 或带 `size`；列数一致；`name` 同文件唯一；`url` 为 `http(s)`；`size` 带计量对象并标明估算 |

### 场景与派生层

| 操作 | 语义 | 校验要点 |
|---|---|---|
| `set_scenario` | 创建或替换 `scenarios/<id>.json` | `include` / `exclude` 路径存在；`include 闭包 - exclude 闭包` 口径成立；单父、无环；`inherit` 取 `subset` / `extend`；不写节点 front matter |
| `rebuild_index` | 从源文件全量重建 `index/` | 扫描四个知识容器与 `scenarios/`；不写迁移脚本；重建后调用 `verify` 与检索评测 |
| `verify_index` | 比对源文件与索引新鲜度 | 覆盖 md、questions、links、object、list 与场景配置；过期时返回明确原因 |
| `lint_scope` | 对给定路径执行结构巡检 | 调用 `skills/kb-tree/scripts/lint.py`，区分错误与警告；错误阻断，警告交人工判断 |

## 常用复合操作集合

复合操作按固定顺序组合原子操作，作为一个变更集一次落盘，共享同一前置校验与回滚边界。下表列出操作序列；序列中的 `lint_scope` 与 `rebuild_index` 在变更集落盘后执行，校验失败时整体回滚。

### 新增与扩展

| 复合操作 | 场景 | 原子序列 |
|---|---|---|
| `add_knowledge` | 新增一个知识点 | `create_node` → `set_object` → `set_questions` → `set_links` → `set_references` → 可选 `set_tables` → 可选父级 `set_children` → `lint_scope` → `rebuild_index` |
| `expand_subtree` | 把已有小节展开为子节点子树 | 批量 `create_node` → 各子节点 `set_object` / `set_questions` / `set_links` / `set_references` → 父级 `set_children` → 父级 `replace_body`（保留自足入口，去掉下沉细节）→ `lint_scope` → `rebuild_index` |
| `add_aspect` | 为已有对象新增一个切面节点 | 按 `canonical` 查同对象切面 → `create_node` → `set_object`（同一 `canonical`）→ `set_questions` / `set_links` / `set_references` → 父级 `set_children` → `lint_scope` → `rebuild_index` |

### 修订与时效

| 复合操作 | 场景 | 原子序列 |
|---|---|---|
| `revise_node` | 修订节点正文及配套夹具 | `replace_body` → `set_questions`（section 对齐）→ `set_links`（正文词形对齐）→ `set_references`（数字与来源对齐）→ 可选 `set_object`（`volatility` / `verify`）→ `lint_scope` → `rebuild_index` |
| `refresh_review` | 高波动节点到期复查 | `replace_body`（更新截至日期与数值）→ `set_references`（更新来源与年份）→ 可选 `set_object` → 更新复查队列配置 → `lint_scope` → `rebuild_index` |
| `reorder_children` | 调整同级展示顺序 | 父级 `set_children`（取间隔数插队，不重排其余节点）→ `rebuild_index` |

### 迁移与重构

| 复合操作 | 场景 | 原子序列 |
|---|---|---|
| `promote_to_root` | 子知识点升为根知识点 | `move_node` → 可选 `set_object` → 原父级 `set_children` 与 `set_seeds`（登记移出）→ 原父级 `replace_body`（去掉重复细节）→ `lint_scope` → `rebuild_index` |
| `demote_to_table` | 专门主题迁入 `tables/` | `move_node` → 可选 `set_list`（大表外置）→ 引用方 `set_links` / `set_tables` → `lint_scope` → `rebuild_index` |
| `update_scenario` | 调整横向场景切片 | `set_scenario` → `scenario.py check` → `rebuild_index` |

### 合并、拆分与下线

| 复合操作 | 场景 | 原子序列 |
|---|---|---|
| `merge_nodes` | 合并同一对象的重复节点 | 选定保留节点与 `canonical` → `replace_body`（合并正文）→ `set_questions` / `set_links` / `set_references` → 全库重写指向被并方的 `links.csv` 与场景配置 → `delete_node` → `lint_scope` → `rebuild_index` |
| `split_node` | 从节点拆出独立切面 | `create_node` + `set_object`（可同 `canonical` 或新身份）→ 新节点 `set_questions` / `set_links` / `set_references` → 原节点 `replace_body`（保留自身切面）→ 原节点 `set_questions` / `set_links` / `set_references` → `lint_scope` → `rebuild_index` |
| `retire_node` | 停损下线薄叶或过期卡片 | 检查反链与场景归属 → 引用方 `set_links` → `delete_node` → 父级 `set_children`（移除或留占位）→ `lint_scope` → `rebuild_index` |

## 校验与回滚口径

### 结构性硬约束

以下约束由操作层执行，不通过即拒绝整个变更集：

- 路径位于四个知识容器或 `scenarios/` 之内，段名全小写 kebab-case，无空段与 `..`。
- 每个节点目录有同名 md，front matter 恰好四字段且值用双引号。
- 附属文件表头固定，字段取值在枚举内，`section` 与正文标题逐字一致，`links.csv` 目标存在且非自指，`tables.csv` 与 `seeds.csv` 路径存在。
- `object.json` 的 `canonical` 是纯标识；同 `canonical` 多落点按切面登记，用于检索侧的对象聚合。
- 场景配置单父无环，`include` / `exclude` 路径存在。
- 直接子节点不超过 12 个；超出时先在父级分组，或在 `references/child-fanout-exceptions.json` 登记例外。

### 内容报告与人工判断

以下内容不设自动阻断，由巡检输出后交人工处理：

- 断言是否有可核验来源、数字是否带采集时间、判断是否正确标注。
- 同一对象多个切面之间是否口径冲突、正文是否出现不该有的重复。
- 别名是否含错写变体、近重复是否属于正常父子或同构兄弟。
- 正文长度与短叶数量是否触发停损线。

### 变更集与回滚

复合操作先生成变更集：文件清单、每步操作、原子替换顺序、前置校验结果。落盘采用同目录临时文件加 `os.replace`，保留原文件权限。任一步失败时按变更集的逆序恢复已写文件与新建目录，不留半拉子节点；索引不参与回滚，失败后保持原索引并由 `verify_index` 报告新鲜度。

单独原子操作完成后返回 `index.ok=false`，提示重建索引；复合操作完成时执行 `rebuild_index`，把索引新鲜度纳入同一操作的验收结果。
