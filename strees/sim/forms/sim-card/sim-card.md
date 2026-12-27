---
description: "SIM and USIM cards: IMSI structure, AKA authentication, long-term keys, 5G SUCI and dual-SIM behavior"
描述: "SIM 与 USIM 卡：IMSI 结构、AKA 鉴权、长期密钥、5G SUCI 与双卡机制"
name: "SIM Card and Authentication"
名称: "SIM 卡与用户鉴权"
---

# SIM 卡与用户鉴权

SIM 卡的本质是一张带微处理器的智能卡，保存运营商写入的订阅身份与密钥。接入网络时，手机与归属网络的鉴权中心（AuC）用「挑战—应答」验证彼此，长期密钥从不离开卡与归属网络。

## 身份标识

**IMSI**（3GPP TS 23.003）不超过 15 位十进制数字，由 3 位移动国家码 MCC、2 或 3 位移动网络码 MNC 与 MSIN 组成；它永久写入卡内，标识订阅而非电话号码。号码（MSISDN）只是路由地址，携号转网时号码不变而归属的 IMSI 与网络会变。4G 及以前 IMSI 在接入时可能明文暴露，存在 IMSI 捕获器风险；5G 用 **SUPI/SUCI**（TS 33.501 §6.12.2）以归属网公钥加密 MSIN 部分，但 MCC/MNC 与路由指示仍不加密。

## AKA 鉴权

UMTS AKA（3GPP TS 33.102）以卡内长期密钥 K 与网络侧 AuC 共享的秘密为根：网络下发随机数 RAND 与认证令牌 AUTN，USIM 验证网络合法性并返回 RES，同时派生加密密钥 CK 与完整性密钥 IK；示例算法集为 MILENAGE（TS 35.205–35.208）。5G AKA 在 5G 核心网中继续演化并增加归属网对访问网的认证确认。USIM 的应用数据结构由 TS 31.102 规定，IMS 使用的 ISIM 可独立或与 USIM 共享安全功能。

## 物理形态与双卡

实体 SIM 经历标准 SIM、mini、micro、nano 的尺寸缩小，三合一卡可掰成所需尺寸；卡规格决定的是触点大小，不决定网络代际。双卡双待设备可同时注册两个订阅，但「双通」取决于基带能力；一张卡处于数据或通话状态时，另一张可能暂时不可达，配置重要验证码号码时要确认设备的双卡行为。

> 判断：换卡、补卡或转网，改变的是 IMSI 与鉴权凭证，不是手机号；若设备长期只插一张异地卡，先确认它的双卡与漫游策略不会把关键短信挡在另一张卡之外。
