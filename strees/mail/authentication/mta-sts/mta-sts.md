---
description: "MTA-STS and TLS-RPT: enforcing SMTP TLS with DNS TXT plus HTTPS policy, reporting failures and comparison with DANE"
描述: "MTA-STS 与 TLS-RPT：用 DNS 加 HTTPS 策略强制 SMTP TLS，报告失败并与 DANE 对比"
name: "MTA-STS and TLS-RPT"
名称: "MTA-STS 与 TLS 报告"
---

# MTA-STS 与 TLS 报告

STARTTLS 把明文 SMTP 连接升级为 TLS，但它靠双方临时协商，攻击者可干扰协商使连接退回明文。**MTA-STS（RFC 8461）** 通过 DNS TXT 与 HTTPS 策略文件公告「本域收件服务器必须支持 TLS 且证书有效」，让发送方在无法满足时拒绝投递，从而消除降级攻击。

## 策略构成

- **DNS 触发记录**：`_mta-sts.<domain>` TXT 中的 `v=STSv1; id=<版本标识>`，只负责告知发送方策略存在及版本变化。
- **HTTPS 策略文件**：位于 `https://mta-sts.<domain>/.well-known/mta-sts.txt`，声明 `version`、`mode`（`enforce` / `testing` / `none`）、`mx`（允许收件的 MX 主机名列表）与 `max_age`（缓存秒数）。
- **TLS-RPT（RFC 8460）**：`_smtp._tls.<domain>` TXT 指定报告接收地址，接收方按周期发送 JSON 报告，记录 TLS 握手失败、证书不匹配与策略未生效的情况。

## 部署顺序

先发 `mode=testing` 并配好 TLS-RPT，读报告确认所有合法发信方都能成功建立 TLS；再核对 `mx` 列表与真实 MX 记录完全一致；最后切到 `mode=enforce`。切换 MX 或证书前要先更新策略文件并等待 `max_age` 过期，否则发送方会按旧策略拒投。

## 与 DANE 的对比

**DANE for SMTP（RFC 7672）** 用 DNSSEC 签名的 TLSA 记录把证书直接绑定到邮件主机名，不依赖第三方 CA，但要求收件域部署 DNSSEC。MTA-STS 不需要 DNSSEC，只需可用的 HTTPS 与 DNS TXT，因此落地门槛更低；两者可并行部署。

> 判断：MTA-STS 的价值在「强制」而非「协商」，但策略文件与 MX 不同步会直接造成拒投；先 testing 读 TLS-RPT 再 enforce，比直接强制安全得多。
