---
description: "An open-source machine emulator and virtualization backend supporting many architectures and devices."
描述: "支持多种架构与设备的开源机器模拟器与虚拟化后端。"
name: "QEMU"
名称: "QEMU"
---

# QEMU

## 定义

QEMU 是一个通用的机器模拟器与虚拟化工具：它可以完整模拟 CPU、内存、总线与设备，也可以借助 KVM、Xen、HVF 等加速器直接跑本机虚拟化。它既能跑异构架构（如 ARM 二进制在 x86 上），也能做本机高性能虚拟机。

## 运行模式

- **TCG（Tiny Code Generator）**：把 Guest 指令动态翻译成宿主指令，支持跨架构，速度慢但兼容性广。
- **KVM 加速**：Guest 的 CPU 指令直接跑在硬件虚拟化上，QEMU 负责设备模型与 I/O；接近原生性能。
- **用户态模拟**：只模拟用户程序与系统调用，不模拟完整机器，适合跨架构运行单个程序。
- **系统模拟**：模拟完整主板、固件、磁盘、网卡，能启动完整操作系统。

## 设备与存储

QEMU 提供 IDE、SATA、virtio-blk、virtio-scsi、NVMe 等存储控制器；网络设备有 e1000、virtio-net、rtl8139 等。磁盘镜像常用 qcow2，支持稀疏分配、快照与后端链；raw 镜像性能直接但占空间。`-drive`、`-device`、`-netdev` 的组合决定 Guest 看到什么硬件。

## 边界

QEMU 不是“装个系统就完事”：CPU 模型、机器类型、固件（BIOS/UEFI）、设备顺序、时钟与迁移兼容性都要匹配。TCG 下性能与指令语义可能有差异；KVM 需要宿主支持与权限。快照不是备份，后端链损坏会丢数据；生产迁移要验证 CPU 特性与设备兼容。

## 参考资料

- QEMU 官方文档：https://www.qemu.org/docs/master/
- QEMU 系统模拟：https://www.qemu.org/docs/master/system/
- QEMU 磁盘镜像：https://www.qemu.org/docs/master/system/images.html
