#!/usr/bin/env python3
"""Audit the Tier A core node list for decision-support coverage."""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/kb-index"))
import kb_index as ki  # noqa: E402

BOUNDARY = re.compile(r"失败|边界|限制|风险|不适合|不适用|常见坑|常见错误|常见反模式|常见误解|常见误判|局限|何时不该|什么时候不该")
DECISION = re.compile(r"选|决策|判断|顺序|何时|什么时候|该不该|要不要")
EXAMPLE = re.compile(r"例子|案例|示例|实战")


def audit(csv_path: Path, repo: Path) -> list[dict]:
    rows = []
    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            path = row["path"].strip()
            node_dir = repo / path
            md = ki.node_md(node_dir)
            if md is None:
                rows.append({"path": path, "ok": False, "error": "missing md"})
                continue
            fields, body = ki.parse_front_matter(md.read_text(encoding="utf-8"))
            sections = ki.parse_sections(body)
            headings = [s["heading"] for s in sections]
            refs = ki.extract_sources(body, node_dir)
            rows.append({
                "path": path,
                "ok": True,
                "domain": row.get("domain", ""),
                "reason": row.get("reason", ""),
                "chars": len(body),
                "sections": len(sections),
                "boundary": any(BOUNDARY.search(h) for h in headings),
                "sources": bool(refs),
                "decision": any(DECISION.search(h) for h in headings),
                "example": any(EXAMPLE.search(h) for h in headings),
                "headings": headings,
            })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Tier A node coverage")
    parser.add_argument("--csv", type=Path, default=ROOT / "tools/kb-content/tier-a.csv")
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="fail when boundary or sources are missing")
    args = parser.parse_args()
    rows = audit(args.csv, args.repo)
    bad = [r for r in rows if not r.get("ok", True) or not r.get("boundary") or not r.get("sources")]
    summary = {
        "total": len(rows),
        "boundary": sum(1 for r in rows if r.get("boundary")),
        "sources": sum(1 for r in rows if r.get("sources")),
        "decision": sum(1 for r in rows if r.get("decision")),
        "example": sum(1 for r in rows if r.get("example")),
        "failures": len(bad),
    }
    if args.json:
        print(json.dumps({"summary": summary, "failures": bad, "rows": rows}, ensure_ascii=False, indent=2))
    else:
        for key, value in summary.items():
            print(f"{key}: {value}")
        for row in bad:
            print(f"- {row['path']}: boundary={row.get('boundary')} sources={row.get('sources')} chars={row.get('chars')}")
    if args.strict and bad:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
