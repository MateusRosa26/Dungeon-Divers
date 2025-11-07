"""
Upgrade Manager - Manages available and applied upgrades
"""
import json
import os
import random
from upgrade.upgrade_types import Upgrade, UpgradeType


class UpgradeManager:
    """Manages upgrades: loading, selection, and application"""
    
    def __init__(self, config_path=None):
        """
        Initialize upgrade manager
        
        Args:
            config_path: Path to directory containing upgrade JSON files
        """
        self.config_path = config_path or "assets/data/upgrades"
        self.available_upgrades = {}  # All loaded upgrades
        self.applied_upgrades = []  # Upgrades applied this run
        
        # Load upgrades if path exists
        if os.path.exists(self.config_path):
            self._load_upgrades()
    
    def _load_upgrades(self):
        """Load all upgrades from JSON files"""
        if not os.path.exists(self.config_path):
            return
        
        for filename in os.listdir(self.config_path):
            if filename.endswith(".json"):
                filepath = os.path.join(self.config_path, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        upgrades_data = json.load(f)
                        
                        # Support both single upgrade and list of upgrades
                        if isinstance(upgrades_data, list):
                            for upgrade_data in upgrades_data:
                                self._register_upgrade(upgrade_data)
                        else:
                            self._register_upgrade(upgrades_data)
                except Exception as e:
                    print(f"Error loading upgrade config {filename}: {e}")
    
    def _register_upgrade(self, upgrade_data):
        """Register a single upgrade"""
        upgrade_id = upgrade_data.get("id")
        if not upgrade_id:
            return
        
        upgrade_type_str = upgrade_data.get("type", "buff")
        try:
            upgrade_type = UpgradeType(upgrade_type_str)
        except ValueError:
            print(f"Invalid upgrade type: {upgrade_type_str}")
            return
        
        upgrade = Upgrade(
            upgrade_id=upgrade_id,
            name=upgrade_data.get("name", upgrade_id),
            upgrade_type=upgrade_type,
            description=upgrade_data.get("description", ""),
            config=upgrade_data.get("config", {})
        )
        
        self.available_upgrades[upgrade_id] = upgrade
    
    def get_random_upgrades(self, count=3, exclude_applied=True):
        """
        Get random upgrades for selection
        
        Args:
            count: Number of upgrades to return
            exclude_applied: If True, exclude already applied upgrades
        
        Returns:
            List of Upgrade instances
        """
        # Filter available upgrades
        candidates = list(self.available_upgrades.values())
        
        if exclude_applied:
            applied_ids = {upg.upgrade_id for upg in self.applied_upgrades}
            candidates = [upg for upg in candidates if upg.upgrade_id not in applied_ids]
        
        # If not enough candidates, allow duplicates
        if len(candidates) < count:
            candidates = list(self.available_upgrades.values())
        
        # Select random upgrades
        selected = random.sample(candidates, min(count, len(candidates)))
        return selected
    
    def apply_upgrade(self, upgrade, player, attack_system, projectile_factory):
        """
        Apply an upgrade
        
        Args:
            upgrade: Upgrade instance
            player: BasePlayer instance
            attack_system: AttackSystem instance
            projectile_factory: ProjectileFactory instance
        """
        upgrade.apply(player, attack_system, projectile_factory)
        self.applied_upgrades.append(upgrade)
    
    def get_applied_upgrades(self):
        """Get list of applied upgrades"""
        return self.applied_upgrades.copy()
    
    def has_upgrade(self, upgrade_id):
        """Check if upgrade has been applied"""
        return any(upg.upgrade_id == upgrade_id for upg in self.applied_upgrades)
    
    def reset(self):
        """Reset for new run"""
        self.applied_upgrades.clear()

