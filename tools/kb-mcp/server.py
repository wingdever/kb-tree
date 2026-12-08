#!/usr/bin/env python3
"""MCP server for kb-tree: index reads plus atomic node writes.

Reads go through the generated index. Write tools do atomic file replacement
only; they do not enforce knowledge conventions (four-field front matter,
naming, lint). The agent constructs content per skills/kb-tree and lints after.
Source changes make the index stale until tools/kb-index/build_index.py runs.
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kb-index"))
import kb_index as ki  # noqa: E402

SERVER_NAME = "kb-tree"
SERVER_VERSION = "0.2.0"
SUPPORTED_PROTOCOLS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
DEFAULT_PROTOCOL = "2025-06-18"

REPO = ki.REPO
TREES = list(ki.DEFAULT_TREES)
INDEX_DIR = ki.DEFAULT_INDEX
REVIEW = ki.DEFAULT_REVIEW
ALIASES = ki.DEFAULT_ALIASES
VERIFY_TTL = 10.0
_status_cache: dict = {"at": 0.0, "data": None}


def log(*args):
    print(*args, file=sys.stderr, flush=True)


def index_status(force: bool = False) -> dict:
    now = time.time()
    if not force and _status_cache["data"] is not None and now - _status_cache["at"] < VERIFY_TTL:
        return _status_cache["data"]
    try:
        data = ki.verify_index(REPO, TREES, INDEX_DIR, REVIEW, ALIASES)
    except Exception as exc:
        data = {"ok": False, "errors": [f"索引校验失败: {exc}"], "node_count": 0}
    _status_cache["at"] = now
    _status_cache["data"] = data
    return data


def _load_nodes() -> dict[str, dict]:
    return ki.load_nodes(INDEX_DIR)


def _load_graph() -> dict:
    return json.loads((INDEX_DIR / "graph.json").read_text(encoding="utf-8"))


def normalize_path(raw: str, nodes: dict[str, dict] | None = None) -> str:
    """Accept node dir, relative node dir, or a markdown path inside a node."""
    text = str(raw or "").strip().replace("\\", "/").strip("/")
    if not text:
        raise ValueError("path 不能为空")
    if text.endswith(".md"):
        text = text.rsplit("/", 1)[0] if "/" in text else ""
    nodes = nodes or _load_nodes()
    for candidate in (text, f"trees/{text}"):
        if candidate in nodes:
            return candidate
    raise ValueError(f"未知节点: {raw}")


def search_nodes(args: dict) -> dict:
    query = str(args.get("query", "")).strip()
    if not query:
        return {"query": "", "results": [], "index": index_status()}
    top = max(1, min(int(args.get("top", 5)), 50))
    expand = bool(args.get("expand", True))
    scenario = str(args.get("scenario") or "").strip() or None
    strict = bool(args.get("strict", False))
    results = ki.search_index(
        query,
        top=top,
        index_dir=INDEX_DIR,
        expand=expand,
        scenario=scenario,
        strict=strict,
    )
    return {
        "query": query,
        "scenario": scenario,
        "strict": strict,
        "results": results,
        "index": index_status(),
    }


def get_node(args: dict) -> dict:
    nodes = _load_nodes()
    path = normalize_path(args.get("path", ""), nodes)
    node = nodes[path]
    node_dir = REPO / path
    md = ki.node_md(node_dir)
    if md is None:
        raise ValueError(f"节点缺少 md: {path}")
    fields, body = ki.parse_front_matter(md.read_text(encoding="utf-8"))
    max_chars = max(0, int(args.get("max_chars", 0)))
    if max_chars:
        body = body[:max_chars]
    graph = _load_graph()
    return {
        "path": path,
        "title": node.get("title", ""),
        "title_en": node.get("title_en", ""),
        "description": node.get("description", ""),
        "description_zh": node.get("description_zh", ""),
        "front_matter": fields,
        "body": body,
        "sections": node.get("sections", []),
        "questions": node.get("questions", []),
        "links": _links_for(path, graph),
        "backlinks": _backlinks_for(path, graph),
        "object": node.get("object"),
        "lists": node.get("lists", []),
        "sources": node.get("sources", []),
        "review_after": node.get("review_after"),
        "scenarios": node.get("scenarios", []),
    }


def _links_for(path: str, graph: dict) -> dict:
    node = graph.get("nodes", {}).get(path, {"out": [], "in": []})
    out = []
    for edge in graph.get("edges", []):
        if edge.get("source") == path and edge.get("target") in node.get("out", []):
            out.append(edge)
    unresolved = [e for e in graph.get("unresolved_edges", []) if e.get("source") == path]
    return {"out": out, "unresolved": unresolved}


def _backlinks_for(path: str, graph: dict) -> list[dict]:
    node = graph.get("nodes", {}).get(path, {"out": [], "in": []})
    result = []
    for edge in graph.get("edges", []):
        if edge.get("target") == path and edge.get("source") in node.get("in", []):
            result.append(edge)
    return result


def get_links(args: dict) -> dict:
    nodes = _load_nodes()
    path = normalize_path(args.get("path", ""), nodes)
    return {"path": path, **_links_for(path, _load_graph())}


def get_backlinks(args: dict) -> dict:
    nodes = _load_nodes()
    path = normalize_path(args.get("path", ""), nodes)
    return {"path": path, "backlinks": _backlinks_for(path, _load_graph())}


def list_questions(args: dict) -> dict:
    nodes = _load_nodes()
    path_arg = str(args.get("path", "")).strip()
    paths = [normalize_path(path_arg, nodes)] if path_arg else sorted(nodes)
    limit = max(1, min(int(args.get("limit", 100)), 500))
    items = []
    total = 0
    for path in paths:
        for q in nodes[path].get("questions", []):
            total += 1
            if len(items) < limit:
                items.append({"path": path, **q})
    return {"total": total, "items": items}


# ---------------------------------------------------------------------------
# Write tools — atomic replacement, path safety only.
# Knowledge conventions are the agent's job (skills/kb-tree + lint afterwards).
# ---------------------------------------------------------------------------

_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


def _resolve_write_path(raw: str) -> Path:
    """Resolve a node directory under trees/; reject traversal and escapes."""
    trees_root = (REPO / "trees").resolve()
    text = str(raw or "").strip().replace("\\", "/").strip("/")
    if not text:
        raise ValueError("path 不能为空")
    if text.startswith("trees/"):
        text = text[len("trees/"):]
    parts = [p for p in text.split("/")]
    if any(p in ("", ".", "..") for p in parts):
        raise ValueError("节点路径不能含空段、. 或 ..")
    if not all(_NAME_RE.match(p) for p in parts):
        raise ValueError("节点路径只能用小写英文短名、数字、连字符（kebab-case）")
    target = (trees_root / Path(*parts)).resolve()
    if target != trees_root and trees_root not in target.parents:
        raise ValueError("节点路径必须在 trees/ 之下")
    return target


def _atomic_write(path: Path, content: str) -> dict:
    """Write via temp file + os.replace in the same directory (atomic rename)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".kb-mcp-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        # mkstemp creates 600; keep the original mode on replace, else use 644.
        os.chmod(tmp, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return {
        "path": str(path.relative_to(REPO)),
        "bytes": len(content.encode("utf-8")),
    }


def _write_result(label: str, written: dict) -> dict:
    _status_cache["at"] = 0.0  # force fresh status on next read
    return {
        "written": written,
        "index": index_status(force=True),
        "note": f"{label} 已落盘；源文件变更后索引过期，按 skills/kb-tree 跑 lint 并运行 "
                f"tools/kb-index/build_index.py 重建索引。",
    }


def write_node(args: dict) -> dict:
    """Create or replace a node's markdown file (directory + same-name md)."""
    node_dir = _resolve_write_path(args.get("path"))
    content = args.get("content")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("content 必须是非空字符串")
    md = node_dir / (node_dir.name + ".md")
    return _write_result("节点 md", _atomic_write(md, content))


def write_node_file(args: dict) -> dict:
    """Create or replace a helper file inside a node (object.json, links.csv, *.list.csv)."""
    node_dir = _resolve_write_path(args.get("path"))
    name = str(args.get("filename") or "").strip()
    if not _NAME_RE.match(name):
        raise ValueError("filename 只能用小写英文短名：object.json / links.csv / <node>.list.csv")
    content = args.get("content")
    if not isinstance(content, str):
        raise ValueError("content 必须是字符串")
    return _write_result("节点辅助文件", _atomic_write(node_dir / name, content))


def stats(_: dict | None = None) -> dict:
    nodes = _load_nodes()
    graph = _load_graph()
    manifest_path = INDEX_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    scenario_path = INDEX_DIR / "scenarios.json"
    scenario_doc = json.loads(scenario_path.read_text(encoding="utf-8")) if scenario_path.exists() else {"scenarios": []}
    questions = sum(len(n.get("questions", [])) for n in nodes.values())
    links = sum(len(n.get("links", [])) for n in nodes.values())
    objects = sum(1 for n in nodes.values() if n.get("object"))
    lists = sum(len(n.get("lists", [])) for n in nodes.values())
    scenario_nodes = sum(s.get("node_count", 0) for s in scenario_doc.get("scenarios", []))
    return {
        "nodes": len(nodes),
        "questions": questions,
        "links": links,
        "edges": len(graph.get("edges", [])),
        "unresolved_edges": len(graph.get("unresolved_edges", [])),
        "objects": objects,
        "object_coverage": round(objects / len(nodes), 4) if nodes else 0.0,
        "list_files": lists,
        "scenarios": {
            "count": len(scenario_doc.get("scenarios", [])),
            "memberships": scenario_nodes,
            "items": [
                {"id": s.get("id"), "name": s.get("name"), "parent": s.get("parent"), "inherit": s.get("inherit"), "node_count": s.get("node_count", 0)}
                for s in scenario_doc.get("scenarios", [])
            ],
        },
        "manifest": manifest,
        "index": index_status(),
    }


TOOLS = [
    {
        "name": "search_nodes",
        "description": "按自然语言问题检索 kb-tree 节点，返回节点路径、标题、命中章节、来源、场景归属与索引状态；可限定或加权到某个场景。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "自然语言问题或关键词"},
                "top": {"type": "integer", "description": "返回条数，默认 5，最大 50"},
                "expand": {"type": "boolean", "description": "是否做 links.csv 1 跳图扩展，默认 true"},
                "scenario": {"type": "string", "description": "可选场景 id，如 agent-dev；默认全库"},
                "strict": {"type": "boolean", "description": "true=只返回场景内节点；false=场景内加权，默认 false"},
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_node",
        "description": "读取一个节点的 front matter、正文、章节、问题、出链/反链、object 与清单元数据。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "节点目录或节点 md 路径，如 trees/human-society/economic-system/economic-resources/spatial-resources/niche-space/institutional-niche/career/resume"},
                "max_chars": {"type": "integer", "description": "正文截断字符数，0=全文，默认 0"},
            },
            "required": ["path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_links",
        "description": "列出一个节点的出链与未解析链接（缺失目标或自指）。",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_backlinks",
        "description": "列出引用某个节点的反链。",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "list_questions",
        "description": "列出问题夹具；可指定节点，也可列全库。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "可选，节点目录"},
                "limit": {"type": "integer", "description": "返回条数，默认 100，最大 500"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "stats",
        "description": "知识库统计：节点、问题、links、图边、object 覆盖率、清单文件与索引新鲜度。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "verify_index",
        "description": "检查索引是否与源文件一致；不一致时返回缺失节点或过期原因。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "write_node",
        "description": "创建或替换一个节点的 md（目录 + 同名 md）。只做原子写，不校验 front matter；按 skills/kb-tree 构造内容并在写后跑 lint。写后索引过期，需重建。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "节点目录，如 trees/agentive-perceptual-systems/artificial-intelligence/agent（可省略 trees/ 前缀）"},
                "content": {"type": "string", "description": "完整 md 文本，含四字段 front matter 与正文"},
            },
            "required": ["path", "content"],
            "additionalProperties": False,
        },
    },
    {
        "name": "write_node_file",
        "description": "创建或替换节点目录下的辅助文件：object.json、links.csv、<node>.list.csv。只做原子写；写后需重建索引。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "节点目录，如 trees/agentive-perceptual-systems/artificial-intelligence/agent"},
                "filename": {"type": "string", "description": "文件名，如 object.json、links.csv、agent.list.csv"},
                "content": {"type": "string", "description": "文件文本内容"},
            },
            "required": ["path", "filename", "content"],
            "additionalProperties": False,
        },
    },
]

