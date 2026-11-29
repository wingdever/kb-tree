---
description: "ACP Remote: carrying ACP sessions across a network, via SSH, WebSocket bridges or HTTP/SSE gateways, and the clients that can attach"
描述: "ACP 远程传输：把 ACP 会话跨网络承载，走 SSH、WebSocket 桥或 HTTP/SSE 网关，以及能接上来的客户端"
name: "ACP Remote"
名称: "ACP 远程传输"
---

# ACP 远程传输

ACP 的默认形态是**本地 stdio**：客户端把 Agent 当成子进程拉起，双方逐行读写 JSON-RPC。远程传输要解决的是另一件事——Agent 跑在服务器或另一台机器上，客户端在手机、浏览器或另一台电脑上，怎么把这套会话语义搬过网络。

它不是一套新的协议语义，而是**同一套 ACP 消息换一种承载**。理解这一点，才不会把“远程 ACP”误当成某个厂商的私有功能。

## 标准现状：stdio 是唯一正式传输

ACP 目前正式定义的传输只有 stdio：客户端启动子进程，Agent 从 stdin 读 JSON-RPC、往 stdout 写 JSON-RPC，日志只能走 stderr；stdout 里混进一行非协议文本就会破坏解析。

基于 Streamable HTTP 的远程传输仍在 RFD 阶段，提案是「长连接 GET 流 + POST 发消息，并在同一端点支持 WebSocket 升级」。也就是说：

- **标准层面**：远程 ACP 还没有定稿，各家实现的是 custom transport。
- **实现层面**：SSH 转发、WebSocket 桥、HTTP/SSE 网关都已经在跑，但互通性要逐个验证。

> 判断：看到“支持远程 ACP”，先问它走的是 stdio over SSH、WebSocket，还是自定义 HTTP/SSE；三者对客户端的要求完全不同。

## 三种远程拓扑

| 拓扑 | 怎么工作 | 优点 | 代价 |
|---|---|---|---|
| SSH / stdio 透传 | 客户端通过 SSH 在远端启动 `agent --acp`，stdin/stdout 经 SSH 通道回到本地 | 不引入新协议，复用系统级认证 | 需要 SSH 客户端；移动端体验差；连接断则进程断 |
| WebSocket 桥 | 服务端把 stdio Agent 包成 WebSocket 服务，客户端连 `ws://` 或 `wss://` | 手机/浏览器友好；可重连、可多客户端 | 桥本身要处理鉴权、会话、背压与进程生命周期 |
| HTTP/SSE 网关 | 客户端 POST 发 JSON-RPC，GET 订阅 SSE 事件 | 穿透代理与 CDN 容易；适合服务端集成 | 不是 ACP 标准传输；客户端要专门适配 |

三种拓扑的共同点：**服务端都必须有人扮演“ACP 客户端”的另一半**——启动 Agent、维持会话、把权限请求转发给人、把取消与断线翻译成进程信号。桥不是“转发字节”那么简单，它承担了会话状态。

## 桥到底要做什么

一个可用的远程 ACP 桥，至少要实现七件事：

1. **进程生命周期**：按需启动 Agent，空闲回收，崩溃重启，退出时清理子进程与工作区。
2. **会话绑定**：把 `connectionId` / `sessionToken` 映射到具体的 Agent 会话；一个连接可以有多个会话，一个会话通常只允许一个写入者。
3. **消息多路复用**：同一 WebSocket 上区分不同会话的 JSON-RPC 消息，避免请求 id 串线。
4. **断线重连**：连接断开不等于会话结束；重连后要能恢复会话、补发历史或至少让客户端知道丢了多少。
5. **权限转发**：Agent 的 `session/request_permission` 要送到真正能拍板的人；默认拒绝，不能因为“远程”就自动放行。
6. **宿主能力代理**：文件读写、终端执行由客户端还是服务端提供，要明确；两边都声称支持时，作用域与信任边界要写清。
7. **背压与限流**：工具输出可能很大，SSE/WebSocket 要有缓冲上限；无限堆积会把桥变成内存炸弹。

## 移动端：已经有客户端，但兼容性要挑

ACP 官方客户端清单里已经有一批手机端工具：

| 客户端 | 平台 | 传输 | 适配远程服务器的要点 |
|---|---|---|---|
| **ACP UI** | Android / iOS / Web / 桌面 | WebSocket（`ws://` / `wss://`） | MIT 开源，Android APK 在 Releases；手机端只能走 WebSocket，不能直接 stdio |
| AgentDeck | Android | 二维码配对 + 端到端加密中继 | 连自己电脑上的 `agentdeckd`，适合个人主机 |
| Mobaide | Android / iOS / Web | 配对到自己的电脑 | 面向固定 Agent 列表，接自定义 Agent 要看配置 |
| Runmote | Android 等 | 二维码 / 8 位码配对 | 主打“从手机跑 PC 上的任意 ACP Agent” |
| TermFold | Android | 本机运行 | 在手机内跑 Agent，不是远程连服务器 |

