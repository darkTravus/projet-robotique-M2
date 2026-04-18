import random
import math
from .entities import Robot, Zombie
from .environment import Environment
from .obstacles import DestructibleObstacle
from .combat_system import CombatSystem
from .zombie_manager import ZombieManager
from .systems import ProjectileSystem, ReloadPointSystem
from ..utils import dist


class GameModel:

    def __init__(self, config, seed=None):

        self.config = config
        self.scale = config["world"]["scale"]

        self.world_w = config["world"]["width"]
        self.world_h = config["world"]["height"]

        self.env = Environment(config, seed)

        rng = random.Random(seed)
        self.rng = rng

        # Find safe robot spawn position
        robot_x = self.world_w / 2
        robot_y = self.world_h / 2
        robot_radius = config["robot"]["radius"]

        max_attempts = 50
        for _ in range(max_attempts):
            if not self.env.collides(robot_x, robot_y, robot_radius):
                break
            robot_x = rng.uniform(2, self.world_w - 2)
            robot_y = rng.uniform(2, self.world_h - 2)

        self.robot = Robot(
            x=robot_x,
            y=robot_y,
            theta=0,
            radius=robot_radius,
            hp=config["robot"]["hp"],
            energy=config["energy"]["max"],
            v_max=config["robot"]["v_max"],
            w_max=config["robot"]["w_max"],
        )

        # Système de combat centralisé
        self.combat_system = CombatSystem(config)
        self.combat_system.set_robot(self.robot)
        
        # Gestionnaire de zombies
        self.zombie_manager = ZombieManager(config, self.world_w, self.world_h, self.env, seed=seed)
        self.zombie_manager.on_zombie_killed(self._emit_zombie_killed)
        self.zombie_manager.spawn_all((self.robot.x, self.robot.y))
        
        # Système de projectiles
        self.projectile_system = ProjectileSystem()
        self.projectile_system.on_zombie_hit(self._on_projectile_zombie_hit)
        self.projectile_system.on_destructible_hit(self._on_projectile_destructible_hit)
        
        # Système de rechargement
        self.reload_system = ReloadPointSystem(config, self.world_w, self.world_h, self.env, seed=seed)

        self.energy_max = config["energy"]["max"]
        self.energy_regen = config["energy"]["regen_idle"]

        # Référence directe aux zombies du manager
        self.zombies = self.zombie_manager.zombies
        self.projectiles = self.projectile_system.projectiles
        self.reload_points = self.reload_system.reload_points

        self.obstacles = self.env.obstacles
        self.destructibles = self.env.destructibles

        self.score = 0
        self.win = False
        self.game_over = False
        self.single_wave = bool(config["spawn"].get("single_wave", False))
        self.exit_unlocked = False
        self.no_zombie_timer = 0.0
        self.exit_grace_duration = config["spawn"].get("respawn_delay", 5.0)

        self.ammo = config["combat"].get("ammo_initial", 10)
        self.max_ammo = config["combat"].get("ammo_max", 20)
        self.ammo_critical = config["combat"].get("ammo_critical", 3)

        # EXIT DOOR
        self.exit_x = self.world_w - 1.5
        self.exit_y = self.world_h - 1.5
        self.exit_radius = 0.8

        # Event callbacks (used by view for particles)
        self._on_zombie_killed = []
        self._on_destructible_destroyed = []

    def on_zombie_killed(self, callback):
        self._on_zombie_killed.append(callback)

    def on_destructible_destroyed(self, callback):
        self._on_destructible_destroyed.append(callback)

    def _emit_zombie_killed(self, z):
        for cb in self._on_zombie_killed:
            cb(z.x, z.y, z.boss)

    def _emit_destructible_destroyed(self, d):
        for cb in self._on_destructible_destroyed:
            cb(d.x, d.y)

    def _on_projectile_zombie_hit(self, zombie, projectile):
        """Callback when projectile hits a zombie."""
        # Just handle scoring and removal if zombie is dead
        if zombie.hp <= 0:
            self._emit_zombie_killed(zombie)
            if zombie in self.zombies:
                self.zombies.remove(zombie)
            self.score += 20 if zombie.boss else 10

    def _on_projectile_destructible_hit(self, destructible, projectile):
        """Callback when projectile hits a destructible."""
        # Just handle scoring and removal if destructible is destroyed
        if destructible.hp <= 0:
            self._emit_destructible_destroyed(destructible)
            if destructible in self.destructibles:
                self.destructibles.remove(destructible)
            self.score += 5

    def reached_exit(self):
        dx = self.robot.x - self.exit_x
        dy = self.robot.y - self.exit_y
        return math.hypot(dx, dy) < self.exit_radius

    def update(self, dt, commands):

        if self.win or self.game_over:
            return

        # Update combat cooldowns
        self.combat_system.update_cooldowns(dt)

        r = self.robot

        # ENERGY REGEN
        r.energy += self.energy_regen * dt
        r.energy = min(self.energy_max, r.energy)

        v = commands["v"] * r.v_max
        w = commands["w"] * r.w_max

        # Apply slow effect
        slow_factor = 1.0
        if r.slow_remaining > 0:
            slow_factor = 0.5
            r.slow_remaining -= dt

        v *= slow_factor
        w *= slow_factor

        old = (r.x, r.y, r.theta)

        r.update_pose(v, w, dt)

        if self.env.collides(r.x, r.y, r.radius):
            r.x, r.y, r.theta = old

        if commands["attack"]:
            self.attack()

        if commands.get("shoot"):
            self.shoot()

        self.update_projectiles(dt)
        self.reload_system.update(dt, self.ammo)
        ammo_gain = self.reload_system.check_pickup(self.robot.x, self.robot.y, self.robot.radius)
        self.ammo = min(self.max_ammo, self.ammo + ammo_gain)

        # Mise à jour des zombies
        game_over, score_gain = self.zombie_manager.update_all(dt, self.robot, self.env)
        if game_over:
            self.game_over = True
        self.score += score_gain

        # In single-wave mode, unlocking exit is final and respawn is disabled.
        if self.single_wave:
            self.exit_unlocked = not self.zombies
        else:
            # Survival mode: temporary exit window, then respawn resumes.
            if not self.zombies:
                self.exit_unlocked = True
                self.no_zombie_timer += dt
            else:
                self.exit_unlocked = False
                self.no_zombie_timer = 0.0

            if not self.exit_unlocked:
                self.zombie_manager.handle_respawn(dt, (self.robot.x, self.robot.y))
            elif self.no_zombie_timer >= self.exit_grace_duration and not self.win:
                self.exit_unlocked = False
                self.no_zombie_timer = 0.0
                self.zombie_manager.handle_respawn(self.exit_grace_duration, (self.robot.x, self.robot.y))

        if r.hp <= 0:
            self.game_over = True

        if self.reached_exit():
            self.win = True

    def attack(self):
        """Effectue une attaque melee."""
        target, distance = self.combat_system.find_attack_target(
            self.zombies, 
            self.destructibles
        )
        
        if target is None:
            return
        
        is_destroyed = self.combat_system.perform_attack(target)
        
        if is_destroyed:
            if target in self.zombies:
                self._emit_zombie_killed(target)
                self.zombies.remove(target)
                self.score += 20 if target.boss else 10
            elif target in self.destructibles:
                self._emit_destructible_destroyed(target)
                self.destructibles.remove(target)
                self.score += 5

    def shoot(self):
        """Tirer un projectile."""
        if self.ammo <= 0:
            return

        projectile = self.combat_system.create_projectile(self.robot)
        
        if projectile:
            self.ammo -= 1
            self.projectile_system.add_projectile(projectile)

    def update_projectiles(self, dt):
        """Update projectiles using ProjectileSystem."""
        # ProjectileSystem handles collisions and calls callbacks
        self.projectile_system.update(
            dt, self.env, self.zombies, self.destructibles, self.obstacles
        )

    def update_reload_points(self):
        """Update reload points (backward compatibility for tests)."""
        self.reload_system.update(0, self.ammo)
