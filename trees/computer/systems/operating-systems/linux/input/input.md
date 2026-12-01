---
description: "The evdev, libinput, udev and input-device event pipeline."
描述: "evdev、libinput、udev 与输入设备事件链路。"
name: "Linux Input Subsystem"
名称: "Linux 输入子系统"
---

# Linux 输入子系统

## 定义

Linux 输入子系统把键盘、鼠标、触摸板、触摸屏、手柄等设备抽象成事件流：内核驱动产生 `input_event`，evdev 接口暴露 `/dev/input/event*`，用户态合成器或 libinput 读取并解释成点击、滚动、手势。

## 链路

1. **硬件与总线**：USB、I2C HID、PS/2、蓝牙；固件/ACPI 枚举设备。
2. **内核驱动**：`hid-generic`、`hid-multitouch`、`usbhid` 等把原始报告转成 `EV_KEY/EV_REL/EV_ABS/EV_SYN` 事件。
3. **evdev**：每个设备一个 event 节点，读取 `struct input_event`；`EVIOCGNAME`、`EVIOCGBIT` 查询能力。
4. **udev**：按设备属性创建稳定符号链接、设置权限、触发规则。
5. **用户态**：libinput 做触摸板加速、点击、滚动、手势；合成器（Mutter/KWin/Sway）把事件分发给窗口。

## 排查

`libinput list-devices` 看设备与能力；`libinput debug-events` 看实时事件；`evtest` 直接读 event 节点；`/proc/bus/input/devices` 看设备与 handler；`udevadm info` 看属性；`dmesg` 看 probe 错误。触摸板无反应要逐层确认：ACPI/I2C 枚举 → 驱动绑定 → input 设备 → libinput → 合成器。

## 边界

`/dev/input/event*` 权限通常只给 `input` 组或 root；容器/Flatpak 需要设备授权。libinput 不是驱动，它不替代内核；内核不报事件，libinput 也看不到。Wayland 合成器独占输入，X11 的全局抓键工具在 Wayland 下可能失效。触摸板手势因硬件、固件与合成器而异，不能照搬某个发行版配置。

## 参考资料

- libinput 文档：https://wayland.freedesktop.org/libinput/doc/latest/
- Linux 内核 Input 子系统：https://www.kernel.org/doc/html/latest/input/
- Linux man-pages, evdev：https://man7.org/linux/man-pages/man4/evdev.4.html
