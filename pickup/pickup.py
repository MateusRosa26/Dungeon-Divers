"""
Pickup class - EXP and Coin drops
"""
import pygame
import math
from enum import Enum
from core.entities import Entity


class PickupType(Enum):
    """Types of pickups"""
    EXP = "exp"
    COIN = "coin"


class Pickup(Entity):
    """Pickup item (EXP or Coin) that can be collected by player"""
    
    def __init__(self, x, y, pickup_type, value=1):
        """
        Initialize pickup
        
        Args:
            x: X position
            y: Y position
            pickup_type: PickupType (EXP or COIN)
            value: Value of pickup (EXP amount or coin amount)
        """
        # Set size and color based on type
        if pickup_type == PickupType.EXP:
            radius = 8
            color = (100, 200, 255)  # Light blue
        else:  # COIN
            radius = 6
            color = (255, 215, 0)  # Gold
        
        super().__init__(x, y, radius, color)
        
        self.pickup_type = pickup_type
        self.value = value
        self.collected = False
        self.lifetime = 0.0  # Time since creation
        self.max_lifetime = 10.0  # Disappear after 10 seconds if not collected
        
        # Visual effects
        self.bob_offset = 0.0  # For floating animation
        self.bob_speed = 2.0  # Bob speed
    
    def update(self, dt):
        """Update pickup state"""
        if self.collected:
            return
        
        # Update lifetime
        self.lifetime += dt
        
        # Remove if expired
        if self.lifetime >= self.max_lifetime:
            self.collected = True
            return
        
        # Bobbing animation (floating effect)
        self.bob_offset += self.bob_speed * dt
        # This will be applied in draw()
    
    def draw(self, screen):
        """Draw pickup"""
        if self.collected:
            return
        
        # Apply bobbing effect
        bob_amount = math.sin(self.bob_offset) * 3
        draw_y = self.y + bob_amount
        
        # Draw pickup
        if self.pickup_type == PickupType.EXP:
            # Draw as circle (EXP orb)
            pygame.draw.circle(screen, self.color, (int(self.x), int(draw_y)), self.radius)
            # Add glow effect (lighter inner circle)
            pygame.draw.circle(screen, (150, 230, 255), (int(self.x), int(draw_y)), self.radius - 2)
        else:  # COIN
            # Draw as circle (coin)
            pygame.draw.circle(screen, self.color, (int(self.x), int(draw_y)), self.radius)
            # Add border
            pygame.draw.circle(screen, (200, 150, 0), (int(self.x), int(draw_y)), self.radius, 2)
    
    def collect(self):
        """Mark pickup as collected"""
        self.collected = True
    
    def is_collected(self):
        """Check if pickup has been collected"""
        return self.collected
    
    def is_expired(self):
        """Check if pickup has expired (lifetime exceeded)"""
        return self.lifetime >= self.max_lifetime

