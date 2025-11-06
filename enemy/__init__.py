"""
Enemy system - extensible for multiple enemy types
"""
from enemy.base_enemy import BaseEnemy
from enemy.enemy_factory import EnemyFactory

# Backward compatibility
from enemy.enemy import Enemy

__all__ = ['BaseEnemy', 'EnemyFactory', 'Enemy']
