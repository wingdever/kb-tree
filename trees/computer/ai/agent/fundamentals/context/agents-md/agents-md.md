---
description: "AGENTS.md: a repo-level instruction file for coding agents, its structure and templates"
描述: "给编码 Agent 看的仓库级常驻指令文件：作用、写法、模板与边界"
name: "AGENTS.md"
名称: "AGENTS.md"
---

# AGENTS.md

AGENTS.md 是放在代码仓库里的 Markdown 文件，用标准文本告诉编码 Agent 这个项目怎么工作。官方把它概括为 **“README for agents”**：README 写给人类看，AGENTS.md 写给 Agent 看<RichMediaReference>["https://agents.md/"]</RichMediaReference>。

它不是一个有强制 schema 的协议，而是一个开放约定：没有必填字段，标题和结构都可以自定；不同编码 Agent 可以选择是否读取、如何解释。官方站称已有 6 万多个开源项目使用，并交由 Linux Foundation 下的 Agentic AI Foundation 托管<RichMediaReference>["https://agents.md/"]</RichMediaReference>。

## 它是什么

一句话：**项目级的常驻操作手册**。

它通常放在仓库根目录，也可以放在子目录。Agent 在修改某个文件前，会沿目录树向上寻找离该文件最近的 AGENTS.md，把其中的规则作为上下文。它解决的是“这个仓库的默认工作方式”，而不是“某一次任务的具体要求”。

它适合写：

- 安装、启动、测试、lint、类型检查、构建的精确命令
- 目录结构与关键入口
- 代码风格、命名、错误处理、日志约定
- 不能手改的生成文件、不能回滚的迁移、不能提交的本地文件
- 什么算完成，提交前必须跑什么
- 提交信息与 PR 的格式要求
- 安全边界：密钥、权限、外部调用、 destructive 操作

它不适合写：

- 产品介绍、截图、路线图
- 一次性的任务说明
- 大段教程或完整架构文档
- 会频繁变动的具体文件路径
- 密钥、token、连接串

## 它解决什么问题

### 1. 把重复口述变成默认上下文

每开一个新会话，Agent 都要重新问“用什么包管理器、怎么跑测试、哪些目录不能碰”。AGENTS.md 把这些答案固定在仓库里，减少重复解释。

### 2. 让多个编码 Agent 共用一套规则

同一份文件可以服务 Codex、Cursor、GitHub Copilot、Gemini CLI、Aider、Warp、Zed、Devin、Factory 等工具，避免为每个工具维护一套内容不同的规则文件<RichMediaReference>["https://agents.md/"]</RichMediaReference>。

### 3. 让验证变成可执行动作

官方说明：只要在文件里列出测试、lint 等程序化检查，Agent 会尝试执行这些命令，并在完成前修复失败<RichMediaReference>["https://agents.md/"]</RichMediaReference>。这比“请确保代码正确”有用得多。

### 4. 降低误改与越权风险

Agent 最容易犯的错不是不会写代码，而是改了不该改的文件、加了不该加的依赖、把密钥写进日志。把这些边界写清楚，能挡掉一部分高风险动作。

### 5. 支撑 monorepo 分层

根文件写全仓库通用规则，子目录文件写该包特有的命令和约定。离被改文件最近的规则优先，避免一个巨大的根文件描述所有子项目<RichMediaReference>["https://agents.md/","https://localskills.sh/blog/agents-md-complete-guide"]</RichMediaReference>。

### 6. 作为团队 onboarding 材料

新成员需要知道的环境、命令、坑点，也可以从这里获得。它和 README 的分工是：README 负责“项目是什么”，AGENTS.md 负责“怎么在这个项目里干活”。

## 它不能做什么

AGENTS.md 是上下文，不是执行机制。它的影响有明确上限：

