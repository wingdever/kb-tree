---
description: "A compatibility layer that translates Windows APIs and PE programs on Unix-like systems."
描述: "在类 Unix 系统上翻译 Windows API 与 PE 程序的兼容层。"
name: "Wine"
名称: "Wine"
---

# Wine

## 定义

Wine 是在 Linux、macOS 等类 Unix 系统上运行 Windows 应用的兼容层。它不模拟 x86 硬件，也不启动完整 Windows 虚拟机；它把 Windows API 调用、PE 文件加载、注册表与 DLL 依赖翻译成宿主系统调用与类 Unix 实现。

Wine 的缩写来自 “Wine Is Not an Emulator”。它直接执行应用代码，把 Windows 系统调用与库行为映射到 POSIX；CPU 指令仍由宿主 CPU 执行。

## 前缀与架构

Wine 把每个“Windows 环境”放在一个 WINEPREFIX 目录里，默认 `~/.wine`。前缀包含模拟的 `C:` 盘、注册表、用户目录与已安装组件；不同应用用不同前缀，可以隔离注册表与 DLL 覆盖，避免互相污染。

32 位与 64 位支持取决于构建与宿主；现代 Wine 通常提供 WoW64 支持，让 32 位应用在 64 位宿主上运行，但具体实现与发行版打包有关。`WINEARCH=win32`/`win64` 在创建前缀时决定初始架构。

## DLL 与组件

Wine 用内置实现替代许多 Windows DLL，也可以让应用使用原生 Windows DLL（“native override”）。内置实现覆盖常用 API，但图形、音频、.NET、媒体编解码与反作弊等仍可能需要原生组件。Wine Mono 提供 .NET 兼容，Wine Gecko 提供嵌入浏览器；它们不是 Windows 本身。

`winetricks` 是常用的辅助脚本，用来安装字体、运行库与 DLL 覆盖；它会改动前缀，适合实验，不适合无审计地批量用于生产。

## 边界

- 依赖内核驱动、反作弊、硬件直通或未文档化 NT 行为的应用，Wine 很难完整支持。
- 兼容不是“能启动”就算成功：字体、输入法、音频、打印、剪贴板、拖放与多显示器都要逐项验证。
- 原生 DLL 覆盖会引入许可与安全风险；从不可信来源下载 DLL 等于把 Windows 恶意软件带进前缀。
- Wine 不是安全沙箱。应用仍能访问用户目录与网络；运行不可信程序要用独立用户、容器或更强隔离。

## 参考资料

- WineHQ Wiki：https://wiki.winehq.org/
- Wine 官方文档：https://www.winehq.org/documentation
- Wine Mono：https://wiki.winehq.org/Mono
