#!/usr/bin/env python3
"""Audit review queue size, review intervals, and as-of dates in node bodies."""

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/kb-index"))
import kb_index as ki  # noqa: E402

QUEUE = ROOT / "skills/kb-tree/references/review-queue.json"
INTERVALS = {"high": 30, "medium": 90, "low": 180}
ASOF_RE = re.compile(r"截至\s*(\d{4}-\d{2}-\d{2})")
LIMITS = {"min": 30, "max": 50, "max_age": 180}


def audit(today: dt.date | None = None) -> dict:
    today = today or dt.date.today()
    entries = json.loads(QUEUE.read_text(encoding="utf-8")).get("entries", [])
    problems = []
    rows = []
    paths = [e.get("path", "") for e in entries]
    if not LIMITS["min"] <= len(entries) <= LIMITS["max"]:
        problems.append(f"队列条数 {len(entries)} 不在 {LIMITS['min']}–{LIMITS['max']}")
    if len(paths) != len(set(paths)):
        problems.append("队列存在重复节点路径")

    for e in entries:
        path = e.get("path", "")
        vol = e.get("volatility")
        label = e.get("label", "")
        last = e.get("last_checked", "")
        nxt = e.get("next_review", "")
        row = {"path": path, "label": label, "volatility": vol, "as_of": None, "errors": []}
        if vol not in INTERVALS:
            row["errors"].append(f"volatility={vol!r}")
        try:
            last_d = dt.date.fromisoformat(last)
            next_d = dt.date.fromisoformat(nxt)
            if vol in INTERVALS:
                want = last_d + dt.timedelta(days=INTERVALS[vol])
                if next_d != want:
                    row["errors"].append(f"next_review={next_d} 期望 {want}")
        except ValueError:
            row["errors"].append("last_checked/next_review 日期格式错误")
        md = ROOT / path / (Path(path).name + ".md")
        if not md.exists():
            row["errors"].append("节点 md 不存在")
        else:
            text = md.read_text(encoding="utf-8")
            dates = [dt.date.fromisoformat(x) for x in ASOF_RE.findall(text)]
            if dates:
                row["as_of"] = max(dates).isoformat()
                if (today - max(dates)).days > LIMITS["max_age"]:
                    row["errors"].append(f"截至日期超过 {LIMITS['max_age']} 天")
            else:
                row["errors"].append("正文缺 截至 YYYY-MM-DD")
        if vol == "high" and nxt:
            try:
                if dt.date.fromisoformat(nxt) < today:
                    row["errors"].append("高波动节点复查逾期")
            except ValueError:
                pass
        if row["errors"]:
            problems.append(f"{path}: " + "; ".join(row["errors"]))
        rows.append(row)

    return {
        "today": today.isoformat(),
        "total": len(entries),
        "high": sum(1 for e in entries if e.get("volatility") == "high"),
        "medium": sum(1 for e in entries if e.get("volatility") == "medium"),
        "low": sum(1 for e in entries if e.get("volatility") == "low"),
        "dated": sum(1 for r in rows if r["as_of"]),
        "problems": problems,
        "rows": rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="审计 review queue 与截至日期")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    report = audit()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for key in ("today", "total", "high", "medium", "low", "dated"):
            print(f"{key}: {report[key]}")
        print(f"problems: {len(report['problems'])}")
        for p in report["problems"]:
            print(f"- {p}")
    if args.strict and report["problems"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
