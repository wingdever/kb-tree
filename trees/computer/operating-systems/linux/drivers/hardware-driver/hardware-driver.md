---
description: "Device enumeration, module loading, DMA, interrupts and user-space interfaces."
描述: "设备枚举、模块加载、DMA、中断与用户态接口。"
name: "Hardware Drivers and Kernel Modules"
名称: "硬件驱动与内核模块"
---

# 硬件驱动与内核模块

## 定义

Linux 硬件驱动把设备寄存器、中断、DMA 与总线协议翻译成内核可调度的操作。它要解决四件事：找到设备、初始化硬件、处理异步事件、向用户态提供稳定接口。

## 枚举与绑定

PCI/USB 设备由总线枚举，内核读取厂商/设备 ID 与配置空间；平台设备由设备树或 ACPI 描述。驱动注册 `pci_driver`/`usb_driver`/`platform_driver`，总线匹配后调用 `probe`。`probe` 里申请 I/O 内存、映射寄存器、注册中断、初始化 DMA，任何一步失败都要按相反顺序释放。

## 中断与并发

中断处理分上半部与下半部：上半部要快，只做确认与唤醒；下半部用 softirq、tasklet、工作队列或线程化中断做耗时工作。共享数据可能被中断、多核、用户态同时访问；自旋锁用于不可睡眠上下文，互斥锁用于可睡眠上下文。中断里不能睡眠，不能长时间关中断。

## DMA 与内存

DMA 让设备直接读写内存，CPU 不参与搬运。驱动要分配 DMA 一致性内存或流式映射，处理缓存一致性、地址掩码与方向；设备描述符要按硬件要求对齐。IOMMU 能把设备地址隔离到物理内存，但不是所有平台都启用。

## 用户态接口

字符设备用 `file_operations` 提供 `open/read/write/ioctl/mmap/poll`；`ioctl` 命令要定义方向、大小与版本，不能把内核指针直接传给用户。sysfs/procfs/debugfs 暴露状态与调试信息；netlink 用于网络配置。权限、命名空间与 capability 决定谁能访问设备。

## 排障

`lspci -vv`、`lsusb -v` 看枚举与驱动绑定；`dmesg` 看 probe 与中断错误；`lsmod`、`modinfo` 看模块依赖与参数；`/proc/interrupts` 看中断计数；`ethtool`、`i2c-tools`、`v4l2-ctl` 按子系统排查。驱动问题先确认硬件是否被枚举，再看绑定、固件、电源管理与内核日志。

## 边界

驱动不能假设硬件永远按规范响应；超时、掉线、固件崩溃、热插拔都要处理。用户态驱动（UIO/VFIO）能绕过内核，但失去内核抽象与部分安全隔离。闭源驱动与内核版本强绑定，升级内核可能直接无法加载。

## 参考资料

- Linux 内核 Driver API：https://www.kernel.org/doc/html/latest/driver-api/
- Linux 内核中断：https://www.kernel.org/doc/html/latest/core-api/genericirq.html
- Linux 内核 DMA API：https://www.kernel.org/doc/html/latest/core-api/dma-api.html
