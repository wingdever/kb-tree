#!/usr/bin/env python3
"""Check that the generated index matches the current Markdown sources."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_index as ki


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify kb-tree index freshness")
    parser.add_argument("--repo", type=Path, default=ki.REPO)
    parser.add_argument("--tree", action="append", dest="trees")
    parser.add_argument("--index-dir", type=Path, default=ki.DEFAULT_INDEX)
    parser.add_argument("--review", type=Path, default=ki.DEFAULT_REVIEW)
    parser.add_argument("--aliases", type=Path, default=ki.DEFAULT_ALIASES)
    parser.add_argument("--scenarios", type=Path, default=ki.DEFAULT_SCENARIOS)
    args = parser.parse_args()
    trees = args.trees or list(ki.DEFAULT_TREES)
    result = ki.verify_index(args.repo, trees, args.index_dir, args.review, args.aliases, args.scenarios)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
