from buggy import count_evens_upto

def test_pos_n_equals_1():
    assert count_evens_upto(1) == 1  # {0}

def test_pos_n_equals_5():
    assert count_evens_upto(5) == 3  # {0,2,4}
