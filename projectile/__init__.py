"""
Projectile system - extensible for multiple projectile types
"""
from projectile.base_projectile import BaseProjectile
from projectile.projectile_factory import ProjectileFactory

# Backward compatibility
from projectile.ball import Ball

__all__ = ['BaseProjectile', 'ProjectileFactory', 'Ball']
