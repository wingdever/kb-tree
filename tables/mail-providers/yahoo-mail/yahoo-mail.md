---
description: "Yahoo Mail: 20 GB free storage, IMAP/POP with app passwords, ad-supported plans and account aggregation"
描述: "Yahoo Mail：20 GB 免费存储、应用密码 IMAP/POP、广告模式与邮箱聚合"
name: "Yahoo Mail"
名称: "Yahoo Mail 邮箱"
---

# Yahoo Mail 邮箱

Yahoo Mail 是面向全球的个人邮箱，免费存储规模较大、支持聚合其他邮箱；个人版没有自定义域名与端到端加密，免费档依靠广告变现。

> 政策与额度核对截至 2026-12-27，以 Yahoo 官方存储页与帮助中心为准。

## 协议与接入

支持 IMAP（imap.mail.yahoo.com:993）、POP3（pop.mail.yahoo.com:995）与 SMTP（465/587），必须 SSL；开启双因素认证后须使用应用密码。不支持 JMAP。

## 域名与认证

个人账号仅提供 `@yahoo.com` 及地区域名，不支持自定义发信域；历史 Yahoo Small Business Email 已关闭。作为收件方按 SPF、DKIM、DMARC 标准校验，且对批量发件人要求 SPF 与 DKIM 均通过、DMARC 至少 `p=none` 且与 From 域对齐、投诉率低于 0.3%、退订请求两天内处理。

## 容量与计费

官方存储页现行口径为免费 20 GB，另有 100 GB 与 1 TB 付费扩容档；第三方资料中常见的「1 TB 免费」属旧口径，不应据此选型。单封所有附件合计不超过 25 MB，收发一致。12 个月不活跃可能删信。Mail Plus 另提供去广告与隐私控制。

## 隐私与安全

免费档及纯存储扩容档含广告，Mail Plus 可去广告；无端到端加密，反垃圾扫描为标配。双因素认证支持推送、短信或电话、认证器，需配置恢复方式；也可改用 Yahoo Account Key。

## 投递与风控

按主流批量发信要求执行反垃圾与投诉率门槛，支持一键退订与聚合外部邮箱；异常登录或大量发信会触发验证与限流。

## 地域可达性与实名

全球多数地区可用，部分国家使用地区域名；注册需手机号验证。在中国大陆的收发可达性随网络环境波动，属需自行验证的判断，不应作为唯一账号恢复邮箱。

## 客户端与生态

Web 与移动端官方应用支持聚合 Gmail、Outlook、AOL 等邮箱，一处查看多个账户；第三方客户端走标准 IMAP/POP 与应用密码。

> 判断：看重免费大容量和多邮箱聚合时，Yahoo Mail 有优势；要自有域名、端到端加密或无广告，需要升级或换服务商，且别把 20 GB 当成永久不变的承诺。