- **不是权限系统**：它不能阻止 Agent 读写文件。真正的硬约束要靠 sandbox、文件权限、hooks、CI、CODEOWNERS 和审批点。
- **不是强制标准**：它是社区约定，没有统一 schema；不同工具的支持程度、优先级和解释方式有差异。
- **不能替代测试**：写了“必须跑测试”不等于测试会拦住错误；测试、lint、类型检查本身要可靠。
- **不能替代代码审查**：它降低沟通成本，不保证产出正确。
- **不是越长越好**：太长会稀释注意力，也会增加每次会话的上下文成本。
- **用户当前指令优先**：AGENTS.md 是默认规则，用户在对话里明确提出的要求优先级更高。

## 文件怎么放

### 单仓库

放在仓库根目录：

```text
repo/
├── AGENTS.md
├── src/
├── tests/
└── package.json
```

### Monorepo

根目录放全局规则，子项目放局部规则：

```text
repo/
├── AGENTS.md                 # 全仓库：安装、目录、提交规范
├── apps/
│   └── web/
│       └── AGENTS.md         # 前端：组件、路由、样式、前端测试
├── services/
│   └── api/
│       └── AGENTS.md         # 后端：分层、错误码、数据库、接口测试
└── packages/
    └── schema/
        └── AGENTS.md         # 共享类型：生成规则、兼容性约束
```

三条实践规则：

1. **根文件只写全局**：仓库结构、安装命令、提交规范、全仓库禁止项。
2. **子文件只写差异**：不要重复根文件内容，只写该包不同的命令和约定。
3. **不要无限嵌套**：通常一层（每个 app 或 package 一个）就够；每个目录都放一份会变成维护负担。

### 优先级

主流约定是：

- 离被编辑文件最近的 AGENTS.md 优先；
- 更深的子目录规则覆盖更浅的父目录规则；
- 用户在对话里的明确指令覆盖文件里的规则<RichMediaReference>["https://agents.md/","https://localskills.sh/blog/agents-md-complete-guide"]</RichMediaReference>。

不同工具实现可能有差异，但“更具体胜于更一般”是共同方向。

## 写作原则

### 1. 先写命令，再写架构，最后写约定

Agent 最需要的是可执行事实。开头就写：

- 安装依赖
- 启动开发服务
- 跑全部测试
- 跑单个测试
- lint、typecheck、build
- 跑评测或集成测试

不要先写一段项目愿景。

### 2. 用精确命令，不用模糊描述

不要写：

> 运行测试

要写：

> `pnpm test`，提交前必须通过。

不要写：

> 注意代码风格

要写：

> TypeScript strict，禁止 `any`；组件用命名导出，不用默认导出。

### 3. 用真实文件当例子

Agent 更容易模仿具体文件：

> 参考 `src/components/ProjectCard.tsx` 的写法，不要用 `AdminPanel.tsx` 里的 class 组件模式。

路径会变，所以例子要选稳定的代表文件，不要列一堆易变路径。

### 4. 明确“不能碰什么”

这是收益最高的部分之一：

- `src/generated/` 是自动生成，禁止手改
- `migrations/` 只追加，不改历史迁移
- 不提交 `traces/`、`.env`、本地缓存
- 不擅自新增依赖，先看现有库能否解决
- 不做与任务无关的重构

### 5. 写“完成条件”

不要只写“做完”，要写可验证的完成标准：

- 测试通过
- lint / typecheck 通过
- 评测不低于基线
- 提供成功和失败各一条 trace
- 说明成本/延迟变化

### 6. 根文件只写全局，子目录写局部

Monorepo 里不要把每个包的规则塞进根文件。根文件写全仓库都成立的事实；子包写该包独有的命令、目录、测试方式和边界。

### 7. 控制长度

实践上建议控制在 200 行以内。超过这个范围，把细节拆到 `docs/` 或子目录的 AGENTS.md，根文件只留索引和硬规则<RichMediaReference>["https://view.inews.qq.com/a/20260506A0271500"]</RichMediaReference>。

### 8. 把它当代码维护

过时的路径比没有路径更糟。建议：

- 跟代码一起 review
- 每季度清理一次
- 路径变了就改，规则废了就删
- 不要把它当“写完就忘”的文档

### 9. 一份来源，其他文件用软链接

如果团队同时用 Claude Code、Gemini CLI 等，可以保留一份 AGENTS.md，其他文件软链接过去：

