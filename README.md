# Automated Program Repair Tool

A Python implementation of GenProg-style automated program repair using genetic programming.

## Quick Start

| Task | Linux/macOS | Windows |
|------|-----------|---------|
| Run unit tests | `bash scripts/test_tool.sh` | `.\scripts\test_tool.ps1` |
| Validate benchmarks | `bash scripts/validate_benchmarks.sh` | `.\scripts\validate_benchmarks.ps1` |
| Run repair evaluation | `bash scripts/eval_repair.sh` | `.\scripts\eval_repair.ps1` |
| Run everything | `bash scripts/reproduce_all.sh` | `.\scripts\reproduce_all.ps1` |

## Overview

This tool repairs single-file Python programs using:

- Genetic algorithm-based search
- Spectrum-based fault localization
- Line-based mutation operators
- Fitness-guided test-based validation

## Limits

The repair loop writes a candidate over `buggy.py` and runs that benchmark's pytest files. Only point it at a directory you trust: the tests execute with your user account.

Before that run, `buggy.py`, `test_pos.py`, and `test_neg.py` have to be real files inside the directory. A repair also needs `fault_localization.json` the same way. A link that points outside the directory is rejected. A candidate larger than one million characters is rejected. `pop_size` and `generations` must be from 1 to 200. Each pytest suite is stopped after 30 seconds.

## Requirements

- Python 3.11+
- pytest

## Installation

**On Linux/macOS:**

```bash
pip install pytest
```

**On Windows:**

```powershell
pip install pytest
```

## Usage

**Run the repair tool on a benchmark:**

Linux/macOS/Windows:

```bash
python -m apr.cli run benchmarks/<benchmark_name>
```

**Configure search parameters:**

Linux/macOS/Windows:

```bash
python -m apr.cli run benchmarks/<benchmark_name> --pop-size <pop_size> --generations <generations> --seed <seed>
```

**Example:**

```bash
python -m apr.cli run benchmarks/b1_off_by_one --pop 30 --gens 50 --seed 0
```

## Project Structure

```
apr/                     # Repair tool implementation
  cli.py                 # Command-line interface
  engine.py              # Main genetic algorithm loop
  mutate.py              # Mutation operators
  represent.py           # Program variant representation
  test_runner.py         # Test execution wrapper
  fault_localization.py  # Fault localization utilities

benchmarks/              # Test benchmarks
  b1_off_by_one/         # Off-by-one loop error
  b2_wrong_constant/     # Incorrect constant value
  b3_wrong_operator/     # Wrong comparison operator
  b4_wrong_return/       # Wrong return variable
  b5_wrong_threshold/    # Incorrect threshold value

tests/                   # Unit tests for the tool
```

## Benchmarks

Each benchmark contains:

- buggy.py: Program with a bug
- fixed.py: Correct reference implementation
- test_pos.py: Tests that pass on buggy code
- test_neg.py: Tests that fail on buggy code
- fault_localization.json: Pre-computed suspiciousness weights
- repaired.py: Generated repair (if successful)
- best_candidate.py: Best candidate (if not successful)

## Running Unit Tests

**On Linux/macOS:**

```bash
bash scripts/test_tool.sh
```

**On Windows (PowerShell):**

```powershell
.\scripts\test_tool.ps1
```

Or run directly without script:

```bash
pytest tests/ -q
```

## Validate All Benchmarks

**On Linux/macOS:**

```bash
bash scripts/validate_benchmarks.sh
```

**On Windows (PowerShell):**

```powershell
.\scripts\validate_benchmarks.ps1
```

## Run Multi-Seed Repair Evaluation

**On Linux/macOS:**

```bash
bash scripts/eval_repair.sh
```

**On Windows (PowerShell):**

```powershell
.\scripts\eval_repair.ps1
```

Or with custom parameters:

```powershell
.\scripts\eval_repair.ps1 -POP 30 -GENS 50 -SEEDS @(0, 1, 2, 3, 4)
```

## Run Everything

**On Linux/macOS:**

```bash
bash scripts/reproduce_all.sh
```

**On Windows (PowerShell):**

```powershell
.\scripts\reproduce_all.ps1
```

## Mutation Operators

- Statement replacement/insertion/deletion
- Comparison operator flips (`<` ↔ `<=`, `>` ↔ `>=`, etc.)
- Integer constant replacement
- Range bound adjustments (`range(n)` → `range(n+1)`)
- Identifier substitutions

## Fault Localization

Uses spectrum-based weighting:

- Weight 1: Lines covered only by failing tests
- Weight 0.1: Lines covered by both passing and failing tests
- Weight 0: Uncovered lines

## Limitations

- Single-file programs only
- Assumes bugs fixable by line-level mutations
- Does not support all Python language features
- Patch minimization not implemented
