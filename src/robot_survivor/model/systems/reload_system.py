"""
Reload System for Robot Survivor.
Gère les points de recharge d'ammunition.
"""

import random
from ..entities import ReloadPoint


class ReloadPointSystem:
    """Gère les points de recharge de munitions."""
    
    def __init__(self, config: dict, world_w: float, world_h: float, env, seed=None):
        """
        Initialise le système de rechargement.
        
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
        
        self.reload_points = []
        
        # Config
        self.ammo_critical = config["combat"].get("ammo_critical", 3)
    
    def update(self, dt: float, ammo: int) -> bool:
        """
        Gère le spawn des points de reload si nécessaire.
        
        Returns:
            bool: True si des points ont été générés
        """
        generated = False
        
        if ammo <= self.ammo_critical and not self.reload_points:
            for _ in range(20):
                rx = self.rng.uniform(1, self.world_w - 1)
                ry = self.rng.uniform(1, self.world_h - 1)
                fake = ReloadPoint(rx, ry, 0.5)

                if not self.env.collides(rx, ry, fake.radius):
                    self.reload_points.append(fake)
                    generated = True
                    break
        
        return generated
    
    def check_pickup(self, robot_x: float, robot_y: float, robot_radius: float) -> int:
        """
        Vérifie si le robot touche un point de reload et retourne ammo à ajouter.
        
        Args:
            robot_x, robot_y: Position du robot
            robot_radius: Rayon du robot
        
        Returns:
            int: Ammo à ajouter (0 si rien)
        """
        ammo_gain = 0
        
        for rp in list(self.reload_points):
            if rp.collides_circle(robot_x, robot_y, robot_radius):
                ammo_gain += rp.recharge_amount
                self.reload_points.remove(rp)
        
        return ammo_gain
    
    def add_point(self, x: float, y: float, recharge_amount: int = 10):
        """Ajoute manuellement un point de reload."""
        self.reload_points.append(ReloadPoint(x, y, 0.5, recharge_amount))
