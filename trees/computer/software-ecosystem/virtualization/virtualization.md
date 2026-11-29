---
description: "Software abstraction of CPU, memory, devices and networks."
描述: "用软件抽象 CPU、内存、设备与网络的运行环境。"
name: "Virtualization"
名称: "虚拟化"
---

# 虚拟化

## 定义

软件生态中的虚拟化把物理资源抽象成多个隔离的执行环境：虚拟机、容器、沙箱、模拟器。核心问题不是“能不能跑”，而是隔离级别、性能开销、设备支持、快照/迁移与安全边界。

## 形态

- **全虚拟化**：Hypervisor 模拟完整硬件，Guest 操作系统不用改；Type 1 直接跑在硬件上，Type 2 跑在宿主 OS 上。
- **半虚拟化/硬件辅助**：Guest 使用 virtio 等半虚拟设备，CPU 用 VT-x/AMD-V 加速，减少模拟开销。
- **容器**：共享宿主内核，用命名空间隔离视图、cgroup 限制资源；启动快、密度高，但隔离弱于虚拟机。
- **模拟器**：逐指令翻译不同架构，能跑异构系统，但慢；QEMU TCG 属于这一类。
- **应用沙箱**：限制系统调用与文件访问，隔离粒度更细，但不是完整虚拟机。

## 关键权衡

虚拟机隔离强、能跑不同内核、支持快照与迁移，但内存与 I/O 开销大；容器轻量、生态成熟，但共享内核，内核漏洞可能穿透。GPU 直通、SR-IOV、vhost 能提升 I/O，但配置复杂、迁移受限。安全边界取决于 hypervisor、内核、设备直通与配置，不是“用了虚拟化就安全”。

## 参考资料

- QEMU 文档：https://www.qemu.org/docs/master/
- Linux KVM 文档：https://www.kernel.org/doc/html/latest/virt/kvm/
- Linux 容器：https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html
