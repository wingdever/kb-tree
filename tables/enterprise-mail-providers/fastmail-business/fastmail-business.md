---
description: "Fastmail Business: JMAP-native standard protocols, custom domains, retention archive and self-operated data centers"
描述: "Fastmail Business：原生 JMAP 标准协议、自定义域名、保留归档与自建数据中心"
name: "Fastmail Business"
名称: "Fastmail 企业邮箱"
---

# Fastmail 企业邮箱

Fastmail Business 是纯订阅、无广告的轻量企业邮箱，以原生 JMAP、完整开放协议与无绑定办公套件为特点；身份集成与合规认证相对精简，适合技术团队与标准化集成场景。

> 政策与额度核对截至 2026-12-27，以 Fastmail 官方帮助与定价页为准。

## 域名与身份

Business Standard 及以上支持自有域名，Basic 可在团队内有 Standard 或 Professional 用户共享域后创建地址；支持 MX、SPF、三条 DKIM CNAME、DMARC 及 MTA-STS/DANE 配置清单，另有 Masked Email 伪装地址与共享地址。

## 账号与组织管理

提供 Business 管理员控制用户、存储与安全，可混合套餐，全档含共享地址、共享日历与公司通讯录。SAML SSO 与目录同步/SCIM 在公开商业方案页信息有限，需与销售确认具体版本能力。

## 容量与计费

以 2024-04-08 起注册的商业方案为例，Business Basic 每用户 6 GB（邮件 5 GB + 文件 1 GB）、Standard 60 GB（50 + 10）、Professional 150 GB（100 + 50，含保留归档）；整封邮件上限 70 MB，编码后附件通常不超过 50 MB。按用户月付或年付，30 天试用，无免费版。

## 协议与客户端

原生支持 **JMAP**、IMAP、POP 与 SMTP，日历用 CalDAV、联系人用 CardDAV、文件用 WebDAV，支持 OAuth 与 JMAP API token；Basic 不含第三方客户端权限，Standard 及以上开放。不支持 Exchange ActiveSync 与 EWS。

## 安全与合规

自建服务器位于费城、圣路易斯与阿姆斯特丹，可选欧盟或美国数据区域，但官方明确欧盟主副本的容灾与系统日志仍在美国，不保证数据仅留在欧盟；受澳大利亚法律管辖，静态加密、无广告、不售卖数据，GDPR 合规。Professional 含邮件保留归档，未见公开 SOC 2 或 ISO 认证，也不提供 HIPAA BAA。

## 投递与风控

按账户方案设每日收发数量与容量上限（如 Basic 每日接收 4,000 封、Professional 80,000 封），超限自动邮件通知；异常登录与滥用行为受公平使用策略约束。

## 地域可达性与实名

无中国节点、无中国版，未设企业实名要求；以美元或本地货币计费，不提供中国发票。中国大陆访问速度与稳定性无官方承诺，需自行验证。

> 判断：适合不绑办公套件、要求开放协议与 JMAP 集成的技术型团队；若需要 ActiveSync、公开合规认证或境内发票，应另选本地化更完整的方案。
