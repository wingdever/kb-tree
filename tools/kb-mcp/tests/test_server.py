import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/kb-index"))
sys.path.insert(0, str(ROOT / "tools/kb-mcp"))
import kb_index as ki  # noqa: E402
import server as mcp  # noqa: E402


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


class MCPServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.index = self.repo / "index"
        write_node(
            self.repo, "trees/demo/agent", "Agent",
            "# Agent\n\n## 一句话定义\n\nAgent 是能观察、决策并行动的循环。\n\n## 最小循环\n\n观察、思考、行动。",
            links="工具,trees/demo/agent/tool\n",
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
        self.old = (mcp.REPO, mcp.TREES, mcp.INDEX_DIR, mcp.REVIEW, mcp.ALIASES, mcp._status_cache["data"])
        mcp.REPO = self.repo
        mcp.TREES = ["trees/demo"]
        mcp.INDEX_DIR = self.index
        mcp.REVIEW = self.repo / "review.json"
        mcp.ALIASES = self.repo / "aliases.csv"
        mcp._status_cache["data"] = None

    def tearDown(self):
        mcp.REPO, mcp.TREES, mcp.INDEX_DIR, mcp.REVIEW, mcp.ALIASES, mcp._status_cache["data"] = self.old
        self.tmp.cleanup()

    def test_search_get_and_graph(self):
        result = mcp.search_nodes({"query": "Agent 是什么？", "top": 3})
        self.assertEqual(result["results"][0]["path"], "trees/demo/agent")
        self.assertEqual(result["results"][0]["matched_section"], "一句话定义")

        node = mcp.get_node({"path": "trees/demo/agent/agent.md", "max_chars": 20})
        self.assertEqual(node["path"], "trees/demo/agent")
        self.assertEqual(len(node["body"]), 20)
        self.assertEqual(node["sections"][0]["line"], 10)

        links = mcp.get_links({"path": "trees/demo/agent"})
        self.assertEqual(links["out"][0]["target"], "trees/demo/agent/tool")
        backlinks = mcp.get_backlinks({"path": "trees/demo/agent/tool"})
        self.assertEqual(backlinks["backlinks"][0]["source"], "trees/demo/agent")

    def test_questions_stats_and_verify(self):
        questions = mcp.list_questions({"path": "trees/demo/agent"})
        self.assertEqual(questions["total"], 1)
        self.assertEqual(questions["items"][0]["q"], "Agent 是什么？")

        stats = mcp.stats({})
        self.assertEqual(stats["nodes"], 3)
        self.assertEqual(stats["questions"], 1)
        self.assertEqual(stats["edges"], 1)
        self.assertTrue(stats["index"]["ok"])

        self.assertTrue(mcp.call_tool("verify_index", {})["ok"])
        self.assertEqual(
            [t["name"] for t in mcp.TOOLS],
            ["search_nodes", "get_node", "get_links", "get_backlinks", "list_questions", "stats",
             "verify_index", "write_node", "write_node_file"],
        )

    def test_write_node_and_file(self):
        content = (
            '---\ndescription: "written"\n描述: "写入"\nname: "Written"\n名称: "写入节点"\n'
            '---\n\n# Written\n\n## 用途\n\n测试写入。'
        )
        res = mcp.write_node({"path": "trees/demo/written", "content": content})
        target = self.repo / "trees/demo/written/written.md"
        self.assertTrue(target.exists())
        self.assertEqual(target.read_text(encoding="utf-8"), content)
        self.assertEqual(res["written"]["path"], "trees/demo/written/written.md")

        res2 = mcp.write_node_file({
            "path": "trees/demo/written", "filename": "object.json", "content": '{"id":"w"}',
        })
        self.assertTrue((self.repo / "trees/demo/written/object.json").exists())
        self.assertFalse(res2["index"]["ok"])  # source changed, index is stale

        for bad in ("../evil", "trees/../evil"):
            with self.assertRaises(ValueError):
                mcp.write_node({"path": bad, "content": content})
        with self.assertRaises(ValueError):
            mcp.write_node_file({
                "path": "trees/demo/written", "filename": "../evil.md", "content": "x",
            })

    def test_scenario_search_and_stats(self):
        scenario_dir = self.repo / "scenarios"
        scenario_dir.mkdir()
        (scenario_dir / "demo.json").write_text(json.dumps({
            "version": 1,
            "id": "demo",
            "name": "演示场景",
            "description": "只用于测试",
            "include": ["trees/demo/agent"],
            "exclude": ["trees/demo/agent/tool"],
        }), encoding="utf-8")
        ki.build_index(
            repo=self.repo,
            tree_roots=["trees/demo"],
            index_dir=self.index,
            review_path=self.repo / "review.json",
            aliases_path=self.repo / "aliases.csv",
            scenarios_path=scenario_dir,
        )
        mcp._status_cache["data"] = None
        result = mcp.search_nodes({"query": "工具", "scenario": "demo", "strict": True})
        self.assertEqual(result["results"], [])
        node = mcp.get_node({"path": "trees/demo/agent"})
        self.assertEqual(node["scenarios"], ["demo"])
        stats = mcp.stats({})
        self.assertEqual(stats["scenarios"]["count"], 1)
        self.assertEqual(stats["scenarios"]["items"][0]["node_count"], 1)


if __name__ == "__main__":
    unittest.main()
