---
description: "Trae Agent: ByteDance's MIT-licensed open-source CLI coding agent requiring a BYOK provider"
描述: "Trae Agent：字节跳动 MIT 开源终端编码 Agent，自带框架免费、模型需自备 API Key"
name: "Trae Agent"
名称: "Trae Agent"
---

# Trae Agent

Trae Agent 是字节跳动开源（MIT License）的通用软件工程 Agent，仓库 `bytedance/trae-agent`，提供 `trae-cli` 命令行接口与交互式模式。它面向研究与透明可扩展的架构设计：模块化分层便于修改、扩展与做消融实验，并附技术报告（arXiv:2507.23370）。按软件产品表的共用比较轴看，它是**开源免费框架 + 自带模型（BYOK）**的组合。

## 产品形态与能力

- 命令：`trae-cli run "<任务>"`、`trae-cli interactive`、`trae-cli show-config`；支持 `--working-dir`、`--trajectory-file`、`--must-patch` 与 Docker 模式（`--docker-image` / `--dockerfile-path` / `--docker-container-id`）。
- 工具与特性：文件编辑、bash 执行、顺序思考、任务完成标记；Lakeview 为每步生成简短摘要；自动记录执行轨迹到 `trajectories/`；支持在 YAML 的 `mcp_servers` 中挂载 MCP 服务。
- 安装：依赖 uv，`git clone` 后 `uv sync --all-extras` 并激活虚拟环境；配置优先级为命令行参数 > 配置文件 > 环境变量 > 默认值。

## 外部接入方式

- 多提供商：OpenAI、Anthropic、Doubao、Azure、OpenRouter、Ollama 与 Google Gemini；可用 YAML 或环境变量配置密钥与 `base_url`，例如豆包走 `DOUBAO_BASE_URL=https://ark.cn-beijing.volces.com/api/v3/`。
- 模型示例：`trae-cli run "..." --provider doubao --model doubao-seed-1.6`，也可用 `--provider ollama` 跑本地模型。

## 来源与许可

源码以 MIT 许可在 `github.com/bytedance/trae-agent` 公开，可自由使用、修改与二次分发；安装与运行框架本身不收费。但仓库明确要求「API key for your chosen provider」，**不自带模型算力**，实际对话消耗按所选提供商计费。

## 适用边界

- 「开源免费」只覆盖框架，不覆盖模型 token；若要低成本试用，可把 `base_url` 指向有免费额度的兼容端点（如火山方舟的免费试用 token 包），但额度按该平台规则独立计算。
- 定位偏研究型框架，交互与工具面不如成熟商业 CLI 开箱即用；社区文档提示 `trae_config.yaml` 被 git 忽略以防泄露密钥，导入错误可用 `PYTHONPATH=.` 排查。
