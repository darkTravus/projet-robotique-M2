import pygame


class Controller:

    def poll(self):
        v = 0
        w = 0
        attack = False
        shoot = False
        toggle_pause = False
        running = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_p:
                    toggle_pause = True
                if event.key == pygame.K_SPACE:
                    attack = True
                if event.key == pygame.K_LCTRL or event.key == pygame.K_RCTRL:
                    shoot = True

        keys = pygame.key.get_pressed()

        def is_pressed(k):
            try:
                return keys[k]
            except (IndexError, KeyError, TypeError):
                return False

        if is_pressed(pygame.K_UP):
            v = 1
        if is_pressed(pygame.K_DOWN):
            v = -1
        if is_pressed(pygame.K_LEFT):
            w = -1
        if is_pressed(pygame.K_RIGHT):
            w = 1

        return {"v": v, "w": w, "attack": attack, "shoot": shoot}, running, toggle_pause