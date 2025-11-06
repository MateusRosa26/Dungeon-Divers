"""
Base enemy class - extensible for multiple enemy types
"""
import pygame
import math
from core.entities import HealthEntity


class BaseEnemy(HealthEntity):
    """Base class for all enemies"""
    
    def __init__(self, x, y, config=None):
        """
        Initialize enemy
        
        Args:
            x: Starting x position
            y: Starting y position
            config: Dictionary with enemy configuration (hp, speed, size, etc.)
        """
        # Default config
        default_config = {
            "hp": 30,
            "speed": 80,
            "size": 20,
            "color": (255, 0, 0),
            "fix_delay_ms": 600,
            "damage": 1
        }
        
        # Merge with provided config
        if config:
            default_config.update(config)
        
        config = default_config
        
        # Initialize with config
        super().__init__(
            x, y,
            radius=config["size"],
            color=config["color"],
            max_health=config["hp"]
        )
        
        self.speed = config["speed"]
        self.fix_delay_ms = config["fix_delay_ms"]
        self.damage = config["damage"]
        
        # Enemy-specific state
        self.enemy_type = config.get("id", "enemy_generic")
        self.target_y = None  # Target Y position (line final)
        
        # Slot occupation (default: 1 slot = 1x1)
        self.slots_width = config.get("slots_width", 1)  # Number of slots wide
        self.slots_height = config.get("slots_height", 1)  # Number of slots tall
        
        # Base size (for 6 slots - 95% of slot size for almost absolute occupation)
        self.base_size = None  # Will be set when enemy is created with slot size
        self.visual_size = self.radius * 2  # Current visual size (square side length)
        
        # Scale factor (1.0 = base size at 6 slots)
        self.scale_factor = 1.0
        
        # Slot assignment (for grid-based positioning to prevent overlap)
        self.assigned_slot_x = None  # Target X position based on slot
        self.snap_to_slot = True  # Whether to snap to slot position
        self.is_fixing = False  # Whether enemy is fixing to line final
        self.is_anchored = False  # Whether enemy is anchored to line final
    
    def update(self, dt, target_y=None, snap_to_slot_x=None):
        """
        Update enemy position
        
        Args:
            dt: Delta time
            target_y: Target Y position (line final Y position)
            snap_to_slot_x: X position to snap to (for grid-based positioning)
        """
        if not self.alive:
            return
        
        # Update target if provided
        if target_y is not None:
            self.target_y = target_y
        
        # Update slot assignment if provided
        if snap_to_slot_x is not None:
            self.assigned_slot_x = snap_to_slot_x
        
        # Stop movement if fixing or anchored to line final
        if self.is_fixing or self.is_anchored:
            return  # Don't move when fixing/anchored
        
        # If wave is still spawning, maintain spawn Y to keep alignment
        # This ensures all enemies in a wave stay on the same horizontal line
        if hasattr(self, 'wave_is_spawning') and self.wave_is_spawning:
            # Keep Y at spawn position until wave finishes spawning
            if hasattr(self, 'wave_spawn_y'):
                self.y = self.wave_spawn_y
            return  # Don't move vertically while wave is spawning
        
        # Move toward line final (or player if no target)
        if self.target_y is not None:
            # Move toward line final (straight down)
            dy = self.target_y - self.y
            if dy > 0:  # Only move if target is below
                move_distance = self.speed * dt
                # Don't overshoot the target
                if move_distance > dy:
                    move_distance = dy
                self.y += move_distance
        else:
            # Fallback: move down
            self.y += self.speed * dt
        
        # Snap to assigned slot X position (grid-based, prevents overlap)
        # This ensures enemies always stay aligned horizontally in their slots
        if self.snap_to_slot and self.assigned_slot_x is not None:
            # Always snap to slot position immediately to maintain alignment
            # This prevents enemies from drifting horizontally
            self.x = self.assigned_slot_x
    
    def set_size_from_slot_size(self, slot_size):
        """
        Set enemy size based on slot size (enemies are squares that fit in slots)
        
        Args:
            slot_size: Visual size of a slot (slot side length)
        """
        # Enemy occupies 85% of slot size (smaller, more visual space)
        self.visual_size = slot_size * 0.85
        self.radius = self.visual_size / 2
        
        # Store base size for reference (when we have 6 slots)
        if self.base_size is None:
            self.base_size = self.visual_size
    
    def update_size_from_scale(self, scale_factor):
        """
        Update enemy size based on scale factor (zoom out effect)
        
        Args:
            scale_factor: Scale factor (1.0 = base size at 6 slots)
        """
        self.scale_factor = scale_factor
        if self.base_size is not None:
            self.visual_size = self.base_size * scale_factor
            self.radius = self.visual_size / 2
    
    def draw(self, screen):
        """Draw enemy as square"""
        if not self.alive:
            return
        
        # Draw enemy as square (not circle)
        half_size = self.visual_size / 2
        rect = pygame.Rect(
            int(self.x - half_size),
            int(self.y - half_size),
            int(self.visual_size),
            int(self.visual_size)
        )
        pygame.draw.rect(screen, self.color, rect)
        
        # Optional: Add border for better visibility
        border_color = tuple(max(0, c - 30) for c in self.color)
        pygame.draw.rect(screen, border_color, rect, 2)
        
        # Draw health bar
        self._draw_health_bar(screen)
    
    def _draw_health_bar(self, screen):
        """Draw health bar above enemy"""
        bar_width = self.visual_size
        bar_height = max(3, int(4 * self.scale_factor))
        bar_x = self.x - bar_width / 2
        bar_y = self.y - self.visual_size / 2 - bar_height - 3
        
        # Background
        pygame.draw.rect(screen, (100, 0, 0), 
                        (int(bar_x), int(bar_y), int(bar_width), bar_height))
        
        # Health
        health_width = int(bar_width * self.get_health_ratio())
        if health_width > 0:
            pygame.draw.rect(screen, (0, 200, 0), 
                            (int(bar_x), int(bar_y), health_width, bar_height))
    
    def get_enemy_type(self):
        """Get enemy type identifier"""
        return self.enemy_type

