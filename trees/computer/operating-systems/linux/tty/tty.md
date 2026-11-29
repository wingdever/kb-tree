---
description: "Terminals, pseudo-terminals, line discipline, sessions and USB serial devices."
描述: "终端、伪终端、线路规程、会话与 USB 串口设备。"
name: "TTY and Terminals"
名称: "TTY 与终端"
---

# TTY 与终端

## 定义

TTY 原本指电传打字机，Linux 里指终端子系统：内核用 tty 抽象字符输入输出，用户态通过 `/dev/tty*` 访问。终端不是“黑框”，它包含线路规程、会话、控制终端、前台进程组与作业控制。

## 终端类型

- **物理/虚拟控制台**：`/dev/tty0` 到 `/dev/ttyN`，本机屏幕键盘；`/dev/console` 是系统控制台。
- **串口**：`/dev/ttyS*` 是原生 UART；`/dev/ttyUSB*` 是 USB 转串口芯片（FTDI、CH340、CP2102）；`/dev/ttyACM*` 是设备原生 CDC-ACM。
- **伪终端**：`/dev/pts/N`，由终端模拟器、SSH、tmux 创建；一对 master/slave，程序以为自己在跟终端说话。
- **当前终端**：`/dev/tty` 指向当前进程的控制终端；`tty` 命令打印路径。

## 线路规程与会话

线路规程（line discipline）处理回车/换行、退格、信号字符（Ctrl-C、Ctrl-Z）、回显与缓冲。`stty -a` 查看与修改；`icanon` 控制规范模式，`echo` 控制回显。会话（session）与进程组决定作业控制：`Ctrl-C` 给前台进程组发 SIGINT，`Ctrl-Z` 发 SIGTSTP，`bg/fg/jobs` 管理后台任务。`setsid` 创建新会话，守护进程要脱离控制终端。

## ttyUSB 与 ttyACM

`ttyUSB*` 经过独立 USB-串口桥芯片，对系统像传统 UART，需要设波特率；`ttyACM*` 是 USB CDC-ACM，设备原生支持 USB 通信，波特率设置常被忽略，实际速率受 USB 与设备限制。两者都可能出现权限、驱动、热插拔后设备名变化的问题；用 udev 规则做稳定别名。

## 边界

终端设备名不稳定的（USB 插拔后 `ttyUSB0` 变 `ttyUSB1`），脚本不能硬编码。`/dev/tty` 在某些无控制终端的环境不可用；CI/容器里没有 TTY，交互程序会失败。伪终端有缓冲区与流控，大量输出可能阻塞；`script`、`tmux`、SSH 都依赖 pty。串口通信还要匹配数据位、停止位、校验与流控，不只是波特率。

## 参考资料

- Linux man-pages, tty：https://man7.org/linux/man-pages/man4/tty.4.html
- Linux man-pages, pty：https://man7.org/linux/man-pages/man7/pty.7.html
- Linux 内核 TTY 文档：https://www.kernel.org/doc/html/latest/driver-api/tty.html
