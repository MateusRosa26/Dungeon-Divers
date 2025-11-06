"""
Wave Manager - Manages enemy waves and spawning from JSON configuration
Ensures enemies never overlap when spawning
"""
import random
import math


class WaveManager:
    """Manages enemy waves and spawning with overlap prevention from JSON"""
    
    def __init__(self, enemy_factory, line_final, phase_config=None):
        """
        Initialize wave manager
        
        Args:
            enemy_factory: EnemyFactory instance
            line_final: LineFinal instance
            phase_config: Phase configuration dict from JSON (optional)
        """
        self.enemy_factory = enemy_factory
        self.line_final = line_final
        
        # Phase configuration (from JSON)
        self.phase_config = phase_config or {}
        self.waves = self.phase_config.get("waves", [])
        self.victory_on_wave_end = self.phase_config.get("victory_on_wave_end", False)
        
        # Wave tracking
        self.current_wave_index = 0  # Index in waves array
        self.game_time = 0.0
        self.wave_start_time = 0.0
        self.last_spawn_time = 0.0
        
        # Current wave state
        self.current_wave_data = None  # Current wave from JSON
        self.current_spawn_group = None  # Current spawn group being processed
        self.current_spawn_group_index = 0
        self.enemies_spawned_in_group = 0
        self.is_wave_active = False
        self.current_wave_id = 0  # Unique ID for each wave
        
        # Spawn position (outside screen)
        self.spawn_y = -100  # Spawn above the screen
        self.current_wave_spawn_y = -100  # Y position for current wave (all enemies same Y)
    
    def load_phase(self, phase_config):
        """
        Load a phase configuration
        
        Args:
            phase_config: Phase configuration dict from JSON
        """
        self.phase_config = phase_config
        self.waves = self.phase_config.get("waves", [])
        self.victory_on_wave_end = self.phase_config.get("victory_on_wave_end", False)
        self.reset()
    
    def update(self, dt, enemies):
        """
        Update wave manager
        
        Args:
            dt: Delta time in seconds
            enemies: List of current enemies (to check for overlap)
        
        Returns:
            List of newly spawned enemies
        """
        self.game_time += dt
        new_enemies = []
        
        # Check if we should start a new wave (based on time 't' in JSON)
        if not self.is_wave_active and self.current_wave_index < len(self.waves):
            wave_data = self.waves[self.current_wave_index]
            wave_start_time = wave_data.get("t", 0)  # Time in seconds when wave should start
            
            if self.game_time >= wave_start_time:
                self._start_new_wave(wave_data)
        
        # Spawn enemies for current wave
        if self.is_wave_active and self.current_spawn_group is not None:
            spawn_config = self.current_spawn_group
            enemy_type = spawn_config.get("type", "enemy_generic")
            total_count = spawn_config.get("count", 1)
            interval_ms = spawn_config.get("interval_ms", 500)
            interval_seconds = interval_ms / 1000.0
            
            # Check if we should spawn next enemy
            if self.enemies_spawned_in_group < total_count:
                time_since_last_spawn = self.game_time - self.last_spawn_time
                if time_since_last_spawn >= interval_seconds:
                    # Try to spawn an enemy (with overlap prevention)
                    all_enemies = list(enemies) + new_enemies
                    enemy = self._try_spawn_enemy(all_enemies, enemy_type)
                    if enemy is not None:
                        new_enemies.append(enemy)
                        self.enemies_spawned_in_group += 1
                        self.last_spawn_time = self.game_time
            else:
                # Current spawn group is complete, check for next group
                self._advance_to_next_spawn_group()
        
        # Check if wave is complete
        wave_just_completed = False
        if self.is_wave_active and self.current_spawn_group is None:
            # Wave is complete (no more spawn groups)
            self.is_wave_active = False
            wave_just_completed = True
            self.current_wave_index += 1
        
        # If wave just completed, mark all enemies from this wave that they can now move
        if wave_just_completed:
            all_enemies_to_check = list(enemies) + new_enemies
            for enemy in all_enemies_to_check:
                if hasattr(enemy, 'wave_id') and enemy.wave_id == self.current_wave_id:
                    enemy.wave_is_spawning = False
        
        return new_enemies
    
    def _start_new_wave(self, wave_data):
        """Start a new wave from wave data"""
        self.current_wave_id += 1
        self.wave_start_time = self.game_time
        self.last_spawn_time = self.game_time
        self.current_wave_data = wave_data
        
        # Get spawn groups for this wave
        spawn_groups = wave_data.get("spawn", [])
        if spawn_groups:
            self.current_spawn_group_index = 0
            self.current_spawn_group = spawn_groups[0]
            self.enemies_spawned_in_group = 0
            self.is_wave_active = True
            
            # Set spawn Y for this wave - all enemies in this wave spawn at same Y
            self.current_wave_spawn_y = self.spawn_y
        else:
            # No spawn groups, wave is immediately complete
            self.is_wave_active = False
            self.current_spawn_group = None
    
    def _advance_to_next_spawn_group(self):
        """Advance to next spawn group in current wave"""
        if self.current_wave_data is None:
            self.current_spawn_group = None
            return
        
        spawn_groups = self.current_wave_data.get("spawn", [])
        self.current_spawn_group_index += 1
        
        if self.current_spawn_group_index < len(spawn_groups):
            # Move to next spawn group
            self.current_spawn_group = spawn_groups[self.current_spawn_group_index]
            self.enemies_spawned_in_group = 0
            self.last_spawn_time = self.game_time
        else:
            # No more spawn groups in this wave
            self.current_spawn_group = None
    
    def _try_spawn_enemy(self, existing_enemies, enemy_type="enemy_generic"):
        """
        Try to spawn an enemy at a valid position (no overlap)
        Spawns in sequential slots to maintain horizontal alignment
        
        Args:
            existing_enemies: List of existing enemies
            enemy_type: Type of enemy to spawn (from JSON)
        
        Returns:
            Enemy instance if spawned, None if no valid position found
        """
        # Get current slot information
        slot_size = self.line_final.get_visual_slot_size()
        current_slots = self.line_final.current_slots
        
        # Get available slots (slots that don't have enemies too close)
        available_slots = self._get_available_slots(existing_enemies, slot_size, current_slots)
        
        if not available_slots:
            # No available slots, skip this spawn
            return None
        
        # Ensure list is sorted (should already be, but just in case)
        available_slots = sorted(available_slots)
        
        # Choose first available slot (sequential spawning for alignment)
        slot_index = available_slots[0]
        slot_center_x = slot_index * slot_size + slot_size / 2
        
        # Create enemy at exact wave spawn Y position
        enemy = self.enemy_factory.create_enemy(enemy_type, slot_center_x, self.current_wave_spawn_y)
        enemy.set_size_from_slot_size(slot_size)
        # Immediately assign slot to prevent overlap
        enemy.assigned_slot_x = slot_center_x
        enemy.snap_to_slot = True
        # Ensure Y position is exactly at wave spawn_y (no variation)
        enemy.y = self.current_wave_spawn_y
        
        # Mark enemy with wave ID and spawn Y to maintain alignment
        enemy.wave_id = self.current_wave_id
        enemy.wave_spawn_y = self.current_wave_spawn_y
        enemy.wave_is_spawning = self.is_wave_active  # Track if wave is still spawning
        
        return enemy
    
    def _get_available_slots(self, existing_enemies, slot_size, current_slots):
        """
        Get list of available slot indices where we can spawn without overlap
        Checks all enemies to ensure no slot is occupied (by assigned slot, not position)
        
        Args:
            existing_enemies: List of existing enemies
            slot_size: Size of each slot
            current_slots: Number of available slots
        
        Returns:
            List of available slot indices (sorted for sequential spawning)
        """
        available = []
        
        # Track which slots are already occupied by assigned_slot_x
        occupied_slots = set()
        
        # Check all enemies and mark their assigned slots as occupied
        for enemy in existing_enemies:
            if not enemy.is_alive():
                continue
            
            enemy_slot_x = getattr(enemy, 'assigned_slot_x', None)
            if enemy_slot_x is not None:
                # Calculate which slot index this enemy is assigned to
                slot_index = int((enemy_slot_x - slot_size / 2) / slot_size)
                slot_index = max(0, min(slot_index, current_slots - 1))
                occupied_slots.add(slot_index)
        
        # Now, find all available slots
        for slot_index in range(current_slots):
            if slot_index not in occupied_slots:
                available.append(slot_index)
        
        return available
    
    def reset(self):
        """Reset wave manager to initial state"""
        self.current_wave_index = 0
        self.game_time = 0.0
        self.wave_start_time = 0.0
        self.last_spawn_time = 0.0
        self.current_wave_data = None
        self.current_spawn_group = None
        self.current_spawn_group_index = 0
        self.enemies_spawned_in_group = 0
        self.is_wave_active = False
        self.current_wave_spawn_y = self.spawn_y
    
    def get_current_wave(self):
        """Get current wave number (1-indexed)"""
        return self.current_wave_index + 1
    
    def get_wave_progress(self):
        """Get wave progress (0.0 to 1.0)"""
        if not self.is_wave_active or self.current_spawn_group is None:
            return 1.0
        
        total_count = self.current_spawn_group.get("count", 1)
        if total_count == 0:
            return 1.0
        return self.enemies_spawned_in_group / total_count
    
    def is_phase_complete(self):
        """Check if all waves in phase are complete"""
        return self.current_wave_index >= len(self.waves) and not self.is_wave_active
