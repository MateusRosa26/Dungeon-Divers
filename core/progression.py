"""
Progression system: EXP, Level Up, Pickups
"""
from pickup.pickup import Pickup, PickupType
from collision.collision import circle_circle_collision


class ProgressionSystem:
    """Manages player progression: EXP, level ups, and pickup collection"""
    
    def __init__(self):
        self.player_exp = 0  # Current EXP
        self.player_level = 1  # Current level
        self.exp_to_next_level = 100  # EXP needed for next level
        self.coins = 0  # Coins collected this run
        self.pickups = []  # List of active pickups
    
    def spawn_pickups_on_enemy_death(self, enemy_x, enemy_y):
        """
        Spawn EXP and Coin pickups when enemy dies
        
        Args:
            enemy_x, enemy_y: Position where enemy died
        """
        # Spawn EXP pickup
        exp_pickup = Pickup(enemy_x, enemy_y, PickupType.EXP, value=10)  # 10 EXP per enemy
        self.pickups.append(exp_pickup)
        
        # Spawn Coin pickup (slightly offset)
        coin_pickup = Pickup(enemy_x + 10, enemy_y, PickupType.COIN, value=1)  # 1 coin per enemy
        self.pickups.append(coin_pickup)
    
    def check_player_pickup_collision(self, player):
        """
        Check if player collides with any pickup and collect it
        
        Args:
            player: Player object
        
        Returns:
            dict: Contains 'level_up' (bool) if level up occurred
        """
        player_x, player_y = player.get_position()
        player_radius = player.radius
        
        level_up_occurred = False
        
        for pickup in self.pickups:
            if pickup.is_collected():
                continue
            
            pickup_x, pickup_y = pickup.get_position()
            
            # Check collision (circle-circle)
            if circle_circle_collision(player_x, player_y, player_radius,
                                      pickup_x, pickup_y, pickup.radius):
                # Collect pickup
                if pickup.pickup_type == PickupType.EXP:
                    level_up_occurred = self._collect_exp(pickup.value) or level_up_occurred
                elif pickup.pickup_type == PickupType.COIN:
                    self._collect_coin(pickup.value)
                
                pickup.collect()
        
        return {'level_up': level_up_occurred}
    
    def _collect_exp(self, amount):
        """
        Collect EXP and check for level up
        
        Returns:
            bool: True if level up occurred
        """
        self.player_exp += amount
        
        # Check if enough EXP for level up
        level_up_occurred = False
        while self.player_exp >= self.exp_to_next_level:
            self._level_up()
            level_up_occurred = True
        
        return level_up_occurred
    
    def _collect_coin(self, amount):
        """Collect coin"""
        self.coins += amount
    
    def _level_up(self):
        """Handle level up"""
        # Subtract EXP used
        self.player_exp -= self.exp_to_next_level
        
        # Increase level
        self.player_level += 1
        
        # Increase EXP requirement for next level (scaling)
        self.exp_to_next_level = int(100 * (1.2 ** (self.player_level - 1)))  # 20% increase per level
        
        print(f"Level Up! Now level {self.player_level}. Next level requires {self.exp_to_next_level} EXP")
    
    def apply_level_up_benefits(self, player):
        """
        Apply level up benefits to player (called after level up)
        
        Args:
            player: Player object to upgrade
        """
        # MVP-0: simple auto-upgrade - increase HP max
        if hasattr(player, 'max_health'):
            player.max_health += 10
            player.health = min(player.health + 10, player.max_health)
    
    def update_pickups(self, dt):
        """Update all pickups (lifetime, etc.)"""
        for pickup in self.pickups:
            pickup.update(dt)
        
        # Remove expired pickups
        self.pickups = [p for p in self.pickups if not p.is_expired() and not p.is_collected()]
    
    def get_pickups(self):
        """Get list of active pickups"""
        return self.pickups
    
    def reset(self):
        """Reset progression system"""
        self.player_exp = 0
        self.player_level = 1
        self.exp_to_next_level = 100
        self.coins = 0
        self.pickups.clear()

