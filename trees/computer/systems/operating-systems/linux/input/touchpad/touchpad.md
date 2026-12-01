---
description: "I2C HID enumeration, hid-multitouch, libinput gestures and troubleshooting."
描述: "I2C HID 枚举、hid-multitouch、libinput 手势与排障。"
name: "Touchpad"
名称: "触摸板"
---

# 触摸板

## 定义

输入设备中的笔记本触摸板通常通过 I2C HID 或 USB HID 接入：固件/ACPI 描述设备，内核 `i2c_hid` 读取 HID 报告，`hid-multitouch` 解析多点触控，libinput 把原始触点变成指针移动、点击、双指滚动与手势。

## 链路与竞态

ACPI 设备（常见 `TPD0`、CID `PNP0C50`）挂在 I2C 控制器上；`i2c_hid_acpi` 匹配后创建 HID 客户端，`hid-multitouch` 生成 input 设备。驱动加载与设备枚举顺序不固定；如果驱动在设备就绪前加载且 deferred probe 没重试，会出现“有时开机可用、有时不可用”。把关键模块放进 initramfs 可缩小时间窗口。

## 排障

- `libinput list-devices`：看设备是否被 libinput 识别；
- `libinput debug-events`：看触点、按键、手势事件；
- `grep -i touchpad /proc/bus/input/devices`：看 input 设备；
- `readlink -f /sys/bus/i2c/devices/<dev>/driver`：看驱动是否绑定；
- `dmesg | grep -iE 'i2c_hid|PNP0C50|touchpad'`：看 probe 与错误；
- `evtest`：直接读 event 节点，区分内核与用户态问题。

## 常见问题

- **指针乱跳**：掌心误触、灵敏度、固件报告率；开 palm rejection、调 libinput 加速。
- **点击不灵**：`tap-to-click` 被关、触摸板被禁用、合成器手势冲突。
- **双指滚动方向反**：自然滚动设置因桌面环境而异。
- **休眠后失效**：电源管理复位 I2C 控制器，驱动未恢复；看 `dmesg` 与内核参数。
- **Wayland 手势缺失**：合成器不支持或 libinput 版本旧；X11 下由驱动/桌面分别处理。

## 边界

触摸板不是鼠标：绝对坐标、压力、触点数量与手掌检测都由 HID 描述符决定；不同厂商报告格式差异大。改内核参数或 `libinput` 配置前先确认设备能力，不能把某个型号的 quirk 套到所有触摸板。硬件排线、地线或 I2C 控制器故障，软件层看不出，需要硬件检测。

## 参考资料

- libinput 触摸板文档：https://wayland.freedesktop.org/libinput/doc/latest/touchpads.html
- Linux 内核 HID：https://www.kernel.org/doc/html/latest/hid/
- Linux 内核 Input：https://www.kernel.org/doc/html/latest/input/
