"""
Game state management
"""
from enum import Enum


class GameState(Enum):
    """Game states"""
    MENU = "menu"
    CHARACTER_SELECTION = "character_selection"
    RUNNING = "running"
    PAUSED = "paused"
    GAME_OVER = "game_over"

