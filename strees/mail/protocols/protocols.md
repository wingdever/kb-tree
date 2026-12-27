---
description: "Email protocol stack: SMTP submission and relay, IMAP, POP3, JMAP, MIME and message format"
描述: "电子邮件协议栈：SMTP 提交与中继、IMAP、POP3、JMAP、MIME 与消息格式"
name: "Email Protocols"
名称: "电子邮件协议栈"
---

# 电子邮件协议栈

电子邮件把「发送」「中继」「取回」拆成不同协议，消息格式另由一套规范定义。发信与收信走不同通道，端口与认证方式也不同，把「SMTP 服务器」当成全部配置往往会漏掉取回与安全设置。

## 传输与提交

- **SMTP（RFC 5321）**：负责中继与投递，经典端口 25 用于服务器间传输；增量修订 `rfc5321bis` 已进入 RFC Editor 队列，尚未发布新编号。
- **邮件提交（MSA，RFC 6409）**：用户代理向发送服务器提交新邮件，常用 587 端口配 SMTP AUTH（RFC 4954）；465 端口用于隐式 TLS 提交（RFC 8314）。
- **STARTTLS（RFC 3207）**：把明文连接升级为 TLS，可协商；升不成功时是否继续取决于客户端策略。

## 取回与同步

| 协议 | 现行规范 | 工作模型 | 常用端口 |
|---|---|---|---|
| IMAP4rev2 | RFC 9051（取代 RFC 3501） | 服务器端邮箱与多设备同步，可按 UID 与标志位操作 | 993（隐式 TLS） |
| POP3 | RFC 1939（STD 53） | 下载到本地后通常删除，服务端状态少 | 995（隐式 TLS），110 明文 |
| JMAP | RFC 8620 / RFC 8621 | 基于 JSON/HTTP 的邮件访问与同步，减少 IMAP 的有状态会话复杂度 | HTTPS |

RFC 8314 建议弃用明文 POP3/IMAP 访问；部署中大量客户端仍以 IMAP4rev1 兼容模式连接。

## 消息格式

**IMF（RFC 5322）** 定义信头与正文结构，**MIME（RFC 2045–2049）** 定义多部分正文、附件编码与字符集。信头里 `From:`、`To:`、`Subject:` 由发件方填写，与 SMTP 信封地址独立；`Message-ID` 是排查投递链路时唯一稳定的消息标识。

> 判断：发信故障先查 587/25 与 SMTP AUTH，收信故障先查 IMAP/JMAP 与本地缓存；协议层面的「连得上」和「邮件能进收件箱」是两件事。
