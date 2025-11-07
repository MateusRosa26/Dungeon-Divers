"""
Attack System - Manages multiple attacks for a player
"""
from player.attacks.attack import Attack


class AttackSystem:
    """Manages multiple attacks for a player character"""
    
    def __init__(self, attacks_config=None):
        """
        Initialize attack system
        
        Args:
            attacks_config: List of attack configurations or dict with attack_id: config
                Example:
                [
                    {
                        "id": "primary",
                        "projectile_type": "orb_basic",
                        "cooldown_ms": 450,
                        "max_projectiles": 1
                    }
                ]
                OR
                {
                    "primary": {
                        "projectile_type": "orb_basic",
                        "cooldown_ms": 450,
                        "max_projectiles": 1
                    }
                }
        """
        self.attacks = {}
        
        if attacks_config:
            self.load_attacks(attacks_config)
    
    def load_attacks(self, attacks_config):
        """
        Load attacks from configuration
        
        Args:
            attacks_config: List or dict of attack configurations
        """
        self.attacks.clear()
        
        if isinstance(attacks_config, list):
            # List format: [{"id": "primary", ...}, ...]
            for attack_config in attacks_config:
                attack_id = attack_config.get("id", f"attack_{len(self.attacks)}")
                self.attacks[attack_id] = Attack(attack_id, attack_config)
        elif isinstance(attacks_config, dict):
            # Dict format: {"primary": {...}, ...}
            for attack_id, attack_config in attacks_config.items():
                if isinstance(attack_config, dict):
                    self.attacks[attack_id] = Attack(attack_id, attack_config)
                else:
                    # If value is not a dict, treat as simple config
                    self.attacks[attack_id] = Attack(attack_id, {"projectile_type": attack_config})
    
    def add_attack(self, attack_id, config):
        """
        Add a new attack
        
        Args:
            attack_id: Unique identifier
            config: Attack configuration dict
        """
        self.attacks[attack_id] = Attack(attack_id, config)
    
    def get_attack(self, attack_id):
        """
        Get attack by ID
        
        Args:
            attack_id: Attack identifier
        
        Returns:
            Attack instance or None
        """
        return self.attacks.get(attack_id)
    
    def get_primary_attack(self):
        """
        Get primary attack (first attack or "primary" if exists)
        
        Returns:
            Attack instance or None
        """
        if "primary" in self.attacks:
            return self.attacks["primary"]
        elif len(self.attacks) > 0:
            # Return first attack
            return list(self.attacks.values())[0]
        return None
    
    def shoot(self, attack_id, player_x, player_y, target_x, target_y, projectile_factory):
        """
        Shoot using specified attack
        
        Args:
            attack_id: Attack identifier (None for primary)
            player_x, player_y: Player position
            target_x, target_y: Target position
            projectile_factory: ProjectileFactory instance
        
        Returns:
            Projectile instance or None
        """
        # Get attack
        if attack_id is None:
            attack = self.get_primary_attack()
        else:
            attack = self.get_attack(attack_id)
        
        if attack is None:
            return None
        
        # Shoot
        return attack.shoot(player_x, player_y, target_x, target_y, projectile_factory)
    
    def shoot_primary(self, player_x, player_y, target_x, target_y, projectile_factory):
        """
        Shoot using primary attack (convenience method)
        
        Args:
            player_x, player_y: Player position
            target_x, target_y: Target position
            projectile_factory: ProjectileFactory instance
        
        Returns:
            Projectile instance or None
        """
        return self.shoot(None, player_x, player_y, target_x, target_y, projectile_factory)
    
    def on_projectile_collected(self, attack_id=None):
        """
        Notify that a projectile was collected
        
        Args:
            attack_id: Attack identifier (None for all attacks)
        """
        if attack_id:
            attack = self.get_attack(attack_id)
            if attack:
                attack.on_projectile_collected()
        else:
            # Decrement from all attacks (in case we don't know which one)
            for attack in self.attacks.values():
                if attack.active_projectile_count > 0:
                    attack.on_projectile_collected()
                    break  # Only decrement one
    
    def on_projectile_removed(self, attack_id=None):
        """
        Notify that a projectile was removed
        
        Args:
            attack_id: Attack identifier (None for all attacks)
        """
        if attack_id:
            attack = self.get_attack(attack_id)
            if attack:
                attack.on_projectile_removed()
        else:
            # Decrement from all attacks (in case we don't know which one)
            for attack in self.attacks.values():
                if attack.active_projectile_count > 0:
                    attack.on_projectile_removed()
                    break  # Only decrement one
    
    def reset(self):
        """Reset all attacks"""
        for attack in self.attacks.values():
            attack.reset()
    
    def get_all_attacks(self):
        """Get all attacks"""
        return self.attacks
    
    def has_attacks(self):
        """Check if system has any attacks"""
        return len(self.attacks) > 0

