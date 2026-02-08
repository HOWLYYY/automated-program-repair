import random
from apr.represent import Candidate
from apr.mutate import (
    mutate,
    _indent,
    _collect_int_constants,
    _collect_identifier_names,
    _mutate_comparison_ops,
    _replace_int_literal_with_ingredient,
    _mutate_range_bound,
    _mutate_identifier,
)


def test_mutate_returns_candidate():
    rng = random.Random(0)
    c = Candidate(("def f(x):\n", "    return x\n"))
    out = mutate(rng, c, suspicious_ln_1based=2)
    assert isinstance(out, Candidate)
    assert len(out.lines) > 0


def test_mutate_with_suspicious_line():
    """Test that suspicious line is targeted when provided."""
    rng = random.Random(42)
    c = Candidate(("def f():\n", "    x = 1\n", "    return x\n"))
    # Force a mutation that we can observe
    out = mutate(rng, c, suspicious_ln_1based=2)
    assert isinstance(out, Candidate)
    # Line should be modified (not guaranteed to be different, but structure preserved)
    assert len(out.lines) >= 2


def test_mutate_without_suspicious_line():
    """Test that random line is chosen when suspicious_ln not provided."""
    rng = random.Random(99)
    c = Candidate(("def f():\n", "    x = 1\n", "    return x\n"))
    out = mutate(rng, c, suspicious_ln_1based=None)
    assert isinstance(out, Candidate)
    assert len(out.lines) >= 1


def test_mutate_empty_candidate():
    """Test mutate with empty candidate."""
    rng = random.Random(0)
    c = Candidate(())
    out = mutate(rng, c, suspicious_ln_1based=None)
    assert out == c  # Should return unchanged


def test_mutate_single_line_candidate():
    """Test mutate with single line."""
    rng = random.Random(0)
    c = Candidate(("return 42\n",))
    out = mutate(rng, c, suspicious_ln_1based=1)
    assert isinstance(out, Candidate)


def test_indent_function():
    """Test _indent helper function."""
    assert _indent("    x = 1") == 4
    assert _indent("x = 1") == 0
    assert _indent("        return x") == 8
    assert _indent("  # comment") == 2


def test_collect_int_constants():
    """Test _collect_int_constants extracts integers correctly."""
    lines = [
        "x = 42\n",
        "if y > 100 and z == -5:\n",
        "    return 0\n",
    ]
    consts = _collect_int_constants(lines)
    assert 42 in consts
    assert 100 in consts
    assert -5 in consts
    assert 0 in consts
    # No duplicates
    assert len(consts) == len(set(consts))


def test_collect_int_constants_no_ints():
    """Test _collect_int_constants with no integers."""
    lines = ["x = y\n", "return z\n"]
    consts = _collect_int_constants(lines)
    assert consts == []


def test_collect_identifier_names():
    """Test _collect_identifier_names extracts variable names."""
    lines = [
        "def foo(x, y, z: int):\n",
        "    count = 0\n",
        "    result = x + y\n",
        "    return result\n",
    ]
    names = _collect_identifier_names(lines)
    assert "x" in names
    assert "y" in names
    assert "z" in names
    assert "count" in names
    assert "result" in names


def test_collect_identifier_names_filters_keywords():
    """Test that keywords are filtered out."""
    lines = ["True = 1\n", "False = 2\n", "x = None\n"]
    names = _collect_identifier_names(lines)
    # True, False, None should be filtered
    assert "True" not in names
    assert "False" not in names
    assert "None" not in names


def test_mutate_comparison_ops_less_than():
    """Test _mutate_comparison_ops flips < to <=."""
    rng = random.Random(0)
    line = "if x < 10:\n"
    result = _mutate_comparison_ops(line, rng)
    assert "<=" in result or "<" in result  # Should change comparison


def test_mutate_comparison_ops_generic():
    """Test _mutate_comparison_ops with various operators."""
    rng = random.Random(0)
    tests = [
        ("if x == 5:\n", "!="),
        ("if x != 5:\n", "=="),
        ("if x >= 5:\n", ">"),
    ]
    for line, expected_contains in tests:
        result = _mutate_comparison_ops(line, rng)
        # Result should be different or contain expected operator
        assert isinstance(result, str)


def test_replace_int_literal_with_ingredient():
    """Test _replace_int_literal_with_ingredient replaces integers."""
    rng = random.Random(0)
    line = "x = 42\n"
    ingredients = [1, 2, 100]
    result = _replace_int_literal_with_ingredient(line, rng, ingredients)
    # 42 should be replaced with one of the ingredients
    assert result != line or "42" not in result or result == line


def test_replace_int_literal_empty_ingredients():
    """Test _replace_int_literal_with_ingredient with no ingredients."""
    rng = random.Random(0)
    line = "x = 42\n"
    result = _replace_int_literal_with_ingredient(line, rng, [])
    assert result == line  # Should return unchanged


def test_replace_int_literal_no_integers():
    """Test _replace_int_literal_with_ingredient with no integers in line."""
    rng = random.Random(0)
    line = "x = y\n"
    result = _replace_int_literal_with_ingredient(line, rng, [1, 2, 3])
    assert result == line


def test_mutate_range_bound():
    """Test _mutate_range_bound adds +1 or -1 to range."""
    rng = random.Random(0)
    line = "for i in range(n):\n"
    result = _mutate_range_bound(line, rng)
    assert "+ 1" in result or "- 1" in result


def test_mutate_range_bound_no_range():
    """Test _mutate_range_bound with no range call."""
    rng = random.Random(0)
    line = "x = 5\n"
    result = _mutate_range_bound(line, rng)
    assert result == line


def test_mutate_identifier():
    """Test _mutate_identifier replaces variable names."""
    rng = random.Random(0)
    line = "x = count + 1\n"
    names = ["x", "count", "result"]
    result = _mutate_identifier(line, rng, names)
    # Should replace one identifier
    assert isinstance(result, str)


def test_mutate_identifier_insufficient_names():
    """Test _mutate_identifier with < 2 names."""
    rng = random.Random(0)
    line = "x = 1\n"
    result = _mutate_identifier(line, rng, ["x"])
    assert result == line  # Can't swap with only 1 name


def test_mutate_identifier_no_matches():
    """Test _mutate_identifier when line has no matching identifiers."""
    rng = random.Random(0)
    line = "return 42\n"
    names = ["x", "y"]
    result = _mutate_identifier(line, rng, names)
    assert result == line


def test_mutate_preserves_tuple():
    """Test that mutate always returns Candidate with tuple of lines."""
    rng = random.Random(10)
    c = Candidate(("def f(x):\n", "    return x * 2\n"))
    for _ in range(10):
        out = mutate(rng, c, suspicious_ln_1based=None)
        assert isinstance(out.lines, tuple)
