# Managers Package

Este pacote contém os gerenciadores de entidades do jogo, organizados de forma modular.

## Estrutura

```
core/managers/
├── __init__.py              # Exports dos managers
├── entity_manager.py        # Coordena todos os managers
├── enemy_manager.py         # Gerencia lógica de inimigos
└── projectile_manager.py    # Gerencia lógica de projéteis
```

## Responsabilidades

### EntityManager
- Coordena atualização de todas as entidades
- Orquestra EnemyManager e ProjectileManager
- Retorna resultados consolidados

### EnemyManager
- Atualização de posições de inimigos
- Atribuição de slots para evitar overlap
- Detecção de colisão entre inimigos
- Gerenciamento de morte de inimigos
- Atualização de tamanhos (zoom out effect)

### ProjectileManager
- Atualização de projéteis
- Detecção de colisão com paredes
- Detecção de colisão com inimigos
- Limpeza de projéteis coletados/fora de campo

## Uso

```python
from core.managers import EntityManager

# Inicializar
entity_manager = EntityManager(line_final, progression_system, projectile_handler)

# Atualizar todas as entidades
results = entity_manager.update(enemies, projectiles, player, dt, field_width, field_height)

# Acessar resultados
dead_enemies = results['dead_enemies']
enemies_killed = results['enemies_killed_by_projectiles']
```

## Benefícios

- ✅ Código mais organizado e modular
- ✅ Fácil de testar cada componente isoladamente
- ✅ Fácil de adicionar novos tipos de entidades
- ✅ Separação clara de responsabilidades

