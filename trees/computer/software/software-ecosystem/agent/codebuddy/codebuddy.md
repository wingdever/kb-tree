---
description: "CodeBuddy: Tencent's code agent driven through REST, ACP, A2A and SDK instead of manual IDE operation"
描述: "CodeBuddy：可用 REST、ACP、A2A 与 SDK 从外部驱动的腾讯代码智能体，而非只能人工操作 IDE"
name: "CodeBuddy"
名称: "CodeBuddy（腾讯云代码助手）"
---

# CodeBuddy

CodeBuddy 是腾讯云的代码智能体，覆盖 CLI、IDE 与云端三种形态。它不只是一个等人打开编辑器、敲提示词的插件，而是一具能读仓库、改文件、跑命令、保留会话的**执行体**；终端、网页与编辑器都是接在它身上的客户端。

这个区分决定了接入方式：**CodeBuddy 可以被外部程序驱动，不必由人守在界面前一步步操作。** 外部通信有三条主路：面向服务端的 REST API、面向客户端的 ACP（Agent Client Protocol），以及面向其他 Agent 的 A2A（Agent2Agent）。人仍然定目标、批高风险动作、验收结果，但重复执行与批量派发可以交给程序。

## 为什么把 CodeBuddy 看成“执行体”

一个能改代码的 Agent 不只是模型加提示词，它至少要凑齐四件东西：

| 组成 | 作用 | 缺了会怎样 |
|---|---|---|
| 模型与工具循环 | 决定下一步做什么、调哪个工具 | 只会聊天，不会落地 |
| 工作区 | 读写仓库、保留 diff 与产物 | 每次从零开始，无法交付补丁 |
| 沙箱与权限 | 限制命令、文件与网络可达范围 | 一次误操作影响整台机器 |
| 会话与任务记录 | 保存上下文、审批与执行轨迹 | 中断后无法恢复，也无法审计 |

“体”强调的是这四件东西绑在一起、长期存在并可被外部寻址。界面可以换：终端 TUI、Web UI、IDE 面板、IM 渠道都能接；换界面不改变执行体本身。一个只有聊天框、没有工作区与任务生命周期的产品，不构成独立的代码执行体。

## 外部通信：REST、ACP 与 A2A 三条路

CodeBuddy 公开的接口面向“另一个程序”，不是“另一只手”：

| 通信面 | 入口 | 传输 | 适合什么 |
|---|---|---|---|
| REST API | `codebuddy --serve` 后的 `/api/v1/*` | 无状态 HTTP 请求 / 响应 | Webhook、管理操作、CI、简单查询 |
| HTTP ACP | `/api/v1/acp` | 有状态 JSON-RPC over SSE | 远程 Agent 客户端、需要流式会话的应用 |
| stdio ACP | `codebuddy --acp` | JSON-RPC over stdio | 编辑器直接拉起本地 Agent 进程 |
| A2A 服务端 | `codebuddy --a2a` | A2A JSON-RPC over stdio | 其他 Agent 把任务委派给 CodeBuddy |
| A2A 客户端 | 四个 A2A 工具 | 先发现 Agent Card，再调用远端 Agent | 让 CodeBuddy 主动调用其他 Agent |

REST、ACP 与 A2A 不是三个产品，而是同一执行体的三个通信面：REST 适合“派一件事、拿一个结果”，ACP 适合“建一个会话、持续收发事件、中途审批与取消”，A2A 适合“把一段任务连同上下文交给另一个 Agent”。

## ACP：把执行体接进编辑器或自有客户端

ACP 是 Zed 编辑器提出的通用 Agent 协议，核心作用是把 Agent 的**服务端**与**用户界面**解耦：客户端负责界面、会话展示与部分本地能力，服务端负责模型、工具循环与执行。任何支持 ACP 的客户端都能接 CodeBuddy，不必为它写一套私有 UI。

**本地 stdio 模式**：

