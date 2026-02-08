# Run multi-seed repair evaluation
param(
  [int]$POP = 30,
  [int]$GENS = 50,
  [array]$SEEDS = @(0, 1, 2, 3, 4)
)

$BENCH_ROOT = "benchmarks"

New-Item -ItemType Directory -Path "results" -Force | Out-Null
$OUT = "results/repair_results.csv"

"benchmark,seed,success,output_file" | Set-Content -Path $OUT

Write-Host "== Repair evaluation: pop=$POP gens=$GENS seeds=[$($SEEDS -join ' ')] ==" -ForegroundColor Green

$benchmarks = Get-ChildItem -Path $BENCH_ROOT -Directory | Where-Object { $_.Name -match '^b[0-9]+' } | Sort-Object Name

foreach ($bdir in $benchmarks) {
  $bname = $bdir.Name
  Write-Host ""
  Write-Host "### $bname" -ForegroundColor Cyan

  foreach ($s in $SEEDS) {
    Write-Host "-> seed=$s" -ForegroundColor Yellow
    $LOG = "results/${bname}_seed${s}.log"

    python -m apr.cli run "$($bdir.FullName)" --pop $POP --gens $GENS --seed $s | Tee-Object -FilePath $LOG

    if (Select-String -Path $LOG -Pattern "Repaired" -Quiet) {
      Add-Content -Path $OUT "$bname,$s,1,repaired.py"
    } else {
      Add-Content -Path $OUT "$bname,$s,0,best_candidate.py"
    }
  }
}

Write-Host ""
Write-Host "Results written to: $OUT" -ForegroundColor Green
