---
name: kb-tree
description: 按树状知识树规范构建/扩展离线学习资料库（如 agent-learning）：目录与文件用英文短名缩写、每文件带 description/描述/name/名称 四字段 front matter、知识点拆成子树、各文档自足互不引用。当用户要新建或扩展一个知识库、整理离线学习资料、给笔记加 front matter、把知识点拆成子目录、或提到"知识树/知识库规范"时使用。
---

# kb-tree — 树状离线知识库规范总入口

把主题资料整理成一棵可离线阅览、可无限扩展的 Markdown 知识树。核心约定：**领域顶层目录 + 知识点自成一个目录 + 目录内同名 md + front matter 四字段 + 文档各自自足、互不引用**。

规范按情境拆成三份，按手头任务选用：

- `kb-tree-core`：心智模型、节点类型与挂载、命名与 front matter 四字段。
- `kb-tree-aux`：`questions.jsonl`、`object.json`、`links.csv`、`references.csv` 等附属夹具。
- `kb-tree-review`：构建流程、场景关联、扩展标准动作与自检清单。

## 适不适用

- **适用**：从网上抓取资料整理成离线学习库；一个主题需要拆成多个子知识点；资料需要长期增量扩展。
- **不适用**：单篇笔记、一次性文档、需要在线实时更新的内容。

## 仓库约定

本仓库的项目级约定（仓库地址、主要子树、检查命令与凭证位置）见 `references/project-context.md`；巡检脚本、校验细则与回归测试都放在本技能目录。
