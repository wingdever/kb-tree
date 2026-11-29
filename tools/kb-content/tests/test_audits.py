import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/kb-content"))
sys.path.insert(0, str(ROOT / "tools/kb-index"))
import tier_a_audit  # noqa: E402
import product_cards_audit  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
