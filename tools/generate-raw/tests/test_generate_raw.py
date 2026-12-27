import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/generate-raw"))
import generate_raw as gr  # noqa: E402


class GenerateRawTests(unittest.TestCase):
    def test_manifest_is_valid(self):
        data = gr.load_manifest(gr.DEFAULT_MANIFEST)
        self.assertEqual(data["schema_version"], 1)
        self.assertGreaterEqual(len(data["items"]), 1)
        self.assertIn("raw/import-audit", data["private_paths"])
        for item in data["items"]:
            self.assertTrue(item["path"].startswith("raw/"))
            self.assertIn(item["verify"], {"sha256", "size", "none"})

    def test_vendor_manifest_is_valid(self):
        data = gr.load_manifest(ROOT / "web/vendor-manifest.json")
        self.assertEqual(data["root_prefix"], "web/web/vendor/")
        item = data["items"][0]
        self.assertEqual(item["id"], "mermaid")
        self.assertTrue(item["path"].startswith(data["root_prefix"]))
        self.assertEqual(item["verify"], "sha256")
        local = ROOT / item["path"]
        if local.exists():
            self.assertEqual(gr.sha256_file(local), item["sha256"])

    def test_root_prefix_manifest(self):
        manifest = {
            "schema_version": 1,
            "root_prefix": "web/web/vendor/",
            "items": [{
                "id": "lib",
                "path": "web/web/vendor/lib.js",
                "url": "https://example.com/lib.js",
                "kind": "http_file",
                "verify": "none",
            }],
        }
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "manifest.json"
            p.write_text(json.dumps(manifest), encoding="utf-8")
            data = gr.load_manifest(p)
            self.assertEqual(data["items"][0]["path"], "web/web/vendor/lib.js")
            manifest["items"][0]["path"] = "raw/lib.js"
            p.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(gr.ManifestError):
                gr.load_manifest(p)

    def test_check_item_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "raw/demo.bin"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"hello")
            item = {
                "id": "demo",
                "path": "raw/demo.bin",
                "verify": "sha256",
                "sha256": hashlib.sha256(b"hello").hexdigest(),
            }
            self.assertEqual(gr.check_item(item, root)[0], "ok")

    def test_check_item_sha_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "raw/demo.bin"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"hello")
            item = {
                "id": "demo",
                "path": "raw/demo.bin",
                "verify": "sha256",
                "sha256": "0" * 64,
            }
            self.assertEqual(gr.check_item(item, root)[0], "sha256-mismatch")

    def test_safe_rel_path_rejects_traversal(self):
        with self.assertRaises(gr.ManifestError):
            gr.safe_rel_path("raw/../secret", "path")
        with self.assertRaises(gr.ManifestError):
            gr.safe_rel_path("/tmp/x", "path")
        with self.assertRaises(gr.ManifestError):
            gr.safe_rel_path("not-raw/x", "path")

    def test_private_path_rejected(self):
        manifest = {
            "schema_version": 1,
            "private_paths": ["raw/import-audit"],
            "items": [{
                "id": "bad",
                "path": "raw/import-audit/x.csv",
                "url": "https://example.com/x",
                "kind": "http_file",
                "verify": "none",
            }],
        }
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "manifest.json"
            p.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(gr.ManifestError):
                gr.load_manifest(p)

    def test_extract_html_article(self):
        html = """
        <html><head><title>Demo</title><script>bad()</script></head>
        <body><article><h1>标题</h1><p>第一段</p><ul><li>条目</li></ul>
        <pre>code()</pre></article></body></html>
        """
        md = gr.extract_html_article(html, "https://example.com")
        try:
            import bs4  # noqa: F401
        except ImportError:
            # 无 beautifulsoup4 时按 README 约定退化为纯文本
            self.assertIn("Demo", md)
            self.assertIn("标题", md)
            self.assertIn("第一段", md)
            self.assertNotIn("bad()", md)
            return
        self.assertIn("# Demo", md)
        self.assertIn("# 标题", md)
        self.assertIn("第一段", md)
        self.assertIn("- 条目", md)
        self.assertIn("```\ncode()\n```", md)
        self.assertNotIn("bad()", md)


if __name__ == "__main__":
    unittest.main()
