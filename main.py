"""
Main entry point for the game
"""
import pygame
from core.game import Game

def main():
    """Initialize and run the game"""
    pygame.init()
    
    # Create game instance
    game = Game()
    
    # Run the game
    game.run()
    
    # Cleanup
    pygame.quit()

if __name__ == "__main__":
    main()

