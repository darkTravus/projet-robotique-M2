from robot_survivor.model.entities import Robot, Zombie


def test_damage():
    z = Zombie(0,0,0.3,4,1,1)
    z.hp -= 2
    assert z.hp == 2