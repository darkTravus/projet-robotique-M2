"""
Système de gestion des zombies pour Robot Survivor.
Gère spawn, mise à jour, respawn et attaques des zombies.
"""

import random
import math
from .entities import Zombie
from ..utils import dist


class ZombieManager:
    """Gère tous les aspects des zombies (spawn, update, respawn, attaques)."""
    
    def __init__(self, config: dict, world_w: float, world_h: float, env, seed=None):
        """
        Initialise le gestionnaire de zombies.
        
        Args:
            config: Configuration du jeu
            world_w: Largeur du monde
            world_h: Hauteur du monde
            env: Environnement (pour collisions)
            seed: Seed pour RNG
        """
        self.config = config
        self.world_w = world_w
        self.world_h = world_h
        self.env = env
        
        rng = random.Random(seed)
        self.rng = rng
        
        # Liste des zombies
        self.zombies = []
        
        # Configuration spawn
        self.zombie_spawn_types = config["spawn"].get(
            "zombie_types", 
            [{"type": "normal", "count": config["spawn"].get("zombies", 0)}]
        )
        self.spawn_boss = config["spawn"].get("boss", False)
        
        # Respawn
        self.zombie_respawn_delay = config["spawn"].get("respawn_delay", 5.0)
        self.zombie_respawn_timer = 0.0
        
        # Callbacks
        self._on_zombie_killed = []
    
    def on_zombie_killed(self, callback):
        """Enregistre un callback pour quand un zombie meurt."""
        self._on_zombie_killed.append(callback)
    
    def _emit_zombie_killed(self, z):
        """Émet l'événement zombie tué."""
        for cb in self._on_zombie_killed:
            cb(z)
    
    def find_spawn_position(self, radius, min_dist_from_robot=3.0, robot_pos=None, max_attempts=80):
        """
        Trouve une position valide pour spawn une entité.
        
        Args:
            radius: Rayon de l'entité
            min_dist_from_robot: Distance minimale du robot
            robot_pos: Position du robot (tuple x, y)
            max_attempts: Nombre de tentatives max
        
        Returns:
            tuple: (x, y) position valide
        """
        if robot_pos is None:
            robot_pos = (self.world_w / 2, self.world_h / 2)
        
        for _ in range(max_attempts):
            x = self.rng.uniform(1 + radius, self.world_w - 1 - radius)
            y = self.rng.uniform(1 + radius, self.world_h - 1 - radius)

            if self.env.collides(x, y, radius):
                continue

            d_robot = math.hypot(x - robot_pos[0], y - robot_pos[1])
            if d_robot < min_dist_from_robot:
                continue

            return x, y

        return robot_pos[0] + min_dist_from_robot, robot_pos[1] + min_dist_from_robot
    
    def spawn_all(self, robot_pos):
        """
        Spawn tous les zombies initiaux.
        
        Args:
            robot_pos: Position du robot (tuple x, y)
        """
        for zt in self.zombie_spawn_types:
            ztype = zt.get("type", "normal")
            zcount = zt.get("count", 0)

            for _ in range(zcount):
                speed = self.config["zombie"]["speed"]
                damage = self.config["zombie"]["damage"]
                hp = self.config["zombie"]["hp"]
                radius = self.config["zombie"]["radius"]

                if ztype == "fast":
                    speed *= 1.3
                    damage = max(1, int(damage * 0.85))
                elif ztype == "tank":
                    speed *= 0.8
                    damage = int(damage * 1.25)
                    hp = int(hp * 1.4)
                elif ztype == "lurker":
                    speed *= 1.05

                x, y = self.find_spawn_position(radius, robot_pos=robot_pos)

                self.zombies.append(
                    Zombie(
                        x=x, y=y, radius=radius,
                        hp=hp, damage=damage, speed=speed,
                        enemy_type=ztype,
                    )
                )

        if self.spawn_boss:
            boss_radius = self.config["boss"]["radius"]
            boss_x, boss_y = self.find_spawn_position(
                boss_radius, 
                min_dist_from_robot=4.0,
                robot_pos=robot_pos
            )
            self.zombies.append(
                Zombie(
                    x=boss_x, y=boss_y, radius=boss_radius,
                    hp=self.config["boss"]["hp"],
                    damage=self.config["boss"]["damage"],
                    speed=self.config["boss"]["speed"],
                    boss=True,
                )
            )
    
    def update_all(self, dt: float, robot, env):
        """
        Met à jour tous les zombies (position, attaque).
        
        Args:
            dt: Delta time
            robot: Le robot joueur
            env: L'environnement (pour collisions)
        
        Returns:
            tuple: (game_over: bool, score_gain: int)
                - game_over: True si le robot est mort
                - score_gain: Points à ajouter au score
        """
        game_over = False
        score_gain = 0
        
        for z in list(self.zombies):
            # Calcul distance au robot
            dx = robot.x - z.x
            dy = robot.y - z.y
            d = math.hypot(dx, dy)

            # Mise à jour position
            if d > 0:
                target_speed = z.speed

                if z.enemy_type == "lurker":
                    target_speed = target_speed * (2.0 if d > 5 else 0.9)

                if env.is_in_obstacle(z.x, z.y, z.radius):
                    target_speed *= 0.3

                z.x += target_speed * dx / d * dt
                z.y += target_speed * dy / d * dt

            # Collision/Attaque
            if d <= (z.radius + robot.radius):
                if z.attack_cd <= 0:
                    damage_amount = int(z.damage * 1.2) if z.enemy_type == "tank" else z.damage
                    if robot.take_damage(damage_amount):
                        game_over = True

                    # Apply slow
                    slow_cfg = self.config.get("slow", {})
                    if z.boss:
                        robot.slow_remaining = slow_cfg.get("boss", 3.0)
                    else:
                        robot.slow_remaining = slow_cfg.get("normal", 1.5)

                    cd_key = "cd_boss" if z.boss else "cd_zombie"
                    z.attack_cd = self.config["combat"].get(cd_key, 0.8)

            # Décrémenter cooldown
            if z.attack_cd > 0:
                z.attack_cd -= dt
        
        return game_over, score_gain
    
    def handle_respawn(self, dt: float, robot_pos):
        """
        Gère le respawn des zombies.
        
        Args:
            dt: Delta time
            robot_pos: Position du robot (tuple x, y)
        
        Returns:
            bool: True si respawn a eu lieu
        """
        if not self.zombies:
            self.zombie_respawn_timer += dt
            if self.zombie_respawn_timer >= self.zombie_respawn_delay:
                self.spawn_all(robot_pos)
                self.zombie_respawn_timer = 0.0
                return True
        else:
            self.zombie_respawn_timer = 0.0
        
        return False
