---
description: "Translating system calls, library interfaces or runtime behavior without changing the application."
描述: "在不改应用的前提下翻译系统调用、库接口或运行时行为。"
name: "Compatibility Layers"
名称: "兼容层"
---

# 兼容层

## 定义

在软件生态中，兼容层是在另一种宿主环境里复现某套应用所依赖的接口：它把目标系统的系统调用、库函数、文件布局或运行时语义翻译成宿主能执行的操作。兼容层不是虚拟机，也不是模拟器；它通常不模拟完整硬件，而是直接复用宿主内核与 CPU。

## 三种常见形态

- **API 翻译**：把目标系统的库/系统调用映射到宿主 API，例如在 Linux 上实现 Windows DLL 与注册表语义。
- **运行时兼容**：提供目标语言的运行时或标准库，让程序以为自己运行在原生环境。
- **协议/格式兼容**：把目标格式或协议转换为宿主可消费的形式，不改变执行环境。

## 边界

兼容层能覆盖“应用可见的接口”，覆盖不了内核驱动、反作弊、硬件直通与未文档化的行为。翻译层越厚，性能开销与语义偏差越大；依赖特定内核模块、注册表深层结构或专有运行时的应用，成功率会明显下降。

## 参考资料

- WineHQ Wiki：https://wiki.winehq.org/
- Wine 官方项目：https://www.winehq.org/
