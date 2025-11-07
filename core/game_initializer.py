"""
Game Initializer - Handles all game system initialization
Extracted from Game class to improve modularity and maintainability
"""
import pygame
from config.config import SCREEN_WIDTH, SCREEN_HEIGHT
from core.config_manager import ConfigManager
from core.input import InputHandler
from core.renderer import Renderer
from core.progression import ProgressionSystem
from core.projectile_handler import ProjectileHandler
from core.wave_manager import WaveManager
from core.managers.entity_manager import EntityManager
from player.player_factory import PlayerFactory
from projectile.projectile_factory import ProjectileFactory
from enemy.enemy_factory import EnemyFactory
from line_final.line_final import LineFinal
from upgrade.upgrade_manager import UpgradeManager
from upgrade.upgrade_menu import UpgradeMenu


class GameInitializer:
    """Handles initialization of all game systems"""
    
    @staticmethod
    def initialize_factories(config_manager):
        """
        Initialize all factories with default configurations
        
        Args:
            config_manager: ConfigManager instance
        
        Returns:
            dict with factories: {
                'projectile_factory': ProjectileFactory,
                'enemy_factory': EnemyFactory,
                'player_factory': PlayerFactory
            }
        """
        projectile_factory = ProjectileFactory()
        enemy_factory = EnemyFactory()
        player_factory = PlayerFactory()
        
        # Register default characters if none loaded
        available_characters = player_factory.get_available_characters()
        if not available_characters:
            player_factory.register_config("warrior", {
                "id": "warrior",
                "name": "Warrior",
                "speed": 5,
                "radius": 20,
                "color": [0, 100, 255],
                "max_health": 150,
                "fire_cooldown_ms": 450,
                "default_projectile_type": "orb_basic"
            })
            player_factory.register_config("mage", {
                "id": "mage",
                "name": "Mage",
                "speed": 7,
                "radius": 18,
                "color": [255, 100, 255],
                "max_health": 80,
                "fire_cooldown_ms": 350,
                "default_projectile_type": "orb_basic"
            })
        
        # Register default projectile if no config loaded
        if "orb_basic" not in projectile_factory.configs:
            projectile_factory.register_config("orb_basic", {
                "id": "orb_basic",
                "dano": 8,
                "vel": 620,
                "radius": 8,
                "restitution": 0.9,
                "bounce_max": 8,
                "knockback_px": 60
            })
        
        # Register default enemy if no config loaded
        if "enemy_generic" not in enemy_factory.configs:
            enemy_factory.register_config("enemy_generic", {
                "id": "enemy_generic",
                "hp": 30,
                "speed": 80,
                "size": 20,
                "fix_delay_ms": 600,
                "damage": 1
            })
        
        return {
            'projectile_factory': projectile_factory,
            'enemy_factory': enemy_factory,
            'player_factory': player_factory
        }
    
    @staticmethod
    def initialize_line_final(config_manager):
        """
        Initialize Line Final system
        
        Args:
            config_manager: ConfigManager instance
        
        Returns:
            LineFinal instance
        """
        arena_config = config_manager.get_arena("default_01")
        if arena_config and "line_final" in arena_config:
            line_config = arena_config["line_final"].copy()
            line_config["screen_width"] = SCREEN_WIDTH
            line_config["screen_height"] = SCREEN_HEIGHT
            # Use increased field size for better game pace
            if "field_width" not in line_config:
                line_config["field_width"] = 500  # Increased width
            if "field_height" not in line_config:
                line_config["field_height"] = 900  # Increased height for longer enemy travel time
            return LineFinal(line_config)
        else:
            # Default config if no arena loaded
            return LineFinal({
                "slots_initial": 6,
                "slots_progression": [
                    {"time_minutes": 0, "slots": 6},
                    {"time_minutes": 3, "slots": 9},
                    {"time_minutes": 6, "slots": 12},
                    {"time_minutes": 9, "slots": 15}
                ],
                "field_width": 500,  # Increased width
                "field_height": 900,  # Increased height for longer enemy travel time
                "screen_width": SCREEN_WIDTH,
                "screen_height": SCREEN_HEIGHT
            })
    
    @staticmethod
    def initialize_systems(screen, line_final, projectile_handler):
        """
        Initialize all game systems
        
        Args:
            screen: Pygame screen surface
            line_final: LineFinal instance
            projectile_handler: ProjectileHandler instance
        
        Returns:
            dict with systems: {
                'input_handler': InputHandler,
                'renderer': Renderer,
                'progression_system': ProgressionSystem,
                'entity_manager': EntityManager
            }
        """
        input_handler = InputHandler()
        renderer = Renderer(screen)
        progression_system = ProgressionSystem()
        entity_manager = EntityManager(
            line_final,
            progression_system,
            projectile_handler
        )
        
        return {
            'input_handler': input_handler,
            'renderer': renderer,
            'progression_system': progression_system,
            'entity_manager': entity_manager
        }
    
    @staticmethod
    def initialize_wave_manager(enemy_factory, line_final, config_manager):
        """
        Initialize Wave Manager
        
        Args:
            enemy_factory: EnemyFactory instance
            line_final: LineFinal instance
            config_manager: ConfigManager instance
        
        Returns:
            WaveManager instance
        """
        phase_config = config_manager.get_phase("generic_01")
        return WaveManager(enemy_factory, line_final, phase_config)
    
    @staticmethod
    def initialize_upgrade_system():
        """
        Initialize Upgrade System
        
        Returns:
            dict with: {
                'upgrade_manager': UpgradeManager,
                'upgrade_menu': UpgradeMenu
            }
        """
        upgrade_manager = UpgradeManager()
        upgrade_menu = UpgradeMenu(SCREEN_WIDTH, SCREEN_HEIGHT)
        
        return {
            'upgrade_manager': upgrade_manager,
            'upgrade_menu': upgrade_menu
        }

