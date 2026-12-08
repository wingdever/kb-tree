# docindex 吸收计划

## 结论

docindex 不替换 `tools/kb-index`，只吸收它成熟的外围能力：**MCP 读取接口、本地 Web 浏览、索引细节与运维教训**。核心检索、评测、四字段规范、`links.csv` 图结构仍以 kb-tree 现有实现为准。

直接替换会丢掉 kb-tree 最重要的结构信息。用 docindex 对当前 kb-tree 做一次临时索引，结果是：622 个 `.md`、17 条链接、27 篇缺 front matter、4 个模板违规；搜索本身可用，但链接数只有 17，因为 docindex 只读正文里的 Markdown 链接，不读 `links.csv`。kb-tree 当前有 859 条 links 边，直接换过去等于把图结构丢掉。

## 落地状态

| 阶段 | 状态 | 提交 |
|---|---|---|
| P2 索引细节 | 已完成 | `ebafef2` |
| P0 只读 MCP | 已完成 | `0a0956c` |
| P1 只读 Web | 已完成 | `c7b557f` |
| P3 运维教训 | 已完成 | `463d008` |

P0 验收查询“简历怎么写”已命中 `trees/human-society/economic-system/economic-resources/spatial-resources/niche-space/institutional-niche/career/resume#内容写法`；P1 的孤儿数、断链数与图数据一致；P2 的 55 条检索评测保持 recall@5 1.0。

## 许可证边界

作者已确认 docindex 与 kb-tree 都是自有项目，许可证差异不作为吸收约束。实现仍按能力独立落地，保留来源记录，避免把两个项目的目录约定混在一起。

## 吸收优先级

### P0：只读 MCP 服务

docindex 的 `mcp_server.py` 提供了可直接被 agent 调用的知识库接口。kb-tree 目前只有 `query.py`，缺一个标准协议入口。

建议新增 `tools/kb-mcp/server.py`，复用 `tools/kb-index/kb_index.py`，不复制 docindex 代码。暴露：

- `search_nodes(query, top)`：调用 `search_index`，返回路径、标题、章节、命中问题、来源。
- `get_node(path)`：返回节点 md、front matter、`questions.jsonl`、`links.csv`、`object.json`。
- `get_links(path)` / `get_backlinks(path)`：读 `index/graph.json`。
- `list_questions(path?)`：按节点或全库列问题夹具。
- `stats()`：节点数、问题数、links 边、object 覆盖率、索引是否过期。
- `verify_index()`：返回 `verify.py` 的过期状态。
- 资源：`kb://stats`、`kb://manifest`。

验收：MCP 初始化、`tools/list`、`tools/call` 均可用；查询“简历怎么写”能返回 `trees/human-society/economic-system/economic-resources/spatial-resources/niche-space/institutional-niche/career/resume`；索引过期时 `stats` 明确提示重建，不静默读旧索引。

### P1：本地只读 Web 界面

docindex 的 Web 界面适合“浏览 + 检索 + 找孤儿/断链”，比 CLI 更适合人工巡检。Web 界面落在 `web/`，静态文件无构建、无 npm，先只读：

- 左侧：全文检索、按树/顶层目录筛选、四个视图：列表、目录树、孤儿节点、失效 links。
- 中间：渲染节点正文，支持标题锚点、相对链接、图片。
- 右侧：front matter、`object.json`、问题夹具、出链/反链、复查日期。
- 深链：`?view=orphans`、`?q=简历`、`#trees/human-society/economic-system/economic-resources/spatial-resources/niche-space/institutional-niche/career/resume`。

写操作暂不做。若以后加，必须沿用 docindex 的安全约定：只改 front matter、正文逐字节不动、先出 diff 再落盘、Host/Origin 校验、自定义请求头。

验收：打开本地页面能搜索“简历”；孤儿视图能列出 `kb_health` 的零入边节点；失效 links 视图与 `graph.json` 的缺失目标一致；页面不修改任何文件。

### P2：索引细节补齐

只补 kb-index 当前缺的，不重复已有能力：

- `sections` 增加 `line` 行号，方便精确跳转与引用；当前只有 heading 与正文。
- `manifest.json` 增加 `build_info`：构建时间、git HEAD、扫描文件数、schema 版本。
- `graph.json` 的边增加 `status`：目标存在/缺失、是否跨树、是否自指；现在只有出边/入边。
- 索引 `lists` 时保留 `group`，供 Web 按组展示；现在只记文件路径。
- `verify.py` 的过期判断已覆盖 md/questions/links/object/list，保持不变。

验收：`build_index.py` 重建后 `nodes.jsonl` 多出 `line` 字段；`verify.py` 仍通过；检索评测 55 条指标不回退。

### P3：运维教训

这些是 docindex 踩过的坑，直接写进 `docs/` 或代码注释，不引入它的数据模型：

- git 日期匹配非 ASCII 路径要加 `-c core.quotepath=false`；否则中文路径大量拿不到 `git_first`/`git_last`。
- `resolved=1` 只表示“磁盘上存在”，不等于“库内节点”；反链与孤儿判定必须看目标 id。
- 正则提取链接会把代码块里的示例当真实链接；必须跳过围栏代码与 HTML 注释。
- `updated` 是快照，不会随正文修改自动更新；不要把它当“最后修改时间”。
- 数值 id 不稳定，路径才是逻辑主键；任何导出、缓存、外部引用都不能用序号 id。
- 派生库必须可全量重建；不要为索引写迁移脚本，先保证 `build()` 可重复。

## 不吸收

- `title/status/updated/tags` front matter 规范：与 kb-tree 四字段冲突，status/tags 当前没有语义。
- `0.0-how-docs/文档索引.md`：会新增一个非节点文档，破坏“目录 + 同名 md”和互不引用规则。
- `readme.md`、`1.9-manifest/`、`0.9-Reference/` 的例外规则：kb-tree 没有这些约定。
- `template.yml` 的 single-H1 默认规则：kb-tree 已有更严格的 `check.sh` / `lint.py`；再加一套规则会双源。
- 1301 行的单体 `docindex.py`：不整包移植，只按能力拆模块。
- FTS5 trigram / BM25 本身：kb-index 已经实现，且多了问题、alias、章节权重与图扩展。

## 推进顺序

1. 先做 P0 MCP，因为它是 agent 消费知识库的最短路径，且不改现有索引。
2. 再做 P2 索引字段，P0 的返回结构会用到 `line` 与 `build_info`。
3. 然后做 P1 Web，读 P2 的新字段。
4. P3 随代码顺手落，不单独开阶段。

## 验收总口径

- `bash tools/check.sh` 0 错误 0 警告。
- `python3 tools/kb-index/evaluate.py --strict`：55 条，recall@5 1.0、MRR 不低于 0.9909。
- MCP 查询“简历怎么写”命中 `trees/human-society/economic-system/economic-resources/spatial-resources/niche-space/institutional-niche/career/resume#内容写法`。
- Web 孤儿视图与 `kb_health` 的零入边数一致。
- 不复制 GPL 代码进 MIT 主代码；所有新增代码为独立实现。
