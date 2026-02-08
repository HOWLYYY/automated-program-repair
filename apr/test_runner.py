import subprocess
from pathlib import Path
from typing import Dict, Tuple


def _run_one_suite(bdir: Path, test_file: str) -> Tuple[bool, int, int, str]:
    """
    Run pytest for a single test file and return:
    (ok, passed, failed, raw_output)

    ok == True means pytest exit code was 0 (all tests in that file passed).
    """
    proc = subprocess.run(
        ["pytest", "-q", "--import-mode=prepend", test_file],
        cwd=str(bdir),
        capture_output=True,
        text=True,
    )

    out = (proc.stdout or "") + "\n" + (proc.stderr or "")

    passed = 0
    failed = 0
    found = False

    # Parse typical pytest summary, e.g.:
    # "3 passed in 0.02s"
    # "2 failed, 1 passed in 0.03s"
    for line in out.splitlines():
        line = line.strip()
        if " in " in line and ("passed" in line or "failed" in line):
            parts = line.split(" in ")[0].split(",")
            for p in parts:
                p = p.strip()
                if p.endswith("passed"):
                    passed = int(p.split()[0])
                elif p.endswith("failed"):
                    failed = int(p.split()[0])
            found = True
            break

    # If pytest errored (syntax error, import error, collection error, etc.),
    # there may be no summary line. In that case punish hard.
    if proc.returncode != 0 and not found:
        failed = 999

    return proc.returncode == 0, passed, failed, out


def run_pytest(benchmark_dir: str, candidate_source: str) -> Dict:
    """
    Runs tests against 'candidate_source' by temporarily replacing buggy.py.
    """
    bdir = Path(benchmark_dir)

    buggy_path = bdir / "buggy.py"
    backup_path = bdir / "_buggy_backup.py"

    # backup original buggy.py and replace with candidate
    backup_path.write_text(buggy_path.read_text(encoding="utf-8"), encoding="utf-8")
    buggy_path.write_text(candidate_source, encoding="utf-8")

    try:
        pos_ok, pos_passed, pos_failed, pos_raw = _run_one_suite(bdir, "test_pos.py")  
        neg_ok, neg_passed, neg_failed, neg_raw = _run_one_suite(bdir, "test_neg.py") 
    finally:
        # restore original buggy.py no matter what
        buggy_path.write_text(backup_path.read_text(encoding="utf-8"), encoding="utf-8")
        backup_path.unlink(missing_ok=True)

    # "ok" means BOTH suites are clean
    ok = pos_ok and neg_ok 

    return {
        "ok": ok, 
        "pos_ok": pos_ok,  
        "neg_ok": neg_ok,  
        "pos_passed": pos_passed,  
        "pos_failed": pos_failed,  
        "neg_passed": neg_passed,  
        "neg_failed": neg_failed,  
        "raw": {"pos": pos_raw, "neg": neg_raw},  # keep outputs separate
    }
