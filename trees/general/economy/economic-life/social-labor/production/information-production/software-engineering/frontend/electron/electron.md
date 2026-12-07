---
description: "Building cross-platform desktop apps with Chromium and Node.js."
描述: "用 Chromium 与 Node.js 构建跨平台桌面应用。"
name: "Electron"
名称: "Electron"
---

# Electron

## 定义

Electron 是前端桌面开发框架，把 Chromium 渲染引擎与 Node.js 运行时打包成桌面应用框架：界面用 HTML/CSS/JS，主进程用 Node.js 访问文件、系统 API 与原生模块，渲染进程显示窗口。它不是“网页套壳”，而是多进程桌面运行时。

## 进程模型

- **主进程**：创建窗口、管理生命周期、调用系统 API、处理 IPC；一个应用一个主进程。
- **渲染进程**：每个窗口一个，运行网页；默认不应直接访问 Node.js。
- **预加载脚本**：在渲染进程加载前运行，用 `contextBridge` 暴露受限 API；是主进程与页面之间的边界。
- **IPC**：`ipcMain`/`ipcRenderer` 或 `MessagePort` 传消息；要校验来源、参数与权限，不能把任意 IPC 当 RPC 开放。

## 安全

`nodeIntegration: false`、`contextIsolation: true`、`sandbox: true` 是现代默认；不要关闭。加载远程内容要限制导航、开新窗口与 `will-navigate`；证书错误不能默认忽略。预加载暴露的 API 要最小化，文件路径、命令执行、剪贴板与 shell 调用都要白名单。

## 打包与更新

Electron 二进制约 100MB，npm 包只是壳层，安装时由 `@electron/get` 下载对应平台二进制；国内可配镜像。打包用 Electron Forge、electron-builder 等，生成安装包/自动更新元数据。自动更新要签名、校验、灰度与回滚；直接覆盖运行中的文件会失败。

## 边界

Electron 应用体积大、内存占用高；Chromium 版本与 Node 版本绑定，升级要测原生模块 ABI。跨平台菜单、托盘、文件关联、权限与高分屏行为不同。Web 安全模型不能直接套桌面：本地文件、命令行与系统权限一旦暴露，XSS 就可能变成任意代码执行。

## 参考资料

- Electron 官方文档：https://www.electronjs.org/docs/latest/
- Electron 安全：https://www.electronjs.org/docs/latest/tutorial/security
- Electron 进程模型：https://www.electronjs.org/docs/latest/tutorial/process-model
