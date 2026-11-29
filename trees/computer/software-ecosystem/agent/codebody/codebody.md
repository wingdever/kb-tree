---
description: "CodeBody: Tencent's code agent as an API-callable execution body, not a hand-operated IDE"
描述: "CodeBody（腾讯代码智能体）：以 API 为主要外部接口、可被程序唤起的代码执行体"
name: "CodeBody"
名称: "CodeBody（腾讯代码智能体）"
---

# CodeBody

CodeBody 是腾讯的代码智能体，公开材料中与早期名称 CodeBuddy 并存，覆盖 CLI、IDE 与云端三种形态。把它叫“体”，是为了区分**执行体**与**界面**：模型、工具循环、工作区、沙箱与会话共同构成一具能持续干活的代码执行体；终端、网页和编辑器只是接在它身上的脸。

这个区分决定了接入方式：**CodeBody 的第一外部接口是 API，而不是让人坐在编辑器前一步步点。** 人可以发起目标、处理审批、验收结果，但“读仓库、改文件、跑测试、提 PR”这一串动作由程序驱动，能被定时器、CI、IM 机器人或另一个 Agent 唤起。

## 为什么需要“体”这个概念

一个能改代码的 Agent 不只是模型加提示词，它至少要凑齐四件东西：

| 组成 | 作用 | 缺了会怎样 |
|---|---|---|
| 模型与工具循环 | 决定下一步做什么、调哪个工具 | 只会聊天，不会落地 |
| 工作区 | 读写仓库、保留 diff 与产物 | 每次从零开始，无法交付补丁 |
| 沙箱与权限 | 限制命令、文件与网络可达范围 | 一次误操作影响整台机器 |
| 会话与任务记录 | 保存上下文、审批与执行轨迹 | 中断后无法恢复，也无法审计 |

“体”强调的是这四件东西绑在一起、长期存在并可被外部寻址。界面可以换：终端 TUI、Web UI、IDE 面板、IM 渠道都能接；换界面不改变执行体本身。反过来，只做了一个聊天框而没有工作区与任务生命周期的产品，不构成独立的代码执行体。

## 外部通信：第一接口是 API

CodeBody 公开了两套接口，面向的是“另一个程序”，不是“另一只手”：

| 接口层 | 路由 | 形态 | 适合什么 |
|---|---|---|---|
| REST API | `/api/v1/*` | 无状态请求 / 响应 | Webhook、管理操作、CI、简单查询 |
| ACP | `/api/v1/acp` | 有状态流式协议，JSON-RPC over SSE | 构建完整 Agent 客户端、编辑器集成 |

启动服务：

```bash
codebuddy --serve --port 8080 --session-id my-session
```

服务起来后，交互式文档在 `http://127.0.0.1:8080/api/docs`，OpenAPI 规范在 `/api/openapi.json`。反向代理挂子路径时加 `--base-path`，对外地址变成 `/<prefix>/api/v1/...`，进程内路由仍是 `/api/v1/...`。

核心端点按“四件事”组织：

| 动作 | 端点 | 说明 |
|---|---|---|
| 提交一次执行 | `POST /api/v1/runs` | 异步，返回 `runId` |
| 查执行状态 | `GET /api/v1/runs/:runId` | 轮询用；也可直接订阅流 |
| 收执行结果 | `GET /api/v1/runs/:runId/stream` | SSE 流式返回 |
| 取消执行 | `POST /api/v1/runs/:runId/cancel` | 终止副作用，不只是断订阅 |
| 派发后台任务 | `POST /api/v1/jobs` | 请求体含 `prompt`、`cwd`、`model`、`permissionMode`、`agent` 等 |
| 查任务详情 | `GET /api/v1/jobs/:id` | `id` 可用稳定 ID、短 ID 或 sessionId |
| 订阅任务流 | `GET /api/v1/jobs/:id/stream` | SSE 回放并跟踪 transcript |
| 回复等待中的任务 | `POST /api/v1/jobs/:id/reply` | 任务阻塞在人审批时使用 |
| 停止任务 | `POST /api/v1/jobs/:id/stop` | 与取消同属控制面 |
| 取产物 | `/api/v1/files/*`、`/api/v1/fs/*` | 下载、上传、列目录、搜索 |

