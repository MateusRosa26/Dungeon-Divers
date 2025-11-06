# Technical Requirements Document

## Technology Stack

### Core Framework
- **Language**: Python 3.8+
- **Game Engine**: Pygame 2.5.2
- **Math Library**: NumPy (for vector calculations, optional)
- **Platform Target**: Windows (Steam), later expandable to other platforms

---

## System Architecture

### Core Components

#### 1. Game Engine (game.py)
**Responsibilities:**
- Main game loop (update, render, input handling)
- State management (menu, playing, paused, game over)
- Frame rate control (60 FPS target)
- Window management
- Event handling

**Key Classes:**
- `Game` class: Main game controller
- Methods: `run()`, `update()`, `render()`, `handle_events()`

---

#### 2. Player System (player.py)
**Responsibilities:**
- Player position and movement
- Player health management
- Aim direction calculation
- Ball collection (when balls return)

**Key Classes:**
- `Player` class
- Attributes:
  - `x, y`: Position (float for smooth movement)
  - `speed`: Movement speed (pixels per frame)
  - `health`: Current health
  - `max_health`: Maximum health
  - `radius`: Collision radius
- Methods:
  - `update(dt)`: Update position based on input
  - `move(direction)`: Move in given direction
  - `take_damage(amount)`: Reduce health
  - `draw(screen)`: Render player sprite

---

#### 3. Ball System (ball.py)
**Responsibilities:**
- Ball physics and movement
- Collision detection with walls
- Return to player logic
- Ball state management (active, returning, collected)

**Key Classes:**
- `Ball` class
- Attributes:
  - `x, y`: Position (float)
  - `vx, vy`: Velocity components (float)
  - `speed`: Base speed (pixels per frame)
  - `radius`: Ball radius
  - `damage`: Damage dealt to enemies
  - `state`: "active", "returning", "collected"
  - `bounce_count`: Number of wall bounces
  - `max_bounces`: Max bounces before return
  - `return_speed`: Speed when returning to player
- Methods:
  - `update(dt)`: Update position
  - `check_wall_collision(bounds)`: Detect and handle wall hits
  - `return_to_player(player_pos)`: Move toward player
  - `draw(screen)`: Render ball

**Physics Calculations:**
- Ricochet: `vx = -vx` (horizontal) or `vy = -vy` (vertical)
- Position: `x += vx * dt`, `y += vy * dt`
- Normalize velocity: `speed = sqrt(vx² + vy²)`

---

#### 4. Enemy System (enemy.py)
**Responsibilities:**
- Enemy spawning and management
- Enemy movement AI (toward player)
- Health and damage handling
- Resource drop on death

**Key Classes:**
- `Enemy` class
- Attributes:
  - `x, y`: Position (float)
  - `vx, vy`: Velocity components
  - `speed`: Movement speed
  - `health`: Current health
  - `max_health`: Maximum health
  - `damage`: Contact damage to player
  - `radius`: Collision radius
  - `enemy_type`: Type identifier
  - `value`: Resource value on death
- Methods:
  - `update(dt, player_pos)`: Move toward player
  - `take_damage(amount)`: Reduce health
  - `is_dead()`: Check if health <= 0
  - `draw(screen)`: Render enemy and health bar

**Enemy Types:**
- Basic: Low health, slow speed
- Fast: Low health, high speed
- Tank: High health, slow speed
- Swarm: Very low health, very fast

---

#### 5. Collision System (collision.py)
**Responsibilities:**
- Ball-wall collision detection
- Ball-enemy collision detection
- Enemy-player collision detection
- Helper functions for collision math

**Key Functions:**
- `circle_rect_collision(circle, rect)`: Ball-wall collision
- `circle_circle_collision(circle1, circle2)`: Ball-enemy collision
- `point_circle_collision(point, circle)`: Point in circle
- `reflect_velocity(velocity, normal)`: Calculate ricochet

**Collision Detection Algorithms:**
- Circle-Rectangle: Check if circle overlaps rectangle
- Circle-Circle: Distance between centers < sum of radii

---

#### 6. Room/Level System (room.py)
**Responsibilities:**
- Room boundary definition
- Wall placement (for ricochet)
- Spawn point management
- Procedural generation (future)

**Key Classes:**
- `Room` class
- Attributes:
  - `bounds`: Playable area (rect)
  - `walls`: List of wall rectangles
  - `spawn_points`: List of spawn locations
- Methods:
  - `generate_walls()`: Create wall obstacles
  - `get_spawn_point()`: Get random spawn location
  - `is_in_bounds(pos)`: Check if position is valid

---

#### 7. Upgrade System (upgrade.py)
**Responsibilities:**
- Upgrade definitions
- Upgrade menu display
- Upgrade application
- Resource management

**Key Classes:**
- `Upgrade` class
- Attributes:
  - `name`: Upgrade name
  - `description`: What it does
  - `cost`: Resource cost
  - `effect`: Effect function
