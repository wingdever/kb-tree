---
description: "Google Workspace email: domain authentication, Vault retention, SSO and data residency constraints"
描述: "Google Workspace 企业邮箱：域名认证、Vault 留存、SSO 与数据驻留约束"
name: "Google Workspace Email"
名称: "Google Workspace 企业邮箱"
---

# Google Workspace 企业邮箱

Google Workspace 把企业邮箱与云盘、日历、Meet 和目录服务打包，身份与审计能力强；主要约束是 Business 档的数据区域能力有限，且全系服务在中国大陆不可直连。

> 政策与额度核对截至 2026-12-27，以 Google 官方帮助与产品页为准。

## 域名与身份

所有 Business 版支持自有域名，MX 指向 Google 邮件服务器；SPF 需在 DNS 加入 Google 的包含项，DKIM 在管理控制台生成 1024 或 2048 位密钥，DMARC 需自行在 DNS 发布并读报告。支持多域与域别名。

## 账号与组织管理

提供组织单位、群组、Cloud Identity 与安全 LDAP；支持 SAML 2.0 与 OIDC 单点登录，以及按组织单位分配身份提供商；SCIM 自动配置便于与 HR 系统联动。员工离职可暂停账号或启用归档用户许可保留数据，直接删除账号会连带清除其数据。

## 容量与计费

Business Starter 30 GB、Standard 2 TB、Plus 5 TB，与 Drive 弹性共用；Enterprise 档更高。Gmail 发送附件上限 25 MB、接收 50 MB，超出常转 Drive 链接。按用户按月或年订阅，14 天试用。

## 协议与客户端

支持 IMAP 与 POP，但不再允许低安全性应用，须用 OAuth 或应用专用密码；通过 Google Workspace Sync for Microsoft Outlook 同步 Windows Outlook，Mac Outlook 不支持 MAPI。Google Sync（Exchange ActiveSync）已列入停用流程。不支持 EWS 与 JMAP。

## 安全与合规

Google Vault 提供保留规则、诉讼保全、搜索与导出：Business Plus 与 Enterprise 版内置，Standard 可加购 Vault 许可，且须分配许可并设定保留规则后才真正留存。支持按组织单位设置 Gmail DLP（Enterprise）、S/MIME 与客户端加密 CSE；认证包括 SOC、ISO 27001 系列、HIPAA 等。数据区域选择属 Enterprise 能力，Business 档不能指定数据落点。

## 投递与风控

反垃圾与钓鱼检测成熟；对群发执行认证、PTR、TLS 与投诉率门槛，日均向个人 Gmail 账号发送 5,000 封以上须 SPF、DKIM、DMARC 齐备且对齐。

## 地域可达性与实名

无中国大陆数据中心与国内版，境内不可直连，需跨境专线且合规风险自担；无国内“企业实名认证”流程，注册需提交企业与域名信息。以国内业务为主的团队不建议选它。

> 判断：适合已经使用 Google 生态、跨区域协作且能合规访问国际服务的组织；要境内合规留痕、发票或本地技术支持，应优先考虑有中国版或境内节点的方案。
