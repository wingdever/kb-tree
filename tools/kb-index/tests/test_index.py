import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/kb-index"))
import kb_index as ki  # noqa: E402


def write_node(root: Path, rel: str, name: str, body: str, links: str = "", questions: str = "", obj: dict | None = None):
    d = root / rel
    d.mkdir(parents=True)
    (d / f"{d.name}.md").write_text(
        f'---\ndescription: "d"\n描述: "d"\nname: "{name}"\n名称: "{name}"\n---\n\n{body}\n\n## 参考资料\n\n- https://example.com/{name.lower().replace(" ", "-")}\n',
        encoding="utf-8",
    )
    (d / "links.csv").write_text("term,target\n" + links, encoding="utf-8")
    if questions:
        (d / "questions.jsonl").write_text(questions, encoding="utf-8")
    if obj:
        (d / "object.json").write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


class IndexTests(unittest.TestCase):
    def make_repo(self, root: Path):
        tree = root / "trees/demo"
        write_node(
            root, "trees/demo/agent", "Agent",
            "# Agent\n\n## 一句话定义\n\nAgent 是能观察、决策并行动的循环。\n\n## 最小循环\n\n观察、思考、行动。",
            links="工具,trees/demo/agent/tool\n",
            questions='{"q": "Agent 是什么？", "section": "一句话定义", "aliases": ["Agent 定义"]}\n',
            obj={"realm": "symbolic", "kind": "event", "generality": "type", "canonical": "Agent", "volatility": "medium", "verify": "docs"},
        )
        write_node(
            root, "trees/demo/agent/tool", "Tool",
            "# Tool\n\n## 用途\n\n工具让 Agent 操作外部世界。",
        )
        write_node(root, "trees/demo/demo", "Demo", "# Demo\n\n## 范围\n\n演示树。")
        return tree

    def test_build_verify_query_and_graph(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            index = repo / "index"
            manifest = ki.build_index(
                repo=repo,
                tree_roots=["trees/demo"],
                index_dir=index,
                review_path=repo / "review.json",
                aliases_path=repo / "aliases.csv",
            )
            self.assertEqual(manifest["node_count"], 3)
            self.assertEqual(manifest["edges"], 1)
            self.assertEqual(manifest["schema_version"], 2)
            self.assertEqual(manifest["build_info"]["files_scanned"], 3)
            graph = json.loads((index / "graph.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["edges"][0]["status"], "resolved")
            self.assertFalse(graph["edges"][0]["cross_tree"])
            nodes = {
                json.loads(line)["path"]: json.loads(line)
                for line in (index / "nodes.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
            self.assertEqual(nodes["trees/demo/agent"]["sections"][0]["line"], 10)
            result = ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")
            self.assertTrue(result["ok"])
            found = ki.search_index("Agent 是什么？", top=5, index_dir=index, expand=True)
            self.assertEqual(found[0]["path"], "trees/demo/agent")
            self.assertEqual(found[0]["matched_section"], "一句话定义")
            self.assertTrue(any(x["path"] == "trees/demo/agent/tool" for x in found))

            aliases = json.loads((index / "aliases.json").read_text(encoding="utf-8"))
            self.assertIn("agent 定义", aliases)
            self.assertIn("trees/demo/agent", aliases["agent 定义"])

    def test_verify_detects_stale_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            index = repo / "index"
            ki.build_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")
            (repo / "trees/demo/agent/agent.md").write_text(
                (repo / "trees/demo/agent/agent.md").read_text(encoding="utf-8") + "\n追加\n",
                encoding="utf-8",
            )
            result = ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")
            self.assertFalse(result["ok"])
            self.assertTrue(any("过期" in e for e in result["errors"]))


if __name__ == "__main__":
    unittest.main()
