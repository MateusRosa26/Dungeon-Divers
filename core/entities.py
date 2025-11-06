"""
Base entity classes for extensible game objects
"""
import pygame
import math
from abc import ABC, abstractmethod


class Entity(ABC):
    """Base class for all game entities"""
    
    def __init__(self, x, y, radius=10, color=(255, 255, 255)):
        """
        Initialize entity
        
        Args:
            x: X position
            y: Y position
            radius: Collision radius
            color: Base color
        """
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.color = color
    
    @abstractmethod
    def update(self, dt):
        """Update entity state"""
        pass
    
    @abstractmethod
    def draw(self, screen):
        """Draw entity on screen"""
        pass
    
    def get_position(self):
        """Get position as tuple"""
        return (self.x, self.y)
    
    def get_rect(self):
        """Get bounding rectangle for collision"""
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def distance_to(self, other):
        """Calculate distance to another entity"""
        dx = other.x - self.x
        dy = other.y - self.y
        return math.sqrt(dx * dx + dy * dy)


class HealthEntity(Entity):
    """Entity with health system"""
    
    def __init__(self, x, y, radius=10, color=(255, 255, 255), 
                 max_health=100, health=None):
        """
        Initialize health entity
        
        Args:
            health: Starting health (defaults to max_health)
        """
        super().__init__(x, y, radius, color)
        self.max_health = max_health
        self.health = health if health is not None else max_health
        self.alive = True
    
    def take_damage(self, amount):
        """
        Apply damage
        
        Returns:
            True if entity died, False otherwise
        """
        if not self.alive:
            return False
        
        self.health -= amount
        
        if self.health <= 0:
            self.health = 0
            self.alive = False
            return True
        
        return False
    
    def heal(self, amount):
        """Heal entity"""
        if self.alive:
            self.health = min(self.health + amount, self.max_health)
    
    def is_alive(self):
        """Check if entity is alive"""
        return self.alive
    
    def get_health_ratio(self):
        """Get health as ratio (0.0 to 1.0)"""
        return self.health / self.max_health if self.max_health > 0 else 0.0

