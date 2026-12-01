---
description: "Extending the editor through the extension host, activation events and contribution points."
描述: "通过扩展宿主、激活事件与贡献点扩展编辑器能力。"
name: "VS Code Extension Development"
名称: "VS Code 扩展开发"
---

# VS Code 扩展开发

## 定义

VS Code 扩展是运行在独立扩展宿主进程中的 Node.js 程序，通过 `vscode` 模块 API 与编辑器交互。扩展不是直接改编辑器内核：它声明激活事件与贡献点，由 VS Code 在合适时机加载，再注册命令、语言特性、视图或调试器。

## 清单与激活

`package.json` 是扩展的清单：`main` 指向入口，`activationEvents` 声明何时激活，`contributes` 声明命令、菜单、快捷键、配置、语言与视图。现代 VS Code 对命令与语言贡献多可自动推导激活，但显式声明仍决定冷启动成本。

扩展入口导出 `activate` 与 `deactivate`；`activate` 里应只注册轻量逻辑，把重活延迟到命令真正执行。每条命令用 `context.subscriptions.push` 注册 disposable，扩展停用时统一释放。

## 贡献点与 API

- **命令**：命令面板、快捷键、菜单都可触发；命令 ID 要全局唯一。
- **语言特性**：补全、诊断、跳转、格式化、语义高亮，通过 provider 注册。
- **视图**：侧边栏 TreeView、Webview、状态栏项；Webview 要按不可信内容处理，限制 `postMessage` 与资源加载。
- **调试器**：通过 Debug Adapter Protocol 接入，不是直接操作 UI。

扩展宿主与编辑器进程分离，扩展崩溃通常不会拖垮编辑器，但扩展仍能读工作区文件、执行命令与访问网络；Workspace Trust 限制未受信工作区的自动执行，扩展要尊重 `workspace.isTrusted`。

## 开发与发布

`yo code` 生成脚手架，F5 启动 Extension Development Host 调试；`vsce package` 打包 `.vsix`，`vsce publish` 发布 Marketplace。发布前要检查 `engines.vscode` 兼容范围、`activationEvents`、图标、README、许可证与敏感权限说明。

## 常见错误

- 在 `activate` 里做网络请求或全工作区扫描，拖慢启动。
- 命令 ID 冲突或未注册 disposable，扩展停用后监听器泄漏。
- Webview 直接加载远程任意内容，未做 CSP 与消息校验。
- 把令牌写进 `package.json`、命令参数或日志。
- 声明过宽的激活事件，导致每个窗口都加载扩展。

## 参考资料

- VS Code 扩展 API：https://code.visualstudio.com/api
- Extension Manifest：https://code.visualstudio.com/api/references/extension-manifest
- Workspace Trust：https://code.visualstudio.com/docs/editing/workspaces/workspace-trust
