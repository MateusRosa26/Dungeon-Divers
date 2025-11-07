"""
Line Final System - Grid-based playable field with zoom out effect
Slots are SQUARES that form an invisible grid
Field width always fits screen, but zoom out as slots increase
"""
import pygame
from enum import Enum
import math


class SlotState(Enum):
    """Slot states"""
    EMPTY = "empty"
    OCCUPIED = "occupied"  # Slot occupied by enemy (partially or fully)
    FIXING = "fixing"  # Enemy is fixing to slots (will self-destruct when complete)


class Slot:
    """Represents a single slot - a SQUARE in the grid"""
    
    def __init__(self, x, y, size, slot_id):
        """
        Initialize a slot (square)
        
        Args:
            x, y: Center position of slot
            size: Visual size of square slot (changes with zoom)
            slot_id: Unique identifier for this slot
        """
        self.x = x  # Center X
        self.y = y  # Center Y
        self.size = size  # Visual square size (changes with zoom)
        self.slot_id = slot_id
        self.state = SlotState.EMPTY
        self.enemies = []  # Enemies occupying this slot (can be multiple if enemy spans slots)
        self.fix_timer = 0.0  # Timer for fixing state
        self.fix_delay_ms = 900  # Time to fix in milliseconds
    
    def get_center(self):
        """Get center position of slot"""
        return (self.x, self.y)
    
    def get_rect(self):
        """Get rectangle bounds of slot (from center)"""
        half_size = self.size / 2
        return pygame.Rect(
            self.x - half_size,
            self.y - half_size,
            self.size,
            self.size
        )
    
    def is_point_inside(self, x, y):
        """Check if point is inside slot area"""
        half_size = self.size / 2
        return (self.x - half_size <= x <= self.x + half_size and
                self.y - half_size <= y <= self.y + half_size)
    
    def add_enemy(self, enemy):
        """Add enemy to this slot"""
        if enemy not in self.enemies:
            self.enemies.append(enemy)
            if self.state == SlotState.EMPTY:
                self.state = SlotState.OCCUPIED
    
    def remove_enemy(self, enemy):
        """Remove enemy from this slot"""
        if enemy in self.enemies:
            self.enemies.remove(enemy)
            if len(self.enemies) == 0:
                self.state = SlotState.EMPTY
    
    def start_fixing(self, enemy, fix_delay_ms=None):
        """Start fixing an enemy to this slot"""
        if self.state == SlotState.EMPTY:
            self.state = SlotState.FIXING
            self.add_enemy(enemy)
            self.fix_timer = 0.0
            if fix_delay_ms is not None:
                self.fix_delay_ms = fix_delay_ms
            return True
        return False
    
    def update(self, dt):
        """
        Update slot state
        
        Returns:
            List of enemies that self-destructed (completed fixing and should be destroyed)
            Each enemy in list has damage amount that should be applied to player
        """
        self_destructed_enemies = []
        
        if self.state == SlotState.FIXING:
            self.fix_timer += dt * 1000  # Convert to milliseconds
            
            # Check if enemy is still alive
            alive_enemies = [e for e in self.enemies if e.is_alive()]
            if len(alive_enemies) == 0:
                self.clear()
                return self_destructed_enemies
            
            # When fixing completes: enemy self-destructs and causes instant damage
            if self.fix_timer >= self.fix_delay_ms:
                # Mark enemies for self-destruction
                for e in alive_enemies:
                    # Mark enemy as self-destructing (will be destroyed)
                    # Store damage value before destroying
                    enemy_damage = getattr(e, 'damage', 1)
                    self_destructed_enemies.append((e, enemy_damage))
                    
                    # Kill the enemy (self-destruct)
                    e.take_damage(9999)  # Instant kill
                    if hasattr(e, 'is_fixing'):
                        e.is_fixing = False
                    if hasattr(e, 'is_anchored'):
                        e.is_anchored = False
                
                # Clear slot (enemy self-destructed)
                self.clear()
        
        return self_destructed_enemies
    
    def dislodge(self):
        """Dislodge enemies from slot (when hit by projectile while fixing)"""
        if self.state == SlotState.FIXING and len(self.enemies) > 0:
            enemies = self.enemies.copy()
            self.clear()
            return enemies
        return []
    
    def clear(self):
        """Clear slot"""
        self.state = SlotState.EMPTY
        self.enemies.clear()
        self.fix_timer = 0.0
    
    def is_empty(self):
        """Check if slot is empty"""
        return self.state == SlotState.EMPTY
    
    def is_fixing(self):
        """Check if slot has enemy fixing"""
        return self.state == SlotState.FIXING


