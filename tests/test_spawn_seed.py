import random


def test_seed():
    r1=random.Random(1).random()
    r2=random.Random(1).random()
    assert r1==r2