import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/kb-health"))
import child_fanout as cf  # noqa: E402


def node(path: Path):
    path.mkdir(parents=True, exist_ok=True)
    (path / f"{path.name}.md").write_text("# node\n", encoding="utf-8")


class ChildFanoutTests(unittest.TestCase):
    def test_counts_only_node_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            node(root)
            for name in ("a", "b", "c"):
                node(root / name)
            (root / "notes").mkdir()
            items = cf.collect([root])
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["count"], 3)

    def test_exception_raises_limit(self):
        item = [{"path": "trees/demo", "count": 15, "children": []}]
        exceptions = {
            "max_children": 12,
            "entries": [{"path": "trees/demo", "max_children": 15, "reason": "清单"}],
        }
        result = cf.evaluate(item, exceptions, 12)
        self.assertEqual(result["over"], [])

    def test_over_limit_and_stale(self):
        items = [{"path": "trees/demo", "count": 13, "children": []}]
        exceptions = {
            "max_children": 12,
            "entries": [{"path": "trees/gone", "max_children": 20, "reason": "旧"}],
        }
        result = cf.evaluate(items, exceptions, 12)
        self.assertEqual(len(result["over"]), 1)
        self.assertEqual(len(result["stale"]), 1)

    def test_tables_are_exempt(self):
        items = [
            {"path": "tables/demo", "count": 40, "children": []},
            {"path": "tables/demo/entry", "count": 13, "children": []},
        ]
        result = cf.evaluate(items, {"max_children": 12, "entries": []}, 12)
        self.assertEqual(result["over"], [])

    def test_stale_table_exception_is_reported(self):
        items = [{"path": "tables/demo", "count": 40, "children": []}]
        exceptions = {"max_children": 12, "entries": [{"path": "tables/old", "max_children": 20, "reason": "旧"}]}
        result = cf.evaluate(items, exceptions, 12)
        self.assertEqual([x["path"] for x in result["stale"]], ["tables/old"])


if __name__ == "__main__":
    unittest.main()
