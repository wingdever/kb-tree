---
description: "eSIM and remote SIM provisioning: eUICC, SGP.22, LPA, SM-DP+, activation codes, EID and IoT SGP.32"
描述: "eSIM 与远程配置：eUICC、SGP.22、LPA、SM-DP+、激活码、EID 与 IoT SGP.32"
name: "eSIM and Remote Provisioning"
名称: "eSIM 与远程配置"
---

# eSIM 与远程配置

eSIM 把可写的 SIM 身份放进设备板载的 **eUICC** 芯片，运营商的「配置档案」（Profile）通过加密通道下载安装，换运营商不必换塑料卡。它省去了邮寄与插卡，却把激活流程绑定到设备能力、运营商服务器和一次性令牌上。

## 消费级架构（SGP.22）

GSMA SGP.22 是消费设备远程 SIM 配置规范，V3.1（2023-12-01）为 Active 新设计版本，V2.7（2026-04-24）等 V2.x 仍在存量生态运行；架构由 SGP.21 定义，合规流程由 SGP.24 定义。核心角色包括：

- **LPA**：设备或 eUICC 上的本地配置助手，负责发起下载、安装与启用。
- **SM-DP+**：准备并加密配置包，绑定到指定 EID 后下发；**SM-DS** 负责发现事件与服务器地址。
- **EID**：eUICC 的 32 位标识，换机或重新下发配置时用它绑定新令牌。
- **激活码**：典型串为 `LPA:1$<SM-DP+ 地址>$<Matching ID>`，二维码里装的就是它；Matching ID 是一次性令牌，用后标记 Used，重复扫码会报已使用。

下载时 LPA 通过 TLS 连 SM-DP+，取得与本机 eUICC 加密绑定的 Bound Profile Package，在安全区内解密安装。

## 设备与切换约束

设备须原生支持 eSIM、无网络锁，且能运行运营商要求的 App；激活需要可用的 Wi-Fi 或移动数据。实体卡与 eSIM 的套餐价格通常相同，但部分运营商**不提供二维码或 SM-DP+ 地址**，只走自有 App 激活，这会把用户锁在应用与账号体系内。切换或删除 Profile 时，旧配置立即失效，换机前要确认 EID 绑定与重新下载流程。

## 物联网 eSIM（SGP.32）

SGP.32 是面向无屏幕设备的 IoT eSIM 规范，架构见 SGP.31；最新 V1.3（2026-05），产品认证基线为 V1.2，取代老一代 M2M 规范 SGP.02。它新增云端 **eIM** 与设备侧 **IPA**，由企业远程下发指令、无需扫码或人工操作即可批量换网，支持 NB-IoT、LTE-M 与 CoAP/HTTPS。技术上支持换网，但商业锁定与设备基带能力仍是现实约束。

> 判断：eSIM 的优势在跨境与远端开通，风险在「激活入口由谁控制」；拿到二维码或 SM-DP+ 地址比只给 App 内按钮更可迁移，重要号码换机前务必先验证 EID 重绑路径。
