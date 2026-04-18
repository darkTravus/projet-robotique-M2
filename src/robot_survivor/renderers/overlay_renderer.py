"""
Overlay Renderer for Robot Survivor.
Affiche les écrans game over, victory, etc.
"""

import pygame


class OverlayRenderer:
    """Rend les overlays (game over, victory, etc.)."""
    
    def __init__(self, screen_w: int, screen_h: int):
        """Initialise le renderer overlay."""
        self.screen_w = screen_w
        self.screen_h = screen_h
        
        self.font_big = pygame.font.SysFont("arial", 48, bold=True)
        self.font_sub = pygame.font.SysFont("arial", 24)
        self.font_mini = pygame.font.SysFont("consolas", 11)
    
    def render_game_over(self, screen: pygame.Surface, score: int):
        """Affiche l'écran game over."""
        self._draw_overlay(screen, "GAME OVER", (220, 40, 40),
                          f"Score final : {score}",
                          "Appuyez sur ECHAP pour quitter")
    
    def render_victory(self, screen: pygame.Surface, score: int):
        """Affiche l'écran victoire."""
        self._draw_overlay(screen, "MISSION ACCOMPLIE", (50, 220, 80),
                          f"RX-7 a survecu ! Score : {score}",
                          "Appuyez sur ECHAP pour quitter")
    
    def _draw_overlay(self, screen: pygame.Surface, title: str, color: tuple,
                     subtitle: str, hint: str):
        """Rend un overlay générique."""
        overlay = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        title_surf = self.font_big.render(title, True, color)
        title_rect = title_surf.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 40))
        screen.blit(title_surf, title_rect)

        sub_surf = self.font_sub.render(subtitle, True, (220, 220, 220))
        sub_rect = sub_surf.get_rect(center=(self.screen_w // 2, self.screen_h // 2 + 10))
        screen.blit(sub_surf, sub_rect)

        hint_surf = self.font_mini.render(hint, True, (140, 140, 150))
        hint_rect = hint_surf.get_rect(center=(self.screen_w // 2, self.screen_h // 2 + 50))
        screen.blit(hint_surf, hint_rect)
