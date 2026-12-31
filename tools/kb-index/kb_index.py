#!/usr/bin/env python3
"""Build and query the kb-tree search index.

The index is generated from Markdown source files. It is intentionally kept
outside git; run build_index.py after changing any node, question, link or
review entry.
"""

from __future__ import annotations

import csv
import datetime as dt
import difflib
import hashlib
import json
import re
import sqlite3
import subprocess
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Iterable

REPO = Path(__file__).resolve().parents[2]
DEFAULT_TREES = (
    "gtrees/formal-structure",
    "gtrees/physical-world",
    "gtrees/biological-world",
    "gtrees/agentive-perceptual-systems",
    "gtrees/human-society",
    "gtrees/engineered-artifacts",
    "gtrees/humanities-artifacts",
    "tables/vendor-entity",
    "tables/coding-agents",
    "tables/free-credit",
    "strees/software-engineering",
    "strees/agent-dev",
    "strees/rag",
    "tables/llm-hardware",
    "strees/agent-jobs",
    "tables/software-products",
    "specs/deepseek-api",
    "tables/platforms",
    "strees/computer",
    "strees/model-engineering",
    "strees/web-crawler",
    "strees/android",
    "tables/android-intents",
    "tables/mobile-sim",
    "strees/mail",
    "tables/mail-providers",
    "tables/enterprise-mail-providers",
    "strees/sim",
    "strees/kb-tree",
)
DEFAULT_ORDER = 10
DEFAULT_INDEX = REPO / "index"
DEFAULT_REVIEW = REPO / "skills/kb-tree/references/review-queue.json"
DEFAULT_ALIASES = REPO / "tools/kb-index/aliases.csv"
DEFAULT_SCENARIOS = REPO / "scenarios"
SCENARIO_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
VOLATILE_RE = re.compile(r"(免费额度|价格|定价|套餐|额度|限流|模型名|API|每月|每日|\$|人民币|元/月)", re.I)


