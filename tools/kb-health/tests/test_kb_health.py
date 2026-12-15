import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/kb-health"))
import kb_health as kh  # noqa: E402


def write_node(root: Path, rel: str, name: str, questions, links=None, obj=False):
    d = root / rel
    d.mkdir(parents=True)
    (d / f"{d.name}.md").write_text(
        f'---\ndescription: "d"\n描述: "d"\nname: "{name}"\n名称: "{name}"\n---\n\n# {name}\n\n## 定义\n\n内容\n',
        encoding="utf-8",
    )
    (d / "references.csv").write_text("name,url,note\n示例来源,https://example.com,\n", encoding="utf-8")
    (d / "questions.jsonl").write_text(
        "".join(json.dumps(q, ensure_ascii=False) + "\n" for q in questions), encoding="utf-8"
    )
    (d / "links.csv").write_text(
        "term,target\n" + "".join(f"{t},{g}\n" for t, g in (links or [])), encoding="utf-8"
    )
    if obj:
        (d / "object.json").write_text('{"realm":"symbolic","kind":"event","generality":"type","canonical":"x","volatility":"high","verify":"x"}', encoding="utf-8")


class KbHealthTests(unittest.TestCase):
    def test_analyze_nodes_and_graph(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "trees/demo"
            write_node(root, "demo", "Demo", [{"q": "a", "aliases": ["aa"]}, {"q": "b"}], [("子", str((root / "child").resolve()))], True)
            write_node(root, "child", "Demo", [{"q": "c", "aliases": ["cc"]}])
            write_node(root, "lonely", "Lonely", [{"q": "d"}])
            report = kh.analyze_nodes([root])
            self.assertEqual(report["totals"]["nodes"], 3)
            self.assertEqual(report["totals"]["links"], 1)
            self.assertEqual(report["totals"]["zero_in"], 2)
            self.assertEqual(report["totals"]["isolated"], 1)
            self.assertEqual(report["totals"]["duplicate_names"], 1)
            self.assertEqual(report["totals"]["questions"], 4)
            self.assertEqual(report["totals"]["question_aliases"], 2)

    def test_tree_root_is_exempt_from_isolated(self):
        """树根是入口，没有入边也不算“双向皆零”；子节点仍然要算。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "trees/demo"
            root.mkdir(parents=True)
            (root / "demo.md").write_text(
                '---\ndescription: "d"\n描述: "d"\nname: "Demo"\n名称: "Demo"\n---\n\n# Demo\n\n## 定义\n\n内容\n',
                encoding="utf-8",
            )
            (root / "references.csv").write_text("name,url,note\n", encoding="utf-8")
            (root / "questions.jsonl").write_text(json.dumps({"q": "a"}, ensure_ascii=False) + "\n", encoding="utf-8")
            (root / "links.csv").write_text("term,target\n", encoding="utf-8")
            write_node(root, "orphan", "Orphan", [{"q": "b"}])
            report = kh.analyze_nodes([root])
            self.assertEqual(report["totals"]["nodes"], 2)
            self.assertEqual(report["totals"]["zero_in"], 2)
            self.assertEqual(report["totals"]["isolated"], 1)
            self.assertEqual(report["totals"]["isolated_roots_exempt"], 1)
            self.assertEqual(report["problems"]["isolated_root_exempt"], [root.as_posix()])

    def test_core_metrics_empty_without_inbound(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "trees/demo"
            write_node(root, "a", "A", [{"q": "a", "aliases": ["aa"]}, {"q": "b", "aliases": ["bb"]}], [], True)
            write_node(root, "b", "B", [{"q": "c"}])
            report = kh.analyze_nodes([root])
            self.assertEqual(report["core"]["count"], 0)

    def test_review_overdue(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "trees/demo"
            write_node(root, "a", "A", [{"q": "a", "aliases": ["aa"]}])
            queue = Path(tmp) / "queue.json"
            queue.write_text(json.dumps({"entries": [
                {"path": "trees/demo/a", "label": "A", "next_review": "2020-01-01"},
                {"path": "trees/demo/a", "label": "A", "next_review": "2099-01-01"},
            ]}), encoding="utf-8")
            report = kh.analyze_nodes([root], today=dt.date(2026, 11, 29), review_path=queue)
            self.assertEqual(report["review"]["queue"], 2)
            self.assertEqual(report["review"]["overdue"], 1)

    def test_percentile(self):
        self.assertEqual(kh.percentile([], 0.9), 0.0)
        self.assertEqual(kh.percentile([1], 0.9), 1.0)
        self.assertEqual(kh.percentile([1, 2, 3, 4], 0.5), 2.5)


if __name__ == "__main__":
    unittest.main()
