"""
Projectile System for Robot Survivor.
Gère la mise à jour et collision des projectiles.
"""

import math
from ..entities import Projectile


class ProjectileSystem:
    """Gère tous les projectiles (update, collisions, destruction)."""
    
    def __init__(self):
        """Initialise le système de projectiles."""
        self.projectiles = []
        
        # Callbacks
        self._on_zombie_hit = []
        self._on_destructible_hit = []
    
    def on_zombie_hit(self, callback):
        """Enregistre callback quand un zombie est touché."""
        self._on_zombie_hit.append(callback)
    
    def on_destructible_hit(self, callback):
        """Enregistre callback quand un destructible est touché."""
        self._on_destructible_hit.append(callback)
    
    def _emit_zombie_hit(self, zombie, projectile):
        """Émet événement zombie touché."""
        for cb in self._on_zombie_hit:
            cb(zombie, projectile)
    
    def _emit_destructible_hit(self, destructible, projectile):
        """Émet événement destructible touché."""
        for cb in self._on_destructible_hit:
            cb(destructible, projectile)
    
    def add_projectile(self, projectile: Projectile):
        """Ajoute un projectile au système."""
        self.projectiles.append(projectile)
    
    def update(self, dt: float, env, zombies: list, destructibles: list, obstacles: list):
        """
        Met à jour tous les projectiles et gère collisions.
        
        Args:
            dt: Delta time
            env: Environnement (pour collisions avec les limites)
            zombies: Liste des zombies
            destructibles: Liste des destructibles
            obstacles: Liste des obstacles
        
        Returns:
            tuple: (killed_zombies: list, destroyed_destructibles: list)
        """
        killed_zombies = []
        destroyed_destructibles = []
        
        for p in list(self.projectiles):
            expired = p.update(dt)
            if expired or not env.inside(p.x, p.y, p.radius):
                self.projectiles.remove(p)
                continue

            hit = False

            # Collision avec zombies
            for z in list(zombies):
                if p.collides_circle(z.x, z.y, z.radius):
                    if z.take_damage(p.damage):
                        killed_zombies.append(z)
                        self._emit_zombie_hit(z, p)
                    else:
                        self._emit_zombie_hit(z, p)
                    hit = True
                    break

            if hit:
                if p in self.projectiles:
                    self.projectiles.remove(p)
                continue

            # Collision avec destructibles
            for d in list(destructibles):
                if p.collides_circle(d.x, d.y, d.radius):
                    if d.take_damage(p.damage):
                        destroyed_destructibles.append(d)
                        self._emit_destructible_hit(d, p)
                    else:
                        self._emit_destructible_hit(d, p)
                    hit = True
                    break

            if hit:
                if p in self.projectiles:
                    self.projectiles.remove(p)
                continue

            # Collision avec obstacles
            for o in obstacles:
                if o.collides_circle(p.x, p.y, p.radius):
                    if p in self.projectiles:
                        self.projectiles.remove(p)
                    hit = True
                    break
        
        return killed_zombies, destroyed_destructibles
