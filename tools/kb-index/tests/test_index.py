import json
import subprocess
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
        f'---\ndescription: "d"\n描述: "d"\nname: "{name}"\n名称: "{name}"\n---\n\n{body}\n',
        encoding="utf-8",
    )
    (d / "references.csv").write_text(
        f"name,url,note\n{name} 来源,https://example.com/{name.lower().replace(' ', '-')},\n",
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

    def test_keywords_jsonl_recall_and_staleness(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            agent = repo / "trees/demo/agent"
            (agent / "keywords.jsonl").write_text(
                '{"keywords": ["自主循环", "感知决策行动"], "section": "一句话定义"}\n',
                encoding="utf-8",
            )
            index = repo / "index"
            manifest = ki.build_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")
            nodes = ki.load_nodes(index)
            self.assertEqual(
                nodes["trees/demo/agent"]["keywords"],
                [{"keywords": ["自主循环", "感知决策行动"], "section": "一句话定义"}],
            )
            aliases = json.loads((index / "aliases.json").read_text(encoding="utf-8"))
            self.assertIn("trees/demo/agent", aliases["自主循环"])
            found = ki.search_index("自主循环", top=5, index_dir=index, expand=False)
            self.assertEqual(found[0]["path"], "trees/demo/agent")
            self.assertEqual(found[0]["matched_section"], "一句话定义")
            self.assertTrue(found[0]["keyword_hit"])
            body_only = ki.search_index("演示树", top=5, index_dir=index, expand=False)
            self.assertEqual(body_only[0]["path"], "trees/demo/demo")
            self.assertFalse(body_only[0]["keyword_hit"])
            self.assertTrue(ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")["ok"])
            (agent / "keywords.jsonl").write_text(
                (agent / "keywords.jsonl").read_text(encoding="utf-8") + '{"keywords": ["新词"], "section": "最小循环"}\n',
                encoding="utf-8",
            )
            stale = ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")
            self.assertFalse(stale["ok"])
            self.assertTrue(any("过期" in e for e in stale["errors"]))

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

    def test_scenario_closure_and_strict_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            scenario_dir = repo / "scenarios"
            scenario_dir.mkdir()
            (scenario_dir / "demo.json").write_text(json.dumps({
                "version": 1,
                "id": "demo",
                "name": "演示场景",
                "description": "只用于测试",
                "include": ["trees/demo/agent"],
                "exclude": ["trees/demo/agent/tool"],
            }), encoding="utf-8")
            index = repo / "index"
            manifest = ki.build_index(
                repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv", scenario_dir
            )
            self.assertEqual(manifest["scenario_count"], 1)
            scenario = json.loads((index / "scenarios.json").read_text(encoding="utf-8"))["scenarios"][0]
            self.assertEqual(scenario["node_count"], 1)
            self.assertEqual(scenario["nodes"], ["trees/demo/agent"])
            nodes = {
                json.loads(line)["path"]: json.loads(line)
                for line in (index / "nodes.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
            self.assertEqual(nodes["trees/demo/agent"]["scenarios"], ["demo"])
            self.assertEqual(nodes["trees/demo/agent/tool"]["scenarios"], [])
            strict = ki.search_index("外部世界", top=5, index_dir=index, scenario="demo", strict=True)
            self.assertEqual(strict, [])
            soft = ki.search_index("外部世界", top=5, index_dir=index, scenario="demo", strict=False)
            self.assertTrue(any(x["path"] == "trees/demo/agent/tool" for x in soft))
            result = ki.verify_index(
                repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv", scenario_dir
            )
            self.assertTrue(result["ok"])

    def test_scenario_parent_subset_and_extend(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            scenario_dir = repo / "scenarios"
            scenario_dir.mkdir()
            (scenario_dir / "base.json").write_text(json.dumps({
                "version": 1, "id": "base", "name": "基础", "description": "父场景",
                "include": ["trees/demo/agent"], "exclude": [],
            }), encoding="utf-8")
            (scenario_dir / "child.json").write_text(json.dumps({
                "version": 1, "id": "child", "name": "子场景", "description": "子集",
                "parent": "base", "inherit": "subset",
                "include": ["trees/demo/agent/tool"], "exclude": [],
            }), encoding="utf-8")
            (scenario_dir / "ext.json").write_text(json.dumps({
                "version": 1, "id": "ext", "name": "扩展", "description": "并集",
                "parent": "base", "inherit": "extend",
                "include": ["trees/demo/demo"], "exclude": [],
            }), encoding="utf-8")
            index = repo / "index"
            ki.build_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv", scenario_dir)
            scenario_doc = json.loads((index / "scenarios.json").read_text(encoding="utf-8"))
            counts = {s["id"]: s["node_count"] for s in scenario_doc["scenarios"]}
            self.assertEqual(counts, {"base": 2, "child": 1, "ext": 3})
            nodes = ki.load_nodes(index)
            self.assertEqual(nodes["trees/demo/agent/tool"]["scenarios"], ["base", "child", "ext"])
            self.assertEqual(nodes["trees/demo/demo"]["scenarios"], ["ext"])
            self.assertEqual(nodes["trees/demo/agent"]["scenarios"], ["base", "ext"])

    def test_seeds_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "trees/demo").mkdir(parents=True)
            write_node(repo, "trees/demo/parent", "Parent", "# Parent\n\n## 定义\n\n父节点。")
            write_node(repo / "trees", "seed", "Seed", "# Seed\n\n## 定义\n\n移出的节点。")
            parent = repo / "trees/demo/parent"
            (parent / "seeds.csv").write_text(
                "name,path,note\nSeed,trees/seed,移出为根\n", encoding="utf-8"
            )
            index = repo / "index"
            ki.build_index(
                repo, ["trees/demo", "trees/seed"], index,
                repo / "review.json", repo / "aliases.csv",
            )
            self.assertEqual(
                ki.load_nodes(index)["trees/demo/parent"]["seeds"],
                [{"name": "Seed", "path": "trees/seed", "note": "移出为根"}],
            )

    def test_tables_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "trees/demo").mkdir(parents=True)
            write_node(repo, "trees/demo/subject", "Subject", "# Subject\n\n## 定义\n\n主体。")
            write_node(repo / "tables", "demo-table", "Demo Table", "# Demo Table\n\n## 定义\n\n表。")
            subject = repo / "trees/demo/subject"
            (subject / "tables.csv").write_text(
                "name,path,note\nDemo Table,tables/demo-table,说明\n", encoding="utf-8"
            )
            index = repo / "index"
            ki.build_index(
                repo, ["trees/demo", "tables/demo-table"], index,
                repo / "review.json", repo / "aliases.csv",
            )
            self.assertEqual(
                ki.load_nodes(index)["trees/demo/subject"]["tables"],
                [{"name": "Demo Table", "path": "tables/demo-table", "note": "说明"}],
            )

    def test_child_order_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "trees/demo").mkdir(parents=True)
            (repo / "trees/demo/children.csv").write_text(
                "name,order\nearly,5\nlate,20\nplanned,1\nlater\n", encoding="utf-8"
            )
            write_node(repo, "trees/demo/early", "Early", "# Early\n\n## 用途\n\n早。")
            write_node(repo, "trees/demo/late", "Late", "# Late\n\n## 用途\n\n晚。")
            write_node(repo, "trees/demo/plain", "Plain", "# Plain\n\n## 用途\n\n默认。")
            index = repo / "index"
            ki.build_index(
                repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv"
            )
            nodes = ki.load_nodes(index)
            self.assertEqual(nodes["trees/demo/early"]["order"], 5)
            self.assertEqual(nodes["trees/demo/late"]["order"], 20)
            self.assertEqual(nodes["trees/demo/plain"]["order"], ki.DEFAULT_ORDER)
            self.assertFalse(any(n["path"] == "trees/demo/planned" for n in nodes.values()))

    def test_tree_structure_and_explore_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            (repo / "trees/demo/agent/keywords.jsonl").write_text(
                json.dumps({"section": "一句话定义", "keywords": ["自主循环"]}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            index = repo / "index"
            manifest = ki.build_index(
                repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv"
            )
            self.assertTrue(ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")["ok"])

            trees = ki.load_trees(index)
            self.assertEqual(trees["node_count"], 3)
            self.assertEqual(trees["source_hash"], manifest["source_hash"])
            roots = ki.tree_roots(index)
            self.assertEqual([r["path"] for r in roots], ["trees/demo/agent", "trees/demo/demo"])
            agent = ki.tree_children("trees/demo/agent", index)
            self.assertEqual([c["path"] for c in agent["children"]], ["trees/demo/agent/tool"])
            self.assertIn("自主循环", roots[0]["keywords"])
            self.assertEqual(roots[0]["questions"], ["Agent 是什么？"])

            content = ki.read_node_content("trees/demo/agent", section="一句话定义", index_dir=index, repo=repo)
            self.assertIn("Agent 是能观察", content["content"])
            self.assertNotIn("最小循环", content["content"])

            explore = ROOT / "tools/kb-index/explore.py"
            def cli(*args):
                return subprocess.run(
                    [sys.executable, str(explore), *args, "--index-dir", str(index)],
                    capture_output=True, text=True, check=False,
                )

            r = cli("roots")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual([x["path"] for x in json.loads(r.stdout)], ["trees/demo/agent", "trees/demo/demo"])
            r = cli("children", "trees/demo/agent")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["children"][0]["path"], "trees/demo/agent/tool")
            r = cli("read", "trees/demo/agent", "--section", "一句话定义", "--repo", str(repo))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Agent 是能观察", json.loads(r.stdout)["content"])
            r = cli("read", "../etc/passwd")
            self.assertNotEqual(r.returncode, 0)

            (index / "trees.json").write_text("{}", encoding="utf-8")
            self.assertFalse(ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")["ok"])

    def test_scenario_subset_rejects_node_outside_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            scenario_dir = repo / "scenarios"
            scenario_dir.mkdir()
            (scenario_dir / "base.json").write_text(json.dumps({
                "version": 1, "id": "base", "name": "基础", "description": "父场景",
                "include": ["trees/demo/agent"], "exclude": [],
            }), encoding="utf-8")
            (scenario_dir / "bad.json").write_text(json.dumps({
                "version": 1, "id": "bad", "name": "坏子场景", "description": "越界",
                "parent": "base", "include": ["trees/demo/demo"], "exclude": [],
            }), encoding="utf-8")
            configs, errors = ki.validate_scenarios(
                repo, scenario_dir, {"trees/demo/agent", "trees/demo/agent/tool", "trees/demo/demo"}
            )
            self.assertTrue(any("subset 子场景超出父场景" in e for e in errors))

    def test_scenario_parent_cycle_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            scenario_dir = repo / "scenarios"
            scenario_dir.mkdir()
            for sid, parent in (("a", "b"), ("b", "a")):
                (scenario_dir / f"{sid}.json").write_text(json.dumps({
                    "version": 1, "id": sid, "name": sid, "description": "循环测试",
                    "parent": parent, "include": ["trees/demo/agent"], "exclude": [],
                }), encoding="utf-8")
            configs, errors = ki.validate_scenarios(
                repo, scenario_dir, {"trees/demo/agent", "trees/demo/agent/tool", "trees/demo/demo"}
            )
            self.assertTrue(any("循环" in e for e in errors))

    def test_scenario_validation_rejects_bad_exclude(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            scenario_dir = repo / "scenarios"
            scenario_dir.mkdir()
            (scenario_dir / "bad.json").write_text(json.dumps({
                "version": 1,
                "id": "bad",
                "name": "坏场景",
                "description": "测试校验",
                "include": ["trees/demo/agent"],
                "exclude": ["trees/demo/demo"],
            }), encoding="utf-8")
            configs, errors = ki.validate_scenarios(
                repo, scenario_dir, {"trees/demo/agent", "trees/demo/agent/tool", "trees/demo/demo"}
            )
            self.assertEqual(len(configs), 1)
            self.assertTrue(any("不在任何 include 子树内" in e for e in errors))

    def test_lineage_split_from_is_indexed_and_searchable(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.make_repo(repo)
            lineage = {
                "parent": "trees/demo/demo",
                "relation": "instance-of",
                "reason": "演示子表从母表独立",
                "split_from": "trees/demo/demo",
            }
            (repo / "trees/demo/agent/lineage.json").write_text(
                json.dumps(lineage, ensure_ascii=False), encoding="utf-8"
            )
            index = repo / "index"
            manifest = ki.build_index(
                repo=repo,
                tree_roots=["trees/demo"],
                index_dir=index,
                review_path=repo / "review.json",
                aliases_path=repo / "aliases.csv",
            )
            self.assertEqual(manifest["edges"], 1)
            self.assertEqual(manifest["lineage_edges"], 1)
            graph = json.loads((index / "graph.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["lineage_edges"], [{
                "source": "trees/demo/agent",
                "relation": "split-from",
                "target": "trees/demo/demo",
                "status": "resolved",
                "reason": "演示子表从母表独立",
            }])
            nodes = {
                json.loads(line)["path"]: json.loads(line)
                for line in (index / "nodes.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
            self.assertEqual(nodes["trees/demo/agent"]["lineage"]["split_from"], "trees/demo/demo")
            self.assertIsNone(nodes["trees/demo/demo"]["lineage"])
            import sqlite3
            db = sqlite3.connect(index / "fts.sqlite")
            try:
                rows = db.execute("select source, relation, target from lineage").fetchall()
            finally:
                db.close()
            self.assertEqual(rows, [("trees/demo/agent", "split-from", "trees/demo/demo")])
            self.assertTrue(ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")["ok"])
            found = ki.search_index("Agent 是能观察", top=5, index_dir=index, expand=True)
            self.assertTrue(any(x["path"] == "trees/demo/demo" and x["via"] == "lineage" for x in found))

            lineage["reason"] = "改动后应触发索引过期"
            (repo / "trees/demo/agent/lineage.json").write_text(
                json.dumps(lineage, ensure_ascii=False), encoding="utf-8"
            )
            self.assertFalse(ki.verify_index(repo, ["trees/demo"], index, repo / "review.json", repo / "aliases.csv")["ok"])


if __name__ == "__main__":
    unittest.main()
