from buggy import clamp_0_10

def test_neg_above_range():
    assert clamp_0_10(11) == 10
    assert clamp_0_10(999) == 10
