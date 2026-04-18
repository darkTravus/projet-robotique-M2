from robot_survivor.model.obstacles import CircleObstacle, RectangleObstacle
from robot_survivor.model.environment import Environment


def test_circle_obstacle_collision():
    o = CircleObstacle(0, 0, 1)
    assert o.collides_circle(0, 0, 1)


def test_rectangle_obstacle_collision():
    o = RectangleObstacle(0, 0, 2, 2)
    # centre collides
    assert o.collides_circle(0, 0, 0.5)
    # outside just misses
    assert not o.collides_circle(2, 2, 0.5)


def test_environment_can_build_mixed_obstacles():
    env = Environment({
        "world": {"width": 10, "height": 10},
        "obstacles": {
            "count": 5,
            "types": ["circle", "rectangle"],
            "radius_min": 0.4,
            "radius_max": 0.4,
            "rect_width_min": 0.8,
            "rect_width_max": 1.0,
            "rect_height_min": 0.8,
            "rect_height_max": 1.0,
        },
    }, seed=1)

    assert len(env.obstacles) == 5
    assert any(hasattr(o, "radius") for o in env.obstacles)
    assert any(hasattr(o, "width") for o in env.obstacles)