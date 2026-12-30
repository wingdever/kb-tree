# 项目 Agent 指令

用户在本项目下提出知识类问题或明确要求新增、确认知识时，回答的同时须把问题与结论更新到知识树：新增或扩展对应节点正文，并把真实问法（含别名）写入该目录的 `questions.jsonl`。只口头回答不算完成。

## 节点附属文件

- `questions.jsonl`：每行一个 JSON 对象，含 `q`（自然语言问题）与 `section`（答案所在小节标题）；别名问法各占一行。
- `mysteries.jsonl`：每行一个 JSON 对象，含 `q` 与 `context`（查证情况简述）；挂在最相关节点目录内，没有明显相关节点时挂在 `gtrees/` 下最贴近的根节点。
- 写后运行 `python3 tools/kb-index/build_index.py` 刷新索引；`keywords.jsonl` 登记各小节的检索关键词并进入索引，`mysteries.jsonl` 暂不参与索引召回，未解之谜经节点路径读取。

方案或设计尚未拍板时，遵守共享规则，只讨论、不落盘；待用户明确确认后再补写。

巡检、安装依赖、提交确认等工程动作不产生新知识；若其结论影响基线或组织规则，同步更新相应文档。

节点组织、命名与附属文件规范见根 `README.md` 与 `skills/kb-tree-core/SKILL.md`、`skills/kb-tree-aux/SKILL.md`；构建与自检见 `skills/kb-tree-review/SKILL.md`。
