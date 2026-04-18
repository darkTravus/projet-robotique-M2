"""
Abstraction des inputs du jeu avec Pattern Strategy.
Permet de switcher entre mode MANUEL et mode IA facilement.
"""

from abc import ABC, abstractmethod
import pygame
from .ai_agent import AIAgent


class InputProvider(ABC):
    """Abstraction pour capturer les entrées de jeu."""
    
    @abstractmethod
    def get_commands(self, dt: float) -> dict:
        """
        Retourne les commandes du joueur/agent.
        
        Returns:
            dict: {"v": float, "w": float, "attack": bool, "shoot": bool}
        """
        pass


class HumanInputProvider(InputProvider):
    """Capture les entrées au clavier (Pygame)."""
    
    def __init__(self):
        self.running = True
        self.toggle_pause = False
    
    def get_commands(self, dt: float) -> dict:
        """Capture clavier et retourne les commandes."""
        v = 0
        w = 0
        attack = False
        shoot = False
        self.toggle_pause = False
        self.running = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_p:
                    self.toggle_pause = True
                if event.key == pygame.K_SPACE:
                    attack = True
                if event.key == pygame.K_LCTRL or event.key == pygame.K_RCTRL:
                    shoot = True

        keys = pygame.key.get_pressed()

        if self._is_pressed(pygame.K_UP, keys):
            v = 1
        if self._is_pressed(pygame.K_DOWN, keys):
            v = -1
        if self._is_pressed(pygame.K_LEFT, keys):
            w = -1
        if self._is_pressed(pygame.K_RIGHT, keys):
            w = 1

        return {
            "v": v,
            "w": w,
            "attack": attack,
            "shoot": shoot
        }
    
    def _is_pressed(self, key: int, keys: tuple) -> bool:
        """Helper pour vérifier si une touche est enfoncée."""
        try:
            return keys[key]
        except (IndexError, KeyError, TypeError):
            return False


class AIInputProvider(InputProvider):
    """Utilise AIAgent pour décider les actions."""
    
    def __init__(self, model):
        self.model = model
        self.agent = AIAgent(model)
        self.running = True
        self.toggle_pause = False
    
    def get_commands(self, dt: float) -> dict:
        """Retourne les décisions de l'agent IA et traite les événements système."""
        self.toggle_pause = False

        # Même en mode IA, on doit vider la file d'événements pour garder
        # la fenêtre responsive (fermeture, pause, etc.).
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_p:
                    self.toggle_pause = True

        return self.agent.decide(dt)


class ConfigurableInputProvider:
    """Factory pour choisir le provider selon la configuration."""
    
    @staticmethod
    def create(mode: str, model=None) -> InputProvider:
        """
        Factory method pour créer le bon provider.
        
        Args:
            mode: "manual" ou "ai"
            model: Requis si mode="ai"
        
        Returns:
            InputProvider: HumanInputProvider ou AIInputProvider
        
        Raises:
            ValueError: Si mode est inconnu ou model manquant
        """
        if mode == "ai":
            if model is None:
                raise ValueError("model requis pour mode 'ai'")
            return AIInputProvider(model)
        elif mode == "manual":
            return HumanInputProvider()
        else:
            raise ValueError(f"Mode inconnu: {mode}. Utilisez 'manual' ou 'ai'.")
