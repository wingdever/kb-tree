---
description: "OpenCode: an MIT-licensed open source coding agent with model-agnostic providers, multi-surface clients and ordered permission rules"
描述: "OpenCode：MIT 开源、模型无关的编码 Agent，覆盖桌面/终端/手机/SDK 多种入口与有序权限规则"
name: "OpenCode"
名称: "OpenCode"
---

# OpenCode

OpenCode 是 Anomaly 团队主导开发的**开源编码 Agent**，源码在 `anomalyco/opencode`，MIT 许可。它本身不绑定某家模型：通过 Models.dev 接入 200+ LLM 提供商与本地模型，在用户自己的机器上读写仓库、跑命令与测试。按软件产品表的共用比较轴看，它的特征是**开源免费但算力自带、多端同源、靠有序权限规则收口执行风险**。

## 产品形态

同一个 Agent 提供多种入口，会话可跨端接续：

| 入口 | 形态 | 定位 |
|---|---|---|
| 桌面 App | macOS、Windows、Linux | 会话、标签页、diff、内置浏览器与扩展 |
| 终端 TUI | 原生二进制，任意 shell / 编辑器 / 远程服务器 | 面向本地仓库的主入口，安装 `curl -fsSL https://opencode.ai/v2/install \| bash` 或 `npm install -g @opencode/cli` |
| 手机 App | iOS / Android | 远程发起、引导与批准会话 |
| Web | `opencode pair` 生成一次性链接（5 分钟过期） | 浏览器接入本地会话 |
| SDK | `@opencode/ai` 等 | 从自有脚本、CI 与工具驱动 Agent |

同一项目可并行启动多个 Agent 会话；支持 `/undo` 回退文件与对话改动，以及自定义 Agent、SKILL.md 技能、斜杠命令、插件与 MCP server。

## 来源与许可

- 客户端与 Agent 本体完全开源，MIT License，可自行修改、自托管与二次分发；社区贡献者超过 1,000 人，GitHub 星标超过 22 万。
- 使用本身免费，并附带无需账号的免费模型；**模型调用费用另算**——接第三方提供商按该提供商计费，官方另有 OpenCode Go 订阅（$10/月起）提供精选编程模型。因此它是「开源免费客户端」，不是「官方免费算力」。
- 隐私上默认不存储代码与上下文；使用官方免费模型或分享会话链接时会发生数据存储，本地会话仍留在磁盘上。

## 外部接入方式

- **模型侧**：内置多家提供商支持，TUI 中用 `/connect` 登录；可接 ChatGPT Plus/Pro 或 GitHub Copilot 现有订阅，也可通过配置自定义 provider 与本地模型。默认模型在 `opencode.json(c)` 中以 `provider/model` 指定。
- **工具与扩展侧**：通过 MCP 接本地/远程工具，通过 `SKILL.md` 复用工作流，通过插件监听事件扩展逻辑，通过 `AGENTS.md` 与 `instructions` 注入项目约定。
- **配置侧**：支持 JSON / JSONC，按「系统目录 < 用户 `~/.config/opencode` < 项目 `opencode.json(c)` < `.opencode/` 内配置 < 系统托管配置」的优先级从当前目录向根逐级合并；同名键后者覆盖前者，不冲突项保留。可用 `{env:VAR}` 与 `{file:path}` 引用环境变量或密钥文件，避免把 Key 写进配置。
- **程序侧**：SDK 与 CLI 可被脚本和 CI 驱动；`policies` 可硬拒绝 provider、MCP server、skill、plugin 或具体工具调用，供组织层面强制约束。

## 权限与执行边界

`permissions` 是一组有序规则，每条由 `action`（如 `read`、`edit`、`glob`、`grep`、`shell`、`webfetch`、`skill`、`subagent`、`external_directory`、`<server>_<tool>`）、`resource`（路径、命令、URL 等）与 `effect`（`allow` / `deny` / `ask`）组成：

- **最后一条匹配生效**，无匹配时默认 `ask`；一个操作涉及多个资源时，任一 `deny` 即拒绝，否则任一 `ask` 即询问，否则放行。
- 默认基础策略是 `allow *`，但对 `*.env` 与 `*.env.*` 的读取要求询问（`*.env.example` 放行）；内置 `plan` Agent 默认禁止编辑，`explore` Agent 只保留只读与检索类工具。
- `shell` 权限由内置 shell 扫描器拆解 Bash、Zsh、POSIX sh 与 PowerShell 命令逐条匹配，但 `eval` 等动态求值无法安全解析；`shell` 以宿主用户的文件系统、进程与网络权限运行，所以应优先写窄白名单，而不是靠模式识别所有危险命令。
- 项目外路径先经 `external_directory` 检查，默认策略放行；要防止越界访问须显式加 `ask` 或 `deny`。
- `ask` 的批准可选 `once`、`always`（保存为项目级 `allow` 规则）或 `reject`；`policies` 中的硬拒绝在权限规则与已保存批准之后生效，且优先于项目配置。

## 常见误判

- 把「客户端开源免费」当成「模型免费无限用」：不自带 Key 时只能用官方提供的免费模型，第三方模型仍需账号或 API 费用。
- 直接套用 V1 配置：V2 把 `permission` / `bash` / `task` 改名为 `permissions` / `shell` / `subagent`，字段名不兼容。
- 以为默认权限会拦住所有敏感操作：默认策略实际放行大部分动作，只额外询问 `.env`，企业级使用必须显式收窄 `shell`、`external_directory` 与 `policies`。
- 把 `allow always` 当成一次性授权：它会把提议的模式保存成项目级长期规则，宽泛模式（如 `*`）需要事后清理。
