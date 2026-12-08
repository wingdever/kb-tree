# kb-mcp

读写 MCP 服务：读走 `index/`，写直接落节点文件。写入只做原子替换，不校验知识规范（四字段 front matter、命名、lint 由 agent 按 `skills/kb-tree` 构造并在写后执行）。源文件变更后索引过期，需运行 `tools/kb-index/build_index.py` 重建。

## 启动

```bash
python3 tools/kb-mcp/server.py
```

stdio 传输。MCP 客户端配置示例：

```jsonc
{
  "mcpServers": {
    "kb-tree": {
      "command": "python3",
      "args": ["/home/user/Doubao/chats/38456041389940994/kb-tree/tools/kb-mcp/server.py"],
      "cwd": "/home/user/Doubao/chats/38456041389940994/kb-tree"
    }
  }
}
```

启动时会校验索引；索引过期不会阻塞读取，但 `stats` 和 `search_nodes` 会带 `index.ok=false` 与错误原因。

## 工具

| 工具 | 作用 |
|---|---|
| `search_nodes` | 自然语言检索；返回路径、标题、命中章节、来源、场景归属、索引状态；可传 `scenario` 与 `strict` |
| `get_node` | 读取 front matter、正文、章节（带行号）、问题、出链/反链、object、清单与场景归属 |
| `get_links` | 出链与未解析链接（缺失目标/自指） |
| `get_backlinks` | 反链 |
| `list_questions` | 按节点或全库列问题夹具 |
| `stats` | 节点、问题、links、图边、object 覆盖率、清单文件、场景、索引新鲜度 |
| `verify_index` | 强制校验索引是否与源文件、场景配置一致 |
| `write_node` | 创建或替换节点 md（目录 + 同名 md）；原子写，只校验路径安全 |
| `write_node_file` | 创建或替换节点内辅助文件：`object.json`、`links.csv`、`<node>.list.csv` |

写入工具的路径必须在 `trees/` 下，且符合 kebab-case 短名；越界与非法文件名直接拒绝。
写后返回的 `index.ok=false` 是预期信号：按 `skills/kb-tree` 跑 lint 并重建索引。

## 资源

- `kb://stats`
- `kb://manifest`
- `kb://scenarios`

## 路径约定

节点路径用目录，如 `trees/human-society/economic-system/economic-resources/spatial-resources/niche-space/institutional-niche/career/resume`；也接受节点 md 路径，服务会自动归一到目录。

`search_nodes` 的场景参数：`{"query":"RAG 怎么做","scenario":"agent-dev","strict":false}`。`strict=false` 是场景内加权、场景外仍可召回；`strict=true` 只返回场景内节点。场景口径见 `scenarios/README.md`。

## 手工调试

```bash
printf '%s\n' \
'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"0"}}}' \
'{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"search_nodes","arguments":{"query":"简历怎么写","top":3}}}' \
| python3 tools/kb-mcp/server.py
```
