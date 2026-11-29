---
description: "From firmware and bootloader through kernel and initramfs to user-space initialization."
描述: "从固件、引导加载器、内核、initramfs 到用户态初始化。"
name: "Linux Boot Process"
名称: "Linux 启动过程"
---

# Linux 启动过程

## 定义

Linux 启动不是“按下电源就直接进桌面”，而是一条控制权逐级交接的链：固件初始化硬件并选择启动设备，引导加载器把内核与 initramfs 装入内存，内核建立基本运行环境并挂载根文件系统，最后把控制权交给用户态初始化系统。

## 启动链

1. **固件**：BIOS 或 UEFI 做上电自检、硬件初始化与启动设备选择。UEFI 从 EFI 系统分区读取引导程序；传统 BIOS 读取 MBR 引导扇区。Secure Boot 还会校验引导链签名。
2. **引导加载器**：GRUB、systemd-boot 等读取配置，选择内核与启动参数，加载内核和 initramfs。
3. **内核**：解压、初始化 CPU/内存/中断/驱动，挂载 initramfs，执行 `/init`；随后找到并挂载真正的根文件系统。
4. **initramfs**：一个临时用户态环境，提供挂载根文件系统所需的驱动与工具；它不是永久根文件系统。
5. **用户态初始化**：传统 SysV 用 `/sbin/init` 与 `/etc/inittab`、`/etc/rc*.d`；现代发行版多用 systemd，按 target 启动 unit。
6. **登录/桌面**：getty、显示管理器或容器运行时接管。

启动参数（如 `root=`、`ro`、`quiet`、`init=`）由引导加载器传给内核；写错 `root=` 或缺少存储驱动，常见结果是 initramfs 救急 shell 或内核 panic。

## 排障入口

- `dmesg`：内核环形缓冲，看驱动、硬件与挂载错误；
- `journalctl -b`：本次启动的 systemd 日志；
- `journalctl -b -1`：上一次启动；
- `systemctl list-units --state=failed`：启动失败的 unit；
- `lsblk -f`、`blkid`：确认根分区与文件系统 UUID；
- `cat /proc/cmdline`：看内核实际收到的启动参数。

## 边界

BIOS 与 UEFI 不是“新旧两个开关”，而是两套固件接口；UEFI 支持 GPT、Secure Boot 与 EFI 可执行文件，传统 BIOS 依赖 MBR 与引导扇区。发行版的 init 系统也可能不同；不要把某个发行版的 `/etc/rc.local` 当成所有 Linux 的通用启动机制。

## 参考资料

- systemd bootup 流程：https://www.freedesktop.org/software/systemd/man/latest/bootup.html
- Linux 内核文档：https://www.kernel.org/doc/html/latest/
- Linux man-pages, boot：https://man7.org/linux/man-pages/man7/boot.7.html
