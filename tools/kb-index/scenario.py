#!/usr/bin/env python3
"""Validate and inspect horizontal knowledge scenarios.

Scenarios are stored in `scenarios/*.json` outside the knowledge trees. They
select node subtrees with include/exclude paths; the generated index in
`index/scenarios.json` holds the computed closure.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_index as ki  # noqa: E402


def node_paths(repo: Path) -> set[str]:
    review = repo / "skills/kb-tree/references/review-queue.json"
    return {n["path"] for n in ki.iter_nodes(repo, ki.DEFAULT_TREES, review)}


def print_scenarios(configs: list[dict], paths: set[str]) -> None:
    node_sets, _ = ki.scenario_node_sets(configs, paths)
    for config in configs:
        nodes = node_sets.get(config["id"], set())
        parent = f" parent={config['parent']}/{config['inherit']}" if config.get("parent") else ""
        print(f"{config['id']}\t{config['name']}\t{len(nodes)} nodes{parent}")
        print(f"  include: {', '.join(config['include'])}")
        if config["exclude"]:
            print(f"  exclude: {', '.join(config['exclude'])}")


def main() -> int:
    parser = argparse.ArgumentParser(description="kb-tree scenario configuration")
    parser.add_argument("action", choices=["check", "list", "show"], nargs="?", default="check")
    parser.add_argument("scenario_id", nargs="?")
    parser.add_argument("--repo", type=Path, default=ki.REPO)
    parser.add_argument("--scenarios", type=Path, default=ki.DEFAULT_SCENARIOS)
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    paths = node_paths(args.repo)
    configs, errors = ki.validate_scenarios(args.repo, args.scenarios, paths)
    if errors:
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        return 1

    node_sets, _ = ki.scenario_node_sets(configs, paths)
    if args.action == "check":
        if args.json:
            print(json.dumps([
                {
                    "id": c["id"],
                    "name": c["name"],
                    "parent": c.get("parent"),
                    "inherit": c.get("inherit"),
                    "node_count": len(node_sets.get(c["id"], set())),
                }
                for c in configs
            ], ensure_ascii=False, indent=2))
        else:
            print(f"scenarios: {len(configs)}")
            print_scenarios(configs, paths)
        return 0

    if args.action == "list":
        if args.json:
            print(json.dumps([
                {
                    "id": c["id"],
                    "name": c["name"],
                    "description": c["description"],
                    "parent": c.get("parent"),
                    "inherit": c.get("inherit"),
                    "node_count": len(node_sets.get(c["id"], set())),
                }
                for c in configs
            ], ensure_ascii=False, indent=2))
        else:
            print_scenarios(configs, paths)
        return 0

    if not args.scenario_id:
        print("show 需要场景 id", file=sys.stderr)
        return 2
    match = next((c for c in configs if c["id"] == args.scenario_id), None)
    if match is None:
        print(f"未知场景: {args.scenario_id}", file=sys.stderr)
        return 2
    nodes = sorted(node_sets.get(match["id"], set()))
    data = {**match, "node_count": len(nodes), "nodes": nodes}
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
