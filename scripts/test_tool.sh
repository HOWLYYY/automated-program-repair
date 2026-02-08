#!/usr/bin/env bash
set -euo pipefail

echo "== Running tool unit tests =="
pytest -q
echo "OK: unit tests passed."
