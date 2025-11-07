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
                - base_projectiles: Number of projectiles this attack adds to the pool
                - max_projectiles: (legacy) Treated as base_projectiles if base_projectiles not set
                - is_special: Whether this attack creates special projectiles (default: False)
                - name: Display name (optional)
        """
        self.attack_id = attack_id
        self.projectile_type = config.get("projectile_type", "orb_basic")
        self.cooldown_ms = config.get("cooldown_ms", 450)
        
        # New system: base_projectiles defines how many projectiles this attack contributes
        # Legacy support: if max_projectiles is set but not base_projectiles, use max_projectiles
        self.base_projectiles = config.get("base_projectiles", config.get("max_projectiles", 1))
        self.max_projectiles = self.base_projectiles  # Keep for backward compatibility
        
        self.name = config.get("name", attack_id)
        
        # Determine if this is a special projectile attack
        # Special projectiles have their own separate limit system
        self.is_special = config.get("is_special", False)
        # Auto-detect: if special_behaviors is present, it's a special projectile
        if config.get("special_behaviors"):
            self.is_special = True
        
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
        
        # Special behaviors for projectiles
        self.special_behaviors = config.get("special_behaviors", None)
        
        # State - separate counters for normal and special projectiles
        self.last_fire_time = 0
        self.active_projectile_count = 0  # For normal projectiles
        self.active_special_projectile_count = 0  # For special projectiles
    
    def can_shoot(self, current_time, total_active_projectiles=None, total_max_projectiles=None):
        """
        Check if attack can be used (cooldown ready and under global limit)
        
        Args:
            current_time: Current time in milliseconds
            total_active_projectiles: Total projectiles active across all attacks (optional)
            total_max_projectiles: Total max projectiles allowed (optional)
        
        Returns:
            bool: True if can shoot
        """
        # Check cooldown
        if current_time - self.last_fire_time < self.cooldown_ms:
            return False
        
        # PRIMARY CHECK: ALWAYS check individual attack limit FIRST (most important)
        # This prevents infinite shooting even if global limits are wrong
        if self.is_special:
            if self.active_special_projectile_count >= self.base_projectiles:
                return False
        else:
            if self.active_projectile_count >= self.base_projectiles:
                return False
        
        # SECONDARY CHECK: Check global projectile limit if provided (new system)
        if total_active_projectiles is not None and total_max_projectiles is not None:
            if total_max_projectiles > 0 and total_active_projectiles >= total_max_projectiles:
                return False
        
        return True
    
    def shoot(self, player_x, player_y, target_x, target_y, projectile_factory, 
              total_active_projectiles=None, total_max_projectiles=None):
        """
        Shoot a projectile from this attack
        
        Args:
            player_x, player_y: Player position
            target_x, target_y: Target position (mouse)
            projectile_factory: ProjectileFactory instance
            total_active_projectiles: Total projectiles active across all attacks (optional)
            total_max_projectiles: Total max projectiles allowed (optional)
        
        Returns:
            Projectile instance or None if can't shoot
        """
        current_time = pygame.time.get_ticks()
        
        if not self.can_shoot(current_time, total_active_projectiles, total_max_projectiles):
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
        
        # Check if this attack has special behaviors
        special_behaviors = getattr(self, 'special_behaviors', None)
        
        # Create projectile
        projectile = projectile_factory.create_projectile(
            self.projectile_type,
            player_x, player_y, angle,
            config_override=config_override
        )
        
        # Apply special behaviors if available
        if special_behaviors:
            from upgrade.special_projectile import SpecialProjectile
            # Get base config and apply color override if needed
            base_config = projectile_factory.get_config(self.projectile_type).copy() if projectile_factory.get_config(self.projectile_type) else {}
            if config_override:
                base_config.update(config_override)
            
            # Convert to SpecialProjectile
            special_proj = SpecialProjectile(
                player_x, player_y, angle,
                config=base_config,
                special_behaviors=special_behaviors
            )
            
            # Copy any remaining attributes from regular projectile (in case SpecialProjectile didn't copy everything)
            special_proj.projectile_type = projectile.projectile_type
            special_proj.damage = projectile.damage
            special_proj.speed = projectile.speed
            special_proj.radius = projectile.radius
            # Use color from projectile (which may have been overridden)
            special_proj.color = projectile.color
            special_proj.vx = projectile.vx
            special_proj.vy = projectile.vy
            special_proj.restitution = projectile.restitution
            special_proj.max_bounces = projectile.max_bounces
            special_proj.knockback_px = projectile.knockback_px
            special_proj.return_speed = projectile.return_speed
            special_proj.return_distance = projectile.return_distance
            special_proj.state = projectile.state
            special_proj.bounce_count = projectile.bounce_count
            special_proj.lifetime = projectile.lifetime
            special_proj.min_distance_from_player = projectile.min_distance_from_player
            special_proj.hit_enemies = projectile.hit_enemies.copy() if hasattr(projectile.hit_enemies, 'copy') else projectile.hit_enemies
            special_proj.last_hit_time = projectile.last_hit_time
            special_proj.hit_cooldown = projectile.hit_cooldown
            
            projectile = special_proj
        
        # Update state - increment correct counter based on projectile type
        self.last_fire_time = current_time
        
        # Check if the created projectile is special
        is_special_projectile = hasattr(projectile, 'special_behaviors') and projectile.special_behaviors
        
        # CRITICAL: Use attack.is_special as PRIMARY source of truth
        # If attack is marked as special, ALWAYS increment special counter
        # Only use projectile.special_behaviors as fallback for attacks that aren't marked special
        if self.is_special:
            # Attack is special - ALWAYS increment special counter
            # SAFETY CHECK: Don't increment if already at limit
            if self.active_special_projectile_count >= self.base_projectiles:
                return None
            self.active_special_projectile_count += 1
        elif is_special_projectile:
            # Attack is normal but projectile has special behaviors (e.g., pierce buff)
            # SAFETY CHECK: Don't increment if already at limit
            if self.active_special_projectile_count >= self.base_projectiles:
                return None
            self.active_special_projectile_count += 1
        else:
            # Normal projectile from normal attack
            # SAFETY CHECK: Don't increment if already at limit
            if self.active_projectile_count >= self.base_projectiles:
                return None
            self.active_projectile_count += 1
        
        return projectile
    
    def on_projectile_collected(self):
        """Called when a normal projectile from this attack is collected"""
        if self.active_projectile_count > 0:
            self.active_projectile_count -= 1
    
    def on_projectile_removed(self):
        """Called when a normal projectile from this attack is removed"""
        if self.active_projectile_count > 0:
            self.active_projectile_count -= 1
    
    def on_special_projectile_collected(self):
        """Called when a special projectile from this attack is collected"""
        if self.active_special_projectile_count > 0:
            self.active_special_projectile_count -= 1
    
    def on_special_projectile_removed(self):
        """Called when a special projectile from this attack is removed"""
        if self.active_special_projectile_count > 0:
            self.active_special_projectile_count -= 1
    
    def reset(self):
        """Reset attack state"""
        self.last_fire_time = 0
        self.active_projectile_count = 0
        self.active_special_projectile_count = 0