RESOURCES = [
    {"uri": "kb://stats", "name": "知识库统计", "mimeType": "application/json"},
    {"uri": "kb://manifest", "name": "索引构建信息", "mimeType": "application/json"},
    {"uri": "kb://scenarios", "name": "场景闭包", "mimeType": "application/json"},
]


def call_tool(name: str, args: dict) -> dict:
    if name == "search_nodes":
        return search_nodes(args)
    if name == "get_node":
        return get_node(args)
    if name == "get_links":
        return get_links(args)
    if name == "get_backlinks":
        return get_backlinks(args)
    if name == "list_questions":
        return list_questions(args)
    if name == "stats":
        return stats(args)
    if name == "verify_index":
        return index_status(force=True)
    if name == "write_node":
        return write_node(args)
    if name == "write_node_file":
        return write_node_file(args)
    raise ValueError(f"未知工具: {name}")


def read_resource(uri: str) -> dict:
    if uri == "kb://stats":
        return stats({})
    if uri == "kb://manifest":
        path = INDEX_DIR / "manifest.json"
        if not path.exists():
            raise ValueError("manifest.json 不存在，请先运行 build_index.py")
        return json.loads(path.read_text(encoding="utf-8"))
    if uri == "kb://scenarios":
        path = INDEX_DIR / "scenarios.json"
        if not path.exists():
            raise ValueError("scenarios.json 不存在，请先运行 build_index.py")
        return json.loads(path.read_text(encoding="utf-8"))
    raise ValueError(f"未知资源: {uri}")


