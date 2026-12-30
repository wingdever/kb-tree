---
description: "Local index query entry, index builds, validation and alternate access surfaces of kb-tree"
描述: "kb-tree 本地索引查询入口、索引构建与校验、以及其它访问方式"
name: "Retrieval and Tooling"
名称: "检索入口与工具"
---

# 检索入口与工具

## 单条查询

标准检索入口是仓库根目录执行：

```bash
python3 tools/kb-index/query.py "<问题>" --top 3 --json
```

返回结果含 `path`、`title`、`matched_section`、`sources`、`volatility`、`scenarios` 与 `via`。检索结合了 SQLite FTS5 的 trigram 全文匹配、一跳词项图扩展和 `questions.jsonl` 中精确问法/别名的加权；拿到命中路径后读取该节点同名 md 的小节正文，不凭标题猜答案。

## 索引构建与校验

`python3 tools/kb-index/build_index.py` 扫描已登记的根树，生成 `index/nodes.jsonl`、`index/graph.json`、`index/aliases.json`、`index/scenarios.json`、`index/fts.sqlite` 与 `index/manifest.json`。`kb_index.verify_index()` 比对源文件哈希、节点集合与 FTS 行数以判断索引是否过期。

`tools/check.sh` 一次跑回归测试、切片扇出检查、场景校验与全库巡检；`skills/kb-tree/scripts/lint.py` 检查结构、front matter、跨节点引用、操作痕迹、可疑数字、跨页重复断言、`questions.jsonl` 字段、`links.csv` 词项链接与 `references.csv` 来源索引。`tools/ref-check/ref_check.py` 按复查队列检查引用可达性与复查日期。

## 其它接入方式

`tools/kb-mcp/server.py` 提供只读 MCP，适合外部 agent 经协议查询；`web/` 提供本地只读浏览与检索页面；`tools/generate-raw/` 按公开清单下载并校验 `raw/` 原始材料；`tools/kb-health/` 统计健康度与子节点扇出。

## 一句话主线

查询走 `tools/kb-index/query.py` 定位节点再读正文，变更正文或新建节点后跑 `build_index.py` 刷新索引，全库一致性由 `tools/check.sh` 统一巡检。
