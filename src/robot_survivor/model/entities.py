import math
from abc import ABC, abstractmethod
from ..utils import normalize_angle


class Entity:
    """Classe de base pour toutes les entités du jeu."""
    
    def __init__(self, x: float, y: float, radius: float):
        self._x = x
        self._y = y
        self._radius = radius
    
    @property
    def x(self) -> float:
        return self._x


    
    @x.setter
    def x(self, value: float):
        self._x = value
    
    @property
    def y(self) -> float:
        return self._y
    
    @y.setter
    def y(self, value: float):
        self._y = value
    
    @property
    def radius(self) -> float:
        return self._radius


class Damageable(ABC):
    """Interface pour toute entité pouvant prendre des dégâts."""
    
    @property
    @abstractmethod
    def hp(self) -> int:
        """Points de vie courants."""
        pass
    
    @abstractmethod
    def take_damage(self, amount: int) -> bool:
        """Applique des dégâts à l'entité.
        
        Args:
            amount: Montant des dégâts
        
        Returns:
            bool: True si l'entité est détruite (HP <= 0)
        """
        pass
    
    @abstractmethod
    def is_alive(self) -> bool:
        """Vérifie si l'entité est vivante."""
        pass


class Robot(Entity, Damageable):
    """Robot contrôlable avec énergie et santé."""
    
    def __init__(self, x: float, y: float, theta: float, radius: float,
                 hp: int, energy: float, v_max: float, w_max: float):
        super().__init__(x, y, radius)
        self._theta = theta
        self._hp = hp
        self._energy = energy
        self._v_max = v_max
        self._w_max = w_max
        self._slow_remaining = 0.0
        self._attack_cd = 0.0
    
    @property
    def theta(self) -> float:
        return self._theta
    
    @theta.setter
    def theta(self, value: float):
        self._theta = value
    
    @property
    def hp(self) -> int:
        return self._hp
    
    @hp.setter
    def hp(self, value: int):
        self._hp = value
    
    @property
    def energy(self) -> float:
        return self._energy
    
    @energy.setter
    def energy(self, value: float):
        self._energy = value
    
    @property
    def v_max(self) -> float:
        return self._v_max
    
    @property
    def w_max(self) -> float:
        return self._w_max
    
    @property
    def slow_remaining(self) -> float:
        return self._slow_remaining
    
    @slow_remaining.setter
    def slow_remaining(self, value: float):
        self._slow_remaining = value
    
    @property
    def attack_cd(self) -> float:
        return self._attack_cd
    
    @attack_cd.setter
    def attack_cd(self, value: float):
        self._attack_cd = value
    
    def update_pose(self, v: float, w: float, dt: float):
        """Met à jour la pose (position et orientation) du robot."""
        self._theta = normalize_angle(self._theta + w * dt)
        self._x += v * math.cos(self._theta) * dt
        self._y += v * math.sin(self._theta) * dt
    
    def take_damage(self, amount: int) -> bool:
        """Applique des dégâts au robot.
        
        Returns:
            bool: True si le robot est mort (hp <= 0)
        """
        self._hp -= amount
        return self._hp <= 0
    
    def consume_energy(self, amount: float) -> bool:
        """Consomme de l'énergie.
        
        Returns:
            bool: True si suffisamment d'énergie, False sinon
        """
        if self._energy >= amount:
            self._energy -= amount
            return True
        return False
    
    def is_alive(self) -> bool:
        """Vérifie si le robot est vivant."""
        return self._hp > 0


class Zombie(Entity, Damageable):
    """Ennemi zombie qui contrôle le joueur."""
    
    def __init__(self, x: float, y: float, radius: float,
                 hp: int, damage: int, speed: float,
                 enemy_type: str = "normal", boss: bool = False):
        super().__init__(x, y, radius)
        self._hp = hp
        self._damage = damage
        self._speed = speed
        self._enemy_type = enemy_type
        self._attack_cd = 0.0
        self._boss = boss
    
    @property
    def hp(self) -> int:
        return self._hp
    
    @hp.setter
    def hp(self, value: int):
        self._hp = value
    
    @property
    def damage(self) -> int:
        return self._damage
    
    @property
    def speed(self) -> float:
        return self._speed
    
    @property
    def enemy_type(self) -> str:
        return self._enemy_type
    
    @property
    def attack_cd(self) -> float:
        return self._attack_cd
    
    @attack_cd.setter
    def attack_cd(self, value: float):
        self._attack_cd = value
    
    @property
    def boss(self) -> bool:
        return self._boss
    
    def take_damage(self, amount: int) -> bool:
        """Applique des dégâts au zombie.
        
        Returns:
            bool: True si le zombie est mort (hp <= 0)
        """
        self._hp -= amount
        return self._hp <= 0
    
    def is_alive(self) -> bool:
        """Vérifie si le zombie est vivant."""
        return self._hp > 0


class Projectile(Entity):
    """Projectile tiré par le robot."""
    
    def __init__(self, x: float, y: float, radius: float,
                 dx: float, dy: float, speed: float,
                 lifespan: float, damage: int):
        super().__init__(x, y, radius)
        self._dx = dx
        self._dy = dy
        self._speed = speed
        self._lifespan = lifespan
        self._damage = damage
        self._age = 0.0
    
    @property
    def dx(self) -> float:
        return self._dx
    
    @property
    def dy(self) -> float:
        return self._dy
    
    @property
    def speed(self) -> float:
        return self._speed
    
    @property
    def lifespan(self) -> float:
        return self._lifespan
    
    @property
    def damage(self) -> int:
        return self._damage
    
    @property
    def age(self) -> float:
        return self._age
    
    def update(self, dt: float) -> bool:
        """Met à jour le projectile.
        
        Returns:
            bool: True si le projectile a expiré
        """
        self._x += self._dx * self._speed * dt
        self._y += self._dy * self._speed * dt
        self._age += dt
        return self._age >= self._lifespan
    
    def collides_circle(self, x: float, y: float, r: float) -> bool:
        """Vérifie la collision avec un cercle."""
        d = math.hypot(self._x - x, self._y - y)
        return d < (self._radius + r)


class ReloadPoint(Entity):
    """Point de recharge de munitions."""
    
    def __init__(self, x: float, y: float, radius: float, recharge_amount: int = 10):
        super().__init__(x, y, radius)
        self._recharge_amount = recharge_amount
    
    @property
    def recharge_amount(self) -> int:
        return self._recharge_amount
    
    def collides_circle(self, x: float, y: float, r: float) -> bool:
        """Vérifie la collision avec un cercle."""
        d = math.hypot(self._x - x, self._y - y)
        return d < (self._radius + r)