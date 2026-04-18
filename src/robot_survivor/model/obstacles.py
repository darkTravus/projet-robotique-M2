import math
from abc import ABC, abstractmethod
from .entities import Entity, Damageable


class Obstacle(ABC):
    """Classe abstraite pour les obstacles."""

    @abstractmethod
    def collides_circle(self, x: float, y: float, r: float) -> bool:
        """Vérifie une collision avec un cercle."""
        pass


class CircleObstacle(Obstacle):
    """Obstacle circulaire."""

    def __init__(self, x: float, y: float, radius: float):
        self._x = x
        self._y = y
        self._radius = radius

    @property
    def x(self) -> float:
        return self._x

    @property
    def y(self) -> float:
        return self._y

    @property
    def radius(self) -> float:
        return self._radius

    def collides_circle(self, x: float, y: float, r: float) -> bool:
        d = math.hypot(self._x - x, self._y - y)
        return d < (self._radius + r)


class RectangleObstacle(Obstacle):
    """Obstacle rectangulaire."""

    def __init__(self, x: float, y: float, width: float, height: float):
        self._x = x
        self._y = y
        self._width = width
        self._height = height

    @property
    def x(self) -> float:
        return self._x

    @property
    def y(self) -> float:
        return self._y

    @property
    def width(self) -> float:
        return self._width

    @property
    def height(self) -> float:
        return self._height

    def collides_circle(self, x: float, y: float, r: float) -> bool:
        half_w = self._width / 2
        half_h = self._height / 2
        nearest_x = max(self._x - half_w, min(x, self._x + half_w))
        nearest_y = max(self._y - half_h, min(y, self._y + half_h))

        dx = x - nearest_x
        dy = y - nearest_y

        return (dx * dx + dy * dy) < (r * r)


class DestructibleObstacle(Obstacle, Damageable):
    """Obstacle destructible (cercle) avec HP et interface Damageable."""

    def __init__(self, x: float, y: float, radius: float, hp: int = 5):
        self._x = x
        self._y = y
        self._radius = radius
        self._hp = hp
        self._max_hp = hp

    @property
    def x(self) -> float:
        return self._x

    @property
    def y(self) -> float:
        return self._y

    @property
    def radius(self) -> float:
        return self._radius

    @property
    def hp(self) -> int:
        return self._hp

    @property
    def max_hp(self) -> int:
        return self._max_hp

    def collides_circle(self, x: float, y: float, r: float) -> bool:
        """Vérifie une collision avec un cercle."""
        d = math.hypot(self._x - x, self._y - y)
        return d < (self._radius + r)

    def take_damage(self, damage: int) -> bool:
        """Applique des dégâts à l'obstacle.
        
        Returns:
            bool: True si l'obstacle est détruit
        """
        self._hp -= damage
        return self._hp <= 0

    def is_destroyed(self) -> bool:
        """Vérifie si l'obstacle est détruit."""
        return self._hp <= 0

    def is_alive(self) -> bool:
        """Vérifie si l'obstacle est encore debout."""
        return self._hp > 0