关键限制：**手机端没有 stdio**。所以“服务器上的 CodeBuddy”不能直接把 `--acp` 暴露给手机；必须在服务器上把它包成 WebSocket 或 HTTP/SSE，手机客户端才接得上。

## 一条可落地的链路

以 CodeBuddy 为例，目标是在安卓手机上连服务器上的 CodeBuddy：

1. 服务器安装 CodeBuddy CLI，确认 `codebuddy --acp` 能在本地正常跑。
2. 用通用桥把 stdio 包成 WebSocket，例如 `acpremote`：

   ```bash
   acpremote expose -- codebuddy --acp
   ```

   具体监听地址、端口与 token 按桥的文档配置；不要直接把裸 `ws://` 暴露公网。
3. 手机安装 ACP UI，填 `wss://` 地址，建立会话。
4. 在客户端处理权限卡片；拒绝时要真的把拒绝结果回给 Agent，而不是只关弹窗。
5. 断线后先恢复会话，再决定要不要重发 prompt；不要默认重试，否则可能二次插入。

如果不想引入桥，CodeBuddy 自身也提供 `--serve` 的 Web UI，手机浏览器可直接打开；那条路不是 ACP 客户端，但同样驱动同一个执行体，适合先验证“远程能不能用”。

另一条路是 CodeBuddy 的 `/api/v1/acp`：服务端用 HTTP/SSE 承载 ACP，客户端 POST 发请求、GET 订阅事件。它属于厂商自定义传输，目前标为 Beta；通用手机客户端大多不支持这套 SSE 方言，需要自己写客户端或适配层。

## 安全边界：桥比 Agent 更危险

远程 ACP 把“能改文件、能跑命令”的执行体放到了网络上，桥就是新的信任边界：

- **传输加密**：公网只用 `wss://` 或 HTTPS；`ws://` 只限本机或可信局域网。
- **认证**：桥要有独立 token，不能只靠“端口没人知道”；token 不要拼进 URL。
- **最小暴露**：桥的监听地址默认回环，外面套 Tailscale、Cloudflare Tunnel 或带认证的反向代理。
- **权限不降级**：远程不等于自动批准；高风险动作仍要逐次确认，默认拒绝。
- **工作区隔离**：每个租户/会话独立目录；并发写同一仓库要串行化或用工作树隔离。
- **审计**：记录谁在何时批准了什么动作；只记录聊天文本不够，工具调用与文件变更才是关键。
- **进程权限**：ACP 本身不做沙箱；桥启动的 Agent 继承桥的权限，容器、只读挂载与网络策略要在桥这一层加。

## 常见失败模式

- **stdout 被日志污染**：Agent 或包装脚本往 stdout 打了一行日志，客户端解析直接崩。
- **断线即杀进程**：桥把 WebSocket 断开当成会话结束，长任务被误杀。
- **重连后重复 prompt**：没有幂等键，重试导致同一任务跑两遍。
- **权限请求丢失**：手机锁屏或断线期间 Agent 发起审批，重连后没人知道它在等。
- **NAT/代理空闲超时**：WebSocket 长时间无消息被中间设备切断，需要心跳。
- **多客户端抢同一会话**：两个手机同时写入，消息顺序错乱；要明确单写者或加锁。
- **版本漂移**：桥按旧 ACP 版本实现，Agent 升级后新增事件被丢弃，历史回放缺块。
- **把远程当安全**：以为“只有我的手机能连”就等于安全，忽略了 token 泄露与内网横向移动。

## 选型清单

1. **传输**：客户端支持 stdio、WebSocket 还是 HTTP/SSE？三者不通用。
2. **会话恢复**：断线后能否恢复同一会话，历史是否可回放？
3. **权限**：审批请求能否到达人，拒绝是否真的阻断动作？
4. **多客户端**：是否允许同一会话多端同时写？不允许时如何提示？
5. **部署**：桥能否回环监听、套隧道、加 token、限制工作区？
6. **维护**：桥是否跟随 ACP 版本演进，是否有测试覆盖重连与权限？

## 一句话主线

**ACP 远程传输不是新协议，而是把 stdio 的 ACP 会话搬到网络上：SSH 最省事、WebSocket 最适合手机、HTTP/SSE 最适合服务端；桥承担会话与权限，也因此成为最大的安全边界。**

## 参考资料

- Agent Client Protocol：Transports（stdio 为当前唯一正式传输，远程 Streamable HTTP 在 RFD）：https://agentclientprotocol.com/protocol/v2/transports
- ACP RFD：Streamable HTTP & WebSocket Transport（远程传输提案）：https://agentclientprotocol.com/rfds/streamable-http-websocket-transport
- ACP 客户端清单（含 Android 移动客户端与桥接器）：https://agentclientprotocol.com/get-started/clients
- acpremote：通用 ACP 远程 WebSocket 传输：https://pypi.org/project/acpremote/
- ACP UI：跨平台 ACP 客户端（Android APK、WebSocket 远程）：https://github.com/formulahendry/acp-ui
- CodeBuddy Code HTTP API（`/api/v1/acp` 的 JSON-RPC over SSE，Beta）：https://www.codebuddy.ai/docs/cli/http-api
