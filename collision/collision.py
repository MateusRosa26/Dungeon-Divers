"""
Collision detection and physics calculations
"""
from config.config import SCREEN_WIDTH, SCREEN_HEIGHT

def check_wall_collision(ball, screen_width=SCREEN_WIDTH, screen_height=SCREEN_HEIGHT):
    """
    Check if ball collides with screen boundaries and reflect velocity
    
    Args:
        ball: Ball object with x, y, vx, vy, radius
        screen_width: Width of the screen
        screen_height: Height of the screen
        
    Returns:
        True if collision occurred, False otherwise
    """
    collision_occurred = False
    
    # Only check collisions if ball is active (not returning)
    if ball.state != "active":
        return False
    
    # Check left wall collision
    if ball.x - ball.radius <= 0:
        ball.x = ball.radius  # Prevent ball from going through wall
        ball.vx = -ball.vx  # Reverse horizontal velocity
        ball.on_wall_bounce()  # Notify ball of bounce
        collision_occurred = True
    
    # Check right wall collision
    elif ball.x + ball.radius >= screen_width:
        ball.x = screen_width - ball.radius  # Prevent ball from going through wall
        ball.vx = -ball.vx  # Reverse horizontal velocity
        ball.on_wall_bounce()  # Notify ball of bounce
        collision_occurred = True
    
    # Check top wall collision
    if ball.y - ball.radius <= 0:
        ball.y = ball.radius  # Prevent ball from going through wall
        ball.vy = -ball.vy  # Reverse vertical velocity
        ball.on_wall_bounce()  # Notify ball of bounce
        collision_occurred = True
    
    # Check bottom wall collision
    elif ball.y + ball.radius >= screen_height:
        ball.y = screen_height - ball.radius  # Prevent ball from going through wall
        ball.vy = -ball.vy  # Reverse vertical velocity
        ball.on_wall_bounce()  # Notify ball of bounce
        collision_occurred = True
    
    return collision_occurred

def circle_circle_collision(x1, y1, r1, x2, y2, r2):
    """
    Check if two circles collide
    
    Args:
        x1, y1, r1: Position and radius of first circle
        x2, y2, r2: Position and radius of second circle
        
    Returns:
        True if circles collide, False otherwise
    """
    import math
    dx = x2 - x1
    dy = y2 - y1
    distance = math.sqrt(dx * dx + dy * dy)
    return distance < (r1 + r2)

def get_circle_circle_collision_normal(x1, y1, x2, y2):
    """
    Get collision normal vector between two circles
    
    Args:
        x1, y1: Position of first circle
        x2, y2: Position of second circle
        
    Returns:
        Tuple (nx, ny) representing normalized collision normal
    """
    import math
    dx = x2 - x1
    dy = y2 - y1
    distance = math.sqrt(dx * dx + dy * dy)
    
    if distance == 0:
        return (1, 0)  # Default normal if circles are at same position
    
    return (dx / distance, dy / distance)

