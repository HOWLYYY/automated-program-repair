import random
import json
import pytest
from pathlib import Path
from apr.fault_localization import load_weights, weighted_line_choice


def test_fault_localization_load_and_sample(tmp_path):
    bdir = tmp_path / "bench"
    bdir.mkdir()
    (bdir / "fault_localization.json").write_text('{"4": 0.1, "7": 1}', encoding="utf-8")

    w = load_weights(str(bdir))
    assert w[4] == 0.1 and w[7] == 1.0

    rng = random.Random(0)
    ln = weighted_line_choice(rng, w)
    assert ln in (4, 7)


def test_load_weights_converts_string_keys_to_int():
    """Test that string keys in JSON are converted to integers."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        bdir = Path(tmp)
        (bdir / "fault_localization.json").write_text('{"10": 0.5, "20": 1.5}', encoding="utf-8")
        
        w = load_weights(str(bdir))
        
        # Keys should be integers, not strings
        assert 10 in w
        assert 20 in w
        assert "10" not in w
        assert w[10] == 0.5
        assert w[20] == 1.5


def test_load_weights_converts_values_to_float():
    """Test that values are converted to float."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        bdir = Path(tmp)
        (bdir / "fault_localization.json").write_text('{"5": 1, "6": 2}', encoding="utf-8")
        
        w = load_weights(str(bdir))
        
        assert isinstance(w[5], float)
        assert isinstance(w[6], float)
        assert w[5] == 1.0
        assert w[6] == 2.0


def test_load_weights_with_empty_json(tmp_path):
    """Test load_weights with empty JSON object."""
    bdir = tmp_path / "bench"
    bdir.mkdir()
    (bdir / "fault_localization.json").write_text('{}', encoding="utf-8")
    
    w = load_weights(str(bdir))
    
    assert w == {}
    assert len(w) == 0


def test_load_weights_missing_file():
    """Test that load_weights raises error when file doesn't exist."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        with pytest.raises(FileNotFoundError):
            load_weights(str(tmp))


def test_load_weights_invalid_json(tmp_path):
    """Test that load_weights raises error on invalid JSON."""
    bdir = tmp_path / "bench"
    bdir.mkdir()
    (bdir / "fault_localization.json").write_text('{"invalid json', encoding="utf-8")
    
    with pytest.raises(json.JSONDecodeError):
        load_weights(str(bdir))


def test_weighted_line_choice_respects_weights():
    """Test that weighted_line_choice picks lines according to their weights."""
    rng = random.Random(42)
    weights = {1: 0.0001, 2: 100.0}  # Line 2 should be picked almost always
    
    picks = [weighted_line_choice(rng, weights) for _ in range(100)]
    
    # With such skewed weights, line 2 should dominate
    assert picks.count(2) > picks.count(1)


def test_weighted_line_choice_with_zero_weights():
    """Test weighted_line_choice with all zero weights."""
    rng = random.Random(0)
    weights = {1: 0.0, 2: 0.0, 3: 0.0}
    
    result = weighted_line_choice(rng, weights)
    
    assert result is None


def test_weighted_line_choice_with_empty_dict():
    """Test weighted_line_choice with empty weights dict."""
    rng = random.Random(0)
    weights = {}
    
    result = weighted_line_choice(rng, weights)
    
    assert result is None


def test_weighted_line_choice_with_negative_weights():
    """Test weighted_line_choice filters out negative weights."""
    rng = random.Random(0)
    weights = {1: -1.0, 2: 1.0, 3: -0.5}
    
    # Should only pick line 2 (positive weight)
    picks = [weighted_line_choice(rng, weights) for _ in range(10)]
    
    assert all(p == 2 for p in picks)


def test_weighted_line_choice_with_single_line():
    """Test weighted_line_choice with only one line."""
    rng = random.Random(0)
    weights = {5: 1.0}
    
    result = weighted_line_choice(rng, weights)
    
    assert result == 5


def test_weighted_line_choice_deterministic_with_seed():
    """Test that same seed produces same results."""
    weights = {1: 0.3, 2: 0.7}
    
    rng1 = random.Random(123)
    result1 = weighted_line_choice(rng1, weights)
    
    rng2 = random.Random(123)
    result2 = weighted_line_choice(rng2, weights)
    
    assert result1 == result2


def test_weighted_line_choice_returns_last_on_boundary():
    """Test that weighted_line_choice handles accumulation boundary correctly."""
    rng = random.Random(999)
    weights = {10: 0.5, 20: 0.5, 30: 0.5}
    
    # Should return one of the valid lines
    result = weighted_line_choice(rng, weights)
    
    assert result in [10, 20, 30]


def test_weighted_line_choice_with_very_small_weights():
    """Test weighted_line_choice with very small but positive weights."""
    rng = random.Random(0)
    weights = {1: 0.0001, 2: 0.0002}
    
    result = weighted_line_choice(rng, weights)
    
    # Should still return a valid line
    assert result in [1, 2]


def test_weighted_line_choice_with_mixed_positive_and_zero():
    """Test that zero weights are filtered out correctly."""
    rng = random.Random(0)
    weights = {1: 0.0, 2: 1.0, 3: 0.0, 4: 2.0}
    
    picks = [weighted_line_choice(rng, weights) for _ in range(50)]
    
    # Should only pick lines 2 and 4
    assert all(p in [2, 4] for p in picks)
    assert 2 in picks
    assert 4 in picks
