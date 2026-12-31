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

## OpenCode Go 订阅（$10/月）

OpenCode Go 是官方推出的**低价模型订阅**，解决的是「不想逐家配 API Key、又要稳定访问经过筛选的开源编程模型」这一问题。它与 OpenCode 本体完全解耦：Go 只是众多 provider 之一，不订阅也能正常使用 OpenCode、接自己的 Key 或其他订阅。

| 方案 | 价格 | 覆盖范围 |
|---|---|---|
| Go | $10/月 | 订阅者本人 + workspace 的 API Key；精选开源模型，额度较低 |
| Go Plus | $40/月 | 同一批模型，更高额度、更少中断 |
| Go Teams | $20/成员/月 | 每人独立额度，1 人起，服务账号不覆盖 |

Go 与 Go Plus 另可按 3 / 6 / 12 个月付费，分别比月付便宜 5% / 7.5% / 10%（Go 为 $28.50 / $55.50 / $108）；Go Teams 仅月付。取消后停止续订，但保留已付费周期内的访问；升级到 Plus 或 Teams 会按比例抵扣当期未用额度。

**额度机制**：同一计划下所有付费模型**共享一份月度额度**，切换模型不另算；各模型的「月度上限」是只用该模型时可折算的用量（例如某模型 $15、另一模型 $60，花 $1.50 于前者与花 $6 于后者各消耗 10% 月额度）。5 小时窗口上限为月额度的 20%，自首次使用起算；每周上限为月额度的 50%，每周一 00:00 UTC 重置；月额度按账单周期重置，长周期不改变每月额度。触顶后可改用免费模型，或开启 Use balance 用 workspace 余额继续；响应中的 `opencode.allowance` 字段报告本次请求计入的额度。Decision 与 Embedding 模型按标价计费、无 Go 折扣，Go 上的决策/嵌入月上限即 $10（Go Plus 为 $40，Go Teams 为 $15）。

**接入方式**：在 Console 订阅后，TUI 中 `/connect` 选 OpenCode 登录，再 `/models` 选模型；也可生成 Go API Key 供 Claude Code、Codex、Hermes、OpenClaw 等相近形态的编码 Agent 使用（需带自有 user agent，并在会话中传稳定 `x-opencode-session` 以便路由与 prompt caching），或经 LiteLLM、Bifrost、Portkey、Kong AI Gateway 转发。可用 workspace credit 支付订阅与续费；工作区余额走另一套扣款路径，两者分开。

**边界与注意事项**：官方将该服务定位为主要面向国际用户提供稳定全球访问，模型列表、额度与区域限制会随测试滚动调整（例如 Beam Contributor 模型不支持中国含港澳，Muse Ember 1.1 受 Meta 地区政策限制）；各模型的数据留存从 0 天到 30/55 天不等，敏感代码需先核对当前 Go 隐私表；Go 不含转写与语音模型，仅含部分嵌入模型。订阅前应在官方 Go 页面核对当日模型清单、额度与可用地区。

## Go 中的 DeepSeek 额度与启用条件

「$10 的 Go 能拿到 $100 额度的 DeepSeek」属实，但要按官方口径理解：**DeepSeek V4.1 Flash 1214 在 Go 档的月度上限为 $100**（Go Plus 为 $200，Go Teams 每模型比 Go 高 $5/月；官方另估计 Go 档约 43,300 次请求/5 小时，按典型用量测算）。这里的 $100 是**按该模型公开价格折算的可用用量上限**，不是可提现的 $100 余额，也不是只给 DeepSeek 的独立额度：Go 的所有付费模型共享同一份月额度，5 小时窗口为月额度的 20%（约 $20）、每周为 50%（约 $50，周一 00:00 UTC 重置），一旦混用其他模型就会从同一份额度里扣。

**启用门槛**：Workspace 隐私设置会影响 Go 可用模型——默认允许地区为 Europe & United States，且默认屏蔽会用请求数据训练的付费端点。要启用 DeepSeek V4.1 Flash 1214（以及 DeepSeek V4 Pro），owner 或 admin 必须在 **Settings › Privacy** 的 **Regions** 中选 **Global**；LongCat 2.5 同样需要 Global（它托管在中国）。未保存过隐私设置的 workspace，来自中国地区的请求默认也允许 Global。因此「订阅了却看不到 DeepSeek」通常不是套餐问题，而是地区开关未打开。

**数据与时效**：DeepSeek V4.1 Flash 1214 与 V4 Pro 在 Go 隐私表中标为 0 天留存（ZDR），但 ZDR 协议按月续签，当前协议有效至 2026-12-31；模型清单、折算额度与地区设置都可能随官方调整变化，使用前以 Console 的 Go 页面和 `/v1/models` 返回的实时元数据为准。
