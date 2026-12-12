#!/usr/bin/env python3
"""检查知识节点的直接子节点数量。

默认阈值 12：超过阈值的节点应分组，或在 child-fanout-exceptions.json 登记例外并写明理由。
`tables/` 下的表是清单型对象集合，子节点数量不受阈值限制：表按条目平铺，按名查找比分组更直接。
只统计「目录 + 同名 md」的知识节点，不把普通文件夹、skills 或生成目录算成子节点。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_ROOTS = [
    "gtrees/formal-structure",
    "gtrees/physical-world",
    "gtrees/biological-world",
    "gtrees/agentive-perceptual-systems",
    "gtrees/human-society",
    "gtrees/engineered-artifacts",
    "gtrees/humanities-artifacts",
    "strees/software-engineering",
    "strees/agent-dev",
    "strees/rag",
    "strees/computer",
    "strees/model-engineering",
    "strees/web-crawler",
    "strees/android",
    "specs/deepseek-api",
]

# 清单型表不受子节点阈值约束：条目按名平铺，分组会打断按名检索。
EXEMPT_PREFIXES = ("tables/",)


def is_exempt(path: str) -> bool:
    return any(path == prefix.rstrip("/") or path.startswith(prefix) for prefix in EXEMPT_PREFIXES)
EXCEPTIONS = REPO / "skills/kb-tree/references/child-fanout-exceptions.json"


def rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return path.as_posix()


def is_node(path: Path) -> bool:
    return path.is_dir() and (path / f"{path.name}.md").exists()


def node_children(path: Path) -> list[Path]:
    return [
        child
        for child in sorted(path.iterdir())
        if child.is_dir() and is_node(child)
    ]


def load_exceptions(path: Path = EXCEPTIONS) -> dict:
    if not path.exists():
        return {"max_children": 12, "entries": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"例外文件不是合法 JSON: {exc}")
    if not isinstance(data, dict):
        raise SystemExit("例外文件必须是对象")
    return {
        "max_children": int(data.get("max_children", 12)),
        "entries": list(data.get("entries", [])),
    }


def collect(roots: list[Path]) -> list[dict]:
    out = []
    seen = set()

    def add(path: Path):
        if path.resolve() in seen:
            return
        if "skills" in path.parts or ".git" in path.parts:
            return
        if not is_node(path):
            return
        seen.add(path.resolve())
        children = node_children(path)
        if children:
            out.append({
                "path": rel(path),
                "count": len(children),
                "children": [rel(child) for child in children],
            })

    for root in roots:
        if not root.exists():
            continue
        add(root)
        for path in sorted(root.rglob("*")):
            if path.is_dir():
                add(path)
    return sorted(out, key=lambda x: (-x["count"], x["path"]))


def evaluate(items: list[dict], exceptions: dict, max_children: int, roots: list[Path] | None = None) -> dict:
    entries = {
        e.get("path"): e
        for e in exceptions.get("entries", [])
        if isinstance(e, dict) and e.get("path")
    }
    scope = [rel(r) for r in roots] if roots else None
    over = []
    stale = []
    for item in items:
        if is_exempt(item["path"]):
            continue
        limit = max_children
        if item["path"] in entries:
            limit = int(entries[item["path"]].get("max_children", limit))
        if item["count"] > limit:
            reason = entries.get(item["path"], {}).get("reason", "")
            over.append({**item, "limit": limit, "reason": reason})
    for path, entry in entries.items():
        if is_exempt(path):
            stale.append({"path": path, "reason": "tables 已统一豁免，无需单独登记"})
            continue
        if scope and not any(path == r or path.startswith(r + "/") for r in scope):
            continue
        if path not in {item["path"] for item in items}:
            stale.append({"path": path, "reason": entry.get("reason", "")})
    return {"max_children": max_children, "checked": len(items), "over": over, "stale": stale}


def render(result: dict, all_items: list[dict], show_all: bool) -> str:
    lines = [
        "# child fanout",
        "",
        f"阈值：{result['max_children']}；检查节点：{result['checked']}",
        "",
    ]
    if result["over"]:
        lines.append("## 超过阈值")
        for x in result["over"]:
            suffix = f"（例外上限 {x['limit']}：{x['reason']}）" if x["reason"] else ""
            lines.append(f"- {x['count']}  {x['path']}{suffix}")
    else:
        lines.append("## 超过阈值")
        lines.append("- 无")
    if result["stale"]:
        lines.append("")
        lines.append("## 失效例外")
        for x in result["stale"]:
            lines.append(f"- {x['path']}：{x['reason']}")
    if show_all:
        lines.extend(["", "## 全部节点（按子节点数排序）"])
        for x in all_items:
            lines.append(f"- {x['count']}  {x['path']}")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="检查知识节点的直接子节点数量")
    ap.add_argument("--tree", action="append", help="只检查指定树，可重复；默认全部知识树")
    ap.add_argument("--max-children", type=int, help="默认阈值，覆盖例外文件里的 max_children")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--all", action="store_true", help="同时列出所有节点的子节点数")
    ap.add_argument("--strict", action="store_true", help="有超限或失效例外时返回非零")
    args = ap.parse_args()

    roots = [Path(x) for x in (args.tree or DEFAULT_ROOTS)]
    roots = [p if p.is_absolute() else REPO / p for p in roots]
    exceptions = load_exceptions()
    threshold = args.max_children if args.max_children is not None else exceptions["max_children"]
    items = collect(roots)
    result = evaluate(items, exceptions, threshold, roots)
    if args.json:
        print(json.dumps({**result, "items": items}, ensure_ascii=False, indent=2))
    else:
        print(render(result, items, args.all), end="")
    if args.strict and (result["over"] or result["stale"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
