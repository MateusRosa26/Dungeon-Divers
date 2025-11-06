"""
Ball class - handles ball physics, movement, and rendering
"""
import math
from config.config import (
    BALL_SPEED, BALL_RADIUS, BALL_COLOR,
    BALL_MAX_BOUNCES, BALL_RETURN_SPEED, BALL_RETURN_DISTANCE
)

class Ball:
    """Ball projectile"""
    
    def __init__(self, x, y, angle):
        """
        Initialize a ball
        
        Args:
            x: Starting x position
            y: Starting y position
            angle: Shooting angle in radians (0 = right, π/2 = down)
        """
        self.x = float(x)
        self.y = float(y)
        self.radius = BALL_RADIUS
        self.speed = BALL_SPEED
        self.color = BALL_COLOR
        
        # Calculate velocity from angle
        self.vx = math.cos(angle) * self.speed
        self.vy = math.sin(angle) * self.speed
        
        # Ball state
        self.state = "active"  # "active", "returning", "collected"
        self.bounce_count = 0  # Number of wall bounces
        self.max_bounces = BALL_MAX_BOUNCES
    
    def update(self, dt, player_pos=None):
        """
        Update ball position
        
        Args:
            dt: Delta time (time since last frame in seconds)
            player_pos: Tuple (x, y) of player position (for return mode)
        """
        if self.state == "collected":
            return
        
        if self.state == "returning" and player_pos is not None:
            # Move ball toward player
            self.move_toward_player(player_pos, dt)
        elif self.state == "active":
            # Move ball based on velocity (speed is already in pixels/frame, so multiply by FPS)
            # dt is in seconds, so dt * 60 gives us frame-based movement
            self.x += self.vx * dt * 60
            self.y += self.vy * dt * 60
    
    def move_toward_player(self, player_pos, dt):
        """
        Move ball toward player position
        
        Args:
            player_pos: Tuple (x, y) of player position
            dt: Delta time
        """
        player_x, player_y = player_pos
        
        # Calculate direction to player
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        # Check if ball reached player
        if distance < BALL_RETURN_DISTANCE:
            self.state = "collected"
            return
        
        # Normalize direction and move toward player
        if distance > 0:
            dx_normalized = dx / distance
            dy_normalized = dy / distance
            
            # Move at return speed
            move_distance = BALL_RETURN_SPEED * dt * 60
            self.x += dx_normalized * move_distance
            self.y += dy_normalized * move_distance
    
    def start_return(self):
        """Start returning to player"""
        if self.state == "active":
            self.state = "returning"
            # Velocity will be calculated in move_toward_player
    
    def on_wall_bounce(self):
        """Called when ball bounces off a wall"""
        if self.state == "active":
            self.bounce_count += 1
            if self.bounce_count >= self.max_bounces:
                self.start_return()
    
    def draw(self, screen):
        """
        Draw the ball on the screen
        
        Args:
            screen: pygame.Surface to draw on
        """
        if self.state != "collected":
            import pygame
            # Change color when returning
            color = self.color if self.state == "active" else (255, 200, 0)  # Yellow when returning
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
    
    def get_position(self):
        """Get ball position as tuple"""
        return (self.x, self.y)
    
    def get_rect(self):
        """Get ball bounding rectangle for collision detection"""
        import pygame
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def is_off_screen(self, screen_width, screen_height):
        """
        Check if ball is completely off screen
        
        Args:
            screen_width: Width of the screen
            screen_height: Height of the screen
            
        Returns:
            True if ball is off screen
        """
        return (self.x < -self.radius or 
                self.x > screen_width + self.radius or
                self.y < -self.radius or 
                self.y > screen_height + self.radius)
    
    def is_collected(self):
        """Check if ball has been collected by player"""
        return self.state == "collected"

