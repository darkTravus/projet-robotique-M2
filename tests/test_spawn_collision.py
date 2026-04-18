from robot_survivor.model.game_model import GameModel


def test_robot_spawn_no_collision():
    """Vérifie que le robot ne spawne pas dans un obstacle"""
    config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 1.2, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
        "obstacles": {
            "pattern": "corridor",
            "count": 6,
            "corridor_width": 2.0,
            "wall_thickness": 0.6,
        },
    }

    model = GameModel(config, seed=42)

    # Check that robot doesn't collide
    assert not model.env.collides(model.robot.x, model.robot.y, model.robot.radius)


def test_different_patterns():
    """Vérifie que les différents patterns de terrain se génèrent"""
    base_config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 1.2, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
    }

    patterns = ["random", "walls", "corridor", "structured", "grid"]

    for pattern in patterns:
        config = base_config.copy()
        config["obstacles"] = {
            "pattern": pattern,
            "count": 4,
            "decorations": 3,
            "types": ["circle"],
            "radius_min": 0.4,
            "radius_max": 1.0,
            "wall_width": 0.5,
            "wall_length": 4.0,
            "corridor_width": 2.0,
            "wall_thickness": 0.6,
            "grid_cols": 2,
            "grid_rows": 2,
            "grid_fill": 0.5,
        }

        model = GameModel(config, seed=42)

        # Vérifier qu'au moins un obstacle existe
        assert len(model.obstacles) > 0, f"Pattern {pattern} should generate obstacles"

        # Vérifier que le robot ne collide pas
        assert not model.env.collides(model.robot.x, model.robot.y, model.robot.radius), \
            f"Robot should not spawn in collision for pattern {pattern}"


def test_walls_has_circles():
    """Vérifie que le pattern 'walls' génère aussi des cercles"""
    config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 1.2, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
        "obstacles": {
            "pattern": "walls",
            "count": 8,
            "wall_width": 0.5,
            "wall_length": 4.0,
        }
    }

    model = GameModel(config, seed=42)

    has_circles = any(isinstance(o, __import__('robot_survivor.model.obstacles', fromlist=['CircleObstacle']).CircleObstacle) 
                     for o in model.obstacles)
    has_rectangles = any(isinstance(o, __import__('robot_survivor.model.obstacles', fromlist=['RectangleObstacle']).RectangleObstacle) 
                        for o in model.obstacles)

    assert has_circles, "Walls pattern should have some circles"
    assert has_rectangles, "Walls pattern should have some rectangles"
