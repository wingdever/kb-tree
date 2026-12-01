---
description: "Connectors, levels, differential signaling, impedance, isolation and protection."
描述: "连接器、电平、差分、阻抗、隔离与保护。"
name: "Electrical Interfaces"
名称: "电气接口"
---

# 电气接口

## 定义

在电子系统中，电气接口是两台设备之间的物理与电气连接约定：用什么连接器、几根线、电压/电流范围、单端还是差分、阻抗多少、速率多高、如何接地与保护。接口名字（USB、HDMI、TRS）只是外形与标准族，不等于协议本身。

## 关键属性

- **电平**：单端信号以地为参考，易受地弹与共模噪声影响；差分信号用两条互补线，接收端取差值，共模噪声被抵消，适合高速与长线。
- **阻抗**：源端、线缆、负载阻抗不匹配会产生反射；高速链路要做端接与阻抗控制。音频、射频、数字高速的匹配目标不同。
- **隔离**：变压器、光耦、电容隔离可以切断地环路与共模电压，保护人身与设备；隔离不是“完全不导电”，有隔离电压、爬电距离与寄生电容限制。
- **连接器**：TRS 用 Tip/Ring/Sleeve 三段，RCA 俗称莲花头，XLR 俗称卡农口；同一外形可能传平衡或非平衡信号，不能只看插头判断。
- **保护**：ESD、浪涌、过压、反接、热插拔；接口暴露在外，最先承受静电与误插。

## 常见判断

USB 2.0 与 USB 3.x 的接口外形可能相同，但速率、引脚与供电能力不同；HDMI 有版本与带宽差异；以太网接口有 10/100/1000/2.5G/10G 与 PoE 差异。选型要同时看机械寿命、插拔次数、锁扣、线缆长度与 EMI。

## 边界

“能插上”不代表“能通信”：电平、协议、供电、方向、时序与地参考都要匹配。差分不等于绝对抗干扰，共模范围超限仍会失效。隔离器件有延迟与寿命，不能无限提高隔离电压。

## 参考资料

- Wikipedia, Electrical connector：https://en.wikipedia.org/wiki/Electrical_connector
- Wikipedia, Differential signaling：https://en.wikipedia.org/wiki/Differential_signalling
- USB-IF, 官方规范：https://www.usb.org/documents
