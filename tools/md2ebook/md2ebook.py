#!/usr/bin/env python3
"""md2ebook — 把一组 Markdown 章节转换成 EPUB 3 或 PDF。

只处理本地 Markdown；输入目录可以是一个普通 Markdown 书稿，也可以是
VuePress 风格的 docs/ 目录。默认从 README.md 的本地链接推断章节顺序，
没有链接时按文件名自然排序。

仅用于转换你拥有权利或已获授权的内容。
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlparse

import markdown
import yaml
from bs4 import BeautifulSoup
from xml.sax.saxutils import escape

MD_SUFFIXES = {".md", ".markdown"}
VOID_TAGS = {"br", "hr", "img", "meta", "link", "input", "area", "base", "col", "embed", "param", "source", "track", "wbr"}


@dataclass
class Meta:
    title: str = "Untitled"
    author: str = "Unknown"
    language: str = "zh-CN"
    publisher: str = ""
    date: str = ""
    identifier: str = ""
    cover: Path | None = None


@dataclass
class Chapter:
    source: Path
    title: str
    markdown: str
    html: str = ""
    filename: str = ""
    toc: list[tuple[int, str, str]] = field(default_factory=list)


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def natural_key(path: Path) -> list[object]:
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", str(path))]


def strip_front_matter(text: str) -> tuple[str, dict]:
    if not text.startswith("---"):
        return text, {}
    match = re.match(r"---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not match:
        return text, {}
    raw = match.group(1)
    try:
        data = yaml.safe_load(raw) or {}
    except Exception:
        data = {}
    return text[match.end():], data if isinstance(data, dict) else {}


def split_h1(text: str, fallback: str, front: dict) -> tuple[str, str]:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if re.match(r"^#\s+", line):
            title = line.lstrip("#").strip()
            del lines[index]
            # 移除 H1 后紧跟的空行，避免正文开头出现大段空白
            while index < len(lines) and not lines[index].strip():
                del lines[index]
            return title or fallback, "\n".join(lines)
    for key in ("title", "名称", "name"):
        if front.get(key):
            return str(front[key]), text
    return fallback, text


def parse_links(readme: Path) -> list[Path]:
    """从 README 中按出现顺序提取本地 Markdown 链接。"""
    text = readme.read_text(encoding="utf-8", errors="replace")
    links = re.findall(r"\[[^\]]*\]\(([^)]+)\)", text)
    result: list[Path] = []
    seen: set[Path] = set()
    for raw in links:
        target = raw.strip().split(" ", 1)[0]
        parsed = urlparse(target)
        if parsed.scheme or parsed.netloc or target.startswith("#"):
            continue
        path = (readme.parent / unquote(parsed.path)).resolve()
        if path.suffix.lower() in MD_SUFFIXES and path.is_file():
            if path not in seen:
                seen.add(path)
                result.append(path)
    return result


def discover_chapters(source: Path, order_file: Path | None, use_readme: bool) -> list[Path]:
    if order_file:
        base = order_file.parent
        paths: list[Path] = []
        for line in order_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            rel = line.split("|", 1)[0].strip()
            path = (base / rel).resolve() if not Path(rel).is_absolute() else Path(rel).resolve()
            if not path.is_file():
                raise FileNotFoundError(f"order file references missing file: {rel}")
            paths.append(path)
        return paths

    files = [p.resolve() for p in source.rglob("*") if p.is_file() and p.suffix.lower() in MD_SUFFIXES]
    files.sort(key=natural_key)
    if use_readme:
        for name in ("README.md", "readme.md", "index.md"):
            readme = source / name
            if readme.is_file():
                links = parse_links(readme)
                if links:
                    # README 只链接了部分章节时，把剩余章节按文件名顺序补在后面
                    seen = set(links)
                    extras = [p for p in files if p not in seen and p.name.lower() not in {"readme.md", "index.md"}]
                    return links + extras
    return files


def slugify(text: str, used: set[str]) -> str:
    base = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", text.strip().lower())
    base = re.sub(r"-+", "-", base).strip("-") or "section"
    candidate = base
    i = 2
    while candidate in used:
        candidate = f"{base}-{i}"
        i += 1
    used.add(candidate)
    return candidate


def fix_void_tags(html_text: str) -> str:
    # BeautifulSoup 通常已经输出自闭合标签；这里兜底处理裸 HTML 片段。
    for tag in VOID_TAGS:
        html_text = re.sub(rf"<{tag}([^>]*?)(?<!/)>", rf"<{tag}\1/>", html_text, flags=re.I)
    return html_text


def sanitize(soup: BeautifulSoup) -> None:
    for tag in soup.find_all(["script", "iframe", "object", "embed"]):
        tag.decompose()
    for tag in soup.find_all(True):
        for attr in list(tag.attrs):
            if attr.lower().startswith("on"):
                del tag[attr]


def render_markdown(chapter: Chapter, image_dir: Path, images: dict[str, Path],
                    chapter_map: dict[Path, str]) -> None:
    md = markdown.Markdown(extensions=["extra", "toc", "sane_lists"])
    raw_html = md.convert(chapter.markdown)
    soup = BeautifulSoup(raw_html, "html.parser")
    sanitize(soup)

    # 去掉 Markdown 自带的一级标题；如果 split_h1 没删掉，按标题匹配删除。
    first_h1 = soup.find("h1")
    if first_h1 and first_h1.get_text(strip=True) == chapter.title:
        first_h1.decompose()

    used_ids: set[str] = set()
    for heading in soup.find_all(["h2", "h3"]):
        text = heading.get_text(" ", strip=True)
        hid = heading.get("id") or slugify(text, used_ids)
        if hid in used_ids:
            hid = slugify(text, used_ids)
        heading["id"] = hid
        used_ids.add(hid)
        chapter.toc.append((int(heading.name[1]), text, hid))

    # 本地图片复制进 EPUB，远程图片保留 URL。
    image_dir.mkdir(parents=True, exist_ok=True)
    for img in soup.find_all("img"):
        src = img.get("src", "").strip()
        if not src or src.startswith(("http://", "https://", "data:", "//")):
            continue
        local = (chapter.source.parent / unquote(src)).resolve()
        if local.is_file():
            ext = local.suffix.lower() or ".jpg"
            name = f"img-{len(images) + 1:03d}{ext}"
            shutil.copyfile(local, image_dir / name)
            images[name] = local
            img["src"] = f"images/{name}"

    chapter.html = fix_void_tags(str(soup))


def rewrite_chapter_links(chapter: Chapter, chapter_map: dict[Path, str],
                          anchors: dict[Path, dict[str, str]]) -> None:
    """把所有章节渲染完、标题 id 确定后，再改写跨章节链接。"""
    if not chapter.html:
        return
    soup = BeautifulSoup(chapter.html, "html.parser")
    for anchor in soup.find_all("a"):
        href = anchor.get("href", "").strip()
        if not href or href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        parsed = urlparse(href)
        if not parsed.path.lower().endswith(tuple(MD_SUFFIXES)):
            continue
        target = (chapter.source.parent / unquote(parsed.path)).resolve()
        if target not in chapter_map:
            continue
        fragment = unquote(parsed.fragment)
        if fragment:
            fragment = anchors.get(target, {}).get(fragment, fragment)
        anchor["href"] = chapter_map[target] + (f"#{fragment}" if fragment else "")
    chapter.html = fix_void_tags(str(soup))


def chapter_xhtml(chapter: Chapter) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN">
<head>
  <meta charset="utf-8"/>
  <title>{escape(chapter.title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
  <section class="chapter">
    <h1 class="chapter-title">{escape(chapter.title)}</h1>
    {chapter.html}
  </section>
</body>
</html>
"""


