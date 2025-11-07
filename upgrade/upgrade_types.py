"""
Upgrade types and definitions
"""
from enum import Enum


class UpgradeType(Enum):
    """Types of upgrades"""
    NEW_PROJECTILE = "new_projectile"  # Adiciona novo projétil especial
    BUFF = "buff"  # Melhoria geral (dano, crítico, atravessar, etc.)


class Upgrade:
    """Represents a single upgrade option"""
    
    def __init__(self, upgrade_id, name, upgrade_type, description, config):
        """
        Initialize upgrade
        
        Args:
            upgrade_id: Unique identifier
            name: Display name
            upgrade_type: UpgradeType enum
            description: Description text
            config: Configuration dict with upgrade-specific data
        """
        self.upgrade_id = upgrade_id
        self.name = name
        self.upgrade_type = upgrade_type
        self.description = description
        self.config = config
    
    def apply(self, player, attack_system, projectile_factory):
        """
        Apply upgrade to player
        
        Args:
            player: BasePlayer instance
            attack_system: AttackSystem instance
            projectile_factory: ProjectileFactory instance
        """
        if self.upgrade_type == UpgradeType.NEW_PROJECTILE:
            self._apply_new_projectile(player, attack_system, projectile_factory)
        elif self.upgrade_type == UpgradeType.BUFF:
            self._apply_buff(player, attack_system)
    
    def _apply_new_projectile(self, player, attack_system, projectile_factory):
        """Apply new projectile upgrade"""
        # Get projectile config from upgrade config
        projectile_config = self.config.get("projectile", {})
        attack_config = self.config.get("attack", {})
        
        # Special behaviors can be in config root or in projectile_config
        special_behaviors = self.config.get("special_behaviors", {})
        if not special_behaviors:
            special_behaviors = projectile_config.get("special_behaviors", {})
        
        # Create attack ID from upgrade ID
        attack_id = f"upgrade_{self.upgrade_id}"
        
        # Create attack configuration
        attack_cfg = {
            "id": attack_id,
            "projectile_type": projectile_config.get("type", "orb_basic"),
            "cooldown_ms": attack_config.get("cooldown_ms", 500),
            "base_projectiles": attack_config.get("base_projectiles", attack_config.get("max_projectiles", 1)),
            "name": self.name,
            "projectile_color": projectile_config.get("color", None)
        }
        
        # Add special behaviors to attack config
        if special_behaviors:
            attack_cfg["special_behaviors"] = special_behaviors
        
        # Add attack to attack system
        attack_system.add_attack(attack_id, attack_cfg)
    
    def _apply_buff(self, player, attack_system):
        """Apply buff upgrade"""
        buff_type = self.config.get("buff_type")
        value = self.config.get("value", 0)
        
        if buff_type == "pierce_enemies":
            # Atravessar inimigos - adiciona flag ao player
            if not hasattr(player, 'buffs'):
                player.buffs = {}
            player.buffs['pierce_enemies'] = True
        
        elif buff_type == "damage_multiplier":
            # Multiplicador de dano
            if not hasattr(player, 'buffs'):
                player.buffs = {}
            if 'damage_multiplier' not in player.buffs:
                player.buffs['damage_multiplier'] = 1.0
            player.buffs['damage_multiplier'] += value
        
        elif buff_type == "crit_chance":
            # Chance de crítico
            if not hasattr(player, 'buffs'):
                player.buffs = {}
            if 'crit_chance' not in player.buffs:
                player.buffs['crit_chance'] = 0.0
            player.buffs['crit_chance'] += value
        
        elif buff_type == "attack_speed":
            # Reduzir cooldown de todos os ataques
            for attack in attack_system.get_all_attacks().values():
                attack.cooldown_ms = max(50, int(attack.cooldown_ms * (1.0 - value)))
        
        elif buff_type == "max_projectiles":
            # Aumentar limite de projéteis para todos os ataques
            for attack in attack_system.get_all_attacks().values():
                attack.max_projectiles += value
        
        elif buff_type == "health":
            # Aumentar HP
            if hasattr(player, 'max_health'):
                player.max_health += value
                player.health = min(player.health + value, player.max_health)
        
        elif buff_type == "speed":
            # Aumentar velocidade
            if hasattr(player, 'speed'):
                player.speed += value

