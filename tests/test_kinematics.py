from robot_survivor.model.entities import Robot


def test_unicycle_motion():
    r = Robot(0, 0, 0, 0.5, 10, 100, 2, 2)
    r.update_pose(1, 0, 1)
    assert r.x > 0