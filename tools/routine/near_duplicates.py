#!/usr/bin/env python3
"""Report exact-content and near-duplicate node titles/aliases."""

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/kb-index"))
import kb_index as ki  # noqa: E402

PUNCT = re.compile(r"[\s，。、；：！？“”‘’（）()\[\]{}<>《》·,.;:!?\-_/]+")


def norm_text(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return PUNCT.sub("", s)


def body_hash(body: str) -> str:
    body = body.split("## 参考资料", 1)[0]
    body = re.sub(r"\s+", "", body)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def meta_files():
    """知识文件所在的四类根目录；旧版只扫 trees/，已随目录改名失效。"""
    for top in ("gtrees", "strees", "tables", "specs"):
        yield from ROOT.joinpath(top).rglob("*.md")


def load_nodes():
    nodes = []
    for md in meta_files():
        if md.stem != md.parent.name:
            continue
        text = md.read_text(encoding="utf-8")
        fields, body = ki.parse_front_matter(text)
        aliases = []
        qfile = md.parent / "questions.jsonl"
        if qfile.exists():
            for line in qfile.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                aliases.extend(item.get("aliases") or [])
        nodes.append({
            "path": md.parent.relative_to(ROOT).as_posix(),
            "title": fields.get("名称") or fields.get("name") or md.stem,
            "name": fields.get("name") or "",
            "aliases": aliases,
            "hash": body_hash(body),
        })
    return nodes


def titles(node):
    out = {node["title"], node["name"]}
    return [t for t in out if t]


def report(nodes, top=20, threshold=0.88):
    exact = {}
    for n in nodes:
        exact.setdefault(n["hash"], []).append(n)
    exact_pairs = [v for v in exact.values() if len(v) > 1]

    pairs = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            a, b = nodes[i], nodes[j]
            best = (0.0, "", "")
            for ta in titles(a):
                for tb in titles(b):
                    na, nb = norm_text(ta), norm_text(tb)
                    if not na or not nb:
                        continue
                    ratio = SequenceMatcher(None, na, nb).ratio()
                    if ratio > best[0]:
                        best = (ratio, ta, tb)
            if best[0] >= threshold:
                pairs.append({
                    "a": a["path"], "b": b["path"],
                    "ratio": round(best[0], 3),
                    "a_title": best[1], "b_title": best[2],
                })
    pairs.sort(key=lambda x: (-x["ratio"], x["a"], x["b"]))
    return {
        "nodes": len(nodes),
        "exact_content_groups": len(exact_pairs),
        "near_title_pairs": len(pairs),
        "exact_content": [[n["path"] for n in g] for g in exact_pairs[:top]],
        "pairs": pairs[:top],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="重复与近重复节点报告")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--threshold", type=float, default=0.88)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="有完全重复正文时返回非零")
    args = ap.parse_args()
    data = report(load_nodes(), args.top, args.threshold)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"节点 {data['nodes']}")
        print(f"完全重复正文组 {data['exact_content_groups']}；近重复标题对 {data['near_title_pairs']}")
        for g in data["exact_content"]:
            print("- 完全重复: " + " | ".join(g))
        for p in data["pairs"]:
            print(f"- {p['ratio']:.3f}  {p['a_title']} <-> {p['b_title']}")
            print(f"  {p['a']}  |  {p['b']}")
    if args.strict and data["exact_content_groups"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
