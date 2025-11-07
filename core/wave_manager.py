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
        
        # Debug: Print number of waves loaded
        if self.waves:
            print(f"WaveManager: Loaded {len(self.waves)} waves")
        
        # Wave tracking
        self.next_wave_index = 0  # Next wave index to start
        self.game_time = 0.0
        
        # Active waves tracking (multiple waves can be active simultaneously)
        # Each active wave has: {wave_id, wave_data, spawn_group_index, enemies_spawned, last_spawn_time, wave_spawn_y, wave_start_time}
        self.active_waves = []  # List of active wave states
        
        self.current_wave_id = 0  # Unique ID for each wave (increments for each new wave)
        
        # Timeout for waves that can't spawn (in seconds)
        self.wave_timeout = 30.0  # If a wave can't spawn for 30 seconds, force it to complete
        
        # Spawn position (outside screen)
        self.spawn_y = -100  # Spawn above the screen
    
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
        Update wave manager - supports multiple simultaneous waves
        
        Args:
            dt: Delta time in seconds
            enemies: List of current enemies (to check for overlap)
        
        Returns:
            List of newly spawned enemies
        """
        self.game_time += dt
        new_enemies = []
        
        # Check if we should start new waves (based on time 't' in JSON)
        # Multiple waves can start simultaneously if their times have passed
        while self.next_wave_index < len(self.waves):
            wave_data = self.waves[self.next_wave_index]
            wave_start_time = wave_data.get("t", 0)  # Time in seconds when wave should start
            
            if self.game_time >= wave_start_time:
                self._start_new_wave(wave_data, self.next_wave_index)
                self.next_wave_index += 1
            else:
                # This wave hasn't started yet, stop checking (waves are in time order)
                break
        
        # Spawn enemies for all active waves
        waves_to_remove = []
        for wave_state in self.active_waves:
            wave_data = wave_state['wave_data']
            spawn_groups = wave_data.get("spawn", [])
            
            # Get current spawn group
            spawn_group_index = wave_state['spawn_group_index']
            if spawn_group_index < len(spawn_groups):
                spawn_config = spawn_groups[spawn_group_index]
                enemy_type = spawn_config.get("type", "enemy_generic")
                total_count = spawn_config.get("count", 1)
                interval_ms = spawn_config.get("interval_ms", 500)
                interval_seconds = interval_ms / 1000.0
                
                # Check if we should spawn next enemy
                if wave_state['enemies_spawned'] < total_count:
                    time_since_last_spawn = self.game_time - wave_state['last_spawn_time']
                    if time_since_last_spawn >= interval_seconds:
                        # Try to spawn an enemy (with overlap prevention)
                        all_enemies = list(enemies) + new_enemies
                        enemy = self._try_spawn_enemy(all_enemies, enemy_type, wave_state['wave_spawn_y'], wave_state['wave_id'])
                        if enemy is not None:
                            new_enemies.append(enemy)
                            wave_state['enemies_spawned'] += 1
                        # Always update last_spawn_time to prevent infinite retry loops
                        # If spawn failed (no slots), we'll try again after the interval
                        wave_state['last_spawn_time'] = self.game_time
                else:
                    # Current spawn group is complete, advance to next group
                    wave_state['spawn_group_index'] += 1
                    wave_state['enemies_spawned'] = 0
                    wave_state['last_spawn_time'] = self.game_time
            
            # Check if wave is complete (no more spawn groups) or timed out
            wave_timed_out = (self.game_time - wave_state['wave_start_time']) > self.wave_timeout
            if wave_state['spawn_group_index'] >= len(spawn_groups) or wave_timed_out:
                # Wave is complete (or timed out)
                waves_to_remove.append(wave_state)
                # Mark all enemies from this wave that they can now move
                all_enemies_to_check = list(enemies) + new_enemies
                for enemy in all_enemies_to_check:
                    if hasattr(enemy, 'wave_id') and enemy.wave_id == wave_state['wave_id']:
                        enemy.wave_is_spawning = False
        
        # Remove completed waves
        for wave_state in waves_to_remove:
            self.active_waves.remove(wave_state)
        
        return new_enemies
    
    def _start_new_wave(self, wave_data, wave_index):
        """Start a new wave from wave data"""
        self.current_wave_id += 1
        wave_id = self.current_wave_id
        
        # Get spawn groups for this wave
        spawn_groups = wave_data.get("spawn", [])
        if spawn_groups:
            # Create wave state
            wave_state = {
                'wave_id': wave_id,
                'wave_data': wave_data,
                'wave_index': wave_index,
                'spawn_group_index': 0,
                'enemies_spawned': 0,
                'last_spawn_time': self.game_time,
                'wave_spawn_y': self.spawn_y,  # All enemies in this wave spawn at same Y
                'wave_start_time': self.game_time  # Track when wave started for timeout
            }
            self.active_waves.append(wave_state)
        # If no spawn groups, wave is immediately complete (don't add to active_waves)
    
    def _try_spawn_enemy(self, existing_enemies, enemy_type="enemy_generic", wave_spawn_y=None, wave_id=None):
        """
        Try to spawn an enemy at a valid position (no overlap)
        Spawns in sequential slots to maintain horizontal alignment
        
        Args:
            existing_enemies: List of existing enemies
            enemy_type: Type of enemy to spawn (from JSON)
            wave_spawn_y: Y position for this wave's spawn
            wave_id: ID of the wave this enemy belongs to
        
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
        
        # Use provided wave_spawn_y or default
        spawn_y = wave_spawn_y if wave_spawn_y is not None else self.spawn_y
        
        # Create enemy at exact wave spawn Y position
        enemy = self.enemy_factory.create_enemy(enemy_type, slot_center_x, spawn_y)
        enemy.set_size_from_slot_size(slot_size)
        # Immediately assign slot to prevent overlap
        enemy.assigned_slot_x = slot_center_x
        enemy.snap_to_slot = True
        # Ensure Y position is exactly at wave spawn_y (no variation)
        enemy.y = spawn_y
        
        # Mark enemy with wave ID and spawn Y to maintain alignment
        if wave_id is not None:
            enemy.wave_id = wave_id
            enemy.wave_spawn_y = spawn_y
            # Check if any wave is still spawning
            enemy.wave_is_spawning = any(w['wave_id'] == wave_id for w in self.active_waves)
        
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
        self.next_wave_index = 0
        self.game_time = 0.0
        self.active_waves.clear()
        self.current_wave_id = 0
    
    def get_current_wave(self):
        """Get current wave number (1-indexed) - returns the highest wave number"""
        if self.active_waves:
            # Return the highest wave index + 1
            max_wave_index = max(w['wave_index'] for w in self.active_waves)
            return max_wave_index + 1
        elif self.next_wave_index > 0:
            # Return the next wave that will start
            return self.next_wave_index + 1
        else:
            return 1
    
    def get_wave_progress(self):
        """Get wave progress (0.0 to 1.0) - average of all active waves"""
        if not self.active_waves:
            return 1.0
        
        total_progress = 0.0
        for wave_state in self.active_waves:
            wave_data = wave_state['wave_data']
            spawn_groups = wave_data.get("spawn", [])
            spawn_group_index = wave_state['spawn_group_index']
            
            if spawn_group_index < len(spawn_groups):
                spawn_config = spawn_groups[spawn_group_index]
                total_count = spawn_config.get("count", 1)
                if total_count == 0:
                    progress = 1.0
                else:
                    progress = wave_state['enemies_spawned'] / total_count
                total_progress += progress
        
        return total_progress / len(self.active_waves) if self.active_waves else 1.0
    
    def is_phase_complete(self):
        """Check if all waves in phase are complete"""
        return self.next_wave_index >= len(self.waves) and len(self.active_waves) == 0
