---
description: "iCloud Mail: Apple ecosystem integration, IMAP only, Mail Drop, iCloud+ custom domain and privacy stance"
描述: "iCloud 邮件：苹果生态整合、仅 IMAP、邮包、iCloud+ 自定义域名与隐私口径"
name: "iCloud Mail"
名称: "iCloud 邮件"
---

# iCloud 邮件

iCloud 邮件是 Apple 账户附带的个人邮箱，特点是与 Apple 设备深度整合、无广告；限制是仅支持 IMAP、免费空间与 iCloud 其他数据共用，自定义域名需要 iCloud+ 订阅。

> 政策与额度核对截至 2026-12-27，以 Apple 官方支持文档为准。

## 协议与接入

仅支持 IMAP（imap.mail.me.com:993）与 SMTP（smtp.mail.me.com:587），官方明确不支持 POP3，也不支持 JMAP。第三方客户端须为 iCloud 邮件生成 App 专用密码，登录用户名在部分客户端需填 Apple 账户名而非完整邮箱地址。

## 域名与认证

自定义域名需订阅 iCloud+，配置涉及 MX、SPF（`include:icloud.com`）、DKIM 的 CNAME 记录与个人 TXT。Apple 对自有域发布 SPF、为出站邮件做 DKIM 签名，入站按 SPF 与 DKIM 认证并遵循发送域的 DMARC 策略；iCloud+ 另提供「隐藏邮件地址」用于转发到收件箱。

## 容量与计费

免费 5 GB iCloud 存储由邮件、照片、文件与设备备份共用，用尽则无法收发 iCloud 邮件；升级 iCloud+ 扩容。单封收发上限 20 MB，开启「邮包」（Mail Drop）后可通过链接发送最大 5 GB，链接 30 天有效且不占 iCloud 配额。每天发送总数与收件人总数各限 1,000，单封收件人上限 500。

## 隐私与安全

Apple 明确表示不会为广告营销扫描邮件，也不投放收件箱广告；邮件隐私保护可隐藏发件人看到的 IP。传输与静态加密为标配，但**不是端到端加密**。双因素认证随 Apple 账户强制启用。

## 投递与风控

面向个人用途，禁止批量群发；发信量、收件人数与单封大小都设有硬上限，超限会退入发件箱并提示失败。

## 地域可达性与实名

随 Apple 账户全球提供，账户注册常需手机号验证。在中国大陆的 iCloud 服务可达性与同步表现受网络环境影响，属需自行验证的判断；重要账号的恢复地址不宜只依赖这一家。

## 客户端与生态

Apple 邮件 App、iCloud.com 与系统级聚焦搜索、Handoff 无缝集成，在 iPhone、iPad、Mac 间体验一致；非 Apple 平台只能靠标准 IMAP 客户端访问，功能明显收窄。

> 判断：全 Apple 设备且看重无广告与隐私口径时，iCloud 邮件体验最好；跨平台使用、需要 POP3 归档或大容量免费邮箱时，它不是合适选择。
