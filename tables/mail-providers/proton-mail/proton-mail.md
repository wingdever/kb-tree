---
description: "Proton Mail: default end-to-end encryption, zero-access storage, Bridge requirement and paid custom domains"
描述: "Proton Mail：默认端到端加密、零访问存储、Bridge 接入与付费自定义域名"
name: "Proton Mail"
名称: "Proton Mail 邮箱"
---

# Proton Mail 邮箱

Proton Mail 是主打隐私的瑞士邮箱服务，默认端到端加密与零访问加密是其核心差异；代价是免费版功能受限，标准 IMAP/SMTP 接入与自定义域名都需付费。

> 政策与额度核对截至 2026-12-27，以 Proton 官方套餐页与帮助文档为准。

## 协议与接入

免费版仅支持 Web 与移动端官方应用；标准 IMAP/SMTP 须通过 **Proton Mail Bridge** 桌面程序（macOS、Windows、Linux），且 Bridge 仅限付费套餐。官方不提供 POP3，也不支持 JMAP。

## 域名与认证

免费版不支持自定义域名；Mail Plus 支持 1 个域，Unlimited 支持 3 个域。支持 SPF、DKIM（含自动密钥轮换）与 DMARC，并提供 WKD 自动获取外部 PGP 公钥。

## 容量与计费

免费版初始 500 MB，完成入门清单可升至 1 GB，每日发信 150 封、附件上限 25 MB；Mail Plus 与 Unlimited 分别提供 15 GB 与 500 GB，并放开自定义域、别名与无限消息数。无广告，靠订阅收入维持。

## 隐私与安全

Proton 与 Proton 之间默认端到端加密，服务器以密文保存（零访问加密）；发给非 Proton 收件人可用「密码保护邮件」实现端到端加密。未加密的外部邮件在服务器内存中做垃圾与病毒扫描后加密落盘，此后服务商无法再扫描正文。所有套餐支持认证器双因素认证，官方称注册无需可识别身份信息。

## 投递与风控

免费版每日发信量与文件夹、标签、筛选器数量受限；向外部地址群发或触发反垃圾策略会受限制。端到端加密意味着服务商无法扫描加密正文，反垃圾主要依赖发信信誉与元数据。

## 地域可达性与实名

面向全球服务，官方称注册不要求实名或可识别身份信息。在中国大陆的直连可达性随网络环境波动，属需自行验证的判断；付费与 Bridge 下载同样要考虑网络条件。

## 客户端与生态

Web、iOS、Android 官方应用覆盖全套餐，桌面应用与 Bridge 属付费能力；与 Proton Calendar、Drive、VPN、Pass 组成加密套件，日历与云端硬盘同样支持端到端加密，但办公协同生态弱于大型厂商。

> 判断：确实需要服务商无法读取正文时，Proton 的加密模型最彻底；若只为免费大容量或常用第三方客户端收发，付费墙与 Bridge 反而增加成本。
