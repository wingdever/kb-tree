#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m unittest discover -s skills/kb-tree/tests -p 'test_*.py'
python3 -m unittest discover -s tools/generate-raw/tests -p 'test_*.py'
python3 -m unittest discover -s tools/kb-health/tests -p 'test_*.py'
python3 -m unittest discover -s tools/kb-index/tests -p 'test_*.py'
python3 -m unittest discover -s tools/kb-mcp/tests -p 'test_*.py'
python3 -m unittest discover -s web/tests -p 'test_*.py'
python3 -m unittest discover -s tools/kb-content/tests -p 'test_*.py'
python3 -m unittest discover -s tools/md2ebook -p 'test_*.py'
python3 tools/kb-health/child_fanout.py --strict
python3 tools/kb-index/scenario.py check
for tree in trees/formal-structure trees/physical-world trees/biological-world trees/agentive-perceptual-systems trees/human-society trees/engineered-artifacts trees/humanities-artifacts; do
  python3 skills/kb-tree/scripts/lint.py "$tree"
done
