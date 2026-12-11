# Generate Raw

`raw/` 是本地研读层，已被 `.gitignore` 忽略。别人 clone 仓库后看不到它，也不应该从 Git 历史里拿到原文。这个目录提供一层“可重建”的公开清单：**清单进 Git，原文不进 Git；需要时从公开地址重新抓。**

## 它解决什么

- 公开 PDF、开源书、公开文章可以按图索骥地重新下载。
- 校验值能确认拿到的是同一份文件，而不是网页错误页或残缺下载。
- 私有内容（`raw/import-audit/`、个人笔记、账号、内部资料）明确排除，生成器不会碰。
- 版权边界清楚：`raw/` 只做本地研读，不因为能下载就获得再分发权。

## 用法

在仓库根执行：

```bash
# 看清单与本地状态
python3 tools/generate-raw/generate_raw.py list

# 校验本地 raw/ 是否完整、哈希是否对得上
python3 tools/generate-raw/generate_raw.py verify

# 补缺失文件；已存在且校验通过会跳过
python3 tools/generate-raw/generate_raw.py fetch --missing

# 只抓某一组
python3 tools/generate-raw/generate_raw.py fetch --collection agent-pdfs

# 只抓某一个
python3 tools/generate-raw/generate_raw.py fetch --only agent-pdfs/arxiv-react

# 强制重下（会覆盖本地同路径文件）
python3 tools/generate-raw/generate_raw.py fetch --force
```

`fetch` 默认只补缺失或校验失败的条目；`--dry-run` 只打印计划，不下载。大文件（如 100MB 的开源书）建议用 `--only` 单独抓。

## 清单结构

`manifest.json` 每个条目包含：

| 字段 | 含义 |
|---|---|
| `id` | 稳定标识，`fetch --only` 用 |
| `collection` | 分组，如 `agent-pdfs`、`agent-books` |
| `root_prefix` | 清单级路径前缀，默认 `raw/`；条目 `path` 必须位于该前缀下，例如 Web 前端依赖用 `web/web/vendor/` |
| `path` | 目标路径，必须在 `root_prefix` 下 |
| `url` | 公开 http/https 地址 |
| `kind` | `http_file` 或 `html_article` |
| `bytes` / `sha256` | 可选校验值；稳定文件用 sha256，GitHub archive 等不稳定文件用 `verify: none` |
| `verify` | `sha256` / `size` / `none` |
| `extract_markdown` | HTML 文章额外抽取的 Markdown 路径 |
| `extract_text` | PDF 额外抽取的文本路径（需要 `pdftotext`） |
| `license` / `note` | 版权说明与来源备注 |

`private_paths` 列出禁止生成的路径；目前是 `raw/import-audit`。脚本在加载清单时就会拒绝指向这些路径的条目。

## 新增一个公开 raw

1. 确认来源是公开可访问的 http/https 地址，不是登录页、搜索结果页或短链。
2. 下载到 `raw/` 下，计算 `sha256sum` 与字节数。
3. 在 `manifest.json` 的 `items` 里加一条，填 `id`、`collection`、`path`、`url`、`verify`、`license`、`note`。
4. 跑 `python3 tools/generate-raw/generate_raw.py verify`。
5. 只提交 `manifest.json` 与工具说明；`raw/` 本身不提交。

不适合放进来：

- 需要登录、付费墙、验证码才能拿到的内容。
- 盗版、未授权镜像、整本受版权保护的书。
- 个人笔记、内部资料、账号、密钥、客户数据。
- 时效性极强的额度/代理/优惠清单；除非逐项核验并标采集日期。

## 依赖

- 下载优先用 `curl`，没有则用 Python `urllib`。
- HTML 转 Markdown 优先用 `beautifulsoup4`，没有则退化为纯文本。
- PDF 文本抽取需要 `pdftotext`（poppler-utils）；没有该命令时，PDF 仍可下载，但 `extract_text` 会失败。

## 边界

生成器只负责“把公开地址抓回本地”，不负责判断内容是否可信、是否该进知识树。内容准入仍按 `skills/kb-tree/SKILL.md` 与迁移计划执行。
