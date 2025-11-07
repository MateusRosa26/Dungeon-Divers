"""
Enemy Manager - Handles all enemy-related logic
"""
import math


class EnemyManager:
    """Manages enemy updates, collisions, and lifecycle"""
    
    def __init__(self, line_final, progression_system):
        """
        Initialize enemy manager
        
        Args:
            line_final: LineFinal system instance
            progression_system: ProgressionSystem instance
        """
        self.line_final = line_final
        self.progression_system = progression_system
    
    def update_enemies(self, enemies, dt, field_width, field_height):
        """
        Update all enemies: assign slots, handle collisions, update positions
        
        Args:
            enemies: List of enemies
            dt: Delta time
            field_width: Field width
            field_height: Field height
        
        Returns:
            List of enemies that died (for cleanup)
        """
        dead_enemies = []
        slot_size = self.line_final.get_visual_slot_size()
        
        # First pass: assign slots to enemies to prevent overlap
        for enemy in enemies[:]:  # Use slice to iterate over copy
            if not enemy.is_alive():
                continue
            
            # If enemy doesn't have assigned slot, assign one based on current X position
            if enemy.assigned_slot_x is None:
                # Calculate slot position from X coordinate (snap to nearest slot)
                slot_index = int(enemy.x / slot_size)
                slot_index = max(0, min(slot_index, self.line_final.current_slots - 1))
                enemy.assigned_slot_x = slot_index * slot_size + slot_size / 2
        
        # Second pass: check for enemy-enemy collisions and adjust
        # Only adjust enemies that don't have assigned slots (to maintain alignment)
        for i, enemy1 in enumerate(enemies):
            if not enemy1.is_alive():
                continue
            # Skip collision adjustment if enemy has assigned slot (maintains alignment)
            if enemy1.assigned_slot_x is not None:
                continue
                
            for enemy2 in enemies[i+1:]:
                if not enemy2.is_alive():
                    continue
                # Skip collision adjustment if enemy has assigned slot (maintains alignment)
                if enemy2.assigned_slot_x is not None:
                    continue
                
                # Check if enemies are too close (overlapping)
                dx = enemy1.x - enemy2.x
                dy = enemy1.y - enemy2.y
                distance = math.sqrt(dx * dx + dy * dy)
                min_distance = enemy1.visual_size + enemy2.visual_size
                
                if distance < min_distance and distance > 0:
                    # Push enemies apart (only if neither has assigned slot)
                    push_factor = (min_distance - distance) / 2.0
                    if dx != 0:
                        push_x = (dx / distance) * push_factor
                        enemy1.x += push_x
                        enemy2.x -= push_x
        
        # Third pass: update enemy positions
        for enemy in enemies[:]:  # Use slice to iterate over copy
            if not enemy.is_alive():
                continue
            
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
            
            # Check if enemy died
            if not enemy.is_alive():
                dead_enemies.append(enemy)
        
        return dead_enemies
    
    def handle_enemy_death(self, enemy):
        """
        Handle enemy death: spawn pickups, dislodge from line final
        
        Args:
            enemy: Enemy that died
        """
        # Spawn pickups when enemy dies
        enemy_x, enemy_y = enemy.get_position()
        self.progression_system.spawn_pickups_on_enemy_death(enemy_x, enemy_y)
        
        # Remove from line final if anchored
        self.line_final.dislodge_enemy(enemy)
    
    def update_enemy_sizes(self, enemies, slot_size, scale_factor):
        """
        Update all enemy sizes based on current slot size (zoom out effect)
        
        Args:
            enemies: List of enemies
            slot_size: Current visual slot size
            scale_factor: Current scale factor
        """
        for enemy in enemies:
            if hasattr(enemy, 'set_size_from_slot_size'):
                # First time: set base size
                if enemy.base_size is None:
                    enemy.set_size_from_slot_size(slot_size)
                else:
                    # Update based on scale factor
                    enemy.update_size_from_scale(scale_factor)

