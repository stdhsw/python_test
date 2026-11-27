from mypkg.calculator import add, sub


def test_add():
    assert add(1, 2) == 3


def test_sub():
    assert sub(10, 4) == 6


def test_add_wrong():
    assert add(2, 2) == 4
