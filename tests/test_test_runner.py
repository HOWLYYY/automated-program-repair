from pathlib import Path
from apr.test_runner import run_pytest, _run_one_suite


def test_run_pytest_restores_buggy_file(tmp_path):
    # Minimal synthetic benchmark
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\ndef test_pos():\n    assert f() == 1\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\ndef test_neg():\n    assert f() == 2\n",
        encoding="utf-8",
    )

    original = (bdir / "buggy.py").read_text(encoding="utf-8")

    candidate = "def f():\n    return 2\n"
    _ = run_pytest(str(bdir), candidate)

    after = (bdir / "buggy.py").read_text(encoding="utf-8")
    assert after == original


def test_run_pytest_returns_pos_neg_fields(tmp_path):
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\ndef test_pos():\n    assert f() == 1\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\ndef test_neg():\n    assert f() == 2\n",
        encoding="utf-8",
    )

    res = run_pytest(str(bdir), (bdir / "buggy.py").read_text(encoding="utf-8"))

    for k in ["pos_passed", "pos_failed", "neg_passed", "neg_failed", "ok"]:
        assert k in res


def test_run_pytest_with_passing_tests(tmp_path):
    """Test when candidate passes all tests."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\ndef test_pos():\n    assert f() == 2\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\ndef test_neg():\n    assert f() != 1\n",
        encoding="utf-8",
    )

    candidate = "def f():\n    return 2\n"
    res = run_pytest(str(bdir), candidate)

    assert res["ok"] == True
    assert res["pos_ok"] == True
    assert res["neg_ok"] == True
    assert res["pos_passed"] >= 1
    assert res["neg_passed"] >= 1
    assert res["pos_failed"] == 0
    assert res["neg_failed"] == 0


def test_run_pytest_with_failing_tests(tmp_path):
    """Test when candidate fails some tests."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\ndef test_pos():\n    assert f() == 1\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\ndef test_neg():\n    assert f() == 2\n",
        encoding="utf-8",
    )

    # Candidate returns 1, so pos passes but neg fails
    candidate = "def f():\n    return 1\n"
    res = run_pytest(str(bdir), candidate)

    assert res["ok"] == False  # Not both suites pass
    assert res["pos_ok"] == True
    assert res["neg_ok"] == False
    assert res["neg_failed"] >= 1


def test_run_pytest_with_syntax_error(tmp_path):
    """Test when candidate has syntax error - should punish with 999 failed."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\ndef test_pos():\n    assert f() == 1\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\ndef test_neg():\n    assert f() == 2\n",
        encoding="utf-8",
    )

    # Invalid Python syntax
    candidate = "def f(\n    return invalid syntax\n"
    res = run_pytest(str(bdir), candidate)

    # Should fail hard with 999
    assert res["pos_failed"] == 999 or res["neg_failed"] == 999
    assert res["ok"] == False


def test_run_pytest_with_multiple_tests_in_file(tmp_path):
    """Test with multiple test functions in each file."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\n"
        "def test_pos1():\n    assert f() == 1\n\n"
        "def test_pos2():\n    assert f() > 0\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\n"
        "def test_neg1():\n    assert f() == 2\n\n"
        "def test_neg2():\n    assert f() == 3\n",
        encoding="utf-8",
    )

    candidate = "def f():\n    return 1\n"
    res = run_pytest(str(bdir), candidate)

    assert res["pos_passed"] == 2  # Both pos tests pass
    assert res["neg_failed"] == 2  # Both neg tests fail


def test_run_one_suite_with_passing_tests(tmp_path):
    """Test _run_one_suite directly with passing tests."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 5\n", encoding="utf-8")
    (bdir / "test_simple.py").write_text(
        "from buggy import f\n\ndef test_it():\n    assert f() == 5\n",
        encoding="utf-8",
    )

    ok, passed, failed, output = _run_one_suite(bdir, "test_simple.py")

    assert ok == True
    assert passed >= 1
    assert failed == 0


def test_run_one_suite_with_failing_tests(tmp_path):
    """Test _run_one_suite directly with failing tests."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 5\n", encoding="utf-8")
    (bdir / "test_simple.py").write_text(
        "from buggy import f\n\ndef test_it():\n    assert f() == 99\n",
        encoding="utf-8",
    )

    ok, passed, failed, output = _run_one_suite(bdir, "test_simple.py")

    assert ok == False
    assert failed >= 1


def test_run_one_suite_with_import_error(tmp_path):
    """Test _run_one_suite with import error - should punish with 999."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "test_bad.py").write_text(
        "from nonexistent_module import something\n\ndef test_it():\n    pass\n",
        encoding="utf-8",
    )

    ok, passed, failed, output = _run_one_suite(bdir, "test_bad.py")

    assert ok == False
    assert failed == 999  # Hard punishment for collection error


def test_run_pytest_restores_file_even_on_error(tmp_path):
    """Test that buggy.py is restored even when tests crash."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    original_content = "def f():\n    return 1\n"
    (bdir / "buggy.py").write_text(original_content, encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\ndef test_pos():\n    assert f() == 1\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\ndef test_neg():\n    assert f() == 2\n",
        encoding="utf-8",
    )

    # Use invalid syntax to cause error
    candidate = "def f(\n    invalid\n"
    
    try:
        _ = run_pytest(str(bdir), candidate)
    except:
        pass  # Even if exception, file should be restored

    # Verify original is restored
    restored = (bdir / "buggy.py").read_text(encoding="utf-8")
    assert restored == original_content


def test_run_pytest_includes_raw_output(tmp_path):
    """Test that raw pytest output is included in result."""
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text(
        "from buggy import f\n\ndef test_pos():\n    assert f() == 1\n",
        encoding="utf-8",
    )
    (bdir / "test_neg.py").write_text(
        "from buggy import f\n\ndef test_neg():\n    assert f() == 2\n",
        encoding="utf-8",
    )

    res = run_pytest(str(bdir), "def f():\n    return 1\n")

    assert "raw" in res
    assert "pos" in res["raw"]
    assert "neg" in res["raw"]
    assert isinstance(res["raw"]["pos"], str)
    assert isinstance(res["raw"]["neg"], str)