```bash
codebuddy --acp
```

Zed 的配置写在 `~/.config/zed/settings.json`：

```json
{
  "agent_servers": {
    "CodeBuddy Code": {
      "command": "codebuddy",
      "args": ["--acp"],
      "env": {}
    }
  }
}
```

配置完成后在 Zed 侧栏新建一个 CodeBuddy 线程即可对话。用 API Key 时要在 `env` 里配 `CODEBUDDY_API_KEY`，并按版本设置 `CODEBUDDY_INTERNET_ENVIRONMENT`：海外版不设，中国版 `internal`，iOA 版 `ioa`。

**远程 HTTP 模式**：先 `codebuddy --serve`，再走 `/api/v1/acp`。连接由 `POST /api/v1/acp/connect` 建立，返回 `connectionId` 与 `sessionToken`；`GET /api/v1/acp` 订阅 SSE 通知，`POST /api/v1/acp` 发 JSON-RPC 请求（`newSession`、`prompt`、`cancelRun` 等），`DELETE` 断开。

两条通道要分清边界：**stdio 是 ACP 的标准传输；HTTP/SSE 是 CodeBuddy 在 HTTP API 层对同一套 ACP 会话语义的承载，该 HTTP API 目前标为 Beta。** 因此不能说“ACP 协议本身定义了 HTTP”，只能说同一个执行体同时暴露了本地 stdio 与远程 HTTP 两个入口。

ACP 有几个对“外部通信”很关键的设计：

- **客户端能力代理**。客户端声明支持 `fs.readTextFile`、`fs.writeTextFile` 与 `terminal` 后，CodeBuddy 会把相关文件与终端工具调用代理给客户端执行。这样文件留在客户端一侧，Agent 不必把整个仓库搬到服务端。
- **会话级请求 ID**。`session/prompt` 的 `_meta` 可带 `codebuddy.ai/conversationRequestId`，要求是 32 位、无连字符的小写 UUIDv7；客户端负责唯一性，服务端不回扫历史查重。它让一次外部请求能贯穿转写、语义消息与模型请求头。
- **命令与能力发现**。新建会话时服务端推送 `available_commands_update`，把项目级、用户级与插件 Skills 的命令列表交给客户端做补全；`getConfigOptions` / `setSessionConfigOption` 可切换上下文预算档位。
- **多 Agent 状态推送**。Agent Teams 的状态通过 `session_info_update` 的 `_meta['codebuddy.ai/teamUpdate']` 推送，成员消息带 `memberEvent` 标签，客户端据此把消息路由到对应成员的会话时间线。
- **刷新恢复**。`loadSession` 的 `replayHistory` 完成后会自动补推当前 Team 状态，成员会话历史也通过 ACP SSE 回放，不必额外调 HTTP 接口。

> 判断：ACP 的意义不是“多一个协议”，而是把**界面与执行**拆开。客户端可以换、可以远程、可以只做审批面板；执行体仍然是同一个。

一个入口限制要注意：ACP 与 `--serve` 都不接受 `--agent multitask` 或 `--multitask`，入口守卫会直接拒绝并以非零退出。多任务协同是会话级覆盖层，不是启动模式。

## A2A：Agent 与 Agent 之间的协作

A2A 与 ACP 解决的不是同一件事。ACP 连接 Agent 与客户端，重点是会话、界面与审批；A2A 连接 Agent 与 Agent，重点是把任务、上下文和结果交给另一个执行体。CodeBuddy 同时提供入站服务端与出站客户端两种角色：

| 角色 | 入口 | 传输 | 能做什么 |
|---|---|---|---|
| 入站 A2A 服务端 | `codebuddy --a2a` | stdio 上的 A2A JSON-RPC | 接收 `SendMessage`；TaskStore 支持 `GetTask`、`ListTasks`、`CancelTask` |
| 出站 A2A 客户端 | `A2AGetAgentCard` 等四个工具 | 发现 Agent Card 后调用远端 Agent | 发现能力、发消息、查任务、取消任务 |
| 云端平台 | CloudAgent | 平台级 A2A | 跨平台发现与委派，编码 Agent 在沙箱中执行 |