def nav_xhtml(chapters: list[Chapter]) -> str:
    items = []
    for chapter in chapters:
        children = []
        for level, text, hid in chapter.toc:
            if level == 2:
                children.append(f'<li><a href="{chapter.filename}#{hid}">{escape(text)}</a></li>')
        child_html = f"<ol>{''.join(children)}</ol>" if children else ""
        items.append(f'<li><a href="{chapter.filename}">{escape(chapter.title)}</a>{child_html}</li>')
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="zh-CN">
<head><meta charset="utf-8"/><title>目录</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>目录</h1><ol>{''.join(items)}</ol></nav>
<nav epub:type="landmarks" hidden="hidden"><ol><li><a epub:type="bodymatter" href="{chapters[0].filename}">正文</a></li></ol></nav>
</body>
</html>
"""


def ncx_xml(chapters: list[Chapter], meta: Meta) -> str:
    points = []
    order = 1
    for chapter in chapters:
        points.append(
            f'<navPoint id="nav{order}" playOrder="{order}"><navLabel><text>{escape(chapter.title)}</text></navLabel>'
            f'<content src="{chapter.filename}"/></navPoint>'
        )
        order += 1
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="zh-CN">
<head>
  <meta name="dtb:uid" content="{escape(meta.identifier)}"/>
  <meta name="dtb:depth" content="1"/>
  <meta name="dtb:totalPageCount" content="0"/>
  <meta name="dtb:maxPageNumber" content="0"/>
</head>
<docTitle><text>{escape(meta.title)}</text></docTitle>
<navMap>{''.join(points)}</navMap>
</ncx>
"""


