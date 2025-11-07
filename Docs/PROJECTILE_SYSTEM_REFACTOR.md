# Refatoração do Sistema de Projéteis

## Problema Identificado

O sistema anterior tinha um problema grave onde projéteis normais e especiais eram contados juntos, causando:

1. **Contagem incorreta**: O sistema mostrava 5 projéteis ativos quando na verdade só havia 4
2. **Ice Bolt duplicado**: O Ice Bolt estava criando 2 projéteis quando deveria criar apenas 1
3. **Limites compartilhados**: Projéteis normais e especiais competiam pelo mesmo limite, impedindo o jogador de usar ambos ao mesmo tempo

## Solução Implementada

### 1. Separação de Sistemas

Criamos **dois sistemas independentes** de gerenciamento de projéteis:

- **ProjectileManager**: Gerencia projéteis normais (orbs básicos)
- **SpecialProjectileManager**: Gerencia projéteis especiais (ice bolt, fire orb, etc.)

### 2. Limites Separados

Cada tipo de projétil agora tem seu próprio limite:

```
Normal Projectiles: 4/4
Special Projectiles: 2/2
```

Isso significa que o jogador pode ter:
- Até 4 projéteis normais ativos simultaneamente
- Até 2 projéteis especiais ativos simultaneamente
- **Total**: Até 6 projéteis na tela ao mesmo tempo (4 normais + 2 especiais)

### 3. Modificações por Arquivo

#### `player/attacks/attack.py`
- Adicionado flag `is_special` para identificar ataques especiais
- Adicionados contadores separados:
  - `active_projectile_count`: Para projéteis normais
  - `active_special_projectile_count`: Para projéteis especiais
- Métodos novos:
  - `on_special_projectile_collected()`
  - `on_special_projectile_removed()`

#### `player/attacks/attack_system.py`
- Métodos novos para contadores separados:
  - `get_total_max_special_projectiles()`
  - `get_total_active_special_projectiles()`
  - `on_special_projectile_collected()`
  - `on_special_projectile_removed()`
- Método `shoot()` atualizado para usar limites corretos baseado no tipo de ataque

#### `core/managers/special_projectile_manager.py` (NOVO)
- Gerenciador dedicado para projéteis especiais
- Mesma estrutura que ProjectileManager mas para projéteis especiais
- Notifica o AttackSystem sobre coleta/remoção de projéteis especiais

#### `core/managers/entity_manager.py`
- Atualizado para gerenciar ambas as listas de projéteis
- Método `update()` agora recebe:
  - `projectiles`: Lista de projéteis normais
  - `special_projectiles`: Lista de projéteis especiais
  - `projectile_attack_map`: Mapeamento para projéteis normais
  - `special_projectile_attack_map`: Mapeamento para projéteis especiais

#### `core/game.py`
- Adicionada lista `self.special_projectiles`
- Adicionado mapeamento `self.special_projectile_attack_map`
- Método `_handle_mouse_shoot()` atualizado para:
  - Detectar se o projétil criado é especial
  - Adicionar à lista correta (normal ou especial)
  - Usar o mapeamento correto
- Debug prints atualizados para mostrar contadores separados
- Método `reset_game()` atualizado para limpar ambas as listas

#### `core/renderer.py`
- HUD atualizado para mostrar:
  - "Normal Projectiles: X/Y" em verde
  - "Special Projectiles: X/Y" em roxo
  - Lista de ataques com tags [N] (normal) ou [S] (especial)

## Como Funciona Agora

### Fluxo de Disparo

1. Jogador clica para atirar
2. `AttackSystem.shoot()` é chamado para cada ataque disponível
3. Sistema verifica se o ataque é especial (`attack.is_special`)
4. Usa o limite correto:
   - Se normal: verifica `total_active_projectiles` vs `total_max_projectiles`
   - Se especial: verifica `total_active_special_projectiles` vs `total_max_special_projectiles`
5. Cria o projétil se houver espaço no limite
6. Adiciona à lista correta:
   - Normal → `self.projectiles`
   - Especial → `self.special_projectiles`

### Fluxo de Atualização

1. `EntityManager.update()` é chamado com ambas as listas
2. `ProjectileManager` atualiza projéteis normais
3. `SpecialProjectileManager` atualiza projéteis especiais
4. Ambos notificam `AttackSystem` quando projéteis são coletados/removidos
5. Contadores são decrementados nos ataques corretos

### Buffs do Jogador

Os buffs (pierce, damage multiplier, crit chance) são aplicados aos projéteis **independentemente do tipo**:

- **Pierce**: Converte projéteis normais em especiais com comportamento de atravessar
- **Damage Multiplier**: Aumenta o dano de todos os projéteis
- **Crit Chance**: Aplica chance de crítico a todos os projéteis

## Benefícios

1. ✅ **Contagem correta**: Cada tipo de projétil é contado separadamente
2. ✅ **Sem duplicação**: Ice Bolt e Fire Orb criam exatamente 1 projétil cada
3. ✅ **Limites independentes**: Jogador pode usar projéteis normais E especiais ao mesmo tempo
4. ✅ **Escalabilidade**: Fácil adicionar novos tipos de projéteis especiais
5. ✅ **Debug melhorado**: HUD mostra claramente quantos projéteis de cada tipo estão ativos

## Testes Recomendados

1. ✅ Iniciar jogo e verificar contadores no HUD
2. ✅ Pegar upgrade "Ice Bolt" e verificar que cria apenas 1 projétil
3. ✅ Pegar upgrade "Fire Orb" e verificar que cria apenas 1 projétil
4. ✅ Verificar que projéteis normais e especiais não interferem nos limites um do outro
5. ✅ Verificar que buffs (pierce, damage) funcionam em ambos os tipos

## Configuração de Upgrades

Para criar um novo projétil especial, use o formato:

```json
{
  "id": "my_special_projectile",
  "name": "My Special Projectile",
  "type": "new_projectile",
  "description": "Does something special",
  "config": {
    "projectile": {
      "type": "orb_basic",
      "color": [255, 0, 0]
    },
    "attack": {
      "cooldown_ms": 500,
      "base_projectiles": 1
    },
    "special_behaviors": {
      "burn": true,
      "freeze": true,
      "pierce": true,
      "area_damage_radius": 50
    }
  }
}
```

A presença de `special_behaviors` automaticamente marca o ataque como especial.

## Próximos Passos

- [ ] Adicionar mais tipos de projéteis especiais
- [ ] Implementar sistema de combo entre projéteis normais e especiais
- [ ] Adicionar visual effects diferentes para projéteis especiais
- [ ] Implementar sistema de upgrade para aumentar limites de projéteis especiais

