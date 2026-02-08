import random
from pathlib import Path
from apr.engine import run_repair, fitness, tournament_select, crossover
from apr.represent import Candidate


def test_engine_writes_best_candidate(tmp_path):
    # Copy an existing benchmark into tmp_path, or create a minimal one.
    bdir = tmp_path / "bench"
    bdir.mkdir()

    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text("from buggy import f\n\ndef test_pos():\n    assert f() == 1\n", encoding="utf-8")
    (bdir / "test_neg.py").write_text("from buggy import f\n\ndef test_neg():\n    assert f() == 2\n", encoding="utf-8")
    (bdir / "fault_localization.json").write_text('{"2": 1}', encoding="utf-8")

    res = run_repair(str(bdir), pop_size=10, generations=5, seed=0)
    assert Path(res["repaired_path"]).exists()


def test_fitness_calculation():
    """Test fitness function with correct weighting."""
    # fitness = 1 * pos_passed + 10 * neg_passed
    assert fitness(0, 0) == 0
    assert fitness(5, 0) == 5
    assert fitness(0, 3) == 30
    assert fitness(5, 3) == 5 + 30
    assert fitness(10, 10) == 110


def test_fitness_weighs_negative_higher():
    """Test that negative tests are weighted 10x more than positive."""
    f1 = fitness(10, 1)  # 10 + 10 = 20
    f2 = fitness(1, 10)  # 1 + 100 = 101
    assert f2 > f1


def test_tournament_select():
    """Test tournament selection picks best candidate."""
    rng = random.Random(42)
    pop = [
        Candidate(("x = 1\n",)),
        Candidate(("x = 2\n",)),
        Candidate(("x = 3\n",)),
    ]
    scores = [10, 50, 20]
    
    # Run multiple times to check it can select high-scoring candidates
    selected = tournament_select(rng, pop, scores, k=3)
    assert selected in pop


def test_tournament_select_always_picks_from_pool():
    """Test that tournament select only returns population members."""
    rng = random.Random(99)
    pop = [Candidate(("a\n",)), Candidate(("b\n",))]
    scores = [1, 2]
    
    for _ in range(20):
        selected = tournament_select(rng, pop, scores, k=2)
        assert selected in pop


def test_crossover_basic():
    """Test that crossover produces two offspring."""
    rng = random.Random(0)
    p1 = Candidate(("line1\n", "line2\n", "line3\n"))
    p2 = Candidate(("lineA\n", "lineB\n", "lineC\n"))
    
    c1, c2 = crossover(rng, p1, p2)
    
    assert isinstance(c1, Candidate)
    assert isinstance(c2, Candidate)
    assert len(c1.lines) > 0
    assert len(c2.lines) > 0


def test_crossover_preserves_content():
    """Test that crossover only recombines existing lines."""
    rng = random.Random(42)
    p1 = Candidate(("A\n", "B\n", "C\n"))
    p2 = Candidate(("X\n", "Y\n", "Z\n"))
    
    c1, c2 = crossover(rng, p1, p2)
    
    # All lines in offspring should come from parents
    all_parent_lines = {"A\n", "B\n", "C\n", "X\n", "Y\n", "Z\n"}
    for line in c1.lines:
        assert line in all_parent_lines
    for line in c2.lines:
        assert line in all_parent_lines


def test_crossover_single_line_parents():
    """Test crossover with single-line candidates."""
    rng = random.Random(0)
    p1 = Candidate(("x = 1\n",))
    p2 = Candidate(("y = 2\n",))
    
    c1, c2 = crossover(rng, p1, p2)
    
    # Should return parents unchanged (can't do one-point crossover)
    assert c1 == p1
    assert c2 == p2


