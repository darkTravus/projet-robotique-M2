"""
Minimap Renderer for Robot Survivor.
Affiche la carte mini en bas à droite.
"""

import pygame
import math


class MinimapRenderer:
    """Rend la minimap du jeu."""
    
    def __init__(self, config: dict, screen_w: int, screen_h: int):
        """Initialise le renderer minimap."""
        self.config = config
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.font_mini = pygame.font.SysFont("consolas", 11)
    
    def render(self, screen: pygame.Surface, model):
        """
        Rend la minimap complète.
        
        Args:
            screen: Surface Pygame
            model: GameModel avec todos les éléments
        """
        mini_w, mini_h = 160, 120
        mx = self.screen_w - mini_w - 10
        my = self.screen_h - mini_h - 26
        sx = mini_w / model.world_w
        sy = mini_h / model.world_h

        mini_surf = pygame.Surface((mini_w + 4, mini_h + 4), pygame.SRCALPHA)
        pygame.draw.rect(mini_surf, (10, 12, 20, 200),
                         (0, 0, mini_w + 4, mini_h + 4), border_radius=4)
        screen.blit(mini_surf, (mx - 2, my - 2))

        # Obstacles
        for o in model.obstacles:
            if hasattr(o, 'width') and hasattr(o, 'height'):
                orect = pygame.Rect(
                    mx + int((o.x - o.width / 2) * sx),
                    my + int((o.y - o.height / 2) * sy),
                    max(2, int(o.width * sx)),
                    max(2, int(o.height * sy)))
                pygame.draw.rect(screen, (70, 65, 60), orect)
            elif hasattr(o, 'radius'):
                pygame.draw.circle(screen, (70, 65, 60),
                                   (mx + int(o.x * sx), my + int(o.y * sy)),
                                   max(2, int(o.radius * sx)))

        # Exit portal
        pygame.draw.circle(screen, (255, 200, 50),
                           (mx + int(model.exit_x * sx),
                            my + int(model.exit_y * sy)), 4)

        # Zombies
        for z in model.zombies:
            color = (200, 40, 40) if z.boss else (0, 180, 0)
            pygame.draw.circle(screen, color,
                               (mx + int(z.x * sx), my + int(z.y * sy)),
                               3 if z.boss else 2)

        # Robot
        r = model.robot
        pygame.draw.circle(screen, (80, 180, 255),
                           (mx + int(r.x * sx), my + int(r.y * sy)), 3)
        dx = math.cos(r.theta) * 8
        dy = math.sin(r.theta) * 8
        pygame.draw.line(screen, (150, 200, 255),
                         (mx + int(r.x * sx), my + int(r.y * sy)),
                         (mx + int(r.x * sx + dx), my + int(r.y * sy + dy)), 1)

        # Border
        pygame.draw.rect(screen, (60, 70, 90),
                         (mx - 2, my - 2, mini_w + 4, mini_h + 4),
                         width=1, border_radius=4)
        
        # Label
        lbl = self.font_mini.render("CARTE", True, (100, 110, 130))
        screen.blit(lbl, (mx, my - 13))
