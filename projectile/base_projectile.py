"""
Base projectile class - extensible for multiple projectile types
"""
import math
import pygame
from core.entities import Entity


class BaseProjectile(Entity):
    """Base class for all projectiles (orbs, bullets, etc.)"""
    
    def __init__(self, x, y, angle, config=None):
        """
        Initialize projectile
        
        Args:
            x: Starting x position
            y: Starting y position
            angle: Shooting angle in radians
            config: Dictionary with projectile configuration
        """
        # Default config
        default_config = {
            "id": "orb_basic",
            "dano": 8,
            "vel": 620,
            "radius": 8,
            "restitution": 0.9,
            "bounce_max": 8,
            "knockback_px": 60,
            "color": (255, 255, 255),
            "return_speed": 10,
            "return_distance": 30  # Base return distance
        }
        
        # Merge with provided config
        if config:
            default_config.update(config)
        
        config = default_config
        
        # Convert color to tuple if it's a list
        color = config["color"]
        if isinstance(color, list):
            color = tuple(color)
        
        # Initialize entity
        super().__init__(x, y, config["radius"], color)
        
        # Projectile attributes
        self.projectile_type = config["id"]
        self.damage = config["dano"]
        self.speed = config["vel"]
        self.restitution = config["restitution"]
        self.max_bounces = config["bounce_max"]
        self.knockback_px = config["knockback_px"]
        self.return_speed = config["return_speed"]
        self.return_distance = config["return_distance"]
        
        # Calculate velocity from angle
        self.vx = math.cos(angle) * self.speed
        self.vy = math.sin(angle) * self.speed
        
        # State
        self.state = "active"  # "active", "returning", "collected"
        self.bounce_count = 0
        self.lifetime = 0.0  # Time since creation (in seconds)
        self.min_distance_from_player = float('inf')  # Track minimum distance from player
        
        # Track enemies already hit (prevent multiple hits on same enemy)
        self.hit_enemies = set()  # Set of enemy IDs/objects already hit
        self.last_hit_time = 0.0  # Time of last enemy hit (for cooldown)
        self.hit_cooldown = 0.1  # Cooldown between enemy hits (seconds)
    
    def update(self, dt, player_pos=None):
        """
        Update projectile position
        
        Args:
            dt: Delta time
            player_pos: Tuple (x, y) for return mode
        """
        if self.state == "collected":
            return
        
        # Update lifetime
        self.lifetime += dt
        
        if self.state == "returning" and player_pos is not None:
            self._move_toward_player(player_pos, dt)
        elif self.state == "active":
            # Move based on velocity (speed is in px/s, dt is in seconds)
            # Velocity (vx, vy) is already in px/s, so multiply by dt to get movement
            self.x += self.vx * dt
            self.y += self.vy * dt
    
    def _move_toward_player(self, player_pos, dt):
        """Move toward player position"""
        player_x, player_y = player_pos
        
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < self.return_distance:
            self.state = "collected"
            return
        
        if distance > 0:
            dx_normalized = dx / distance
            dy_normalized = dy / distance
            
            move_distance = self.return_speed * dt * 60
            self.x += dx_normalized * move_distance
            self.y += dy_normalized * move_distance
    
    def on_wall_bounce(self):
        """Called when projectile bounces off wall"""
        if self.state == "active":
            self.bounce_count += 1
            # Normalize velocity to maintain constant speed (no deceleration)
            # Calculate current speed magnitude
            current_speed = math.sqrt(self.vx * self.vx + self.vy * self.vy)
            if current_speed > 0:
                # Normalize to original speed to maintain constant velocity
                speed_ratio = self.speed / current_speed
                self.vx *= speed_ratio
                self.vy *= speed_ratio
            
            # DON'T return based on max bounces - only return when:
            # 1. Passes close to player, OR
            # 2. Hits line final (handled in game.py)
    
    def start_return(self):
        """Start returning to player"""
        if self.state == "active":
            self.state = "returning"
    
    def draw(self, screen):
        """Draw projectile"""
        if self.state == "collected":
            return
        
        # Change color when returning
        color = self.color if self.state == "active" else (255, 200, 0)
        
        # Ensure position is valid
        try:
            x = int(self.x)
            y = int(self.y)
            radius = int(self.radius)
            if radius > 0:
                pygame.draw.circle(screen, color, (x, y), radius)
        except (ValueError, TypeError):
            # Skip drawing if position is invalid
            pass
    
    def is_collected(self):
        """Check if collected"""
        return self.state == "collected"
    
    def get_projectile_type(self):
        """Get projectile type identifier"""
        return self.projectile_type

