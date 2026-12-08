# 场景配置

场景是知识树的**横向视图**，不是第二套知识父子关系。场景本身可以有一棵分类树，但一棵知识树节点不会因为“属于某个场景”而改变目录层级。配置放在知识树之外，不修改节点 front matter。

## 文件格式

一个场景一个 JSON 文件，文件名必须等于 `id`：

```json
{
  "version": 1,
  "id": "coding-agent",
  "name": "编码 Agent",
  "description": "一句话说明场景边界",
  "parent": "agent-dev",
  "inherit": "subset",
  "include": ["trees/agentive-perceptual-systems/artificial-intelligence/agent/advanced/coding"],
  "exclude": []
}
```

| 字段 | 含义 |
|---|---|
| `id` | 场景标识，小写 kebab-case，必须与文件名一致 |
| `name` | 展示名 |
| `description` | 场景边界，写给检索与维护的人看 |
| `parent` | 可选；父场景 id。首版只允许单父 |
| `inherit` | 可选；`subset`（默认）表示子场景取父场景与自己闭包的交集，`extend` 表示并集；顶层场景不设置 |
| `include` | 节点路径数组；每项包含该节点自身和全部后代 |
| `exclude` | 可选；从 include 闭包中移除该节点自身和全部后代，优先级高于 include |

## 计算口径

```text
自身闭包 = (所有 include 子树) - (所有 exclude 子树)
顶层场景 = 自身闭包
subset 子场景 = 自身闭包 ∩ 父场景闭包
extend 子场景 = 自身闭包 ∪ 父场景闭包
```

- `include` 可以重叠，重复路径只算一次。
- `exclude` 必须落在某个 `include` 子树内，否则配置校验失败。
- `subset` 子场景的自身闭包必须完全落在父场景闭包内；要圈到父场景之外，改用 `extend`，或者把它提升为顶层场景。
- 一个节点可以属于多个场景；父子场景可以同时包含同一个节点。
- 首版只做布尔关联，不做 `core/support` 权重，也不把场景写回节点正文。
- 不把 `trees/engineered-artifacts/computing`、`trees/agentive-perceptual-systems/artificial-intelligence` 这种宽 hub 直接当场景根；场景根应是一个可解释的子领域。
- 场景树是任务分类，不是知识树；不要因为“能建子场景”就把每个子领域都复制一遍。

## 构建与校验

```bash
python3 tools/kb-index/build_index.py       # 重建索引并生成 index/scenarios.json
python3 tools/kb-index/scenario.py check    # 只校验配置，不写文件
python3 tools/kb-index/scenario.py list     # 列出场景与节点数
python3 tools/kb-index/scenario.py show agent-dev
python3 tools/kb-index/verify.py            # 检查场景配置是否已进入索引
```

`index/scenarios.json` 是生成物，不入库。每个节点的 `scenarios` 字段也由构建过程写入 `index/nodes.jsonl`，用于 MCP 与检索。

## 检索语义

MCP `search_nodes` 增加两个可选参数：

- `scenario`：场景 id；不传则全库检索。
- `strict`：`false`（默认）表示场景内节点加权、场景外仍可召回；`true` 表示只返回场景内节点，图扩展也只走场景内边。

```json
{"query": "RAG 怎么做", "top": 5, "scenario": "agent-dev"}
{"query": "Docker 命名空间", "top": 5, "scenario": "agent-dev", "strict": true}
```

## 当前试点

- `agent-dev`：一级场景，覆盖 Agent 循环与工具调用、RAG、模型接入与推理、后端服务、容器化与编码构建；排除预训练与分布式训练子树。当前 282 节点。
- `coding-agent`：`agent-dev` 的 `subset` 子场景，聚焦用 Agent 写代码、改代码、跑构建与测试，当前 16 节点。

两者是任务分类上的父子，不是知识节点上的父子；`coding-agent` 的节点全部包含在 `agent-dev` 内。边界可按实际检索效果继续调整。
