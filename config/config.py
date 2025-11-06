"""
Game configuration and constants
"""

# Screen settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

# Player settings
PLAYER_SPEED = 5
PLAYER_RADIUS = 20
PLAYER_COLOR = BLUE

# Ball settings
BALL_SPEED = 8
BALL_RADIUS = 10
BALL_COLOR = WHITE
BALL_DAMAGE = 1
BALL_MAX_BOUNCES = 5  # Max bounces before returning to player
BALL_RETURN_SPEED = 10  # Speed when returning to player
BALL_RETURN_DISTANCE = 15  # Distance to player to consider "collected"

# Enemy settings
ENEMY_SPEED = 2
ENEMY_RADIUS = 15
ENEMY_COLOR = RED

