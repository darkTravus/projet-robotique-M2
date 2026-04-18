"""
Particle effects system for Robot Survivor 2045.
Handles explosions, damage sparks, blood splatters, and ambient effects.
"""
import math
import random
import pygame


class Particle:
    __slots__ = ('x', 'y', 'vx', 'vy', 'life', 'max_life', 'color', 'size', 'gravity', 'fade')

    def __init__(self, x, y, vx, vy, life, color, size=3, gravity=0, fade=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
        self.gravity = gravity
        self.fade = fade

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt
        return self.life <= 0

    def draw(self, surface):
        if self.life <= 0:
            return
        ratio = self.life / self.max_life if self.fade else 1
        alpha = int(255 * ratio)
        s = max(1, int(self.size * ratio))
        r, g, b = self.color

        if alpha < 255:
            ps = pygame.Surface((s * 2 + 2, s * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(ps, (r, g, b, alpha), (s + 1, s + 1), s)
            surface.blit(ps, (int(self.x) - s - 1, int(self.y) - s - 1))
        else:
            pygame.draw.circle(surface, (r, g, b), (int(self.x), int(self.y)), s)


class ParticleSystem:
    """Manages all particles in the game."""

    def __init__(self, scale):
        self.scale = scale
        self.particles = []
        self.blood_stains = []  # Permanent ground stains
        self._rng = random.Random()

    def update(self, dt):
        self.particles = [p for p in self.particles if not p.update(dt)]

    def draw(self, surface):
        # Draw permanent stains first
        for stain in self.blood_stains:
            x, y, r, color = stain
            ps = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(ps, (*color, 60), (r + 1, r + 1), r)
            surface.blit(ps, (x - r - 1, y - r - 1))

        # Draw active particles
        for p in self.particles:
            p.draw(surface)

    def emit_zombie_death(self, wx, wy, boss=False):
        """Green blood splatter when zombie dies."""
        cx = int(wx * self.scale)
        cy = int(wy * self.scale)
        count = 25 if boss else 15

        for _ in range(count):
            angle = self._rng.uniform(0, math.pi * 2)
            speed = self._rng.uniform(40, 180 if boss else 120)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = self._rng.uniform(0.3, 0.8)
            green = self._rng.randint(100, 200)
            size = self._rng.randint(2, 5 if boss else 4)
            self.particles.append(
                Particle(cx, cy, vx, vy, life,
                         (30, green, 20), size, gravity=120)
            )

        # Add ground stain
        for _ in range(3 if boss else 2):
            sx = cx + self._rng.randint(-15, 15)
            sy = cy + self._rng.randint(-15, 15)
            sr = self._rng.randint(4, 10 if boss else 7)
            self.blood_stains.append((sx, sy, sr, (30, 100, 20)))

        # Keep stains limited
        if len(self.blood_stains) > 80:
            self.blood_stains = self.blood_stains[-60:]

    def emit_robot_hit(self, wx, wy):
        """Sparks when robot takes damage."""
        cx = int(wx * self.scale)
        cy = int(wy * self.scale)

        for _ in range(10):
            angle = self._rng.uniform(0, math.pi * 2)
            speed = self._rng.uniform(60, 150)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = self._rng.uniform(0.2, 0.5)
            self.particles.append(
                Particle(cx, cy, vx, vy, life,
                         (255, self._rng.randint(150, 255), 50),
                         self._rng.randint(2, 4), gravity=80)
            )

    def emit_explosion(self, wx, wy):
        """Explosion when destructible is destroyed."""
        cx = int(wx * self.scale)
        cy = int(wy * self.scale)

        for _ in range(20):
            angle = self._rng.uniform(0, math.pi * 2)
            speed = self._rng.uniform(30, 200)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = self._rng.uniform(0.3, 1.0)
            r = self._rng.randint(180, 255)
            g = self._rng.randint(80, 180)
            self.particles.append(
                Particle(cx, cy, vx, vy, life,
                         (r, g, 20), self._rng.randint(2, 6), gravity=60)
            )

    def emit_shoot(self, wx, wy, dx, dy):
        """Muzzle flash when shooting."""
        cx = int(wx * self.scale)
        cy = int(wy * self.scale)

        for _ in range(6):
            spread = self._rng.uniform(-0.4, 0.4)
            angle = math.atan2(dy, dx) + spread
            speed = self._rng.uniform(100, 250)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = self._rng.uniform(0.1, 0.25)
            self.particles.append(
                Particle(cx, cy, vx, vy, life,
                         (255, 230, 100), self._rng.randint(2, 4))
            )