class LineFinal:
    """Manages the line final system - grid of square slots with zoom out"""
    
    def __init__(self, config=None):
        """
        Initialize line final system
        
        Args:
            config: Dictionary with line final configuration
        """
        # Default config
        default_config = {
            "slots_initial": 6,
            "slots_progression": [
                {"time_minutes": 0, "slots": 6},
                {"time_minutes": 3, "slots": 9},
                {"time_minutes": 6, "slots": 12},
                {"time_minutes": 9, "slots": 15},
                {"time_minutes": 12, "slots": 18}
            ],
            "fix_delay_ms": 900,
            "knockback_px": 60,
            "max_slots": 20,
            "field_width": 500,  # Increased playable field width for better game pace
            "field_height": 900,  # Increased height so enemies take longer to reach line final
            "screen_width": 1280,  # Screen width (for centering)
            "screen_height": 720  # Screen height (for centering)
        }
        
        if config:
            default_config.update(config)
        
        self.config = default_config
        
        # Initialize slots
        self.slots = []
        self.current_slots = self.config["slots_initial"]
        self.max_slots = self.config.get("max_slots", 20)
        
        # Timing
        self.phase_time = 0.0  # Time elapsed in phase (in seconds)
        self.progression_index = 0  # Current progression index
        
        # Field properties - REDUCED FIXED SIZE (never changes, smaller than screen)
        self.field_width = self.config["field_width"]  # Reduced playable area width
        self.field_height = self.config["field_height"]  # Reduced playable area height
        self.screen_width = self.config["screen_width"]  # Screen width (for centering)
        self.screen_height = self.config.get("screen_height", 720)  # Screen height (for centering)
        
        # Calculate offset to position field on screen
        self._update_field_offset()
        
        # Slot properties
        self.fix_delay_ms = self.config["fix_delay_ms"]
        self.knockback_px = self.config["knockback_px"]
        
        # Visual slot size (changes with zoom out - smaller as slots increase)
        self.visual_slot_size = self.field_width / self.current_slots
        
        # Scale factor: base slot size (for 6 slots) compared to current slot size
        # Used to scale enemies and player proportionally
        self.base_slot_size_6 = self.field_width / 6  # Slot size when we have 6 slots
        self.scale_factor = self.visual_slot_size / self.base_slot_size_6
        
        # Line Y position: slots are at the bottom of the field, above bottom wall
        self._update_line_y()
        
        # Create initial slots
        self._create_slots()
    
    def _create_slots(self):
        """Create slots in a grid - slots are SQUARES, zoom out as count increases"""
        self.slots.clear()
        
        # Field width is REDUCED and FIXED (not screen width!)
        # Calculate visual slot size (zoom out: more slots = smaller slots)
        # All slots must fit in REDUCED field width (fixed)
        self.visual_slot_size = self.field_width / self.current_slots
        
        # Calculate scale factor for entities (base is 6 slots)
        self.base_slot_size_6 = self.field_width / 6
        self.scale_factor = self.visual_slot_size / self.base_slot_size_6
        
        # Update line Y position (above bottom wall)
        self._update_line_y()
        
        # Create slots in a single row (horizontal expansion)
        for i in range(self.current_slots):
            # Calculate center position of slot
            # Slots are evenly distributed across REDUCED field width
            x = i * self.visual_slot_size + self.visual_slot_size / 2
            y = self.line_y
            
            slot = Slot(x, y, self.visual_slot_size, i)
            self.slots.append(slot)
    
    def get_playable_field_size(self):
        """
        Get current playable field size
        Always fits screen width (zoom out effect)
        Returns: (width, height)
        """
        return (self.field_width, self.field_height)
    
    def get_visual_slot_size(self):
        """Get current visual slot size (changes with zoom)"""
        return self.visual_slot_size
    
    def get_scale_factor(self):
        """Get scale factor for entities (1.0 = base size at 6 slots)"""
        return self.scale_factor
    
    def get_field_bounds(self):
        """
        Get playable field bounds (relative to field origin, not screen)
        Returns: (min_x, min_y, max_x, max_y)
        """
        return (0, 0, self.field_width, self.field_height)
    
    def _update_line_y(self):
        """Update line final Y position (center of slots at bottom of field)"""
        # Line Y position (center of slots at bottom of REDUCED field)
        self.line_y = self.field_height - self.visual_slot_size / 2
    
    def _update_field_offset(self):
        """Update field offset to center field on screen"""
        # Center field on screen
        self.field_offset_x = (self.screen_width - self.field_width) / 2
        self.field_offset_y = (self.screen_height - self.field_height) / 2
    
    def get_field_offset(self):
        """
        Get offset to position field on screen
        Returns: (offset_x, offset_y)
        """
        return (self.field_offset_x, self.field_offset_y)
    
    def update_screen_dimensions(self, screen_width, screen_height):
        """Update screen dimensions and recalculate offset"""
        self.screen_width = screen_width
        self.screen_height = screen_height
        self._update_field_offset()
    
    def is_point_in_field(self, x, y):
        """Check if point is within playable field (field coordinates, not screen)"""
        return (0 <= x <= self.field_width and 0 <= y <= self.field_height)
    
    def update(self, dt):
        """
        Update line final system
        
        Args:
            dt: Delta time in seconds
        
        Returns:
            List of tuples (enemy, damage) for enemies that self-destructed
        """
        # Update phase time
        self.phase_time += dt
        
        # Check for slot progression
        self._check_progression()
        
        # Update all slots and collect self-destructed enemies
        self_destructed_enemies = []
        for slot in self.slots:
            slot_destructed = slot.update(dt)
            self_destructed_enemies.extend(slot_destructed)
        
        return self_destructed_enemies
    
    def _check_progression(self):
        """Check if slots should expand based on progression config"""
        progression = self.config["slots_progression"]
        phase_time_minutes = self.phase_time / 60.0
        
        # Check if we should advance to next progression
        if self.progression_index + 1 < len(progression):
            next_progression = progression[self.progression_index + 1]
            if phase_time_minutes >= next_progression["time_minutes"]:
                self.progression_index += 1
                new_slot_count = next_progression["slots"]
                if new_slot_count != self.current_slots:
                    self._expand_slots(new_slot_count)
    
    def _expand_slots(self, new_count):
        """
        Expand slots to new count - zoom out effect
        
        Args:
            new_count: New number of slots
        """
        # Save current fixing enemies with their slot positions
        fixing_data = []
        for slot in self.slots:
            if slot.is_fixing() and len(slot.enemies) > 0:
                for enemy in slot.enemies:
                    if enemy and enemy.is_alive():
                        fixing_data.append({
                            "enemy": enemy,
                            "slot_index": slot.slot_id,
                            "fix_timer": slot.fix_timer,  # Preserve fixing progress
                            "relative_pos": slot.slot_id / max(1, len(self.slots) - 1)  # Relative position 0-1
                        })
        
        # Update slot count
        self.current_slots = min(new_count, self.max_slots)
        
        # Recreate slots (this applies zoom out - slots get smaller, field width stays same)
        self._create_slots()
        
        # Reassign fixing enemies to corresponding slot positions
        for data in fixing_data:
            enemy = data["enemy"]
            if enemy and enemy.is_alive():
                old_index = data["slot_index"]
                relative_pos = data.get("relative_pos", 0)
                fix_timer = data.get("fix_timer", 0)
                
                # Map old position to new position (maintain relative position)
                new_index = int(relative_pos * (len(self.slots) - 1))
                new_index = max(0, min(new_index, len(self.slots) - 1))
                
                if new_index < len(self.slots):
                    new_slot = self.slots[new_index]
                    if new_slot.is_empty():
                        # Manually set fixing state in new slot
                        new_slot.state = SlotState.FIXING
                        new_slot.add_enemy(enemy)
                        new_slot.fix_timer = fix_timer  # Restore fixing progress
                        # Position enemy in center of new slot
                        center_x, center_y = new_slot.get_center()
                        enemy.x = center_x
                        enemy.y = center_y
                        enemy.is_fixing = True
                        
                        # Update enemy size to match new slot size (scale)
                        if hasattr(enemy, 'update_size_from_scale'):
                            enemy.update_size_from_scale(self.scale_factor)
    
    def find_slots_for_enemy(self, enemy, enemy_width=1, enemy_height=1):
        """
        Find slots for an enemy that may occupy multiple slots
        
        Args:
            enemy: Enemy to place
            enemy_width: Number of slots wide (default 1)
            enemy_height: Number of slots tall (default 1)
            
        Returns:
            List of slots if available, None otherwise
        """
        # For single slot enemies (most common)
        if enemy_width == 1 and enemy_height == 1:
            closest_slot = self.find_closest_empty_slot(enemy.x, enemy.y)
            if closest_slot:
                return [closest_slot]
            return None
        
        # For multi-slot enemies: find consecutive slots
        # Find starting slot (closest to enemy position)
        start_slot = self.find_closest_empty_slot(enemy.x, enemy.y)
        if not start_slot:
            return None
        
        # Check if we can fit enemy_width consecutive slots starting from start_slot
        start_index = start_slot.slot_id
        required_slots = []
        
        # Check horizontal slots (all in same row for now)
        for i in range(enemy_width):
            slot_index = start_index + i
            if slot_index >= len(self.slots):
                return None  # Not enough slots available
            
            slot = self.slots[slot_index]
            if not slot.is_empty():
                return None  # Slot already occupied
            
            required_slots.append(slot)
        
        return required_slots
    
    def try_fix_enemy(self, enemy, enemy_width=1, enemy_height=1):
        """
        Try to fix an enemy to slots
        
        Args:
            enemy: Enemy to fix
            enemy_width: Number of slots wide (default 1)
            enemy_height: Number of slots tall (default 1)
            
        Returns:
            List of slots if successfully fixing, None otherwise
        """
        # Find slots for enemy
        slots = self.find_slots_for_enemy(enemy, enemy_width, enemy_height)
        if slots:
            fix_delay = getattr(enemy, 'fix_delay_ms', self.fix_delay_ms)
            
            # Start fixing in all required slots
            all_started = True
            for slot in slots:
                if not slot.start_fixing(enemy, fix_delay):
                    all_started = False
                    break
            
            if all_started:
                # Move enemy to center of first slot (or center of all slots if multi)
                if len(slots) == 1:
                    center_x, center_y = slots[0].get_center()
                else:
                    # Center of all slots (for multi-slot enemies)
                    total_x = sum(s.get_center()[0] for s in slots)
                    total_y = sum(s.get_center()[1] for s in slots)
                    center_x = total_x / len(slots)
                    center_y = total_y / len(slots)
                
                enemy.x = center_x
                enemy.y = center_y
                return slots
        
        return None
    
    def find_closest_empty_slot(self, x, y):
        """Find closest empty slot to given position"""
        closest = None
        min_distance = float('inf')
        
        for slot in self.slots:
            if slot.is_empty():
                center_x, center_y = slot.get_center()
                distance = ((x - center_x) ** 2 + (y - center_y) ** 2) ** 0.5
                if distance < min_distance:
                    min_distance = distance
                    closest = slot
        
        return closest
    
    def check_enemy_at_line(self, enemy):
        """Check if enemy reached line final and should start fixing"""
        if not enemy.is_alive():
            return False
        
        # If already fixing, don't check again
        if getattr(enemy, 'is_fixing', False):
            return True
        
        # Check if enemy Y position is at or past line final
        if enemy.y >= self.line_y - self.visual_slot_size / 2:
            # Get enemy size in slots (default 1x1)
            enemy_width = getattr(enemy, 'slots_width', 1)
            enemy_height = getattr(enemy, 'slots_height', 1)
            
            # Try to fix enemy to slots
            slots = self.try_fix_enemy(enemy, enemy_width, enemy_height)
            if slots is not None:
                # Mark enemy as fixing
                enemy.is_fixing = True
                # Stop enemy movement by setting position to slot center
                if len(slots) > 0:
                    center_x, center_y = slots[0].get_center()
                    enemy.x = center_x
                    enemy.y = center_y
                    enemy.assigned_slot_x = center_x
                return True
        return False
    
    def dislodge_enemy(self, enemy):
        """Dislodge enemy from slots when hit by projectile while fixing"""
        dislodged = False
        for slot in self.slots:
            if enemy in slot.enemies:
                if slot.is_fixing():
                    enemies = slot.dislodge()
                    if enemies:
                        dislodged = True
                        # Apply knockback to all dislodged enemies
                        import math
                        for e in enemies:
                            if e.is_alive():
                                # Reset fixing state
                                if hasattr(e, 'is_fixing'):
                                    e.is_fixing = False
                                
                                center_x = self.field_width / 2
                                center_y = self.field_height / 2
                                dx = center_x - e.x
                                dy = center_y - e.y
                                distance = math.sqrt(dx * dx + dy * dy)
                                if distance > 0:
                                    knockback_x = (dx / distance) * self.knockback_px
                                    knockback_y = (dy / distance) * self.knockback_px
                                    e.x += knockback_x
                                    e.y += knockback_y
                else:
                    # Remove from slot if not fixing
                    slot.remove_enemy(enemy)
                    # Reset fixing state if removing
                    if hasattr(enemy, 'is_fixing'):
                        enemy.is_fixing = False
        
        return dislodged
    
    def get_fixing_count(self):
        """Get number of slots with enemies fixing"""
        return sum(1 for slot in self.slots if slot.is_fixing())
    
    def draw(self, surface):
        """
        Draw line final - visual indicators
        
        Args:
            surface: pygame.Surface to draw on (this is the field surface, not screen)
        """
        # Draw field boundaries (visible walls on left and right)
        # These walls are CLOSE together (reduced area for ricochet)
        wall_thickness = 8
        wall_color = (100, 100, 150)  # Blue-gray walls
        
        # Left wall
        pygame.draw.rect(surface, wall_color, 
                        (0, 0, wall_thickness, self.field_height))
        
        # Right wall
        pygame.draw.rect(surface, wall_color, 
                        (self.field_width - wall_thickness, 0, 
                         wall_thickness, self.field_height))
        
        # Draw line final indicator (red line at bottom)
        pygame.draw.line(surface, (255, 0, 0), 
                        (0, self.line_y), 
                        (self.field_width, self.line_y), 3)
