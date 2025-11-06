"""
Rendering system for the game
"""
import pygame
from config.config import SCREEN_WIDTH, SCREEN_HEIGHT, BLACK


class Renderer:
    """Handles all rendering: game objects, HUD, menus, overlays"""
    
    def __init__(self, screen):
        """
        Initialize renderer
        
        Args:
            screen: Pygame screen surface
        """
        self.screen = screen
    
    def get_screen_size(self):
        """Get current screen size"""
        return self.screen.get_size()
    
    def render_menu(self):
        """Render menu screen"""
        screen_width, screen_height = self.get_screen_size()
        font = pygame.font.Font(None, 74)
        text = font.render("Deep Ricochet: Dungeons", True, (255, 255, 255))
        text_rect = text.get_rect(center=(screen_width // 2, screen_height // 2 - 50))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 36)
        instruction = font_small.render("Press ENTER to start | F11 for Fullscreen", True, (200, 200, 200))
        inst_rect = instruction.get_rect(center=(screen_width // 2, screen_height // 2 + 50))
        self.screen.blit(instruction, inst_rect)
    
    def render_pause_overlay(self):
        """Render pause overlay"""
        screen_width, screen_height = self.get_screen_size()
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        font = pygame.font.Font(None, 74)
        text = font.render("PAUSED", True, (255, 255, 255))
        text_rect = text.get_rect(center=(screen_width // 2, screen_height // 2))
        self.screen.blit(text, text_rect)
    
    def render_game_over_overlay(self):
        """Render game over overlay"""
        screen_width, screen_height = self.get_screen_size()
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        font = pygame.font.Font(None, 74)
        text = font.render("GAME OVER", True, (255, 0, 0))
        text_rect = text.get_rect(center=(screen_width // 2, screen_height // 2 - 50))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 36)
        instruction = font_small.render("Press ENTER to restart", True, (200, 200, 200))
        inst_rect = instruction.get_rect(center=(screen_width // 2, screen_height // 2 + 50))
        self.screen.blit(instruction, inst_rect)
    
    def render_game_field(self, line_final, enemies, projectiles, pickups, player):
        """
        Render game field (playable area)
        
        Args:
            line_final: LineFinal system
            enemies: List of enemies
            projectiles: List of projectiles
            pickups: List of pickups
            player: Player object
        
        Returns:
            tuple: (field_surface, offset_x, offset_y)
        """
        # Get current playable field size
        field_width, field_height = line_final.get_playable_field_size()
        
        # Get offset to center field on screen
        offset_x, offset_y = line_final.get_field_offset()
        
        # Create a surface for the playable field
        field_surface = pygame.Surface((field_width, field_height))
        # Use a slightly lighter background for better visibility
        field_surface.fill((20, 20, 30))  # Dark blue-gray instead of pure black
        
        # Draw line final slots first (behind everything - includes walls)
        line_final.draw(field_surface)
        
        # Draw enemies (only if within field bounds)
        for enemy in enemies:
            if line_final.is_point_in_field(enemy.x, enemy.y):
                enemy.draw(field_surface)
        
        # Draw projectiles (always draw, even if slightly outside field)
        for projectile in projectiles:
            # Always draw projectiles (they handle their own visibility)
            projectile.draw(field_surface)
        
        # Draw pickups
        for pickup in pickups:
            if line_final.is_point_in_field(pickup.x, pickup.y):
                pickup.draw(field_surface)
        
        # Draw player (only if within field bounds)
        player_x, player_y = player.get_position()
        if line_final.is_point_in_field(player_x, player_y):
            player.draw(field_surface)
        
        return field_surface, offset_x, offset_y
    
    def draw_hud(self, player, progression_system, line_final, auto_attack_enabled, wave_manager=None):
        """
        Draw HUD elements (HP, EXP, Level, Coins, Wave)
        
        Args:
            player: Player object
            progression_system: ProgressionSystem instance
            line_final: LineFinal system
            auto_attack_enabled: Whether auto-attack is enabled
            wave_manager: WaveManager instance (optional)
        """
        # Font for HUD
        font_small = pygame.font.Font(None, 24)
        font_tiny = pygame.font.Font(None, 20)
        
        # Position HUD at top-left of screen
        hud_x = 10
        hud_y = 10
        line_height = 25
        
        # 1. HP Bar
        hp_bar_width = 200
        hp_bar_height = 20
        hp_bar_x = hud_x
        hp_bar_y = hud_y
        
        # HP bar background
        pygame.draw.rect(self.screen, (60, 60, 60), 
                        (hp_bar_x, hp_bar_y, hp_bar_width, hp_bar_height))
        
        # HP bar fill
        if hasattr(player, 'max_health') and player.max_health > 0:
            hp_ratio = player.health / player.max_health
            hp_fill_width = int(hp_bar_width * hp_ratio)
            if hp_fill_width > 0:
                hp_color = (255, 0, 0) if hp_ratio < 0.3 else (0, 255, 0) if hp_ratio > 0.6 else (255, 200, 0)
                pygame.draw.rect(self.screen, hp_color,
                                (hp_bar_x, hp_bar_y, hp_fill_width, hp_bar_height))
        
        # HP text
        hp_text = f"HP: {int(player.health) if hasattr(player, 'health') else 'N/A'}/{int(player.max_health) if hasattr(player, 'max_health') else 'N/A'}"
        hp_surface = font_tiny.render(hp_text, True, (255, 255, 255))
        self.screen.blit(hp_surface, (hp_bar_x + 5, hp_bar_y + 2))
        
        # 2. EXP Bar
        exp_bar_y = hud_y + line_height
        exp_bar_width = 200
        exp_bar_height = 15
        
        # EXP bar background
        pygame.draw.rect(self.screen, (40, 40, 60),
                        (hud_x, exp_bar_y, exp_bar_width, exp_bar_height))
        
        # EXP bar fill
        exp_ratio = progression_system.player_exp / progression_system.exp_to_next_level if progression_system.exp_to_next_level > 0 else 0
        exp_ratio = min(exp_ratio, 1.0)  # Clamp to 1.0
        exp_fill_width = int(exp_bar_width * exp_ratio)
        if exp_fill_width > 0:
            pygame.draw.rect(self.screen, (100, 200, 255),
                            (hud_x, exp_bar_y, exp_fill_width, exp_bar_height))
        
        # EXP text
        exp_text = f"EXP: {progression_system.player_exp}/{progression_system.exp_to_next_level}"
        exp_surface = font_tiny.render(exp_text, True, (255, 255, 255))
        self.screen.blit(exp_surface, (hud_x + 5, exp_bar_y + 1))
        
        # 3. Level
        level_y = hud_y + line_height * 2
        level_text = f"Level: {progression_system.player_level}"
        level_surface = font_small.render(level_text, True, (255, 255, 0))
        self.screen.blit(level_surface, (hud_x, level_y))
        
        # 4. Coins
        coins_y = hud_y + line_height * 3
        coins_text = f"Coins: {progression_system.coins}"
        coins_surface = font_small.render(coins_text, True, (255, 215, 0))
        self.screen.blit(coins_surface, (hud_x, coins_y))
        
        # 5. Line Final Info (slots fixing)
        line_final_y = hud_y + line_height * 4
        fixing_count = line_final.get_fixing_count()
        slots_text = f"Fixing: {fixing_count}/{line_final.current_slots} slots"
        slots_surface = font_tiny.render(slots_text, True, (255, 100, 100))
        self.screen.blit(slots_surface, (hud_x, line_final_y))
        
        # 6. Wave counter
        wave_y = hud_y + line_height * 5
        if wave_manager:
            wave_text = f"Wave: {wave_manager.get_current_wave()}"
            wave_surface = font_small.render(wave_text, True, (255, 150, 0))
            self.screen.blit(wave_surface, (hud_x, wave_y))
        
        # 7. Auto-Attack indicator
        auto_attack_y = hud_y + line_height * 6
        auto_text = f"Auto-Attack: {'ON [SPACE]' if auto_attack_enabled else 'OFF [SPACE]'}"
        auto_color = (0, 255, 0) if auto_attack_enabled else (128, 128, 128)
        auto_surface = font_tiny.render(auto_text, True, auto_color)
        self.screen.blit(auto_surface, (hud_x, auto_attack_y))

