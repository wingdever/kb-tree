# import-audit

只读盘点私有文档仓库，为迁移 kb-tree 生成候选台账。它不复制正文，不输出命中内容。

## 用法

在仓库根执行：

```bash
python3 tools/import-audit/import_audit.py \
  --source ~/Documents \
  --out raw/import-audit
```

输出到 `raw/import-audit/`（已被 `.gitignore` 忽略）：

- `inventory.csv`：全部 Markdown 的路径、字节数、SHA-256、front matter 状态、H2 数、隐私初判、质量档、处置建议。
- `privacy-hits.csv`：命中类别、行号、强度与命中片段哈希；不保存原文。
- `candidates.csv`：`candidate` 与 `review` 两类候选。
- `summary.json`：总量、处置分布、隐私类别分布。

## 判定口径

- `hard_exclude`：个人资料、规划、联系人、附件目录、自动索引。
- `review`：项目、政治组织、政府、个人生活、含敏感命中的技术文档。
- `low_risk`：通用技术目录。
- `stub`：`<=1KB`，默认不迁；`thin`：`<2KB` 或 H2 少于 2 个；`substantive`：`>=2KB` 且至少 2 个 H2；`deep`：`>=10KB`。

脚本只是初筛，不能替代人工复核。`privacy_hits` 里 `token` 这类弱命中可能是 LLM token、CSRF token 等技术词，需要看上下文判断。
