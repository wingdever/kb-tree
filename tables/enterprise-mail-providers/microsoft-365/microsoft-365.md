---
description: "Microsoft 365 Exchange Online: Entra ID, archiving and DLP, EWS retirement and China edition by 21Vianet"
描述: "Microsoft 365 Exchange Online：Entra ID、归档与 DLP、EWS 停用及世纪互联中国版"
name: "Microsoft 365 Exchange Online"
名称: "Microsoft 365 企业邮箱"
---

# Microsoft 365 企业邮箱

Microsoft 365 以 Exchange Online 为邮件核心，与 Entra ID、Purview、Defender 和 Office 桌面套件组成完整企业协同栈；需要留意 EWS 的停用时间表，以及国际版与中国版在数据驻留和发票上的差别。

> 政策与额度核对截至 2026-12-27，以微软官方方案页与文档为准。

## 域名与身份

支持自定义域与多域；SPF 加入微软包含项，DKIM 在 Defender 门户配置，DMARC 建议对二级域设 `p=reject`，并支持 ARC 与复合认证。

## 账号与组织管理

Entra ID 是统一身份底座，提供条件访问、多因素认证、SCIM 配置与 Intune 移动设备管理；混合部署可与本地 Active Directory 同步。离职账号禁用后，可通过诉讼保全或存档邮箱保留历史邮件。

## 容量与计费

Exchange Online 计划 1 为 50 GB 主邮箱加 50 GB 就地存档，计划 2 为 100 GB 主邮箱加 1.5 TB 存档；单封邮件默认发送 35 MB、接收 36 MB，管理员最高可调至 150 MB，且路由到微软数据中心外时需考虑编码开销。按用户订阅，另有世纪互联运营的中国版，支持人民币计费与增值税发票。

## 协议与客户端

支持 IMAP、POP、Exchange ActiveSync 与 Outlook 桌面客户端；**EWS 已弃用，2026-10-01 起分阶段停用、2027-04-01 永久停用**，依赖 EWS 的应用须迁移到 Microsoft Graph。ActiveSync 自 2026-03-01 起要求 16.1 及以上版本。不支持 JMAP。

## 安全与合规

Exchange Online Protection 为基础防护，Defender for Office 365 提供反钓鱼与恶意链接防护；DLP 内置于较高档位，Purview 提供保留、诉讼保全、eDiscovery 与审计。全球版数据中心位于香港、新加坡等地，认证含 SOC、ISO 27001 等；中国版由世纪互联运营，数据中心位于北京与上海，但部分协同组件不可用。

## 投递与风控

外发与收件受租户级和邮箱级传输限额、反垃圾策略与反冒充策略约束；海外中继与混合部署需配置连接器。

## 地域可达性与实名

国际版在境内可访问但延迟较高、无法开具中国增值税发票；需要境内数据与发票应选世纪互联中国版，付款方式与国际版不同。注册需企业信息，无单独强制实名认证流程。

> 判断：重度依赖 Outlook、Office 与 Entra ID 的组织，Microsoft 365 的整合度最高；迁移前先清点 EWS 应用，并明确选国际版还是世纪互联中国版。
