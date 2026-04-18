"""
Système de combat centralisé pour Robot Survivor.
Gère les attaques, tirs, cooldowns et recherche de cibles.
"""

import math
from .entities import Robot, Zombie,Projectile
from .obstacles import DestructibleObstacle
from ..utils import dist


class CombatSystem:
    """Gère tous les aspects du système de combat."""
    
    def __init__(self, config: dict):
        """
        Initialise le système de combat.
        
        Args:
            config: Configuration du jeu (dictionnaire)
        """
        self.config = config
        self.robot = None  # Référence au robot, fixée via set_robot()
    
    def set_robot(self, robot: Robot):
        """Fixe la référence du robot."""
        self.robot = robot
    
    def update_cooldowns(self, dt: float):
        """Met à jour les cooldowns d'attaque du robot."""
        if self.robot is None:
            return
        
        if self.robot.attack_cd > 0:
            self.robot.attack_cd -= dt
    
    def can_attack(self) -> bool:
        """Vérifie si le robot peut attaquer en melee.
        
        Returns:
            bool: True si robot peut attaquer
        """
        if self.robot is None:
            return False
        
        if self.robot.energy < self.config["energy"]["attack_cost"]:
            return False
        
        if self.robot.attack_cd > 0:
            return False
        
        return True
    
    def can_shoot(self) -> bool:
        """Vérifie si le robot peut tirer.
        
        Returns:
            bool: True si munitions disponibles
        """
        # La vérification d'ammo se fait dans GameModel qui avait self.ammo
        # Pour maintenant, on juste retourne True
        return True
    
    def find_attack_target(self, zombies: list, destructibles: list) -> tuple:
        """Trouve la cible melee la plus proche.
        
        Returns:
            tuple: (entity, distance) ou (None, None) si aucune cible
        """
        if self.robot is None:
            return None, None
        
        closest = None
        dmin = 999
        
        attack_reach = (self.config["combat"].get("attack_range", 1.2) 
                       + self.robot.radius)
        
        # Chercher zombie le plus proche
        for z in zombies:
            d = dist(self.robot, z)
            if d < attack_reach and d < dmin:
                closest = z
                dmin = d
        
        # Chercher obstacle destructible le plus proche
        for obs in destructibles:
            dx = self.robot.x - obs.x
            dy = self.robot.y - obs.y
            d = math.hypot(dx, dy)
            if d < attack_reach and d < dmin:
                closest = obs
                dmin = d
        
        return closest, dmin if closest else None
    
    def perform_attack(self, target) -> bool:
        """Effectue une attaque sur la cible.
        
        Args:
            target: Cible à attaquer (Zombie, DestructibleObstacle)
        
        Returns:
            bool: True si la cible est détruite
        """
        if not self.can_attack():
            return False
        
        if target is None:
            return False
        
        cfg = self.config["combat"]
        damage = cfg["robot_damage"]
        
        # Appliquer les dégâts polymorphiquement
        is_destroyed = target.take_damage(damage)
        
        # Consommer l'énergie et démarrer cooldown
        self.robot.consume_energy(self.config["energy"]["attack_cost"])
        self.robot.attack_cd = cfg.get("cd_robot", 0.35)
        
        return is_destroyed
    
    def create_projectile(self, robot: Robot) -> Projectile or None:
        """Crée un projectile à partir du robot.
        
        Returns:
            Projectile: Le projectile créé, ou None si impossible
        """
        if not self.can_shoot():
            return None
        
        cfg = self.config["combat"]
        
        # Position du projectile en face du robot
        dx = math.cos(robot.theta)
        dy = math.sin(robot.theta)
        
        proj_x = robot.x + dx * (robot.radius + 0.1)
        proj_y = robot.y + dy * (robot.radius + 0.1)
        
        projectile = Projectile(
            x=proj_x,
            y=proj_y,
            radius=0.1,
            dx=dx,
            dy=dy,
            speed=cfg.get("projectile_speed", 8.0),
            lifespan=cfg.get("projectile_lifespan", 2.0),
            damage=cfg.get("projectile_damage", 2)
        )
        
        return projectile
