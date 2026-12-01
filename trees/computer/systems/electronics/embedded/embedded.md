---
description: "Computing systems dedicated to specific functions with tightly coupled hardware and software."
描述: "为特定功能定制的计算系统，软硬件紧耦合。"
name: "Embedded Systems"
名称: "嵌入式系统"
---

# 嵌入式系统

## 定义

电子设备中的嵌入式系统是把计算能力嵌入设备、完成特定功能的系统：微控制器、传感器、执行器、通信接口与固件。它通常资源受限、实时性要求明确、长期无人值守，软件与硬件边界比通用计算机更模糊。

## 组成

- **MCU/SoC**：CPU、Flash、RAM、外设控制器；资源从 KB 级到 MB 级。
- **外设**：GPIO、ADC/DAC、定时器、PWM、I2C/SPI/UART、USB、无线模块。
- **固件**：启动代码、RTOS 或裸机循环、驱动、协议栈、应用逻辑。
- **电源与时钟**：电池、稳压、晶振、低功耗模式；电源噪声直接影响 ADC 与无线。
- **调试**：SWD/JTAG、串口、日志、断点、逻辑分析仪。

## 关键约束

实时性分硬实时与软实时：硬实时错过截止时间就是失败，软实时可以降级。中断延迟、任务优先级、锁与动态内存会影响确定性。资源受限下，缓冲大小、栈深度、Flash 擦写寿命与功耗预算都要提前算。固件升级要防掉电、校验签名、支持回滚。

## 边界

嵌入式不是“小号 Linux”：没有虚拟内存、进程隔离与完整文件系统，一个空指针就可能复位或静默错误。RTOS 不保证硬实时，优先级反转、中断风暴与关中断会破坏期限。仿真器不能完全替代真实硬件，时序、电源与射频问题要在板上测。

## 参考资料

- FreeRTOS 官方文档：https://www.freertos.org/Documentation/RTOS_book.html
- ARM Cortex-M 文档：https://developer.arm.com/documentation/
- MicroPython 文档：https://docs.micropython.org/
