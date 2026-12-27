---
description: "Email encryption: hop-by-hop TLS, MTA-STS, DANE, PGP and S/MIME, and what metadata remains exposed"
描述: "电子邮件加密：逐跳 TLS、MTA-STS、DANE、PGP 与 S/MIME，以及仍会暴露的元数据"
name: "Email Encryption"
名称: "电子邮件加密与隐私"
---

# 电子邮件加密与隐私

电子邮件的加密分两层：**传输加密**保护某一段连接在传输途中不被窃听，**端到端加密**保护内容在收发两端的中间节点也不可读。二者目标不同，配置正确也不能互相替代。

## 传输加密

- **STARTTLS（RFC 3207）**：把明文 SMTP 连接升级为 TLS。若双方未强制，攻击者可干扰协商使连接退回明文，形成降级攻击。
- **MTA-STS（RFC 8461）**：通过 `_mta-sts` TXT 记录与 HTTPS 策略文件公告「本域收件服务器必须支持 TLS」，配合 TLS-RPT（RFC 8460）接收 TLS 失败报告，是无需 DNSSEC 的强制方案。
- **DANE for SMTP（RFC 7672）**：用 DNSSEC 签名的 TLSA 记录绑定证书，不依赖第三方 CA，但要求收件域部署 DNSSEC。
- **隐式 TLS（RFC 8314）**：IMAPS 993、POP3S 995 与 SMTP 465 直接以 TLS 建立连接，避免 STARTTLS 的协商降级面。

## 端到端加密

**OpenPGP** 与 **S/MIME** 对消息正文与附件加密签名，密钥分别由用户自管或由 X.509 证书体系签发。两者的共同难点不在算法，而在密钥分发、吊销、多设备同步与搜索：加密后服务端无法索引正文，丢失私钥通常意味着历史邮件不可恢复；签名只能证明某把密钥签过，不能自动证明密钥持有者身份。

即使内容加密，信头里的 `From:`、`To:`、时间戳、`Message-ID` 与 `Received` 路由链仍以明文经过中继，元数据本身足以暴露通信关系。

> 判断：普通场景把 MTA-STS、隐式 TLS 与强密码/双因素认证做扎实，收益远高于折腾端到端加密；只有确实需要对抗服务商或中继方读取正文时，才引入 PGP 或 S/MIME 并承担密钥运维成本。
