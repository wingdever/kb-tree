---
description: "Fastmail: paid-only personal email, JMAP and IMAP support, custom domains and ad-free operation"
描述: "Fastmail：纯付费个人邮箱、JMAP 与 IMAP 支持、自定义域名与无广告运营"
name: "Fastmail"
名称: "Fastmail 邮箱"
---

# Fastmail 邮箱

Fastmail 是坚持订阅制、无广告的个人邮箱服务商，以标准协议支持（含 JMAP）和自定义域名见长；没有免费版，只有 30 天试用，适合愿意为可控与干净体验付费的用户。

> 政策与额度核对截至 2026-12-27，以 Fastmail 官方帮助与定价页为准。

## 协议与接入

完整支持 IMAP（993）、POP3（995）与 SMTP（465/587），并且是 JMAP 标准的主要推动者，自有 Web 与 App 即基于 JMAP 构建。启用双因素认证的账户在第三方客户端须使用 App 密码。

## 域名与认证

所有付费套餐均支持自定义域名，设置向导生成 SPF、DMARC 与三条 DKIM CNAME 记录，MX 可托管在 Fastmail 或指向外部；支持 catch-all 与子域路由，适合长期经营自己的邮箱地址。

## 容量与计费

2020 年起取消免费版，仅提供 30 天试用；个人 Individual 套餐约 60 GB（邮件与文件分计），另有更高档位与商业方案。整封邮件上限 70 MB，计入编码后附件通常不超过 50 MB，无超大附件中转站机制。

## 隐私与安全

无广告、不依赖邮件内容变现，标配反垃圾扫描但无原生端到端加密，需要时可在第三方客户端使用 PGP 或 S/MIME。双因素认证默认开启，启用时需绑定恢复手机号；另提供 Masked Email 地址伪装服务。

## 投递与风控

依托自有发信基础设施与完整 DNS 认证向导，自定义域发信的 SPF、DKIM、DMARC 配置清晰；异常登录与自动化行为受风控与速率限制。

## 地域可达性与实名

面向全球付费用户，注册需支付方式，双因素认证需恢复手机号。在中国大陆的收发可达性与支付、订阅续费一样受网络环境影响，属需自行验证的判断。

## 客户端与生态

Web、Windows、macOS、Linux、iOS、Android 全平台覆盖，提供 Contacts 与 Calendar，并与 1Password、Dropbox 等服务集成；跨平台标准协议接入一致性好。

> 判断：若打算长期用自有域名、跨平台客户端与无广告邮箱，Fastmail 的协议与域名能力值得付费；需要免费额度或原生端到端加密时，它并不合适。
