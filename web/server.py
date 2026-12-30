#!/usr/bin/env python3
"""Read-only local Web UI for kb-tree.

Run: python3 web/server.py --open
The server binds 127.0.0.1 by default and never writes to the knowledge base.
"""
from __future__ import annotations

import argparse
import csv
import json
import mimetypes
import os
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "kb-index"))
import kb_index as ki  # noqa: E402

REPO = ki.REPO
INDEX_DIR = ki.DEFAULT_INDEX
STATIC_DIR = Path(__file__).resolve().parent / "web"
SOURCE_FILE = Path(__file__).resolve()
AGENT_CONFIG = Path(__file__).resolve().parents[2] / "agent" / "user" / "kb-service.json"
MAX_ANSWER_BODY = 64 * 1024


class AgentUnavailable(Exception):
    pass


def agent_service_target() -> tuple[str, float]:
    """读取 agent 服务的配置真值；只允许转发到本机监听。"""
    try:
        data = json.loads(AGENT_CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise AgentUnavailable(f"无法读取 agent 服务配置 {AGENT_CONFIG}: {exc}") from exc
    if not isinstance(data, dict) or data.get("enabled") is not True:
        raise AgentUnavailable("agent kb-service 未启用")
    host = str(data.get("host") or "").strip()
    port = data.get("port")
    timeout = data.get("requestTimeoutMs")
    if host not in ("127.0.0.1", "localhost", "::1") or not isinstance(port, int) or not (0 <= port <= 65535):
        raise AgentUnavailable("agent kb-service 配置不是有效的本机监听地址")
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise AgentUnavailable("agent kb-service 配置缺少有效的 requestTimeoutMs")
    base = f"http://[{host}]:{port}" if host == "::1" else f"http://{host}:{port}"
    return base, (float(timeout) + 5000) / 1000


def proxy_agent(path: str, payload=None):
    base, timeout = agent_service_target()
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(
        base + path,
        data=body,
        headers=headers,
        method="POST" if body is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8")), resp.status
    except urllib.error.HTTPError as exc:
        with exc:
            raw = exc.read().decode("utf-8", errors="replace")
        try:
            return json.loads(raw), exc.code
        except ValueError as err:
            raise AgentUnavailable(f"agent kb-service 返回 HTTP {exc.code}") from err
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise AgentUnavailable(f"agent kb-service 不可达：{exc}") from exc
WATCHED_FILES = (
    SOURCE_FILE,
    STATIC_DIR / "index.html",
    STATIC_DIR / "app.js",
    STATIC_DIR / "style.css",
)


def code_version() -> int:
    version = 0
    for path in WATCHED_FILES:
        try:
            version = max(version, path.stat().st_mtime_ns)
        except OSError:
            pass
    return version


def watch_source() -> None:
    last = SOURCE_FILE.stat().st_mtime_ns
    while True:
        time.sleep(0.8)
        try:
            current = SOURCE_FILE.stat().st_mtime_ns
        except OSError:
            continue
        if current != last:
            time.sleep(0.4)
            try:
                if SOURCE_FILE.stat().st_mtime_ns != current:
                    last = SOURCE_FILE.stat().st_mtime_ns
                    continue
            except OSError:
                continue
            args = [a for a in sys.argv[1:] if a != "--open"]
            print("kb-web: 检测到 server.py 变更，正在重启…", flush=True)
            os.execv(sys.executable, [sys.executable, str(SOURCE_FILE)] + args)
        last = current


def load_nodes() -> dict[str, dict]:
    return ki.load_nodes(INDEX_DIR)


def load_graph() -> dict:
    return json.loads((INDEX_DIR / "graph.json").read_text(encoding="utf-8"))


def normalize_path(raw: str, nodes: dict[str, dict] | None = None) -> str:
    text = str(raw or "").strip().replace("\\", "/").strip("/")
    if text.endswith(".md"):
        text = text.rsplit("/", 1)[0] if "/" in text else ""
    nodes = nodes or load_nodes()
    for candidate in (text, f"gtrees/{text}", f"strees/{text}", f"tables/{text}", f"specs/{text}"):
        if candidate in nodes:
            return candidate
    raise ValueError(f"未知节点: {raw}")


def snippet(node: dict, query: str, width: int = 160) -> str:
    body = (node.get("body") or "").replace("\n", " ")
    q = query.strip().lower()
    pos = body.lower().find(q) if q else -1
    if pos < 0:
        return body[:width] + ("…" if len(body) > width else "")
    start = max(0, pos - width // 3)
    end = min(len(body), start + width)
    return ("…" if start else "") + body[start:end] + ("…" if end < len(body) else "")


def search(q: str, limit: int = 20, scenario: str | None = None, strict: bool = False) -> dict:
    query = str(q or "").strip()
    if not query:
        return {"query": "", "scenario": scenario, "strict": strict, "results": []}
    results = ki.search_index(
        query,
        top=max(1, min(limit, 50)),
        index_dir=INDEX_DIR,
        expand=True,
        scenario=scenario,
        strict=strict,
    )
    nodes = load_nodes()
    for item in results:
        item["snippet"] = snippet(nodes[item["path"]], query)
    return {"query": query, "scenario": scenario, "strict": strict, "results": results}


def build_tree(nodes: dict[str, dict]) -> dict:
    root = {"name": "trees", "path": "trees", "children": {}, "node": None}
    for path, node in nodes.items():
        parts = path.split("/")
        current = root
        for i, part in enumerate(parts):
            if i == 0:
                continue
            prefix = "/".join(parts[: i + 1])
            current = current["children"].setdefault(
                part, {"name": part, "path": prefix, "children": {}, "node": None}
            )
            if i == len(parts) - 1:
                current["node"] = {
                    "path": path, "title": node.get("title", ""), "tree": node.get("tree", ""),
                    "order": node.get("order", ki.DEFAULT_ORDER),
                }
    return _tree_list(root)


def _tree_list(node: dict) -> dict:
    children = [
        _tree_list(child)
        for _, child in sorted(
            node["children"].items(),
            key=lambda item: ((item[1]["node"] or {}).get("order", ki.DEFAULT_ORDER), item[0]),
        )
    ]
    return {
        "name": node["name"],
        "path": node["path"],
        "node": node["node"],
        "children": children,
    }


def node_detail(path: str) -> dict:
    nodes = load_nodes()
    path = normalize_path(path, nodes)
    node = nodes[path]
    md = ki.node_md(REPO / path)
    if md is None:
        raise ValueError(f"节点缺少 md: {path}")
    fields, body = ki.parse_front_matter(md.read_text(encoding="utf-8"))
    graph = load_graph()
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
        "links": _out_edges(path, graph),
        "backlinks": _in_edges(path, graph),
        "unresolved_links": [e for e in graph.get("unresolved_edges", []) if e.get("source") == path],
        "object": node.get("object"),
        "lists": node.get("lists", []),
        "sources": node.get("sources", []),
        "review_after": node.get("review_after"),
        "scenarios": node.get("scenarios", []),
    }


def save_node_body(path: str, body: str) -> dict:
    """写回节点正文，保留原 front matter；只接受已索引的节点路径。"""
    if not isinstance(body, str):
        raise ValueError("正文必须是字符串")
    nodes = load_nodes()
    path = normalize_path(path, nodes)
    target = ki.node_md(REPO / path)
    if target is None:
        raise ValueError(f"节点缺少 md: {path}")
    resolved = target.resolve()
    if REPO.resolve() not in resolved.parents:
        raise ValueError("节点文件不在知识库内")

    lines = resolved.read_text(encoding="utf-8").splitlines(keepends=True)
    prefix = ""
    if lines and lines[0].strip() == "---":
        end = None
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                end = idx
                break
        if end is None:
            raise ValueError("front matter 未闭合，拒绝写入")
        prefix = "".join(lines[: end + 1]).rstrip("\r\n") + "\n\n"

    new_text = prefix + body.rstrip("\n") + "\n"
    tmp = resolved.with_name(resolved.name + ".tmp")
    tmp.write_text(new_text, encoding="utf-8")
    os.replace(tmp, resolved)
    return {"path": path, "bytes": len(new_text.encode("utf-8"))}


def _out_edges(path: str, graph: dict) -> list[dict]:
    out = graph.get("nodes", {}).get(path, {}).get("out", [])
    return [e for e in graph.get("edges", []) if e.get("source") == path and e.get("target") in out]


def _in_edges(path: str, graph: dict) -> list[dict]:
    inc = graph.get("nodes", {}).get(path, {}).get("in", [])
    return [e for e in graph.get("edges", []) if e.get("target") == path and e.get("source") in inc]


def stats() -> dict:
    nodes = load_nodes()
    graph = load_graph()
    manifest_path = INDEX_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    scenario_path = INDEX_DIR / "scenarios.json"
    scenario_doc = json.loads(scenario_path.read_text(encoding="utf-8")) if scenario_path.exists() else {"scenarios": []}
    return {
        "nodes": len(nodes),
        "questions": sum(len(n.get("questions", [])) for n in nodes.values()),
        "links": sum(len(n.get("links", [])) for n in nodes.values()),
        "edges": len(graph.get("edges", [])),
        "unresolved_edges": len(graph.get("unresolved_edges", [])),
        "objects": sum(1 for n in nodes.values() if n.get("object")),
        "scenarios": {
            "count": len(scenario_doc.get("scenarios", [])),
            "items": [
                {"id": s.get("id"), "name": s.get("name"), "parent": s.get("parent"), "inherit": s.get("inherit"), "node_count": s.get("node_count", 0)}
                for s in scenario_doc.get("scenarios", [])
            ],
        },
        "manifest": manifest,
    }


def list_nodes() -> dict:
    nodes = load_nodes()
    items = [{"path": path, "title": node.get("title", ""), "tree": node.get("tree", "")} for path, node in sorted(nodes.items())]
    return {"count": len(items), "items": items}


def orphans() -> dict:
    nodes = load_nodes()
    graph = load_graph()
    items = [
        {"path": path, "title": node.get("title", "")}
        for path, node in sorted(nodes.items())
        if not graph.get("nodes", {}).get(path, {}).get("in")
    ]
    return {"count": len(items), "items": items}


def broken() -> dict:
    graph = load_graph()
    items = graph.get("unresolved_edges", [])
    return {"count": len(items), "items": items}


def _node_summary(nodes: dict[str, dict], path: str) -> dict:
    node = nodes[path]
    return {
        "path": path,
        "title": node.get("title", ""),
        "description": node.get("description_zh") or node.get("description", ""),
        "tree": node.get("tree", ""),
        "order": node.get("order", ki.DEFAULT_ORDER),
        "scenarios": node.get("scenarios", []),
    }


def _child_map(nodes: dict[str, dict]) -> dict[str, list[str]]:
    children: dict[str, list[str]] = {}
    for path in nodes:
        parent = "/".join(path.split("/")[:-1])
        if parent in nodes:
            children.setdefault(parent, []).append(path)
    for items in children.values():
        items.sort(key=lambda p: (nodes[p].get("order", ki.DEFAULT_ORDER), p))
    return children


def declared_children(path: str, nodes: dict[str, dict]) -> list[dict]:
    csv_path = REPO / path / "children.csv"
    if not csv_path.exists():
        return []
    items = []
    try:
        with csv_path.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None or set(reader.fieldnames) != {"name", "order"}:
                return []
            for row in reader:
                name = (row.get("name") or "").strip()
                if not name:
                    continue
                try:
                    order = float((row.get("order") or "").strip())
                except ValueError:
                    continue
                child_path = f"{path}/{name}"
                built = child_path in nodes
                items.append({
                    "name": name,
                    "path": child_path,
                    "order": int(order) if order.is_integer() else order,
                    "built": built,
                    "title": nodes[child_path].get("title", "") if built else "",
                })
    except (OSError, csv.Error):
        return []
    items.sort(key=lambda item: (item["order"], item["path"]))
    return items


def hierarchy(path: str = "", expand: str = "") -> dict:
    nodes = load_nodes()
    children = _child_map(nodes)
    manifest_path = INDEX_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    roots = sorted(
        (p for p in manifest.get("trees", []) if p in nodes),
        key=lambda p: (nodes[p].get("order", ki.DEFAULT_ORDER), p),
    )
    if not path or path.strip() == "trees":
        def make_items(paths):
            items = []
            for p in paths:
                item = _node_summary(nodes, p)
                item["children"] = [_node_summary(nodes, c) for c in children.get(p, [])]
                items.append(item)
            return items

        return {
            "mode": "roots",
            "roots": make_items([p for p in roots if p.startswith("gtrees/")]),
            "strees": make_items([p for p in roots if p.startswith("strees/")]),
            "tables": make_items([p for p in roots if p.startswith("tables/")]),
            "specs": make_items([p for p in roots if p.startswith("specs/")]),
        }

    focus = normalize_path(path, nodes)
    parent = "/".join(focus.split("/")[:-1])
    parent = parent if parent in nodes else None
    siblings = [p for p in children.get(parent, []) if p != focus] if parent else [p for p in roots if p != focus]
    uncles: list[str] = []
    grandparent = None
    great_uncles: list[str] = []
    if parent:
        grand = "/".join(parent.split("/")[:-1])
        if grand in nodes:
            uncles = [p for p in children[grand] if p != parent]
            grandparent = grand
            above = "/".join(grand.split("/")[:-1])
            great_uncles = (
                [p for p in children[above] if p != grand]
                if above in nodes else [p for p in roots if p != grand]
            )
        else:
            uncles = [p for p in roots if p != parent]
    child_paths = children.get(focus, [])
    requested = str(expand or "").strip()
    expand_candidates = child_paths if child_paths else [p for p in siblings if children.get(p)]
    expanded = requested if requested in expand_candidates else (expand_candidates[0] if expand_candidates else None)
    return {
        "mode": "focus",
        "focus": _node_summary(nodes, focus),
        "parent": _node_summary(nodes, parent) if parent else None,
        "siblings": [_node_summary(nodes, p) for p in siblings],
        "uncles": [_node_summary(nodes, p) for p in uncles],
        "grandparent": _node_summary(nodes, grandparent) if grandparent else None,
        "great_uncles": [_node_summary(nodes, p) for p in great_uncles],
        "children": [_node_summary(nodes, p) for p in child_paths],
        "declared_children": declared_children(focus, nodes),
        "expanded": expanded,
        "grandchildren": [_node_summary(nodes, p) for p in children.get(expanded, [])] if expanded else [],
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "kb-web/0.1"

    def log_message(self, fmt, *args):
        return

    def _local_ok(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0].strip("[]")
        return host in ("127.0.0.1", "localhost", "::1")

    def _json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _file(self, rel: str):
        path = (STATIC_DIR / rel).resolve()
        if STATIC_DIR not in path.parents and path != STATIC_DIR:
            self.send_error(403)
            return
        if not path.is_file():
            self.send_error(404)
            return
        body = path.read_bytes()
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if path.suffix in (".js", ".css"):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._local_ok():
            self.send_error(403)
            return
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        try:
            if path == "/api/stats":
                self._json(stats())
            elif path == "/api/tree":
                self._json(build_tree(load_nodes()))
            elif path == "/api/search":
                scenario = (query.get("scenario") or [""])[0].strip() or None
                strict = (query.get("strict") or ["false"])[0].lower() in ("1", "true", "yes")
                self._json(search((query.get("q") or [""])[0], int((query.get("limit") or ["20"])[0]), scenario, strict))
            elif path == "/api/node":
                self._json(node_detail((query.get("path") or [""])[0]))
            elif path == "/api/list":
                self._json(list_nodes())
            elif path == "/api/scenarios":
                scenario_path = INDEX_DIR / "scenarios.json"
                if not scenario_path.exists():
                    raise ValueError("scenarios.json 不存在，请先运行 build_index.py")
                self._json(json.loads(scenario_path.read_text(encoding="utf-8")))
            elif path == "/api/version":
                self._json({"version": code_version()})
            elif path == "/api/hierarchy":
                self._json(hierarchy(
                    (query.get("path") or [""])[0],
                    (query.get("expand") or [""])[0],
                ))
            elif path == "/api/orphans":
                self._json(orphans())
            elif path == "/api/broken":
                self._json(broken())
            elif path == "/api/kb-answer/run":
                run_id = (query.get("runId") or [""])[0].strip()
                if not run_id.isdigit():
                    raise ValueError("runId 必须是数字")
                data, code = proxy_agent(f"/v1/kb-answer/runs/{run_id}")
                self._json(data, code)
            elif path in ("/", "/index.html"):
                self._file("index.html")
            elif path == "/app.js":
                self._file("app.js")
            elif path == "/style.css":
                self._file("style.css")
            elif path == "/vendor/mermaid.min.js":
                self._file("vendor/mermaid.min.js")
            else:
                self.send_error(404)
        except AgentUnavailable as exc:
            self._json({"error": str(exc)}, 503)
        except ValueError as exc:
            self._json({"error": str(exc)}, 400)
        except Exception as exc:
            self._json({"error": f"内部错误: {exc}"}, 500)

    def do_POST(self):
        if not self._local_ok():
            self.send_error(403)
            return
        path = urlparse(self.path).path
        if path not in ("/api/node", "/api/kb-answer"):
            self.send_error(405)
            return
        try:
            length = int((self.headers.get("Content-Length") or "0").strip() or 0)
            if path == "/api/kb-answer":
                if length <= 0 or length > MAX_ANSWER_BODY:
                    raise ValueError("请求体为空或过大")
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(payload, dict) or not isinstance(payload.get("q"), str) or not payload["q"].strip():
                    raise ValueError('请求体必须是含非空 "q" 的 JSON 对象')
                data, code = proxy_agent("/v1/kb-answer", {"q": payload["q"].strip()})
                self._json(data, code)
                return
            if length <= 0 or length > 10 * 1024 * 1024:
                raise ValueError("请求体为空或过大")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict) or "body" not in payload:
                raise ValueError("请求体必须是含 body 的 JSON 对象")
            self._json(save_node_body(payload.get("path", ""), payload["body"]))
        except AgentUnavailable as exc:
            self._json({"error": str(exc)}, 503)
        except ValueError as exc:
            self._json({"error": str(exc)}, 400)
        except Exception as exc:
            self._json({"error": f"内部错误: {exc}"}, 500)


def serve(host: str = "127.0.0.1", port: int = 8766, open_browser: bool = False):
    httpd = ThreadingHTTPServer((host, port), Handler)
    threading.Thread(target=watch_source, daemon=True).start()
    if open_browser:
        webbrowser.open(f"http://{host}:{port}/")
    print(f"kb-web: http://{host}:{port}/", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


def main():
    parser = argparse.ArgumentParser(description="Read-only Web UI for kb-tree")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    serve(args.host, args.port, args.open)


if __name__ == "__main__":
    main()
