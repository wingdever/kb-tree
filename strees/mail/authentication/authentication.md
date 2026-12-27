---
description: "Email authentication: SPF, DKIM, DMARC, alignment, ARC and major provider bulk-sender requirements"
描述: "电子邮件认证：SPF、DKIM、DMARC、对齐关系、ARC 与主流邮箱批量发信要求"
name: "Email Authentication"
名称: "电子邮件发信认证"
---

# 电子邮件发信认证

SMTP 允许任意主机冒用域名发信，认证机制是在 DNS 上补出的三层约束：**SPF 授权谁能发、DKIM 证明内容没被改、DMARC 把两者与用户看到的 From 域绑定并声明失败处置**。三者解决的是不同问题，缺一层就仍有冒名空间。

## 三项基础机制

| 机制 | 现行规范 | 检查对象 | 回答的问题 |
|---|---|---|---|
| SPF | RFC 7208 | 信封 `MAIL FROM` / HELO 的授权主机 | 这台服务器有没有资格用这个域发信 |
| DKIM | RFC 6376（STD 76） | 签名域与消息正文/指定信头的数字签名 | 邮件发出后有没有被篡改，签名域是谁 |
| DMARC | RFC 9989 / 9990 / 9991（2026-05） | From 域与 SPF/DKIM 的对齐关系 | 认证失败时收件方该怎么处理，报告发到哪里 |

DMARC 现行规范为 2026 年 5 月发布的 RFC 9989 / 9990 / 9991，策略分 `p=none`、`quarantine` 与 `reject`，对齐判定与报告细则按具体机制展开。

## 对齐与转发

DMARC 要求 SPF 或 DKIM 至少一项通过且与 From 域对齐。邮件列表和自动转发常改变信封或正文，导致 SPF、DKIM 失效，进而破坏对齐；ARC（RFC 8617）试图记录经过的转发链以保留原始认证结果，但截至 2026 年末仍为实验性规范，并有转为 Historic 的提案在推进。BIMI 品牌徽标尚无 RFC，各方依厂商实现（如 Gmail 要求 VMC 或 CMC 证书）。

## 主流邮箱的批量发信要求

自 2024-02 起，Gmail 对每日向个人 Gmail 账号发送 5,000 封以上的发件人要求 SPF 与 DKIM 均通过、DMARC 至少 `p=none` 且对齐、有效 PTR 与 TLS、投诉率低于 0.3%，营销邮件支持一键退订（RFC 8058）；Yahoo 不公布数量门槛，同样要求 SPF 与 DKIM、DMARC 至少 `p=none` 且对齐、有效反向 DNS 与低于 0.3% 的投诉率，退订请求须在两天内处理。

> 判断：自用域名只要配齐 SPF、DKIM 与 `p=none` 的 DMARC 并读聚合报告，就能挡住大多数冒名；要稳定群发，先满足对齐、退订与投诉率三条硬门槛，再谈内容优化。
