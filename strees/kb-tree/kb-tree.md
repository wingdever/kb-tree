---
description: "Self-description of the kb-tree offline knowledge repository: scope, top-level layout, scale and role in an agent workspace"
描述: "kb-tree 离线知识树自述：定位、顶层布局、规模快照与在 agent 工作区中的角色"
name: "kb-tree Offline Knowledge Tree"
名称: "kb-tree 离线知识树"
---

# kb-tree 离线知识树

kb-tree 是一份以 Git 版本管理的离线 Markdown 知识库，供 Agent 直接读写文件、运行脚本来检索与积累知识。它不依赖向量数据库或外部服务，正文即唯一事实源，检索由本地 SQLite FTS5 索引与词项图承担。

## 内容概览

知识按四类顶层容器铺开：`gtrees/` 放七棵通用知识树（形式结构、物理世界、生物世界、能动与感知系统、人类社会、工程制品、人文与符号），`strees/` 放面向专门主题的专用树（含关于 kb-tree 自身的这棵），`tables/` 放维度表与清单表，`specs/` 放 API、协议与标准等规范文档。其余目录承担工具与运行支撑：`scenarios/` 是跨树场景配置，`skills/` 是可加载技能与巡检脚本，`tools/` 是仓库自带可执行工具，`web/` 是本地只读前端，`docs/` 是规划与治理文档，`index/` 是构建产物。

截至 2026-12-27 的索引构建：737 个节点、1245 条已解析词项边、3599 个别名、2 个横向场景。节点规模随问答写回与重构变化，精确值以 `index/manifest.json` 为准；运行 `python3 tools/kb-index/build_index.py` 重新生成索引与统计文件。

## 定位与边界

这个仓库由四个侧面构成：顶层容器的目录分工、节点形态与附属文件、本地检索入口与工具、问答写回与迭代方式。四个侧面分别承载不同层次的说明，组织与维护规则集中在根目录 `README.md` 与 `AGENTS.md`，不混入知识正文。

在 Agent 生态里，kb-tree 以普通工作区的方式接入桌面 agent：专用「知识库问答」角色（`kb-answer`）绑定该工作区，用文件工具直接检索和追加写回，手机端通过远程会话把问题送到该角色，回答沿会话事件返回。只读 MCP 服务保留作为另一种接入方式。

## 一句话主线

kb-tree 把知识写成可版本化的离线 Markdown 文件，用本地索引做轻快检索，并把每次问答的问法与未解之谜按节点追加回知识树，让知识随提问迭代生长。
