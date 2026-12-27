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
for tree in gtrees/formal-structure gtrees/physical-world gtrees/biological-world gtrees/agentive-perceptual-systems gtrees/human-society gtrees/engineered-artifacts gtrees/humanities-artifacts tables/vendor-entity tables/coding-agents strees/learn-claude-code tables/free-credit tables/llm-hardware strees/agent-jobs tables/software-products tables/platforms strees/zero-to-one tables/android-intents tables/mobile-sim tables/mail-providers tables/enterprise-mail-providers strees/software-engineering strees/agent-dev strees/rag strees/computer strees/model-engineering strees/web-crawler strees/android strees/mail strees/mobile-sim specs/deepseek-api; do
  python3 skills/kb-tree/scripts/lint.py "$tree"
done
