"""
Enemy class - handles enemy AI, movement, and rendering
"""
import pygame
import math
from config.config import ENEMY_SPEED, ENEMY_RADIUS, ENEMY_COLOR

class Enemy:
    """Enemy that moves toward player"""
    
    def __init__(self, x, y):
        """
        Initialize an enemy
        
        Args:
            x: Starting x position
            y: Starting y position
        """
        self.x = float(x)
        self.y = float(y)
        self.radius = ENEMY_RADIUS
        self.speed = ENEMY_SPEED
        self.color = ENEMY_COLOR
        
        # Enemy stats
        self.max_health = 3
        self.health = self.max_health
        self.damage = 1  # Damage to player on contact
        
        # State
        self.alive = True
    
    def update(self, dt, player_pos):
        """
        Update enemy position - move toward player
        
        Args:
            dt: Delta time (time since last frame in seconds)
            player_pos: Tuple (x, y) of player position
        """
        if not self.alive:
            return
        
        player_x, player_y = player_pos
        
        # Calculate direction to player
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        # Normalize direction and move toward player
        if distance > 0:
            dx_normalized = dx / distance
            dy_normalized = dy / distance
            
            # Move at enemy speed
            move_distance = self.speed * dt * 60
            self.x += dx_normalized * move_distance
            self.y += dy_normalized * move_distance
    
    def take_damage(self, amount):
        """
        Apply damage to enemy
        
        Args:
            amount: Damage amount
            
        Returns:
            True if enemy died, False otherwise
        """
        if not self.alive:
            return False
        
        self.health -= amount
        
        if self.health <= 0:
            self.alive = False
            return True  # Enemy died
        
        return False  # Enemy still alive
    
    def draw(self, screen):
        """
        Draw the enemy on the screen
        
        Args:
            screen: pygame.Surface to draw on
        """
        if not self.alive:
            return
        
        # Draw enemy circle
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        
        # Draw health bar above enemy
        bar_width = self.radius * 2
        bar_height = 4
        bar_x = self.x - bar_width / 2
        bar_y = self.y - self.radius - 10
        
        # Background (red)
        pygame.draw.rect(screen, (100, 0, 0), 
                        (int(bar_x), int(bar_y), bar_width, bar_height))
        
        # Health (green)
        health_ratio = self.health / self.max_health
        health_width = int(bar_width * health_ratio)
        if health_width > 0:
            pygame.draw.rect(screen, (0, 200, 0), 
                            (int(bar_x), int(bar_y), health_width, bar_height))
    
    def get_position(self):
        """Get enemy position as tuple"""
        return (self.x, self.y)
    
    def get_rect(self):
        """Get enemy bounding rectangle for collision detection"""
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def is_alive(self):
        """Check if enemy is alive"""
        return self.alive
    
    def check_collision_with_player(self, player_pos, player_radius):
        """
        Check if enemy collides with player
        
        Args:
            player_pos: Tuple (x, y) of player position
            player_radius: Player radius
            
        Returns:
            True if colliding with player
        """
        import math
        player_x, player_y = player_pos
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance < (self.radius + player_radius)

