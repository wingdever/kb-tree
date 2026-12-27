---
description: "Outlook.com: Microsoft account integration, OAuth2-only IMAP/POP, storage and custom-domain limits"
描述: "Outlook.com：微软账号整合、强制 OAuth2 的 IMAP/POP、存储与自定义域名限制"
name: "Outlook.com"
名称: "Outlook.com 邮箱"
---

# Outlook.com 邮箱

Outlook.com 是微软面向个人的免费邮箱，与 Windows、Office 和 Microsoft 账户体系绑定；对个人用户最需要注意的两点是第三方客户端强制 OAuth2，以及个人版已不支持新增自定义域名。

> 政策与额度核对截至 2026-12-27，以微软官方帮助为准。

## 协议与接入

支持 IMAP（993）与 POP3（995），需在设置中启用，并强制 Modern Auth / OAuth2，不再支持旧版 Basic Auth 密码登录。不支持 JMAP。

## 域名与认证

个人 Outlook.com 已停止新增自定义域名，仅历史遗留域在订阅期内保留；需要自有域名须使用 Microsoft 365 商业方案。作为收件方按 SPF、DKIM、DMARC 标准校验入站邮件。

## 容量与计费

免费邮箱存储 15 GB，与 Microsoft 云存储分开计算；另有 5 GB OneDrive 云存储。已删除邮件在「已删除邮件」文件夹内仍计入邮箱配额，30 天后自动清理；垃圾邮件 10 天后自动删除。Microsoft 365 订阅者邮箱上限 100 GB。单封邮件含附件上限 20 MB。

## 隐私与安全

免费版收件箱有广告，订阅 Microsoft 365 可去广告；无面向个人的端到端加密，S/MIME 属企业或付费能力。支持双因素认证与应用密码。

## 投递与风控

依托微软的反垃圾与恶意链接检测，异常登录与新设备会触发账户验证；发信频率过高或群发行为可能被限流。

## 地域可达性与实名

服务覆盖全球，注册需手机或备用邮箱等验证方式。在中国大陆的收发可达性随网络环境波动，需要自行验证；对外提供重要账号恢复地址时，建议保留另一家可独立登录的邮箱。

## 客户端与生态

Web、Windows 内置 Outlook、macOS/iOS/Android 客户端覆盖完整，可聚合 Gmail、Yahoo、iCloud 等其他邮箱，Copilot 功能需订阅；与 Office 文档和日历协作顺畅。

> 判断：已深度使用微软生态、且不需要自有域名时，Outlook.com 整合度最高；要自定义域名或去广告，就得配合 Microsoft 365 订阅。
