#!/usr/bin/env python3
"""统计 kb-tree 的健康度：节点、别名、object、链接图、时效与清单。"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_TREES = [
    "gtrees/formal-structure",
    "gtrees/physical-world",
    "gtrees/biological-world",
    "gtrees/agentive-perceptual-systems",
    "gtrees/human-society",
    "gtrees/engineered-artifacts",
    "gtrees/humanities-artifacts",
    "tables/vendor-entity",
    "tables/coding-agents",
    "strees/learn-claude-code",
    "tables/free-credit",
    "tables/llm-hardware",
    "strees/agent-jobs",
    "tables/software-products",
    "tables/platforms",
    "strees/zero-to-one",
    "strees/software-engineering",
    "strees/agent-dev",
    "strees/rag",
    "strees/computer",
    "strees/model-engineering",
    "strees/web-crawler",
    "strees/android",
    "tables/android-intents",
    "specs/deepseek-api",
    "tables/mobile-sim",
    "strees/mail",
    "tables/mail-providers",
    "tables/enterprise-mail-providers",
    "strees/mobile-sim",
]
DEFAULT_REVIEW = REPO / "skills/kb-tree/references/review-queue.json"
FOUNDATIONAL = [
    "strees/agent-dev",
    "strees/agent-dev/fundamentals/context",
    "strees/agent-dev/interop/tool",
    "strees/agent-dev/architecture/memory",
    "strees/rag",
    "strees/agent-dev/engineering/eval",
    "strees/model-engineering/fine-tune",
    "strees/agent-dev/fundamentals/harness",
    "strees/agent-dev/operations/cloud",
    "strees/agent-dev/engineering/sandbox",
]
VOLATILE_RE = re.compile(r"免费额度|价格|定价|套餐|额度|限流|模型名|API", re.IGNORECASE)
NAME_RE = re.compile(r'^名称:\s*"(.*?)"', re.MULTILINE)


def has_references(node_dir: Path) -> bool:
    path = node_dir / "references.csv"
    if not path.exists():
        return False
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)
        return any(any(cell.strip() for cell in row) for row in reader)


def read_jsonl(path: Path):
    if not path.exists():
        return []
    try:
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except json.JSONDecodeError:
        return []


def read_csv(path: Path):
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    except (csv.Error, OSError):
        return []


def rel_repo(path: Path) -> str:
    try:
        return path.relative_to(REPO).as_posix()
    except ValueError:
        return path.as_posix()


def node_name(md_path: Path) -> str:
    text = md_path.read_text(encoding="utf-8", errors="replace")[:1500]
    m = NAME_RE.search(text)
    return m.group(1).strip() if m else ""


def body_chars(md_path: Path) -> int:
    return len(md_path.read_text(encoding="utf-8", errors="replace"))


def is_leaf(node_dir: Path) -> bool:
    for child in node_dir.iterdir():
        if child.is_dir() and any(child.rglob("*.md")):
            return False
    return True


def quality_bucket(chars: int) -> str:
    if chars < 2000:
        return "lt2k"
    if chars < 5000:
        return "2-5k"
    if chars < 10000:
        return "5-10k"
    return "gt10k"


def percentile(values: list[int], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    k = (len(ordered) - 1) * p
    f = int(k)
    c = min(f + 1, len(ordered) - 1)
    if f == c:
        return float(ordered[f])
    return float(ordered[f] + (ordered[c] - ordered[f]) * (k - f))


def analyze_nodes(tree_roots: list[Path], today: dt.date | None = None, review_path: Path = DEFAULT_REVIEW):
    nodes = []
    node_dirs = set()
    for root in tree_roots:
        if not root.exists():
            continue
        tree_name = rel_repo(root)
        for md in sorted(root.rglob("*.md")):
            node_dir = md.parent
            node_path = rel_repo(node_dir)
            node_dirs.add(node_path)
            qs = read_jsonl(node_dir / "questions.jsonl")
            links = read_csv(node_dir / "links.csv")
            lists = list(node_dir.glob("*.list.csv"))
            nodes.append({
                "path": node_path,
                "md": md,
                "tree": tree_name,
                "name": node_name(md),
                "chars": body_chars(md),
                "leaf": is_leaf(node_dir),
                "questions": qs,
                "question_count": len(qs),
                "aliased_questions": sum(1 for q in qs if q.get("aliases")),
                "links": links,
                "link_count": len(links),
                "has_object": (node_dir / "object.json").exists(),
                "has_ref": has_references(node_dir),
                "volatile_like": bool(VOLATILE_RE.search(md.read_text(encoding="utf-8", errors="replace"))),
                "list_files": lists,
                "list_rows": sum(len(read_csv(p)) for p in lists),
            })

    # graph metrics
    known = {n["path"] for n in nodes}
    edges = 0
    bad_targets = []
    in_count = Counter()
    out_count = Counter()
    for n in nodes:
        out_count[n["path"]] = n["link_count"]
        edges += n["link_count"]
        for row in n["links"]:
            target = (row.get("target") or "").rstrip("/")
            if not target:
                continue
            in_count[target] += 1
            if target not in known:
                bad_targets.append({"source": n["path"], "target": target})

    zero_out = {p for p in known if out_count[p] == 0}
    zero_in = {p for p in known if in_count[p] == 0}
    # 根节点不需要入边：树根是入口，由上层导航（Web / MCP / 索引）直达，
    # 不计入“双向皆零”。判据只看是否等于某棵树的根目录。
    root_paths = {rel_repo(r) for r in tree_roots if r.exists()}
    isolated_all = zero_out & zero_in
    isolated = isolated_all - root_paths
    isolated_roots = sorted(isolated_all & root_paths)

    names = defaultdict(list)
    for n in nodes:
        if n["name"]:
            names[n["name"]].append(n["path"])
    duplicates = [{"name": k, "paths": v} for k, v in names.items() if len(v) > 1]

    # core selection: top 30 by in-degree + foundational nodes
    top_in = [p for p, _ in in_count.most_common(30)]
    core = set(top_in)
    core.update(p for p in FOUNDATIONAL if p in known)
    core_nodes = [n for n in nodes if n["path"] in core]

    core_alias_ok = 0
    for n in core_nodes:
        if n["question_count"] > 0 and n["aliased_questions"] / n["question_count"] >= 0.5:
            core_alias_ok += 1
    core_object_ok = sum(1 for n in core_nodes if n["has_object"])
    core_isolated = sorted(p for p in core if p in isolated)

    # review queue
    queue = []
    if review_path.exists():
        try:
            queue = json.loads(review_path.read_text(encoding="utf-8")).get("entries", [])
        except json.JSONDecodeError:
            queue = []
    overdue = []
    if today is None:
        today = dt.date.today()
    for entry in queue:
        raw = entry.get("next_review")
        if not raw:
            continue
        try:
            due = dt.date.fromisoformat(raw)
        except ValueError:
            continue
        if due < today:
            overdue.append({"path": entry.get("path", ""), "label": entry.get("label", ""), "next_review": raw})

    chars = [n["chars"] for n in nodes]
    leaves = [n for n in nodes if n["leaf"]]
    q_total = sum(n["question_count"] for n in nodes)
    q_alias = sum(n["aliased_questions"] for n in nodes)
    list_files = sum(len(n["list_files"]) for n in nodes)
    list_rows = sum(n["list_rows"] for n in nodes)
    no_ref = [n["path"] for n in nodes if not n["has_ref"]]
    volatile = [n["path"] for n in nodes if n["volatile_like"]]

    per_tree = []
    for root in tree_roots:
        if not root.exists():
            continue
        tree_name = rel_repo(root)
        members = [n for n in nodes if n["tree"] == tree_name]
        per_tree.append({
            "tree": tree_name,
            "nodes": len(members),
            "object": sum(1 for n in members if n["has_object"]),
            "questions": sum(n["question_count"] for n in members),
            "aliases": sum(n["aliased_questions"] for n in members),
            "links": sum(n["link_count"] for n in members),
            "list_files": sum(len(n["list_files"]) for n in members),
        })

    report = {
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "trees": per_tree,
        "totals": {
            "nodes": len(nodes),
            "questions": q_total,
            "question_aliases": q_alias,
            "alias_pct": round(q_alias / q_total * 100, 1) if q_total else 0.0,
            "objects": sum(1 for n in nodes if n["has_object"]),
            "object_pct": round(sum(1 for n in nodes if n["has_object"]) / len(nodes) * 100, 1) if nodes else 0.0,
            "links": edges,
            "empty_links": len(zero_out),
            "zero_in": len(zero_in),
            "isolated": len(isolated),
            "isolated_roots_exempt": len(isolated_roots),
            "duplicate_names": len(duplicates),
            "no_references": len(no_ref),
            "volatile_like": len(volatile),
            "list_files": list_files,
            "list_rows": list_rows,
            "leaves": len(leaves),
            "short_leaves": sum(1 for n in leaves if n["chars"] < 2000),
            "bad_targets": len(bad_targets),
        },
        "body": {
            "mean": round(statistics.mean(chars), 1) if chars else 0,
            "median": round(statistics.median(chars), 1) if chars else 0,
            "p90": round(percentile(chars, 0.90), 1) if chars else 0,
            "max": max(chars) if chars else 0,
            "lt2k": sum(1 for c in chars if c < 2000),
            "2-5k": sum(1 for c in chars if 2000 <= c < 5000),
            "5-10k": sum(1 for c in chars if 5000 <= c < 10000),
            "gt10k": sum(1 for c in chars if c >= 10000),
        },
        "core": {
            "count": len(core_nodes),
            "alias_ok": core_alias_ok,
            "alias_pct": round(core_alias_ok / len(core_nodes) * 100, 1) if core_nodes else 0.0,
            "object_ok": core_object_ok,
            "object_pct": round(core_object_ok / len(core_nodes) * 100, 1) if core_nodes else 0.0,
            "isolated": core_isolated,
            "isolated_pct": round(len(core_isolated) / len(core_nodes) * 100, 1) if core_nodes else 0.0,
        },
        "review": {
            "queue": len(queue),
            "overdue": len(overdue),
            "overdue_entries": overdue,
        },
        "problems": {
            "duplicates": duplicates,
            "core_isolated": core_isolated,
            "overdue": overdue,
            "bad_targets": bad_targets[:50],
            "no_references": no_ref[:50],
            "isolated_root_exempt": isolated_roots,
        },
    }
    failures = []
    if duplicates:
        failures.append(f"重复标题 {len(duplicates)} 组")
    if overdue:
        failures.append(f"复查逾期 {len(overdue)} 条")
    if report["core"]["alias_pct"] < 70:
        failures.append(f"核心 aliases 覆盖率 {report['core']['alias_pct']}% < 70%")
    if report["core"]["object_pct"] < 80:
        failures.append(f"核心 object 覆盖率 {report['core']['object_pct']}% < 80%")
    if report["core"]["isolated_pct"] >= 10:
        failures.append(f"核心孤立率 {report['core']['isolated_pct']}% >= 10%")
    report["strict"] = {"pass": not failures, "failures": failures}
    return report


def render(report: dict, top: int) -> str:
    t = report["totals"]
    b = report["body"]
    c = report["core"]
    r = report["review"]
    lines = [
        "# kb-tree health",
        "",
        f"生成时间：{report['generated_at']}",
        "",
        "## 总览",
        "",
        f"- 节点：{t['nodes']}",
        f"- 问题：{t['questions']}，带 aliases {t['question_aliases']}（{t['alias_pct']}%）",
        f"- object.json：{t['objects']}/{t['nodes']}（{t['object_pct']}%）",
        f"- links 边：{t['links']}，仅表头 {t['empty_links']}，零入边 {t['zero_in']}，双向皆零 {t['isolated']}（根节点豁免 {t['isolated_roots_exempt']}）",
        f"- 重复标题：{t['duplicate_names']} 组",
        f"- 无来源索引：{t['no_references']}",
        f"- 高波动候选：{t['volatile_like']}",
        f"- 清单：{t['list_files']} 个文件 / {t['list_rows']} 条",
        "",
        "## 正文",
        "",
        f"- 平均 {b['mean']} 字符，中位 {b['median']}，P90 {b['p90']}，最大 {b['max']}",
        f"- <2k：{b['lt2k']}；2–5k：{b['2-5k']}；5–10k：{b['5-10k']}；≥10k：{b['gt10k']}",
        f"- 叶子 {t['leaves']}，其中短叶 {t['short_leaves']}",
        "",
        "## 核心节点",
        "",
        f"- 核心集合：{c['count']}",
        f"- aliases 达标：{c['alias_ok']}（{c['alias_pct']}%）",
        f"- object 覆盖：{c['object_ok']}（{c['object_pct']}%）",
        f"- 孤立：{len(c['isolated'])}（{c['isolated_pct']}%）",
        "",
        "## 时效",
        "",
        f"- review queue：{r['queue']} 条，逾期 {r['overdue']} 条",
        "",
        "## 问题清单",
        "",
    ]
    if report["problems"]["duplicates"]:
        lines.append("### 重复标题")
        for d in report["problems"]["duplicates"][:top]:
            lines.append(f"- {d['name']}: " + ", ".join(d["paths"]))
        lines.append("")
    if report["problems"]["core_isolated"]:
        lines.append("### 核心孤立节点")
        for p in report["problems"]["core_isolated"][:top]:
            lines.append(f"- {p}")
        lines.append("")
    if report["problems"]["overdue"]:
        lines.append("### 复查逾期")
        for e in report["problems"]["overdue"][:top]:
            lines.append(f"- {e.get('label') or e.get('path')}（{e.get('next_review')}）")
        lines.append("")
    if report["problems"]["bad_targets"]:
        lines.append("### 目标异常")
        for e in report["problems"]["bad_targets"][:top]:
            lines.append(f"- {e['source']} -> {e['target']}")
        lines.append("")
    lines.append("## strict")
    lines.append("")
    if report["strict"]["pass"]:
        lines.append("- PASS")
    else:
        lines.append("- FAIL")
        for f in report["strict"]["failures"]:
            lines.append(f"  - {f}")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="统计 kb-tree 健康度")
    ap.add_argument("--tree", action="append", help="只统计指定树，可重复；默认全部知识树")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--strict", action="store_true", help="按规划阈值返回非零")
    ap.add_argument("--top", type=int, default=10, help="问题清单最多显示条数")
    args = ap.parse_args()

    roots = [Path(x) for x in (args.tree or DEFAULT_TREES)]
    roots = [p if p.is_absolute() else REPO / p for p in roots]
    report = analyze_nodes(roots)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render(report, args.top), end="")
    if args.strict and not report["strict"]["pass"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
