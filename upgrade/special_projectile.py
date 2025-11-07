"""
Special projectile behaviors and extensions
"""
import math
import random
from projectile.base_projectile import BaseProjectile


class SpecialProjectile(BaseProjectile):
    """Extended projectile with special behaviors"""
    
    def __init__(self, x, y, angle, config=None, special_behaviors=None):
        """
        Initialize special projectile
        
        Args:
            x, y: Starting position
            angle: Shooting angle
            config: Base projectile config
            special_behaviors: Dict with special behavior configs
        """
        super().__init__(x, y, angle, config)
        
        self.special_behaviors = special_behaviors or {}
        
        # Initialize behavior states
        self.burn_stacks = {}  # {enemy_id: burn_time_remaining}
        self.freeze_stacks = {}  # {enemy_id: freeze_time_remaining}
        self.split_count = self.special_behaviors.get("split_count", 0)
        self.has_pierce = self.special_behaviors.get("pierce", False)
        self.pierce_count = self.special_behaviors.get("pierce_count", 1)
        self.pierce_remaining = self.pierce_count
        self.area_damage_radius = self.special_behaviors.get("area_damage_radius", 0)
        self.heal_chance = self.special_behaviors.get("heal_chance", 0.0)
        self.heal_amount = self.special_behaviors.get("heal_amount", 0)
    
    def on_enemy_hit(self, enemy, player=None):
        """
        Called when projectile hits an enemy
        
        Args:
            enemy: Enemy that was hit
            player: Player instance (for healing)
        
        Returns:
            bool: True if projectile should continue (pierce), False if should stop
        """
        enemy_id = id(enemy)
        
        # Apply burn effect
        if "burn" in self.special_behaviors:
            burn_duration = self.special_behaviors.get("burn_duration", 2.0)
            burn_damage = self.special_behaviors.get("burn_damage", 1)
            self.burn_stacks[enemy_id] = {
                "duration": burn_duration,
                "damage": burn_damage,
                "enemy": enemy
            }
        
        # Apply freeze effect
        if "freeze" in self.special_behaviors:
            freeze_duration = self.special_behaviors.get("freeze_duration", 1.0)
            freeze_slow = self.special_behaviors.get("freeze_slow", 0.5)  # 50% speed reduction
            self.freeze_stacks[enemy_id] = {
                "duration": freeze_duration,
                "slow": freeze_slow,
                "enemy": enemy
            }
            # Apply slow to enemy
            if hasattr(enemy, 'base_speed'):
                enemy.speed = enemy.base_speed * freeze_slow
            elif hasattr(enemy, 'speed'):
                enemy.speed *= freeze_slow
        
        # Apply heal to player
        if self.heal_chance > 0 and player:
            if random.random() < self.heal_chance:
                if hasattr(player, 'health') and hasattr(player, 'max_health'):
                    player.health = min(player.health + self.heal_amount, player.max_health)
        
        # Handle pierce
        if self.has_pierce and self.pierce_remaining > 0:
            self.pierce_remaining -= 1
            return self.pierce_remaining > 0
        
        return False
    
    def update_special_effects(self, dt, enemies):
        """
        Update special effects (burn, freeze)
        
        Args:
            dt: Delta time
            enemies: List of enemies
        """
        # Update burn effects
        if self.burn_stacks:
            to_remove = []
            for enemy_id, burn_data in self.burn_stacks.items():
                burn_data["duration"] -= dt
                if burn_data["duration"] <= 0:
                    to_remove.append(enemy_id)
                else:
                    # Apply burn damage
                    enemy = burn_data["enemy"]
                    if enemy and hasattr(enemy, 'take_damage'):
                        enemy.take_damage(burn_data["damage"] * dt)
            
            for enemy_id in to_remove:
                del self.burn_stacks[enemy_id]
        
        # Update freeze effects
        if self.freeze_stacks:
            to_remove = []
            for enemy_id, freeze_data in self.freeze_stacks.items():
                freeze_data["duration"] -= dt
                if freeze_data["duration"] <= 0:
                    to_remove.append(enemy_id)
                    # Restore enemy speed
                    enemy = freeze_data["enemy"]
                    if enemy and hasattr(enemy, 'base_speed'):
                        enemy.speed = enemy.base_speed
                    elif enemy and hasattr(enemy, 'speed'):
                        enemy.speed /= freeze_data["slow"]
            
            for enemy_id in to_remove:
                del self.freeze_stacks[enemy_id]
    
    def get_area_damage_enemies(self, hit_enemy, all_enemies, radius):
        """
        Get enemies within area damage radius
        
        Args:
            hit_enemy: Enemy that was directly hit
            all_enemies: List of all enemies
            radius: Area damage radius
        
        Returns:
            List of enemies in radius
        """
        if radius <= 0:
            return []
        
        hit_x, hit_y = hit_enemy.get_position()
        area_enemies = []
        
        for enemy in all_enemies:
            if enemy == hit_enemy or not enemy.is_alive():
                continue
            
            ex, ey = enemy.get_position()
            distance = math.sqrt((ex - hit_x) ** 2 + (ey - hit_y) ** 2)
            
            if distance <= radius:
                area_enemies.append(enemy)
        
        return area_enemies
    
    def should_split(self):
        """Check if projectile should split"""
        return self.split_count > 0
    
    def get_split_projectiles(self, projectile_factory, split_angle_spread=0.5):
        """
        Create split projectiles
        
        Args:
            projectile_factory: ProjectileFactory instance
            split_angle_spread: Angle spread for split projectiles
        
        Returns:
            List of new projectiles
        """
        if not self.should_split():
            return []
        
        split_projectiles = []
        base_angle = math.atan2(self.vy, self.vx)
        
        # Create split projectiles
        for i in range(self.split_count):
            # Calculate angle offset
            angle_offset = (i - self.split_count / 2) * split_angle_spread
            split_angle = base_angle + angle_offset
            
            # Create new projectile with same config but different angle
            split_proj = projectile_factory.create_projectile(
                self.projectile_type,
                self.x, self.y, split_angle,
                config_override={"color": self.color}
            )
            
            # Copy special behaviors but reduce split count
            if hasattr(split_proj, 'special_behaviors'):
                split_proj.special_behaviors = self.special_behaviors.copy()
                split_proj.special_behaviors["split_count"] = 0  # Prevent infinite splitting
            
            split_projectiles.append(split_proj)
        
        return split_projectiles

