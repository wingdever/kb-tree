---
description: "Top-level knowledge containers and supporting directories of the kb-tree repository"
描述: "kb-tree 顶层知识容器与辅助目录的分工"
name: "Top-Level Containers"
名称: "顶层容器与目录分工"
---

# 顶层容器与目录分工

仓库根目录按「知识容器」与「辅助目录」两类划分。知识容器承载可直接检索与引用的知识文档，辅助目录承载规则、工具、配置与构建产物。

## 知识容器

- `gtrees/`：七棵通用知识树，按 part-of / is-a 展开形式结构、物理世界、生物世界、能动与感知系统、人类社会、工程制品、人文与符号，以解释与决策为主。
- `strees/`：面向专门领域的专用知识树，按机制树或流程树展开跨领域主题；关于 kb-tree 自身的组织、检索与问答写回也另立一棵专用树。
- `tables/`：维度表与清单表，按 instance-of / value-of 在一个主维度上铺开同构刻度，与知识树并列。
- `specs/`：API、协议与标准等规范文档，沿用节点结构。

知识容器内只放知识文档，不放规则文档；各容器自足，互不依赖。

## 辅助目录

- `scenarios/`：跨树横向场景配置，用 include/exclude 子树圈定节点集合，不属于知识树本身，不写节点 front matter。
- `skills/`：可直接加载的 agent 技能与巡检脚本，属工具目录。
- `tools/`：仓库自带可执行工具，含检索索引、只读 MCP、健康度统计、原文重建、节点脚手架与引用时效检查，连同说明一并纳入版本管理；凭证放仓库外。
- `web/`：本地只读网页前端，给人浏览与检索知识库，静态文件无构建。
- `docs/`：规划与治理文档，不承载知识节点，不适用四字段 front matter。
- `index/`：索引构建产物，包括 `nodes.jsonl`、`graph.json`、`aliases.json`、`scenarios.json`、`fts.sqlite` 与 `manifest.json`。
- `raw/`：被忽略的外部原文、PDF 与抓取快照，体积大且版权归原作者，不进入公开仓库；可通过 `tools/generate-raw/` 按清单重建。

## 一句话主线

先分清知识容器与辅助目录：知识落在 `gtrees/`、`strees/`、`tables/`、`specs/` 里，规则、脚本、场景、前端与索引各归其位，互不混放。