最容易被忽略的是**提交是异步的**：`POST /runs` 或 `POST /jobs` 只给你一个 ID，执行在后台继续。调用方要么轮询，要么订阅 SSE；把这两个端点当同步函数用，会得到“接口返回了但代码没改”的假象。

## 一次调用的完整链路

1. **起服务并认证**。服务默认要求认证；请求还要带自定义头 `X-CodeBuddy-Request: 1`，用于强制跨域预检。
2. **提交任务**。向 `/api/v1/jobs` 发 `prompt` 与 `cwd`，按需带 `model`、`agent`、`permissionMode`；需要隔离时带 `bgIsolation=worktree`。
3. **拿任务 ID**。响应里记录 `id`，不要只记 `sessionId`：一个会话可以承载多次执行。
4. **订阅流**。打开 `/api/v1/jobs/:id/stream`，消费转写事件；断线重连后先接受快照，再补增量。
5. **处理阻塞**。任务进入 `blocked` 时，把审批请求翻译成你产品里的确认卡片；用户同意后调 `/reply`，拒绝则调 `/stop`。
6. **收尾**。收到 `done` 后通过文件接口取 diff 与产物；`failed` 要保留错误与最后一条工具输出。
7. **清理**。不再需要的任务记录可删除；长期任务用可恢复列表续跑，而不是重新提交一遍。

## 状态机：blocked 才是关键

后台任务的生命周期有两个维度，不能混成一个：

- `state`：`working` / `blocked` / `done` / `failed` / `stopped`，表示任务走到了哪一步。
- `status`：`busy` / `waiting` / `idle` / `stopped`，表示进程当下忙不忙。

`alive` 与 `settled` 是独立字段：进程还活着，不代表任务没结束；任务已结算，也不代表进程已退出。接入方判断“能不能继续”要同时看这两个，而不是只看 HTTP 200。

**`blocked` 是 API 集成里最重要的状态。** 没有界面时，Agent 一样会停在“需要人确认”的节点上；如果客户端不订阅流、不识别 `blocked`、不调 `/reply`，任务会在后台一直挂着，看起来像超时，实际是在等人。把人的确认变成一条 API 事件，才是“无人值守但不失控”的关键。

## 三种外部驱动

| 驱动方式 | 入口 | 适合 | 代价 |
|---|---|---|---|
| REST + SSE | `--serve` 的 `/api/v1/*` | 服务端集成、IM、CI、定时任务 | 要自己管任务 ID、流重连与审批回填 |
| Agent SDK | TypeScript / Python 的 `query()` 与会话对象 | 在自己的应用里嵌入 Agent | SDK 默认不加载文件配置，行为要显式指定 |
| ACP | `/api/v1/acp`，JSON-RPC over SSE | 做完整客户端、接编辑器 | 协议状态多，客户端要实现会话与通知 |
| 无头单次 | `-p` 或 headless 输出模式 | 一次性脚本、流水线 | 无中途进度、无法 steer，只能整体验收 |

三种方式不是替代关系：REST 负责“把活派出去”，SDK 负责“在自己的进程里编排”，ACP 负责“做一个像样的客户端”。同一个执行体可以同时被它们驱动。

## 为什么 API 优于人手操作

| 维度 | 人手操作 | API 驱动 |
|---|---|---|
| 触发 | 人打开界面、输入、点发送 | 定时器、Webhook、CI、另一个 Agent 触发 |
| 并发 | 一个人一次盯一个会话 | 多个 job 并行，按资源与配额调度 |
| 上下文 | 留在人的脑子里与聊天记录里 | `prompt`、`cwd`、`permissionMode` 可版本化 |
| 审计 | 截图与回忆 | 请求、事件流、工具调用、产物都可留痕 |
| 复现 | 难以复刻同一串点击 | 同一请求体可重放，差异可对比 |
| 延迟 | 等人上线 | 7×24 可派发，分钟级启动 |
| 安全边界 | 靠人自觉 | 认证、权限模式、隔离与配额可强制执行 |

