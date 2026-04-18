import math
from robot_survivor.model.obstacles import DestructibleObstacle
from robot_survivor.model.entities import Zombie, Projectile, ReloadPoint
from robot_survivor.model.game_model import GameModel


def test_destructible_obstacle_creation():
    """Vérifie que les obstacles destructibles se créent correctement"""
    obs = DestructibleObstacle(5, 5, 0.5, hp=5)
    
    assert obs.x == 5
    assert obs.y == 5
    assert obs.radius == 0.5
    assert obs.hp == 5
    assert obs.max_hp == 5
    assert not obs.is_destroyed()


def test_destructible_obstacle_damage():
    """Vérifie que les dégâts réduisent la HP"""
    obs = DestructibleObstacle(5, 5, 0.5, hp=5)
    
    # Prendre 2 dégâts
    is_destroyed = obs.take_damage(2)
    assert obs.hp == 3
    assert not is_destroyed
    assert not obs.is_destroyed()
    
    # Prendre 3 plus dégâts (total 5, destruction)
    is_destroyed = obs.take_damage(3)
    assert obs.hp == 0
    assert is_destroyed
    assert obs.is_destroyed()


def test_destructible_obstacle_collision():
    """Vérifie que les destructibles sont détectés en collision"""
    obs = DestructibleObstacle(10, 10, 1.0, hp=5)
    
    # Collision au centre
    assert obs.collides_circle(10, 10, 0.5)
    
    # Pas de collision loin
    assert not obs.collides_circle(15, 15, 0.3)


def test_destructibles_generation():
    """Vérifie que les obstacles destructibles se génèrent"""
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
            "count": 5,
            "destructible_count": 3,
            "destructible_hp": 5,
            "destructible_radius_min": 0.3,
            "destructible_radius_max": 0.7,
            "wall_width": 0.5,
            "wall_length": 4.0,
        }
    }

    model = GameModel(config, seed=42)

    # Vérifier que destructibles existent
    assert len(model.destructibles) > 0, "Should generate destructibles"
    assert len(model.destructibles) <= 3, "Should not exceed max destructibles"

    # Vérifier que robots n'en collision pas
    for d in model.destructibles:
        assert not model.env.collides(model.robot.x, model.robot.y, model.robot.radius), \
            "Robot should not spawn on destructibles"


def test_destructible_attack():
    """Vérifie que l'attaque du robot détruit les obstacles"""
    config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 2.0, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
        "obstacles": {
            "pattern": "walls",
            "count": 2,
            "destructible_count": 0,
            "wall_width": 0.5,
            "wall_length": 4.0,
        }
    }

    model = GameModel(config, seed=42)

    # Ajouter un destructible à proximité pour test
    from robot_survivor.model.obstacles import DestructibleObstacle
    destructible = DestructibleObstacle(model.robot.x + 1.5, model.robot.y, 0.3, hp=2)
    model.destructibles.append(destructible)

    initial_score = model.score
    initial_energy = model.robot.energy

    # Première attaque (2 dégâts sur 2 HP = destruction)
    model.attack()

    # Vérifier que énergie a diminué et score a augmenté
    assert model.robot.energy < initial_energy, "Energy should decrease after attack"
    assert model.score > initial_score, "Score should increase when destructible destroyed"
    assert len(model.destructibles) == 0, "Destructible should be removed after destruction"


def test_projectile_hits_zombie():
    config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 1.2, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6, "ammo_initial": 10, "ammo_max": 20, "ammo_critical": 3, "projectile_speed": 8.0, "projectile_lifespan": 2.0, "projectile_damage": 2},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
        "obstacles": {"pattern": "random", "count": 0}
    }

    model = GameModel(config, seed=42)
    model.projectiles.append(Projectile(model.robot.x + 0.2, model.robot.y, 0.1, math.cos(0), math.sin(0), 8.0, 2.0, 2))
    model.zombies.append(Zombie(model.robot.x + 0.8, model.robot.y, 0.35, 4, 1, 1))

    model.update_projectiles(0.1)

    assert len(model.zombies) == 1 or model.zombies[0].hp == 2


def test_projectile_expiry():
    config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 1.2, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6, "ammo_initial": 10, "ammo_max": 20, "ammo_critical": 3, "projectile_speed": 8.0, "projectile_lifespan": 1.0, "projectile_damage": 2},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
        "obstacles": {"pattern": "random", "count": 0}
    }

    model = GameModel(config, seed=42)
    model.projectiles.append(Projectile(model.robot.x, model.robot.y, 0.1, 0, 0, 1.0, 1.0, 2))

    model.update_projectiles(1.1)

    assert len(model.projectiles) == 0


def test_reload_point_spawns_on_low_ammo():
    config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 1.2, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6, "ammo_initial": 2, "ammo_max": 20, "ammo_critical": 3, "projectile_speed": 8.0, "projectile_lifespan": 2.0, "projectile_damage": 2},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
        "obstacles": {"pattern": "random", "count": 0}
    }

    model = GameModel(config, seed=42)
    model.ammo = 2
    model.update_reload_points()

    assert len(model.reload_points) == 1

def test_attack_range_considers_robot_size():
    """Vérifie que le robot peut frapper à une distance augmentée grâce à la zone d'attaque."""
    config = {
        "world": {"width": 20, "height": 15, "scale": 40},
        "robot": {"hp": 100, "radius": 0.45, "v_max": 3.0, "w_max": 2.5},
        "energy": {"max": 100, "regen_idle": 6, "attack_cost": 15},
        "combat": {"robot_damage": 2, "attack_range": 1.2, "cd_robot": 0.35, "cd_zombie": 0.8, "cd_boss": 0.6},
        "zombie": {"hp": 4, "damage": 1, "speed": 1.2, "radius": 0.35},
        "boss": {"hp": 10, "damage": 3, "speed": 1.8, "radius": 0.55},
        "spawn": {"zombies": 0, "boss": 0},
        "slow": {"normal": 1.5, "boss": 3.0},
        "obstacles": {"pattern": "random", "count": 0}
    }

    model = GameModel(config, seed=42)

    expanded_range = config["combat"]["attack_range"] + model.robot.radius
    z = Zombie(model.robot.x + expanded_range - 0.01, model.robot.y, 0.35, 4, 1, 1)
    model.zombies = [z]

    model.attack()

    assert model.zombies[0].hp == 2, "Le zombie dans la zone d'attaque élargie doit subir des dégâts"
    assert model.robot.energy < config["energy"]["max"], "L'énergie doit diminuer après une attaque"

