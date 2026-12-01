# kb-web

kb-tree 的本地只读 Web 界面。它读取 `index/`，不修改任何 Markdown 文件。

## 启动

```bash
python3 tools/kb-web/server.py --open
# http://127.0.0.1:8766/
```

默认只绑定 `127.0.0.1`，不暴露到局域网。

## 功能

- 全文检索：复用 `tools/kb-index` 的 BM25 + 问题/alias 加权 + 1 跳图扩展。
- 目录树 / 列表：按节点目录或字母序列展示，点击打开节点。
- 孤儿节点：零入边节点列表。
- 失效链接：`links.csv` 中目标缺失或自指的边。
- 节点页：正文、front matter、章节行号、问题夹具、出链/反链、object、清单分组、来源与场景归属。
- 深链：`?q=简历`、`?view=orphans`、`#trees/career/resume`。

## API

| 路径 | 内容 |
|---|---|
| `/api/stats` | 节点、问题、边、object、场景与 manifest |
| `/api/tree` | 嵌套目录树 |
| `/api/list` | 全部节点平铺列表 |
| `/api/search?q=&limit=&scenario=&strict=` | 检索结果与摘要；`scenario` 可限定/加权，`strict=true` 只返回场景内节点 |
| `/api/scenarios` | 场景配置与闭包 |
| `/api/node?path=` | 单节点详情 |
| `/api/orphans` | 零入边节点 |
| `/api/broken` | 未解析 links |

## 边界

- 只读：没有写接口，所有 `POST` 返回 405。
- Host 必须是 `127.0.0.1` / `localhost` / `::1`。
- 源文件变更后先运行 `tools/kb-index/build_index.py`；页面不会自动重建索引。
- Markdown 渲染是页面内的小型渲染器，不依赖 npm 或在线 CDN。
