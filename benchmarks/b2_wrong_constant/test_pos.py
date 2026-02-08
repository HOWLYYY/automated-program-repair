from buggy import clamp_0_10

def test_pos_inside_range():
    assert clamp_0_10(0) == 0
    assert clamp_0_10(5) == 5
    assert clamp_0_10(10) == 10

def test_pos_below_range():
    assert clamp_0_10(-1) == 0
    assert clamp_0_10(-999) == 0