- `UpgradeMenu` class
- Methods:
  - `show()`: Display upgrade menu
  - `select(index)`: Choose upgrade
  - `apply(upgrade)`: Apply upgrade effect

**Upgrade Types:**
- Damage Up: Increase ball damage
- Speed Up: Increase ball speed
- Multi-Ball: Allow more active balls
- Size Up: Increase ball radius
- Health Up: Increase player max health
- Speed Up (Player): Increase movement speed

---

#### 8. UI System (ui.py)
**Responsibilities:**
- Health bar rendering
- Score/resource display
- Upgrade menu UI
- Game over screen
- Pause menu

**Key Functions:**
- `draw_health_bar(screen, x, y, current, max, width, height)`
- `draw_text(screen, text, x, y, size, color)`
- `draw_button(screen, x, y, width, height, text, callback)`

---

#### 9. Configuration (config.py)
**Responsibilities:**
- Game constants
- Default values
- Configuration settings

**Key Constants:**
- `SCREEN_WIDTH`, `SCREEN_HEIGHT`: Window size
- `FPS`: Target frames per second
- `PLAYER_SPEED`: Default player speed
- `BALL_SPEED`: Default ball speed
- `BALL_DAMAGE`: Default ball damage
- `ENEMY_SPAWN_RATE`: Enemy spawn frequency

---

## Data Structures

### Game State
```python
{
    "player": Player object,
    "balls": [Ball objects],
    "enemies": [Enemy objects],
    "resources": int,
    "wave": int,
    "state": "playing" | "paused" | "game_over" | "upgrade_menu"
}
```

### Upgrade Data
```python
{
    "name": str,
    "description": str,
    "cost": int,
    "stat_name": str,  # e.g., "ball_damage"
    "modifier": float  # e.g., 1.5 for 50% increase
}
```

---

## Performance Requirements

### Target Specifications
- **Frame Rate**: 60 FPS minimum
- **Resolution**: 1920x1080 (scalable)
- **Max Objects**: 100+ enemies, 10+ balls simultaneously
- **Memory**: < 500MB RAM usage
- **CPU**: Single-threaded, efficient collision detection

### Optimization Strategies
- Object pooling for balls and enemies
- Spatial partitioning for collision (if needed)
- Efficient collision detection (early exits)
- Limit active particles/effects

---

## Input Handling

### Keyboard Input
- **W/A/S/D**: Player movement
- **Arrow Keys**: Alternative movement
- **Space**: Shoot (or mouse click)
- **ESC**: Pause menu
- **Enter**: Confirm selection

### Mouse Input
- **Position**: Aim direction
- **Left Click**: Shoot ball
- **Right Click**: (Future: Special ability)

---

## Rendering Pipeline

### Draw Order (Z-order)
1. Background
2. Walls/Boundaries
3. Enemies (with health bars)
4. Balls
5. Player
6. Particles/Effects
7. UI Overlay

### Coordinate System
- Origin (0, 0) at top-left
- X increases right, Y increases down
- Screen boundaries: 0 to SCREEN_WIDTH/HEIGHT

---

## File Structure Details

```
2dGame/
├── main.py                    # Entry point, initialize and run game
├── game.py                    # Main Game class and loop
├── player.py                  # Player class
├── ball.py                    # Ball class and physics
├── enemy.py                   # Enemy classes
├── collision.py               # Collision detection functions
├── room.py                    # Room/level generation
├── upgrade.py                 # Upgrade system
├── ui.py                      # UI rendering functions
├── config.py                  # Game configuration constants
├── assets/                    # Game assets
│   ├── sprites/
│   │   ├── player.png
│   │   ├── ball.png
│   │   ├── enemy_basic.png
│   │   └── ...
│   ├── sounds/
│   │   ├── shoot.wav
│   │   ├── hit.wav
│   │   ├── death.wav
│   │   └── ...
│   └── music/
│       └── background.ogg
├── requirements.txt           # Python dependencies
├── README.md                  # Setup and run instructions
├── GAME_DESIGN_DOCUMENT.md    # Game design details
├── DEVELOPMENT_PLAN.md        # Step-by-step plan
└── TECHNICAL_REQUIREMENTS.md  # This file
```

---

## Dependencies

### Required Packages
```
pygame==2.5.2
numpy==1.24.3  # Optional, for vector math
```

### Installation
```bash
pip install -r requirements.txt
```

---

## Development Tools

### Testing
- Manual testing after each phase
- Print statements for debugging
- Visual debug mode (show collision boxes)

### Version Control
- Git for version control
- Commit after each working step

---

## Future Considerations

### Scalability
- Easy to add new enemy types
- Easy to add new ball types
- Modular upgrade system
- Extensible room generation

### Platform Expansion
- Mobile: Touch controls, different UI
- Mac/Linux: Cross-platform compatibility
- Steam: Steamworks integration

### Advanced Features
- Save/Load system (JSON)
- Settings menu (volume, graphics)
- Achievements system
- Leaderboards

