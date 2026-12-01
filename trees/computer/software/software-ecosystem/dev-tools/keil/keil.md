---
description: "A commercial IDE, compiler and debug toolchain for Arm microcontrollers."
描述: "面向 Arm 微控制器的商业 IDE、编译器与调试工具链。"
name: "Keil MDK-ARM"
名称: "Keil MDK-ARM"
---

# Keil MDK-ARM

## 定义

开发工具 Keil MDK-ARM 是 Arm 微控制器的商业开发环境：µVision IDE、ArmCLANG 编译器、CMSIS-Pack 组件、调试器与烧录工具。它把启动文件、设备支持包、中间件与示例工程打包，适合 Cortex-M 系列快速开发。

## 工程模型

- **µVision 工程**：`.uvprojx` 保存目标、文件组、编译选项、调试配置。
- **CMSIS-Pack**：设备家族包（DFP）、板级包（BSP）、CMSIS 核心与中间件；Pack Installer 管理版本。
- **启动与链接**：启动文件 `startup_*.s` 设向量表、栈、复位入口；分散加载文件（`.sct`）定义 Flash/RAM 区域。
- **编译器**：ArmCLANG 基于 LLVM，支持 C/C++、Microlib、优化等级；旧 ARMCC 工程迁移要注意内建函数与语法差异。
- **调试**：ULINK、J-Link、ST-Link 等通过 SWD/JTAG 连接；断点、寄存器、内存、ITM/SWO 跟踪。

## 许可与边界

MDK 是商业软件，社区版/评估版有代码大小或功能限制；商业项目要购买许可证。ArmCLANG 与 GCC 的链接脚本、启动文件、内联汇编与优化行为不同，不能直接互换。Pack 版本、芯片型号、调试器驱动不匹配会导致下载失败或外设寄存器定义错误。生成 Hex/Bin 后仍要验证向量表、校验与选项字节。

## 参考资料

- Keil MDK 官方：https://www.keil.com/
- Arm Keil MDK 文档：https://developer.arm.com/Tools%20and%20Software/Keil%20MDK
- CMSIS-Pack：https://www.keil.com/pack/