```bash
ln -s AGENTS.md CLAUDE.md
ln -s AGENTS.md GEMINI.md
```

这样避免多份文件内容不一致<RichMediaReference>["https://agents.md/","https://localskills.sh/blog/agents-md-complete-guide"]</RichMediaReference>。

## 推荐结构

没有强制 schema，但一份能用的 AGENTS.md 通常按这个顺序组织：

1. **项目概述**：两到五句话说清项目是什么、技术栈、主要目录。
2. **命令**：安装、开发、测试、lint、typecheck、build、评测。
3. **结构**：关键目录和入口，标注生成目录、迁移目录、第三方代码。
4. **约定**：命名、类型、错误处理、日志、导入导出、测试写法。
5. **边界**：不能改的文件、不能加的依赖、不能提交的内容、危险操作。
6. **验证**：完成前必须跑的命令，以及预期结果。
7. **协作**：提交信息格式、PR 要求、分支策略。
8. **安全**：密钥读取方式、权限边界、外部调用注意事项。

每一节都问一句：**这是 Agent 必须知道、但从代码里不容易推断的事实吗？** 不是，就删掉或移到别处。

## 模板

模板不是规范，只是起点。按项目删减，保留真正能改变 Agent 行为的条目。

### 模板 1：最小可用版

```markdown
# AGENTS.md

## 项目
一句话说明项目是什么、技术栈、主要目录。

## 命令
- 安装：`pnpm install`
- 开发：`pnpm dev`（端口 3000）
- 测试：`pnpm test`
- 检查：`pnpm lint && pnpm typecheck`

## 结构
- `src/` 应用代码
- `src/generated/` 自动生成，禁止手改
- `migrations/` 只追加，不改历史迁移

## 约定
- TypeScript strict，禁止 `any`
- 跟随周围代码风格，不整体重排
- 错误处理统一用 `Result`，不要吞异常
- 不新增依赖，除非现有库无法解决

## 完成条件
提交前必须通过 `pnpm lint && pnpm test`。
```

### 模板 2：Agent 服务项目

```markdown
# AGENTS.md

## 项目
这是一个 Agent 服务：<一句话职责>。
技术栈：Python 3.12 + FastAPI + LangGraph。

## 命令
- 安装：`uv sync`
- 开发：`uv run uvicorn app.main:app --reload`
- 单测：`uv run pytest -q`
- 评测：`uv run python evals/run.py`
- 检查：`uv run ruff check . && uv run mypy app`

## 结构
- `app/agent/` Agent 图与节点
- `app/tools/` 工具实现，每个工具必须有 schema 和错误返回
- `app/memory/` 会话与长期记忆
- `evals/` 评测集与评分器
- `traces/` 本地 trace 输出，不提交

## 硬性约定
- 新增工具必须包含：输入 schema、超时、重试、幂等键、错误码
- Agent 节点只做编排，业务逻辑放 `services/`
- 所有外部调用必须带 `trace_id`
- 密钥只能从环境变量读取，禁止写入代码和日志
- 改 prompt 必须同步更新 `evals/` 用例

## 完成条件
1. `pytest` 通过
2. `evals/run.py` 不低于基线
3. 提供一条成功 trace 和一条失败 trace
4. 说明成本/延迟变化
```

### 模板 3：Monorepo 根文件

```markdown
# AGENTS.md

## 仓库
pnpm workspace：
- `apps/web`：前端
- `services/api`：后端
- `packages/schema`：共享类型

## 全局命令
- 安装：`pnpm install`
- 全量测试：`pnpm test`
- 只跑某个包：`pnpm --filter <pkg> test`

## 全局边界
- 不修改 `pnpm-lock.yaml`，除非确实新增依赖
- 不修改 `packages/schema/generated/`
- 不提交本地缓存、日志和 `.env`

## 子项目规则
每个子目录有自己的 AGENTS.md，离被改文件最近的规则优先。
```

### 模板 4：子包文件

