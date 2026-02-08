#!/usr/bin/env bash
set -euo pipefail

BENCH_ROOT="benchmarks"

echo "== Validating benchmarks =="

for bdir in "$BENCH_ROOT"/*; do
  [ -d "$bdir" ] || continue
  echo ""
  echo "### $(basename "$bdir")"

  echo "-> buggy.py: PosT should PASS"
  (cd "$bdir" && python -m pytest -q test_pos.py)

  echo "-> buggy.py: NegT should FAIL (expected)"
  set +e
  (cd "$bdir" && python -m pytest -q test_neg.py)
  CODE=$?
  set -e
  if [ "$CODE" -eq 0 ]; then
    echo "ERROR: NegT passed on buggy.py"
    exit 1
  else
    echo "OK: NegT failed on buggy.py"
  fi

  echo "-> fixed.py: PosT and NegT should PASS"
  (cd "$bdir" && cp buggy.py buggy.py.bak && cp fixed.py buggy.py)
  (cd "$bdir" && python -m pytest -q test_pos.py)
  (cd "$bdir" && python -m pytest -q test_neg.py)
  (cd "$bdir" && mv buggy.py.bak buggy.py)

  echo "OK: benchmark validated."
done

echo ""
echo "All benchmarks validated."
