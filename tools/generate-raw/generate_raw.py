#!/usr/bin/env python3
"""从公开地址重建被 .gitignore 忽略的 raw/ 层。

raw/ 只保留在本地，不进入公开仓库；本脚本读取已提交的 manifest.json，
按清单里的公开 URL、目标路径和校验值把 raw/ 拉回来。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = Path(__file__).with_name("manifest.json")
UA = "kb-tree-generate-raw/1.0 (+https://gitee.com/wingdever/kb-tree)"
KINDS = {"http_file", "html_article"}
VERIFY_MODES = {"sha256", "size", "none"}


class ManifestError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def human_size(n: int | None) -> str:
    if n is None:
        return "-"
    units = ["B", "KB", "MB", "GB"]
    value = float(n)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f}{unit}" if unit != "B" else f"{int(value)}B"
        value /= 1024
    return f"{n}B"


def safe_rel_path(value: str, field: str, prefix: str = "raw/") -> str:
    if not isinstance(value, str) or not value:
        raise ManifestError(f"{field} 不能为空")
    if value.startswith("/") or value.startswith("\\"):
        raise ManifestError(f"{field} 必须是仓库内相对路径: {value}")
    p = PurePosixPath(value)
    if ".." in p.parts:
        raise ManifestError(f"{field} 不允许包含 ..: {value}")
    if not value.startswith(prefix):
        raise ManifestError(f"{field} 必须位于 {prefix} 下: {value}")
    return value


def load_manifest(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as e:
        raise ManifestError(f"读清单失败: {e}")
    except json.JSONDecodeError as e:
        raise ManifestError(f"清单不是合法 JSON: {e}")

    if data.get("schema_version") != 1:
        raise ManifestError("schema_version 必须为 1")

    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise ManifestError("items 必须是非空数组")

    private = data.get("private_paths", [])
    if not isinstance(private, list):
        raise ManifestError("private_paths 必须是数组")

    root_prefix = data.get("root_prefix", "raw/")
    if (
        not isinstance(root_prefix, str) or not root_prefix.endswith("/")
        or root_prefix.startswith("/") or root_prefix.startswith("\\")
        or ".." in PurePosixPath(root_prefix).parts
    ):
        raise ManifestError("root_prefix 必须是以 / 结尾的仓库内相对路径")

    seen = set()
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise ManifestError(f"items[{i}] 不是对象")
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id:
            raise ManifestError(f"items[{i}].id 不能为空")
        if item_id in seen:
            raise ManifestError(f"id 重复: {item_id}")
        seen.add(item_id)

        item["path"] = safe_rel_path(item.get("path"), f"{item_id}.path", root_prefix)
        for private_path in private:
            if item["path"] == private_path or item["path"].startswith(private_path.rstrip("/") + "/"):
                raise ManifestError(f"{item_id} 指向私有路径 {private_path}，清单不允许")

        url = item.get("url")
        if not isinstance(url, str) or urlparse(url).scheme not in {"http", "https"}:
            raise ManifestError(f"{item_id}.url 必须是 http/https 地址")

        kind = item.get("kind")
        if kind not in KINDS:
            raise ManifestError(f"{item_id}.kind 必须是 {sorted(KINDS)} 之一")

        verify = item.get("verify")
        if verify is None:
            verify = "sha256" if item.get("sha256") else ("size" if item.get("bytes") else "none")
            item["verify"] = verify
        if verify not in VERIFY_MODES:
            raise ManifestError(f"{item_id}.verify 必须是 {sorted(VERIFY_MODES)} 之一")

        for key in ("extract_markdown", "extract_text"):
            if item.get(key):
                item[key] = safe_rel_path(item[key], f"{item_id}.{key}", root_prefix)

        if item.get("bytes") is not None and (not isinstance(item["bytes"], int) or item["bytes"] < 0):
            raise ManifestError(f"{item_id}.bytes 必须是非负整数")
        if item.get("sha256") is not None and not isinstance(item["sha256"], str):
            raise ManifestError(f"{item_id}.sha256 必须是字符串")
    return data


def check_item(item: dict, root: Path) -> tuple[str, str]:
    path = root / item["path"]
    if not path.exists():
        return "missing", item["path"]

    if item["verify"] == "sha256":
        expected = item.get("sha256")
        if not expected:
            return "bad", "verify=sha256 但未提供 sha256"
        actual = sha256_file(path)
        if actual != expected:
            return "sha256-mismatch", f"期望 {expected[:12]}…，实际 {actual[:12]}…"
    elif item["verify"] == "size":
        expected = item.get("bytes")
        if expected is not None and path.stat().st_size != expected:
            return "size-mismatch", f"期望 {expected}，实际 {path.stat().st_size}"

    for key in ("extract_markdown", "extract_text"):
        derived = item.get(key)
        if derived:
            dpath = root / derived
            if not dpath.exists() or dpath.stat().st_size == 0:
                return "derived-missing", derived

    return "ok", human_size(path.stat().st_size)


def select_items(items: list[dict], args) -> list[dict]:
    chosen = items
    if args.collection:
        chosen = [i for i in chosen if i.get("collection") in set(args.collection)]
    if args.only:
        wanted = set()
        for value in args.only:
            wanted.update(x.strip() for x in value.split(",") if x.strip())
        known = {i["id"] for i in chosen}
        missing = wanted - known
        if missing:
            raise ManifestError(f"未知 id: {', '.join(sorted(missing))}")
        chosen = [i for i in chosen if i["id"] in wanted]
    return chosen


def curl_download(url: str, dest: Path, timeout: int) -> None:
    curl = shutil.which("curl")
    if not curl:
        raise RuntimeError("未找到 curl")
    tmp = dest.with_name(dest.name + ".part")
    cmd = [
        curl, "-L", "--fail", "--silent", "--show-error",
        "--retry", "3", "--retry-delay", "2",
        "--connect-timeout", "15", "--max-time", str(timeout),
        "-A", UA, "-o", str(tmp), url,
    ]
    try:
        subprocess.run(cmd, check=True, timeout=timeout + 20)
    except Exception:
        if tmp.exists():
            tmp.unlink(missing_ok=True)
        raise


def urllib_download(url: str, dest: Path, timeout: int) -> None:
    tmp = dest.with_name(dest.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response, tmp.open("wb") as out:
            shutil.copyfileobj(response, out)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {url}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"下载失败: {e.reason}") from e
    finally:
        if tmp.exists() and tmp.stat().st_size == 0:
            tmp.unlink(missing_ok=True)


def download(url: str, dest: Path, item: dict, timeout: int) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    try:
        if shutil.which("curl"):
            curl_download(url, dest, timeout)
        else:
            urllib_download(url, dest, timeout)

        if not tmp.exists():
            raise RuntimeError("下载后没有生成临时文件")
        if item["verify"] == "sha256":
            expected = item.get("sha256")
            actual = sha256_file(tmp)
            if not expected or actual != expected:
                raise RuntimeError(f"sha256 校验失败: 期望 {expected}，实际 {actual}")
        elif item["verify"] == "size":
            expected = item.get("bytes")
            if expected is not None and tmp.stat().st_size != expected:
                raise RuntimeError(f"大小校验失败: 期望 {expected}，实际 {tmp.stat().st_size}")

        os.replace(tmp, dest)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)


def extract_html_article(html: str, base_url: str) -> str:
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        BeautifulSoup = None

    if BeautifulSoup is not None:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form", "iframe"]):
            tag.decompose()
        root = soup.select_one("#content_views") or soup.select_one("article") or soup.body or soup
        title = soup.title.get_text(" ", strip=True) if soup.title else ""
        lines: list[str] = []
        if title:
            lines.append(f"# {title}")
        for el in root.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "pre"]):
            text = el.get_text("\n" if el.name == "pre" else " ", strip=True)
            if not text:
                continue
            if el.name.startswith("h") and len(el.name) == 2 and el.name[1].isdigit():
                lines.append("#" * int(el.name[1]) + " " + text)
            elif el.name == "li":
                lines.append("- " + text.replace("\n", " "))
            elif el.name == "pre":
                lines.append("```\n" + text + "\n```")
            else:
                lines.append(text)
        return "\n\n".join(lines).strip() + "\n"

    # 没有 bs4 时的最小后备：保留可见文本，结构会丢失
    from html.parser import HTMLParser

    class TextParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.parts: list[str] = []
            self.skip = 0

        def handle_starttag(self, tag, attrs):
            if tag in {"script", "style", "nav", "header", "footer", "aside", "form", "iframe"}:
                self.skip += 1

        def handle_endtag(self, tag):
            if tag in {"script", "style", "nav", "header", "footer", "aside", "form", "iframe"} and self.skip:
                self.skip -= 1

        def handle_data(self, data):
            if not self.skip:
                text = " ".join(data.split())
                if text:
                    self.parts.append(text)

    parser = TextParser()
    parser.feed(html)
    return "\n\n".join(parser.parts).strip() + "\n"


def ensure_html_article(item: dict, root: Path) -> None:
    source = root / item["path"]
    html = source.read_text(encoding="utf-8", errors="replace")
    target = root / item["extract_markdown"]
    target.parent.mkdir(parents=True, exist_ok=True)
    markdown = extract_html_article(html, item["url"])
    target.write_text(markdown, encoding="utf-8")


def ensure_pdf_text(item: dict, root: Path) -> None:
    pdf = root / item["path"]
    target = root / item["extract_text"]
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise RuntimeError("未找到 pdftotext，无法生成派生文本")
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".part")
    try:
        subprocess.run([pdftotext, "-layout", str(pdf), str(tmp)], check=True)
        os.replace(tmp, target)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)


def ensure_derived(item: dict, root: Path) -> None:
    if item.get("extract_markdown"):
        ensure_html_article(item, root)
    if item.get("extract_text"):
        ensure_pdf_text(item, root)


def cmd_list(items: list[dict], root: Path, as_json: bool) -> int:
    rows = []
    for item in items:
        status, detail = check_item(item, root)
        rows.append({"id": item["id"], "status": status, "detail": detail, "path": item["path"]})
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    for row in rows:
        print(f"{row['status']:<15} {row['id']:<42} {row['path']}")
    return 0


def cmd_verify(items: list[dict], root: Path) -> int:
    bad = 0
    for item in items:
        status, detail = check_item(item, root)
        if status != "ok":
            bad += 1
            print(f"FAIL {status:<15} {item['id']}: {detail}")
        else:
            print(f"OK   {item['id']}")
    print(f"\n{len(items) - bad}/{len(items)} 项通过")
    return 0 if bad == 0 else 1


def cmd_fetch(items: list[dict], root: Path, args) -> int:
    ok = skipped = failed = 0
    for item in items:
        dest = root / item["path"]
        status, detail = check_item(item, root)

        if dest.exists() and not args.force:
            if args.missing and status != "missing":
                skipped += 1
                print(f"SKIP {item['id']}（已存在）")
                continue
            if status == "ok":
                skipped += 1
                print(f"SKIP {item['id']}（校验通过）")
                continue
            if status == "derived-missing":
                if args.dry_run:
                    print(f"WOULD DERIVE {item['id']} -> {detail}")
                    continue
                try:
                    ensure_derived(item, root)
                    ok += 1
                    print(f"DERIVE {item['id']} -> {detail}")
                except Exception as e:
                    failed += 1
                    print(f"FAIL {item['id']}: 派生文件失败: {e}")
                continue
            if args.missing:
                skipped += 1
                print(f"SKIP {item['id']}（存在但校验不通过，--missing 不修复）")
                continue

        if args.dry_run:
            print(f"WOULD FETCH {item['id']} <- {item['url']}")
            continue

        try:
            download(item["url"], dest, item, args.timeout)
            if item.get("extract_markdown") or item.get("extract_text"):
                ensure_derived(item, root)
            status, detail = check_item(item, root)
            if status != "ok":
                raise RuntimeError(f"下载后校验不通过: {status} {detail}")
            ok += 1
            print(f"FETCH {item['id']} -> {item['path']}")
        except Exception as e:
            failed += 1
            print(f"FAIL {item['id']}: {e}")

    print(f"\n完成: {ok} 成功, {skipped} 跳过, {failed} 失败")
    return 0 if failed == 0 else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="从公开地址重建 gitignored raw/ 层")
    ap.add_argument("command", choices=["list", "verify", "fetch"], help="list / verify / fetch")
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST), help="清单 JSON 路径")
    ap.add_argument("--only", action="append", help="只处理指定 id，可重复或逗号分隔")
    ap.add_argument("--collection", action="append", help="只处理指定 collection，可重复")
    ap.add_argument("--missing", action="store_true", help="只补缺失文件")
    ap.add_argument("--force", action="store_true", help="已存在也重新下载")
    ap.add_argument("--dry-run", action="store_true", help="只打印计划，不下载")
    ap.add_argument("--timeout", type=int, default=300, help="单文件下载超时秒数")
    ap.add_argument("--json", action="store_true", help="list 输出 JSON")
    args = ap.parse_args()

    root = REPO
    try:
        data = load_manifest(Path(args.manifest))
        items = select_items(data["items"], args)
    except ManifestError as e:
        print(f"清单错误: {e}", file=sys.stderr)
        return 2
    if not items:
        print("没有选中任何条目", file=sys.stderr)
        return 2

    if args.command == "list":
        return cmd_list(items, root, args.json)
    if args.command == "verify":
        return cmd_verify(items, root)
    return cmd_fetch(items, root, args)


if __name__ == "__main__":
    raise SystemExit(main())
