#!/usr/bin/env python3
"""Find Markdown tables large enough to externalize into .list.csv."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LIMIT = 30
SEPARATOR_RE = re.compile(r"^\|[\s:|-]+\|$")


def table_rows(md_path: Path) -> list[dict]:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    tables = []
    block = []
    start = 0
    in_code = False
    for lineno, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if stripped.startswith("|"):
            if not block:
                start = lineno
            block.append(stripped)
            continue
        if block:
            tables.append(_count(block, start))
            block = []
    if block:
        tables.append(_count(block, start))
    return tables


def _count(block: list[str], start: int) -> dict:
    header = block[0] if block else ""
    data = [
        row for row in block[1:]
        if not SEPARATOR_RE.match(row)
    ]
    return {
        "line": start,
        "header": header,
        "rows": len(data),
    }


# 旧版只扫 trees/，目录改名后一直返回空；现在按四类知识根扫。
KNOWLEDGE_ROOTS = ("gtrees", "strees", "tables", "specs")
# tables/ 根页的索引表就是表的目录本身，拆进 list.csv 反而失去可读性。
EXEMPT_PREFIXES = ("tables/",)


def is_exempt(rel: str) -> bool:
    return any(rel.startswith(prefix) for prefix in EXEMPT_PREFIXES)


def audit(root: Path = ROOT, limit: int = DEFAULT_LIMIT) -> list[dict]:
    rows = []
    candidates = [md for top in KNOWLEDGE_ROOTS for md in (root / top).rglob("*.md")]
    for md in sorted(candidates):
        rel = md.relative_to(root).as_posix()
        if is_exempt(rel):
            continue
        for table in table_rows(md):
            if table["rows"] > limit:
                rows.append({
                    "path": md.relative_to(root).as_posix(),
                    **table,
                })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit large Markdown tables")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args()
    rows = audit(ROOT, args.limit)
    if args.json:
        print(json.dumps({"limit": args.limit, "over_limit": rows}, ensure_ascii=False, indent=2))
    else:
        print(f"limit: {args.limit}")
        print(f"over_limit: {len(rows)}")
        for row in rows[: args.top]:
            print(f"- {row['path']}:{row['line']} rows={row['rows']} {row['header']}")
    if args.strict and rows:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
