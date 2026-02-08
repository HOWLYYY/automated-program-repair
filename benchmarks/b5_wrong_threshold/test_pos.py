from buggy import is_adult

def test_pos_definitely_adult():
    assert is_adult(30) is True

def test_pos_definitely_minor():
    assert is_adult(10) is False
