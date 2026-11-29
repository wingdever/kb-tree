import json
import re
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVAL = ROOT / "tools/kb-index/eval.jsonl"


class EvalSetTests(unittest.TestCase):
    def setUp(self):
        self.items = [json.loads(line) for line in EVAL.read_text(encoding="utf-8").splitlines() if line.strip()]

    def test_size_and_distribution(self):
        self.assertEqual(len(self.items), 55)
        self.assertEqual(Counter(x["type"] for x in self.items), {
            "entity": 22, "how-to": 16, "compare": 11, "troubleshooting": 6,
        })

    def test_ids_and_queries_unique(self):
        self.assertEqual(len({x["id"] for x in self.items}), len(self.items))
        self.assertEqual(len({x["query"] for x in self.items}), len(self.items))

    def test_paths_and_sections_exist(self):
        errors = []
        for item in self.items:
            md = next(Path(item["expected_path"]).glob("*.md"), None)
            if md is None:
                errors.append(f"{item['id']}: missing path {item['expected_path']}")
                continue
            heads = re.findall(r"^#{2,3}\s+(.+)$", md.read_text(encoding="utf-8"), re.M)
            if item["expected_section"] not in heads:
                errors.append(f"{item['id']}: missing section {item['expected_section']}")
            for near in item["acceptable_near"]:
                if next(Path(near).glob("*.md"), None) is None:
                    errors.append(f"{item['id']}: missing near {near}")
        self.assertEqual(errors, [])

    def test_shape(self):
        for item in self.items:
            self.assertIsInstance(item["must_cite"], bool)
            self.assertGreaterEqual(len(item["acceptable_near"]), 1)
            self.assertNotIn("#", item["expected_section"])


if __name__ == "__main__":
    unittest.main()
