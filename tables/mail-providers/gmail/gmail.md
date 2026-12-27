---
description: "Gmail personal account: storage sharing, attachment limits, protocol access, privacy and regional conditions"
描述: "Gmail 个人账号：共享存储、附件上限、协议接入、隐私口径与地域条件"
name: "Gmail"
名称: "Gmail 邮箱"
---

# Gmail 邮箱

Gmail 是 Google 面向个人的邮箱服务，特点是与 Google 账号体系深度整合、客户端覆盖广、反垃圾能力强；代价是个人账号不支持自定义域名，也没有端到端加密。

> 政策与额度核对截至 2026-12-27，以 Google 官方帮助与发件人指南为准。

## 协议与接入

支持 IMAP 与 POP3，需在账号设置中启用；第三方客户端使用应用专用密码或 OAuth2，不直接输入账号登录密码。不支持 JMAP，SMTP 提交走 587 或 465。

## 域名与认证

个人 `@gmail.com` 账号不支持自定义发信域名，需订阅 Google Workspace。作为收件方，Gmail 按发件人指南校验 SPF 或 DKIM，日均向个人 Gmail 账号发送 5,000 封以上的群发方还需 SPF、DKIM 与 DMARC 均通过并与 From 域对齐。

## 容量与计费

个人 Google 账号 15 GB 免费存储由 Gmail、Google Drive 与 Google Photos 共享，超额后无法正常收发邮件，长期超额存在内容被清理的风险。普通附件上限 25 MB，超出时 Gmail 自动移除附件并插入 Google Drive 链接。扩容走 Google One 订阅。

## 隐私与安全

免费版收件箱显示广告，但 Google 明确表示不使用邮件内容投放个性化广告；Gemini 智能功能属于功能调用。个人版无端到端加密，客户端侧加密仅面向 Workspace 企业版附加组件，「机密模式」是访问控制而非端到端加密。双因素认证自 2024 年起可先用认证器、安全密钥或 Passkey，无需先绑定手机号。

## 投递与风控

反垃圾与异常登录拦截成熟，但发信量、转发与自动化行为受风控约束；被判定异常时可能要求手机验证或临时限制发信。批量发信须遵守认证、PTR、TLS 与投诉率低于 0.3% 的要求，营销邮件需支持一键退订。

## 地域可达性与实名

服务覆盖全球多数地区，受制裁或受限地区除外；注册需手机号验证，双因素认证本身可免手机号。在中国大陆的收发可达性随网络环境波动，属于需自行验证的判断，不宜作为关键账号的唯一验证渠道。

## 客户端与生态

Web、iOS、Android 官方客户端成熟，与 Drive、Calendar、Meet、Gemini 及 Workspace 联动紧密，也支持标准 IMAP 客户端接入。

> 判断：需要 Google 生态与强反垃圾、且不需要自定义域名时，Gmail 是省心的主力选择；要域名邮箱或端到端加密就得换服务商或升级到企业方案。
