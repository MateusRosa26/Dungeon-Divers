"""
Projectile collision and physics handling
"""
import math
import random
from collision.collision import circle_circle_collision


class ProjectileHandler:
    """Handles projectile collisions, ricochets, and return logic"""
    
    def __init__(self, line_final):
        """
        Initialize projectile handler
        
        Args:
            line_final: LineFinal system instance
        """
        self.line_final = line_final
    
    def check_wall_collision(self, projectile, field_width, field_height):
        """
        Check wall collisions - line final (bottom) triggers return, others just ricochet
        
        Args:
            projectile: Projectile to check
            field_width, field_height: Field dimensions
        
        Returns:
            bool: True if collision occurred
        """
        line_y = self.line_final.line_y
        line_final_thickness = 5  # Thickness of line final
        
        collision_occurred = False
        
        # Check left wall collision (ricochet only)
        if projectile.x - projectile.radius <= 0:
            projectile.x = projectile.radius
            projectile.vx = -projectile.vx
            projectile.on_wall_bounce()
            collision_occurred = True
        
        # Check right wall collision (ricochet only)
        elif projectile.x + projectile.radius >= field_width:
            projectile.x = field_width - projectile.radius
            projectile.vx = -projectile.vx
            projectile.on_wall_bounce()
            collision_occurred = True
        
        # Check top wall collision (ricochet only)
        if projectile.y - projectile.radius <= 0:
            projectile.y = projectile.radius
            projectile.vy = -projectile.vy
            projectile.on_wall_bounce()
            collision_occurred = True
        
        # Check line final collision (bottom - triggers return!)
        if projectile.y + projectile.radius >= line_y:
            projectile.y = line_y - projectile.radius
            projectile.vy = -projectile.vy
            # Line final hit - start returning to player
            projectile.start_return()
            collision_occurred = True
        
        return collision_occurred
    
    def check_near_player(self, projectile, player_pos):
        """
        Check if projectile passed close to player - if so, start returning
        
        Projectile returns when it passes within close proximity to player
        BUT only if it has traveled away from the player first (not just created)
        
        Args:
            projectile: Projectile to check
            player_pos: (x, y) tuple of player position
        """
        if projectile.state != "active":
            return
        
        # Ignore if projectile was just created (less than 0.1 seconds old)
        # This prevents instant return when projectile spawns at player position
        if projectile.lifetime < 0.1:
            return
        
        player_x, player_y = player_pos
        proj_x, proj_y = projectile.get_position()
        
        # Calculate distance to player
        dx = player_x - proj_x
        dy = player_y - proj_y
        distance = math.sqrt(dx * dx + dy * dy)
        
        # Update minimum distance (track if projectile has traveled away)
        if distance < projectile.min_distance_from_player:
            projectile.min_distance_from_player = distance
        
        # Check if projectile has traveled away from player first
        # Only return if it was further away and now is coming back
        has_traveled_away = projectile.min_distance_from_player < distance * 0.8
        # Or if it's been alive long enough (more than 0.5 seconds)
        has_been_alive_long = projectile.lifetime > 0.5
        
        # Check if projectile is very close to player (reduced threshold)
        proximity_threshold = projectile.return_distance * 1.5  # Only detect when close
        
        if distance < proximity_threshold:
            # Calculate direction vector from projectile to player
            if distance > 0:
                norm_x = dx / distance
                norm_y = dy / distance
            else:
                # Projectile is exactly on player - only return if it has traveled
                if has_traveled_away or has_been_alive_long:
                    projectile.start_return()
                return
            
            # Check if projectile velocity is moving toward or away from player
            # Dot product: positive = toward, negative = away
            velocity_dot = (norm_x * projectile.vx + norm_y * projectile.vy)
            
            # Only return if:
            # 1. Projectile has traveled away from player first, AND
            # 2. It's now coming back (moving toward player) or very close
            if (has_traveled_away or has_been_alive_long):
                # Reduced return distance - only return when very close
                if distance < projectile.return_distance:
                    # Within return distance - return if it has traveled away
                    projectile.start_return()
                elif distance < proximity_threshold and velocity_dot > 0:
                    # Close and moving TOWARD player (coming back) - return
                    projectile.start_return()
    
    def check_enemy_collision(self, projectile, enemies, player=None):
        """
        Check if projectile collides with any enemy - ricochet and prevent multiple hits
        
        Args:
            projectile: Projectile to check
            enemies: List of enemies
            player: Player instance (for special behaviors)
        
        Returns:
            tuple: (hit_enemy, enemy_died) or (None, False) if no collision
        """
        proj_x, proj_y = projectile.get_position()
        
        # Check cooldown (prevent multiple hits in rapid succession)
        if projectile.lifetime - projectile.last_hit_time < projectile.hit_cooldown:
            return None, False
        
        for enemy in enemies:
            if not enemy.is_alive():
                continue
            
            # Skip if already hit this enemy
            if id(enemy) in projectile.hit_enemies:
                continue
            
            enemy_x, enemy_y = enemy.get_position()
            
            # Check collision
            if circle_circle_collision(proj_x, proj_y, projectile.radius,
                                      enemy_x, enemy_y, enemy.radius):
                # Check if projectile has special behaviors
                is_special = hasattr(projectile, 'special_behaviors') and projectile.special_behaviors
                
                # Handle special projectile behaviors
                if is_special:
                    # Call special projectile's on_enemy_hit
                    should_continue = projectile.on_enemy_hit(enemy, player)
                    
                    # Apply area damage if applicable
                    if hasattr(projectile, 'area_damage_radius') and projectile.area_damage_radius > 0:
                        area_enemies = projectile.get_area_damage_enemies(enemy, enemies, projectile.area_damage_radius)
                        for area_enemy in area_enemies:
                            if id(area_enemy) not in projectile.hit_enemies:
                                area_enemy.take_damage(projectile.damage * 0.5)  # 50% damage to area
                                projectile.hit_enemies.add(id(area_enemy))
                    
                    # If pierce, don't ricochet and continue
                    if should_continue:
                        # Mark enemy as hit but continue
                        projectile.hit_enemies.add(id(enemy))
                        projectile.last_hit_time = projectile.lifetime
                        
                        # Calculate final damage (apply crit chance if player has buff)
                        final_damage = projectile.damage
                        if player and hasattr(player, 'buffs') and 'crit_chance' in player.buffs:
                            if random.random() < player.buffs['crit_chance']:
                                final_damage = int(final_damage * 2)  # Double damage on crit
                        
                        enemy_died = enemy.take_damage(final_damage)
                        # Don't ricochet, continue through
                        return enemy, enemy_died
                
                # Mark enemy as hit (prevent multiple hits)
                projectile.hit_enemies.add(id(enemy))
                projectile.last_hit_time = projectile.lifetime
                
                # Calculate final damage (apply crit chance if player has buff)
                final_damage = projectile.damage
                if player and hasattr(player, 'buffs') and 'crit_chance' in player.buffs:
                    if random.random() < player.buffs['crit_chance']:
                        final_damage = int(final_damage * 2)  # Double damage on crit
                
                # Deal damage to enemy (only once!)
                enemy_died = enemy.take_damage(final_damage)
                
                # RICOCHET from enemy (don't return, just bounce)
                self._ricochet_projectile_from_enemy(projectile, enemy_x, enemy_y, enemy.radius)
                
                # Return hit enemy and whether it died
                return enemy, enemy_died
        
        return None, False
    
    def _ricochet_projectile_from_enemy(self, projectile, enemy_x, enemy_y, enemy_radius):
        """
        Make projectile ricochet from enemy (reflect velocity)
        
        Args:
            projectile: Projectile to ricochet
            enemy_x, enemy_y: Enemy position
            enemy_radius: Enemy radius
        """
        proj_x, proj_y = projectile.get_position()
        
        # Calculate collision normal (direction from enemy center to projectile)
        dx = proj_x - enemy_x
        dy = proj_y - enemy_y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance == 0:
            # Projectile exactly on enemy center - use default direction
            dx, dy = 1, 0
        
        # Normalize collision normal
        normal_x = dx / distance
        normal_y = dy / distance
        
        # Reflect velocity using reflection formula: R = V - 2(V·N)N
        # Where V is velocity, N is normal
        dot_product = projectile.vx * normal_x + projectile.vy * normal_y
        projectile.vx = projectile.vx - 2 * dot_product * normal_x
        projectile.vy = projectile.vy - 2 * dot_product * normal_y
        
        # Normalize velocity to maintain constant speed (no deceleration)
        # Calculate current speed magnitude
        current_speed = math.sqrt(projectile.vx * projectile.vx + projectile.vy * projectile.vy)
        if current_speed > 0:
            # Normalize to original speed to maintain constant velocity
            speed_ratio = projectile.speed / current_speed
            projectile.vx *= speed_ratio
            projectile.vy *= speed_ratio
        
        # Move projectile outside enemy to prevent immediate re-collision
        # Position projectile at edge of enemy + projectile radius
        overlap = (projectile.radius + enemy_radius) - distance
        if overlap > 0:
            # Push projectile out
            push_x = normal_x * (overlap + 1)  # +1 for safety margin
            push_y = normal_y * (overlap + 1)
            projectile.x += push_x
            projectile.y += push_y