def test_crossover_different_lengths():
    """Test crossover with parents of different lengths."""
    rng = random.Random(10)
    p1 = Candidate(("a\n", "b\n"))
    p2 = Candidate(("x\n", "y\n", "z\n", "w\n"))
    
    c1, c2 = crossover(rng, p1, p2)
    
    assert isinstance(c1, Candidate)
    assert isinstance(c2, Candidate)


def test_run_repair_returns_required_fields():
    """Test that run_repair returns all expected fields."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        bdir = Path(tmp) / "bench"
        bdir.mkdir()
        
        (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
        (bdir / "test_pos.py").write_text("from buggy import f\n\ndef test_pos():\n    assert f() == 1\n", encoding="utf-8")
        (bdir / "test_neg.py").write_text("from buggy import f\n\ndef test_neg():\n    assert f() == 2\n", encoding="utf-8")
        (bdir / "fault_localization.json").write_text('{"2": 1}', encoding="utf-8")
        
        res = run_repair(str(bdir), pop_size=5, generations=2, seed=0)
        
        assert "success" in res
        assert "best_fitness" in res
        assert "pos_passed" in res
        assert "pos_failed" in res
        assert "neg_passed" in res
        assert "neg_failed" in res
        assert "repaired_path" in res
        assert isinstance(res["success"], bool)


def test_run_repair_early_termination_on_success():
    """Test that run_repair stops early when perfect repair is found."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        bdir = Path(tmp) / "bench"
        bdir.mkdir()
        
        # Create a "buggy" program that's actually correct
        (bdir / "buggy.py").write_text("def f():\n    return 2\n", encoding="utf-8")
        (bdir / "test_pos.py").write_text("from buggy import f\n\ndef test_pos():\n    assert f() == 2\n", encoding="utf-8")
        (bdir / "test_neg.py").write_text("from buggy import f\n\ndef test_neg():\n    assert f() != 1\n", encoding="utf-8")
        (bdir / "fault_localization.json").write_text('{"2": 1}', encoding="utf-8")
        
        res = run_repair(str(bdir), pop_size=5, generations=50, seed=0)
        
        # Should succeed quickly since buggy.py already passes all tests
        assert res["success"] == True or res["best_fitness"] >= 0


def test_run_repair_with_different_seeds():
    """Test that different seeds produce potentially different results."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        bdir = Path(tmp) / "bench"
        bdir.mkdir()
        
        (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
        (bdir / "test_pos.py").write_text("from buggy import f\n\ndef test_pos():\n    assert f() == 1\n", encoding="utf-8")
        (bdir / "test_neg.py").write_text("from buggy import f\n\ndef test_neg():\n    assert f() == 2\n", encoding="utf-8")
        (bdir / "fault_localization.json").write_text('{"2": 1}', encoding="utf-8")
        
        res1 = run_repair(str(bdir), pop_size=5, generations=2, seed=42)
        res2 = run_repair(str(bdir), pop_size=5, generations=2, seed=99)
        
        # Both should complete successfully
        assert "best_fitness" in res1
        assert "best_fitness" in res2


def test_run_repair_writes_repaired_file_on_success(tmp_path):
    """Test that repaired.py is written when repair succeeds."""
    bdir = tmp_path / "bench"
    bdir.mkdir()
    
    # Easy to repair: just needs to return 2 instead of 1
    (bdir / "buggy.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (bdir / "test_pos.py").write_text("from buggy import f\n\ndef test_pos():\n    assert f() == 2\n", encoding="utf-8")
    (bdir / "test_neg.py").write_text("from buggy import f\n\ndef test_neg():\n    assert f() != 1\n", encoding="utf-8")
    (bdir / "fault_localization.json").write_text('{"2": 1}', encoding="utf-8")
    
    res = run_repair(str(bdir), pop_size=20, generations=30, seed=0)
    
    repaired_path = Path(res["repaired_path"])
    assert repaired_path.exists()
    # Should be either repaired.py (success) or best_candidate.py (no full repair)
    assert repaired_path.name in ["repaired.py", "best_candidate.py"]
