---
description: "DMARC: standard-track RFC 9989/9990/9991, From-domain alignment, policies and reporting"
描述: "DMARC 现行规范、From 域对齐、策略与报告机制"
name: "DMARC"
名称: "DMARC 域名邮件认证"
---

# DMARC 域名邮件认证

DMARC（Domain-based Message Authentication, Reporting, and Conformance）把 SPF 与 DKIM 的结果**绑定到用户看到的 `From:` 域名**，并让域主声明认证失败时的处置方式与报告接收地址。它解决的是「发件人显示成谁」与「实际被授权的是谁」之间的错位，是反钓鱼的核心机制。

## 现行规范

2026 年 5 月发布的 **RFC 9989（核心）**、**RFC 9990（聚合报告）**、**RFC 9991（失败报告）** 已取代 RFC 7489 与 RFC 9091，进入 Standards Track。主要变化包括：用 DNS Tree Walk 取代公共后缀列表；新增 `np=`、`psd=`、`t=` 字段；弃用 `pct=`、`rf=`、`ri=`；SPF 检查只看 `MAIL FROM`，不再回退到 HELO。

## 对齐与策略

DMARC 要求 SPF 或 DKIM 至少一项通过且与 From 域**对齐**。严格对齐要求域名完全一致；宽松对齐允许同属同一注册域。策略通过 `_dmarc.<domain>` TXT 发布：

| 策略 | 收件方行为 |
|---|---|
| `p=none` | 只按 `rua` 发聚合报告，不干预投递 |
| `p=quarantine` | 认证失败的邮件进垃圾箱等隔离区 |
| `p=reject` | 直接拒收 |

聚合报告按天汇总「哪些源 IP 以本域名义发信、通过了哪些检查」，失败报告针对单封未通过认证的邮件；报告接收地址由 `rua` / `raf` 指定。

## 落地顺序与常见坑

从 `p=none` 起步读聚合报告，列出全部合法发信来源（办公邮件、工单系统、营销平台、第三方 SaaS），逐一补齐 SPF 授权或 DKIM 签名后再逐步收紧策略。常见坑是：只改了主域却漏掉子域；第三方发信服务未纳入 SPF；邮件列表与自动转发改写信封或正文导致 SPF、DKIM 失效。ARC（RFC 8617）可记录转发链以保留原始认证结果，但截至 2026 年末仍为实验性规范。

> 判断：DMARC 只验证「域名是否被授权使用」，不判断正文是不是垃圾邮件；`p=reject` 之前必须把合法发信源全部对齐，否则会直接丢掉业务邮件。
