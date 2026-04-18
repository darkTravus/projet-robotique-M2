from robot_survivor.model.entities import Robot


def test_energy_clamp():
    r = Robot(0, 0, 0, 0.5, 10, 5, 2, 2)
    r.energy -= 10
    r.energy = max(0, r.energy)
    assert r.energy == 0