---
description: "A Python interpreter and hardware modules running on microcontrollers."
描述: "在微控制器上运行的 Python 解释器与硬件模块。"
name: "MicroPython"
名称: "MicroPython"
---

# MicroPython

## 定义

MicroPython 是嵌入式开发中精简的 Python 3 实现，跑在微控制器上：带交互式 REPL、`machine` 硬件模块、`utime`/`uos`/`ujson` 等精简标准库。它让硬件原型开发不用每次编译烧录，但运行时与内存开销比 C 固件大。

## 启动与文件

板子上电后通常自动执行 `boot.py`，再执行 `main.py`；文件系统里可以放模块与数据。REPL 用串口/USB 连接：`Ctrl-C` 中断程序，`Ctrl-D` 软复位，`Ctrl-E` 粘贴模式。`help('modules')` 看可用模块，`help(obj)` 看对象接口。

## 硬件模块

`machine.Pin` 配 GPIO 输入/输出/上拉；`machine.ADC` 读模拟量；`machine.PWM` 调频率与占空比；`machine.I2C`/`SPI`/`UART` 访问总线设备；`machine.Timer` 做软件定时；`machine.deepsleep` 进低功耗。不同板子的引脚编号与能力不同，不能把一块板的代码直接搬到另一块。

## 边界

MicroPython 不是 CPython：标准库不全、异常与内存行为不同、没有完整线程与进程。垃圾回收与堆碎片会影响长时间运行；大列表、字符串拼接与浮点运算要节制。REPL 方便但会暴露设备；生产固件要关调试、加看门狗与恢复机制。硬实时中断处理仍应放到 C/固件层，MicroPython 回调不适合微秒级时序。

## 参考资料

- MicroPython 官方文档：https://docs.micropython.org/
- MicroPython `machine`：https://docs.micropython.org/en/latest/library/machine.html
- Raspberry Pi Pico, MicroPython：https://www.raspberrypi.com/documentation/microcontrollers/micropython.html
