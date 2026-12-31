---
description: "Doubao CLI: ByteDance's terminal AI assistant installed via npm and authenticated by Doubao account QR login"
描述: "豆包 CLI：字节跳动的终端 AI 助手，npm 安装、豆包账号扫码登录、围绕本地目录执行任务"
name: "Doubao CLI"
名称: "豆包 CLI"
---

# 豆包 CLI

豆包 CLI 是字节跳动豆包团队提供的**终端 AI 助手**：在终端里用自然语言理解项目、读写本地文件、执行工作任务与定时任务。按软件产品表的共用比较轴看，它属于「闭源客户端 + 账号登录 + 按账号权益计费」一类，不是自带免费算力的开源框架。

## 产品形态与安装

- 形态：终端交互会话（`doubao`），可在任意项目目录启动；支持从其他设备向工作设备派发任务。
- 运行条件：Node.js 18+、npm/npx、curl、tar；安装命令 `npm install -g '@bytedance/doubao-cli' --registry=https://registry.npmjs.org/`。
- 登录与验证：`doubao login` 按终端提示扫码授权，`doubao auth status --verify` 确认会话可用；`doubao --version` / `doubao --help` 检查安装。

## 外部接入方式

- 项目约定与技能：读取 `AGENTS.md` 记录项目规范，`/skills` 选择技能、`/resume` 恢复历史会话、`/model` 切换模型（界面示例为 `Auto · High`）。
- 权限边界：需要操作工作目录外的文件时按界面提示确认，`/permissions` 查看权限策略。
- 能力示例：读取目录与 README 整理项目说明、创建定时工具任务（按 `Asia/Shanghai` 时区的 cron）、运行项目检查脚本并定位失败原因。

## 来源与许可

客户端由字节跳动发布，npm 包 `@bytedance/doubao-cli` 闭源分发；使用需要登录豆包账号。官方 CLI 文档**未公布固定免费额度、单价或模型清单**，因此「免费使用」取决于所登录豆包账号当前的免费权益与活动，不能把「安装免费」等同于「无限免费算力」。

## 适用边界

- 与火山方舟的 API 免费 token 额度不是同一套账：方舟免费额度面向 API 调用，除非官方明确打通，不能直接算作豆包 CLI 的可用额度。
- 面向本地工作目录执行文件与命令，操作目录外文件与自动任务应逐项确认；定时任务依赖本机环境。
- 额度、模型与权益会随活动调整，使用前以豆包账号内的实际权益页为准。
