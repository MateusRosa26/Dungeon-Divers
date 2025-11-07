"""
Upgrade Menu - UI for selecting upgrades on level up
"""
import pygame
from upgrade.upgrade_types import UpgradeType


class UpgradeMenu:
    """Menu for selecting upgrades on level up"""
    
    def __init__(self, screen_width, screen_height):
        """
        Initialize upgrade menu
        
        Args:
            screen_width: Screen width
            screen_height: Screen height
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.selected_index = 0
        self.upgrade_options = []
        self.visible = False
        self._last_keys = {}  # Track last key states for input handling
    
    def show(self, upgrade_options):
        """
        Show upgrade menu with options
        
        Args:
            upgrade_options: List of Upgrade instances (should be 3)
        """
        self.upgrade_options = upgrade_options[:3]  # Max 3 options
        self.selected_index = 0
        self.visible = True
    
    def hide(self):
        """Hide upgrade menu"""
        self.visible = False
        self.upgrade_options = []
        self.selected_index = 0
        self._last_keys = {}  # Reset key states
    
    def handle_input(self, keys):
        """
        Handle keyboard input for menu navigation
        
        Args:
            keys: pygame.key.get_pressed() result
        
        Returns:
            int or None: Selected upgrade index, or None if not confirmed
        """
        if not self.visible:
            return None
        
        # Check if keys were just pressed (not held) by comparing with previous state
        # Store previous state before checking
        prev_left = self._last_keys.get(pygame.K_LEFT, False) or self._last_keys.get(pygame.K_a, False)
        prev_right = self._last_keys.get(pygame.K_RIGHT, False) or self._last_keys.get(pygame.K_d, False)
        prev_one = self._last_keys.get(pygame.K_1, False)
        prev_two = self._last_keys.get(pygame.K_2, False)
        prev_three = self._last_keys.get(pygame.K_3, False)
        prev_confirm = self._last_keys.get(pygame.K_RETURN, False) or self._last_keys.get(pygame.K_SPACE, False)
        
        # Navigation - only trigger on key press, not while held
        left_pressed = (keys[pygame.K_LEFT] or keys[pygame.K_a]) and not prev_left
        right_pressed = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and not prev_right
        one_pressed = keys[pygame.K_1] and not prev_one
        two_pressed = keys[pygame.K_2] and not prev_two
        three_pressed = keys[pygame.K_3] and not prev_three
        confirm_pressed = (keys[pygame.K_RETURN] or keys[pygame.K_SPACE]) and not prev_confirm
        
        if left_pressed:
            self.selected_index = max(0, self.selected_index - 1)
        elif right_pressed:
            self.selected_index = min(len(self.upgrade_options) - 1, self.selected_index + 1)
        elif one_pressed:
            self.selected_index = 0
        elif two_pressed:
            if len(self.upgrade_options) > 1:
                self.selected_index = 1
        elif three_pressed:
            if len(self.upgrade_options) > 2:
                self.selected_index = 2
        
        # Update last keys state (after checking)
        self._last_keys[pygame.K_LEFT] = keys[pygame.K_LEFT]
        self._last_keys[pygame.K_a] = keys[pygame.K_a]
        self._last_keys[pygame.K_RIGHT] = keys[pygame.K_RIGHT]
        self._last_keys[pygame.K_d] = keys[pygame.K_d]
        self._last_keys[pygame.K_1] = keys[pygame.K_1]
        self._last_keys[pygame.K_2] = keys[pygame.K_2]
        self._last_keys[pygame.K_3] = keys[pygame.K_3]
        self._last_keys[pygame.K_RETURN] = keys[pygame.K_RETURN]
        self._last_keys[pygame.K_SPACE] = keys[pygame.K_SPACE]
        
        # Confirm selection
        if confirm_pressed:
            return self.selected_index
        
        return None
    
    def render(self, screen):
        """
        Render upgrade menu
        
        Args:
            screen: pygame.Surface to render on
        """
        if not self.visible or not self.upgrade_options:
            return
        
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Title
        font_large = pygame.font.Font(None, 48)
        title_text = "LEVEL UP! Choose an Upgrade"
        title_surface = font_large.render(title_text, True, (255, 255, 0))
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, 100))
        screen.blit(title_surface, title_rect)
        
        # Calculate card dimensions
        card_width = 280
        card_height = 350
        card_spacing = 20
        total_width = len(self.upgrade_options) * card_width + (len(self.upgrade_options) - 1) * card_spacing
        start_x = (self.screen_width - total_width) // 2
        card_y = 200
        
        # Render each upgrade option
        for i, upgrade in enumerate(self.upgrade_options):
            card_x = start_x + i * (card_width + card_spacing)
            is_selected = (i == self.selected_index)
            
            # Card background
            card_color = (60, 60, 80) if not is_selected else (80, 100, 120)
            border_color = (100, 150, 200) if is_selected else (40, 40, 60)
            border_width = 3 if is_selected else 1
            
            pygame.draw.rect(screen, card_color, (card_x, card_y, card_width, card_height))
            pygame.draw.rect(screen, border_color, (card_x, card_y, card_width, card_height), border_width)
            
            # Upgrade type indicator
            type_color = (255, 150, 0) if upgrade.upgrade_type == UpgradeType.NEW_PROJECTILE else (100, 200, 255)
            type_text = "NEW PROJECTILE" if upgrade.upgrade_type == UpgradeType.NEW_PROJECTILE else "BUFF"
            font_small = pygame.font.Font(None, 24)
            type_surface = font_small.render(type_text, True, type_color)
            screen.blit(type_surface, (card_x + 10, card_y + 10))
            
            # Upgrade name
            font_medium = pygame.font.Font(None, 32)
            name_surface = font_medium.render(upgrade.name, True, (255, 255, 255))
            name_rect = name_surface.get_rect(center=(card_x + card_width // 2, card_y + 50))
            screen.blit(name_surface, name_rect)
            
            # Description
            font_tiny = pygame.font.Font(None, 20)
            description_lines = self._wrap_text(upgrade.description, font_tiny, card_width - 20)
            desc_y = card_y + 90
            for line in description_lines:
                desc_surface = font_tiny.render(line, True, (200, 200, 200))
                screen.blit(desc_surface, (card_x + 10, desc_y))
                desc_y += 22
            
            # Selection indicator
            if is_selected:
                indicator_text = ">>> SELECTED <<<"
                indicator_surface = font_small.render(indicator_text, True, (255, 255, 0))
                indicator_rect = indicator_surface.get_rect(center=(card_x + card_width // 2, card_y + card_height - 40))
                screen.blit(indicator_surface, indicator_rect)
            
            # Number key hint
            number_text = f"[{i + 1}]"
            number_surface = font_small.render(number_text, True, (150, 150, 150))
            screen.blit(number_surface, (card_x + card_width - 40, card_y + 10))
        
        # Instructions
        font_tiny = pygame.font.Font(None, 24)
        instructions = [
            "Use LEFT/RIGHT or 1/2/3 to select",
            "Press ENTER or SPACE to confirm"
        ]
        inst_y = card_y + card_height + 30
        for instruction in instructions:
            inst_surface = font_tiny.render(instruction, True, (200, 200, 200))
            inst_rect = inst_surface.get_rect(center=(self.screen_width // 2, inst_y))
            screen.blit(inst_surface, inst_rect)
            inst_y += 30
    
    def _wrap_text(self, text, font, max_width):
        """
        Wrap text to fit within max_width
        
        Args:
            text: Text to wrap
            font: pygame.Font instance
            max_width: Maximum width in pixels
        
        Returns:
            List of text lines
        """
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_width = font.size(test_line)[0]
            
            if test_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else [text]

