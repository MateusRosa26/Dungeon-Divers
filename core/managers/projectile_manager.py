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
    
    def update_projectiles(self, projectiles, enemies, player_pos, dt, field_width, field_height):
        """
        Update all projectiles: movement, collisions, cleanup
        
        Args:
            projectiles: List of projectiles
            enemies: List of enemies (for collision detection)
            player_pos: Player position tuple (x, y)
            dt: Delta time
            field_width: Field width
            field_height: Field height
        
        Returns:
            List of enemies that were hit and died
        """
        enemies_killed = []
        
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
            
            # Remove collected projectiles
            if projectile.is_collected():
                projectiles.remove(projectile)
            
            # Remove projectiles that go way off field (safety measure)
            # Use field coordinates, not screen coordinates!
            margin = 200
            if (projectile.x < -margin or projectile.x > field_width + margin or
                projectile.y < -margin or projectile.y > field_height + margin):
                projectiles.remove(projectile)
        
        return enemies_killed

