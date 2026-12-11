from pathlib import Path

import pytest

from apr.engine import run_repair
from apr.test_runner import open_benchmark


def _benchmark(tmp_path: Path) -> Path:
    bdir = tmp_path / "bench"
    bdir.mkdir()
    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text("def test_pos():\n    assert True\n", encoding="utf-8")
    (bdir / "test_neg.py").write_text("def test_neg():\n    assert True\n", encoding="utf-8")
    (bdir / "fault_localization.json").write_text('{"1": 1}', encoding="utf-8")
    return bdir


def test_search_size_is_capped():
    with pytest.raises(ValueError):
        run_repair("unused", pop_size=201, generations=1)


def test_buggy_symlink_is_rejected(tmp_path):
    outside = tmp_path / "outside.py"
    outside.write_text("x = 1\n", encoding="utf-8")
    bdir = _benchmark(tmp_path)
    buggy = bdir / "buggy.py"
    buggy.unlink()
    buggy.symlink_to(outside)
    with pytest.raises(ValueError):
        open_benchmark(bdir)