def content_opf(chapters: list[Chapter], meta: Meta, images: dict[str, Path], cover_name: str | None) -> str:
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    has_cover = bool(cover_name)
    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '<item id="css" href="style.css" media-type="text/css"/>',
    ]
    if has_cover:
        cover_media = mimetypes.guess_type(cover_name)[0] or "image/jpeg"
        manifest.append(f'<item id="cover-image" href="{cover_name}" media-type="{cover_media}" properties="cover-image"/>')
        manifest.append('<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>')
    for chapter in chapters:
        manifest.append(f'<item id="{chapter.filename[:-6]}" href="{chapter.filename}" media-type="application/xhtml+xml"/>')
    for name in images:
        media = mimetypes.guess_type(name)[0] or "image/jpeg"
        item_id = "img-" + re.sub(r"[^a-zA-Z0-9_-]", "-", Path(name).stem)
        manifest.append(f'<item id="{item_id}" href="images/{name}" media-type="{media}"/>')

    spine = []
    if has_cover:
        spine.append('<itemref idref="cover"/>')
    spine.append('<itemref idref="nav" linear="no"/>')
    for chapter in chapters:
        spine.append(f'<itemref idref="{chapter.filename[:-6]}"/>')

    cover_meta = '<meta name="cover" content="cover-image"/>' if has_cover else ""
    publisher = f"<dc:publisher>{escape(meta.publisher)}</dc:publisher>" if meta.publisher else ""
    date = f"<dc:date>{escape(meta.date)}</dc:date>" if meta.date else ""
    creator = f"<dc:creator>{escape(meta.author)}</dc:creator>" if meta.author else ""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="{escape(meta.language)}">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
  <dc:identifier id="bookid">{escape(meta.identifier)}</dc:identifier>
  <dc:title>{escape(meta.title)}</dc:title>
  {creator}
  {publisher}
  {date}
  <dc:language>{escape(meta.language)}</dc:language>
  {cover_meta}
  <meta property="dcterms:modified">{modified}</meta>
</metadata>
<manifest>{''.join(manifest)}</manifest>
<spine toc="ncx">{''.join(spine)}</spine>
</package>
"""


def container_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
"""