> 判断：API 的优势不在“更快”，而在**可编排与可审计**。人手操作适合探索和验收，重复执行与批量派发应该交给 API。

代价也要说清：API 把“一次误操作”放大成“一批误操作”。没有幂等、配额、权限分级和停止开关时，自动化只会更快地制造事故。

## 认证与权限：API 越大，门越要窄

- **自定义请求头**。除豁免路径外，所有 API 请求都要带 `X-CodeBuddy-Request: 1`；缺了会被 403。它的作用是让跨域请求变成非简单请求，配合 CORS 白名单挡掉未授权来源。
- **凭证只放头或 Cookie**。支持 `Authorization: Bearer <token>`、`X-Access-Token`，以及浏览器登录后的 `Cookie: gateway_session=...`。
- **不要把密码放 URL**。`?password=` 只对 `GET /` 与 `POST /api/v1/auth/login` 有效，其他 `/api/v1/*` 端点会返回 401；URL 会进浏览器历史、访问日志和分享链接。
- **认证默认开启**。关掉认证（`--auth none`）意味着同机任何进程都能通过该服务执行命令、读写文件；只在容器、一次性沙箱或 CI 里考虑。
- **权限模式要按调用方映射**。`default` / `acceptEdits` / `plan` / `auto` / `dontAsk` / `bypassPermissions` 是不同风险档；远程、隧道、局域网或代理转发的调用传 `fullAccess` 会直接 400，只允许本机 Web UI 发起。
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
| 上层 Agent 委派 | A2A 或 ACP 把 CodeBody 当子执行体 | 子体拥有文件权限，要给独立工作区或只读挂载 |
| 定时巡检 | 调度器按 cron 派 job | 同一仓库的并发要串行化，避免 diff 冲突 |
| 编辑器 | ACP 连接，把会话与工具调用映射到面板 | 客户端要实现取消、审批与重连 |

## 人类仍然在哪里

API 优先不等于人消失。人保留三件事：**定目标、批高风险动作、验收结果**。区别是这三件事从“每一步都插手”变成“在关键节点介入”。

- 定目标：把任务写成可验收的 `prompt`，而不是一句“帮我看看”。
- 批动作：不可逆、爆炸半径大、成本突增的动作转成确认事件。
- 验收：看 diff、测试结果与产物，而不是看 Agent 说自己做完了。

> 判断：一个接入做得对不对，看它能否在无人盯着的时候安全地跑到 `blocked`，再把决定交回人；做不到这一点，API 只是把手工操作换成了更难排查的远程手工操作。

## 常见坑

- 把 `POST /runs` 当同步调用，没订阅流就以为任务完成。
- SSE 断开就当任务失败，重复提交，产生两份 diff。
- 不认识 `blocked`，任务挂在后台等审批，前端显示“超时”。
- 所有租户共用一个 `bypassPermissions` 的 token。
- 并发任务共用 `cwd`，最后合并时互相覆盖。
- 把密码拼进 URL，凭证进了访问日志。
- 关掉认证图省事，同机任意进程都能读文件、跑命令。
- 只看 HTTP 200，不看 `state`、`alive`、`settled`。

## 一句话主线

**CodeBody 的价值在于把代码 Agent 做成一具可被 API 寻址的执行体：REST 派活、SSE 收事件、审批回填、权限收窄；界面只是客户端，人只在目标、审批与验收处出现。**

## 参考资料

- CodeBuddy Code HTTP API（Beta，REST 与 ACP 两套接口、端点与认证）：https://www.codebuddy.ai/docs/cli/http-api
- CodeBuddy Agent SDK（TypeScript / Python 的程序化调用与会话）：https://www.codebuddy.ai/docs/cli/sdk
- CodeBuddy OpenAPI 文档（服务地址、API Key 与鉴权头）：https://copilot.tencent.com/apiDocs/index.html
- 凤凰网《2026 新基建智算峰会》相关报道（CodeBody 代码智能体名称与三形态，2026-07-28）：http://ishare.ifeng.com/c/s/v002F-_Gxqrvf1TJUwEODBSqiiJXI6oR--efNq4jzqVDePsxY__
