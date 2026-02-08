from buggy import in_range_inclusive

def test_neg_high_edge_should_be_true():
    assert in_range_inclusive(10, 0, 10) is True
