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
for tree in gtrees/formal-structure gtrees/physical-world gtrees/biological-world gtrees/agentive-perceptual-systems gtrees/human-society gtrees/engineered-artifacts gtrees/humanities-artifacts tables/vendor-entity tables/coding-agents tables/learn-claude-code tables/free-credit strees/software-engineering strees/agent-dev strees/rag tables/llm-hardware tables/agent-jobs gtrees/engineered-artifacts/agricultural-engineering tables/software-products specs/deepseek-api strees/computer strees/model-engineering strees/web-crawler tables/zero-to-one; do
  python3 skills/kb-tree/scripts/lint.py "$tree"
done
