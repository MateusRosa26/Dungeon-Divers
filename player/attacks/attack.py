"""
Attack class - Represents a single attack type
"""
import pygame
import math


class Attack:
    """Represents a single attack with its own cooldown and projectile type"""
    
    def __init__(self, attack_id, config):
        """
        Initialize attack
        
        Args:
            attack_id: Unique identifier for this attack
            config: Dictionary with attack configuration:
                - projectile_type: Type of projectile to shoot
                - cooldown_ms: Cooldown in milliseconds
                - max_projectiles: Maximum active projectiles for this attack
                - name: Display name (optional)
        """
        self.attack_id = attack_id
        self.projectile_type = config.get("projectile_type", "orb_basic")
        self.cooldown_ms = config.get("cooldown_ms", 450)
        self.max_projectiles = config.get("max_projectiles", 1)
        self.name = config.get("name", attack_id)
        
        # Optional projectile color override
        projectile_color = config.get("projectile_color", None)
        if projectile_color:
            # Convert list to tuple if needed
            if isinstance(projectile_color, list):
                self.projectile_color = tuple(projectile_color)
            else:
                self.projectile_color = projectile_color
        else:
            self.projectile_color = None
        
        # State
        self.last_fire_time = 0
        self.active_projectile_count = 0
    
    def can_shoot(self, current_time):
        """
        Check if attack can be used (cooldown ready and under limit)
        
        Args:
            current_time: Current time in milliseconds
        
        Returns:
            bool: True if can shoot
        """
        # Check cooldown
        if current_time - self.last_fire_time < self.cooldown_ms:
            return False
        
        # Check projectile limit
        if self.active_projectile_count >= self.max_projectiles:
            return False
        
        return True
    
    def shoot(self, player_x, player_y, target_x, target_y, projectile_factory):
        """
        Shoot a projectile from this attack
        
        Args:
            player_x, player_y: Player position
            target_x, target_y: Target position (mouse)
            projectile_factory: ProjectileFactory instance
        
        Returns:
            Projectile instance or None if can't shoot
        """
        current_time = pygame.time.get_ticks()
        
        if not self.can_shoot(current_time):
            return None
        
        # Calculate angle from player to target
        dx = target_x - player_x
        dy = target_y - player_y
        
        # Check if target is too close (would cause division by zero)
        distance = math.sqrt(dx * dx + dy * dy)
        if distance < 1.0:
            # Target is exactly on player, shoot upward
            angle = -math.pi / 2
        else:
            angle = math.atan2(dy, dx)
        
        # Create projectile with optional color override
        config_override = None
        if self.projectile_color:
            config_override = {"color": self.projectile_color}
        
        projectile = projectile_factory.create_projectile(
            self.projectile_type,
            player_x, player_y, angle,
            config_override=config_override
        )
        
        # Update state
        self.last_fire_time = current_time
        self.active_projectile_count += 1
        
        return projectile
    
    def on_projectile_collected(self):
        """Called when a projectile from this attack is collected"""
        if self.active_projectile_count > 0:
            self.active_projectile_count -= 1
    
    def on_projectile_removed(self):
        """Called when a projectile from this attack is removed"""
        if self.active_projectile_count > 0:
            self.active_projectile_count -= 1
    
    def reset(self):
        """Reset attack state"""
        self.last_fire_time = 0
        self.active_projectile_count = 0

