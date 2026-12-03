# md2ebook 演示样章

这是一组用于验证 `tools/md2ebook` 排版效果的合成内容，不含任何第三方图书正文。

- `docs/`：三章 Markdown 源文
- `assets/`：封面与正文图片
- `out/demo.epub`：EPUB 3 产物
- `out/demo.pdf`：PDF 产物
- `out/preview/`：PDF 页面预览图

重新生成：

```bash
python3 tools/md2ebook/md2ebook.py \
  --source examples/md2ebook-demo \
  --title "Markdown 转电子书演示" \
  --author "kb-tree" \
  --publisher "本地演示" \
  --cover examples/md2ebook-demo/assets/cover.png \
  --format both \
  --output examples/md2ebook-demo/out/demo \
  --cjk-font "Noto Sans CJK SC"
```
