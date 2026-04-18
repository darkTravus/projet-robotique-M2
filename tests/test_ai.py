import math


def test_direction():
    dx = 1
    dy = 0
    d = math.hypot(dx, dy)
    assert d == 1