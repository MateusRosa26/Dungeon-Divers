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
        # Enemies should always collide, even with assigned slots
        # This prevents overlapping and makes enemies get stuck behind slower ones
        for i, enemy1 in enumerate(enemies):
            if not enemy1.is_alive():
                continue
                
            for enemy2 in enemies[i+1:]:
                if not enemy2.is_alive():
                    continue
                
                # Check if enemies are too close (overlapping)
                dx = enemy1.x - enemy2.x
                dy = enemy1.y - enemy2.y
                distance = math.sqrt(dx * dx + dy * dy)
                min_distance = (enemy1.visual_size / 2) + (enemy2.visual_size / 2)
                
                if distance < min_distance and distance > 0:
                    # Calculate push direction
                    if distance > 0:
                        normal_x = dx / distance
                        normal_y = dy / distance
                    else:
                        # If exactly on top of each other, push randomly
                        normal_x = 1.0
                        normal_y = 0.0
                    
                    # Calculate overlap amount
                    overlap = min_distance - distance
                    push_amount = overlap * 0.5  # Push each enemy half the overlap distance
                    
                    # Push enemies apart
                    # If enemy has assigned slot, only push in Y direction (vertical separation)
                    # If no assigned slot, push in both directions
                    if enemy1.assigned_slot_x is not None:
                        # Enemy1 has slot - only adjust Y position
                        enemy1.y -= normal_y * push_amount
                    else:
                        # Enemy1 has no slot - adjust both X and Y
                        enemy1.x -= normal_x * push_amount
                        enemy1.y -= normal_y * push_amount
                    
                    if enemy2.assigned_slot_x is not None:
                        # Enemy2 has slot - only adjust Y position
                        enemy2.y += normal_y * push_amount
                    else:
                        # Enemy2 has no slot - adjust both X and Y
                        enemy2.x += normal_x * push_amount
                        enemy2.y += normal_y * push_amount
                    
                    # Prevent enemies from passing through each other
                    # If enemy1 is behind enemy2 (higher Y = closer to top), enemy1 should be blocked
                    if enemy1.y < enemy2.y:  # enemy1 is above enemy2 (behind)
                        # Push enemy1 back up to prevent overlap
                        # This creates a "stuck behind" effect
                        if normal_y < 0:  # enemy1 is trying to move down through enemy2
                            enemy1.y = enemy2.y - min_distance  # Keep enemy1 above enemy2
                    elif enemy2.y < enemy1.y:  # enemy2 is above enemy1 (behind)
                        # Push enemy2 back up to prevent overlap
                        if normal_y > 0:  # enemy2 is trying to move down through enemy1
                            enemy2.y = enemy1.y - min_distance  # Keep enemy2 above enemy1
        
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

