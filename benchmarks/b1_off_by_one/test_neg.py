from buggy import count_evens_upto

def test_neg_n_equals_0():
    assert count_evens_upto(0) == 1  # {0}

def test_neg_n_equals_2():
    assert count_evens_upto(2) == 2  # {0,2}

def test_neg_n_equals_10():
    assert count_evens_upto(10) == 6  # {0,2,4,6,8,10}
