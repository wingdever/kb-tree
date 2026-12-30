#!/usr/bin/env python3
"""Explore the kb-tree hierarchy from the built index (JSON stdout)."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_index as ki


def main() -> int:
    parser = argparse.ArgumentParser(description="Explore kb-tree roots, children and node bodies")
    sub = parser.add_subparsers(dest="cmd", required=True)

    roots = sub.add_parser("roots", help="list tree roots")
    roots.add_argument("--index-dir", type=Path, default=ki.DEFAULT_INDEX)

    children = sub.add_parser("children", help="list one level of children for a node path")
    children.add_argument("path")
    children.add_argument("--index-dir", type=Path, default=ki.DEFAULT_INDEX)

    read = sub.add_parser("read", help="read a node's markdown, optionally one section")
    read.add_argument("path")
    read.add_argument("--section")
    read.add_argument("--index-dir", type=Path, default=ki.DEFAULT_INDEX)
    read.add_argument("--repo", type=Path, default=ki.REPO)

    args = parser.parse_args()
    try:
        if args.cmd == "roots":
            out = ki.tree_roots(args.index_dir)
        elif args.cmd == "children":
            out = ki.tree_children(args.path, args.index_dir)
        else:
            out = ki.read_node_content(args.path, args.section, args.index_dir, args.repo)
    except (ValueError, FileNotFoundError) as error:
        print(str(error), file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
