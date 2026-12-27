#!/usr/bin/env python3
"""md2ebook 的最小回归测试：用合成内容验证 EPUB/PDF 产物。"""
import base64
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

TOOL = Path(__file__).with_name("md2ebook.py")
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAIAAABLbSncAAAAFUlEQVR4nGP8//8/AzbAhFV00EoAAFbUAw037MyjAAAAAElFTkSuQmCC"
)


class Md2EbookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="md2ebook-test-"))
        docs = self.tmp / "docs"
        assets = self.tmp / "assets"
        docs.mkdir()
        assets.mkdir()
        (assets / "pic.png").write_bytes(PNG)
        (self.tmp / "README.md").write_text(
            "# 测试书\n\n- [第一章](docs/01.md)\n- [第二章](docs/02.md)\n",
            encoding="utf-8",
        )
        (docs / "01.md").write_text(
            "# 第一章 开始\n\n这是**第一章**的正文。\n\n## 第一节\n\n- 条目一\n- 条目二\n\n"
            "| 名称 | 值 |\n|---|---|\n| A | 1 |\n| B | 2 |\n\n```python\nprint('hello')\n```\n",
            encoding="utf-8",
        )
        (docs / "02.md").write_text(
            "# 第二章 继续\n\n回到[第一章](01.md#第一节)。\n\n![示意图](../assets/pic.png)\n",
            encoding="utf-8",
        )

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, str(TOOL), "--source", str(self.tmp), "--title", "测试电子书",
             "--author", "测试作者", *args],
            check=True, capture_output=True, text=True,
        )

    def test_epub_structure_and_links(self):
        try:
            import markdown, bs4, yaml  # noqa: F401
        except ImportError as exc:
            self.skipTest(f"md2ebook 依赖未安装：{exc}（见 tools/md2ebook/README.md）")
        out = self.tmp / "out" / "book.epub"
        self.run_tool("--output", str(out))
        self.assertTrue(out.is_file())
        with zipfile.ZipFile(out) as zf:
            names = zf.namelist()
            self.assertEqual(names[0], "mimetype")
            self.assertEqual(zf.read("mimetype"), b"application/epub+zip")
            for name in ("META-INF/container.xml", "OEBPS/content.opf", "OEBPS/nav.xhtml",
                         "OEBPS/toc.ncx", "OEBPS/style.css", "OEBPS/ch001.xhtml",
                         "OEBPS/ch002.xhtml", "OEBPS/images/img-001.png"):
                self.assertIn(name, names)
            for name in names:
                if name.endswith((".xml", ".opf", ".xhtml", ".ncx")):
                    ET.fromstring(zf.read(name))
            nav = zf.read("OEBPS/nav.xhtml").decode("utf-8")
            self.assertIn("第一章 开始", nav)
            self.assertIn("第二章 继续", nav)
            self.assertIn("第一节", nav)
            chapter1 = zf.read("OEBPS/ch001.xhtml").decode("utf-8")
            chapter2 = zf.read("OEBPS/ch002.xhtml").decode("utf-8")
            self.assertIn("<table>", chapter1)
            self.assertIn("language-python", chapter1)
            hid = chapter1.split('<h2 id="', 1)[1].split('"', 1)[0]
            self.assertIn(f"ch001.xhtml#{hid}", chapter2)
            self.assertIn('src="images/img-001.png"', chapter2)

    def test_pdf_if_available(self):
        if not shutil.which("pandoc") or not shutil.which("xelatex"):
            self.skipTest("pandoc/xelatex not installed")
        out = self.tmp / "out" / "book.pdf"
        self.run_tool("--output", str(out), "--format", "pdf")
        self.assertTrue(out.is_file())
        info = subprocess.run(["pdfinfo", str(out)], capture_output=True, text=True, check=True).stdout
        self.assertRegex(info, r"Pages:\s+[1-9]")


if __name__ == "__main__":
    unittest.main()
