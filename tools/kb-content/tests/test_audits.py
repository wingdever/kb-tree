import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/kb-content"))
sys.path.insert(0, str(ROOT / "tools/kb-index"))
import tier_a_audit  # noqa: E402
import product_cards_audit  # noqa: E402
import stage4_audit  # noqa: E402
import table_audit  # noqa: E402


class ContentAuditTests(unittest.TestCase):
    def test_tier_a_is_complete(self):
        rows = tier_a_audit.audit(ROOT / "tools/kb-content/tier-a.csv", ROOT)
        self.assertEqual(len(rows), 40)
        self.assertEqual(len({r["path"] for r in rows}), 40)
        self.assertTrue(all(r.get("ok", False) for r in rows))
        self.assertEqual(sum(1 for r in rows if r.get("boundary")), 40)
        self.assertEqual(sum(1 for r in rows if r.get("sources")), 40)

    def test_product_card_schema(self):
        rows = product_cards_audit.audit(ROOT, ROOT / "skills/kb-tree/references/review-queue.json")
        self.assertEqual(len(rows), 20)
        self.assertTrue(all(r["schema_ok"] for r in rows))
        self.assertTrue(all(r["intro_ok"] for r in rows))
        self.assertTrue(all(r["sources"] for r in rows))
        self.assertTrue(all(r["review_section"] for r in rows))
        self.assertTrue(all(r["object_ok"] for r in rows))

    def test_stage4_queue_and_dates(self):
        report = stage4_audit.audit()
        self.assertGreaterEqual(report["total"], 30)
        self.assertLessEqual(report["total"], 50)
        self.assertEqual(report["dated"], report["total"])
        self.assertEqual(report["problems"], [])

    def test_no_table_over_externalization_limit(self):
        self.assertEqual(table_audit.audit(ROOT), [])


if __name__ == "__main__":
    unittest.main()
