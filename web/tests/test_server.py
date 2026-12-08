import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/kb-index"))
sys.path.insert(0, str(ROOT / "web"))
import kb_index as ki  # noqa: E402
import server as web  # noqa: E402


def write_node(root: Path, rel: str, name: str, body: str, links: str = "", questions: str = ""):
    d = root / rel
    d.mkdir(parents=True)
    (d / f"{d.name}.md").write_text(
        f'---\ndescription: "d"\n描述: "d"\nname: "{name}"\n名称: "{name}"\n---\n\n{body}\n',
        encoding="utf-8",
    )
    (d / "references.csv").write_text(
        f"name,url,note\n{name} 来源,https://example.com/{name.lower()},\n",
        encoding="utf-8",
    )
    (d / "links.csv").write_text("term,target\n" + links, encoding="utf-8")
    if questions:
        (d / "questions.jsonl").write_text(questions, encoding="utf-8")


class WebServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.index = self.repo / "index"
        write_node(
            self.repo, "trees/demo/agent", "Agent",
            "# Agent\n\n## 一句话定义\n\nAgent 是能观察、决策并行动的循环。\n\n## 最小循环\n\n观察、思考、行动。",
            links="工具,trees/demo/agent/tool\n缺失,trees/demo/missing\n",
            questions='{"q": "Agent 是什么？", "section": "一句话定义", "aliases": ["Agent 定义"]}\n',
        )
        write_node(self.repo, "trees/demo/agent/tool", "Tool", "# Tool\n\n## 用途\n\n工具让 Agent 操作外部世界。")
        write_node(self.repo, "trees/demo/demo", "Demo", "# Demo\n\n## 范围\n\n演示树。")
        ki.build_index(
            repo=self.repo,
            tree_roots=["trees/demo"],
            index_dir=self.index,
            review_path=self.repo / "review.json",
            aliases_path=self.repo / "aliases.csv",
        )
        self.old = (web.REPO, web.INDEX_DIR)
        web.REPO = self.repo
        web.INDEX_DIR = self.index

    def tearDown(self):
        web.REPO, web.INDEX_DIR = self.old
        self.tmp.cleanup()

    def test_api_functions(self):
        self.assertEqual(web.stats()["nodes"], 3)
        self.assertEqual(web.list_nodes()["count"], 3)
        tree = web.build_tree(web.load_nodes())
        self.assertEqual(tree["name"], "trees")
        self.assertEqual(tree["children"][0]["name"], "demo")
        self.assertEqual(tree["children"][0]["children"][0]["name"], "agent")

        results = web.search("Agent 是什么？", 5)["results"]
        self.assertEqual(results[0]["path"], "trees/demo/agent")
        self.assertEqual(results[0]["matched_section"], "一句话定义")

        node = web.node_detail("trees/demo/agent/agent.md")
        self.assertIn("观察、决策并行动", node["body"])
        self.assertEqual(node["sections"][0]["line"], 10)
        self.assertEqual(node["links"][0]["target"], "trees/demo/agent/tool")
        self.assertEqual(web.orphans()["count"], 2)
        self.assertEqual(web.broken()["count"], 1)

    def test_http_api(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        try:
            with urllib.request.urlopen(f"{base}/") as resp:
                self.assertIn("kb-tree", resp.read().decode("utf-8"))
            with urllib.request.urlopen(f"{base}/api/stats") as resp:
                self.assertEqual(json.loads(resp.read())["nodes"], 3)
            with urllib.request.urlopen(f"{base}/api/search?q=Agent%20%E6%98%AF%E4%BB%80%E4%B9%88") as resp:
                self.assertEqual(json.loads(resp.read())["results"][0]["path"], "trees/demo/agent")
            with urllib.request.urlopen(f"{base}/api/list") as resp:
                self.assertEqual(json.loads(resp.read())["count"], 3)
            with urllib.request.urlopen(f"{base}/api/orphans") as resp:
                self.assertEqual(json.loads(resp.read())["count"], 2)
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main()