### 入站：把 CodeBuddy 当 A2A 服务端

用 `codebuddy --a2a` 启动，从 stdio 接收 A2A JSON-RPC。`SendMessage` 可直接处理；进程内 TaskStore 支持 `GetTask`、`ListTasks`、`CancelTask`；其他方法交给 A2A SDK，按服务端实际能力处理，没有对应能力时返回协议错误。

单独使用时 A2A 独占 stdio；与 `--input-format stream-json --output-format stream-json` 组合时，两种协议按行分流并复用同一会话。它**不能与 `--acp` 同时启用**，所以“既做编辑器客户端、又做 A2A 服务端”要拆成两个进程，或在前面加一层网关。

CLI 参考只给出了 `--a2a` 的 stdio 入口，没有给 CLI 直接监听 HTTP 的 A2A 参数。本地接入可以由父进程拉起子进程、直接把 stdin/stdout 当协议通道；要跨机使用，需要外层做 stdio 到网络的转发，不能假设 CodeBuddy 自己就是一个 HTTP A2A 服务。

### 出站：让 CodeBuddy 调其他 Agent

出站由四个工具组成：`A2AGetAgentCard` 先读远端 Agent 的能力声明，`A2ASendMessage` 发起任务，`A2AGetTask` 查进度，`A2ACancelTask` 取消。Agent Card 的发现列表来自 `CODEBUDDY_REMOTE_AGENTS_URL`，结果会按 `CODEBUDDY_A2A_DISCOVERY_TTL_MS` 缓存，避免每次工具调用都重新拉取。

出站默认关闭，受云端 `ProductFeature.A2AOutbound` 控制。本地开发可用 `CODEBUDDY_A2A_OUTBOUND_ENABLED=1` 强制打开；这个变量只能“开”，显式设 0 不等于强制关闭，云端仍可下发 false 作为 kill-switch。

### 云端：CloudAgent 的 A2A

CodeBuddy 的云端形态 CloudAgent 把 A2A 做成平台能力：外部 Agent 通过 Agent Card 发现它，跨平台发起协作，CodeBuddy Code 在 Runtime 沙箱中拉仓库、改代码、跑测试，再把 PR 链接、变更摘要与测试状态回传给调用方。这条链路适合“客服 Agent 接单、编码 Agent 干活”这类跨平台委派。

### 边界与坑

- **A2A 不是 ACP 的替代品**。要给人看流式输出、做审批面板，仍用 ACP 或 REST；A2A 交付的是任务与结果，不负责渲染会话界面。
- **入站只有 stdio，不等于远程不可用**。远程要靠外层桥接或 CloudAgent 的平台入口，别把 `--acp-transport streamable-http` 误当成 A2A 的 HTTP 入口。
- **权限按任务隔离**。A2A 调用方拿到的是执行能力，不是整台机器；给远端 Agent 独立工作区、只读挂载或受限工具集，不要把高权限 token 交给不受信任的调用方。
- **重试前先查任务**。网络超时后盲目重发 `SendMessage` 可能产生第二个任务；先用 `GetTask` 看原任务状态，再决定重试或取消。

> 判断：A2A 让 CodeBuddy 从“被程序驱动的执行体”变成“可被其他 Agent 委派的执行节点”。协议只解决消息与任务模型，真正决定安全的是工作区隔离、权限映射与任务幂等。

## 一次 REST 调用的完整链路

