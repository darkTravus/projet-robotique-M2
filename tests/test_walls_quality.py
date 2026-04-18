from robot_survivor.model.game_model import GameModel
from robot_survivor.model.obstacles import RectangleObstacle, CircleObstacle
import math


def test_walls_no_overlap():
    """Vérifie que le pattern 'walls' ne génère pas de murs qui se chevauchent"""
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
            "max_placement_attempts": 20,
            "zones_x": 2,
            "zones_y": 2,
            "wall_width": 0.5,
            "wall_length": 4.0,
        }
    }

    model = GameModel(config, seed=42)

    # Vérifier que pas de collision entre obstacles
    for i, o1 in enumerate(model.obstacles):
        for j, o2 in enumerate(model.obstacles):
            if i >= j:
                continue

            # Vérifier distance min entre obstacles
            if isinstance(o1, CircleObstacle) and isinstance(o2, CircleObstacle):
                dist = math.hypot(o1.x - o2.x, o1.y - o2.y)
                assert dist >= (o1.radius + o2.radius - 0.1), \
                    f"Circles overlap: dist={dist}, r1={o1.radius}, r2={o2.radius}"
            
            elif isinstance(o1, RectangleObstacle) and isinstance(o2, CircleObstacle):
                # Distance rectangle-cercle minimale
                nearest_x = max(o1.x - o1.width/2, min(o2.x, o1.x + o1.width/2))
                nearest_y = max(o1.y - o1.height/2, min(o2.y, o1.y + o1.height/2))
                dx = o2.x - nearest_x
                dy = o2.y - nearest_y
                dist = math.hypot(dx, dy)
                assert dist > o2.radius - 0.1, \
                    f"Rectangle-Circle overlap: dist={dist}, radius={o2.radius}"


def test_walls_quality_seeds():
    """Test pattern walls avec plusieurs seeds pour vérifier stabilité"""
    base_config = {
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
            "count": 6,
            "max_placement_attempts": 20,
            "zones_x": 2,
            "zones_y": 2,
            "wall_width": 0.5,
            "wall_length": 4.0,
        }
    }

    for seed in [1, 42, 100, 999]:
        model = GameModel(base_config, seed=seed)

        # Vérify robot can spawn without collision
        assert not model.env.collides(model.robot.x, model.robot.y, model.robot.radius), \
            f"Robot collision at spawn with seed {seed}"

        # Verify at least some obstacles exist
        assert len(model.obstacles) > 2, \
            f"Not enough obstacles with seed {seed}: got {len(model.obstacles)}"
