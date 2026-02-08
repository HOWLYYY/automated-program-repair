from apr.represent import Candidate


def test_candidate_creation():
    """Test basic Candidate creation."""
    c = Candidate(("line1\n", "line2\n"))
    assert c.lines == ("line1\n", "line2\n")


def test_candidate_text():
    """Test that text() joins lines correctly."""
    c = Candidate(("def f():\n", "    return 1\n"))
    assert c.text() == "def f():\n    return 1\n"


def test_candidate_text_empty():
    """Test text() with empty candidate."""
    c = Candidate(())
    assert c.text() == ""


def test_candidate_hash():
    """Test that hash() returns consistent hash."""
    c1 = Candidate(("x = 1\n", "return x\n"))
    c2 = Candidate(("x = 1\n", "return x\n"))
    # Same content should produce same hash
    assert c1.hash() == c2.hash()


def test_candidate_hash_different_content():
    """Test that different content produces different hash."""
    c1 = Candidate(("x = 1\n",))
    c2 = Candidate(("x = 2\n",))
    # Different content should produce different hash (highly likely)
    assert c1.hash() != c2.hash()


def test_candidate_hash_is_string():
    """Test that hash returns a string."""
    c = Candidate(("test\n",))
    h = c.hash()
    assert isinstance(h, str)
    assert len(h) == 40  # SHA1 produces 40 hex characters


def test_candidate_immutable():
    """Test that Candidate is immutable (frozen dataclass)."""
    c = Candidate(("x = 1\n",))
    try:
        c.lines = ("x = 2\n",)
        assert False, "Should not be able to modify frozen dataclass"
    except AttributeError:
        pass  # Expected


def test_candidate_equality():
    """Test that Candidates with same lines are equal."""
    c1 = Candidate(("x = 1\n", "y = 2\n"))
    c2 = Candidate(("x = 1\n", "y = 2\n"))
    c3 = Candidate(("x = 1\n", "y = 3\n"))
    assert c1 == c2
    assert c1 != c3


def test_candidate_single_line():
    """Test Candidate with single line."""
    c = Candidate(("return 42\n",))
    assert len(c.lines) == 1
    assert c.text() == "return 42\n"


def test_candidate_multiline_content():
    """Test Candidate with realistic Python code."""
    lines = (
        "def factorial(n):\n",
        "    if n <= 1:\n",
        "        return 1\n",
        "    return n * factorial(n - 1)\n",
    )
    c = Candidate(lines)
    text = c.text()
    assert "def factorial(n):" in text
    assert "return n * factorial(n - 1)" in text
    assert len(c.lines) == 4


def test_candidate_hash_stability():
    """Test that hash is stable across multiple calls."""
    c = Candidate(("x = 1\n", "y = 2\n"))
    h1 = c.hash()
    h2 = c.hash()
    h3 = c.hash()
    assert h1 == h2 == h3
