"""
Base player class - extensible for multiple character types
"""
import pygame
from core.entities import HealthEntity
from config.config import PLAYER_SPEED, PLAYER_RADIUS, PLAYER_COLOR
from player.attacks.attack_system import AttackSystem


class BasePlayer(HealthEntity):
    """Base class for all player characters"""
    
    def __init__(self, x, y, config=None):
        """
        Initialize player character
        
        Args:
            x: Starting x position
            y: Starting y position
            config: Dictionary with player configuration (speed, radius, color, hp, etc.)
        """
        # Default config
        default_config = {
            "speed": PLAYER_SPEED,
            "radius": PLAYER_RADIUS,
            "color": PLAYER_COLOR,
            "max_health": 100,
            "name": "Player"
        }
        
        # Merge with provided config
        if config:
            default_config.update(config)
        
        config = default_config
        
        # Initialize with config
        super().__init__(
            x, y,
            radius=config["radius"],
            color=tuple(config["color"]) if isinstance(config["color"], list) else config["color"],
            max_health=config["max_health"]
        )
        
        # Player attributes
        self.speed = config["speed"]
        self.character_name = config.get("name", "Player")
        self.character_id = config.get("id", "player_default")
        
        # Character-specific attributes (can be extended)
        self.fire_cooldown_ms = config.get("fire_cooldown_ms", 450)  # Legacy support
        self.default_projectile_type = config.get("default_projectile_type", "orb_basic")  # Legacy support
        
        # Attack System
        attacks_config = config.get("attacks", None)
        if attacks_config is None:
            # Create default attack from legacy config
            attacks_config = [{
                "id": "primary",
                "projectile_type": self.default_projectile_type,
                "cooldown_ms": self.fire_cooldown_ms,
                "max_projectiles": config.get("max_projectiles", 1)
            }]
        
        self.attack_system = AttackSystem(attacks_config)
    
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
            
            # Don't limit here - game.py will handle field bounds
            # This prevents double-limiting and allows proper field-based movement
    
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
    
    def get_rect(self):
        """Get player bounding rectangle for collision detection"""
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )

