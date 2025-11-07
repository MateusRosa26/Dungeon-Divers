"""
Main game class and game loop - Refactored with modular architecture
"""
import pygame
import sys
import math
from config.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK
from core.states import GameState
from core.config_manager import ConfigManager
from core.input import InputHandler
from core.renderer import Renderer
from core.progression import ProgressionSystem
from core.projectile_handler import ProjectileHandler
from core.wave_manager import WaveManager
from core.managers.entity_manager import EntityManager
from player.base_player import BasePlayer
from player.player_factory import PlayerFactory
from projectile.projectile_factory import ProjectileFactory
from enemy.enemy_factory import EnemyFactory
from line_final.line_final import LineFinal


class Game:
    """Main game controller - Modular and extensible"""
    
    def __init__(self):
        """Initialize the game"""
        pygame.init()
        
        # Create window
        self.fullscreen = False
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Deep Ricochet: Dungeons (MVP-0) - Press F11 for Fullscreen")
        
        # Clock for FPS control
        self.clock = pygame.time.Clock()
        
        # Game state management
        self.state = GameState.MENU
        self.running = True
        
        # Configuration manager
        self.config_manager = ConfigManager()
        
        # Factories
        self.projectile_factory = ProjectileFactory()
        self.enemy_factory = EnemyFactory()
        self.player_factory = PlayerFactory()
        
        # Character selection
        self.selected_character_id = None
        self.available_characters = self.player_factory.get_available_characters()
        if not self.available_characters:
            # Register default characters if none loaded
            self.player_factory.register_config("warrior", {
                "id": "warrior",
                "name": "Warrior",
                "speed": 5,
                "radius": 20,
                "color": [0, 100, 255],
                "max_health": 150,
                "fire_cooldown_ms": 450,
                "default_projectile_type": "orb_basic"
            })
            self.player_factory.register_config("mage", {
                "id": "mage",
                "name": "Mage",
                "speed": 7,
                "radius": 18,
                "color": [255, 100, 255],
                "max_health": 80,
                "fire_cooldown_ms": 350,
                "default_projectile_type": "orb_basic"
            })
            self.available_characters = self.player_factory.get_available_characters()
        
        # Register default projectile if no config loaded
        if "orb_basic" not in self.projectile_factory.configs:
            self.projectile_factory.register_config("orb_basic", {
                "id": "orb_basic",
                "dano": 8,
                "vel": 620,
                "radius": 8,
                "restitution": 0.9,
                "bounce_max": 8,
                "knockback_px": 60
            })
        
        # Register default enemy if no config loaded
        if "enemy_generic" not in self.enemy_factory.configs:
            self.enemy_factory.register_config("enemy_generic", {
                "id": "enemy_generic",
                "hp": 30,
                "speed": 80,
                "size": 20,
                "fix_delay_ms": 600,
                "damage": 1
            })
        
        # Line Final System (defines playable field size - REDUCED area)
        arena_config = self.config_manager.get_arena("default_01")
        if arena_config and "line_final" in arena_config:
            line_config = arena_config["line_final"].copy()
            line_config["screen_width"] = SCREEN_WIDTH
            line_config["screen_height"] = SCREEN_HEIGHT
            # Use increased field size for better game pace
            if "field_width" not in line_config:
                line_config["field_width"] = 500  # Increased width
            if "field_height" not in line_config:
                line_config["field_height"] = 900  # Increased height for longer enemy travel time
            self.line_final = LineFinal(line_config)
        else:
            # Default config if no arena loaded - REDUCED area
            self.line_final = LineFinal({
                "slots_initial": 6,
                "slots_progression": [
                    {"time_minutes": 0, "slots": 6},
                    {"time_minutes": 3, "slots": 9},
                    {"time_minutes": 6, "slots": 12},
                    {"time_minutes": 9, "slots": 15}
                ],
                "field_width": 500,  # Increased width
                "field_height": 900,  # Increased height for longer enemy travel time
                "screen_width": SCREEN_WIDTH,
                "screen_height": SCREEN_HEIGHT
            })
        
        # Playable field size (from line final)
        self.field_width, self.field_height = self.line_final.get_playable_field_size()
        
        # Game objects (player will be created after character selection)
        self.player = None
        self.projectiles = []
        self.enemies = []
        
        # Modular systems
        self.input_handler = InputHandler()
        self.renderer = Renderer(self.screen)
        self.progression_system = ProgressionSystem()
        self.projectile_handler = ProjectileHandler(self.line_final)
        self.entity_manager = EntityManager(
            self.line_final,
            self.progression_system,
            self.projectile_handler
        )
        
        # Load phase configuration and initialize wave manager
        phase_config = self.config_manager.get_phase("generic_01")
        self.wave_manager = WaveManager(self.enemy_factory, self.line_final, phase_config)
        
        # Legacy support (will be removed when fully migrated to AttackSystem)
        self.fire_cooldown_ms = 450
        self.last_fire_time = 0
        self.default_projectile_type = "orb_basic"
        
        # Projectile tracking: map projectile to attack_id
        self.projectile_attack_map = {}  # {projectile_id: attack_id}
        
        # Base player size (for scaling) - will be set after player creation
        self.base_player_radius = None
        
        # Initialize visual scale for mouse coordinate conversion
        self.visual_scale = 1.0
        self.visual_offset_x = 0
        self.visual_offset_y = 0
        
        # Wave system will handle enemy spawning
        # No initial enemies - waves will start automatically
    
    def handle_events(self):
        """Handle all input events"""
        # Handle character selection
        if self.state == GameState.CHARACTER_SELECTION:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                    elif event.key == pygame.K_1 and len(self.available_characters) > 0:
                        self._select_character(self.available_characters[0])
                    elif event.key == pygame.K_2 and len(self.available_characters) > 1:
                        self._select_character(self.available_characters[1])
                    elif event.key == pygame.K_3 and len(self.available_characters) > 2:
                        self._select_character(self.available_characters[2])
                    elif event.key == pygame.K_F11:
                        self._toggle_fullscreen()
            return
        
        result = self.input_handler.handle_events(
            self.state,
            lambda: setattr(self, 'running', False),
            self._toggle_pause,
            lambda: setattr(self, 'state', GameState.CHARACTER_SELECTION),
            self._reset_from_game_over,
            self.shoot_projectile
        )
        
        # Handle fullscreen toggle
        if isinstance(result, tuple) and result[0] == "toggle_fullscreen":
            self._toggle_fullscreen()
            return
        
        # Handle normal return value
        if isinstance(result, bool):
            self.running = result
    
    def _select_character(self, character_id):
        """Select character and start game"""
        self.selected_character_id = character_id
        self._create_player()
        self.state = GameState.RUNNING
    
    def _create_player(self):
        """Create player from selected character"""
        if not self.selected_character_id:
            # Default to first available character
            if self.available_characters:
                self.selected_character_id = self.available_characters[0]
            else:
                return
        
        # Position player at center of field (bottom half, above line final)
        player_start_x = self.field_width / 2
        player_start_y = self.field_height * 0.75
        
        # Create player using factory
        self.player = self.player_factory.create_player(
            self.selected_character_id,
            player_start_x,
            player_start_y
        )
        
        # Set game properties from player config (legacy support)
        self.fire_cooldown_ms = self.player.fire_cooldown_ms
        self.default_projectile_type = self.player.default_projectile_type
        
        # Base player size (for scaling) - before scaling
        self.base_player_radius = self.player.radius
        
        # Update player scale initially
        self._update_player_scale()
    
    def _toggle_pause(self):
        """Toggle pause state"""
        if self.state == GameState.RUNNING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.RUNNING
    
    def _toggle_fullscreen(self):
        """Toggle fullscreen mode"""
        self.fullscreen = not self.fullscreen
        
        if self.fullscreen:
            # Get display info for fullscreen
            display_info = pygame.display.Info()
            screen_width = display_info.current_w
            screen_height = display_info.current_h
            self.screen = pygame.display.set_mode(
                (screen_width, screen_height), 
                pygame.FULLSCREEN
            )
            # Update line_final with new screen dimensions
            self._update_screen_dimensions(screen_width, screen_height)
        else:
            # Return to windowed mode
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            # Update line_final with original dimensions
            self._update_screen_dimensions(SCREEN_WIDTH, SCREEN_HEIGHT)
    
    def _update_screen_dimensions(self, screen_width, screen_height):
        """Update line_final system with new screen dimensions"""
        # Save old field size before updating
        old_field_width = self.field_width if hasattr(self, 'field_width') else 500
        old_field_height = self.field_height if hasattr(self, 'field_height') else 900
        
        # Get current line_final config
        arena_config = self.config_manager.get_arena("default_01")
        if arena_config and "line_final" in arena_config:
            line_config = arena_config["line_final"].copy()
            line_config["screen_width"] = screen_width
            line_config["screen_height"] = screen_height
            # Preserve field dimensions (don't override)
            if "field_width" not in line_config:
                line_config["field_width"] = 500
            if "field_height" not in line_config:
                line_config["field_height"] = 900
            # Recreate line_final with new screen dimensions
            self.line_final = LineFinal(line_config)
            # Update screen dimensions in line_final (in case it needs to recalculate offset)
            self.line_final.update_screen_dimensions(screen_width, screen_height)
            # Update field size
            self.field_width, self.field_height = self.line_final.get_playable_field_size()
            
            # Reposition player to maintain relative position in field
            if hasattr(self, 'player'):
                player_x, player_y = self.player.get_position()
                # Calculate relative position (0.0 to 1.0) in old field
                if old_field_width > 0 and old_field_height > 0:
                    rel_x = player_x / old_field_width
                    rel_y = player_y / old_field_height
                    # Apply to new field, but clamp to bounds
                    player_x = max(self.player.radius, 
                                 min(self.field_width - self.player.radius, 
                                     rel_x * self.field_width))
                    player_y = max(self.player.radius, 
                                 min(self.field_height - self.player.radius, 
                                     rel_y * self.field_height))
                else:
                    # Fallback: center of field
                    player_x = max(self.player.radius, min(self.field_width - self.player.radius, self.field_width / 2))
                    player_y = max(self.player.radius, min(self.field_height - self.player.radius, self.field_height * 0.75))
                
                self.player.x = player_x
                self.player.y = player_y
    
    def _reset_from_game_over(self):
        """Reset game from game over state"""
        self.reset_game()
        self.state = GameState.RUNNING
    
    def _update_all_enemy_sizes(self):
        """Update all enemy sizes based on current slot size (zoom out effect)"""
        slot_size = self.line_final.get_visual_slot_size()
        scale_factor = self.line_final.get_scale_factor()
        self.entity_manager.update_enemy_sizes(self.enemies, slot_size, scale_factor)
    
    def _update_player_scale(self):
        """Update player size based on current scale factor"""
        if self.player is None or self.base_player_radius is None:
            return
        scale_factor = self.line_final.get_scale_factor()
        self.player.radius = self.base_player_radius * scale_factor
    
    def shoot_projectile(self):
        """Shoot a projectile from player toward mouse cursor using AttackSystem"""
        if self.player is None:
            return
        
        # Get mouse position (screen coordinates)
        mouse_screen_x, mouse_screen_y = pygame.mouse.get_pos()
        
        # Convert mouse position to field coordinates
        # Account for visual scaling: convert from visual space to logical space
        visual_scale = getattr(self, 'visual_scale', 1.0)
        visual_offset_x = getattr(self, 'visual_offset_x', 0)
        visual_offset_y = getattr(self, 'visual_offset_y', 0)
        
        # Convert from screen coordinates to visual field coordinates
        mouse_visual_x = mouse_screen_x - visual_offset_x
        mouse_visual_y = mouse_screen_y - visual_offset_y
        
        # Convert from visual field coordinates to logical field coordinates
        if visual_scale > 0:
            mouse_x = mouse_visual_x / visual_scale
            mouse_y = mouse_visual_y / visual_scale
        else:
            # Fallback if scale not set yet
            offset_x, offset_y = self.line_final.get_field_offset()
            mouse_x = mouse_screen_x - offset_x
            mouse_y = mouse_screen_y - offset_y
        
        # Get player position (field coordinates)
        player_x, player_y = self.player.get_position()
        
        # Use AttackSystem to shoot (primary attack)
        projectile = self.player.attack_system.shoot_primary(
            player_x, player_y, mouse_x, mouse_y, self.projectile_factory
        )
        
        if projectile:
            # Track which attack created this projectile
            projectile_id = id(projectile)
            # Get the attack_id from the attack that created it
            # Since we're using shoot_primary, it's always "primary" for now
            # But we could extend this to support multiple attacks
            attack_id = "primary"
            self.projectile_attack_map[projectile_id] = attack_id
            self.projectiles.append(projectile)
    
    def update(self, dt):
        """Update game logic"""
        if self.state != GameState.RUNNING:
            return
        
        # Update Line Final system
        old_slots = self.line_final.current_slots
        self_destructed_enemies = self.line_final.update(dt)
        
        # Apply damage to player from enemies that self-destructed
        total_damage = 0
        for enemy, damage in self_destructed_enemies:
            total_damage += damage
            # Enemy is already killed by line_final, just collect damage
        
        if total_damage > 0 and self.player is not None:
            self.player.health -= total_damage
            # Clamp health to minimum 0
            if self.player.health < 0:
                self.player.health = 0
            # Check for game over
            if self.player.health <= 0:
                self.state = GameState.GAME_OVER
        
        # Check if slots expanded (zoom out effect)
        if self.line_final.current_slots != old_slots:
            # Update all enemy sizes when slots expand
            self._update_all_enemy_sizes()
            # Update player size
            self._update_player_scale()
        
        # Get current field bounds (fixed size, never changes)
        field_width, field_height = self.line_final.get_playable_field_size()
        
        # Update player scale (if needed)
        self._update_player_scale()
        
        # Update player (with field bounds)
        if self.player is None:
            return
        self.player.update(dt)
        
        # Keep player within field bounds
        player_x, player_y = self.player.get_position()
        player_radius = self.player.radius
        self.player.x = max(player_radius, min(field_width - player_radius, player_x))
        self.player.y = max(player_radius, min(field_height - player_radius, player_y))
        
        # Check for continuous shooting (mouse held or auto-attack)
        self.input_handler.check_continuous_shooting(self.state, self.shoot_projectile)
        
        # Update wave manager and spawn new enemies
        new_enemies = self.wave_manager.update(dt, self.enemies)
        self.enemies.extend(new_enemies)
        # Update sizes of newly spawned enemies
        if new_enemies:
            self._update_all_enemy_sizes()
        
        # Update all entities using EntityManager
        update_results = self.entity_manager.update(
            self.enemies,
            self.projectiles,
            self.player,
            dt,
            field_width,
            field_height,
            self.projectile_attack_map
        )
        
        # Remove dead enemies from list
        for enemy in update_results['dead_enemies']:
            if enemy in self.enemies:
                self.enemies.remove(enemy)
        
        # Update pickups
        self.progression_system.update_pickups(dt)
        
        # Check player-pickup collision
        if self.player is not None:
            result = self.progression_system.check_player_pickup_collision(self.player)
            if result['level_up']:
                # Apply level up benefits to player
                self.progression_system.apply_level_up_benefits(self.player)
    
    def render(self):
        """Render everything to the screen"""
        # Clear screen with slightly lighter background for better visibility
        self.screen.fill((10, 10, 15))  # Very dark blue-gray instead of pure black
        
        if self.state == GameState.MENU:
            self.renderer.render_menu()
        elif self.state == GameState.CHARACTER_SELECTION:
            self.renderer.render_character_selection(self.player_factory, self.available_characters)
        elif self.state == GameState.PAUSED:
            self._render_game_view()
            self.renderer.render_pause_overlay()
        elif self.state == GameState.GAME_OVER:
            self._render_game_view()
            self.renderer.render_game_over_overlay()
        else:  # RUNNING
            self._render_game_view()
        
        # Update display
        pygame.display.flip()
    
    def _render_game_view(self):
        """Render game view (field + HUD)"""
        # Render game field (only if player exists)
        if self.player is None:
            return
        field_surface, offset_x, offset_y, visual_scale = self.renderer.render_game_field(
            self.line_final, self.enemies, self.projectiles,
            self.progression_system.get_pickups(), self.player
        )
        
        # Store visual scale for mouse coordinate conversion
        self.visual_scale = visual_scale
        self.visual_offset_x = offset_x
        self.visual_offset_y = offset_y
        
        # Blit field surface to screen CENTERED
        self.screen.blit(field_surface, (offset_x, offset_y))
        
        # Draw HUD (on screen, not on field surface)
        self.renderer.draw_hud(
            self.player, self.progression_system, self.line_final,
            self.input_handler.auto_attack_enabled, self.wave_manager
        )
    
    def reset_game(self):
        """Reset game state"""
        self.projectiles.clear()
        self.enemies.clear()
        self.projectile_attack_map.clear()
        
        # Reset modular systems
        self.progression_system.reset()
        self.input_handler.reset()
        
        # Reset attack system if player exists
        if self.player and hasattr(self.player, 'attack_system'):
            self.player.attack_system.reset()
        
        # Reset line final (REDUCED area)
        arena_config = self.config_manager.get_arena("default_01")
        if arena_config and "line_final" in arena_config:
            line_config = arena_config["line_final"].copy()
            line_config["screen_width"] = SCREEN_WIDTH
            line_config["screen_height"] = SCREEN_HEIGHT
            if "field_width" not in line_config:
                line_config["field_width"] = 500
            if "field_height" not in line_config:
                line_config["field_height"] = 900
            self.line_final = LineFinal(line_config)
        else:
            self.line_final = LineFinal({
                "slots_initial": 6,
                "slots_progression": [
                    {"time_minutes": 0, "slots": 6},
                    {"time_minutes": 3, "slots": 9},
                    {"time_minutes": 6, "slots": 12}
                ],
                "field_width": 500,
                "field_height": 900,
                "screen_width": SCREEN_WIDTH,
                "screen_height": SCREEN_HEIGHT
            })
        
        # Update field size
        self.field_width, self.field_height = self.line_final.get_playable_field_size()
        
        # Reset player (recreate from selected character)
        if self.selected_character_id:
            self._create_player()
        elif self.available_characters:
            # Default to first character if none selected
            self.selected_character_id = self.available_characters[0]
            self._create_player()
        
        # Reload phase configuration and reset wave manager
        phase_config = self.config_manager.get_phase("generic_01")
        if phase_config:
            self.wave_manager.load_phase(phase_config)
        else:
            self.wave_manager.reset()
        
        self.last_fire_time = 0
    
    def run(self):
        """Main game loop"""
        while self.running:
            # Calculate delta time (time since last frame)
            dt = self.clock.tick(FPS) / 1000.0  # Convert to seconds
            
            # Handle events
            self.handle_events()
            
            # Update game logic
            self.update(dt)
            
            # Render everything
            self.render()
        
        # Game is ending
        pygame.quit()
        sys.exit()
