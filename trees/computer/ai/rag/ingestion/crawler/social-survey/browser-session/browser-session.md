---
description: "Authorized real-browser sessions via CDP: targets, navigation, evaluation, cookies and failure modes"
描述: "通过 CDP 使用经授权的真实浏览器会话：目标页、导航、执行、Cookie 与失败模式"
name: "Controlled Browser Session"
名称: "受控浏览器会话"
---

# 受控浏览器会话

受控浏览器会话，是用调试协议控制一个**已经由账号所有者登录、并明确授权用于采集**的真实浏览器。它解决的是登录态、JavaScript 渲染和同源请求三类问题；它不是通用爬虫，也不是绕过访问控制的工具。

## 适用边界

以下情况才值得使用真实浏览器会话：

- 页面内容依赖登录态，普通 HTTP 请求只能拿到登录页或空壳。
- 正文由 JavaScript 在客户端渲染，静态 HTML 中没有目标字段。
- 需要从页面内发起同源请求，才能拿到与当前会话绑定的数据。
- 页面有复杂的交互（展开、滚动、切页），且公开接口不可用。

如果目标内容在公开 API、RSS 或静态 HTML 中已经完整存在，优先走那些通道。真实浏览器会话的成本更高：启动慢、资源重、页面改版就失效，还会把登录态暴露给脚本。

## CDP 对象模型

Chrome DevTools Protocol 把浏览器拆成几层对象：

| 层 | 作用 | 常见操作 |
|---|---|---|
| **Browser / Target** | 浏览器进程与标签页 | 列出目标、创建标签页、关闭标签页 |
| **Page** | 某个标签页的导航与生命周期 | 导航、等待加载、生成 PDF |
| **Runtime** | 页面内的 JavaScript 执行环境 | 执行表达式、读取 DOM、返回结果 |
| **Network** | 请求、响应与 cookie | 读取完整 cookie、观察请求、拦截响应 |
| **DOM / Input** | DOM 查询与交互 | 查询节点、点击、输入、滚动 |

采集时先列出目标页，确认目标 URL 和类型，再创建或复用标签页。不要假设“最后一个标签页”就是目标页；多窗口环境下这会抓错页面。

## 基本操作

- **列目标**：获取所有 page 类型目标，按 URL、标题和 targetId 定位。
- **创建标签页**：直接创建并导航到目标 URL；不要先开空白页再执行脚本，空白页常被安全策略拦截。
- **导航**：在指定 target 上调用 Page.navigate，并等待 `document.readyState` 或目标选择器出现。
- **执行**：用 Runtime.evaluate 执行同步表达式，返回 `returnByValue` 的结果；复杂逻辑先拼成同步函数。
- **读 cookie**：用 Network.getAllCookies 读取完整 cookie；`document.cookie` 看不到 HttpOnly。
- **生成 PDF**：需要归档时用 Page.printToPDF 输出，保留页面版式。

采集脚本应把 targetId、页面 URL 和关键字段一起记录；只记录“抓取成功”无法复现。

## 异步与等待

Runtime.evaluate 对 Promise/async 支持有限，直接执行 `fetch(...).then(...)` 或 `async () => {}` 往往返回空对象。稳妥做法是**两步法**：

1. 第一步在页面内发起同步 XHR，把响应写进一个全局变量；设置超时与错误回调。
2. 第二步轮询读取该变量，直到有值或超时。

等待页面时，优先等“目标元素出现”或“网络空闲”，而不是固定睡固定秒数。固定 sleep 在慢网络下会抓空，在快网络下会浪费时间。

## 会话隔离与安全

- 使用独立的浏览器配置或专用标签页组，不与日常浏览、管理后台混用。
- 不触碰用户正在使用的管理页面、支付页面和含敏感信息的标签页。
- 每个信源一个标签页，提取完即关闭；减少状态串扰与内存占用。
- cookie、localStorage 和会话令牌按凭证处理：不打印、不写日志、不进 Git。
- 采集账号使用最小权限；不共享账号，不把会话导出给第三方。
- 遇到验证码、登录失效或异常风控，停止脚本，交由账号所有者手动处理；重试要带限速，不能并发压过平台限制。

## 失败模式

| 现象 | 常见原因 | 处理 |
|---|---|---|
| 空白页上执行被拦截 | 先开了 about:blank | 直接创建目标 URL 的标签页 |
| 执行返回空对象 | 用了 Promise/async | 改成同步 XHR + 轮询两步法 |
| 页面已跳走或 target 失效 | 标签页被关闭、SPA 路由变化 | 重新列目标，确认 URL 后再操作 |
| 连续导航后返回空数据 | 复用同一 WebSocket 连接 | 每次导航使用独立连接或重建会话 |
| 页面突然回到登录页 | SPA 闲置超时、会话过期 | 重新授权；看到数据立即提取 |
| 读不到认证 cookie | 用了 document.cookie | 改用 Network.getAllCookies |
| 内容一直不出现 | 只等了固定时间 | 等选择器、等网络空闲、设超时回退 |

## 一句话主线

受控浏览器会话只在“登录态、JavaScript 或同源请求”确实必要时使用：用 CDP 管理目标页与执行环境，用两步法处理异步，用完整 cookie 读取会话，用隔离、最小权限和停止规则守住边界。

## 参考资料

- Chrome DevTools Protocol 官方文档：https://chromedevtools.github.io/devtools-protocol/
- Chrome 远程调试官方文档：https://developer.chrome.com/docs/devtools/remote-debugging/
- 本项目采集记录《scrawler 技能包》（2026-07，内部资料）