def cover_xhtml(cover_name: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN">
<head><meta charset="utf-8"/><title>封面</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body class="cover"><img src="{cover_name}" alt="封面"/></body>
</html>
"""


def css_text() -> str:
    return """
body { font-family: "Noto Serif CJK SC", "Songti SC", "SimSun", serif; line-height: 1.85; color: #1f2328; margin: 0 auto; max-width: 42em; padding: 2em 2.5em; }
h1, h2, h3 { font-family: "Noto Sans CJK SC", "PingFang SC", sans-serif; line-height: 1.35; }
h1.chapter-title { font-size: 1.9em; margin: 0.4em 0 1.2em; border-bottom: 2px solid #d0d7de; padding-bottom: 0.35em; }
h2 { font-size: 1.35em; margin-top: 1.8em; }
h3 { font-size: 1.12em; margin-top: 1.4em; }
p { margin: 0.75em 0; text-align: justify; }
code, pre { font-family: "Noto Sans Mono CJK SC", "Menlo", "Consolas", monospace; }
pre { background: #f6f8fa; border: 1px solid #d0d7de; padding: 0.85em; overflow-x: auto; white-space: pre-wrap; }
code { background: #f6f8fa; padding: 0.08em 0.25em; border-radius: 3px; }
pre code { background: transparent; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 0.92em; }
th, td { border: 1px solid #d0d7de; padding: 0.45em 0.6em; text-align: left; vertical-align: top; }
th { background: #f6f8fa; }
img { max-width: 100%; height: auto; }
blockquote { margin: 1em 0; padding: 0.2em 0.9em; border-left: 3px solid #8c959f; color: #57606a; background: #f6f8fa; }
a { color: #0969da; }
ul, ol { padding-left: 1.6em; }
li { margin: 0.35em 0; }
.cover { text-align: center; padding: 0; margin: 0; max-width: none; }
.cover img { max-width: 100%; max-height: 100vh; }
"""


def build_epub(chapters: list[Chapter], meta: Meta, output: Path, images: dict[str, Path],
               cover: Path | None) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    cover_name = None
    if cover:
        cover_name = "cover" + (cover.suffix.lower() or ".jpg")
    with zipfile.ZipFile(output, "w") as zf:
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml())
        zf.writestr("OEBPS/content.opf", content_opf(chapters, meta, images, cover_name))
        zf.writestr("OEBPS/nav.xhtml", nav_xhtml(chapters))
        zf.writestr("OEBPS/toc.ncx", ncx_xml(chapters, meta))
        zf.writestr("OEBPS/style.css", css_text())
        if cover and cover_name:
            zf.write(cover, f"OEBPS/{cover_name}")
            zf.writestr("OEBPS/cover.xhtml", cover_xhtml(cover_name))
        for chapter in chapters:
            zf.writestr(f"OEBPS/{chapter.filename}", chapter_xhtml(chapter))
        for name, src in images.items():
            zf.write(src, f"OEBPS/images/{name}")


def absolutize_markdown_images(text: str, base: Path) -> str:
    def repl(match: re.Match[str]) -> str:
        alt, target, tail = match.group(1), match.group(2), match.group(3) or ""
        parsed = urlparse(target)
        if parsed.scheme or parsed.netloc or target.startswith("data:"):
            return match.group(0)
        local = (base / unquote(parsed.path)).resolve()
        if local.is_file():
            return f"![{alt}]({local}{tail})"
        return match.group(0)
    return re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(\s+\"[^\"]*\")?\)", repl, text)


def build_pdf(chapters: list[Chapter], meta: Meta, output: Path, pdf_engine: str,
              cjk_font: str | None) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    combined = []
    for chapter in chapters:
        body = absolutize_markdown_images(chapter.markdown, chapter.source.parent)
        combined.append(f"# {chapter.title}\n\n{body}\n\n\\newpage\n")
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as fh:
        fh.write("\n".join(combined))
        temp_md = Path(fh.name)
    font = cjk_font or detect_cjk_font()
    cmd = [
        "pandoc", str(temp_md), "-o", str(output), "--pdf-engine", pdf_engine,
        "--toc", "--toc-depth=2", "--metadata", f"title={meta.title}",
        "--metadata", f"author={meta.author}", "--metadata", f"lang={meta.language}",
        "-V", "geometry:margin=2cm", "-V", "fontsize=11pt",
        "-V", "linkcolor=blue", "-V", "urlcolor=blue",
    ]
    if font:
        cmd += ["-V", f"CJKmainfont={font}", "-V", f"mainfont={font}"]
    try:
        subprocess.run(cmd, check=True)
    finally:
        temp_md.unlink(missing_ok=True)


def detect_cjk_font() -> str | None:
    try:
        out = subprocess.run(["fc-list", ":lang=zh", "family"], check=True,
                             capture_output=True, text=True).stdout
    except Exception:
        return None
    for candidate in ("Noto Sans CJK SC", "Noto Serif CJK SC", "Noto Sans CJK JP", "Droid Sans Fallback"):
        if candidate in out:
            return candidate
    first = next((line.split(",")[0].strip() for line in out.splitlines() if line.strip()), None)
    return first


def safe_filename(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|]+', "_", name).strip().strip(".")
    return name or "book"


def load_config(path: Path | None) -> dict:
    if not path:
        return {}
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    return data


def resolve_path(value: str | None, base: Path) -> Path | None:
    if not value:
        return None
    p = Path(value)
    return p if p.is_absolute() else (base / p).resolve()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert Markdown chapters to EPUB 3 / PDF.")
    parser.add_argument("--source", help="Markdown source directory (default: config directory)")
    parser.add_argument("--config", help="JSON config with title/author/order/cover/css")
    parser.add_argument("--order", help="text file with one Markdown path per line, optional |title")
    parser.add_argument("--no-readme-order", action="store_true", help="do not infer order from README links")
    parser.add_argument("--title", help="book title")
    parser.add_argument("--author", help="book author")
    parser.add_argument("--language", default=None, help="BCP 47 language tag, default zh-CN")
    parser.add_argument("--publisher", default=None)
    parser.add_argument("--date", default=None, help="publication date, e.g. 2026-12-03")
    parser.add_argument("--cover", help="cover image path")
    parser.add_argument("--output", help="output file; default: <source>/<title>.epub")
    parser.add_argument("--format", choices=("epub", "pdf", "both"), default="epub")
    parser.add_argument("--pdf-engine", default="xelatex")
    parser.add_argument("--cjk-font", default=None, help="CJK font family for PDF")
    parser.add_argument("--dry-run", action="store_true", help="print chapter order and exit")
    args = parser.parse_args(argv)

    config_path = Path(args.config).resolve() if args.config else None
    config = load_config(config_path)
    base = config_path.parent if config_path else Path.cwd()
    source = Path(args.source).resolve() if args.source else base
    if not source.is_dir():
        eprint(f"source directory not found: {source}")
        return 2

    title = args.title or config.get("title") or source.name
    author = args.author or config.get("author") or "Unknown"
    language = args.language or config.get("language") or "zh-CN"
    publisher = args.publisher if args.publisher is not None else config.get("publisher", "")
    date = args.date if args.date is not None else config.get("date", "")
    cover = resolve_path(args.cover or config.get("cover"), base)
    if cover and not cover.is_file():
        eprint(f"cover image not found: {cover}")
        return 2
    order_file = resolve_path(args.order or config.get("order"), base)
    output = Path(args.output).resolve() if args.output else source / f"{safe_filename(title)}.epub"

    try:
        paths = discover_chapters(source, order_file, not args.no_readme_order)
    except FileNotFoundError as exc:
        eprint(str(exc))
        return 2
    if not paths:
        eprint("no Markdown chapters found")
        return 2

    chapters: list[Chapter] = []
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="replace")
        text, front = strip_front_matter(text)
        chapter_title, body = split_h1(text, path.stem, front)
        chapters.append(Chapter(source=path, title=chapter_title, markdown=body))

    for index, chapter in enumerate(chapters, 1):
        chapter.filename = f"ch{index:03d}.xhtml"
    chapter_map = {chapter.source.resolve(): chapter.filename for chapter in chapters}

    images: dict[str, Path] = {}
    image_dir = Path(tempfile.mkdtemp(prefix="md2ebook-img-"))
    try:
        for chapter in chapters:
            render_markdown(chapter, image_dir, images, chapter_map)
        anchors: dict[Path, dict[str, str]] = {}
        for chapter in chapters:
            mapping = {}
            for _level, text, hid in chapter.toc:
                mapping[text] = hid
                mapping[slugify(text, set())] = hid
            anchors[chapter.source.resolve()] = mapping
        for chapter in chapters:
            rewrite_chapter_links(chapter, chapter_map, anchors)
    finally:
        # 图片在 build_epub 前还要用，这里不删；main 结束前统一清理。
        pass

    if args.dry_run:
        for chapter in chapters:
            print(f"{chapter.filename}\t{chapter.title}\t{chapter.source}")
        shutil.rmtree(image_dir, ignore_errors=True)
        return 0

    meta = Meta(
        title=title, author=author, language=language, publisher=publisher or "", date=date or "",
        identifier=f"urn:uuid:{uuid.uuid4()}", cover=cover,
    )

    try:
        if args.format in ("epub", "both"):
            if args.format == "both" and output.suffix.lower() == ".epub":
                epub_path = output
            elif args.format == "both":
                epub_path = output.with_suffix(".epub")
            else:
                epub_path = output if output.suffix.lower() == ".epub" else output.with_suffix(".epub")
            build_epub(chapters, meta, epub_path, images, cover)
            print(f"EPUB: {epub_path}  ({len(chapters)} chapters)")
        if args.format in ("pdf", "both"):
            pdf_path = output.with_suffix(".pdf") if args.format == "both" else (
                output if output.suffix.lower() == ".pdf" else output.with_suffix(".pdf")
            )
            build_pdf(chapters, meta, pdf_path, args.pdf_engine, args.cjk_font)
            print(f"PDF:  {pdf_path}  ({len(chapters)} chapters)")
    finally:
        shutil.rmtree(image_dir, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
