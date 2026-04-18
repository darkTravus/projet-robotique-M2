import math


class AIAgent:
    """Agent autonome intelligent pour Robot Survivor 2045."""

    STATE_FIGHT   = "COMBAT"
    STATE_FLEE    = "FUITE"
    STATE_COLLECT = "RECHARGE"
    STATE_EXIT    = "SORTIE"

    # --- Seuils comportementaux ---
    LOW_HP_FLEE  = 0.25   # fuite critique
    MID_HP_FLEE  = 0.5    # fuite sous pression
    NEARBY_RANGE = 3.0    # rayon «zombies proches»
    FIGHT_RANGE  = 10.0   # rayon d'engagement combat

    # --- Navigation / désenlisement ---
    STUCK_EPSILON     = 0.01
    STUCK_FIRST_STAGE = 0.5
    STUCK_SECOND_STAGE = 1.5
    STUCK_RESET       = 3.0
    DETOUR_OFFSET     = 1.8
    DETOUR_STEPS      = 10
    NAV_STUCK_THRESHOLD = 0.35

    def __init__(self, model):
        self.model = model
        self.state = self.STATE_FIGHT
        self.stuck_timer    = 0.0
        self.flee_timer     = 0.0
        self.state_lock_timer = 0.0
        self._unstuck_dir   = 1.0
        self.shoot_cd = self.attack_cd = 0.0
        self.last_x, self.last_y = model.robot.x, model.robot.y

        ai_cfg = model.config.get("ai", {})
        self.debug_logs  = bool(ai_cfg.get("debug_logs", False))
        self.log_interval = float(ai_cfg.get("log_interval", 0.35))
        self._log_cooldown = 0.0
        self._last_zombie_count  = len(model.zombies)
        self._last_exit_unlocked = bool(getattr(model, "exit_unlocked", False))

        self._exit_last_dist = math.hypot(
            getattr(model, "exit_x", model.world_w) - model.robot.x,
            getattr(model, "exit_y", model.world_h) - model.robot.y,
        )
        self._exit_no_progress = 0.0

    # ------------------------------------------------------------------ #
    #  Boucle principale                                                   #
    # ------------------------------------------------------------------ #

    def decide(self, dt):
        m, r = self.model, self.model.robot

        if m.win or m.game_over:
            return {"v": 0.0, "w": 0.0, "attack": False, "shoot": False}

        # Timers
        for attr in ("shoot_cd", "attack_cd", "flee_timer", "state_lock_timer", "_log_cooldown"):
            val = getattr(self, attr) - dt
            setattr(self, attr, val if val > 0 else 0.0)

        moved = math.hypot(r.x - self.last_x, r.y - self.last_y)
        self.stuck_timer = self.stuck_timer + dt if moved < self.STUCK_EPSILON else 0.0
        self.last_x, self.last_y = r.x, r.y

        self._log_world_changes()

        if getattr(m, "exit_unlocked", False) or not m.zombies:
            prev = self.state
            self.state = self.STATE_EXIT
            self._log(prev, "exit_unlocked_direct", forced=True)
            return self._act_exit(dt, peaceful=True)

        self._choose_state()

        dispatch = {
            self.STATE_FLEE:    self._act_flee,
            self.STATE_FIGHT:   self._act_fight,
            self.STATE_COLLECT: self._act_collect,
            self.STATE_EXIT:    lambda dt: self._act_exit(dt, peaceful=False),
        }
        return dispatch[self.state](dt)

    # ------------------------------------------------------------------ #
    #  Sélection d'état                                                    #
    # ------------------------------------------------------------------ #

    def _choose_state(self):
        m, r = self.model, self.model.robot
        prev = self.state

        if not m.zombies:
            self._set_state(self.STATE_EXIT, "no_zombies", lock=0.0, forced=True)
            self.flee_timer = 0.0
            return

        z, cd = self._closest()
        nearby   = self._zombies_in_range(self.NEARBY_RANGE)
        hp_ratio = r.hp / m.config["robot"]["hp"]

        # Urgence contact
        if cd < 0.55:
            self.flee_timer = max(self.flee_timer, 1.0)
            self._set_state(self.STATE_FLEE, "emergency_contact", lock=0.1,
                            nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            return

        # Plus de munitions, pas de point de recharge
        if m.ammo <= 0 and (nearby >= 2 or cd < 1.4) and not m.reload_points:
            self.flee_timer = max(self.flee_timer, 0.9)
            self._set_state(self.STATE_FLEE, "no_ammo_pressure", lock=0.1,
                            nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            return

        if self.state_lock_timer > 0:
            self._log(prev, "state_lock", locked=True,
                      nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            return

        # Danger HP
        if hp_ratio < self.LOW_HP_FLEE and nearby >= 2:
            self.flee_timer = 2.0
            self._set_state(self.STATE_FLEE, "critical_hp", lock=0.2,
                            nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            return
        if self.flee_timer > 0:
            self._set_state(self.STATE_FLEE, "flee_timer", lock=0.15,
                            nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            return
        if nearby >= 4 and hp_ratio < self.MID_HP_FLEE:
            self.flee_timer = 1.5
            self._set_state(self.STATE_FLEE, "pressure", lock=0.2,
                            nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            return

        # Recharge
        if m.ammo <= m.ammo_critical and m.reload_points:
            safe = cd > (0.65 if m.ammo <= 0 else 1.8) and (m.ammo <= 0 or nearby <= 2)
            if safe:
                self._set_state(self.STATE_COLLECT, "low_ammo", lock=0.2,
                                nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            else:
                self.flee_timer = max(self.flee_timer, 0.8)
                self._set_state(self.STATE_FLEE, "reload_unsafe", lock=0.12,
                                nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)
            return

        # Combat / sortie par défaut
        target_state = self.STATE_FIGHT if cd < self.FIGHT_RANGE else self.STATE_EXIT
        self._set_state(target_state, "fight" if target_state == self.STATE_FIGHT else "default_exit",
                        lock=0.2, nearby=nearby, hp_ratio=hp_ratio, closest_dist=cd)

    def _set_state(self, new_state, reason, lock, **kw):
        prev = self.state
        self.state = new_state
        self.state_lock_timer = lock
        self._log(prev, reason, **kw)

    # ------------------------------------------------------------------ #
    #  Actions d'état                                                      #
    # ------------------------------------------------------------------ #

    def _act_fight(self, dt):
        m, r = self.model, self.model.robot
        t = self._best_target()
        if t is None:
            return self._act_exit(dt, peaceful=False)

        dx, dy = t.x - r.x, t.y - r.y
        d  = math.hypot(dx, dy)
        a  = math.atan2(dy, dx)
        ad = self._adiff(r.theta, a)
        atk_range = m.config["combat"].get("attack_range", 1.2) + r.radius
        ideal     = 4.0 if t.boss else 3.0

        attack = d < atk_range and abs(ad) < 0.6 and self.attack_cd <= 0
        if attack:
            self.attack_cd = 0.15
        shoot = abs(ad) < 0.35 and m.ammo > 0 and self.shoot_cd <= 0 and 1.5 < d < 10.0
        if shoot:
            self.shoot_cd = 0.25

        if d < ideal and d > atk_range:
            v, w = -0.5, max(-1, min(1, ad * 3.0))
        elif d < atk_range:
            v, w = 0, max(-1, min(1, ad * 3.0))
        else:
            v, w = self._nav(a, d, ideal)

        v, w = self._avoid(v, w)
        v, w = self._unstuck(v, w)
        return {"v": v, "w": w, "attack": attack, "shoot": shoot}

    def _act_flee(self, dt):
        m, r = self.model, self.model.robot
        fx = fy = 0.0
        for z in m.zombies:
            dx, dy = r.x - z.x, r.y - z.y
            d = max(0.5, math.hypot(dx, dy))
            f = (5.0 / (d * d)) * (2.0 if z.boss else 1.0)
            fx += dx / d * f
            fy += dy / d * f
        # Repulsion murs
        if r.x < 2:            fx += 0.3
        if r.x > m.world_w-2: fx -= 0.3
        if r.y < 2:            fy += 0.3
        if r.y > m.world_h-2: fy -= 0.3

        v, w = self._nav(math.atan2(fy, fx), 5.0, 0.5)
        v = max(0.6, v)
        v, w = self._avoid(v, w)
        attack, shoot = self._opportunistic(5.0, 1, 0.5)
        v, w = self._unstuck(v, w)
        return {"v": v, "w": w, "attack": attack, "shoot": shoot}

    def _act_collect(self, dt):
        m, r = self.model, self.model.robot
        if not m.reload_points:
            return self._act_fight(dt)

        rp = min(m.reload_points, key=lambda p: math.hypot(p.x - r.x, p.y - r.y))
        v, w = self._nav_to(rp.x, rp.y, 0.3)

        if m.ammo <= 0:
            z, zd = self._closest()
            if z:
                ad = self._adiff(r.theta, math.atan2(z.y - r.y, z.x - r.x))
                w -= 0.45 * (1.0 if ad > 0 else -1.0)
            v = max(v, 0.42 if zd > 1.2 else 0.32 if zd > 0.75 else v)

        v, w = self._avoid(v, w)
        attack, shoot = self._opportunistic(4.0, 1, 0.4)
        v, w = self._unstuck(v, w)
        return {"v": v, "w": w, "attack": attack, "shoot": shoot}

    def _act_exit(self, dt, peaceful):
        m, r = self.model, self.model.robot
        ex, ey = m.exit_x, m.exit_y

        # Suivi de progression
        d = math.hypot(r.x - ex, r.y - ey)
        if d < self._exit_last_dist - 0.1:
            self._exit_last_dist = d
            self._exit_no_progress = 0.0
        else:
            self._exit_no_progress += dt

        if self._exit_no_progress > 1.5:
            v, w = self._open_direction(ex, ey)
            self._exit_no_progress = max(0.0, self._exit_no_progress - 0.5)
        else:
            v, w = self._nav_to(ex, ey, 0.2)

        v, w = self._avoid(v, w)
        if abs(w) > 0.8 and abs(v) < 0.2:
            v = 0.25
        v, w = self._unstuck(v, w)

        if peaceful:
            return {"v": v, "w": w, "attack": False, "shoot": False}
        attack, shoot = self._opportunistic(6.0, 3, 0.4)
        return {"v": v, "w": w, "attack": attack, "shoot": shoot}

    # ------------------------------------------------------------------ #
    #  Navigation                                                          #
    # ------------------------------------------------------------------ #

    def _nav_to(self, tx, ty, min_dist):
        """Nav directe vers (tx, ty) avec détour si chemin bloqué."""
        r = self.model.robot
        if self.stuck_timer > self.NAV_STUCK_THRESHOLD or not self._clear(tx, ty):
            wp = self._detour(tx, ty)
            if wp:
                tx, ty = wp
        return self._nav(math.atan2(ty - r.y, tx - r.x),
                         math.hypot(tx - r.x, ty - r.y), min_dist)

    def _nav(self, angle, dist, min_dist):
        ad = self._adiff(self.model.robot.theta, angle)
        if abs(ad) > 0.2:
            return max(0, 1.0 - abs(ad) * 1.2) if dist > min_dist else 0, \
                   max(-1.0, min(1.0, ad * 3.0))
        return (1.0 if dist > min_dist else 0.3), ad * 2.0

    def _clear(self, tx, ty):
        """Vrai si le chemin direct vers (tx,ty) est libre."""
        r = self.model.robot
        for i in range(1, self.DETOUR_STEPS + 1):
            t = i / self.DETOUR_STEPS
            if self.model.env.collides(r.x + (tx - r.x) * t,
                                       r.y + (ty - r.y) * t, r.radius):
                return False
        return True

    def _detour(self, tx, ty):
        """Point de contournement latéral vers (tx,ty)."""
        r = self.model.robot
        dx, dy = tx - r.x, ty - r.y
        n = math.hypot(dx, dy)
        if n < 1e-6:
            return None
        ux, uy = dx / n, dy / n
        candidates = [
            (r.x - uy * self.DETOUR_OFFSET, r.y + ux * self.DETOUR_OFFSET),
            (r.x + uy * self.DETOUR_OFFSET, r.y - ux * self.DETOUR_OFFSET),
        ]
        valid = [
            (math.hypot(tx - cx, ty - cy), (cx, cy))
            for cx, cy in candidates
            if self.model.env.inside(cx, cy, r.radius)
            and not self.model.env.collides(cx, cy, r.radius)
            and self._clear(cx, cy)
        ]
        return min(valid)[1] if valid else None

    def _open_direction(self, tx, ty):
        """Scan 16 directions, retourne le cap le plus dégagé vers (tx,ty)."""
        r = self.model.robot
        target_a = math.atan2(ty - r.y, tx - r.x)
        best_a, best_s = target_a, -1.0
        for i in range(16):
            a = i * (2 * math.pi / 16)
            clear = sum(
                1 for d in (0.5, 1.0, 1.5, 2.0, 2.5)
                if not self.model.env.collides(r.x + math.cos(a) * d,
                                               r.y + math.sin(a) * d, r.radius)
            )
            score = clear + max(0.0, 1.0 - abs(self._adiff(a, target_a)) / math.pi)
            if score > best_s:
                best_s, best_a = score, a
        ad = self._adiff(r.theta, best_a)
        return (0.8 if abs(ad) < 0.4 else 0.3), max(-1.0, min(1.0, ad * 2.5))

    def _avoid(self, v, w):
        """Répulsion des obstacles proches + correction murs."""
        r, m = self.model.robot, self.model
        danger = turn_bias = 0.0
        for ao in (-0.7, -0.35, 0, 0.35, 0.7):
            for sd in (1.0, 1.8):
                cx = r.x + math.cos(r.theta + ao) * sd
                cy = r.y + math.sin(r.theta + ao) * sd
                if m.env.collides(cx, cy, r.radius):
                    wt = 1.0 / max(0.3, sd)
                    turn_bias += wt if ao <= 0 else -wt
                    danger += wt
        if danger > 0:
            w += 0.35 * turn_bias
            v *= max(0.25, 1.0 - 0.22 * danger)
        mg = 1.2
        if r.x < mg:            w += 0.6
        elif r.x > m.world_w - mg: w -= 0.6
        if r.y < mg:            w += 0.4
        elif r.y > m.world_h - mg: w -= 0.4
        return max(-1, min(1, v)), max(-1, min(1, w))

    def _unstuck(self, v, w):
        t = self.stuck_timer
        if t > self.STUCK_FIRST_STAGE:
            if t <= self.STUCK_SECOND_STAGE:
                return -0.2, 0.9 * self._unstuck_dir
            if t <= self.STUCK_RESET:
                return 0.55, -0.75 * self._unstuck_dir
            self.stuck_timer = 0.0
            self._unstuck_dir *= -1.0
        return v, w

    # ------------------------------------------------------------------ #
    #  Combat                                                              #
    # ------------------------------------------------------------------ #

    def _opportunistic(self, max_dist, min_ammo, tolerance):
        m, r = self.model, self.model.robot
        z, cd = self._closest()
        attack = cd < 1.5 and self.attack_cd <= 0
        if attack:
            self.attack_cd = 0.15
        shoot = False
        if z and cd < max_dist and m.ammo >= min_ammo and self.shoot_cd <= 0:
            if abs(self._adiff(r.theta, math.atan2(z.y - r.y, z.x - r.x))) < tolerance:
                shoot = True
                self.shoot_cd = 0.3
        return attack, shoot

    def _best_target(self):
        r = self.model.robot
        if not self.model.zombies:
            return None
        return min(self.model.zombies,
                   key=lambda z: math.hypot(z.x - r.x, z.y - r.y) - (z.damage * 2 if z.boss else z.damage) * 0.5)

    def _closest(self):
        r = self.model.robot
        if not self.model.zombies:
            return None, 999.0
        z = min(self.model.zombies, key=lambda z: math.hypot(z.x - r.x, z.y - r.y))
        return z, math.hypot(z.x - r.x, z.y - r.y)

    def _zombies_in_range(self, rng):
        r = self.model.robot
        return sum(1 for z in self.model.zombies if math.hypot(z.x - r.x, z.y - r.y) < rng)

    # ------------------------------------------------------------------ #
    #  Logs                                                                #
    # ------------------------------------------------------------------ #

    def _log_world_changes(self):
        if not self.debug_logs:
            return
        m = self.model
        zn = len(m.zombies)
        eu = bool(getattr(m, "exit_unlocked", False))
        if zn != self._last_zombie_count:
            print(f"[AI-POP] zombies: {self._last_zombie_count} -> {zn}, "
                  f"exit_unlocked={eu}, win={m.win}, game_over={m.game_over}")
            self._last_zombie_count = zn
        if eu != self._last_exit_unlocked:
            print(f"[AI-POP] exit_unlocked: {self._last_exit_unlocked} -> {eu}")
            self._last_exit_unlocked = eu

    def _log(self, prev_state, reason, **extra):
        if not self.debug_logs:
            return
        if self._log_cooldown > 0 and prev_state == self.state:
            return
        m = self.model
        payload = {
            "from": prev_state, "to": self.state, "reason": reason,
            "hp": round(m.robot.hp, 2),
            "hp_ratio": round(m.robot.hp / m.config["robot"]["hp"], 3),
            "ammo": m.ammo, "ammo_critical": m.ammo_critical,
            "zombies": len(m.zombies), "reload_points": len(m.reload_points),
            "flee_timer": round(self.flee_timer, 3),
            "state_lock": round(self.state_lock_timer, 3),
            "stuck_timer": round(self.stuck_timer, 3),
        }
        payload.update(extra)
        print(f"[AI] {payload}")
        self._log_cooldown = self.log_interval

    # ------------------------------------------------------------------ #
    #  Utilitaire                                                          #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _adiff(a, b):
        d = b - a
        while d >  math.pi: d -= 2 * math.pi
        while d < -math.pi: d += 2 * math.pi
        return d
