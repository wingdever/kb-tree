#!/usr/bin/env python3
"""Query the local kb-tree index."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_index as ki


def main() -> int:
    parser = argparse.ArgumentParser(description="Search kb-tree nodes")
    parser.add_argument("query", help="natural language query")
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--no-expand", action="store_true", help="disable 1-hop graph expansion")
    parser.add_argument("--scenario", help="限定或加权到场景 id，如 agent-dev")
    parser.add_argument("--strict", action="store_true", help="只返回场景内节点")
    parser.add_argument("--index-dir", type=Path, default=ki.DEFAULT_INDEX)
    args = parser.parse_args()
    results = ki.search_index(
        args.query,
        top=args.top,
        index_dir=args.index_dir,
        expand=not args.no_expand,
        scenario=args.scenario,
        strict=args.strict,
    )
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    for i, item in enumerate(results, 1):
        section = f"#{item['matched_section']}" if item["matched_section"] else ""
        print(f"{i}. {item['path']}{section}")
        print(f"   {item['title']}  score={item['score']} via={item['via']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
