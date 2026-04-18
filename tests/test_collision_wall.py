from robot_survivor.model.environment import Environment


def test_wall_collision():
    env = Environment(
        {"world": {"width": 10, "height": 10}, "obstacles": {"count": 0}}, seed=1
    )

    assert env.collides(-1, 5, 1)