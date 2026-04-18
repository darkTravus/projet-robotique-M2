def test_slow_timer():
    slow = 2
    dt = 1
    slow = max(0, slow - dt)
    assert slow == 1