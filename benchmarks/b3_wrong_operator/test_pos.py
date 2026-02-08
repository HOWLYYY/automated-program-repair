from buggy import in_range_inclusive

def test_pos_true_middle():
    assert in_range_inclusive(5, 0, 10) is True

def test_pos_true_low_edge():
    assert in_range_inclusive(0, 0, 10) is True

def test_pos_false_outside():
    assert in_range_inclusive(-1, 0, 10) is False
