# kb-mcp

只读 MCP 服务，把 `index/` 暴露给 agent。它不修改知识库；源文件变更后先运行 `tools/kb-index/build_index.py`。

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

## 资源

- `kb://stats`
- `kb://manifest`
- `kb://scenarios`

## 路径约定

节点路径用目录，如 `trees/career/resume`；也接受节点 md 路径，服务会自动归一到目录。

`search_nodes` 的场景参数：`{"query":"RAG 怎么做","scenario":"agent-dev","strict":false}`。`strict=false` 是场景内加权、场景外仍可召回；`strict=true` 只返回场景内节点。场景口径见 `scenarios/README.md`。

## 手工调试

```bash
printf '%s\n' \
'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"0"}}}' \
'{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"search_nodes","arguments":{"query":"简历怎么写","top":3}}}' \
| python3 tools/kb-mcp/server.py
```