```markdown
# AGENTS.md

## 本包
`services/api`：Python FastAPI 服务，负责鉴权、计费和 Agent 调度。

## 命令
- 单测：`uv run pytest services/api/tests -q`
- 集成测试：`uv run pytest services/api/tests/integration -q`
- 迁移：`uv run alembic upgrade head`

## 约定
- 路由层只做参数校验和响应包装，业务逻辑放 `services/`
- 数据库列用 snake_case，Python 变量用 camelCase
- 新增接口必须补 integration test
- 不直接抛 `RuntimeException`，统一用 `BusinessException`

## 边界
- 不改历史迁移
- 不把 SQL 拼进路由层
- 不提交本地 `.env`
```

## 与相邻文件的边界

| 文件或机制 | 面向谁 | 加载方式 | 主要用途 |
|---|---|---|---|
| `README.md` | 人类 | 人主动读 | 项目介绍、快速开始、贡献指南 |
| `AGENTS.md` | 编码 Agent | 常驻上下文 | 项目操作手册、约定、边界、完成条件 |
| `CLAUDE.md` | Claude Code | 常驻上下文 | Claude 专属规则，可软链到 AGENTS.md |
| `SKILL.md` | 编码 Agent | 按任务按需加载 | 某类任务的做法、流程、脚本 |
| `.cursor/rules` | Cursor | 规则匹配 | Cursor 专属规则，可按 glob 生效 |
| MCP | Agent 运行时 | 协议调用 | 发现和调用外部工具，不负责项目约定 |

一句话记：

- **AGENTS.md 管“这个项目怎么工作”**
- **SKILL.md 管“这类任务怎么做”**
- **README 管“人怎么理解这个项目”**
- **MCP 管“Agent 怎么调用外部工具”**

AGENTS.md 和 SKILL.md 的差别不是格式，而是加载时机：前者是每次会话都在的稳定上下文，后者是命中任务后才加载的程序性知识。两者可以组合：AGENTS.md 写项目事实与边界，SKILL.md 写可复用的工作流。

## 常见失败

### 1. 把 README 复制一遍

README 讲项目价值、截图、安装；AGENTS.md 讲 Agent 执行时需要知道的操作细节。重复内容既占上下文，又容易在两边不同步。

### 2. 写空泛口号

“写高质量代码”“注意安全”“保持简洁”没有执行价值。要写具体命令、具体路径、具体禁止项。

### 3. 塞太多细节

超过 200 行，Agent 的注意力会被稀释。细节放 `docs/`，这里只留索引和硬规则。

### 4. 写易过时的文件路径

路径会变。能写“认证逻辑在 auth 模块”就不要写死 `src/modules/auth/handlers.ts`。必须写路径时，选稳定的入口文件。

### 5. 只写规则，不写验证

没有“完成条件”的 AGENTS.md，很容易变成建议书，而不是执行约束。

### 6. 把密钥写进去

AGENTS.md 会进 Git，绝对不能放 token、密码、连接串、客户数据。

### 7. 多份文件各写一套

同时维护 `AGENTS.md`、`CLAUDE.md`、`GEMINI.md` 且内容不一致，Agent 会按不同规则工作。用一份主文件加软链接，或明确哪份是权威来源。

### 8. 把它当权限系统

写了“不要改生产配置”不等于改不了。真正的边界要靠权限、沙箱、CI 和审批。

## 一句话主线

AGENTS.md 的价值不在“写得多全”，而在**把项目里那些只能靠口口相传的操作事实，变成 Agent 每次会话都能读到的稳定上下文**；它管默认行为，不管强制权限，所以要和测试、CI、沙箱一起用。

## 参考资料

- AGENTS.md 官方站（开放格式、示例、FAQ 与支持工具列表）：https://agents.md/
- AgentProtocol：AGENTS.md 的约定性质、嵌套优先级与内容边界：https://agentprotocol.ai/agents-md/
- LocalSkills：AGENTS.md 完整指南与 monorepo 优先级：https://localskills.sh/blog/agents-md-complete-guide
- 腾讯新闻《一个文件让 AI Coding 效率翻倍：AGENTS.md 实践指南》：https://view.inews.qq.com/a/20260506A0271500
- GitHub awesome-copilot 的 create-agentsmd 技能说明：https://github.com/github/awesome-copilot
