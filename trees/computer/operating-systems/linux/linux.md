---
description: "A family of operating systems built around the Linux kernel and assembled by distributions."
描述: "以 Linux 内核为核心、由发行版组织用户态与软件包的操作系统家族。"
name: "Linux"
名称: "Linux"
---

# Linux

## 定义

Linux 严格说是内核，不是一套完整操作系统。发行版把内核、C 库、shell、系统服务、包管理器与桌面/服务器软件组合成可用系统。日常说“装 Linux”，通常指装某个发行版，而不是只装内核。

## 组成

- **内核**：进程调度、内存管理、文件系统、网络栈、驱动、命名空间与 cgroup；可加载模块扩展功能。
- **用户态**：init/systemd、shell、核心工具、库、服务与应用。
- **发行版**：软件源、包管理器、安装器、默认配置与支持周期。

内核通过系统调用向用户态提供接口；`/proc`、`/sys` 暴露运行时状态；设备在 `/dev` 下以文件形式出现。权限、命名空间与 cgroup 共同构成容器隔离的基础。

## 边界

内核版本不等于发行版版本，发行版版本也不等于某个软件版本。容器共享宿主内核，所以“容器里是 Ubuntu”不代表它有独立内核；内核参数、驱动与安全模块仍由宿主决定。把发行版包管理器的行为当成内核行为，是排障时常见的混淆。

## 参考资料

- Linux 内核文档：https://www.kernel.org/doc/html/latest/
- Linux man-pages：https://man7.org/linux/man-pages/