def norm(text: str) -> str:
    """Normalize for matching: NFKC, lower case, punctuation to spaces."""
    text = unicodedata.normalize("NFKC", text or "").lower()
    text = re.sub(r"[^\w\u4e00-\u9fff]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fts_quote(text: str) -> str:
    return '"' + text.replace('"', " ").strip() + '"'


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    if lines[0].strip() != "---":
        return {}, text
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return {}, text
    fields = {}
    for line in lines[1:end]:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip().strip('"').strip("'")
        fields[key.strip()] = value
    body = "\n".join(lines[end + 1 :]).lstrip("\n")
    return fields, body


def parse_sections(body: str, start_line: int = 1) -> list[dict]:
    sections: list[dict] = []
    current = None
    for idx, line in enumerate(body.splitlines(), start=start_line):
        match = re.match(r"^(##|###)\s+(.+?)\s*$", line)
        if match:
            if current:
                current["text"] = "\n".join(current.pop("_lines")).strip()
                sections.append(current)
            current = {
                "level": 2 if match.group(1) == "##" else 3,
                "heading": match.group(2).strip(),
                "line": idx,
                "_lines": [],
            }
            continue
        if current:
            current["_lines"].append(line)
    if current:
        current["text"] = "\n".join(current.pop("_lines")).strip()
        sections.append(current)
    return sections


def body_start_line(text: str, body: str) -> int:
    """Return the 1-based source line where the stripped body starts."""
    if not body:
        return 1
    pos = text.find(body)
    return text[:pos].count("\n") + 1 if pos >= 0 else 1


def extract_sources(body: str, node_dir: Path | None = None) -> list[str]:
    """Read source URLs from references.csv, falling back to legacy markdown sections."""
    if node_dir is not None:
        ref_path = node_dir / "references.csv"
        if ref_path.exists():
            urls = []
            with ref_path.open(encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    url = (row.get("url") or "").strip()
                    if re.match(r"https?://", url) and url not in urls:
                        urls.append(url)
            return urls

    lines = body.splitlines()
    start = None
    for idx, line in enumerate(lines):
        if line.strip() == "## 参考资料":
            start = idx + 1
            break
    if start is None:
        return []
    urls = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        for url in re.findall(r"https?://[^\s)>\]]+", line):
            url = url.rstrip("。，,；;：:")
            if url not in urls:
                urls.append(url)
    return urls

def read_questions(node_dir: Path) -> list[dict]:
    path = node_dir / "questions.jsonl"
    if not path.exists():
        return []
    result = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if item.get("q"):
            result.append({
                "q": item["q"],
                "section": item.get("section", ""),
                "aliases": [x for x in item.get("aliases", []) if x],
            })
    return result


def read_keywords(node_dir: Path) -> list[dict]:
    """Read per-section retrieval keywords from keywords.jsonl."""
    path = node_dir / "keywords.jsonl"
    if not path.exists():
        return []
    result = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(item, dict):
            continue
        words = item.get("keywords")
        if not isinstance(words, list):
            continue
        words = [str(x).strip() for x in words if str(x).strip()]
        if words:
            result.append({"keywords": words, "section": str(item.get("section", ""))})
    return result


def read_links(node_dir: Path) -> list[dict]:
    path = node_dir / "links.csv"
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            term = (row.get("term") or "").strip()
            target = (row.get("target") or "").strip()
            if term and target:
                rows.append({"term": term, "target": target})
    return rows


def read_object(node_dir: Path) -> dict | None:
    path = node_dir / "object.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def read_lineage(node_dir: Path) -> dict | None:
    """Read a root's lineage.json; split_from declares a table split out of a parent table."""
    path = node_dir / "lineage.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def read_child_orders(node_dir: Path) -> dict[str, int | float]:
    """Read a parent directory's children.csv: child name -> declared order."""
    path = node_dir / "children.csv"
    if not path.exists():
        return {}
    orders: dict[str, int | float] = {}
    try:
        with path.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None or set(reader.fieldnames) != {"name", "order"}:
                return orders
            for row in reader:
                name = (row.get("name") or "").strip()
                try:
                    value = float((row.get("order") or "").strip())
                except ValueError:
                    continue
                if not name:
                    continue
                orders[name] = int(value) if value.is_integer() else value
    except (OSError, csv.Error):
        return {}
    return orders


def read_tables(node_dir: Path) -> list[dict]:
    path = node_dir / "tables.csv"
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None or set(reader.fieldnames) != {"name", "path", "note"}:
                return []
            items = []
            for row in reader:
                name = (row.get("name") or "").strip()
                table_path = (row.get("path") or "").strip()
                if name and table_path:
                    items.append({
                        "name": name,
                        "path": table_path,
                        "note": (row.get("note") or "").strip(),
                    })
            return items
    except (OSError, csv.Error):
        return []


def read_seeds(node_dir: Path) -> list[dict]:
    path = node_dir / "seeds.csv"
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None or set(reader.fieldnames) != {"name", "path", "note"}:
                return []
            items = []
            for row in reader:
                name = (row.get("name") or "").strip()
                seed_path = (row.get("path") or "").strip()
                if name and seed_path:
                    items.append({
                        "name": name,
                        "path": seed_path,
                        "note": (row.get("note") or "").strip(),
                    })
            return items
    except (OSError, csv.Error):
        return []


def read_lists(node_dir: Path) -> list[dict]:
    """Return list.csv metadata with its groups, without copying rows into the index."""
    result = []
    for path in sorted(node_dir.glob("*.list.csv")):
        rows = []
        try:
            with path.open(encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh))
        except (csv.Error, OSError):
            rows = []
        result.append({
            "path": path.name,
            "rows": len(rows),
            "groups": sorted({(row.get("group") or "").strip() for row in rows if row.get("group")}),
        })
    return result


def read_review_queue(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    try:
        entries = json.loads(path.read_text(encoding="utf-8")).get("entries", [])
    except json.JSONDecodeError:
        return {}
    result = {}
    for entry in entries:
        node = entry.get("path")
        review = entry.get("next_review")
        if not node or not review:
            continue
        result[node] = min(result.get(node, review), review)
    return result


def read_manual_aliases(path: Path) -> list[tuple[str, str]]:
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            term = (row.get("term") or "").strip()
            target = (row.get("path") or "").strip()
            if term and target:
                rows.append((term, target))
    return rows


def _same_or_child(path: str, root: str) -> bool:
    return path == root or path.startswith(root.rstrip("/") + "/")


def read_scenario_configs(path: Path = DEFAULT_SCENARIOS) -> tuple[list[dict], list[str]]:
    """Read scenario JSON files and validate their shape.

    Scenario files live outside the knowledge trees. They are a horizontal
    view over nodes, not a second hierarchy, so no node front matter changes.
    """
    path = Path(path)
    if not path.exists():
        return [], []
    configs = []
    errors = []
    seen = set()
    for fp in sorted(path.glob("*.json")):
        try:
            data = json.loads(fp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{fp.name}: 无法读取 JSON: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{fp.name}: 顶层必须是对象")
            continue
        unknown = sorted(set(data) - {"id", "name", "description", "include", "exclude", "parent", "inherit", "version"})
        if unknown:
            errors.append(f"{fp.name}: 未知字段 {', '.join(unknown)}")
        sid = str(data.get("id") or fp.stem).strip()
        if not SCENARIO_ID.match(sid):
            errors.append(f"{fp.name}: id 必须是 kebab-case: {sid!r}")
        if sid != fp.stem:
            errors.append(f"{fp.name}: id {sid!r} 必须与文件名一致")
        if sid in seen:
            errors.append(f"{fp.name}: 场景 id 重复: {sid}")
        seen.add(sid)
        name = str(data.get("name") or "").strip()
        description = str(data.get("description") or "").strip()
        if not name:
            errors.append(f"{fp.name}: name 不能为空")
        if not description:
            errors.append(f"{fp.name}: description 不能为空")
        parent = str(data.get("parent") or "").strip() or None
        inherit = str(data.get("inherit") or "").strip().lower() or None
        if parent is None:
            if inherit is not None:
                errors.append(f"{fp.name}: 顶层场景不能设置 inherit")
            inherit = "none"
        else:
            if not SCENARIO_ID.match(parent):
                errors.append(f"{fp.name}: parent 必须是 kebab-case: {parent!r}")
            if parent == sid:
                errors.append(f"{fp.name}: parent 不能指向自己")
            if inherit is None:
                inherit = "subset"
            if inherit not in {"subset", "extend"}:
                errors.append(f"{fp.name}: inherit 只能是 subset 或 extend")
        include = data.get("include")
        exclude = data.get("exclude", [])
        if not isinstance(include, list) or not include:
            errors.append(f"{fp.name}: include 必须是非空数组")
            include = []
        if not isinstance(exclude, list):
            errors.append(f"{fp.name}: exclude 必须是数组")
            exclude = []
        for label, values in (("include", include), ("exclude", exclude)):
            if not all(isinstance(x, str) for x in values):
                errors.append(f"{fp.name}: {label} 的每一项必须是节点路径字符串")
                continue
            if len(values) != len(set(values)):
                errors.append(f"{fp.name}: {label} 有重复路径")
        config = {
            "id": sid,
            "name": name,
            "description": description,
            "parent": parent,
            "inherit": inherit,
            "include": [str(x).strip() for x in include],
            "exclude": [str(x).strip() for x in exclude],
        }
        for item in config["include"] + config["exclude"]:
            if not item or item.startswith("/") or ".." in item.split("/"):
                errors.append(f"{fp.name}: 非法节点路径: {item!r}")
        configs.append(config)
    return configs, errors


def validate_scenarios(
    repo: Path,
    scenarios_path: Path | None = None,
    node_paths: Iterable[str] | None = None,
) -> tuple[list[dict], list[str]]:
    """Validate scenario files against the actual node set."""
    scenarios_path = Path(scenarios_path) if scenarios_path is not None else repo / "scenarios"
    configs, errors = read_scenario_configs(scenarios_path)
    if node_paths is None:
        node_paths = {n["path"] for n in iter_nodes(repo, DEFAULT_TREES, DEFAULT_REVIEW)}
    known = set(node_paths)
    for config in configs:
        label = config["id"]
        for item in config["include"] + config["exclude"]:
            if item not in known:
                errors.append(f"{label}: 未知节点: {item}")
        for item in config["exclude"]:
            if not any(_same_or_child(item, root) for root in config["include"]):
                errors.append(f"{label}: exclude 不在任何 include 子树内: {item}")
        for item in config["include"]:
            if item in config["exclude"]:
                errors.append(f"{label}: include 与 exclude 相同: {item}")
        if not any(p in known for p in config["include"]):
            errors.append(f"{label}: include 没有任何有效节点")
    node_sets, resolve_errors = scenario_node_sets(configs, known)
    errors.extend(resolve_errors)
    by_id = {config["id"]: config for config in configs}
    for config in configs:
        label = config["id"]
        if not node_sets.get(label):
            errors.append(f"{label}: 场景为空")
        parent = config.get("parent")
        if parent and config.get("inherit") == "subset" and parent in by_id:
            own = set(scenario_closure(config, known))
            parent_nodes = node_sets.get(parent, set())
            outside = sorted(own - parent_nodes)
            if outside:
                errors.append(f"{label}: subset 子场景超出父场景: {outside[:3]}")
    return configs, errors


def scenario_closure(config: dict, node_paths: Iterable[str]) -> list[str]:
    """Return include subtrees minus exclude subtrees, as node paths."""
    known = set(node_paths)
    included = {
        path for path in known
        if any(_same_or_child(path, root) for root in config["include"])
    }
    excluded = {
        path for path in known
        if any(_same_or_child(path, root) for root in config["exclude"])
    }
    return sorted(included - excluded)


def scenario_node_sets(configs: list[dict], node_paths: Iterable[str]) -> tuple[dict[str, set[str]], list[str]]:
    """Resolve parent/child scenario membership.

    Top-level scenarios use their own include/exclude closure. A child with
    `inherit=subset` is intersected with its parent closure; `inherit=extend`
    is unioned. The parent chain is resolved recursively, with cycle detection.
    """
    paths = set(node_paths)
    by_id = {config["id"]: config for config in configs}
    memo: dict[str, set[str]] = {}
    stack: set[str] = set()
    errors: list[str] = []

    def resolve(sid: str) -> set[str]:
        if sid in memo:
            return memo[sid]
        if sid in stack:
            errors.append(f"{sid}: 场景 parent 出现循环")
            return set()
        config = by_id[sid]
        stack.add(sid)
        own = set(scenario_closure(config, paths))
        parent = config.get("parent")
        if parent:
            if parent not in by_id:
                errors.append(f"{sid}: parent 不存在: {parent}")
                parent_nodes = set()
            else:
                parent_nodes = resolve(parent)
            if config.get("inherit") == "extend":
                nodes = own | parent_nodes
            else:
                nodes = own & parent_nodes
        else:
            nodes = own
        stack.remove(sid)
        memo[sid] = nodes
        return nodes

    for config in configs:
        resolve(config["id"])
    return memo, errors


def build_scenario_index(configs: list[dict], node_paths: Iterable[str]) -> tuple[dict, dict[str, list[str]]]:
    paths = set(node_paths)
    node_sets, resolve_errors = scenario_node_sets(configs, paths)
    if resolve_errors:
        raise ValueError("场景继承校验失败: " + "；".join(resolve_errors))
    scenarios = []
    membership: dict[str, list[str]] = defaultdict(list)
    for config in configs:
        nodes = sorted(node_sets.get(config["id"], set()))
        scenarios.append({
            "id": config["id"],
            "name": config["name"],
            "description": config["description"],
            "parent": config.get("parent"),
            "inherit": config.get("inherit", "none"),
            "include": config["include"],
            "exclude": config["exclude"],
            "node_count": len(nodes),
            "nodes": nodes,
        })
        for path in nodes:
            membership[path].append(config["id"])
    return {
        "schema_version": 1,
        "scenarios": scenarios,
    }, {k: sorted(v) for k, v in sorted(membership.items())}


def scenario_source_hash(path: Path = DEFAULT_SCENARIOS) -> str:
    path = Path(path)
    h = hashlib.sha256()
    if not path.exists():
        return h.hexdigest()
    for fp in sorted(path.glob("*.json")):
        h.update(fp.name.encode("utf-8"))
        h.update(b"\0")
        h.update(fp.read_bytes())
        h.update(b"\0")
    return h.hexdigest()



def node_md(node_dir: Path) -> Path | None:
    named = node_dir / f"{node_dir.name}.md"
    if named.exists():
        return named
    return next(iter(sorted(node_dir.glob("*.md"))), None)


def node_files(node_dir: Path) -> list[Path]:
    files = []
    md = node_md(node_dir)
    if md:
        files.append(md)
    for name in ("lineage.json", "questions.jsonl", "keywords.jsonl", "links.csv", "object.json", "children.csv", "tables.csv", "seeds.csv"):
        p = node_dir / name
        if p.exists():
            files.append(p)
    files.extend(sorted(node_dir.glob("*.list.csv")))
    return files


def iter_nodes(repo: Path, tree_roots: Iterable[str], review_path: Path) -> list[dict]:
    review = read_review_queue(review_path)
    nodes = []
    orders_cache: dict[Path, dict[str, int | float]] = {}
    for tree in tree_roots:
        root = repo / tree
        if not root.exists():
            continue
        dirs = [root] + sorted(p for p in root.rglob("*") if p.is_dir())
        for node_dir in dirs:
            md = node_md(node_dir)
            if md is None:
                continue
            text = md.read_text(encoding="utf-8")
            fields, body = parse_front_matter(text)
            questions = read_questions(node_dir)
            keywords = read_keywords(node_dir)
            links = read_links(node_dir)
            obj = read_object(node_dir)
            parent = node_dir.parent
            if parent not in orders_cache:
                orders_cache[parent] = read_child_orders(parent)
            order = orders_cache[parent].get(node_dir.name, DEFAULT_ORDER)
            tables = read_tables(node_dir)
            seeds = read_seeds(node_dir)
            lineage = read_lineage(node_dir)
            lists = read_lists(node_dir)
            sections = parse_sections(body, start_line=body_start_line(text, body))
            sources = extract_sources(body, node_dir)
            path = node_dir.relative_to(repo).as_posix()
            title = fields.get("名称") or fields.get("name") or node_dir.name
            title_en = fields.get("name") or title
            raw_aliases = [title, title_en]
            for q in questions:
                raw_aliases.extend(q["aliases"])
            for entry in keywords:
                raw_aliases.extend(entry["keywords"])
            if obj and obj.get("canonical"):
                raw_aliases.append(obj["canonical"])
            aliases = sorted({x for x in raw_aliases if x})
            volatility = (obj or {}).get("volatility") or ("high" if VOLATILE_RE.search(body) else "unknown")
            nodes.append({
                "path": path,
                "tree": tree,
                "title": title,
                "title_en": title_en,
                "description": fields.get("description", ""),
                "description_zh": fields.get("描述", ""),
                "aliases": aliases,
                "aliases_norm": sorted({norm(x) for x in aliases if norm(x)}),
                "questions": questions,
                "keywords": keywords,
                "sections": sections,
                "links": links,
                "sources": sources,
                "lists": lists,
                "object": obj,
                "order": order,
                "tables": tables,
                "seeds": seeds,
                "lineage": lineage,
                "volatility": volatility,
                "review_after": review.get(path),
                "body": body.strip(),
            })
    return sorted(nodes, key=lambda n: n["path"])


def source_hash(
    repo: Path,
    tree_roots: Iterable[str],
    review_path: Path,
    aliases_path: Path,
    scenarios_path: Path = DEFAULT_SCENARIOS,
) -> str:
    h = hashlib.sha256()
    files = []
    for tree in tree_roots:
        root = repo / tree
        if not root.exists():
            continue
        for node_dir in sorted(p for p in root.rglob("*") if p.is_dir()):
            files.extend(node_files(node_dir))
    scenario_files = sorted(Path(scenarios_path).glob("*.json")) if Path(scenarios_path).exists() else []
    child_files = set()
    for tree in tree_roots:
        root = repo / tree
        child_files.add(root / "children.csv")
        child_files.add(root.parent / "children.csv")
    extras = [review_path, aliases_path, *scenario_files, *sorted(child_files)]
    for path in files + [p for p in extras if p.exists()]:
        rel = path.relative_to(repo).as_posix() if path.is_relative_to(repo) else path.as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def build_graph(nodes: list[dict]) -> dict:
    known = {n["path"] for n in nodes}
    out = {n["path"]: set() for n in nodes}
    inc = {n["path"]: set() for n in nodes}
    edges = []
    unresolved = []
    for node in nodes:
        for link in node["links"]:
            target = link["target"]
            base = {"source": node["path"], "term": link["term"], "target": target}
            if target == node["path"]:
                unresolved.append({**base, "status": "self"})
                continue
            if target not in known:
                unresolved.append({**base, "status": "missing"})
                continue
            out[node["path"]].add(target)
            inc[target].add(node["path"])
            edges.append({
                **base,
                "status": "resolved",
                "cross_tree": _tree_of(node["path"]) != _tree_of(target),
            })
    lineage_edges = []
    for node in nodes:
        lineage = node.get("lineage") or {}
        split_from = lineage.get("split_from")
        if not isinstance(split_from, str) or not split_from.strip():
            continue
        target = split_from.strip()
        base = {"source": node["path"], "relation": "split-from", "target": target}
        if target == node["path"]:
            unresolved.append({**base, "status": "self"})
            continue
        if target not in known:
            unresolved.append({**base, "status": "missing"})
            continue
        lineage_edges.append({
            **base,
            "status": "resolved",
            "reason": lineage.get("reason", ""),
        })
    return {
        "nodes": {
            path: {"out": sorted(out[path]), "in": sorted(inc[path])}
            for path in sorted(known)
        },
        "edges": edges,
        "lineage_edges": lineage_edges,
        "unresolved_edges": unresolved,
    }


def _tree_of(path: str) -> str:
    parts = path.split("/")
    return "/".join(parts[:2]) if len(parts) >= 2 else ""


def build_trees(nodes: list[dict]) -> dict:
    """Build the nested tree hierarchy from indexed node paths."""
    entries: dict[str, dict] = {}
    for node in nodes:
        entries[node["path"]] = {
            "path": node["path"],
            "tree": node["tree"],
            "title": node["title"],
            "title_en": node["title_en"],
            "description_zh": node["description_zh"],
            "order": node["order"],
            "keywords": sorted({w for k in node.get("keywords", []) for w in k["keywords"]}),
            "sections": [s["heading"] for s in node.get("sections", [])],
            "questions": [q["q"] for q in node.get("questions", [])],
        }
    children_map: dict[str, list[dict]] = defaultdict(list)
    for path, entry in entries.items():
        parts = path.split("/")
        parent = next(
            ("/".join(parts[:i]) for i in range(len(parts) - 1, 0, -1)
             if "/".join(parts[:i]) in entries),
            "",
        )
        children_map[parent].append(entry)

    def attach(items: list[dict]) -> list[dict]:
        ordered = sorted(items, key=lambda x: (x["order"], x["path"]))
        for item in ordered:
            kids = children_map.get(item["path"], [])
            item["child_count"] = len(kids)
            if kids:
                item["children"] = attach(kids)
        return ordered

    return {
        "schema_version": 1,
        "node_count": len(entries),
        "roots": attach(children_map.get("", [])),
    }


def load_trees(index_dir: Path = DEFAULT_INDEX) -> dict:
    return json.loads((index_dir / "trees.json").read_text(encoding="utf-8"))


def iter_tree_nodes(roots: Iterable[dict]):
    for root in roots:
        yield root
        yield from iter_tree_nodes(root.get("children", []))


def tree_roots(index_dir: Path = DEFAULT_INDEX) -> list[dict]:
    """Summaries of every tree root, without nested children."""
    trees = load_trees(index_dir)
    return [{k: v for k, v in node.items() if k != "children"} for node in trees["roots"]]


def tree_children(path: str, index_dir: Path = DEFAULT_INDEX) -> dict:
    """One level of children for a known tree path."""
    trees = load_trees(index_dir)
    for node in iter_tree_nodes(trees["roots"]):
        if node["path"] == path:
            return {
                "path": path,
                "title": node["title"],
                "children": node.get("children", []),
            }
    raise ValueError(f"未知节点路径: {path}")


def read_node_content(
    path: str,
    section: str | None = None,
    index_dir: Path = DEFAULT_INDEX,
    repo: Path = REPO,
) -> dict:
    """Read a known node's markdown body, optionally narrowed to one section."""
    trees = load_trees(index_dir)
    known = {n["path"]: n for n in iter_tree_nodes(trees["roots"])}
    if path not in known:
        raise ValueError(f"未知节点路径: {path}")
    node_dir = repo / path
    md = node_md(node_dir)
    if md is None:
        raise ValueError(f"节点缺少正文: {path}")
    text = md.read_text(encoding="utf-8")
    headings = known[path]["sections"]
    if section:
        target = section.strip().lower()
        picked = next((h for h in headings if h.strip().lower() == target), None)
        if picked is None:
            picked = next((h for h in headings if target in h.strip().lower()), None)
        if picked is None:
            raise ValueError(f"未知小节: {section}")
        _, body = parse_front_matter(text)
        parsed = parse_sections(body, start_line=body_start_line(text, body))
        chosen = next(s for s in parsed if s["heading"] == picked)
        content = f"## {chosen['heading']}\n\n{chosen['text']}"
    else:
        content = text
    return {"path": path, "title": known[path]["title"], "content": content, "sections": headings}


def build_aliases(nodes: list[dict], manual: list[tuple[str, str]]) -> dict[str, list[str]]:
    known = {n["path"] for n in nodes}
    aliases: dict[str, list[str]] = defaultdict(set)
    for node in nodes:
        for alias in node["aliases_norm"]:
            aliases[alias].add(node["path"])
    for term, target in manual:
        if target in known:
            aliases[norm(term)].add(target)
    return {k: sorted(v) for k, v in sorted(aliases.items()) if k}


def git_head(repo: Path) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def build_index(
    repo: Path = REPO,
    tree_roots: Iterable[str] = DEFAULT_TREES,
    index_dir: Path = DEFAULT_INDEX,
    review_path: Path = DEFAULT_REVIEW,
    aliases_path: Path = DEFAULT_ALIASES,
    scenarios_path: Path | None = None,
) -> dict:
    if scenarios_path is None:
        scenarios_path = repo / "scenarios"
    nodes = iter_nodes(repo, tree_roots, review_path)
    node_paths = {n["path"] for n in nodes}
    configs, scenario_errors = validate_scenarios(repo, scenarios_path, node_paths)
    if scenario_errors:
        raise ValueError("场景配置校验失败: " + "；".join(scenario_errors))
    scenario_doc, membership = build_scenario_index(configs, node_paths)
    scenario_doc["source_hash"] = scenario_source_hash(scenarios_path)
    for node in nodes:
        node["scenarios"] = membership.get(node["path"], [])
    index_dir.mkdir(parents=True, exist_ok=True)
    graph = build_graph(nodes)
    aliases = build_aliases(nodes, read_manual_aliases(aliases_path))
    digest = source_hash(repo, tree_roots, review_path, aliases_path, scenarios_path)

    (index_dir / "nodes.jsonl").write_text(
        "".join(json.dumps(n, ensure_ascii=False, sort_keys=True) + "\n" for n in nodes),
        encoding="utf-8",
    )
    (index_dir / "graph.json").write_text(
        json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    trees = build_trees(nodes)
    trees["source_hash"] = digest
    (index_dir / "trees.json").write_text(
        json.dumps(trees, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )
    (index_dir / "aliases.json").write_text(
        json.dumps(aliases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (index_dir / "scenarios.json").write_text(
        json.dumps(scenario_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    db_path = index_dir / "fts.sqlite"
    if db_path.exists():
        db_path.unlink()
    db = sqlite3.connect(db_path)
    try:
        db.execute(
            "create virtual table nodes_fts using fts5("
            "path unindexed, title, title_en, aliases, keywords, questions, sections, body, sources, "
            "tokenize='trigram')"
        )
        for node in nodes:
            db.execute(
                "insert into nodes_fts(path, title, title_en, aliases, keywords, questions, sections, body, sources) "
                "values (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    node["path"],
                    node["title"],
                    node["title_en"],
                    " ".join(node["aliases"]),
                    "\n".join(" ".join(x["keywords"]) for x in node["keywords"]),
                    "\n".join(x["q"] + (" " + " ".join(x["aliases"]) if x["aliases"] else "") for x in node["questions"]),
                    "\n".join("<" + x["heading"] + ">\n" + x["text"] for x in node["sections"]),
                    node["body"],
                    "\n".join(node["sources"]),
                ),
            )
        db.execute("create table lineage (source text, relation text, target text, reason text, status text)")
        for edge in graph["lineage_edges"]:
            db.execute(
                "insert into lineage (source, relation, target, reason, status) values (?, ?, ?, ?, ?)",
                (edge["source"], edge["relation"], edge["target"], edge.get("reason", ""), edge["status"]),
            )
        db.execute("create table meta (key text primary key, value text)")
        for key, value in {
            "source_hash": digest,
            "node_count": str(len(nodes)),
            "generated_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds"),
        }.items():
            db.execute("insert into meta values (?, ?)", (key, value))
        db.commit()
    finally:
        db.close()

    manifest = {
        "schema_version": 2,
        "generated_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds"),
        "source_hash": digest,
        "node_count": len(nodes),
        "trees": list(tree_roots),
        "edges": len(graph["edges"]),
        "lineage_edges": len(graph["lineage_edges"]),
        "unresolved_edges": len(graph["unresolved_edges"]),
        "aliases": len(aliases),
        "scenario_count": len(scenario_doc["scenarios"]),
        "build_info": {
            "built_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds"),
            "git_head": git_head(repo),
            "files_scanned": len(nodes),
            "schema_version": 2,
        },
    }
    (index_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def verify_index(
    repo: Path = REPO,
    tree_roots: Iterable[str] = DEFAULT_TREES,
    index_dir: Path = DEFAULT_INDEX,
    review_path: Path = DEFAULT_REVIEW,
    aliases_path: Path = DEFAULT_ALIASES,
    scenarios_path: Path | None = None,
) -> dict:
    if scenarios_path is None:
        scenarios_path = repo / "scenarios"
    errors = []
    manifest_path = index_dir / "manifest.json"
    required = [manifest_path, index_dir / "nodes.jsonl", index_dir / "graph.json", index_dir / "trees.json", index_dir / "aliases.json", index_dir / "scenarios.json", index_dir / "fts.sqlite"]
    for path in required:
        if not path.exists():
            errors.append(f"缺少 {path}")
    if errors:
        return {"ok": False, "errors": errors}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = source_hash(repo, tree_roots, review_path, aliases_path, scenarios_path)
    if manifest.get("source_hash") != expected:
        errors.append("索引已过期：源文件哈希不一致")
    scenario_expected = scenario_source_hash(scenarios_path)
    scenario_doc = json.loads((index_dir / "scenarios.json").read_text(encoding="utf-8"))
    if scenario_doc.get("source_hash") != scenario_expected:
        errors.append("场景索引已过期：场景配置哈希不一致")
    nodes = [json.loads(line) for line in (index_dir / "nodes.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    indexed = {n["path"] for n in nodes}
    actual_nodes = {n["path"] for n in iter_nodes(repo, tree_roots, review_path)}
    missing = sorted(actual_nodes - indexed)
    extra = sorted(indexed - actual_nodes)
    if missing:
        errors.append(f"缺少节点：{missing[:3]}")
    if extra:
        errors.append(f"多余节点：{extra[:3]}")
    if manifest.get("node_count") != len(nodes):
        errors.append("manifest 节点数与 nodes.jsonl 不一致")
    trees_doc = json.loads((index_dir / "trees.json").read_text(encoding="utf-8"))
    if trees_doc.get("source_hash") != manifest.get("source_hash"):
        errors.append("树结构索引已过期：source_hash 不一致")
    tree_paths = [n["path"] for n in iter_tree_nodes(trees_doc.get("roots", []))]
    if len(tree_paths) != len(nodes) or set(tree_paths) != indexed:
        errors.append("树结构索引节点集合与 nodes.jsonl 不一致")
    graph = json.loads((index_dir / "graph.json").read_text(encoding="utf-8"))
    if manifest.get("lineage_edges") != len(graph.get("lineage_edges", [])):
        errors.append("manifest 子表关系数与 graph.json 不一致")
    db = sqlite3.connect(index_dir / "fts.sqlite")
    try:
        count = db.execute("select count(*) from nodes_fts").fetchone()[0]
        if count != len(nodes):
            errors.append(f"FTS 行数 {count} != nodes {len(nodes)}")
        lineage_count = db.execute("select count(*) from lineage").fetchone()[0]
        if lineage_count != len(graph.get("lineage_edges", [])):
            errors.append(f"lineage 表行数 {lineage_count} != 子表关系数 {len(graph.get('lineage_edges', []))}")
    finally:
        db.close()
    return {"ok": not errors, "errors": errors, "node_count": len(nodes), "source_hash": expected}


STOP_PHRASES = (
    "有什么区别", "有什么区别", "是什么", "什么是", "为什么", "怎么样", "怎么", "如何",
    "有哪些", "哪些", "哪个", "多少", "几种", "几类", "一般", "通常", "应该", "可以",
    "能不能", "是否", "需要", "要不要", "差别", "区别", "在哪", "一下", "一个", "这种", "这类",
)
STOP_WORDS = {"的", "了", "吗", "呢", "啊", "吧", "和", "与", "及", "跟", "对", "在", "有", "是", "这", "那", "它", "其", "中", "里"}


def query_terms(query: str) -> list[str]:
    text = norm(query)
    parts = text.split()
    terms = []
    for part in parts:
        for chunk in re.split(r"(?:和|与|及|跟|vs)", part):
            chunk = chunk.strip()
            for phrase in STOP_PHRASES:
                chunk = chunk.replace(phrase, " ")
            for word in chunk.split():
                if len(word) >= 2 and word not in STOP_WORDS:
                    terms.append(word)
    if not terms and text:
        terms.append(text)
    return list(dict.fromkeys(terms))


def load_nodes(index_dir: Path = DEFAULT_INDEX) -> dict[str, dict]:
    path = index_dir / "nodes.jsonl"
    return {n["path"]: n for n in (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())}


def _fts_search(db: sqlite3.Connection, match: str, limit: int) -> list[tuple[str, float]]:
    try:
        rows = db.execute(
            "select path, bm25(nodes_fts, 0, 6, 5, 6, 5, 4, 3, 1, 0.5) as score "
            "from nodes_fts where nodes_fts match ? order by score limit ?",
            (match, limit),
        ).fetchall()
    except sqlite3.OperationalError:
        return []
    return [(row[0], row[1]) for row in rows]


def _matched_section(node: dict, query: str) -> str:
    nq = norm(query)
    for q in node.get("questions", []):
        if norm(q["q"]) == nq or any(norm(alias) == nq for alias in q.get("aliases", [])):
            return q.get("section", "")
    for entry in node.get("keywords", []):
        if any(norm(word) == nq for word in entry["keywords"]):
            return entry.get("section", "")
    sections = node.get("sections", [])
    if not sections:
        return ""
    terms = query_terms(query)
    best = sections[0]["heading"]
    best_score = -1
    for section in sections:
        hay = norm(section["heading"] + " " + section["text"])
        score = sum(1 for term in terms if term in hay) * 2 + (1 if nq in hay else 0)
        if score > best_score:
            best_score = score
            best = section["heading"]
    return best


def _fallback(nodes: dict[str, dict], query: str, limit: int) -> list[tuple[str, float]]:
    nq = norm(query)
    terms = query_terms(query)
    scored = []
    for path, node in nodes.items():
        hay = norm(" ".join([
            node.get("title", ""), node.get("title_en", ""), " ".join(node.get("aliases", [])),
            " ".join(q["q"] for q in node.get("questions", [])),
            " ".join(w for entry in node.get("keywords", []) for w in entry["keywords"]),
            " ".join(s["heading"] + " " + s["text"] for s in node.get("sections", [])),
            node.get("body", ""),
        ]))
        score = sum(1 for term in terms if term in hay)
        if nq and nq in hay:
            score += 3
        if score:
            scored.append((path, -score))
    scored.sort(key=lambda x: (x[1], x[0]))
    return scored[:limit]


def search_index(
    query: str,
    top: int = 5,
    index_dir: Path = DEFAULT_INDEX,
    expand: bool = True,
    scenario: str | None = None,
    strict: bool = False,
) -> list[dict]:
    nodes = load_nodes(index_dir)
    graph = json.loads((index_dir / "graph.json").read_text(encoding="utf-8"))
    scenario_doc = json.loads((index_dir / "scenarios.json").read_text(encoding="utf-8")) if (index_dir / "scenarios.json").exists() else {"scenarios": []}
    scenario_nodes = None
    if scenario:
        match = next((s for s in scenario_doc.get("scenarios", []) if s.get("id") == scenario), None)
        if match is None:
            raise ValueError(f"未知场景: {scenario}")
        scenario_nodes = set(match.get("nodes", []))
    candidate_limit = max(top * 20, 100) if scenario and strict else max(top * 6, 30)
    db = sqlite3.connect(index_dir / "fts.sqlite")
    try:
        phrase = fts_quote(norm(query))
        terms = query_terms(query)
        term_query = " OR ".join(fts_quote(t) for t in terms) if terms else phrase
        merged: dict[str, float] = defaultdict(float)
        for match, weight in ((phrase, 3.0), (term_query, 1.0)):
            for rank, (path, _) in enumerate(_fts_search(db, match, candidate_limit)):
                merged[path] += weight / (60 + rank + 1)
        keyword_hits: set[str] = set()
        for column_match in (f"keywords : {phrase}", f"keywords : ({term_query})"):
            try:
                rows = db.execute(
                    "select path from nodes_fts where nodes_fts match ? limit ?",
                    (column_match, candidate_limit),
                ).fetchall()
                keyword_hits.update(row[0] for row in rows)
            except sqlite3.OperationalError:
                pass
        for path in keyword_hits:
            merged[path] += 1.0
        if not merged:
            for rank, (path, _) in enumerate(_fallback(nodes, query, candidate_limit)):
                merged[path] += 1.0 / (60 + rank + 1)
    finally:
        db.close()

    # Exact question/alias hits are the strongest signal: the node already
    # declares that this question belongs to it.
    nq = norm(query)
    for path, node in nodes.items():
        for q in node.get("questions", []):
            if norm(q["q"]) == nq:
                merged[path] += 2.0
            elif any(norm(alias) == nq for alias in q.get("aliases", [])):
                merged[path] += 1.2
        if nq and any(norm(word) == nq for entry in node.get("keywords", []) for word in entry["keywords"]):
            merged[path] += 0.8

    ordered = sorted(merged.items(), key=lambda x: (-x[1], x[0]))
    via = {path: "fts" for path, _ in ordered}
    if expand:
        seeds = ordered
        if strict and scenario_nodes is not None:
            seeds = [(path, score) for path, score in ordered if path in scenario_nodes]
        for path, score in seeds[:10]:
            for neighbor in graph.get("nodes", {}).get(path, {}).get("out", []) + graph.get("nodes", {}).get(path, {}).get("in", []):
                if strict and scenario_nodes is not None and neighbor not in scenario_nodes:
                    continue
                if neighbor not in merged and neighbor in nodes:
                    merged[neighbor] = max(merged[neighbor], score * 0.35)
                    via[neighbor] = "graph"
        for edge in graph.get("lineage_edges", []):
            if edge.get("status") != "resolved":
                continue
            src, dst = edge["source"], edge["target"]
            for anchor, neighbor in ((src, dst), (dst, src)):
                if anchor not in merged or neighbor in merged or neighbor not in nodes:
                    continue
                if strict and scenario_nodes is not None and (anchor not in scenario_nodes or neighbor not in scenario_nodes):
                    continue
                merged[neighbor] = max(merged[neighbor], merged[anchor] * 0.35)
                via[neighbor] = "lineage"
    ordered = sorted(merged.items(), key=lambda x: (-x[1], x[0]))
    if scenario_nodes is not None:
        if strict:
            ordered = [(path, score) for path, score in ordered if path in scenario_nodes]
        else:
            ordered = sorted(
                ordered,
                key=lambda x: (-(x[1] * (1.5 if x[0] in scenario_nodes else 1.0)), x[0]),
            )
    ordered = ordered[:top]
    results = []
    for path, score in ordered:
        node = nodes[path]
        results.append({
            "path": path,
            "title": node["title"],
            "score": round(score, 6),
            "matched_section": _matched_section(node, query),
            "sources": node.get("sources", []),
            "review_after": node.get("review_after"),
            "volatility": node.get("volatility"),
            "scenarios": node.get("scenarios", []),
            "via": via.get(path, "fts"),
            "keyword_hit": path in keyword_hits,
        })
    return results


def evaluate(eval_path: Path = REPO / "tools/kb-index/eval.jsonl", top: int = 5, index_dir: Path = DEFAULT_INDEX) -> dict:
    items = [json.loads(line) for line in eval_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = []
    hit = 0
    mrr_sum = 0.0
    section_hit = 0
    cite_hit = 0
    cite_total = 0
    for item in items:
        results = search_index(item["query"], top=top, index_dir=index_dir, expand=True)
        paths = [r["path"] for r in results]
        exact_rank = next((i + 1 for i, p in enumerate(paths) if p == item["expected_path"]), None)
        near_rank = next((i + 1 for i, p in enumerate(paths) if p in item["acceptable_near"]), None)
        found_rank = exact_rank or near_rank
        if found_rank:
            hit += 1
            if exact_rank:
                mrr_sum += 1.0 / exact_rank
        expected_result = next((r for r in results if r["path"] == item["expected_path"]), None)
        section_ok = bool(expected_result and expected_result["matched_section"] == item["expected_section"])
        if section_ok:
            section_hit += 1
        if item["must_cite"]:
            cite_total += 1
            if results and results[0]["sources"]:
                cite_hit += 1
        rows.append({
            "id": item["id"],
            "query": item["query"],
            "expected": item["expected_path"],
            "rank": found_rank,
            "exact_rank": exact_rank,
            "section_ok": section_ok,
            "top": results,
        })
    total = len(items)
    return {
        "total": total,
        "top": top,
        "recall_at_k": round(hit / total, 4) if total else 0,
        "mrr": round(mrr_sum / total, 4) if total else 0,
        "section_hit_rate": round(section_hit / total, 4) if total else 0,
        "citation_support_rate": round(cite_hit / cite_total, 4) if cite_total else 1.0,
        "rows": rows,
    }
