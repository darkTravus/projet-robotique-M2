"""
Game View for Robot Survivor 2045.
Renders the game world with procedural sprites, particles, HUD, and effects.
"""
import pygame
import math
from .sprites import SpriteRenderer
from .particles import ParticleSystem
from .renderers import HUDRenderer, MinimapRenderer, OverlayRenderer
from .event_detector import EventDetector


class GameView:

    def __init__(self, model):
        self.model = model
        w = int(model.world_w * model.scale)
        h = int(model.world_h * model.scale)
        self.screen_w = w
        self.screen_h = h
        self.screen = pygame.display.set_mode((w, h))
        pygame.display.set_caption("Robot Survivor 2045 — NeoTech Labs Incident")

        self.sprites = SpriteRenderer(model.scale)
        self.particles = ParticleSystem(model.scale)

        # ✨ NOUVEAU: Renderers pour SRP
        self.hud_renderer = HUDRenderer(self.model.config, self.screen_w, self.screen_h)
        self.minimap_renderer = MinimapRenderer(self.model.config, self.screen_w, self.screen_h)
        self.overlay_renderer = OverlayRenderer(self.screen_w, self.screen_h)
        self.event_detector = EventDetector(model)

        self.ground = self._make_ground(w, h)

        self.shake_timer = 0
        self.shake_intensity = 0
        self.game_mode = "MANUEL"

    def _make_ground(self, w, h):
        ground = pygame.Surface((w, h))
        ground.fill((18, 22, 30))
        grid_step = int(self.model.scale)
        for x in range(0, w, grid_step):
            pygame.draw.line(ground, (25, 30, 38), (x, 0), (x, h), 1)
        for y in range(0, h, grid_step):
            pygame.draw.line(ground, (25, 30, 38), (0, y), (w, y), 1)

        import random
        rng = random.Random(42)
        for _ in range(40):
            rx, ry = rng.randint(0, w), rng.randint(0, h)
            rr = rng.randint(3, 12)
            c = rng.randint(15, 28)
            pygame.draw.circle(ground, (c, c + 2, c + 5), (rx, ry), rr)
        for _ in range(8):
            rx, ry = rng.randint(30, w - 30), rng.randint(30, h - 30)
            rw, rh = rng.randint(15, 40), rng.randint(10, 25)
            s = pygame.Surface((rw, rh), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (10, 12, 15, 80), (0, 0, rw, rh))
            ground.blit(s, (rx, ry))
        return ground

    def trigger_shake(self, intensity=4, duration=0.15):
        self.shake_intensity = intensity
        self.shake_timer = duration

    def render(self):
        tick = pygame.time.get_ticks()
        dt_render = 1 / max(1, self.model.config.get("fps", 60))

        events = self.event_detector.detect()
        self.particles.update(dt_render)

        if events.get("zombie_died"):
            self.trigger_shake(3, 0.1)
        if events.get("robot_hit"):
            self.particles.emit_robot_hit(self.model.robot.x, self.model.robot.y)
            self.trigger_shake(5, 0.15)
        if events.get("destructible_destroyed"):
            self.trigger_shake(4, 0.12)
        if events.get("shot_fired"):
            r = self.model.robot
            self.particles.emit_shoot(
                r.x + math.cos(r.theta) * r.radius,
                r.y + math.sin(r.theta) * r.radius,
                math.cos(r.theta), math.sin(r.theta)
            )

        shake_x, shake_y = 0, 0
        if self.shake_timer > 0:
            self.shake_timer -= dt_render
            import random
            shake_x = random.randint(-int(self.shake_intensity), int(self.shake_intensity))
            shake_y = random.randint(-int(self.shake_intensity), int(self.shake_intensity))

        world_surf = pygame.Surface((self.screen_w, self.screen_h))
        world_surf.blit(self.ground, (0, 0))

        # Particles (blood stains on ground)
        self.particles.draw(world_surf)

        # Obstacles
        for o in self.model.obstacles:
            if hasattr(o, 'width') and hasattr(o, 'height'):
                self.sprites.draw_obstacle_rect(world_surf, o)
            elif hasattr(o, 'radius'):
                self.sprites.draw_obstacle_circle(world_surf, o)

        # Destructibles
        for d in self.model.destructibles:
            self.sprites.draw_destructible(world_surf, d, tick)

        # Exit portal
        self.sprites.draw_exit(world_surf,
                               self.model.exit_x, self.model.exit_y,
                               self.model.exit_radius, tick)

        # Reload points
        for rp in self.model.reload_points:
            self.sprites.draw_reload_point(world_surf, rp, tick)

        # Zombies
        for z in self.model.zombies:
            self.sprites.draw_zombie(world_surf, z, tick)

        # Projectiles
        for p in self.model.projectiles:
            self.sprites.draw_projectile(world_surf, p, tick)

        # Robot
        self.sprites.draw_robot(world_surf, self.model.robot, tick)

        # World border
        pygame.draw.rect(world_surf, (60, 65, 75),
                         (0, 0, self.screen_w, self.screen_h), 3)

        self.screen.blit(world_surf, (shake_x, shake_y))

        # HUD
        self.hud_renderer.render(
            self.screen,
            self.model.robot,
            self.model.ammo,
            self.model.max_ammo,
            self.model.score,
            self.game_mode,
            self.model.ammo_critical,
            self.model.energy_max,
        )
        self.hud_renderer.render_enemy_counter(
            self.screen,
            len(self.model.zombies),
            any(z.boss for z in self.model.zombies),
            tick,
        )
        self.hud_renderer.render_hints(self.screen)
        self.minimap_renderer.render(self.screen, self.model)

        # Overlays
        if self.model.game_over:
            self.overlay_renderer.render_game_over(self.screen, self.model.score)
        elif self.model.win:
            self.overlay_renderer.render_victory(self.screen, self.model.score)

        pygame.display.flip()

