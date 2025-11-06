# Ball Ricochet Roguelike Game

A 2D roguelike game inspired by BALL x PIT, where you shoot ricocheting balls to defeat enemies. Built with Python and Pygame.

## Game Concept

- Shoot balls that ricochet off walls to hit enemies
- Balls return to you after hitting enemies or walls
- Defeat waves of enemies
- Collect resources and upgrade your abilities
- Procedurally generated rooms for replayability

## Documentation

- **GAME_DESIGN_DOCUMENT.md**: Complete game design and mechanics
- **DEVELOPMENT_PLAN.md**: Step-by-step implementation plan
- **TECHNICAL_REQUIREMENTS.md**: Technical architecture and requirements

## Status

🚧 **In Development** - Currently in Phase 1: Foundation Setup

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Game

```bash
python main.py
```

## Controls

- **W/A/S/D** or **Arrow Keys**: Move player
- **Mouse**: Aim direction
- **Left Click**: Shoot ball
- **ESC**: Pause menu

## Development Phases

### Phase 1: Foundation ✅ (In Progress)
- [x] Project setup
- [ ] Basic player movement
- [ ] Simple ball system

### Phase 2: Core Physics
- [ ] Wall collision and ricochet
- [ ] Ball shooting mechanics
- [ ] Ball return system

### Phase 3: Enemy System
- [ ] Enemy spawning
- [ ] Enemy movement
- [ ] Combat system

### Phase 4: Game Flow
- [ ] Wave system
- [ ] Win/lose conditions
- [ ] Basic UI

### Phase 5: Progression
- [ ] Resource collection
- [ ] Upgrade system
- [ ] Multiple balls

### Phase 6: Polish
- [ ] Visual improvements
- [ ] Sound effects
- [ ] Particle effects

## Project Structure

```
2dGame/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── Docs/                   # Documentation
├── config/                 # Configuration
├── core/                   # Core game systems
├── player/                 # Player system
├── ball/                   # Ball physics
├── enemy/                  # Enemy system
├── collision/              # Collision detection
├── room/                   # Room generation
├── upgrade/                # Upgrade system
├── ui/                     # UI rendering
└── assets/                 # Game assets
```

See `PROJECT_STRUCTURE.md` for detailed structure documentation.

## License

This project is for personal use and Steam distribution.

## Notes

This is a work-in-progress game. Features will be added incrementally following the development plan.

