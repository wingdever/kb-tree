---
name: kb-tree-aux
description: kb-tree 节点的附属夹具规范：questions.jsonl、keywords.jsonl、object.json、lineage.json、children.csv、tables.csv、seeds.csv、links.csv、list.csv、references.csv 的字段与校验要点。新增或修改节点附属文件、写回问答记录或来源时使用。
---

# kb-tree-aux — 附属夹具规范

每个节点目录除同名知识 md 外，可放一组 C 层附属文件。它们都不是知识节点、不套四字段 front matter，缺失合法（明确要求逐节点必备的除外）。

## 附属检索夹具 questions.jsonl

每个节点目录可放一份 `questions.jsonl`，把该节点能回答的问题列为机器可读的检索夹具。

编写或校验 `questions.jsonl` 时，用 Read 打开 `${CODEBUDDY_SKILL_DIR}/references/questions-jsonl.md`，按其中的字段规则与校验脚本执行。

巡检脚本会顺带报告覆盖率：`python3 skills/kb-tree/scripts/lint.py <根>` 输出「覆盖 已配/总节点」。加 `--coverage` 可列出缺夹具且二级标题不少于三个的节点。`object.json` 的 `realm`/`kind`/`generality`/`volatility` 取值也由巡检校验，非法枚举直接报错。

## 附属关键词夹具 keywords.jsonl

每个节点目录可放一份 `keywords.jsonl`，把各小节的检索关键词列为机器可读的检索夹具。每行一个 JSON 对象，字段为 `keywords`（非空字符串数组）与 `section`（逐字匹配同级 md 的 H2/H3 标题）。关键词进入索引的 `keywords` 字段、FTS5 与 `aliases.json`，参与召回加权与命中小节判定；写入后须运行 `python3 tools/kb-index/build_index.py` 刷新索引。

编写或校验时，用 Read 打开 `${CODEBUDDY_SKILL_DIR}/references/keywords-jsonl.md`，按其中的字段规则与校验脚本执行。

## 附属对象坐标 object.json

每个节点目录可放一份 `object.json`，用三个坐标登记该节点所讲的对象：`realm`（`logical` 逻辑界 / `material` 物质界 / `symbolic` 符号界）、`kind`（`thing` 东西 / `event` 事件 / `relation` 关系）、`generality`（`particular` 这一个 / `type` 这一类）；再附 `canonical`、`volatility`、`verify` 供核实与复查。

一个节点只给一个三元组，按节点回答的问题的主语判定；主语跨格就拆节点，不在一页混写。

### 方法/流程节点的审计

先看节点在回答什么：回答“怎么做”、有一组可重复步骤的，按方法/流程审计；回答“这个领域/东西是什么”的，按对象本身判，不套本条。判断方法/流程时，不能看标题里有没有“方法”“工程”，也不能因为它“有步骤”就归逻辑界。按**直接操作对象**判：

1. **信息/符号对象**：文档、查询、token、代码、知识记录、计划、标签 → `symbolic`。
2. **物质对象**：内存页、磁盘、设备、样品、物理环境 → `material`。
3. **纯形式对象**：集合、数、证明、无符号载体的算法状态 → `logical`。

再看产物：输出文本、代码、计划、分类结果 → 支持 `symbolic`；造成物理状态改变 → `material`。两类对象同时是主要对象、无法判定主次时，拆节点，不在一页混写。

例：资料检索、翻译、切块、RAG、上下文工程、额度台账 → `symbolic/event/type`；虚拟内存、设备控制 → `material/event/type`；纯数学算法且不依赖符号载体 → `logical/event/type`。

编写或校验时，用 Read 打开 `${CODEBUDDY_SKILL_DIR}/references/object-json.md`，按其中的判定顺序、硬规则与字段取值执行。

## 附属根来源 lineage.json

树与表作为顶层根另立时，根目录可放一份 `lineage.json` 登记类属来源。巡检会校验字段完整性、`relation` 枚举、`parent` 目录存在性，以及可选 `split_from` 的路径有效性。

字段为 `parent`（相对仓库根的知识节点目录）、`relation`（`is-a` / `instance-of` / `aspect-of`）、`reason`（另立根而非挂在父下的理由），可选 `alternatives` 数组记录次归属，可选 `split_from`（相对仓库根的母表目录）声明本表是从母表独立出的内容。类属坐标不参与场景闭包、词项链接，也不改变正文自足与目录层级；`split_from` 由索引构建器写入 `nodes.jsonl` 的 `lineage`、`graph.json` 的 `lineage_edges` 与 `fts.sqlite` 的 `lineage` 表，并参与检索时的父子表一跳扩展。

## 附属次序 children.csv

父目录可放一份 `children.csv`，登记直接子目录的展示序号；文件存在时也不限制还能有哪些子目录。

表头固定为 `name,order`：`name` 写直接子目录名（小写 kebab-case），`order` 写数字。排序键是 `(order, 路径)` 升序：数字小的在前，同号按路径字母序打平。需要插队时取间隔数（如 10 与 20 之间取 15），不必重排其他节点。表里没登记的子目录按默认 10 参与排序，与显式写 10 等价。

表中可以写尚未建立的子目录，作为写作侧的序号占位；索引与界面会忽略这些条目，直到目录与同名 md 真正建好。它只登记同级顺序，不描述节点所讲的对象，也不替代目录层级。

