---
description: "Proton for Business: end-to-end encryption, zero-access storage, Bridge requirement and Swiss jurisdiction"
描述: "Proton for Business：端到端加密、零访问存储、Bridge 接入与瑞士司法辖区"
name: "Proton for Business"
名称: "Proton 企业邮箱"
---

# Proton 企业邮箱

Proton for Business 把个人版的端到端加密与零访问加密延伸到组织场景，适合对服务商不可读性有明确要求的团队；代价是协议接入依赖桌面 Bridge，且合规与数据驻留以瑞士与欧盟为主。

> 政策与额度核对截至 2026-12-27，以 Proton 官方套餐与帮助文档为准。

## 域名与身份

付费版支持自定义域，Mail Essentials 允许 3 个域，Workspace Standard 15 个、Workspace Premium 20 个；配置流程包括 TXT 域验证、MX、SPF、DKIM（CNAME）与 DMARC，另有 WKD 自动获取外部 PGP 公钥。

## 账号与组织管理

提供管理员控制台管理用户、权限与存储，支持服务账号、地址组与组织品牌化；SSO 与 SCIM 在较高档位或搭配 Proton Pass Professional 提供，强制双因素认证。

## 容量与计费

Mail Essentials 每用户 15 GB，Workspace Standard 1 TB，Workspace Premium 3 TB；全系列附件上限 25 MB。按用户年付，Enterprise 档询价。

## 协议与客户端

**无 POP3**；IMAP 与 SMTP 须通过 Proton Mail Bridge 桌面程序（Windows、macOS、Linux），仅付费版可用，官方支持 Outlook、Thunderbird 与 Apple Mail，Bridge 不支持移动端。企业版可在设备或应用设置 SMTP Submission 直接发信。不支持 Exchange ActiveSync、EWS 与 JMAP。

## 安全与合规

Proton 与 Proton 之间默认端到端加密，服务器零访问加密；发给外部收件人可使用密码保护邮件实现端到端加密。数据存放瑞士或欧盟，受瑞士隐私法保护，具备 ISO 27001、SOC 2 Type II 与 GDPR/HIPAA/CCPA 支持；数据保留策略仅 Workspace Premium 提供。未见中国等保认证。

## 投递与风控

加密正文使服务商无法扫描邮件内容，反垃圾主要依赖元数据与发信信誉；外部发信受速率与反滥用策略约束，异常登录由 Proton Sentinel 提供额外账户保护。

## 地域可达性与实名

无中国版、无中国数据中心，未设企业实名流程；以境外信用卡或 PayPal 付款，发票以境外形式为主。中国大陆访问稳定性需自行验证，跨境线路合规风险自担。

> 判断：当「服务商不能读取邮件正文」是硬性要求时，Proton 的加密模型最直接；若需要 ActiveSync、移动端标准协议接入或境内合规发票，它并不合适。
