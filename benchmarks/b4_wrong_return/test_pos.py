from buggy import max2

def test_pos_b_greater():
    assert max2(1, 3) == 3

def test_pos_equal():
    assert max2(5, 5) == 5
