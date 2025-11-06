"""
Configuration manager - loads and manages game configurations from JSON
"""
import json
import os


class ConfigManager:
    """Manages game configurations from JSON files"""
    
    def __init__(self, data_path="assets/data"):
        """
        Initialize config manager
        
        Args:
            data_path: Path to data directory
        """
        self.data_path = data_path
        self.arenas = {}
        self.phases = {}
        
        # Load configurations
        self._load_arenas()
        self._load_phases()
    
    def _load_arenas(self):
        """Load arena configurations"""
        arenas_path = os.path.join(self.data_path, "arenas")
        if not os.path.exists(arenas_path):
            return
        
        for filename in os.listdir(arenas_path):
            if filename.endswith(".json"):
                filepath = os.path.join(arenas_path, filename)
                try:
                    with open(filepath, 'r') as f:
                        arena = json.load(f)
                        arena_id = arena.get("arena_id", filename.replace(".json", ""))
                        self.arenas[arena_id] = arena
                except Exception as e:
                    print(f"Error loading arena {filename}: {e}")
    
    def _load_phases(self):
        """Load phase configurations"""
        phases_path = os.path.join(self.data_path, "phases")
        if not os.path.exists(phases_path):
            return
        
        for filename in os.listdir(phases_path):
            if filename.endswith(".json"):
                filepath = os.path.join(phases_path, filename)
                try:
                    with open(filepath, 'r') as f:
                        phase = json.load(f)
                        phase_id = phase.get("phase_id", filename.replace(".json", ""))
                        self.phases[phase_id] = phase
                except Exception as e:
                    print(f"Error loading phase {filename}: {e}")
    
    def get_arena(self, arena_id):
        """Get arena configuration"""
        return self.arenas.get(arena_id)
    
    def get_phase(self, phase_id):
        """Get phase configuration"""
        return self.phases.get(phase_id)

