---
description: "Kernel subsystems that control hardware and expose device interfaces."
描述: "内核中控制硬件、暴露设备接口的子系统。"
name: "Linux Drivers"
名称: "Linux 驱动"
---

# Linux 驱动

## 定义

Linux 驱动是内核代码，负责与硬件对话并把设备能力暴露给用户态：字符设备、块设备、网络设备、输入设备、总线控制器等。驱动不是“一个独立程序”，它运行在内核地址空间，遵守内核并发、内存与错误处理规则。

## 驱动类型

- **字符设备**：按字节流访问，如串口、TTY、输入设备；用户态通过 `read/write/ioctl` 交互。
- **块设备**：按固定块访问，如磁盘、SSD；由块层调度、缓存、合并 I/O。
- **网络设备**：通过套接字收发帧，不走 `/dev` 节点；由网络栈接管。
- **总线驱动**：PCI、USB、I2C、SPI、平台设备；负责枚举、匹配、电源管理。
- **文件系统**：把存储块组织成目录树；属于内核子系统而非单一硬件驱动。

## 生命周期

驱动通常以模块（`.ko`）或内建代码存在。加载时执行 `module_init`，注册设备、分配资源、创建接口；卸载时 `module_exit` 注销并释放。设备匹配由总线完成：设备树/ACPI 描述硬件，驱动用 `id_table` 或 `of_match_table` 匹配。`probe` 成功才绑定；失败要回滚已申请资源。

## 边界

内核代码不能直接用用户态库；内存分配用 `kmalloc/vmalloc`，不能睡眠的上下文要用原子分配。并发来自中断、软中断、多核与用户态系统调用；共享数据要锁或原子操作。用户指针必须用 `copy_from_user/copy_to_user`，不能直接解引用。驱动错误可能 panic 整机，测试要在虚拟机或独立设备上做。

## 参考资料

- Linux 内核 Driver API：https://www.kernel.org/doc/html/latest/driver-api/
- Linux 内核设备模型：https://www.kernel.org/doc/html/latest/driver-api/driver-model/
- Linux man-pages：https://man7.org/linux/man-pages/
