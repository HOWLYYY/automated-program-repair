#!/usr/bin/env bash
set -euo pipefail

bash scripts/test_tool.sh
bash scripts/validate_benchmarks.sh
bash scripts/eval_repair.sh
