"""
Robot Survivor 2045 - Lanceur avec menu de selection de mode.
Usage: python play.py
"""
import sys
sys.path.insert(0, "src")

import pygame
import math


def show_menu(screen_w, screen_h):
    """Affiche le menu et retourne 0 (manuel) ou 1 (auto) ou None (quitter)."""
    screen = pygame.display.set_mode((screen_w, screen_h))
    pygame.display.set_caption("Robot Survivor 2045 - Menu")

    font_title = pygame.font.SysFont("arial", 52, bold=True)
    font_sub = pygame.font.SysFont("arial", 20)
    font_option = pygame.font.SysFont("consolas", 28, bold=True)
    font_desc = pygame.font.SysFont("arial", 15)
    font_hint = pygame.font.SysFont("consolas", 13)

    selected = 0
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key in (pygame.K_UP, pygame.K_LEFT):
                    selected = 1 - selected
                if event.key in (pygame.K_DOWN, pygame.K_RIGHT):
                    selected = 1 - selected
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return selected

        tick = pygame.time.get_ticks()
        screen.fill((12, 14, 22))
        cx = screen_w // 2
        cy = screen_h // 2

        # Grille animee de fond
        for x in range(0, screen_w, 40):
            a = int(15 + 5 * math.sin(tick / 1000 + x / 80))
            pygame.draw.line(screen, (a, a + 2, a + 5), (x, 0), (x, screen_h), 1)
        for y in range(0, screen_h, 40):
            a = int(15 + 5 * math.sin(tick / 1200 + y / 60))
            pygame.draw.line(screen, (a, a + 2, a + 5), (0, y), (screen_w, y), 1)

        # Titre
        t = font_title.render("ROBOT SURVIVOR", True, (220, 230, 250))
        screen.blit(t, t.get_rect(center=(cx, cy - 160)))

        # Sous-titre
        pulse = int(20 * math.sin(tick / 600))
        s = font_sub.render("2045 - NeoTech Labs Incident", True,
                            (140 + pulse, 150 + pulse, 170 + pulse))
        screen.blit(s, s.get_rect(center=(cx, cy - 120)))

        # Ligne separatrice
        pygame.draw.line(screen, (50, 55, 70), (cx - 200, cy - 90), (cx + 200, cy - 90), 1)

        # Label
        ch = font_desc.render("Choisissez un mode de jeu :", True, (120, 130, 150))
        screen.blit(ch, ch.get_rect(center=(cx, cy - 65)))

        # Options
        options = [
            ("JOUER MANUELLEMENT", "Controlez RX-7 avec les fleches du clavier", (80, 180, 255)),
            ("AGENT AUTONOME", "Observez l'IA piloter RX-7 automatiquement", (80, 255, 120)),
        ]

        for i, (label, desc, color) in enumerate(options):
            oy = cy - 20 + i * 100
            is_sel = (i == selected)
            box_w = 420
            box_h = 76
            box_x = cx - box_w // 2
            box_y = oy - 10

            # Glow si selectionne
            if is_sel:
                glow = pygame.Surface((box_w + 20, box_h + 20), pygame.SRCALPHA)
                ga = int(30 + 15 * math.sin(tick / 300))
                pygame.draw.rect(glow, (*color, ga), (0, 0, box_w + 20, box_h + 20),
                                 border_radius=14)
                screen.blit(glow, (box_x - 10, box_y - 10))

            bg = (30, 35, 50) if is_sel else (20, 22, 32)
            bc = color if is_sel else (50, 55, 65)
            pygame.draw.rect(screen, bg, (box_x, box_y, box_w, box_h), border_radius=10)
            pygame.draw.rect(screen, bc, (box_x, box_y, box_w, box_h), width=2,
                             border_radius=10)

            # Indicateur fleche / cercle
            if is_sel:
                ix = box_x + 25
                iy = oy + box_h // 2 - 18
                pygame.draw.polygon(screen, color,
                                    [(ix, iy), (ix + 16, iy + 12), (ix, iy + 24)])
            else:
                pygame.draw.circle(screen, (60, 65, 75),
                                   (box_x + 33, oy + box_h // 2 - 6), 8, 2)

            # Texte
            tc = (240, 245, 255) if is_sel else (150, 155, 170)
            lt = font_option.render(label, True, tc)
            screen.blit(lt, (box_x + 55, oy + 2))

            dc = (160, 170, 190) if is_sel else (100, 105, 120)
            dt_txt = font_desc.render(desc, True, dc)
            screen.blit(dt_txt, (box_x + 55, oy + 36))

        # Controles
        ht = font_hint.render(
            "HAUT/BAS : Naviguer  |  ENTREE : Confirmer  |  ECHAP : Quitter",
            True, (80, 85, 100))
        screen.blit(ht, ht.get_rect(center=(cx, cy + 200)))

        # Mini robot en bas a gauche
        rx, ry = 80, screen_h - 80
        bob = int(4 * math.sin(tick / 500))
        pygame.draw.rect(screen, (50, 60, 80),
                         (rx - 18, ry - 12 + bob, 36, 24), border_radius=3)
        pygame.draw.rect(screen, (35, 40, 50), (rx - 18, ry - 12 + bob, 36, 5))
        pygame.draw.rect(screen, (35, 40, 50), (rx - 18, ry + 7 + bob, 36, 5))
        pygame.draw.circle(screen, (70, 85, 110), (rx, ry + bob), 10)
        pygame.draw.line(screen, (90, 105, 130), (rx, ry + bob), (rx + 22, ry + bob), 3)
        ep = int(20 * math.sin(tick / 200))
        pygame.draw.circle(screen, (80 + ep, 180 + ep // 2, 255), (rx + 4, ry - 2 + bob), 2)

        pygame.display.flip()
        clock.tick(30)


# ==================================================================
#  MAIN
# ==================================================================
if __name__ == "__main__":
    from robot_survivor.config import load_config
    from robot_survivor.controller import Controller
    from robot_survivor.view import GameView
    from robot_survivor.model.game_model import GameModel
    from robot_survivor.ai_agent import AIAgent

    config = load_config("config/default.json")
    pygame.init()

    screen_w = int(config["world"]["width"] * config["world"]["scale"])
    screen_h = int(config["world"]["height"] * config["world"]["scale"])

    # Afficher le menu
    choice = show_menu(screen_w, screen_h)

    if choice is None:
        pygame.quit()
        sys.exit()

    auto_mode = (choice == 1)
    mode_name = "AGENT AUTONOME" if auto_mode else "MODE MANUEL"
    print(f"Mode selectionne : {mode_name}")

    # Simplify autonomous runs: one wave only, no respawn loop.
    if auto_mode:
        config.setdefault("spawn", {})["single_wave"] = True

    # Initialiser le jeu
    model = GameModel(config)
    view = GameView(model)
    view.game_mode = "AUTO" if auto_mode else "MANUEL"

    controller = Controller()
    agent = AIAgent(model) if auto_mode else None

    # Connecter les particules
    model.on_zombie_killed(
        lambda x, y, boss: view.particles.emit_zombie_death(x, y, boss))
    model.on_destructible_destroyed(
        lambda x, y: view.particles.emit_explosion(x, y))

    # Boucle de jeu
    clock = pygame.time.Clock()
    running = True

    while running:
        dt = clock.tick(60) / 1000.0

        # Toujours traiter les events clavier (pause, quit)
        commands, running, toggle_pause = controller.poll()

        if auto_mode:
            ai_commands = agent.decide(dt)
            model.update(dt, ai_commands)
        else:
            model.update(dt, commands)

        view.render()

    pygame.quit()
    print(f"Partie terminee. Score final : {model.score}")
