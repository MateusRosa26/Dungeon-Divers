"""
Slot - Represents a single slot in the line final grid
Extracted from LineFinal to improve modularity
"""
import pygame
from enum import Enum


class SlotState(Enum):
    """Slot states"""
    EMPTY = "empty"
    OCCUPIED = "occupied"  # Slot occupied by enemy (partially or fully)
    FIXING = "fixing"  # Enemy is fixing to slots (will self-destruct when complete)


class Slot:
    """Represents a single slot - a SQUARE in the grid"""
    
    def __init__(self, x, y, size, slot_id):
        """
        Initialize a slot (square)
        
        Args:
            x, y: Center position of slot
            size: Visual size of square slot (changes with zoom)
            slot_id: Unique identifier for this slot
        """
        self.x = x  # Center X
        self.y = y  # Center Y
        self.size = size  # Visual square size (changes with zoom)
        self.slot_id = slot_id
        self.state = SlotState.EMPTY
        self.enemies = []  # Enemies occupying this slot (can be multiple if enemy spans slots)
        self.fix_timer = 0.0  # Timer for fixing state
        self.fix_delay_ms = 900  # Time to fix in milliseconds
    
    def get_center(self):
        """Get center position of slot"""
        return (self.x, self.y)
    
    def get_rect(self):
        """Get rectangle bounds of slot (from center)"""
        half_size = self.size / 2
        return pygame.Rect(
            self.x - half_size,
            self.y - half_size,
            self.size,
            self.size
        )
    
    def is_point_inside(self, x, y):
        """Check if point is inside slot area"""
        half_size = self.size / 2
        return (self.x - half_size <= x <= self.x + half_size and
                self.y - half_size <= y <= self.y + half_size)
    
    def add_enemy(self, enemy):
        """Add enemy to this slot"""
        if enemy not in self.enemies:
            self.enemies.append(enemy)
            if self.state == SlotState.EMPTY:
                self.state = SlotState.OCCUPIED
    
    def remove_enemy(self, enemy):
        """Remove enemy from this slot"""
        if enemy in self.enemies:
            self.enemies.remove(enemy)
            if len(self.enemies) == 0:
                self.state = SlotState.EMPTY
    
    def start_fixing(self, enemy, fix_delay_ms=None):
        """Start fixing an enemy to this slot"""
        if self.state == SlotState.EMPTY:
            self.state = SlotState.FIXING
            self.add_enemy(enemy)
            self.fix_timer = 0.0
            if fix_delay_ms is not None:
                self.fix_delay_ms = fix_delay_ms
            return True
        return False
    
    def update(self, dt):
        """
        Update slot state
        
        Returns:
            List of enemies that self-destructed (completed fixing and should be destroyed)
            Each enemy in list has damage amount that should be applied to player
        """
        self_destructed_enemies = []
        
        if self.state == SlotState.FIXING:
            self.fix_timer += dt * 1000  # Convert to milliseconds
            
            # Check if enemy is still alive
            alive_enemies = [e for e in self.enemies if e.is_alive()]
            if len(alive_enemies) == 0:
                self.clear()
                return self_destructed_enemies
            
            # Check if fix timer completed
            if self.fix_timer >= self.fix_delay_ms:
                # Enemy self-destructs (deals damage to player)
                for enemy in alive_enemies:
                    damage = getattr(enemy, 'damage', 1)
                    self_destructed_enemies.append((enemy, damage))
                    # Mark enemy as dead (will be removed from game)
                    enemy.alive = False
                
                # Clear slot
                self.clear()
        
        return self_destructed_enemies
    
    def dislodge(self):
        """
        Dislodge enemies from slot (when hit by projectile while fixing)
        Returns list of enemies that were dislodged
        """
        if self.state == SlotState.FIXING and len(self.enemies) > 0:
            enemies = self.enemies.copy()
            self.clear()
            return enemies
        return []
    
    def clear(self):
        """Clear slot (remove all enemies and reset state)"""
        self.enemies.clear()
        self.state = SlotState.EMPTY
        self.fix_timer = 0.0
    
    def is_empty(self):
        """Check if slot is empty"""
        return self.state == SlotState.EMPTY
    
    def is_fixing(self):
        """Check if slot is in fixing state"""
        return self.state == SlotState.FIXING

