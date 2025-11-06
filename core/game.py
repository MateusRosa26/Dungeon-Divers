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
from player.player import Player
from projectile.projectile_factory import ProjectileFactory
from enemy.enemy_factory import EnemyFactory
from line_final.line_final import LineFinal


class Game:
    """Main game controller - Modular and extensible"""
    
    def __init__(self):
        """Initialize the game"""
        pygame.init()
        
        # Create window
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Deep Ricochet: Dungeons (MVP-0)")
        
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
            # Use reduced field size (not full screen!)
            if "field_width" not in line_config:
                line_config["field_width"] = 360  # Even smaller width
            if "field_height" not in line_config:
                line_config["field_height"] = 680  # Use almost full screen height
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
                "field_width": 360,  # Even smaller width
                "field_height": 680,  # Use almost full screen height
                "screen_width": SCREEN_WIDTH,
                "screen_height": SCREEN_HEIGHT
            })
        
        # Playable field size (from line final)
        self.field_width, self.field_height = self.line_final.get_playable_field_size()
        
        # Game objects
        # Position player at center of field (bottom half, above line final)
        player_start_x = self.field_width / 2
        player_start_y = self.field_height * 0.75  # 75% down the field
        self.player = Player(player_start_x, player_start_y)
        self.projectiles = []
        self.enemies = []
        
        # Modular systems
        self.input_handler = InputHandler()
        self.renderer = Renderer(self.screen)
        self.progression_system = ProgressionSystem()
        self.projectile_handler = ProjectileHandler(self.line_final)
        
        # Disparo cooldown (450ms conforme GDD)
        self.fire_cooldown_ms = 450
        self.last_fire_time = 0
        
        # Default projectile type
        self.default_projectile_type = "orb_basic"
        
        # Base player size (for scaling) - before scaling
        self.base_player_radius = self.player.radius
        
        # Update player scale initially
        self._update_player_scale()
        
        # Spawn initial enemies for testing
        self.spawn_test_enemies()
        
        # Update enemy sizes based on current slot size
        self._update_all_enemy_sizes()
    
    def handle_events(self):
        """Handle all input events"""
        should_continue = self.input_handler.handle_events(
            self.state,
            lambda: setattr(self, 'running', False),
            self._toggle_pause,
            lambda: setattr(self, 'state', GameState.RUNNING),
            self._reset_from_game_over,
            self.shoot_projectile
        )
        self.running = should_continue
    
    def _toggle_pause(self):
        """Toggle pause state"""
        if self.state == GameState.RUNNING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.RUNNING
    
    def _reset_from_game_over(self):
        """Reset game from game over state"""
        self.reset_game()
        self.state = GameState.RUNNING
    
    def spawn_test_enemies(self):
        """Spawn some test enemies using factory - positioned in slots, starting outside screen"""
        # Get current field size
        field_width, field_height = self.line_final.get_playable_field_size()
        
        # Get current slot size for enemy sizing
        slot_size = self.line_final.get_visual_slot_size()
        current_slots = self.line_final.current_slots
        
        # Spawn enemies OUTSIDE the screen (above), each in its own slot (no overlap!)
        # Use slot centers for X positions
        spawn_slots = [0, 1, 2, 3, 4]  # Use first 5 slots
        
        # Spawn enemies above the screen (negative Y or above field_height)
        # Use a negative Y position to spawn outside the visible area
        spawn_y = -100  # Spawn 100 pixels above the top of the field
        
        for slot_index in spawn_slots:
            if slot_index >= current_slots:
                continue
            
            # Calculate slot center X position
            slot_center_x = slot_index * slot_size + slot_size / 2
            
            enemy = self.enemy_factory.create_enemy("enemy_generic", slot_center_x, spawn_y)
            # Set enemy size based on slot size (enemies are squares)
            enemy.set_size_from_slot_size(slot_size)
            # Assign slot position to prevent overlap
            enemy.assigned_slot_x = slot_center_x
            enemy.snap_to_slot = True
            self.enemies.append(enemy)
    
    def _update_all_enemy_sizes(self):
        """Update all enemy sizes based on current slot size (zoom out effect)"""
        slot_size = self.line_final.get_visual_slot_size()
        scale_factor = self.line_final.get_scale_factor()
        
        for enemy in self.enemies:
            if hasattr(enemy, 'set_size_from_slot_size'):
                # First time: set base size
                if enemy.base_size is None:
                    enemy.set_size_from_slot_size(slot_size)
                else:
                    # Update based on scale factor
                    enemy.update_size_from_scale(scale_factor)
    
    def _update_player_scale(self):
        """Update player size based on current scale factor"""
        scale_factor = self.line_final.get_scale_factor()
        self.player.radius = self.base_player_radius * scale_factor
    
    def shoot_projectile(self):
        """Shoot a projectile from player toward mouse cursor"""
        # Check cooldown
        current_time = pygame.time.get_ticks()
        if current_time - self.last_fire_time < self.fire_cooldown_ms:
            return
        
        # Get mouse position (screen coordinates)
        mouse_screen_x, mouse_screen_y = pygame.mouse.get_pos()
        
        # Convert mouse position to field coordinates (subtract offset)
        offset_x, offset_y = self.line_final.get_field_offset()
        mouse_x = mouse_screen_x - offset_x
        mouse_y = mouse_screen_y - offset_y
        
        # Get player position (field coordinates)
        player_x, player_y = self.player.get_position()
        
        # Calculate angle from player to mouse
        dx = mouse_x - player_x
        dy = mouse_y - player_y
        
        # Check if mouse is too close (would cause division by zero)
        distance = math.sqrt(dx * dx + dy * dy)
        if distance < 1.0:
            # Mouse is exactly on player, shoot upward
            angle = -math.pi / 2
        else:
            angle = math.atan2(dy, dx)
        
        # Create new projectile using factory
        projectile = self.projectile_factory.create_projectile(
            self.default_projectile_type,
            player_x, player_y, angle
        )
        self.projectiles.append(projectile)
        
        # Update last fire time
        self.last_fire_time = current_time
    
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
        
        if total_damage > 0:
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
        self.player.update(dt)
        
        # Keep player within field bounds
        player_x, player_y = self.player.get_position()
        player_radius = self.player.radius
        self.player.x = max(player_radius, min(field_width - player_radius, player_x))
        self.player.y = max(player_radius, min(field_height - player_radius, player_y))
        
        player_pos = self.player.get_position()
        
        # Check for continuous shooting (mouse held or auto-attack)
        self.input_handler.check_continuous_shooting(self.state, self.shoot_projectile)
        
        # Update all enemies (moving toward line final)
        # First pass: assign slots to enemies to prevent overlap
        slot_size = self.line_final.get_visual_slot_size()
        
        for enemy in self.enemies[:]:  # Use slice to iterate over copy
            if not enemy.is_alive():
                continue
            
            # If enemy doesn't have assigned slot, assign one based on current X position
            if enemy.assigned_slot_x is None:
                # Calculate slot position from X coordinate (snap to nearest slot)
                slot_index = int(enemy.x / slot_size)
                slot_index = max(0, min(slot_index, self.line_final.current_slots - 1))
                enemy.assigned_slot_x = slot_index * slot_size + slot_size / 2
        
        # Second pass: check for enemy-enemy collisions and adjust
        for i, enemy1 in enumerate(self.enemies):
            if not enemy1.is_alive():
                continue
            for enemy2 in self.enemies[i+1:]:
                if not enemy2.is_alive():
                    continue
                
                # Check if enemies are too close (overlapping)
                dx = enemy1.x - enemy2.x
                dy = enemy1.y - enemy2.y
                distance = math.sqrt(dx * dx + dy * dy)
                min_distance = enemy1.visual_size + enemy2.visual_size
                
                if distance < min_distance and distance > 0:
                    # Push enemies apart
                    push_factor = (min_distance - distance) / 2.0
                    if dx != 0:
                        push_x = (dx / distance) * push_factor
                        if enemy1.assigned_slot_x is None:
                            enemy1.x += push_x
                        if enemy2.assigned_slot_x is None:
                            enemy2.x -= push_x
        
        # Third pass: update enemy positions
        for enemy in self.enemies[:]:  # Use slice to iterate over copy
            # Line final Y position (where slots are, at bottom)
            line_y = self.line_final.line_y
            enemy.update(dt, line_y, enemy.assigned_slot_x)
            
            # Keep enemies within field bounds
            if enemy.x < enemy.visual_size / 2:
                enemy.x = enemy.visual_size / 2
            elif enemy.x > field_width - enemy.visual_size / 2:
                enemy.x = field_width - enemy.visual_size / 2
            
            # Check if enemy reached line final
            if enemy.is_alive():
                self.line_final.check_enemy_at_line(enemy)
            
            # Remove dead enemies
            if not enemy.is_alive():
                # Spawn pickups when enemy dies
                enemy_x, enemy_y = enemy.get_position()
                self.progression_system.spawn_pickups_on_enemy_death(enemy_x, enemy_y)
                
                # Remove from line final if anchored
                self.line_final.dislodge_enemy(enemy)
                self.enemies.remove(enemy)
        
        # Update all projectiles
        for projectile in self.projectiles[:]:  # Use slice to iterate over copy
            projectile.update(dt, player_pos)
            
            # Check wall collision and ricochet (only for active projectiles)
            if projectile.state == "active":
                # Check collision with walls (including line final)
                self.projectile_handler.check_wall_collision(projectile, field_width, field_height)
                
                # Check if projectile passed close to player
                self.projectile_handler.check_near_player(projectile, player_pos)
            
            # Check projectile-enemy collision
            if projectile.state == "active":
                hit_enemy, enemy_died = self.projectile_handler.check_enemy_collision(projectile, self.enemies)
                if hit_enemy:
                    # If enemy was fixing, dislodge it (before it self-destructs)
                    if hit_enemy.is_alive() and getattr(hit_enemy, 'is_fixing', False):
                        self.line_final.dislodge_enemy(hit_enemy)
            
            # Remove collected projectiles
            if projectile.is_collected():
                self.projectiles.remove(projectile)
            
            # Remove projectiles that go way off screen (safety measure)
            margin = 200
            if (projectile.x < -margin or projectile.x > SCREEN_WIDTH + margin or
                projectile.y < -margin or projectile.y > SCREEN_HEIGHT + margin):
                self.projectiles.remove(projectile)
        
        # Update pickups
        self.progression_system.update_pickups(dt)
        
        # Check player-pickup collision
        result = self.progression_system.check_player_pickup_collision(self.player)
        if result['level_up']:
            # Apply level up benefits to player
            self.progression_system.apply_level_up_benefits(self.player)
    
    def render(self):
        """Render everything to the screen"""
        # Clear screen
        self.screen.fill(BLACK)
        
        if self.state == GameState.MENU:
            self.renderer.render_menu()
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
        # Render game field
        field_surface, offset_x, offset_y = self.renderer.render_game_field(
            self.line_final, self.enemies, self.projectiles,
            self.progression_system.get_pickups(), self.player
        )
        
        # Blit field surface to screen CENTERED
        self.screen.blit(field_surface, (offset_x, offset_y))
        
        # Draw HUD (on screen, not on field surface)
        self.renderer.draw_hud(
            self.player, self.progression_system, self.line_final,
            self.input_handler.auto_attack_enabled
        )
    
    def reset_game(self):
        """Reset game state"""
        self.projectiles.clear()
        self.enemies.clear()
        
        # Reset modular systems
        self.progression_system.reset()
        self.input_handler.reset()
        
        # Reset line final (REDUCED area)
        arena_config = self.config_manager.get_arena("default_01")
        if arena_config and "line_final" in arena_config:
            line_config = arena_config["line_final"].copy()
            line_config["screen_width"] = SCREEN_WIDTH
            line_config["screen_height"] = SCREEN_HEIGHT
            if "field_width" not in line_config:
                line_config["field_width"] = 360
            if "field_height" not in line_config:
                line_config["field_height"] = 680
            self.line_final = LineFinal(line_config)
        else:
            self.line_final = LineFinal({
                "slots_initial": 6,
                "slots_progression": [
                    {"time_minutes": 0, "slots": 6},
                    {"time_minutes": 3, "slots": 9},
                    {"time_minutes": 6, "slots": 12}
                ],
                "field_width": 360,
                "field_height": 680,
                "screen_width": SCREEN_WIDTH,
                "screen_height": SCREEN_HEIGHT
            })
        
        # Update field size
        self.field_width, self.field_height = self.line_final.get_playable_field_size()
        
        # Reset player at center of field (bottom half)
        player_start_x = self.field_width / 2
        player_start_y = self.field_height * 0.75
        self.player = Player(player_start_x, player_start_y)
        
        # Reset base player radius (before scaling)
        self.base_player_radius = self.player.radius
        
        # Update player scale
        self._update_player_scale()
        
        self.spawn_test_enemies()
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
