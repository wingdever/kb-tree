#!/usr/bin/env python3
"""Evaluate retrieval against tools/kb-index/eval.jsonl."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_index as ki


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate kb-tree retrieval")
    parser.add_argument("--eval", type=Path, default=ki.REPO / "tools/kb-index/eval.jsonl")
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="exit 1 if recall < 0.85 or section hit < 0.70")
    parser.add_argument("--index-dir", type=Path, default=ki.DEFAULT_INDEX)
    args = parser.parse_args()
    result = ki.evaluate(args.eval, top=args.top, index_dir=args.index_dir)
    summary = {k: v for k, v in result.items() if k != "rows"}
    failures = [row for row in result["rows"] if not row["rank"] or not row["section_ok"]]
    if args.json:
        print(json.dumps({"summary": summary, "failures": [
            {"id": r["id"], "query": r["query"], "expected": r["expected"], "rank": r["rank"], "section_ok": r["section_ok"]}
            for r in failures
        ]}, ensure_ascii=False, indent=2))
    else:
        for key, value in summary.items():
            print(f"{key}: {value}")
        print(f"failures: {len(failures)}")
        for row in failures:
            print(f"- {row['id']} rank={row['rank']} section_ok={row['section_ok']} {row['query']}")
    if args.strict and (result["recall_at_k"] < 0.85 or result["section_hit_rate"] < 0.70):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
