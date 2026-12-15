#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

MONTH="$(date +%Y-%m)"
REPORT="reports/monthly-${MONTH}.md"
mkdir -p reports

{
  echo "# 月度收口 $(date +%F)"
  echo
  echo "## 周检"
  echo '```text'
  bash tools/routine/weekly.sh || echo "（周检未全绿，见上）"
  echo '```'
  echo
  echo "## 重复与近重复"
  echo '```text'
  python3 tools/routine/near_duplicates.py --top 20 || true
  echo '```'
  echo
  echo "## 链接图"
  echo '```text'
  python3 tools/links-graph/links_graph.py --top 20 || true
  echo '```'
  echo
  echo "## 健康度"
  echo '```text'
  python3 tools/kb-health/kb_health.py || true
  echo '```'
} >"$REPORT" 2>&1

cat "$REPORT"
echo
echo "报告已写入：$REPORT"