def send(msg: dict):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def reply(rid, result):
    send({"jsonrpc": "2.0", "id": rid, "result": result})


def error(rid, code, message):
    send({"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}})


def handle(msg: dict):
    method = msg.get("method")
    rid = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        want = params.get("protocolVersion", DEFAULT_PROTOCOL)
        ver = want if want in SUPPORTED_PROTOCOLS else DEFAULT_PROTOCOL
        reply(rid, {
            "protocolVersion": ver,
            "capabilities": {
                "tools": {"listChanged": False},
                "resources": {"subscribe": False, "listChanged": False},
            },
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
        })
        return
    if method in ("notifications/initialized", "notifications/cancelled"):
        return
    if method == "ping":
        reply(rid, {})
        return
    if method == "tools/list":
        reply(rid, {"tools": TOOLS})
        return
    if method == "tools/call":
        try:
            data = call_tool(params.get("name"), params.get("arguments") or {})
            reply(rid, {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}], "isError": False})
        except Exception as exc:
            reply(rid, {"content": [{"type": "text", "text": f"错误: {exc}"}], "isError": True})
        return
    if method == "resources/list":
        reply(rid, {"resources": RESOURCES})
        return
    if method == "resources/read":
        uri = params.get("uri")
        try:
            data = read_resource(uri)
            reply(rid, {"contents": [{"uri": uri, "mimeType": "application/json",
                                     "text": json.dumps(data, ensure_ascii=False, indent=2)}]})
        except Exception as exc:
            error(rid, -32602, str(exc))
        return
    if method == "prompts/list":
        reply(rid, {"prompts": []})
        return
    if rid is not None:
        error(rid, -32601, f"不支持的方法: {method}")


def main():
    status = index_status(force=True)
    log(f"{SERVER_NAME} MCP 就绪，index={INDEX_DIR}，fresh={status.get('ok')}")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        try:
            handle(msg)
        except Exception as exc:
            if msg.get("id") is not None:
                error(msg["id"], -32603, f"内部错误: {exc}")


if __name__ == "__main__":
    main()
