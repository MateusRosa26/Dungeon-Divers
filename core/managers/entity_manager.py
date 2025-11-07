"""
Entity Manager - Coordinates all entity management (enemies, projectiles, player)
"""
from core.managers.enemy_manager import EnemyManager
from core.managers.projectile_manager import ProjectileManager
from core.managers.special_projectile_manager import SpecialProjectileManager


class EntityManager:
    """Coordinates management of all game entities"""
    
    def __init__(self, line_final, progression_system, projectile_handler):
        """
        Initialize entity manager
        
        Args:
            line_final: LineFinal system instance
            progression_system: ProgressionSystem instance
            projectile_handler: ProjectileHandler instance
        """
        self.enemy_manager = EnemyManager(line_final, progression_system)
        self.projectile_manager = ProjectileManager(line_final, projectile_handler)
        self.special_projectile_manager = SpecialProjectileManager(line_final, projectile_handler)
        self.line_final = line_final
    
    def update(self, enemies, projectiles, special_projectiles, player, dt, field_width, field_height, 
              projectile_attack_map=None, special_projectile_attack_map=None):
        """
        Update all entities
        
        Args:
            enemies: List of enemies
            projectiles: List of normal projectiles
            special_projectiles: List of special projectiles
            player: Player instance
            dt: Delta time
            field_width: Field width
            field_height: Field height
            projectile_attack_map: Dict mapping projectile_id to attack_id (optional)
            special_projectile_attack_map: Dict mapping special_projectile_id to attack_id (optional)
        
        Returns:
            dict with update results:
                - dead_enemies: List of enemies that died
                - enemies_killed_by_projectiles: List of enemies killed by projectiles
        """
        player_pos = player.get_position() if player else (0, 0)
        
        # Update enemies
        dead_enemies = self.enemy_manager.update_enemies(
            enemies, dt, field_width, field_height
        )
        
        # Track which enemies we've already handled
        handled_enemies = set()
        
        # Handle enemy deaths from update_enemies
        for enemy in dead_enemies:
            self.enemy_manager.handle_enemy_death(enemy)
            handled_enemies.add(id(enemy))
        
        # Get attack system from player if available
        attack_system = player.attack_system if player and hasattr(player, 'attack_system') else None
        
        # Store player context for projectile managers
        self.projectile_manager._player_context = player
        self.special_projectile_manager._player_context = player
        
        # Update normal projectiles
        enemies_killed_by_projectiles = self.projectile_manager.update_projectiles(
            projectiles, enemies, player_pos, dt, field_width, field_height,
            projectile_attack_map, attack_system
        )
        
        # Update special projectiles
        enemies_killed_by_special = self.special_projectile_manager.update_special_projectiles(
            special_projectiles, enemies, player_pos, dt, field_width, field_height,
            special_projectile_attack_map, attack_system
        )
        
        # Handle enemy deaths from normal projectiles (if not already handled)
        for enemy in enemies_killed_by_projectiles:
            if id(enemy) not in handled_enemies:
                self.enemy_manager.handle_enemy_death(enemy)
                handled_enemies.add(id(enemy))
        
        # Handle enemy deaths from special projectiles (if not already handled)
        for enemy in enemies_killed_by_special:
            if id(enemy) not in handled_enemies:
                self.enemy_manager.handle_enemy_death(enemy)
                handled_enemies.add(id(enemy))
        
        # Combine all enemies killed by projectiles
        all_enemies_killed_by_projectiles = enemies_killed_by_projectiles + [
            e for e in enemies_killed_by_special if id(e) not in {id(x) for x in enemies_killed_by_projectiles}
        ]
        
        # Combine all dead enemies
        all_dead_enemies = dead_enemies + [
            e for e in all_enemies_killed_by_projectiles if id(e) not in {id(x) for x in dead_enemies}
        ]
        
        return {
            'dead_enemies': all_dead_enemies,
            'enemies_killed_by_projectiles': all_enemies_killed_by_projectiles
        }
    
    def update_enemy_sizes(self, enemies, slot_size, scale_factor):
        """
        Update all enemy sizes based on current slot size (zoom out effect)
        
        Args:
            enemies: List of enemies
            slot_size: Current visual slot size
            scale_factor: Current scale factor
        """
        self.enemy_manager.update_enemy_sizes(enemies, slot_size, scale_factor)

