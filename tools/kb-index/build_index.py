#!/usr/bin/env python3
"""Generate index/nodes.jsonl, graph.json, aliases.json and fts.sqlite."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_index as ki


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the kb-tree search index")
    parser.add_argument("--repo", type=Path, default=ki.REPO)
    parser.add_argument("--tree", action="append", dest="trees", help="tree root, repeatable")
    parser.add_argument("--index-dir", type=Path, default=ki.DEFAULT_INDEX)
    parser.add_argument("--review", type=Path, default=ki.DEFAULT_REVIEW)
    parser.add_argument("--aliases", type=Path, default=ki.DEFAULT_ALIASES)
    parser.add_argument("--scenarios", type=Path, default=ki.DEFAULT_SCENARIOS)
    args = parser.parse_args()
    trees = args.trees or list(ki.DEFAULT_TREES)
    manifest = ki.build_index(args.repo, trees, args.index_dir, args.review, args.aliases, args.scenarios)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
