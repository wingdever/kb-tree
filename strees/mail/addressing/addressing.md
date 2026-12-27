---
description: "Email addressing and routing: envelope versus header, DNS MX and PTR, aliases, forwarding and relay chains"
描述: "电子邮件寻址与路由：信封与信头、DNS MX 与 PTR、别名、转发与中继链"
name: "Email Addressing and Routing"
名称: "邮件寻址与路由"
---

# 邮件寻址与路由

邮件地址写作 `local-part@domain`，但真正决定投递去向的是域名在 DNS 中的记录，而不是地址字符串本身。理解「信封地址」与「信头地址」的分离，是看懂路由、退信与伪造的基础。

## 信封与信头

SMTP 会话里的 `MAIL FROM` 与 `RCPT TO` 构成信封，决定回退路径和实际收件人；信头里的 `From:` 与 `To:` 供用户阅读。DNS 认证检查的是信封或签名域，并与信头 `From:` 比对是否对齐。钓鱼邮件可以让信头显示任意品牌，却用另一个域发信，DMARC 正是为堵住这个错位而存在。

## DNS 记录与投递方向

- **MX**：声明接收该域名邮件的服务器及优先级；没有 MX 时按 RFC 5321 回退到 A/AAAA 记录。
- **PTR**：把发送服务器 IP 反解到域名，收件方用于核对发信主机是否合法，Gmail 与 Yahoo 的批量发信要求均包含有效反向 DNS。
- **A/AAAA**：MX 主机名与 PTR 域名最终都要能解析到真实 IP。
- **TXT**：承载 SPF、DMARC 与 MTA-STS 等策略，属于认证与传输安全范畴。

## 别名、转发与展开

邮箱别名把多个地址指向同一投递目标；转发把邮件再提交给另一个域，会让原始认证与 `RCPT TO` 发生变化，是排查投递失败的高频变量。加号寻址、catch-all 与子域分流的规则由收件方自定，发件方不能假设这些地址一定存在。

每跳中继都会在信头追加一条 `Received` 记录（从下往上读，最下方是发件方），配合 `Message-ID` 可还原实际路径与耗时；但这些记录本身可被伪造，只有与认证结果头交叉核对才有判断价值。

> 判断：邮件投递异常先按「DNS 解析 → MX 命中 → 中继逐跳 → 最终投递」顺序取证，不要在还没看清退信码时改动邮箱规则。
