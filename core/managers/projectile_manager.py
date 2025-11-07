"""
Projectile Manager - Handles all projectile-related logic
"""
from core.projectile_handler import ProjectileHandler


class ProjectileManager:
    """Manages projectile updates, collisions, and lifecycle"""
    
    def __init__(self, line_final, projectile_handler):
        """
        Initialize projectile manager
        
        Args:
            line_final: LineFinal system instance
            projectile_handler: ProjectileHandler instance
        """
        self.line_final = line_final
        self.projectile_handler = projectile_handler
    
    def update_projectiles(self, projectiles, enemies, player_pos, dt, field_width, field_height, 
                          projectile_attack_map=None, attack_system=None):
        """
        Update all projectiles: movement, collisions, cleanup
        
        Args:
            projectiles: List of projectiles
            enemies: List of enemies (for collision detection)
            player_pos: Player position tuple (x, y)
            dt: Delta time
            field_width: Field width
            field_height: Field height
            projectile_attack_map: Dict mapping projectile_id to attack_id (optional)
            attack_system: AttackSystem instance to notify (optional)
        
        Returns:
            List of enemies that were hit and died
        """
        enemies_killed = []
        collected_projectiles = []
        removed_projectiles = []
        
        for projectile in projectiles[:]:  # Use slice to iterate over copy
            projectile.update(dt, player_pos)
            
            # Check wall collision and ricochet (only for active projectiles)
            if projectile.state == "active":
                # Check collision with walls (including line final)
                self.projectile_handler.check_wall_collision(projectile, field_width, field_height)
                
                # Check if projectile passed close to player
                self.projectile_handler.check_near_player(projectile, player_pos)
            
            # Check projectile-enemy collision
            if projectile.state == "active":
                hit_enemy, enemy_died = self.projectile_handler.check_enemy_collision(projectile, enemies)
                if hit_enemy:
                    # If enemy was fixing, dislodge it (before it self-destructs)
                    if hit_enemy.is_alive() and getattr(hit_enemy, 'is_fixing', False):
                        self.line_final.dislodge_enemy(hit_enemy)
                    
                    if enemy_died:
                        enemies_killed.append(hit_enemy)
            
            # Track collected projectiles
            if projectile.is_collected():
                collected_projectiles.append(projectile)
                projectiles.remove(projectile)
            
            # Track removed projectiles (out of bounds)
            margin = 200
            if (projectile.x < -margin or projectile.x > field_width + margin or
                projectile.y < -margin or projectile.y > field_height + margin):
                removed_projectiles.append(projectile)
                projectiles.remove(projectile)
        
        # Notify AttackSystem about collected/removed projectiles
        if attack_system and projectile_attack_map:
            for projectile in collected_projectiles + removed_projectiles:
                projectile_id = id(projectile)
                attack_id = projectile_attack_map.get(projectile_id)
                if attack_id:
                    attack_system.on_projectile_collected(attack_id)
                    # Remove from map
                    if projectile_id in projectile_attack_map:
                        del projectile_attack_map[projectile_id]
        
        return enemies_killed

