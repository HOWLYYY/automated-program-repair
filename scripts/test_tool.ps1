# Running tool unit tests
Write-Host "== Running tool unit tests ==" -ForegroundColor Green
pytest tests/ -q

if ($LASTEXITCODE -eq 0) {
    Write-Host "OK: unit tests passed." -ForegroundColor Green
} else {
    Write-Host "FAILED: unit tests did not pass." -ForegroundColor Red
    exit 1
}
