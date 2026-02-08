$BENCH_ROOT = "benchmarks"
$failed = $false

Write-Host "== Validating benchmarks =="

$benchmarks = Get-ChildItem -Path $BENCH_ROOT -Directory | Where-Object { $_.Name -match '^b[0-9]+' } | Sort-Object Name

foreach ($dir in $benchmarks) {
    Write-Host ""
    Write-Host "### $($dir.Name)"

    Push-Location $dir.FullName
    try {
        Write-Host "-> buggy.py: PosT should PASS"
        python -m pytest -q test_pos.py
        if ($LASTEXITCODE -ne 0) {
            Write-Error "PosT failed on buggy.py"
            $failed = $true
            continue
        }

        Write-Host "-> buggy.py: NegT should FAIL (expected)"
        python -m pytest -q test_neg.py
        if ($LASTEXITCODE -eq 0) {
            Write-Error "ERROR: NegT passed on buggy.py"
            $failed = $true
            continue
        } else {
            Write-Host "OK: NegT failed on buggy.py"
        }

        Write-Host "-> fixed.py: PosT and NegT should PASS"
        Copy-Item buggy.py buggy.py.bak -Force
        Copy-Item fixed.py buggy.py -Force

        python -m pytest -q test_pos.py
        if ($LASTEXITCODE -ne 0) {
            throw "PosT failed on fixed.py"
        }

        python -m pytest -q test_neg.py
        if ($LASTEXITCODE -ne 0) {
            throw "NegT failed on fixed.py"
        }

        Move-Item buggy.py.bak buggy.py -Force
        Write-Host "OK: benchmark validated."
    }
    catch {
        Write-Error $_
        $failed = $true
    }
    finally {
        if (Test-Path buggy.py.bak) {
            Move-Item buggy.py.bak buggy.py -Force
        }
        Pop-Location
    }
}

Write-Host ""
if ($failed) {
    Write-Host "One or more benchmarks failed."
    exit 1
}

Write-Host "All benchmarks validated."
