# Run everything: unit tests, validation, and repair evaluation
Write-Host "========================================" -ForegroundColor Green
Write-Host "Running all tests and repairs" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Write-Host "`nStep 1: Running unit tests..." -ForegroundColor Cyan
.\scripts\test_tool.ps1
if ($LASTEXITCODE -ne 0) {
  Write-Host "ERROR: Unit tests failed" -ForegroundColor Red
  exit 1
}

Write-Host "`nStep 2: Validating benchmarks..." -ForegroundColor Cyan
.\scripts\validate_benchmarks.ps1
if ($LASTEXITCODE -ne 0) {
  Write-Host "ERROR: Benchmark validation failed" -ForegroundColor Red
  exit 1
}

Write-Host "`nStep 3: Running repair evaluation..." -ForegroundColor Cyan
.\scripts\eval_repair.ps1
if ($LASTEXITCODE -ne 0) {
  Write-Host "ERROR: Repair evaluation failed" -ForegroundColor Red
  exit 1
}

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "All tasks completed successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