## 关联表 tables.csv

节点目录可放一份 `tables.csv`，登记这个知识点关联的表；表关联只写在这里，不在正文里声明。

表头固定为 `name,path,note`：`name` 写表的中文名，`path` 写 `tables/<name>`，`note` 说明关联理由，可留空。一行一张表，路径必须指向已存在的表目录；索引会把这些条目读入节点的 `tables` 字段，网页暂不展示。

## 移出记录 seeds.csv

节点目录可放一份 `seeds.csv`，记录从这个知识点移出、后来成为根知识点的子知识点。

表头固定为 `name,path,note`：`name` 写移出的子知识点名称，`path` 写它现在的新路径，`note` 说明移出原因。一行一个。索引会把这些条目读入节点的 `seeds` 字段，网页暂不展示。

## 附属词项链接 links.csv

每个节点目录放一份 `links.csv`，登记“本页正文里出现的词 → 它所指向的另一个节点对象”；没有可登记项时只写表头。

表头固定为 `term,target`：`term` 是本页正文出现的词形，单个词直接写，多个等价词形用 `{RAG|检索增强生成}` 这样的组包住（组内至少一个词形出现即可）；`target` 是对象所在节点的目录路径（相对仓库根，如 `strees/rag`）。它只表达“词形指称哪个对象”，不表达上下位或因果关系，也不替代正文的自足规则——正文仍不写相对链接、不点名其他节点。

编写或校验时，用 Read 打开 `${CODEBUDDY_SKILL_DIR}/references/links-csv.md`，按字段、路径与校验规则执行。巡检脚本会检查文件存在性、表头、目标节点、自指、词是否出现在正文，以及重复项。

## 附属清单 list.csv

每个节点目录可放一份 `<节点名>.list.csv`，承载本节点里**可枚举的条目**（教程、工具、厂商、API、论文、产品等），一行一个，像填表一样维护。

表头为 `name,group,source,url,note`，需要标体积时用 `name,group,source,url,note,size`：

- `name`：条目名称，同一文件内唯一。
- `group`：本页定义的分组，通常三到六组。
- `source`：提供方/作者/维护方。
- `url`：直达链接，必须 `http://` 或 `https://`。
- `note`：一句话说明，可留空。
- `size`：可选，预估体积，带计量对象，如 `≈98 MB（PDF，720 页）`；是估算不是精确承诺。

正文只保留定义、分类、选择判断与常见坑，不再重复整张表；清单负责“有哪些、在哪、是什么”。条目增删直接改 CSV，不改 Markdown 表格。

编写或校验时，用 Read 打开 `${CODEBUDDY_SKILL_DIR}/references/list-csv.md`。巡检脚本会检查文件名、表头、列数、必填字段、URL 协议与重名。

## 附属来源索引 references.csv

每个节点目录放一份 `references.csv`，登记正文所依据的来源；没有外部来源时只写表头。

表头固定为 `name,url,note`：

- `name`：来源名称。官方资料写「机构 + 文档名 + 版本/日期」，第三方资料写「作者或机构 + 标题」。
- `url`：直达原文的 `http://` 或 `https://` 链接；确实拿不到固定链接时留空，**不要凭空补一个像样的 URL**。
- `note`：补充说明，可留空；用来标「未附固定链接」「内部资料」「知识树节点」等。

```csv
name,url,note
Model Context Protocol 官方规范（2026-07-28 版）,https://modelcontextprotocol.io/specification/2026-07-28,
张三《Agent 记忆的三种实现》,https://example.com/post,
云湖官网与 Bot 开发文档,,
```

要点：

- 正文不再写 `## 参考资料`，也不在文末堆来源清单；来源索引只存在于同目录 `references.csv`。
- 每篇 1–5 条，只列真正支撑正文的来源，不做书单堆砌；条目按重要性排序，官方规范在前、社区资料在后。
- 正文里已嵌的接口地址（端点、SDK 调用）不必搬进来源表；纯资源清单页也不重复列出同一地址。
- 本页自己的归纳与工程判断用 `> 判断：…` 标出，不写成「官方认为」「业内共识」。
- 不再使用文档顶部的 `> 来源：…` 引用行，也不使用文末来源小节。

编写或校验时，用 Read 打开 `${CODEBUDDY_SKILL_DIR}/references/references-csv.md`。巡检脚本会检查文件存在、表头、列数、`name` 必填、`url` 协议与重复项，并确认正文没有残留 `## 参考资料`。

### 不写操作痕迹

来源交代的是知识从哪来，不是这份文档怎么做出来的。禁止出现：

- `迁移自原笔记 xxx`、`本目录从原笔记迁移`、`原笔记此文件……`、`原笔记未改动`
- `补抓 2026 资料`、`本页源于原笔记对……的思考`、`另一来源：xxx`（含糊指代）

做法：这类句子整句删除，正文直接以知识点陈述开头；「X 提出于某年某月」属于知识史实，可以保留。

### 复查

用 Grep 搜 `迁移自|原笔记|补抓|源于原笔记` 确认无操作痕迹；再确认每个节点目录有 `references.csv`，没有外部来源时只保留表头，正文没有 `## 参考资料`。技术语境里的「数据来源」「词嵌入来源」不算来源关系，保留。
