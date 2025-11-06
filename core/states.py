"""
Game state management
"""
from enum import Enum


class GameState(Enum):
    """Game states"""
    MENU = "menu"
    RUNNING = "running"
    PAUSED = "paused"
    GAME_OVER = "game_over"

