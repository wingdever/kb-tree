#!/usr/bin/env python3
"""只读盘点私有 Documents 仓库，为迁移 kb-tree 生成候选台账。

不读取正文写日志，不输出命中内容；隐私命中只记录类别、行号和命中片段哈希。
"""
import argparse
import csv
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path

HARD_PREFIXES = (
    "4.0-selfInfo",
    "4.1-planning",
    "5.1-otherInfo",
    "attachments",
)
HARD_FILES = (
    "0.0-how-docs/文档索引.md",
)
REVIEW_PREFIXES = (
    "0.0-how-docs",
    "1.0-lifesystem",
    "1.1-society/3-实践与运动",
    "1.8-government",
    "2.4-projects",
    "3.5-website",
)
LOW_PREFIXES = (
    "0.9-Reference",
    "2.1-electron",
    "2.2-program",
    "2.3-algorithm",
    "2.5-Network",
    "3.1-linux",
    "3.2-software",
    "3.3-android",
    "3.4-hardware",
    "3.9-OpenWRT",
    "1.3-scholar/0.5-computer",
    "1.3-scholar/0.6-AI",
)

# 只判断“有没有这类东西”，不把命中值写进台账。
PATTERNS = (
    ("credential", "high", re.compile(r"(?i)(password|passwd|passphrase|api[_-]?key|secret|private[_-]?key|access[_-]?key|验证码|密码|口令|密钥|私钥|凭据)")),
    ("credential", "weak", re.compile(r"(?i)(\btoken\b|cookie|session|webhook)")),
    ("identity", "high", re.compile(r"(身份证|护照号|学号|工号|社保号|银行卡号|手机号|手机号码|联系电话|家庭住址|门牌|车牌)")),
    ("identity", "weak", re.compile(r"(邮箱|生日|出生日期|籍贯|住址)")),
    ("finance", "high", re.compile(r"(工资|薪资|月薪|年薪|报销|余额|账单|公积金)")),
    ("job", "high", re.compile(r"(简历|求职|面试|offer|入职|离职|绩效|年终奖|竞业|劳动合同|就业协议)")),
    ("third_party", "high", re.compile(r"(联系人|名册|成员名单|联系方式)")),
    ("project_internal", "high", re.compile(r"(内部资料|内部接口|客户名称|项目代号|公司内部|保密|未公开|内网)")),
    ("politics_org", "high", re.compile(r"(共产|左派|右派|派系|整风|组织生活|先锋队|政治主张|民协社|工作大纲)")),
    ("server", "high", re.compile(r"(?i)(\b(?:\d{1,3}\.){3}\d{1,3}\b|ssh\s+[^\s]+@|root@|AKIA[0-9A-Z]{16})")),
    ("email", "high", re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")),
)

TARGET_HINTS = (
    ("1.3-scholar/0.5-computer", "trees/agentive-perceptual-systems/artificial-intelligence"),
    ("1.3-scholar/0.6-AI", "trees/agentive-perceptual-systems/artificial-intelligence"),
    ("2.1-electron", "trees/engineered-artifacts/computing"),
    ("3.4-hardware", "trees/engineered-artifacts/computing"),
    ("2.2-program", "trees/human-society/economic-system/economic-life/social-labor/production/information-production/software-engineering"),
    ("2.3-algorithm", "trees/formal-structure/computing-foundations"),
    ("2.5-Network", "trees/engineered-artifacts/computing"),
    ("3.5-website", "trees/engineered-artifacts/computing"),
    ("3.9-OpenWRT", "trees/engineered-artifacts/computing"),
    ("3.1-linux", "trees/engineered-artifacts/computing/software/software-ecosystem"),
    ("3.2-software", "trees/engineered-artifacts/computing/software/software-ecosystem"),
    ("3.3-android", "trees/engineered-artifacts/computing/software/software-ecosystem"),
    ("0.9-Reference", "trees/engineered-artifacts/computing"),
    ("1.2-industry", "trees/human-society/economic-system"),
    ("1.0-lifesystem", "trees/biological-world"),
    ("1.1-society", "trees/human-society"),
    ("1.3-scholar", "trees/humanities-artifacts/science-studies"),
    ("1.9-manifest", "trees/human-society"),
)


def sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", "ignore")).hexdigest()[:16]


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def front_matter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    block = text[4:end]
    data = {}
    for line in block.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def classify_path(rel: str) -> str:
    if rel in HARD_FILES or any(rel == p or rel.startswith(p + "/") for p in HARD_PREFIXES):
        return "hard_exclude"
    if any(rel == p or rel.startswith(p + "/") for p in REVIEW_PREFIXES):
        return "review"
    if any(rel == p or rel.startswith(p + "/") for p in LOW_PREFIXES):
        return "low_risk"
    return "review"


def target_hint(rel: str) -> str:
    for prefix, target in TARGET_HINTS:
        if rel == prefix or rel.startswith(prefix + "/"):
            return target
    return "trees/human-society"


def quality_class(size: int, h2: int) -> str:
    if size <= 1024:
        return "stub"
    if size < 2048 or h2 < 2:
        return "thin"
    if size >= 10240:
        return "deep"
    return "substantive"


def main():
    ap = argparse.ArgumentParser(description="只读盘点 Documents，生成迁移候选台账")
    ap.add_argument("--source", default=os.path.expanduser("~/Documents"))
    ap.add_argument("--out", default="raw/import-audit")
    args = ap.parse_args()

    root = Path(args.source).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    inventory = []
    hits = []
    for path in sorted(root.rglob("*.md")):
        if ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        raw = path.read_bytes()
        text = read_text(path)
        fm = front_matter(text)
        h2 = len(re.findall(r"^##\s+", text, re.M))
        code_blocks = text.count("```") // 2
        size = len(raw)
        pclass = classify_path(rel)
        quality = quality_class(size, h2)
        hit_categories = []
        high = False
        for lineno, line in enumerate(text.splitlines(), 1):
            for category, strength, pattern in PATTERNS:
                for m in pattern.finditer(line):
                    hits.append({
                        "source_path": rel,
                        "line": lineno,
                        "category": category,
                        "strength": strength,
                        "match_hash": sha(m.group(0)),
                    })
                    hit_categories.append(category)
                    if strength == "high":
                        high = True
        # 技术文档里的 token 常指 LLM token，不单独升级为高风险。
        unique_hits = sorted(set(hit_categories))
        privacy = "high" if high else ("weak" if unique_hits else "none")
        if pclass == "hard_exclude":
            decision = "drop_hard"
        elif quality == "stub":
            decision = "drop_stub"
        elif pclass == "review" or privacy == "high":
            decision = "review"
        elif quality == "thin":
            decision = "review"
        else:
            decision = "candidate"
        inventory.append({
            "source_path": rel,
            "bytes": size,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "top_dir": rel.split("/")[0],
            "status": fm.get("status", ""),
            "title": fm.get("title", ""),
            "h2": h2,
            "code_blocks": code_blocks,
            "privacy_class": privacy,
            "hit_types": ";".join(unique_hits),
            "path_class": pclass,
            "quality_class": quality,
            "decision": decision,
            "target_hint": target_hint(rel),
        })

    fieldnames = list(inventory[0].keys()) if inventory else [
        "source_path", "bytes", "sha256", "top_dir", "status", "title",
        "h2", "code_blocks", "privacy_class", "hit_types", "path_class",
        "quality_class", "decision", "target_hint",
    ]
    with (out / "inventory.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(inventory)

    with (out / "privacy-hits.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["source_path", "line", "category", "strength", "match_hash"], lineterminator="\n")
        w.writeheader()
        w.writerows(hits)

    candidates = [
        row for row in inventory
        if row["decision"] in ("candidate", "review")
    ]
    with (out / "candidates.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["source_path", "bytes", "h2", "privacy_class", "hit_types", "path_class", "quality_class", "decision", "target_hint"],
            lineterminator="\n",
        )
        w.writeheader()
        for row in candidates:
            w.writerow({k: row[k] for k in w.fieldnames})

    summary = {
        "source": str(root),
        "markdown_files": len(inventory),
        "bytes": sum(row["bytes"] for row in inventory),
        "decisions": dict(Counter(row["decision"] for row in inventory)),
        "quality_classes": dict(Counter(row["quality_class"] for row in inventory)),
        "privacy_classes": dict(Counter(row["privacy_class"] for row in inventory)),
        "path_classes": dict(Counter(row["path_class"] for row in inventory)),
        "privacy_hits": len(hits),
        "privacy_hit_categories": dict(Counter(h["category"] for h in hits)),
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
