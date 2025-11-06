"""
Wave Manager - Manages enemy waves and spawning
Ensures enemies never overlap when spawning
"""
import random
import math


class WaveManager:
    """Manages enemy waves and spawning with overlap prevention"""
    
    def __init__(self, enemy_factory, line_final):
        """
        Initialize wave manager
        
        Args:
            enemy_factory: EnemyFactory instance
            line_final: LineFinal instance
        """
        self.enemy_factory = enemy_factory
        self.line_final = line_final
        
        # Wave configuration
        self.current_wave = 0
        self.wave_start_time = 0.0
        self.game_time = 0.0
        
        # Spawn timing
        self.time_between_waves = 5.0  # Seconds between waves
        self.time_between_spawns = 0.5  # Seconds between individual enemy spawns in a wave
        self.last_spawn_time = 0.0
        
        # Wave progression
        self.enemies_per_wave_base = 3  # Base number of enemies per wave
        self.enemies_per_wave_increase = 1  # Additional enemies per wave
        self.max_enemies_per_wave = 15  # Maximum enemies per wave
        
        # Current wave state
        self.wave_enemies_to_spawn = 0
        self.wave_enemies_spawned = 0
        self.is_wave_active = False
        self.current_wave_id = 0  # Unique ID for each wave
        
        # Spawn position (outside screen)
        self.spawn_y = -100  # Spawn above the screen
        self.current_wave_spawn_y = -100  # Y position for current wave (all enemies same Y)
        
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
        
        # Check if we should start a new wave
        if not self.is_wave_active:
            time_since_last_wave = self.game_time - self.wave_start_time
            if time_since_last_wave >= self.time_between_waves:
                self._start_new_wave()
        
        # Spawn enemies for current wave
        if self.is_wave_active and self.wave_enemies_spawned < self.wave_enemies_to_spawn:
            time_since_last_spawn = self.game_time - self.last_spawn_time
            if time_since_last_spawn >= self.time_between_spawns:
                # Try to spawn an enemy (with overlap prevention)
                # Pass all enemies including newly spawned ones to prevent overlap
                all_enemies = list(enemies) + new_enemies
                enemy = self._try_spawn_enemy(all_enemies)
                if enemy is not None:
                    new_enemies.append(enemy)
                    self.wave_enemies_spawned += 1
                    self.last_spawn_time = self.game_time
        
        # Check if wave is complete
        wave_just_completed = False
        if self.is_wave_active and self.wave_enemies_spawned >= self.wave_enemies_to_spawn:
            self.is_wave_active = False
            wave_just_completed = True
        
        # If wave just completed, mark all enemies from this wave that they can now move
        # This ensures all enemies in the wave start moving together
        if wave_just_completed:
            # Check all enemies (including newly spawned ones)
            all_enemies_to_check = list(enemies) + new_enemies
            for enemy in all_enemies_to_check:
                if hasattr(enemy, 'wave_id') and enemy.wave_id == self.current_wave_id:
                    enemy.wave_is_spawning = False
        
        return new_enemies
    
    def _start_new_wave(self):
        """Start a new wave"""
        self.current_wave += 1
        self.current_wave_id += 1  # Increment wave ID for tracking
        self.wave_start_time = self.game_time
        self.last_spawn_time = self.game_time
        
        # Calculate enemies for this wave
        enemies_this_wave = min(
            self.enemies_per_wave_base + (self.current_wave - 1) * self.enemies_per_wave_increase,
            self.max_enemies_per_wave
        )
        
        self.wave_enemies_to_spawn = enemies_this_wave
        self.wave_enemies_spawned = 0
        self.is_wave_active = True
        
        # Set spawn Y for this wave - all enemies in this wave spawn at same Y
        # This ensures horizontal alignment regardless of spawn timing
        self.current_wave_spawn_y = self.spawn_y
    
    def _try_spawn_enemy(self, existing_enemies):
        """
        Try to spawn an enemy at a valid position (no overlap)
        Spawns in sequential slots to maintain horizontal alignment
        
        Args:
            existing_enemies: List of existing enemies
        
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
        # This ensures enemies spawn in a line horizontally, not randomly scattered
        slot_index = available_slots[0]
        slot_center_x = slot_index * slot_size + slot_size / 2
        
        # Create enemy at exact wave spawn Y position
        # All enemies in the same wave spawn at the same Y (horizontal line)
        enemy = self.enemy_factory.create_enemy("enemy_generic", slot_center_x, self.current_wave_spawn_y)
        enemy.set_size_from_slot_size(slot_size)
        # Immediately assign slot to prevent overlap
        enemy.assigned_slot_x = slot_center_x
        enemy.snap_to_slot = True
        # Ensure Y position is exactly at wave spawn_y (no variation)
        # This guarantees all enemies in this wave are on the same horizontal line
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
        # This is the key: we check by assigned slot, not by current position
        # This ensures that even if enemies have moved, we know which slots they occupy
        occupied_slots = set()
        
        # Check all enemies and mark their assigned slots as occupied
        for enemy in existing_enemies:
            if not enemy.is_alive():
                continue
            
            # Only check enemies that have an assigned slot
            # If enemy doesn't have assigned slot yet, it means it's not part of the grid system
            enemy_slot_x = getattr(enemy, 'assigned_slot_x', None)
            if enemy_slot_x is not None:
                # Calculate which slot index this enemy is assigned to
                # slot_center_x = slot_index * slot_size + slot_size / 2
                # So: slot_index = (slot_center_x - slot_size / 2) / slot_size
                slot_index = int((enemy_slot_x - slot_size / 2) / slot_size)
                # Clamp to valid range
                slot_index = max(0, min(slot_index, current_slots - 1))
                occupied_slots.add(slot_index)
        
        # Now, find all available slots (slots that don't have an assigned enemy)
        for slot_index in range(current_slots):
            if slot_index not in occupied_slots:
                available.append(slot_index)
        
        return available
    
    def reset(self):
        """Reset wave manager to initial state"""
        self.current_wave = 0
        self.wave_start_time = 0.0
        self.game_time = 0.0
        self.last_spawn_time = 0.0
        self.wave_enemies_to_spawn = 0
        self.wave_enemies_spawned = 0
        self.is_wave_active = False
        self.current_wave_spawn_y = self.spawn_y
    
    def get_current_wave(self):
        """Get current wave number"""
        return self.current_wave
    
    def get_wave_progress(self):
        """Get wave progress (0.0 to 1.0)"""
        if not self.is_wave_active or self.wave_enemies_to_spawn == 0:
            return 1.0
        return self.wave_enemies_spawned / self.wave_enemies_to_spawn

