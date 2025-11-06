"""
Player class - handles player movement and rendering
"""
import pygame
from config.config import (
    PLAYER_SPEED, 
    PLAYER_RADIUS, 
    PLAYER_COLOR,
    SCREEN_WIDTH,
    SCREEN_HEIGHT
)

class Player:
    """Player character"""
    
    def __init__(self, x=None, y=None):
        """
        Initialize the player
        
        Args:
            x: Starting x position (default: center of screen)
            y: Starting y position (default: center of screen)
        """
        # Set starting position (center of screen if not specified)
        if x is None:
            x = SCREEN_WIDTH // 2
        if y is None:
            y = SCREEN_HEIGHT // 2
        
        self.x = float(x)
        self.y = float(y)
        self.radius = PLAYER_RADIUS
        self.speed = PLAYER_SPEED
        self.color = PLAYER_COLOR
        
        # Health system
        self.max_health = 100
        self.health = self.max_health
    
    def handle_input(self, keys):
        """
        Handle keyboard input for movement
        
        Args:
            keys: pygame.key.get_pressed() result
        """
        # Calculate movement direction
        dx = 0
        dy = 0
        
        # Check for movement keys
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1
        
        # Normalize diagonal movement (so diagonal isn't faster)
        if dx != 0 and dy != 0:
            dx *= 0.707  # 1/sqrt(2) for diagonal
            dy *= 0.707
        
        # Apply movement
        if dx != 0 or dy != 0:
            self.x += dx * self.speed
            self.y += dy * self.speed
            
            # Keep player within boundaries (will be updated by game to respect field bounds)
            # For now, keep within screen
            self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
            self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))
    
    def update(self, dt):
        """
        Update player state
        
        Args:
            dt: Delta time (time since last frame in seconds)
        """
        # Get keyboard input
        keys = pygame.key.get_pressed()
        self.handle_input(keys)
    
    def draw(self, screen):
        """
        Draw the player on the screen
        
        Args:
            screen: pygame.Surface to draw on
        """
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
    
    def get_position(self):
        """Get player position as tuple"""
        return (self.x, self.y)
    
    def get_rect(self):
        """Get player bounding rectangle for collision detection"""
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )

