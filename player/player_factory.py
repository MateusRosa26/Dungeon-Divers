"""
Player factory - creates player characters from configuration
"""
import json
import os
from player.base_player import BasePlayer


class PlayerFactory:
    """Factory for creating player characters from configuration"""
    
    def __init__(self, config_path=None):
        """
        Initialize factory
        
        Args:
            config_path: Path to directory containing player JSON files
        """
        self.configs = {}
        self.config_path = config_path or "assets/data/characters"
        
        # Load configurations if path exists
        if os.path.exists(self.config_path):
            self._load_configs()
    
    def _load_configs(self):
        """Load player configurations from JSON files"""
        if not os.path.exists(self.config_path):
            return
        
        for filename in os.listdir(self.config_path):
            if filename.endswith(".json"):
                filepath = os.path.join(self.config_path, filename)
                try:
                    with open(filepath, 'r') as f:
                        config = json.load(f)
                        char_id = config.get("id", filename.replace(".json", ""))
                        self.configs[char_id] = config
                except Exception as e:
                    print(f"Error loading player config {filename}: {e}")
    
    def create_player(self, character_id, x=None, y=None, config_override=None):
        """
        Create player character from type
        
        Args:
            character_id: Character type identifier (e.g., "warrior", "mage")
            x: Starting x position (optional)
            y: Starting y position (optional)
            config_override: Optional dict to override config values
        
        Returns:
            BasePlayer instance
        """
        # Get config
        config = self.configs.get(character_id, {}).copy()
        
        # Apply overrides
        if config_override:
            config.update(config_override)
        
        # If no config found, use defaults
        if not config:
            config = {"id": character_id}
        
        # Create player (x and y will be set by Game if None)
        return BasePlayer(x or 0, y or 0, config)
    
    def register_config(self, char_id, config):
        """Register player configuration programmatically"""
        self.configs[char_id] = config
    
    def get_config(self, character_id):
        """Get configuration for character type"""
        return self.configs.get(character_id, {})
    
    def get_available_characters(self):
        """Get list of available character IDs"""
        return list(self.configs.keys())

