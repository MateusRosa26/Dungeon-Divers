"""
Projectile factory - creates projectiles from configuration
"""
import json
import os
from projectile.base_projectile import BaseProjectile


class ProjectileFactory:
    """Factory for creating projectiles from configuration"""
    
    def __init__(self, config_path=None):
        """
        Initialize factory
        
        Args:
            config_path: Path to directory containing projectile JSON files
        """
        self.configs = {}
        self.config_path = config_path or "assets/data/orbs"
        
        # Load configurations if path exists
        if os.path.exists(self.config_path):
            self._load_configs()
    
    def _load_configs(self):
        """Load projectile configurations from JSON files"""
        if not os.path.exists(self.config_path):
            return
        
        for filename in os.listdir(self.config_path):
            if filename.endswith(".json"):
                filepath = os.path.join(self.config_path, filename)
                try:
                    with open(filepath, 'r') as f:
                        config = json.load(f)
                        proj_id = config.get("id", filename.replace(".json", ""))
                        self.configs[proj_id] = config
                except Exception as e:
                    print(f"Error loading projectile config {filename}: {e}")
    
    def create_projectile(self, projectile_type, x, y, angle, config_override=None):
        """
        Create projectile from type
        
        Args:
            projectile_type: Projectile type identifier (e.g., "orb_basic")
            x: Starting x position
            y: Starting y position
            angle: Shooting angle in radians
            config_override: Optional dict to override config values
        
        Returns:
            BaseProjectile instance
        """
        # Get config
        config = self.configs.get(projectile_type, {}).copy()
        
        # Apply overrides
        if config_override:
            config.update(config_override)
        
        # If no config found, use defaults
        if not config:
            config = {"id": projectile_type}
        
        return BaseProjectile(x, y, angle, config)
    
    def register_config(self, proj_id, config):
        """Register projectile configuration programmatically"""
        self.configs[proj_id] = config
    
    def get_config(self, projectile_type):
        """Get configuration for projectile type"""
        return self.configs.get(projectile_type, {})

