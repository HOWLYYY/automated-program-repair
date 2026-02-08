#!/usr/bin/env bash
set -euo pipefail

POP="${POP:-30}"
GENS="${GENS:-50}"
SEEDS="${SEEDS:-0 1 2 3 4}"
BENCH_ROOT="benchmarks"

mkdir -p results
OUT="results/repair_results.csv"

echo "benchmark,seed,success,output_file" > "$OUT"

echo "== Repair evaluation: pop=$POP gens=$GENS seeds=[$SEEDS] =="

for bdir in "$BENCH_ROOT"/*; do
  [ -d "$bdir" ] || continue
  bname="$(basename "$bdir")"
  echo ""
  echo "### $bname"

  for s in $SEEDS; do
    echo "-> seed=$s"
    LOG="results/${bname}_seed${s}.log"

    python -m apr.cli run "$bdir" --pop "$POP" --gens "$GENS" --seed "$s" | tee "$LOG"

    if grep -q "✅ Repaired" "$LOG"; then
      echo "$bname,$s,1,repaired.py" >> "$OUT"
    else
      echo "$bname,$s,0,best_candidate.py" >> "$OUT"
    fi
  done
done

echo ""
echo "Results written to: $OUT"
