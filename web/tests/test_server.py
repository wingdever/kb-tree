import http.client
import http.server
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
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


class FakeAgentHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _json(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/v1/kb-answer/runs/7":
            self._json(200, {"runId": 7, "status": "succeeded", "nodes": [{"nodeId": "s", "status": "succeeded"}]})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
        q = payload.get("q", "")
        if q == "timeout":
            self._json(504, {"error": "request timed out"})
            return
        self._json(200, {"answer": "ans:" + q, "followUps": ["more?"], "usedPoints": ["gtrees/demo/agent"], "runId": 7})


class WebServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.index = self.repo / "index"
        write_node(
            self.repo, "gtrees/demo/agent", "Agent",
            "# Agent\n\n## 一句话定义\n\nAgent 是能观察、决策并行动的循环。\n\n## 最小循环\n\n观察、思考、行动。",
            links="工具,gtrees/demo/agent/tool\n缺失,gtrees/demo/missing\n",
            questions='{"q": "Agent 是什么？", "section": "一句话定义", "aliases": ["Agent 定义"]}\n',
        )
        write_node(self.repo, "gtrees/demo/agent/tool", "Tool", "# Tool\n\n## 用途\n\n工具让 Agent 操作外部世界。")
        write_node(self.repo, "gtrees/demo/demo", "Demo", "# Demo\n\n## 范围\n\n演示树。")
        ki.build_index(
            repo=self.repo,
            tree_roots=["gtrees/demo"],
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
        self.assertEqual(results[0]["path"], "gtrees/demo/agent")
        self.assertEqual(results[0]["matched_section"], "一句话定义")

        node = web.node_detail("gtrees/demo/agent/agent.md")
        self.assertIn("观察、决策并行动", node["body"])
        self.assertEqual(node["sections"][0]["line"], 10)
        self.assertEqual(node["links"][0]["target"], "gtrees/demo/agent/tool")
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
                self.assertEqual(json.loads(resp.read())["results"][0]["path"], "gtrees/demo/agent")
            with urllib.request.urlopen(f"{base}/api/list") as resp:
                self.assertEqual(json.loads(resp.read())["count"], 3)
            with urllib.request.urlopen(f"{base}/api/orphans") as resp:
                self.assertEqual(json.loads(resp.read())["count"], 2)
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_save_node_body(self):
        path = "gtrees/demo/agent"
        new_body = "# Agent\n\n## 更新\n\n新的正文。"
        result = web.save_node_body(path, new_body)
        self.assertEqual(result["path"], path)
        md_path = ki.node_md(web.REPO / path)
        text = md_path.read_text(encoding="utf-8")
        self.assertTrue(text.startswith('---\ndescription: "d"'))
        self.assertIn(new_body, text)
        self.assertEqual(web.node_detail(path)["body"], new_body)
        with self.assertRaises(ValueError):
            web.save_node_body("gtrees/demo/not-exist", "x")
        with self.assertRaises(ValueError):
            web.save_node_body(path, 123)

    def test_http_write_and_assets(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        try:
            payload = json.dumps({
                "path": "gtrees/demo/agent",
                "body": "# Agent\n\n写回测试。",
            }).encode("utf-8")
            req = urllib.request.Request(
                f"{base}/api/node", data=payload,
                headers={"Content-Type": "application/json"}, method="POST",
            )
            with urllib.request.urlopen(req) as resp:
                self.assertEqual(json.loads(resp.read())["path"], "gtrees/demo/agent")
            body = ki.node_md(web.REPO / "gtrees/demo/agent").read_text(encoding="utf-8")
            self.assertIn("写回测试。", body)
            self.assertTrue(body.startswith('---\ndescription: "d"'))

            conn = http.client.HTTPConnection("127.0.0.1", httpd.server_address[1], timeout=5)
            conn.request(
                "POST", "/api/node",
                body=json.dumps({"path": "nope", "body": "x"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            bad_resp = conn.getresponse()
            self.assertEqual(bad_resp.status, 400)
            bad_resp.read()
            conn.close()

            # 前端依赖不入库，未拉取时按 README 的约定返回 404，页面回退为「查看源码」
            old_static = web.STATIC_DIR
            web.STATIC_DIR = self.repo / "web" / "web"
            try:
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(f"{base}/vendor/mermaid.min.js")
                self.assertEqual(ctx.exception.code, 404)
                ctx.exception.close()
            finally:
                web.STATIC_DIR = old_static
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_order_sorting(self):
        write_node(self.repo, "gtrees/demo/agent/extra", "Extra", "# Extra\n\n## 用途\n\n额外。")
        (self.repo / "gtrees/demo/children.csv").write_text("name,order\nagent,20\ndemo,10\n", encoding="utf-8")
        (self.repo / "gtrees/demo/agent/children.csv").write_text("name,order\nextra,5\n", encoding="utf-8")
        ki.build_index(
            repo=self.repo,
            tree_roots=["gtrees/demo"],
            index_dir=self.index,
            review_path=self.repo / "review.json",
            aliases_path=self.repo / "aliases.csv",
        )
        tree = web.build_tree(web.load_nodes())
        self.assertEqual([c["name"] for c in tree["children"][0]["children"]], ["demo", "agent"])
        data = web.hierarchy("gtrees/demo/agent")
        self.assertEqual([x["path"] for x in data["children"]], ["gtrees/demo/agent/extra", "gtrees/demo/agent/tool"])
        self.assertEqual(data["children"][0]["order"], 5)

    def test_leaf_ancestor_layers(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            index = repo / "index"
            write_node(repo, "gtrees/demo", "Root", "# Root\n\n## 用途\n\n根。")
            write_node(repo, "gtrees/demo/agent", "Agent", "# Agent\n\n## 用途\n\n主体。")
            write_node(repo, "gtrees/demo/agent/tool", "Tool", "# Tool\n\n## 用途\n\n工具。")
            write_node(repo, "gtrees/demo/demo", "Demo", "# Demo\n\n## 用途\n\n演示。")
            write_node(repo, "trees/other", "Other", "# Other\n\n## 用途\n\n另一根。")
            write_node(repo, "trees/other/x", "X", "# X\n\n## 用途\n\n子节点。")
            ki.build_index(
                repo=repo, tree_roots=["gtrees/demo", "trees/other"], index_dir=index,
                review_path=repo / "review.json", aliases_path=repo / "aliases.csv",
            )
            old = (web.REPO, web.INDEX_DIR)
            web.REPO, web.INDEX_DIR = repo, index
            try:
                deep = web.hierarchy("gtrees/demo/agent/tool")
                self.assertEqual(deep["grandparent"]["path"], "gtrees/demo")
                self.assertEqual([s["path"] for s in deep["great_uncles"]], ["trees/other"])
                shallow = web.hierarchy("gtrees/demo/demo")
                self.assertIsNone(shallow["grandparent"])
                self.assertEqual(shallow["great_uncles"], [])
            finally:
                web.REPO, web.INDEX_DIR = old

    def test_declared_children(self):
        (self.repo / "gtrees/demo/agent/children.csv").write_text(
            "name,order\ntool,10\nfuture,20\n", encoding="utf-8"
        )
        ki.build_index(
            repo=self.repo,
            tree_roots=["gtrees/demo"],
            index_dir=self.index,
            review_path=self.repo / "review.json",
            aliases_path=self.repo / "aliases.csv",
        )
        items = web.hierarchy("gtrees/demo/agent")["declared_children"]
        self.assertEqual(
            [(i["name"], i["order"], i["built"]) for i in items],
            [("tool", 10, True), ("future", 20, False)],
        )

    def test_root_order(self):
        write_node(self.repo, "gtrees/zzz", "Zed", "# Zed\n\n## 用途\n\n测试。")
        write_node(self.repo, "gtrees/aaa", "Alpha", "# Alpha\n\n## 用途\n\n测试。")
        (self.repo / "gtrees/children.csv").write_text("name,order\nzzz,5\naaa,20\n", encoding="utf-8")
        ki.build_index(
            repo=self.repo,
            tree_roots=["gtrees/aaa", "gtrees/zzz"],
            index_dir=self.index,
            review_path=self.repo / "review.json",
            aliases_path=self.repo / "aliases.csv",
        )
        root_data = web.hierarchy()
        self.assertEqual([r["path"] for r in root_data["roots"]], ["gtrees/zzz", "gtrees/aaa"])
        self.assertEqual(root_data["tables"], [])
        self.assertEqual(root_data["specs"], [])

    def test_kb_answer_proxy(self):
        fake = ThreadingHTTPServer(("127.0.0.1", 0), FakeAgentHandler)
        threading.Thread(target=fake.serve_forever, daemon=True).start()
        cfg = self.repo / "kb-service.json"
        base_cfg = {
            "enabled": True, "host": "127.0.0.1", "port": fake.server_address[1],
            "queueLimit": 4, "queueWaitMs": 1000, "requestTimeoutMs": 5000,
        }
        cfg.write_text(json.dumps(base_cfg), encoding="utf-8")
        old = web.AGENT_CONFIG
        web.AGENT_CONFIG = cfg
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{httpd.server_address[1]}"

        def post(payload):
            conn = http.client.HTTPConnection("127.0.0.1", httpd.server_address[1], timeout=10)
            conn.request(
                "POST", "/api/kb-answer",
                body=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            resp = conn.getresponse()
            data = json.loads(resp.read())
            conn.close()
            return resp.status, data

        def get(path):
            conn = http.client.HTTPConnection("127.0.0.1", httpd.server_address[1], timeout=10)
            conn.request("GET", path)
            resp = conn.getresponse()
            data = json.loads(resp.read())
            conn.close()
            return resp.status, data

        try:
            status, data = post({"q": "  Agent?  "})
            self.assertEqual(status, 200)
            self.assertEqual(data["answer"], "ans:Agent?")
            self.assertEqual(data["usedPoints"], ["gtrees/demo/agent"])
            self.assertEqual(data["runId"], 7)

            status, trace = get("/api/kb-answer/run?runId=7")
            self.assertEqual(status, 200)
            self.assertEqual(trace["nodes"][0]["nodeId"], "s")

            status, data = post({"q": ""})
            self.assertEqual(status, 400)
            status, data = get("/api/kb-answer/run?runId=abc")
            self.assertEqual(status, 400)

            status, data = post({"q": "timeout"})
            self.assertEqual(status, 504)
            self.assertEqual(data["error"], "request timed out")

            cfg.write_text(json.dumps({**base_cfg, "enabled": False}), encoding="utf-8")
            status, data = post({"q": "Agent?"})
            self.assertEqual(status, 503)
            cfg.write_text(json.dumps({**base_cfg, "host": "0.0.0.0"}), encoding="utf-8")
            status, data = post({"q": "Agent?"})
            self.assertEqual(status, 503)
        finally:
            web.AGENT_CONFIG = old
            httpd.shutdown()
            httpd.server_close()
            fake.shutdown()
            fake.server_close()


if __name__ == "__main__":
    unittest.main()
