#!/usr/bin/env python3
"""Audit free coding-agent cards for a consistent product-card schema."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/kb-index"))
import kb_index as ki  # noqa: E402

CARD_ROOT = ROOT / "trees/human-society/economic-system/economic-life/self-labor/consumption/platform-resources/free-credit/coding-agents"
REQUIRED = ["免费额度", "接入方式", "限制与风险", "适合谁", "复查日期"]


def audit(repo: Path, review_path: Path) -> list[dict]:
    review = ki.read_review_queue(review_path)
    rows = []
    for node_dir in sorted(p for p in CARD_ROOT.iterdir() if p.is_dir()):
        md = ki.node_md(node_dir)
        if md is None:
            continue
        fields, body = ki.parse_front_matter(md.read_text(encoding="utf-8"))
        sections = ki.parse_sections(body)
        headings = [s["heading"] for s in sections]
        intro = body.split("## ", 1)[0].strip()
        obj = ki.read_object(node_dir) or {}
        rows.append({
            "path": node_dir.relative_to(repo).as_posix(),
            "title": fields.get("名称") or fields.get("name") or node_dir.name,
            "sections": headings,
            "schema_ok": all(h in headings for h in REQUIRED),
            "intro_ok": len(intro) >= 20,
            "sources": bool(ki.extract_sources(body, node_dir)),
            "review_section": "复查日期" in headings,
            "object_ok": obj.get("volatility") in {"high", "medium", "low"} and bool(obj.get("verify")),
            "review_after": review.get(node_dir.relative_to(repo).as_posix()),
        })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit product card schema")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    rows = audit(ROOT, ki.DEFAULT_REVIEW)
    bad = [r for r in rows if not r["schema_ok"] or not r["intro_ok"] or not r["sources"] or not r["object_ok"]]
    summary = {
        "total": len(rows),
        "schema": sum(1 for r in rows if r["schema_ok"]),
        "intro": sum(1 for r in rows if r["intro_ok"]),
        "sources": sum(1 for r in rows if r["sources"]),
        "review_section": sum(1 for r in rows if r["review_section"]),
        "object": sum(1 for r in rows if r["object_ok"]),
        "review_queue_dated": sum(1 for r in rows if r["review_after"]),
        "failures": len(bad),
    }
    if args.json:
        print(json.dumps({"summary": summary, "failures": bad, "rows": rows}, ensure_ascii=False, indent=2))
    else:
        for key, value in summary.items():
            print(f"{key}: {value}")
        for row in bad:
            print(f"- {row['path']}: schema={row['schema_ok']} intro={row['intro_ok']} sources={row['sources']} object={row['object_ok']}")
    if args.strict and bad:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
