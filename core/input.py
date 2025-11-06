"""
Input handling system for the game
"""
import pygame
from core.states import GameState


class InputHandler:
    """Handles all input events and continuous input checking"""
    
    def __init__(self):
        self.auto_attack_enabled = False
    
    def handle_events(self, game_state, running_callback, pause_callback, 
                     menu_start_callback, game_over_reset_callback, shoot_callback):
        """
        Handle all input events
        
        Args:
            game_state: Current GameState
            running_callback: Function to set running = False
            pause_callback: Function to toggle pause
            menu_start_callback: Function to start game from menu
            game_over_reset_callback: Function to reset game from game over
            shoot_callback: Function to shoot projectile (called on mouse click)
        
        Returns:
            bool or tuple: Should continue running (False means quit), or ("toggle_fullscreen", True) for fullscreen
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_state == GameState.RUNNING:
                        pause_callback()
                    elif game_state == GameState.PAUSED:
                        pause_callback()
                    elif game_state == GameState.MENU:
                        return False
                elif event.key == pygame.K_RETURN:
                    if game_state == GameState.MENU:
                        menu_start_callback()
                    elif game_state == GameState.GAME_OVER:
                        game_over_reset_callback()
                elif event.key == pygame.K_SPACE:
                    # Toggle auto-attack
                    if game_state == GameState.RUNNING:
                        self.auto_attack_enabled = not self.auto_attack_enabled
                elif event.key == pygame.K_F11:
                    # Toggle fullscreen (can be called from any state)
                    return ("toggle_fullscreen", True)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and game_state == GameState.RUNNING:  # Left mouse button
                    shoot_callback()
        
        return True
    
    def check_continuous_shooting(self, game_state, shoot_callback):
        """
        Check if should shoot continuously (mouse held or auto-attack)
        
        Args:
            game_state: Current GameState
            shoot_callback: Function to shoot projectile
        """
        if game_state != GameState.RUNNING:
            return
        
        mouse_buttons = pygame.mouse.get_pressed()
        mouse_held = mouse_buttons[0]  # Left mouse button
        
        # Shoot if mouse is held OR auto-attack is enabled
        if mouse_held or self.auto_attack_enabled:
            shoot_callback()
    
    def reset(self):
        """Reset input state (e.g., on game reset)"""
        self.auto_attack_enabled = False

