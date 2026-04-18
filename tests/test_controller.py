import pygame
from robot_survivor.input_provider import HumanInputProvider


def test_controller_arrow_keys(monkeypatch):
    provider = HumanInputProvider()

    monkeypatch.setattr(pygame, "event", type("E", (), {"get": staticmethod(lambda: [])}))
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: {pygame.K_UP: True, pygame.K_LEFT: True})

    commands = provider.get_commands(0.016)

    assert provider.running is True
    assert provider.toggle_pause is False
    assert commands["v"] == 1
    assert commands["w"] == -1
