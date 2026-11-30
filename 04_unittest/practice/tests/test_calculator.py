from mypkg.calculator import add, mul, sub


def test_add():
    assert add(1, 2) == 3


def test_sub():
    assert sub(10, 4) == 6


def test_mul():
    assert mul(10, 2) == 20


def test_add_wrong():
    assert add(2, 2) == 4
