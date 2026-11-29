---
description: "An industrial protocol that superimposes digital communication on a 4-20 mA analog loop."
描述: "在 4-20mA 模拟环路上叠加数字通信的工业协议。"
name: "HART Protocol"
名称: "HART 协议"
---

# HART 协议

## 定义

HART（Highway Addressable Remote Transducer）是工业网络中的混合协议：它保留传统 4-20mA 模拟电流环传输主过程变量，同时在环路上叠加频率键控（FSK）数字信号，用于设备参数、诊断与组态。

## 工作方式

- 模拟部分：4mA 对应量程下限，20mA 对应上限；电流大小表示过程变量。
- 数字部分：在模拟电流上叠加小幅度的 FSK 正弦波，逻辑 1 与 0 用不同频率表示；平均电流不受影响，所以模拟仪表仍能读。
- 速率：HART 数字通信典型 1200 bit/s，属于低速命令/诊断通道，不用于高速过程控制。
- 拓扑：点对点模式下一台主站对一台从站；多点模式下多台从站并联在环路上，靠地址区分，但模拟输出不再逐台独立。

## 命令与设备描述

HART 命令分通用、常用与厂商专用命令；主站可以读过程变量、读设备状态、改量程、校准。设备描述（DD）与电子设备描述（EDD）让主站知道设备支持哪些变量与命令；没有匹配描述，组态工具可能只能读通用命令。

## 边界

HART 不是现场总线替代品：带宽低、实时性弱，适合组态与诊断，不适合高速联锁。它依赖 4-20mA 环路与合适的最小环路阻抗/通信阻抗；本安防爆场景要选本安型设备与隔离栅。多点模式下模拟信号的含义要重新设计，不能按单台 4-20mA 直接读。

## 参考资料

- FieldComm Group, HART Technology：https://www.fieldcommgroup.org/technologies/hart
- HART Communication Foundation, HART 协议规范：https://www.fieldcommgroup.org/
