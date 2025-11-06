"""
Enemy factory - creates enemies from configuration
"""
import json
import os
from enemy.base_enemy import BaseEnemy


class EnemyFactory:
    """Factory for creating enemies from configuration"""
    
    def __init__(self, config_path=None):
        """
        Initialize factory
        
        Args:
            config_path: Path to directory containing enemy JSON files
        """
        self.configs = {}
        self.config_path = config_path or "assets/data/enemies"
        
        # Load configurations if path exists
        if os.path.exists(self.config_path):
            self._load_configs()
    
    def _load_configs(self):
        """Load enemy configurations from JSON files"""
        if not os.path.exists(self.config_path):
            return
        
        for filename in os.listdir(self.config_path):
            if filename.endswith(".json"):
                filepath = os.path.join(self.config_path, filename)
                try:
                    with open(filepath, 'r') as f:
                        config = json.load(f)
                        enemy_id = config.get("id", filename.replace(".json", ""))
                        self.configs[enemy_id] = config
                except Exception as e:
                    print(f"Error loading enemy config {filename}: {e}")
    
    def create_enemy(self, enemy_type, x, y, config_override=None):
        """
        Create enemy from type
        
        Args:
            enemy_type: Enemy type identifier (e.g., "enemy_generic")
            x: Starting x position
            y: Starting y position
            config_override: Optional dict to override config values
        
        Returns:
            BaseEnemy instance
        """
        # Get config
        config = self.configs.get(enemy_type, {}).copy()
        
        # Apply overrides
        if config_override:
            config.update(config_override)
        
        # If no config found, use defaults
        if not config:
            config = {"id": enemy_type}
        
        return BaseEnemy(x, y, config)
    
    def register_config(self, enemy_id, config):
        """Register enemy configuration programmatically"""
        self.configs[enemy_id] = config
    
    def get_config(self, enemy_type):
        """Get configuration for enemy type"""
        return self.configs.get(enemy_type, {})

