"""
Procedural sprite rendering for Robot Survivor 2045.
Draws game entities with detailed shapes instead of plain circles.
"""
import pygame
import math


class SpriteRenderer:
    """Renders all game entities with detailed procedural graphics."""

    def __init__(self, scale):
        self.scale = scale
        self._cache = {}

    # ------------------------------------------------------------------ ROBOT
    def draw_robot(self, surface, robot, tick_ms):
        """Draw the RX-7 military robot with tank-like body, turret, and tracks."""
        cx = int(robot.x * self.scale)
        cy = int(robot.y * self.scale)
        r = int(robot.radius * self.scale)
        theta = robot.theta

        # -- chassis (rounded rectangle rotated) --
        body_w = r * 2.2
        body_h = r * 1.6
        body_surf = pygame.Surface((int(body_w + 4), int(body_h + 4)), pygame.SRCALPHA)

        # Main body
        body_rect = pygame.Rect(2, 2, int(body_w), int(body_h))
        pygame.draw.rect(body_surf, (50, 60, 80), body_rect, border_radius=4)
        # Inner panel
        inner = body_rect.inflate(-6, -6)
        pygame.draw.rect(body_surf, (70, 85, 110), inner, border_radius=3)

        # Tracks (two dark bars on sides)
        track_h = int(body_h * 0.18)
        pygame.draw.rect(body_surf, (35, 40, 50),
                         (2, 2, int(body_w), track_h))
        pygame.draw.rect(body_surf, (35, 40, 50),
                         (2, int(body_h - track_h + 2), int(body_w), track_h))

        # Track treads (small lines)
        for i in range(0, int(body_w), 6):
            pygame.draw.line(body_surf, (55, 60, 70),
                             (2 + i, 2), (2 + i, 2 + track_h), 1)
            pygame.draw.line(body_surf, (55, 60, 70),
                             (2 + i, int(body_h - track_h + 2)),
                             (2 + i, int(body_h + 2)), 1)

        # Rotate body
        rotated = pygame.transform.rotate(body_surf, -math.degrees(theta))
        rect = rotated.get_rect(center=(cx, cy))
        surface.blit(rotated, rect)

        # -- turret (circle on top) --
        turret_r = int(r * 0.55)
        pygame.draw.circle(surface, (60, 75, 100), (cx, cy), turret_r)
        pygame.draw.circle(surface, (80, 100, 130), (cx, cy), turret_r - 2)

        # -- cannon barrel --
        barrel_len = int(r * 1.5)
        barrel_w = max(3, int(r * 0.2))
        end_x = cx + int(math.cos(theta) * barrel_len)
        end_y = cy + int(math.sin(theta) * barrel_len)
        pygame.draw.line(surface, (45, 50, 60), (cx, cy), (end_x, end_y), barrel_w + 2)
        pygame.draw.line(surface, (90, 105, 130), (cx, cy), (end_x, end_y), barrel_w)

        # Muzzle flash hint
        pygame.draw.circle(surface, (120, 140, 170), (end_x, end_y), max(2, barrel_w // 2))

        # -- LED eye (pulsing) --
        pulse = int(40 * math.sin(tick_ms / 200))
        eye_color = (100 + pulse, 180 + pulse // 2, 255)
        eye_x = cx + int(math.cos(theta) * turret_r * 0.4)
        eye_y = cy + int(math.sin(theta) * turret_r * 0.4)
        pygame.draw.circle(surface, eye_color, (eye_x, eye_y), max(2, int(r * 0.12)))

        # -- health-based glow --
        if robot.hp < 30:
            glow_surf = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            glow_alpha = int(60 + 30 * math.sin(tick_ms / 150))
            pygame.draw.circle(glow_surf, (255, 50, 30, glow_alpha),
                               (r * 2, r * 2), r * 2)
            surface.blit(glow_surf, (cx - r * 2, cy - r * 2))

    # ---------------------------------------------------------------- ZOMBIE
    def draw_zombie(self, surface, z, tick_ms):
        """Draw zombie with body, head, and arms."""
        cx = int(z.x * self.scale)
        cy = int(z.y * self.scale)
        r = int(z.radius * self.scale)

        # Wobble animation
        wobble = math.sin(tick_ms / 300 + z.x * 3) * 2

        if z.boss:
            self._draw_boss(surface, cx, cy, r, tick_ms, wobble)
        else:
            self._draw_normal_zombie(surface, cx, cy, r, z.enemy_type, tick_ms, wobble)

    def _draw_normal_zombie(self, surface, cx, cy, r, enemy_type, tick_ms, wobble):
        # Color based on type
        colors = {
            "normal": ((50, 120, 50), (70, 150, 70), (30, 90, 30)),
            "fast":   ((80, 180, 60), (100, 210, 80), (50, 140, 40)),
            "tank":   ((30, 80, 30),  (45, 100, 45),  (20, 60, 20)),
            "lurker": ((60, 150, 90), (80, 180, 110), (40, 110, 60)),
        }
        body_c, head_c, arm_c = colors.get(enemy_type, colors["normal"])

        # Arms (behind body)
        arm_len = int(r * 0.9)
        arm_w = max(2, int(r * 0.25))
        left_angle = math.sin(tick_ms / 250 + cx) * 0.4 - 0.6
        right_angle = math.sin(tick_ms / 250 + cx + 3) * 0.4 + 0.6

        for angle in [left_angle, right_angle]:
            ax = cx + int(math.cos(angle) * arm_len)
            ay = cy + int(math.sin(angle) * arm_len)
            pygame.draw.line(surface, arm_c, (cx, cy), (ax, ay), arm_w)
            # Hand (claw)
            pygame.draw.circle(surface, (arm_c[0] + 20, arm_c[1] - 10, arm_c[2]),
                               (ax, ay), max(2, arm_w // 2 + 1))

        # Body
        body_r = int(r * 0.75)
        pygame.draw.circle(surface, body_c, (cx, int(cy + wobble)), body_r)
        # Tattered clothes effect
        for i in range(3):
            tear_angle = i * 2.1 + tick_ms / 1000
            tx = cx + int(math.cos(tear_angle) * body_r * 0.8)
            ty = int(cy + wobble) + int(math.sin(tear_angle) * body_r * 0.8)
            pygame.draw.circle(surface, (body_c[0] - 15, body_c[1] - 15, body_c[2] - 10),
                               (tx, ty), max(1, int(r * 0.15)))

        # Head
        head_r = int(r * 0.45)
        head_y = int(cy - body_r * 0.5 + wobble)
        pygame.draw.circle(surface, head_c, (cx, head_y), head_r)

        # Eyes (red, menacing)
        eye_offset = int(head_r * 0.35)
        eye_r = max(2, int(head_r * 0.22))
        glow = int(30 * math.sin(tick_ms / 200))
        eye_color = (200 + glow, 40, 40)
        pygame.draw.circle(surface, eye_color, (cx - eye_offset, head_y - 1), eye_r)
        pygame.draw.circle(surface, eye_color, (cx + eye_offset, head_y - 1), eye_r)
        # Pupils
        pygame.draw.circle(surface, (255, 255, 100),
                           (cx - eye_offset, head_y - 1), max(1, eye_r // 2))
        pygame.draw.circle(surface, (255, 255, 100),
                           (cx + eye_offset, head_y - 1), max(1, eye_r // 2))

        # Mouth
        mouth_y = head_y + int(head_r * 0.35)
        pygame.draw.arc(surface, (30, 30, 30),
                        (cx - int(head_r * 0.4), mouth_y - 2,
                         int(head_r * 0.8), 6),
                        3.14, 6.28, 2)

    def _draw_boss(self, surface, cx, cy, r, tick_ms, wobble):
        """Draw boss zombie - bigger, scarier, with aura."""
        # Menacing aura
        aura_pulse = int(15 * math.sin(tick_ms / 300))
        aura_surf = pygame.Surface((r * 5, r * 5), pygame.SRCALPHA)
        pygame.draw.circle(aura_surf, (180, 20, 20, 30 + aura_pulse),
                           (r * 5 // 2, r * 5 // 2), r * 5 // 2)
        surface.blit(aura_surf, (cx - r * 5 // 2, cy - r * 5 // 2))

        # Arms (thicker, longer)
        arm_len = int(r * 1.1)
        arm_w = max(3, int(r * 0.3))
        for i, base_angle in enumerate([-0.7, 0.7]):
            angle = base_angle + math.sin(tick_ms / 200 + i * 2) * 0.3
            ax = cx + int(math.cos(angle) * arm_len)
            ay = cy + int(math.sin(angle) * arm_len)
            pygame.draw.line(surface, (100, 25, 25), (cx, cy), (ax, ay), arm_w)
            # Claws
            for claw_d in [-0.3, 0, 0.3]:
                clx = ax + int(math.cos(angle + claw_d) * int(r * 0.25))
                cly = ay + int(math.sin(angle + claw_d) * int(r * 0.25))
                pygame.draw.line(surface, (140, 30, 30), (ax, ay), (clx, cly), max(1, arm_w // 2))

        # Body
        body_r = int(r * 0.85)
        pygame.draw.circle(surface, (120, 25, 25), (cx, int(cy + wobble)), body_r)
        pygame.draw.circle(surface, (150, 35, 35), (cx, int(cy + wobble)), body_r - 3)

        # Spikes on body
        for i in range(6):
            spike_angle = i * (math.pi / 3) + tick_ms / 2000
            sx = cx + int(math.cos(spike_angle) * (body_r + 3))
            sy = int(cy + wobble) + int(math.sin(spike_angle) * (body_r + 3))
            ex = cx + int(math.cos(spike_angle) * (body_r + int(r * 0.3)))
            ey = int(cy + wobble) + int(math.sin(spike_angle) * (body_r + int(r * 0.3)))
            pygame.draw.line(surface, (180, 40, 40), (sx, sy), (ex, ey), 2)

        # Head
        head_r = int(r * 0.5)
        head_y = int(cy - body_r * 0.4 + wobble)
        pygame.draw.circle(surface, (160, 40, 40), (cx, head_y), head_r)

        # Horns
        for side in [-1, 1]:
            hx = cx + side * int(head_r * 0.6)
            hy = head_y - int(head_r * 0.5)
            pygame.draw.line(surface, (90, 20, 20),
                             (hx, head_y - int(head_r * 0.2)),
                             (hx + side * 4, hy), 3)

        # Glowing eyes
        eye_offset = int(head_r * 0.35)
        eye_r = max(3, int(head_r * 0.3))
        glow = int(40 * math.sin(tick_ms / 150))
        pygame.draw.circle(surface, (255, 60 + glow, 30), (cx - eye_offset, head_y), eye_r)
        pygame.draw.circle(surface, (255, 60 + glow, 30), (cx + eye_offset, head_y), eye_r)
        pygame.draw.circle(surface, (255, 255, 80), (cx - eye_offset, head_y), eye_r // 2)
        pygame.draw.circle(surface, (255, 255, 80), (cx + eye_offset, head_y), eye_r // 2)

    # ------------------------------------------------------------- OBSTACLES
    def draw_obstacle_circle(self, surface, o):
        """Draw a circular obstacle as a ruined pillar / debris."""
        cx = int(o.x * self.scale)
        cy = int(o.y * self.scale)
        r = int(o.radius * self.scale)

        # Shadow
        pygame.draw.circle(surface, (15, 18, 25), (cx + 2, cy + 2), r)
        # Main body (concrete look)
        pygame.draw.circle(surface, (90, 85, 80), (cx, cy), r)
        pygame.draw.circle(surface, (110, 105, 95), (cx, cy), r - 2)
        # Cracks
        for i in range(3):
            angle = i * 2.0 + o.x
            x1 = cx + int(math.cos(angle) * r * 0.3)
            y1 = cy + int(math.sin(angle) * r * 0.3)
            x2 = cx + int(math.cos(angle + 0.5) * r * 0.8)
            y2 = cy + int(math.sin(angle + 0.5) * r * 0.8)
            pygame.draw.line(surface, (60, 55, 50), (x1, y1), (x2, y2), 1)
        # Highlight
        pygame.draw.circle(surface, (130, 125, 115),
                           (cx - r // 4, cy - r // 4), max(1, r // 3))

    def draw_obstacle_rect(self, surface, o):
        """Draw a rectangular obstacle as a ruined wall / barrier."""
        x = int((o.x - o.width / 2) * self.scale)
        y = int((o.y - o.height / 2) * self.scale)
        w = int(o.width * self.scale)
        h = int(o.height * self.scale)

        # Shadow
        shadow = pygame.Rect(x + 3, y + 3, w, h)
        pygame.draw.rect(surface, (15, 18, 25), shadow)

        # Main wall
        main = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, (85, 80, 75), main)

        # Brick pattern
        brick_h = max(4, h // 4) if h > 8 else h
        brick_w = max(8, w // 5) if w > 16 else w
        for by in range(y, y + h, brick_h):
            offset = (brick_w // 2) if ((by - y) // brick_h) % 2 else 0
            for bx in range(x + offset, x + w, brick_w):
                br = pygame.Rect(bx, by,
                                 min(brick_w - 1, x + w - bx),
                                 min(brick_h - 1, y + h - by))
                pygame.draw.rect(surface, (95, 90, 82), br)
                pygame.draw.rect(surface, (70, 65, 60), br, 1)

        # Top highlight
        pygame.draw.line(surface, (120, 115, 105), (x, y), (x + w, y), 1)

    def draw_destructible(self, surface, d, tick_ms):
        """Draw destructible obstacle with cracking effect based on HP."""
        cx = int(d.x * self.scale)
        cy = int(d.y * self.scale)
        r = int(d.radius * self.scale)
        hp_ratio = max(0, d.hp / d.max_hp)

        # Color shifts from solid brown to cracked red
        red = int(180 + (255 - 180) * (1 - hp_ratio))
        green = int(120 * hp_ratio)
        blue = int(60 * hp_ratio)

        # Shadow
        pygame.draw.circle(surface, (15, 18, 25), (cx + 2, cy + 2), r)
        # Body
        pygame.draw.circle(surface, (red, green, blue), (cx, cy), r)

        # Wooden barrel look
        pygame.draw.circle(surface, (min(255, red + 20), green + 10, blue + 10),
                           (cx, cy), r - 2)

        # Cracks (more cracks = less HP)
        num_cracks = int((1 - hp_ratio) * 6) + 1
        for i in range(num_cracks):
            angle = i * (math.pi * 2 / num_cracks) + d.x
            inner_r = r * 0.2
            outer_r = r * (0.5 + (1 - hp_ratio) * 0.4)
            x1 = cx + int(math.cos(angle) * inner_r)
            y1 = cy + int(math.sin(angle) * inner_r)
            x2 = cx + int(math.cos(angle) * outer_r)
            y2 = cy + int(math.sin(angle) * outer_r)
            pygame.draw.line(surface, (40, 20, 10), (x1, y1), (x2, y2), 2)

        # Danger glow when low HP
        if hp_ratio < 0.4:
            glow_alpha = int(40 + 30 * math.sin(tick_ms / 200))
            glow_surf = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 100, 30, glow_alpha),
                               (r * 2, r * 2), r * 2)
            surface.blit(glow_surf, (cx - r * 2, cy - r * 2))

    # ----------------------------------------------------------- PROJECTILE
    def draw_projectile(self, surface, p, tick_ms):
        """Draw projectile as a glowing energy bullet."""
        cx = int(p.x * self.scale)
        cy = int(p.y * self.scale)
        r = max(3, int(p.radius * self.scale * 1.5))

        # Trail
        trail_len = 4
        for i in range(trail_len):
            tx = cx - int(p.dx * (i + 1) * 3)
            ty = cy - int(p.dy * (i + 1) * 3)
            alpha = 180 - i * 40
            trail_surf = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (255, 200, 60, max(0, alpha)),
                               (r * 2, r * 2), max(1, r - i))
            surface.blit(trail_surf, (tx - r * 2, ty - r * 2))

        # Core
        pygame.draw.circle(surface, (255, 255, 200), (cx, cy), r)
        pygame.draw.circle(surface, (255, 240, 100), (cx, cy), max(1, r - 1))

    # ---------------------------------------------------------- RELOAD POINT
    def draw_reload_point(self, surface, rp, tick_ms):
        """Draw ammo reload point as a glowing crate."""
        cx = int(rp.x * self.scale)
        cy = int(rp.y * self.scale)
        r = int(rp.radius * self.scale)

        # Floating effect
        float_y = int(3 * math.sin(tick_ms / 400))

        # Glow
        glow_surf = pygame.Surface((r * 5, r * 5), pygame.SRCALPHA)
        glow_alpha = int(50 + 30 * math.sin(tick_ms / 300))
        pygame.draw.circle(glow_surf, (50, 220, 80, glow_alpha),
                           (r * 5 // 2, r * 5 // 2), r * 5 // 2)
        surface.blit(glow_surf, (cx - r * 5 // 2, cy + float_y - r * 5 // 2))

        # Crate body
        crate = pygame.Rect(cx - r, cy + float_y - r, r * 2, r * 2)
        pygame.draw.rect(surface, (40, 140, 50), crate, border_radius=3)
        pygame.draw.rect(surface, (60, 180, 70), crate.inflate(-4, -4), border_radius=2)

        # Ammo symbol (bullet icon)
        pygame.draw.rect(surface, (220, 200, 60),
                         (cx - 2, cy + float_y - r // 2, 4, r))
        pygame.draw.circle(surface, (220, 200, 60), (cx, cy + float_y - r // 2), 3)

    # -------------------------------------------------------------- EXIT
    def draw_exit(self, surface, ex, ey, er, tick_ms):
        """Draw exit as a portal/door."""
        cx = int(ex * self.scale)
        cy = int(ey * self.scale)
        r = int(er * self.scale)

        # Rotating rings
        pulse = math.sin(tick_ms / 500) * 0.15
        ring_r = int(r * (1 + pulse))

        # Outer glow
        glow_surf = pygame.Surface((ring_r * 5, ring_r * 5), pygame.SRCALPHA)
        for i in range(3):
            alpha = 40 - i * 12
            pygame.draw.circle(glow_surf, (255, 200, 50, max(0, alpha)),
                               (ring_r * 5 // 2, ring_r * 5 // 2),
                               ring_r + i * 8)
        surface.blit(glow_surf, (cx - ring_r * 5 // 2, cy - ring_r * 5 // 2))

        # Portal rings (rotating)
        angle_offset = tick_ms / 1000
        for i in range(8):
            angle = angle_offset + i * (math.pi / 4)
            px = cx + int(math.cos(angle) * ring_r)
            py = cy + int(math.sin(angle) * ring_r)
            pygame.draw.circle(surface, (255, 220, 80), (px, py), max(2, ring_r // 6))

        # Inner portal
        pygame.draw.circle(surface, (255, 200, 50), (cx, cy), ring_r)
        pygame.draw.circle(surface, (255, 240, 120), (cx, cy), int(ring_r * 0.7))
        pygame.draw.circle(surface, (255, 255, 200), (cx, cy), int(ring_r * 0.35))

        # EXIT text
        font = pygame.font.SysFont("arial", max(10, ring_r // 2), bold=True)
        txt = font.render("EXIT", True, (80, 50, 0))
        txt_rect = txt.get_rect(center=(cx, cy))
        surface.blit(txt, txt_rect)