1. **起服务并认证**。`codebuddy --serve --port 8080 --session-id my-session`；请求带自定义头 `X-CodeBuddy-Request: 1`。
2. **提交任务**。向 `/api/v1/jobs` 发 `prompt` 与 `cwd`，按需带 `model`、`agent`、`permissionMode`；需要隔离时带 `bgIsolation=worktree`。
3. **拿任务 ID**。响应里记录 `id`，不要只记 `sessionId`：一个会话可以承载多次执行。
4. **订阅流**。打开 `/api/v1/jobs/:id/stream`，消费转写事件；断线重连后先接受快照，再补增量。
5. **处理阻塞**。任务进入 `blocked` 时，把审批请求翻译成你产品里的确认卡片；同意后调 `/reply`，拒绝则调 `/stop`。
6. **收尾**。收到 `done` 后通过 `/api/v1/files/*` 取 diff 与产物；`failed` 要保留错误与最后一条工具输出。
7. **清理**。不再需要的任务记录可删除；长期任务用可恢复列表续跑，而不是重新提交一遍。

核心 REST 端点：

| 动作 | 端点 |
|---|---|
| 提交一次前台执行 | `POST /api/v1/runs`，异步返回 `runId` |
| 查执行状态 | `GET /api/v1/runs/:runId` |
| 订阅执行结果 | `GET /api/v1/runs/:runId/stream`（SSE） |
| 取消执行 | `POST /api/v1/runs/:runId/cancel` |
| 派发后台任务 | `POST /api/v1/jobs` |
| 查任务 / 订阅 / 回复 / 停止 | `GET /jobs/:id`、`GET /jobs/:id/stream`、`POST /jobs/:id/reply`、`POST /jobs/:id/stop` |
| 取产物 | `/api/v1/files/*`、`/api/v1/fs/*` |

最容易被忽略的是**提交是异步的**：`POST /runs` 或 `POST /jobs` 只给你一个 ID，执行在后台继续。调用方要么轮询，要么订阅 SSE；把这两个端点当同步函数用，会得到“接口返回了但代码没改”的假象。

## 状态机：blocked 才是关键

后台任务的生命周期有两个维度，不能混成一个：

- `state`：`working` / `blocked` / `done` / `failed` / `stopped`，表示任务走到了哪一步。
- `status`：`busy` / `waiting` / `idle` / `stopped`，表示进程当下忙不忙。

`alive` 与 `settled` 是独立字段：进程还活着，不代表任务没结束；任务已结算，也不代表进程已退出。接入方判断“能不能继续”要同时看这两个，而不是只看 HTTP 200。

**`blocked` 是外部驱动里最重要的状态。** 没有界面时，Agent 一样会停在“需要人确认”的节点上；如果客户端不识别 `blocked`、不回应审批，任务会在后台一直挂着，看起来像超时，实际是在等人。把人的确认变成一条协议事件，才是“无人值守但不失控”的关键。

## 五种外部驱动

| 方式 | 入口 | 适合 | 代价 |
|---|---|---|---|
| REST + SSE | `--serve` 的 `/api/v1/*` | 服务端集成、IM、CI、定时任务 | 要自己管任务 ID、流重连与审批回填 |
| Agent SDK | TypeScript / Python 的 `query()` 与会话对象 | 在自己的应用里嵌入 Agent | SDK 默认不加载文件配置，行为要显式指定 |
| ACP | `--acp` 或 `/api/v1/acp` | 编辑器、自有客户端、远程面板 | 客户端要实现会话、通知、审批与重连 |
| 无头单次 | `-p` 或 headless 输出模式 | 一次性脚本、流水线 | 无中途进度、无法 steer，只能整体验收 |
| A2A | `--a2a` 或出站 A2A 工具 | 其他 Agent 委派任务、CodeBuddy 调远端 Agent | 入站只走 stdio；出站受云端开关控制 |

五者不是替代关系：REST 负责“把活派出去”，SDK 负责“在自己的进程里编排”，ACP 负责“做一个像样的客户端”，A2A 负责“在 Agent 之间转交任务”，无头模式负责“一次性跑完就走”。

## 为什么外部驱动优于人手操作

