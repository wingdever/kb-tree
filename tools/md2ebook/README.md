# md2ebook

把一组 Markdown 章节转换成 EPUB 3 或 PDF，适合把已经拥有权利的书稿、内部文档、课程笔记做成可离线阅读的电子书。

> 这个工具只做格式转换，不授予任何内容版权。请只转换你本人创作、拥有版权，或已获得权利人授权的内容；不要把未授权的第三方图书全文打包分发。

## 依赖

- Python 3.10+
- `markdown`、`beautifulsoup4`、`PyYAML`
- PDF 需要 `pandoc` 和 `xelatex`（TeX Live），以及中文字体（推荐 Noto Sans/Serif CJK）

```bash
python3 -m pip install markdown beautifulsoup4 PyYAML
```

## 快速开始

最小用法：源目录里放若干 `.md`，直接生成 EPUB。

```bash
python3 tools/md2ebook/md2ebook.py \
  --source path/to/book \
  --title "书名" \
  --author "作者" \
  --output path/to/book.epub
```

生成 PDF：

```bash
python3 tools/md2ebook/md2ebook.py \
  --source path/to/book \
  --title "书名" \
  --author "作者" \
  --format pdf \
  --output path/to/book.pdf
```

同时生成两种格式：

```bash
python3 tools/md2ebook/md2ebook.py \
  --source path/to/book \
  --title "书名" \
  --format both \
  --output path/to/book
```

## 章节顺序

优先级从高到低：

1. `--order` 指定的顺序文件，一行一个 Markdown 路径，可写 `path/to/ch1.md|第一章`。
2. 源目录 `README.md` 里的本地 Markdown 链接，按链接出现顺序；未链接的章节按文件名自然排序补在后面。
3. 全部 `.md` 按路径自然排序。

自然排序会把 `ch2.md` 排在 `ch10.md` 前面，不需要手动补零。

## 配置文件

```json
{
  "title": "书名",
  "author": "作者",
  "language": "zh-CN",
  "publisher": "出版社",
  "date": "2026-12-03",
  "cover": "assets/cover.jpg",
  "order": "order.txt"
}
```

```bash
python3 tools/md2ebook/md2ebook.py --config book.json --source path/to/book
```

配置中的相对路径都相对于 `book.json` 所在目录。

## 支持的内容

- 一级标题自动作为章节标题；章节内的 H2/H3 进入 EPUB 目录。
- 表格、围栏代码块、列表、引用、脚注、图片。
- 本地图片会复制进 EPUB；远程图片保留 URL。
- 指向其他 `.md` 的链接会改写成 EPUB 内部链接。
- 可选封面；支持 JPG/PNG 等常见图片格式。
- 跳过 YAML front matter；如果正文没有 H1，可用 front matter 的 `title`/`名称`。

## 产物结构

EPUB 是标准 EPUB 3：

```text
mimetype
META-INF/container.xml
OEBPS/content.opf
OEBPS/nav.xhtml
OEBPS/toc.ncx
OEBPS/style.css
OEBPS/ch001.xhtml ...
OEBPS/images/...
```

`toc.ncx` 用于兼容较老的阅读器；`nav.xhtml` 是 EPUB 3 导航。

## 说明

- PDF 由 Pandoc + XeLaTeX 生成，中文排版依赖 `CJKmainfont`；可用 `--cjk-font` 指定。
- 如果本机没有 `fc-list`，PDF 可能找不到中文字体，需要手动传 `--cjk-font "Noto Serif CJK SC"`。
- EPUB 不嵌入字体，只声明字体族；阅读器没有对应字体时会回退。
- 这是通用工具，不会自动判断输入内容的版权状态。
