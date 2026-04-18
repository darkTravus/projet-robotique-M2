"""
Event Detector for GameView.
Détecte les changements dans le model afin de trigger les effets visuels.
"""


class EventDetector:
    """Détecte les événements du jeu pour les effets visuels."""
    
    def __init__(self, model):
        """Initialise le détecteur avec état initial."""
        self.model = model
        self._prev_zombie_count = len(model.zombies)
        self._prev_robot_hp = model.robot.hp
        self._prev_destr_count = len(model.destructibles)
        self._prev_ammo = model.ammo
    
    def detect(self):
        """
        Détecte les événements.
        
        Returns:
            dict: événements détectés {zombie_died, robot_hit, destructible_destroyed, shot_fired}
        """
        events = {
            "zombie_died": False,
            "robot_hit": False,
            "destructible_destroyed": False,
            "shot_fired": False,
        }
        
        # Zombie mort
        if len(self.model.zombies) < self._prev_zombie_count:
            events["zombie_died"] = True
        self._prev_zombie_count = len(self.model.zombies)
        
        # Robot touché
        if self.model.robot.hp < self._prev_robot_hp:
            events["robot_hit"] = True
        self._prev_robot_hp = self.model.robot.hp
        
        # Destructible détruit
        if len(self.model.destructibles) < self._prev_destr_count:
            events["destructible_destroyed"] = True
        self._prev_destr_count = len(self.model.destructibles)
        
        # Tir
        if self.model.ammo < self._prev_ammo:
            events["shot_fired"] = True
            events["robot_pos"] = (self.model.robot.x, self.model.robot.y)
            events["robot_theta"] = self.model.robot.theta
            events["robot_radius"] = self.model.robot.radius
        self._prev_ammo = self.model.ammo
        
        return events
