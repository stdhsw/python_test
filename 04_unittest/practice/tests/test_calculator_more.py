import pytest
from mypkg.calculator import add, div


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (1, 2, 3),
        (0, 0, 0),
        (-1, 1, 0),
    ],
)
def test_add_cases(a, b, expected):
    assert add(a, b) == expected


def test_div():
    assert div(10, 4) == 2.5


def test_div_by_zero():
    with pytest.raises(ValueError, match="0으로 나눌 수 없습니다."):
        div(1, 0)
