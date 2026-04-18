"""
HUD Renderer for Robot Survivor.
Affiche la barre de santé, énergie, munitions, score, etc.
"""

import pygame
import math


class HUDRenderer:
    """Rend l'interface HUD (barres, score, ammo, mode)."""
    
    def __init__(self, config: dict, screen_w: int, screen_h: int):
        """Initialise le renderer HUD."""
        self.config = config
        self.screen_w = screen_w
        self.screen_h = screen_h
        
        self.font_hud = pygame.font.SysFont("consolas", 16, bold=True)
        self.font_score = pygame.font.SysFont("consolas", 22, bold=True)
        self.font_label = pygame.font.SysFont("arial", 12, bold=True)
        self.font_mini = pygame.font.SysFont("consolas", 11)
        self.font_hud_mode = pygame.font.SysFont("consolas", 16, bold=True)
    
    def render(self, screen: pygame.Surface, robot, ammo: int, max_ammo: int, 
               score: int, game_mode: str, ammo_critical: int, energy_max: float):
        """
        Rend le HUD complet.
        
        Args:
            screen: Surface Pygame
            robot: Entité robot avec hp, energy, etc.
            ammo: Munitions actuelles
            max_ammo: Max munitions
            score: Score courant
            game_mode: "MANUEL" ou "AUTO"
            ammo_critical: Seuil munitions critiques
            energy_max: Énergie max
        """
        # Boîte HUD principal
        hud_w, hud_h = 280, 130
        hud_surf = pygame.Surface((hud_w, hud_h), pygame.SRCALPHA)
        pygame.draw.rect(hud_surf, (10, 12, 20, 200), (0, 0, hud_w, hud_h),
                         border_radius=6)
        pygame.draw.rect(hud_surf, (60, 70, 90, 120), (0, 0, hud_w, hud_h),
                         width=1, border_radius=6)
        screen.blit(hud_surf, (8, 8))

        # Barres santé/énergie
        self._draw_labeled_bar(screen, 16, 16, 220, 18, "PV",
                               robot.hp, self.config["robot"]["hp"],
                               (200, 50, 40), self.font_label)
        self._draw_labeled_bar(screen, 16, 42, 220, 18, "NRJ",
                               robot.energy, energy_max,
                               (50, 120, 220), self.font_label)

        # Munitions
        ammo_color = (255, 80, 60) if ammo <= ammo_critical else (220, 200, 60)
        ammo_txt = self.font_hud.render(
            f"MUNITIONS  {ammo}/{max_ammo}", True, ammo_color)
        screen.blit(ammo_txt, (16, 68))

        # Pip ammo indicator
        pip_x = 16
        for i in range(max_ammo):
            color = (220, 200, 60) if i < ammo else (50, 50, 55)
            pygame.draw.rect(screen, color,
                             (pip_x + i * 13, 88, 10, 6), border_radius=1)

        # Score
        score_txt = self.font_score.render(
            f"SCORE: {score}", True, (255, 255, 255))
        screen.blit(score_txt, (16, 102))

        # Mode badge (top center)
        self._draw_mode_badge(screen, game_mode)
    
    def render_enemy_counter(self, screen: pygame.Surface, zombie_count: int, 
                             has_boss: bool, tick: int):
        """Affiche le compteur d'ennemis top-right."""
        info_w, info_h = 180, 50
        info_surf = pygame.Surface((info_w, info_h), pygame.SRCALPHA)
        pygame.draw.rect(info_surf, (10, 12, 20, 200), (0, 0, info_w, info_h),
                         border_radius=6)
        pygame.draw.rect(info_surf, (60, 70, 90, 120), (0, 0, info_w, info_h),
                         width=1, border_radius=6)
        screen.blit(info_surf, (self.screen_w - info_w - 8, 8))

        enemy_txt = self.font_hud.render(f"ZOMBIES: {zombie_count}", True, (0, 200, 0))
        screen.blit(enemy_txt, (self.screen_w - info_w + 4, 16))
        
        if has_boss:
            pulse = int(30 * math.sin(tick / 200))
            boss_txt = self.font_hud.render("BOSS ACTIF", True, (255, 60 + pulse, 60))
            screen.blit(boss_txt, (self.screen_w - info_w + 4, 36))
    
    def render_hints(self, screen: pygame.Surface):
        """Affiche les hints de contrôle en bas."""
        hints = "FLECHES: Mouvement  |  ESPACE: Attaque  |  CTRL: Tir  |  P: Pause"
        hint_txt = self.font_mini.render(hints, True, (100, 110, 130))
        screen.blit(hint_txt, (8, self.screen_h - 18))
    
    def _draw_labeled_bar(self, screen, x, y, w, h, label, value, max_val, 
                         color_full, font_label):
        """Rend une barre avec étiquette."""
        lbl = font_label.render(label, True, (180, 185, 200))
        screen.blit(lbl, (x, y - 1))
        label_w = lbl.get_width() + 6
        bar_x = x + label_w
        bar_w = w - label_w

        pygame.draw.rect(screen, (30, 32, 40),
                         (bar_x, y, bar_w, h), border_radius=3)
        ratio = max(0, min(1, value / max_val))
        fill_w = int(bar_w * ratio)
        if fill_w > 0:
            pygame.draw.rect(screen, color_full,
                             (bar_x, y, fill_w, h), border_radius=3)
            shine = pygame.Surface((fill_w, h // 3), pygame.SRCALPHA)
            shine.fill((255, 255, 255, 30))
            screen.blit(shine, (bar_x, y))
        pygame.draw.rect(screen, (70, 75, 90),
                         (bar_x, y, bar_w, h), width=1, border_radius=3)
        val_txt = self.font_mini.render(f"{int(value)}/{int(max_val)}", True, (200, 205, 220))
        val_rect = val_txt.get_rect(midright=(bar_x + bar_w - 4, y + h // 2))
        screen.blit(val_txt, val_rect)
    
    def _draw_mode_badge(self, screen: pygame.Surface, game_mode: str):
        """Rend le badge du mode de jeu."""
        mode_color = (80, 255, 120) if game_mode == "AUTO" else (80, 180, 255)
        mode_label = "AGENT AUTONOME" if game_mode == "AUTO" else "MODE MANUEL"
        mode_surf = self.font_hud_mode.render(mode_label, True, mode_color)
        mode_rect = mode_surf.get_rect(center=(self.screen_w // 2, 18))
        badge_w = mode_rect.width + 24
        badge_h = mode_rect.height + 8
        badge_surf = pygame.Surface((badge_w, badge_h), pygame.SRCALPHA)
        pygame.draw.rect(badge_surf, (10, 12, 20, 200), (0, 0, badge_w, badge_h),
                         border_radius=4)
        pygame.draw.rect(badge_surf, (*mode_color, 100), (0, 0, badge_w, badge_h),
                         width=1, border_radius=4)
        screen.blit(badge_surf, (mode_rect.x - 12, mode_rect.y - 4))
        screen.blit(mode_surf, mode_rect)
