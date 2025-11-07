"""
Main game class and game loop - Refactored with modular architecture
"""
import pygame
import sys
from config.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK
from core.states import GameState
from core.config_manager import ConfigManager
from core.game_initializer import GameInitializer
from core.projectile_handler import ProjectileHandler
from player.shooting_controller import ShootingController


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
        
        # Initialize factories using GameInitializer
        factories = GameInitializer.initialize_factories(self.config_manager)
        self.projectile_factory = factories['projectile_factory']
        self.enemy_factory = factories['enemy_factory']
        self.player_factory = factories['player_factory']
        
        # Character selection
        self.selected_character_id = None
        self.available_characters = self.player_factory.get_available_characters()
        
        # Initialize Line Final system
        self.line_final = GameInitializer.initialize_line_final(self.config_manager)
        self.field_width, self.field_height = self.line_final.get_playable_field_size()
        
        # Game objects (player will be created after character selection)
        self.player = None
        self.projectiles = []  # Normal projectiles
        self.special_projectiles = []  # Special projectiles (ice bolt, fire orb, etc.)
        self.enemies = []
        
        # Initialize projectile handler (needed before systems)
        self.projectile_handler = ProjectileHandler(self.line_final)
        
        # Initialize game systems using GameInitializer
        systems = GameInitializer.initialize_systems(
            self.screen, self.line_final, self.projectile_handler
        )
        self.input_handler = systems['input_handler']
        self.renderer = systems['renderer']
        self.progression_system = systems['progression_system']
        self.entity_manager = systems['entity_manager']
        
        # Initialize wave manager
        self.wave_manager = GameInitializer.initialize_wave_manager(
            self.enemy_factory, self.line_final, self.config_manager
        )
        
        # Initialize upgrade system
        upgrade_system = GameInitializer.initialize_upgrade_system()
        self.upgrade_manager = upgrade_system['upgrade_manager']
        self.upgrade_menu = upgrade_system['upgrade_menu']
        
        # Initialize shooting controller
        self.shooting_controller = ShootingController(self.projectile_factory)
        
        # Legacy support (will be removed when fully migrated to AttackSystem)
        self.fire_cooldown_ms = 450
        self.last_fire_time = 0
        self.default_projectile_type = "orb_basic"
        
        # Projectile tracking: map projectile to attack_id
        self.projectile_attack_map = {}  # {projectile_id: attack_id} for normal projectiles
        self.special_projectile_attack_map = {}  # {projectile_id: attack_id} for special projectiles
        
        # Shooting alternation: prevent normal and special projectiles from firing simultaneously
        self.last_normal_shot_time = 0
        self.last_special_shot_time = 0
        self.shot_delay_ms = 100  # Minimum delay between normal and special shots
        
        # Base player size (for scaling) - will be set after player creation
        self.base_player_radius = None
        
        # Initialize visual scale for mouse coordinate conversion
        self.visual_scale = 1.0
        self.visual_offset_x = 0
        self.visual_offset_y = 0
        
        # Debug: Level up bypass flag (to prevent multiple calls)
        self.last_level_up_key_state = False
        
        # Wave system will handle enemy spawning
        # No initial enemies - waves will start automatically
    
    def handle_events(self):
        """Handle all input events"""
        # Handle upgrade selection
        if self.state == GameState.UPGRADE_SELECTION:
            # Process pygame events first (especially QUIT)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # Allow ESC to close upgrade menu (skip upgrade)
                        self.upgrade_menu.hide()
                        self.state = GameState.RUNNING
                        return
            
            # Handle menu navigation
            keys = pygame.key.get_pressed()
            selected_index = self.upgrade_menu.handle_input(keys)
            if selected_index is not None:
                # Apply selected upgrade
                selected_upgrade = self.upgrade_menu.upgrade_options[selected_index]
                self.upgrade_manager.apply_upgrade(
                    selected_upgrade,
                    self.player,
                    self.player.attack_system,
                    self.projectile_factory
                )
                # Hide menu and resume game
                self.upgrade_menu.hide()
                self.state = GameState.RUNNING
            return
        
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
        
        # DEBUG: Bypass level up (press 'U' key)
        if self.state == GameState.RUNNING:
            keys = pygame.key.get_pressed()
            current_key_state = keys[pygame.K_u]
            # Only trigger on key press (not while held)
            if current_key_state and not self.last_level_up_key_state:
                # Force level up for testing
                self._force_level_up()
            self.last_level_up_key_state = current_key_state
    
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
    
    def _force_level_up(self):
        """Force level up for testing (bypass key 'U')"""
        if self.player is None:
            return
        
        # Add enough EXP to level up
        self.progression_system.player_exp = self.progression_system.exp_to_next_level
        
        # Trigger level up
        result = self.progression_system.check_player_pickup_collision(self.player)
        if result['level_up']:
            # Show upgrade menu
            upgrade_options = self.upgrade_manager.get_random_upgrades(count=3)
            if upgrade_options:
                self.upgrade_menu.show(upgrade_options)
                self.state = GameState.UPGRADE_SELECTION
            else:
                # Fallback to auto-upgrade if no upgrades available
                self.progression_system.apply_level_up_benefits(self.player)
    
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
        """Shoot projectiles from player toward mouse cursor using AttackSystem (all attacks)"""
        import pygame
        import math
        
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
        
        # Try to shoot with ALL available attacks (each has its own cooldown)
        # Separate normal and special projectiles to prevent overlap
        all_attacks = self.player.attack_system.get_all_attacks()
        
        # Shoot normal attacks first, then special attacks with slight offset
        # This prevents visual overlap when both fire at the same time
        current_time = pygame.time.get_ticks()
        special_projectile_index = 0  # Track which special projectile this is (for offset)
        
        # Separate attacks into normal and special
        normal_attacks = {aid: atk for aid, atk in all_attacks.items() if not atk.is_special}
        special_attacks = {aid: atk for aid, atk in all_attacks.items() if atk.is_special}
        
        # Try to shoot normal attacks first
        for attack_id, attack in normal_attacks.items():
            # Check if enough time passed since last special shot
            if current_time - self.last_special_shot_time < self.shot_delay_ms:
                continue  # Skip normal shot if special was shot recently
            
            # Try to shoot with this attack
            projectile = self.player.attack_system.shoot(
                attack_id, player_x, player_y, mouse_x, mouse_y, self.projectile_factory
            )
            
            if projectile:
                # Store attack_id directly on projectile object FIRST (before any conversions)
                # This ensures the mapping persists even if projectile is converted
                projectile.attack_id = attack_id
                
                # Apply player buffs to projectile
                if hasattr(self.player, 'buffs'):
                    # Apply pierce buff if available
                    if self.player.buffs.get('pierce_enemies', False):
                        # Convert to special projectile with pierce if not already special
                        from upgrade.special_projectile import SpecialProjectile
                        # Create special projectile with pierce
                        base_config = self.projectile_factory.get_config(projectile.projectile_type) or {}
                        special_proj = SpecialProjectile(
                            projectile.x, projectile.y,
                            math.atan2(projectile.vy, projectile.vx),
                            config=base_config,
                            special_behaviors={"pierce": True, "pierce_count": 999}  # High pierce count
                        )
                        # Copy all attributes
                        for attr in ['projectile_type', 'damage', 'speed', 'radius', 'color', 'vx', 'vy',
                                   'restitution', 'max_bounces', 'knockback_px', 'return_speed',
                                   'return_distance', 'state', 'bounce_count', 'lifetime',
                                   'min_distance_from_player', 'hit_enemies', 'last_hit_time', 'hit_cooldown',
                                   'attack_id']:  # Include attack_id to preserve attack mapping
                            if hasattr(projectile, attr):
                                setattr(special_proj, attr, getattr(projectile, attr))
                        
                        # IMPORTANT: We need to fix the counter!
                        # The attack incremented normal counter, but we're converting to special
                        # So decrement normal and increment special
                        # BUT only if the attack itself is not special (otherwise counter is already correct)
                        if not attack.is_special:
                            attack.active_projectile_count -= 1
                            attack.active_special_projectile_count += 1
                        
                        projectile = special_proj
                    
                    # Apply damage multiplier
                    if 'damage_multiplier' in self.player.buffs:
                        multiplier = self.player.buffs['damage_multiplier']
                        projectile.damage = int(projectile.damage * multiplier)
                
                # Determine if this is a special projectile and add to correct list
                is_special = hasattr(projectile, 'special_behaviors') and projectile.special_behaviors
                projectile_id = id(projectile)
                
                # Add to correct list based on projectile type (not attack type)
                if is_special:
                    # Add to special projectiles list
                    self.special_projectile_attack_map[projectile_id] = attack_id
                    self.special_projectiles.append(projectile)
                else:
                    # Add to normal projectiles list
                    self.projectile_attack_map[projectile_id] = attack_id
                    self.projectiles.append(projectile)
                    # Update last normal shot time
                    self.last_normal_shot_time = current_time
        
        # Try to shoot special attacks (with delay check)
        for attack_id, attack in special_attacks.items():
            # Check if enough time passed since last normal shot
            if current_time - self.last_normal_shot_time < self.shot_delay_ms:
                continue  # Skip special shot if normal was shot recently
            
            # Try to shoot with this attack
            projectile = self.player.attack_system.shoot(
                attack_id, player_x, player_y, mouse_x, mouse_y, self.projectile_factory
            )
            
            if projectile:
                # Store attack_id directly on projectile object FIRST (before any conversions)
                # This ensures the mapping persists even if projectile is converted
                projectile.attack_id = attack_id
                
                # Check if projectile was created as special by the attack
                was_created_as_special = hasattr(projectile, 'special_behaviors') and projectile.special_behaviors
                
                # Apply slight angle offset to special projectiles to prevent overlap
                # This makes it visually clear that multiple projectiles are being fired
                if was_created_as_special:
                    # Apply angle offset based on which special projectile this is
                    # First special: +5 degrees, second: +10 degrees, etc.
                    angle_offset_degrees = (special_projectile_index + 1) * 5
                    current_angle = math.atan2(projectile.vy, projectile.vx)
                    offset_angle = current_angle + math.radians(angle_offset_degrees)
                    speed = math.sqrt(projectile.vx * projectile.vx + projectile.vy * projectile.vy)
                    projectile.vx = math.cos(offset_angle) * speed
                    projectile.vy = math.sin(offset_angle) * speed
                    special_projectile_index += 1
                
                # Apply player buffs to projectile
                if hasattr(self.player, 'buffs'):
                    # Apply pierce buff if available
                    if self.player.buffs.get('pierce_enemies', False):
                        # Convert to special projectile with pierce if not already special
                        if not was_created_as_special:
                            from upgrade.special_projectile import SpecialProjectile
                            # Create special projectile with pierce
                            base_config = self.projectile_factory.get_config(projectile.projectile_type) or {}
                            special_proj = SpecialProjectile(
                                projectile.x, projectile.y,
                                math.atan2(projectile.vy, projectile.vx),
                                config=base_config,
                                special_behaviors={"pierce": True, "pierce_count": 999}  # High pierce count
                            )
                            # Copy all attributes
                            for attr in ['projectile_type', 'damage', 'speed', 'radius', 'color', 'vx', 'vy',
                                       'restitution', 'max_bounces', 'knockback_px', 'return_speed',
                                       'return_distance', 'state', 'bounce_count', 'lifetime',
                                       'min_distance_from_player', 'hit_enemies', 'last_hit_time', 'hit_cooldown',
                                       'attack_id']:  # Include attack_id to preserve attack mapping
                                if hasattr(projectile, attr):
                                    setattr(special_proj, attr, getattr(projectile, attr))
                            
                            # IMPORTANT: We need to fix the counter!
                            # The attack incremented normal counter, but we're converting to special
                            # So decrement normal and increment special
                            # BUT only if the attack itself is not special (otherwise counter is already correct)
                            if not attack.is_special:
                                attack.active_projectile_count -= 1
                                attack.active_special_projectile_count += 1
                            
                            projectile = special_proj
                        else:
                            # Already special, just add pierce
                            projectile.has_pierce = True
                            projectile.pierce_count = 999
                            projectile.pierce_remaining = 999
                    
                    # Apply damage multiplier
                    if 'damage_multiplier' in self.player.buffs:
                        multiplier = self.player.buffs['damage_multiplier']
                        projectile.damage = int(projectile.damage * multiplier)
                
                # Determine if this is a special projectile and add to correct list
                is_special = hasattr(projectile, 'special_behaviors') and projectile.special_behaviors
                projectile_id = id(projectile)
                
                # Add to correct list based on projectile type (not attack type)
                # The Attack.shoot() already incremented the correct counter
                if is_special:
                    # Add to special projectiles list
                    self.special_projectile_attack_map[projectile_id] = attack_id
                    self.special_projectiles.append(projectile)
                    # Update last special shot time
                    self.last_special_shot_time = current_time
                else:
                    # Add to normal projectiles list
                    self.projectile_attack_map[projectile_id] = attack_id
                    self.projectiles.append(projectile)
                
                # Continue to try shooting other attacks (don't break)
                # Each attack has its own cooldown, so multiple can fire simultaneously
    
    def update(self, dt):
        """Update game logic"""
        # Don't update game logic during upgrade selection
        if self.state == GameState.UPGRADE_SELECTION:
            return
        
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
            self.special_projectiles,
            self.player,
            dt,
            field_width,
            field_height,
            self.projectile_attack_map,
            self.special_projectile_attack_map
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
                # Show upgrade menu instead of auto-upgrade
                upgrade_options = self.upgrade_manager.get_random_upgrades(count=3)
                if upgrade_options:
                    self.upgrade_menu.show(upgrade_options)
                    self.state = GameState.UPGRADE_SELECTION
                else:
                    # Fallback to auto-upgrade if no upgrades available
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
        elif self.state == GameState.UPGRADE_SELECTION:
            # Show game view in background (paused)
            self._render_game_view()
            # Show upgrade menu on top
            self.upgrade_menu.render(self.screen)
        else:  # RUNNING
            self._render_game_view()
        
        # Update display
        pygame.display.flip()
    
    def _render_game_view(self):
        """Render game view (field + HUD)"""
        # Render game field (only if player exists)
        if self.player is None:
            return
        # Combine all projectiles for rendering
        all_projectiles = self.projectiles + self.special_projectiles
        
        field_surface, offset_x, offset_y, visual_scale = self.renderer.render_game_field(
            self.line_final, self.enemies, all_projectiles,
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
        self.special_projectiles.clear()
        self.enemies.clear()
        self.projectile_attack_map.clear()
        self.special_projectile_attack_map.clear()
        
        # Reset modular systems
        self.progression_system.reset()
        self.input_handler.reset()
        
        # Reset attack system if player exists
        if self.player and hasattr(self.player, 'attack_system'):
            self.player.attack_system.reset()
        
        # Reset upgrade system
        self.upgrade_manager.reset()
        self.upgrade_menu.hide()
        
        # Reset debug flags
        self.last_level_up_key_state = False
        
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
