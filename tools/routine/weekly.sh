#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

echo "== 重建索引 =="
python3 tools/kb-index/build_index.py >/dev/null
echo "== 索引新鲜度 =="
python3 tools/kb-index/verify.py
echo "== 50 条评测 =="
python3 tools/kb-index/evaluate.py --strict
echo "== 四棵树巡检 =="
bash tools/check.sh
echo "== 健康度 =="
python3 tools/kb-health/kb_health.py
echo "== 复查队列与截至日期 =="
python3 tools/kb-content/stage4_audit.py --strict
echo "== 引用可达性 =="
python3 tools/ref-check/ref_check.py --strict --timeout 10 --retries 2
