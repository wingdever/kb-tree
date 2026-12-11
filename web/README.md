# kb-tree Web 前端

kb-tree 的本地网页前端，给人浏览、检索与编辑知识库。它读取 `index/` 与节点 Markdown；编辑保存时会写回节点 `.md`，但不重建索引。

## 启动

```bash
python3 web/server.py --open
# http://127.0.0.1:8766/
```

默认只绑定 `127.0.0.1`，不暴露到局域网。

## 前端依赖（不入库）

`web/web/vendor/` 下的开源组件被 `.gitignore` 忽略：清单 `web/vendor-manifest.json` 进 Git，组件文件只存本地。首次使用或换机器后先拉取：

```bash
python3 tools/generate-raw/generate_raw.py --manifest web/vendor-manifest.json verify
python3 tools/generate-raw/generate_raw.py --manifest web/vendor-manifest.json fetch --missing
```

`verify` 校验本地文件是否与清单中的 sha256 一致，`fetch --missing` 只补缺失或校验失败的条目。拉取后即可离线浏览；未拉取时 mermaid 图回退为「查看源码」，其余功能不受影响。

## 热更新

改完源码保存即可，浏览器会自动刷新到最新版本；`server.py` 变更会触发服务进程自重启。设计与实现见 `docs/web-hot-reload.md`。

## 功能

- 全文检索：复用 `tools/kb-index` 的 BM25 + 问题/alias 加权 + 1 跳图扩展。
- 目录树 / 列表：按节点目录或字母序列展示，点击打开节点。
- 孤儿节点：零入边节点列表。
- 失效链接：`links.csv` 中目标缺失或自指的边。
- 节点页：正文（Markdown 表格与 mermaid 图渲染、原文切换、编辑保存）、front matter、章节行号、问题夹具、出链/反链、object、清单分组、来源与场景归属。
- 概览：全树静态布局，叶子节点等高，非叶节点的纵向区间为子节点区间之和；层级自左向右展开，顶部栏可切换「通用 / 专用 / 表 / 文档」，四组不混排；悬浮查看标题与路径，单击或回车跳转该节点正文。
- 编辑：节点页点「编辑正文」进入编辑区，保存写回节点 `.md` 并保留 front matter；`Ctrl/Cmd+S` 保存，未保存离开有确认。
- 图谱：从各树根节点随机选入口的三层目录层级图（会话内固定、同级按父目录 `children.csv` 排序）；右侧栏列出焦点节点的子知识点，可点击换焦点；悬浮看摘要、单击换焦点、双击进正文，支持方向键 / Backspace / Esc / Enter / Space 导航与 ARIA 播报。
- 深链：`?q=简历`、`?view=orphans`、`#gtrees/human-society/economic-system/economic-space/career`。

## API

| 路径 | 内容 |
|---|---|
| `/api/stats` | 节点、问题、边、object、场景与 manifest |
| `/api/tree` | 嵌套目录树 |
| `/api/list` | 全部节点平铺列表 |
| `/api/search?q=&limit=&scenario=&strict=` | 检索结果与摘要；`scenario` 可限定/加权，`strict=true` 只返回场景内节点 |
| `/api/scenarios` | 场景配置与闭包 |
| `/api/version` | 前端文件版本号，供页面检测热更新 |
| `/api/hierarchy?path=&expand=` | 层级图谱：`path` 指定焦点，`expand` 指定第三层展开的子节点 |
| `/api/node?path=` | 单节点详情 |
| `POST /api/node` | `{path, body}` 写回节点正文，保留 front matter，不重建索引 |
| `/api/orphans` | 零入边节点 |
| `/api/broken` | 未解析 links |

## 边界

- Host 必须是 `127.0.0.1` / `localhost` / `::1`；其它 Host 的读写请求均返回 403。
- 写接口仅接受已索引节点路径，正文写回前保留原 front matter；其它路径的 `POST` 返回 405。
- 编辑保存后不重建索引，搜索结果与章节行号需运行 `tools/kb-index/build_index.py` 才会更新。
- Markdown 渲染是页面内的小型渲染器；mermaid 使用按清单拉取到本地的 `web/web/vendor/mermaid.min.js`，不依赖 npm 或在线 CDN（拉取那一步除外）。
