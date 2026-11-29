---
description: "Flash, SRAM, EEPROM, address mapping, endurance and boot."
描述: "Flash、SRAM、EEPROM 与地址映射、寿命和启动。"
name: "MCU Memory"
名称: "MCU 存储器"
---

# MCU 存储器

## 定义

嵌入式系统的 MCU 存储器不是“硬盘 + 内存”的缩小版：它通常把程序 Flash、数据 SRAM、EEPROM/OTP、外设寄存器映射到统一地址空间。CPU 按地址访问，链接器把代码、常量、初始化数据与未初始化数据分配到不同段。

## 类型

- **Flash**：非易失、按扇区擦除、按字/页编程；读快、写慢、擦除寿命有限（典型千到十万次，具体看型号）。执行代码可直接从 Flash 取指（XiP）或先搬 RAM。
- **SRAM**：易失、读写快、无需擦除；存栈、堆、全局变量、缓冲。容量小，掉电丢失。
- **EEPROM**：字节可擦写、寿命较高但容量小；适合参数、校准值。也可用 Flash 模拟 EEPROM。
- **OTP/ROM**：一次写入或出厂固定；适合密钥、序列号、启动代码。
- **外扩**：QSPI Flash、SDRAM、SD 卡、eMMC；通过总线映射或文件系统访问。

## 地址与链接

链接脚本/分散加载文件定义 `FLASH`、`RAM` 区域与段布局：`.text` 代码、`.rodata` 常量、`.data` 有初值全局变量（启动时从 Flash 复制到 RAM）、`.bss` 零初始化、`heap`、`stack`。启动代码把 `.data` 从 Flash 搬到 RAM、清 `.bss`、设栈指针，再跳 `main`。

栈与堆相向增长，栈溢出会踩 heap 或全局变量；RTOS 任务栈独立，栈大小要按最坏调用链估算。中断栈、双栈（MSP/PSP）与 MPU 区域保护能提高可靠性。

## 寿命与掉电

Flash 擦除次数有限；频繁写参数要做 wear leveling、日志结构或双备份。掉电时写 Flash 可能半写，要校验、CRC、双区切换。EEPROM 写入有寿命与写周期时间；不要在中断里长时间擦写。读-改-写同一扇区要先缓存，不能边执行边擦除同一块。

## 边界

MCU 存储器不是“容量越大越好”：SRAM 影响成本与功耗，Flash 影响启动与缓存。缓存（I-Cache/D-Cache）与 Flash 等待周期会让时序不确定；DMA 与 CPU 共享 SRAM 有争用。存储器映射与芯片型号强绑定，换型号要改链接脚本与启动文件。

## 参考资料

- ARM Cortex-M 编程手册：https://developer.arm.com/documentation/
- FreeRTOS 内存管理：https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Memory-management
- STM32 参考手册：https://www.st.com/resource/en/reference_manual/