| 维度 | 人手操作 | 程序驱动 |
|---|---|---|
| 触发 | 人打开界面、输入、点发送 | 定时器、Webhook、CI、另一个 Agent 触发 |
| 并发 | 一个人一次盯一个会话 | 多个 job 并行，按资源与配额调度 |
| 上下文 | 留在人的脑子里与聊天记录里 | `prompt`、`cwd`、`permissionMode` 可版本化 |
| 审计 | 截图与回忆 | 请求、事件流、工具调用、产物都可留痕 |
| 复现 | 难以复刻同一串点击 | 同一请求体可重放，差异可对比 |
| 延迟 | 等人上线 | 7×24 可派发，分钟级启动 |
| 安全边界 | 靠人自觉 | 认证、权限模式、隔离与配额可强制执行 |

> 判断：外部驱动的优势不在“更快”，而在**可编排与可审计**。人手操作适合探索和验收，重复执行与批量派发应该交给 API 或 ACP。

代价也要说清：程序驱动把“一次误操作”放大成“一批误操作”。没有幂等、配额、权限分级和停止开关时，自动化只会更快地制造事故。

## 认证与权限：接口越大，门越要窄

- **自定义请求头**。除豁免路径外，所有 REST 请求都要带 `X-CodeBuddy-Request: 1`；缺了会被 403。它让跨域请求变成非简单请求，配合 CORS 白名单挡掉未授权来源。
- **凭证只放头或 Cookie**。支持 `Authorization: Bearer <token>`、`X-Access-Token`，以及浏览器登录后的 `Cookie: gateway_session=...`。
- **不要把密码放 URL**。`?password=` 只对 `GET /` 与 `POST /api/v1/auth/login` 有效，其他 `/api/v1/*` 端点会返回 401；URL 会进浏览器历史、访问日志和分享链接。
- **认证默认开启**。关掉认证（`--auth none`）意味着同机任何进程都能通过该服务执行命令、读写文件；只在容器、一次性沙箱或 CI 里考虑。
- **权限模式要按调用方映射**。`default` / `acceptEdits` / `plan` / `auto` / `dontAsk` / `bypassPermissions` 是不同风险档；远程、隧道、局域网或代理转发的调用传 `fullAccess` 会直接 400，只允许本机 Web UI 发起。
- **ACP 的客户端能力也是权限面**。把 `fs` 与 `terminal` 代理给客户端，等于让 Agent 通过客户端碰文件与终端；客户端要按自己的信任边界决定声明哪些能力。
- **一个 API Key 不等于一个租户**。多租户接入必须把调用方身份映射到独立工作区、配额与权限，不能所有租户共用一个高权限 token。

## 会话、并发与幂等

**三个 ID 不要混**：

- `session` 是上下文容器，保存对话与项目记忆。
- `run` 是一次前台执行，适合一次请求一次结果。
- `job` 是后台任务实例，能被列出、回复、停止、重启与恢复。

工程上要补四件事：

1. **提交幂等**。`POST /jobs` 每次都会新建任务；网络超时后盲目重试会产生重复执行。调用方要用自己的请求 ID 做去重，先查再重发。
2. **流断线不等于任务停**。SSE 断开只断订阅，后台任务还在跑；重连后接受 `snapshot` / `added` / `changed` / `removed` / `keepalive` 事件，必要时用 transcript 回放补齐。
3. **共享工作区会互相踩**。并发任务默认可能落在同一 `cwd`；需要并行改代码时用 `bgIsolation=worktree`，否则两段 diff 会互相覆盖。
4. **取消要看到结算**。调 `/stop` 或 `/cancel` 后要等 `settled`，确认副作用已终止；只看到“请求已接受”不算停。

长任务还要用可恢复机制：列出可恢复会话，把历史会话恢复成 job，而不是把原始提示词再发一遍。恢复的是上下文，不是重放副作用。

## 典型接入形态

