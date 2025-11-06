# Arquitetura Modular - Deep Ricochet: Dungeons

## Visão Geral

A arquitetura foi refatorada para ser **modular, extensível e escalável**. Isso permite adicionar facilmente novos tipos de inimigos, projéteis e personagens sem modificar código existente.

---

## Estrutura de Pastas

```
2dGame/
├── core/                      # Sistemas core do jogo
│   ├── entities.py            # Classes base (Entity, HealthEntity)
│   ├── states.py              # Sistema de estados (GameState)
│   ├── game.py                # Game loop principal
│   └── config_manager.py      # Gerenciador de configurações JSON
│
├── player/                    # Sistema de player
│   └── player.py              # Player class
│
├── enemy/                     # Sistema de inimigos (extensível)
│   ├── base_enemy.py          # BaseEnemy (classe base)
│   ├── enemy_factory.py       # EnemyFactory (cria inimigos)
│   └── enemy.py               # Enemy (compatibilidade)
│
├── projectile/                # Sistema de projéteis (extensível)
│   ├── base_projectile.py    # BaseProjectile (classe base)
│   ├── projectile_factory.py  # ProjectileFactory (cria projéteis)
│   └── ball.py                # Ball (compatibilidade)
│
├── collision/                 # Sistema de colisão
│   └── collision.py           # Funções de colisão
│
└── assets/data/               # Configurações JSON
    ├── enemies/               # Configurações de inimigos
    ├── orbs/                  # Configurações de projéteis
    ├── arenas/                # Configurações de arenas
    └── phases/                # Configurações de fases
```

---

## Padrões de Design Utilizados

### 1. Factory Pattern

**EnemyFactory** e **ProjectileFactory** criam objetos a partir de configurações JSON ou programaticamente.

**Exemplo:**
```python
# Criar inimigo usando factory
enemy = enemy_factory.create_enemy("enemy_generic", x, y)

# Criar projétil usando factory
projectile = projectile_factory.create_projectile("orb_basic", x, y, angle)
```

### 2. Base Class Pattern

**BaseEnemy** e **BaseProjectile** são classes base que podem ser estendidas para criar novos tipos.

**Exemplo de extensão:**
```python
class FastEnemy(BaseEnemy):
    def update(self, dt, target_y=None):
        # Override para comportamento customizado
        super().update(dt, target_y)
        # Adicionar lógica específica
```

### 3. Configuration-Driven

Todas as entidades são configuráveis via JSON, permitindo balanceamento sem alterar código.

---

## Como Adicionar Novos Tipos

### Adicionar Novo Inimigo

1. **Criar arquivo JSON** em `assets/data/enemies/`:
```json
{
  "id": "enemy_fast",
  "hp": 15,
  "speed": 150,
  "size": 15,
  "fix_delay_ms": 400,
  "dot_contrib": 0.5,
  "damage": 1,
  "color": [255, 100, 100]
}
```

2. **O EnemyFactory carregará automaticamente** quando o jogo iniciar.

3. **Usar no código:**
```python
enemy = enemy_factory.create_enemy("enemy_fast", x, y)
```

### Adicionar Novo Projétil

1. **Criar arquivo JSON** em `assets/data/orbs/`:
```json
{
  "id": "orb_fire",
  "dano": 12,
  "vel": 800,
  "radius": 10,
  "restitution": 0.95,
  "bounce_max": 10,
  "knockback_px": 80,
  "color": [255, 100, 0]
}
```

2. **O ProjectileFactory carregará automaticamente**.

3. **Usar no código:**
```python
projectile = projectile_factory.create_projectile("orb_fire", x, y, angle)
```

### Adicionar Novo Personagem (Futuro)

1. Criar classe baseando-se em `Entity` ou `HealthEntity`
2. Implementar métodos `update()` e `draw()`
3. Registrar no sistema de factories se necessário

---

## Sistema de Estados

O jogo usa `GameState` enum para gerenciar estados:

- **MENU**: Menu inicial
- **RUNNING**: Jogo rodando
- **PAUSED**: Jogo pausado
- **GAME_OVER**: Game over

**Transições:**
- MENU → RUNNING: ENTER
- RUNNING → PAUSED: ESC
- PAUSED → RUNNING: ESC
- RUNNING → GAME_OVER: HP = 0
- GAME_OVER → RUNNING: ENTER (reset)

---

## Configurações JSON

### Estrutura de Inimigo

```json
{
  "id": "enemy_id",
  "hp": 30,
  "speed": 80,
  "size": 20,
  "fix_delay_ms": 600,
  "dot_contrib": 1.0,
  "damage": 1,
  "color": [255, 0, 0]
}
```

### Estrutura de Projétil

```json
{
  "id": "orb_id",
  "dano": 8,
  "vel": 620,
  "radius": 8,
  "restitution": 0.9,
  "bounce_max": 8,
  "knockback_px": 60,
  "color": [255, 255, 255],
  "return_speed": 10,
  "return_distance": 15
}
```

### Estrutura de Arena

```json
{
  "arena_id": "arena_id",
  "width": 1280,
  "height": 720,
  "line_final": {
    "slots_initial": 6,
    "slots_progression": [...],
    "fix_delay_ms": 900,
    "dot_per_slot": 2.0,
    "knockback_px": 60,
    "max_slots": 20
  }
}
```

---

## Benefícios da Arquitetura

1. **Extensibilidade**: Fácil adicionar novos tipos sem modificar código existente
2. **Manutenibilidade**: Código organizado e separado por responsabilidades
3. **Escalabilidade**: Preparado para crescimento do projeto
4. **Configurabilidade**: Balanceamento via JSON sem recompilar
5. **Testabilidade**: Classes isoladas e testáveis
6. **Reutilização**: Base classes podem ser estendidas

---

## Próximos Passos

1. ✅ Estrutura base modular
2. ✅ Sistema de estados
3. ✅ Factories para inimigos e projéteis
4. ⏳ Sistema de pickups (EXP/Moeda)
5. ⏳ Sistema de linha final
6. ⏳ HUD completo
7. ⏳ Sistema de waves

---

**Esta arquitetura garante que o projeto seja fácil de manter e escalar conforme novas features são adicionadas.**

