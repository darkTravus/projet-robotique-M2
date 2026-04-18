import argparse
import logging
import pygame

from .config import load_config
from .input_provider import ConfigurableInputProvider
from .view import GameView
from .model.game_model import GameModel


def main():
    parser = argparse.ArgumentParser(description="Robot Survivor 2045 — NeoTech Labs Incident")
    parser.add_argument("--config", default="config/default.json", help="Path to config JSON")
    parser.add_argument("--seed", type=int, help="Random seed for reproducible maps")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--fps", type=int, help="Override FPS")
    parser.add_argument("--mode", choices=["manual", "ai"], default="manual",
                        help="Mode de jeu: manual (clavier) ou ai (agent autonome)")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )
    logger = logging.getLogger("robot_survivor")

    config = load_config(args.config)
    if args.fps:
        config["fps"] = args.fps

    pygame.init()

    model = GameModel(config, seed=args.seed)
    view = GameView(model)
    
    # ✨ NOUVEAU: Créer input provider selon le mode
    input_provider = ConfigurableInputProvider.create(args.mode, model)
    
    # Afficher le mode choisi
    logger.info("Game started in %s mode — Kill all zombies and reach the EXIT!", args.mode.upper())

    # Wire model events to particle system
    model.on_zombie_killed(lambda x, y, boss: view.particles.emit_zombie_death(x, y, boss))
    model.on_destructible_destroyed(lambda x, y: view.particles.emit_explosion(x, y))

    clock = pygame.time.Clock()
    running = True
    paused = False
    end_state_logged = False

    while running:
        dt = clock.tick(config["fps"]) / 1000.0

        # ✨ NOUVEAU: Utiliser input_provider au lieu de controller
        commands = input_provider.get_commands(dt)
        
        # ✨ NOUVEAU: Gérer running et toggle_pause depuis input_provider
        if hasattr(input_provider, 'running'):
            running = input_provider.running
        
        if hasattr(input_provider, 'toggle_pause') and input_provider.toggle_pause:
            paused = not paused
            logger.debug("Pause toggled: %s", paused)

        if not paused:
            model.update(dt, commands)

        view.render()

        if model.game_over and not end_state_logged:
            logger.info("Game Over! Score: %d", model.score)
            end_state_logged = True
        elif model.win and not end_state_logged:
            logger.info("Victory! Score: %d", model.score)
            end_state_logged = True

    pygame.quit()
    logger.info("Game ended. Final score: %d", model.score)


if __name__ == "__main__":
    main()
