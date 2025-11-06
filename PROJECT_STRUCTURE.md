# Project Structure

This document describes the organization of the game project.

## Folder Organization

```
2dGame/
├── main.py                 # Entry point - run this to start the game
├── requirements.txt        # Python dependencies
├── README.md              # Project overview
│
├── Docs/                  # Documentation
│   ├── DEVELOPMENT_PLAN.md
│   ├── ENGINE_COMPARISON.md
│   ├── GAME_DESIGN_DOCUMENT.md
│   └── TECHNICAL_REQUIREMENTS.md
│
├── config/                # Game configuration
│   ├── __init__.py
│   └── config.py          # Constants, settings, colors
│
├── core/                  # Core game systems
│   ├── __init__.py
│   ├── game.py            # Main Game class and game loop (orchestration)
│   ├── input.py            # Input handling system
│   ├── renderer.py         # Rendering system (HUD, menus, overlays)
│   ├── progression.py     # EXP, level up, and pickup system
│   ├── projectile_handler.py # Projectile collision and physics
│   ├── config_manager.py   # Configuration management (JSON)
│   ├── states.py          # Game state management
│   └── entities.py        # Base entity classes
│
├── player/                # Player system
│   ├── __init__.py
│   └── player.py          # Player class (to be created)
│
├── projectile/            # Projectile system (extensible)
│   ├── __init__.py
│   ├── base_projectile.py # Base projectile class
│   ├── projectile_factory.py # Factory for creating projectiles
│   └── ball.py            # Legacy compatibility (Ball class)
│
├── enemy/                 # Enemy system (extensible)
│   ├── __init__.py
│   ├── base_enemy.py      # Base enemy class
│   ├── enemy_factory.py   # Factory for creating enemies
│   └── enemy.py           # Legacy compatibility (Enemy class)
│
├── collision/             # Collision detection
│   ├── __init__.py
│   └── collision.py       # Collision detection functions
│
├── pickup/                # Pickup system
│   ├── __init__.py
│   └── pickup.py          # EXP and Coin pickup classes
│
├── line_final/            # Line final system
│   ├── __init__.py
│   └── line_final.py      # Slot system and line final mechanics
│
├── room/                  # Room/level generation
│   ├── __init__.py
│   └── room.py            # Room generation (to be created)
│
├── upgrade/               # Upgrade system
│   ├── __init__.py
│   └── upgrade.py         # Upgrade menu and system (to be created)
│
├── ui/                    # UI elements
│   ├── __init__.py
│   └── ui.py              # UI rendering functions (to be created)
│
└── assets/                # Game assets
    ├── README.md
    ├── sprites/           # Image files (to be added)
    ├── sounds/            # Sound effects (to be added)
    └── music/             # Background music (to be added)
```

## Module Responsibilities

### `core/`
- **game.py**: Main game loop and orchestration (coordinates all systems)
- **input.py**: Input handling (keyboard, mouse, auto-attack)
- **renderer.py**: Rendering system (game field, HUD, menus, overlays)
- **progression.py**: EXP, level up, and pickup management
- **projectile_handler.py**: Projectile collision, ricochet, and return logic
- **config_manager.py**: Configuration management (loads JSON configs)
- **states.py**: Game state enum (MENU, RUNNING, PAUSED, GAME_OVER)
- **entities.py**: Base entity classes (Entity, HealthEntity)

### `config/`
- **config.py**: All game constants, settings, colors
- Centralized configuration for easy tweaking

### `player/`
- Player movement, health, aiming
- Player-related logic

### `projectile/`
- **base_projectile.py**: Base class for all projectiles
- **projectile_factory.py**: Factory pattern for creating projectiles from configs
- **ball.py**: Legacy compatibility (Ball class)
- Projectile physics, movement, ricochet
- Projectile state management (active, returning, etc.)

### `enemy/`
- **base_enemy.py**: Base class for all enemies
- **enemy_factory.py**: Factory pattern for creating enemies from configs
- **enemy.py**: Legacy compatibility (Enemy class)
- Enemy spawning, AI, movement
- Enemy types and behaviors

### `collision/`
- Collision detection functions (circle-circle, etc.)
- Physics calculations (ricochet, etc.)

### `pickup/`
- EXP and Coin pickup classes
- Pickup collection and management

### `line_final/`
- Slot system (grid-based enemy positioning)
- Line final mechanics (DoT, anchoring)
- Dynamic slot progression (zoom out effect)

### `room/`
- Room/level generation
- Procedural generation algorithms

### `upgrade/`
- Upgrade menu system
- Upgrade definitions and application

### `ui/`
- **Planned**: UI elements (currently in `core/renderer.py`)
- Health bars, score display (rendered by `core/renderer.py`)
- Menu rendering (rendered by `core/renderer.py`)

### `assets/`
- Sprites, sounds, music
- Game media files

## Benefits of This Structure

1. **Organization**: Each feature has its own folder
2. **Maintainability**: Easy to find and modify specific systems
3. **Debugging**: Clear separation makes issues easier to locate
4. **Scalability**: Easy to add new features in new folders
5. **Collaboration**: Multiple developers can work on different modules

## Adding New Features

When adding a new feature:
1. Create a new folder (e.g., `particles/`)
2. Add `__init__.py` to make it a Python package
3. Create the main module file (e.g., `particles.py`)
4. Import and use in `core/game.py`

