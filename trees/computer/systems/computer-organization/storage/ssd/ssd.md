---
description: "Persistent storage using NAND flash, managed by a flash translation layer for erase and wear."
描述: "以 NAND 闪存为介质、由 FTL 管理擦写与磨损的持久存储。"
name: "Solid-State Drive"
名称: "固态硬盘"
---

# 固态硬盘

## 定义

固态硬盘（SSD）是以 NAND 闪存为存储介质的持久存储设备。它没有磁头与旋转盘片，随机读延迟低、抗冲击，但写入不是“原地覆盖”：NAND 必须先擦除整个块，再写页，因此需要闪存转换层（FTL）把逻辑块地址映射到物理页。

## NAND 与 FTL

NAND 单元按每单元存储位数分为 SLC、MLC、TLC、QLC。位数越多，单位容量成本越低，但编程时间更长、擦写寿命更短、读干扰与错误率更高。

FTL 负责三件事：

- **地址映射**：逻辑块 → 物理页，写入新页而不是覆盖旧页；
- **垃圾回收**：把仍有有效数据的页搬走，再擦除整块；
- **磨损均衡**：把擦写分散到全盘，避免少数块先坏。

写入新页、搬有效页、擦块，会产生额外的写放大。TRIM 让文件系统告诉 SSD 哪些块已无效，垃圾回收才有更多干净块可用；没有 TRIM，长期使用后写入性能会下降。

## 接口与性能

SATA SSD 走 AHCI，受单队列与协议开销限制；NVMe SSD 走 PCIe，使用多队列与更短的命令路径，能发挥更高 IOPS 与更低延迟。接口不是介质：同样是 NAND，SATA 与 NVMe 的差距主要在协议与通道，不是“颗粒更快”。

持续写入性能还受 SLC 缓存、DRAM 缓存、HMB、主控与散热影响。缓存耗尽后，QLC/TLC 可能掉到很低的直写速度；标称顺序读写通常是短时峰值。

## 寿命与边界

寿命常用 TBW（总写入字节）或 DWPD（每日全盘写入次数）描述，测试条件与工作负载有关；不是所有“TBW 到期”都会立刻坏，但超过设计写入量后错误率与掉速风险上升。掉电保护、过配置（OP）与温度也影响可靠性。

SSD 位于存储层级的持久层，适合随机读写与低延迟场景，不适合长期断电归档：NAND 长期不通电可能发生电荷流失，归档要按厂商的保持时间与断电周期评估。QLC 适合读多写少，不适合持续大写入。

## 参考资料

- NVM Express 规范：https://nvmexpress.org/specifications/
- JEDEC JESD218B, SSD 耐久性测试：https://www.jedec.org/standards-documents/docs/jesd218b
