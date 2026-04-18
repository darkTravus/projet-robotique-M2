def test_cooldown():
    cd=1
    dt=0.5
    cd=max(0,cd-dt)
    assert cd==0.5