| 场景 | 怎么接 | 关键点 |
|---|---|---|
| IM / 企业微信机器人 | Webhook 收消息，转成 job；结果回推原会话 | 回复要带回 `chat_id`；审批卡片要能映射到 `/reply` |
| CI / 流水线 | 一次 `-p` 或 `POST /runs`，拿结构化输出 | 退出码与 JSON schema 要明确；失败不能当成功 |
| 上层 Agent 委派 | A2A 或 ACP 把 CodeBuddy 当子执行体 | 子体拥有文件权限，要给独立工作区或只读挂载 |
| 定时巡检 | 调度器按 cron 派 job | 同一仓库的并发要串行化，避免 diff 冲突 |
| 编辑器 | `codebuddy --acp` 接入 Zed 等 ACP 客户端 | 客户端要实现取消、审批与重连 |
| 远程面板 | `/api/v1/acp` over SSE | 先 `connect` 拿 `connectionId` 与 `sessionToken` |

## 人类仍然在哪里

外部驱动不等于人消失。人保留三件事：**定目标、批高风险动作、验收结果**。区别是这三件事从“每一步都插手”变成“在关键节点介入”。

- 定目标：把任务写成可验收的 `prompt`，而不是一句“帮我看看”。
- 批动作：不可逆、爆炸半径大、成本突增的动作转成确认事件。
- 验收：看 diff、测试结果与产物，而不是看 Agent 说自己做完了。

> 判断：一个接入做得对不对，看它能否在无人盯着的时候安全地跑到 `blocked`，再把决定交回人；做不到这一点，外部驱动只是把手工操作换成了更难排查的远程手工操作。

## 常见坑

- 把 `POST /runs` 当同步调用，没订阅流就以为任务完成。
- SSE 断开就当任务失败，重复提交，产生两份 diff。
- 不认识 `blocked`，任务挂在后台等审批，前端显示“超时”。
- 所有租户共用一个 `bypassPermissions` 的 token。
- 并发任务共用 `cwd`，最后合并时互相覆盖。
- 把密码拼进 URL，凭证进了访问日志。
- 关掉认证图省事，同机任意进程都能读文件、跑命令。
- 给 ACP 客户端声明了 `fs` 与 `terminal` 能力，却没有按客户端信任边界做限制。
- 只看 HTTP 200，不看 `state`、`alive`、`settled`。

## 一句话主线

**CodeBuddy 的价值不只是“会写代码”，而是能被 REST、ACP、A2A 与 SDK 从外部驱动的代码执行体：REST 派活、ACP 接客户端、A2A 接其他 Agent、SSE 收事件、审批回填、权限收窄；界面只是客户端，人只在目标、审批与验收处出现。**

## 参考资料

- CodeBuddy Code ACP 协议集成（`--acp`、Zed 配置、工具代理、命令推送与 Agent Teams 扩展）：https://www.codebuddy.ai/docs/cli/acp-protocol
- CodeBuddy Code CLI 参考（2026-10-26，`--a2a` 的 stdio 入口、任务方法与 `--acp` 互斥）：https://www.codebuddy.ai/docs/zh/cli/cli-reference
- CodeBuddy Code 环境变量参考（2026-11-25，出站 A2A 开关与 Agent Card 发现缓存）：https://www.codebuddy.ai/docs/zh/cli/env-vars
- 腾讯云 CloudAgent 课程（A2A 多智能体协作与沙箱编码 Agent）：https://cloud.tencent.com/edu/learning/course-4659-82951
- CodeBuddy Code HTTP API（Beta，REST 与 `/api/v1/acp` 两套接口、端点与认证）：https://www.codebuddy.ai/docs/cli/http-api
- CodeBuddy Agent SDK（TypeScript / Python 的程序化调用与会话）：https://www.codebuddy.ai/docs/cli/sdk
- CodeBuddy OpenAPI 文档（服务地址、API Key 与鉴权头）：https://copilot.tencent.com/apiDocs/index.html
