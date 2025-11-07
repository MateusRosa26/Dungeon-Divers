"""
Shooting Controller - Handles projectile shooting logic and buff application
Extracted from Game class to improve modularity
"""
import pygame
import math
from upgrade.special_projectile import SpecialProjectile


class ShootingController:
    """Manages projectile shooting, buff application, and attack coordination"""
    
    def __init__(self, projectile_factory):
        """
        Initialize shooting controller
        
        Args:
            projectile_factory: ProjectileFactory instance
        """
        self.projectile_factory = projectile_factory
    
    def shoot_all_attacks(self, player, mouse_x, mouse_y, projectile_attack_map):
        """
        Shoot projectiles from all available attacks
        
        Args:
            player: Player instance
            mouse_x, mouse_y: Target position in field coordinates
            projectile_attack_map: Dict to track projectile-attack mapping
        
        Returns:
            List of created projectiles
        """
        if player is None or not hasattr(player, 'attack_system'):
            return []
        
        player_x, player_y = player.get_position()
        projectiles = []
        
        # Try to shoot with ALL available attacks (each has its own cooldown)
        all_attacks = player.attack_system.get_all_attacks()
        for attack_id, attack in all_attacks.items():
            # Try to shoot with this attack
            projectile = player.attack_system.shoot(
                attack_id, player_x, player_y, mouse_x, mouse_y, self.projectile_factory
            )
            
            if projectile:
                # Store attack_id directly on projectile object FIRST (before any conversions)
                # This ensures the mapping persists even if projectile is converted
                projectile.attack_id = attack_id
                
                # Apply player buffs to projectile
                if hasattr(player, 'buffs'):
                    projectile = self._apply_buffs_to_projectile(projectile, player.buffs)
                
                # Track which attack created this projectile (for backward compatibility)
                projectile_id = id(projectile)
                projectile_attack_map[projectile_id] = attack_id
                projectiles.append(projectile)
        
        return projectiles
    
    def _apply_buffs_to_projectile(self, projectile, buffs):
        """
        Apply player buffs to projectile
        
        Args:
            projectile: Projectile instance
            buffs: Dict of player buffs
        
        Returns:
            Modified projectile (may be converted to SpecialProjectile)
        """
        # Apply pierce buff if available
        if buffs.get('pierce_enemies', False):
            projectile = self._apply_pierce_buff(projectile)
        
        # Apply damage multiplier
        if 'damage_multiplier' in buffs:
            multiplier = buffs['damage_multiplier']
            projectile.damage = int(projectile.damage * multiplier)
        
        return projectile
    
    def _apply_pierce_buff(self, projectile):
        """
        Apply pierce buff to projectile
        
        Args:
            projectile: Projectile instance
        
        Returns:
            Projectile with pierce (may be converted to SpecialProjectile)
        """
        # Convert to special projectile with pierce if not already special
        if not hasattr(projectile, 'special_behaviors') or not projectile.special_behaviors:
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
            return special_proj
        else:
            # Already special, just add pierce
            projectile.has_pierce = True
            projectile.pierce_count = 999
            projectile.pierce_remaining = 999
            return projectile
    
    @staticmethod
    def convert_mouse_to_field_coordinates(mouse_screen_x, mouse_screen_y, visual_scale, 
                                           visual_offset_x, visual_offset_y, line_final):
        """
        Convert mouse screen coordinates to field coordinates
        
        Args:
            mouse_screen_x, mouse_screen_y: Mouse position in screen space
            visual_scale: Current visual scale factor
            visual_offset_x, visual_offset_y: Visual offset
            line_final: LineFinal instance (fallback for offset)
        
        Returns:
            tuple (mouse_x, mouse_y) in field coordinates
        """
        # Convert from screen coordinates to visual field coordinates
        mouse_visual_x = mouse_screen_x - visual_offset_x
        mouse_visual_y = mouse_screen_y - visual_offset_y
        
        # Convert from visual field coordinates to logical field coordinates
        if visual_scale > 0:
            mouse_x = mouse_visual_x / visual_scale
            mouse_y = mouse_visual_y / visual_scale
        else:
            # Fallback if scale not set yet
            offset_x, offset_y = line_final.get_field_offset()
            mouse_x = mouse_screen_x - offset_x
            mouse_y = mouse_screen_y - offset_y
        
        return (mouse_x, mouse_y)

