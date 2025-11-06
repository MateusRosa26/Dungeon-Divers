# GDD Consolidado - Deep Ricochet: Dungeons (MVP-0)

**Versão**: 1.0  
**Data**: 2024  
**Status**: Guia Definitivo para Implementação

---

## Índice

1. [Visão Geral](#1-visão-geral)
2. [Stack Técnica](#2-stack-técnica)
3. [Arquitetura do Sistema](#3-arquitetura-do-sistema)
4. [Mecânicas do Jogo](#4-mecânicas-do-jogo)
5. [Sistemas de Implementação](#5-sistemas-de-implementação)
6. [UI/UX](#6-uiux)
7. [Estrutura de Dados](#7-estrutura-de-dados)
8. [Roadmap de Implementação](#8-roadmap-de-implementação)
9. [Estado Atual vs Meta](#9-estado-atual-vs-meta)

---

## 1. Visão Geral

### 1.1 Proposta do Jogo (MVP-0)

**Deep Ricochet: Dungeons** é um roguelike 2D com ricochetes em arena vertical com "linha final". O jogador mira e dispara orbes que quicam nas paredes para conter hordas que avançam em direção à linha final. 

**Características principais:**
- Inimigos que alcançam a linha entram em "fixação"; após X segundos fixados, se autodestroem e causam dano ao jogador
- **Linha final com progressão dinâmica**: Número de slots aumenta progressivamente conforme a fase avança (ex: 6→9→12→15→18 slots)
- Mobilidade 8-direções (WASD)
- Coleta ativa de EXP e moedas derrubadas (passar por cima)
- Sistema de level up simples
- Waves predefinidas via JSON

**Escopo MVP-0:**
- 1 arena com linha final (progressão dinâmica: 6→18 slots)
- 1 inimigo genérico parametrizado
- 1 orbe básica
- 1 fase genérica com waves scriptadas (15 minutos de duração)

### 1.2 Referências de Gameplay

**Ball x Pit**: Loop de ricochete e pressão de linha final  
**Vampire Survivors**: Coleta ativa de EXP dropada, resultando em level up

### 1.3 Pilares de Design

1. **Ricochete Legível e Satisfatório**: Física clara, feedback visual
2. **Pressão por Ocupação na Linha Final**: Tensão crescente com slots ocupados
3. **Clareza de HUD e Feedbacks**: Slots fixando, XP/nível sempre visíveis
4. **Iteração Rápida**: Sistema baseado em JSON para ajustes rápidos

---

## 2. Stack Técnica

### 2.1 Tecnologias

- **Linguagem**: Python 3.11+
- **Framework**: Pygame 2.5.2 (escolhido)
- **FPS**: 60 FPS, timestep fixo (delta clamped)
- **Física**: Ricochete por reflexão vetorial (sem motor físico pesado)
- **Dados**: JSON para arena, waves e parâmetros de entidades
- **Build**: PyInstaller (desktop)

### 2.2 Estrutura de Pastas

```
2dGame/
├── main.py                    # Entry point
├── core/
│   └── game.py                # Game loop, estados, coordenação
├── config/
│   └── config.py              # Constantes e configurações
├── player/
│   └── player.py              # Player placeholder
├── ball/
│   └── ball.py                # Orbe básica (projétil) [Legacy - usar projectile/]
├── enemy/
│   └── enemy.py               # Inimigo genérico parametrizado
├── collision/
│   └── collision.py           # Detecção de colisão e física
├── line_final/                # Sistema de linha final (futuro)
│   └── line_final.py
├── wave/                      # Sistema de waves (futuro)
│   └── wave.py
├── pickup/                    # Sistema de pickups (futuro)
│   └── pickup.py
├── ui/
│   └── ui.py                  # HUD e overlay DEV
├── assets/
│   ├── sprites/
│   ├── sounds/
│   └── data/                  # JSON files
│       ├── arenas/
│       ├── enemies/
│       ├── orbs/
│       └── phases/
└── Docs/
    └── CONSOLIDATED_GDD.md    # Este documento
```

---

## 3. Arquitetura do Sistema

### 3.1 Estados do Jogo

```python
class GameState:
    MENU = "menu"           # Menu inicial
    RUNNING = "running"     # Jogando
    PAUSED = "paused"       # Pausado (ESC)
    GAME_OVER = "game_over" # Game Over (HP = 0)
```

**Fluxo:**
```
MENU → RUNNING → (PAUSED) → RUNNING → GAME_OVER → MENU
```

### 3.2 Game Loop

```python
class Game:
    def __init__(self):
        self.state = GameState.MENU
        self.running = True
        # ... inicialização
    
    def run(self):
        while self.running:
            dt = clock.tick(60) / 1000.0  # Delta time em segundos
            self.handle_events()
            self.update(dt)
            self.render()
```

### 3.3 Sistemas Principais

**Sistemas a Implementar (MVP-0):**
1. **InputSystem**: Input handling (WASD, mouse, ESC)
2. **ProjectileSystem**: Gerenciamento de orbes (spawn, update, return)
3. **CollisionSystem**: Detecção de colisão (ball-wall, ball-enemy)
4. **EnemySystem**: Spawn, movimento, morte
5. **PickupSystem**: Gerenciamento de EXP/moedas
6. **XPSystem**: Acúmulo de EXP, level up
7. **RenderSystem**: Renderização de entidades
8. **UISystem**: HUD, overlay DEV

**Sistemas Futuros (pós MVP-0):**
- **LineFinalSystem**: Sistema de linha final (slots, fixação, DoT)
- **WaveSystem**: Sistema de waves (JSON-driven)

---

## 4. Mecânicas do Jogo

### 4.1 Player (Herói Placeholder)

**Atributos:**
- `hp_max`: HP máximo (configurável)
- `hp_current`: HP atual
- `move_speed`: Velocidade de movimento (px/s)
- `fire_cooldown_ms`: Cooldown entre disparos (450ms)
- `position`: (x, y) em float
- `radius`: Raio de colisão

**Mecânicas:**
- **Movimento**: 8-direções (WASD ou setas)
- **Aim**: Mouse cursor define direção de disparo
- **Disparo**: Clique esquerdo (com cooldown de 450ms)
- **Coleta**: Passar por cima de pickups (EXP/moeda)

### 4.2 Orbe Básica (Projétil)

**Atributos (conforme GDD):**
- `dano_base`: 8
- `vel`: 620 (px/s)
- `radius`: 8
- `restitution`: 0.9 (perde 10% de velocidade a cada bounce)
- `bounce_max`: 8 (máximo de bounces antes de retornar)
- `knockback_px`: 60 (knockback ao acertar inimigo)

**Estados:**
- `active`: Voando, quicando nas paredes
- `returning`: Retornando ao player
- `collected`: Coletado pelo player

**Física de Ricochete:**
- Reflexão vetorial: `R = I - 2*(I·N)N`
- Fricção: ≈ 0 (velocidade constante)
- Bounce útil: atingir inimigo após ao menos 1 parede

### 4.3 Inimigo Genérico Parametrizado

**Atributos (conforme GDD JSON):**
- `hp`: 30
- `speed`: 80 (px/s)
- `size`: 20 (radius)
- `fix_delay_ms`: 600 (tempo em ms para fixar na linha final antes de auto-destruir)
- `damage`: 1 (dano instantâneo causado ao player quando auto-destrói)

**Comportamento:**
- **Pathing**: Retilíneo em direção à linha final (com pequena variação)
- **Morte**: Por dano (HP = 0)
- **Drop**: EXP e Moeda ao morrer

**Movimento:**
- Move-se do topo da arena em direção à linha final (parte inferior)
- Velocidade fixa (configurável via JSON)

### 4.4 Sistema de Colisão

**Tipos de Colisão (MVP-0):**
1. **Ball-Wall**: Ricochete perfeito (reflexão vetorial)
2. **Ball-Enemy**: Dano ao inimigo, knockback, ball retorna
3. **Enemy-Player**: Contato causa dano? (futuro: apenas quando na linha final)

**Implementação:**
- Circle-Circle: `distance < (r1 + r2)`
- Circle-Rectangle: Para paredes (boundaries)
- Normal vector: Para cálculo de reflexão

### 4.5 Pickups (EXP e Moeda)

**EXP (Experience):**
- Dropado quando inimigo morre
- Coletado ao passar por cima
- Acumula em barra de EXP
- Ao encher barra: Level Up (+1 ponto de atributo)

**Moeda:**
- Dropado quando inimigo morre
- Coletado ao passar por cima
- Apenas contagem na run (sem loja no MVP-0)

**Persistência:**
- Pickups persistem por X segundos (configurável)
- Desaparecem se não coletados

### 4.6 Level Up System (MVP-0)

**Atributos a Aumentar:**
- +HP Máx
- +Dano Orbe
- +Vel do Projétil
- +Velocidade do Player

**Implementação:**
- Cada level concede +1 ponto de atributo
- Escolha simples (ou automático no MVP-0)

### 4.7 Linha Final com Progressão Dinâmica

**Mecânica de Progressão:**
A linha final começa com um número inicial de slots e **expande progressivamente** conforme a fase progride, aumentando a pressão sobre o jogador.

**Sistema de Expansão:**
- **Slots iniciais**: Configurável (ex: 6 slots)
- **Progressão temporal**: Número de slots aumenta em intervalos pré-definidos
- **Exemplo de progressão** (fase de 15 minutos):
  - 0-3 minutos: 6 slots
  - 3-6 minutos: 9 slots
  - 6-9 minutos: 12 slots
  - 9-12 minutos: 15 slots
  - 12-15 minutos: 18 slots (ou máximo configurado)

**Configuração:**
- Cada fase define sua própria progressão de slots
- Intervalos de tempo e quantidade de slots são configuráveis via JSON
- Progressão pode ser linear ou com curvas personalizadas

**Impacto no Gameplay:**
- Pressão crescente: mais slots = mais capacidade de inimigos se fixarem simultaneamente
- Estratégia: jogador precisa ser eficiente ao desalojar inimigos antes que completem a fixação
- Cada inimigo que completa a fixação causa dano instantâneo ao player e se auto-destrói

**Estados por Slot:**
- `vazio`: Slot disponível, nenhum inimigo fixando
- `fixando`: Inimigo iniciou fixação (contador regressivo)
- Ao completar fixação: inimigo se auto-destrói e causa dano instantâneo ao player

**Auto-Destruição:**
- Quando o timer de fixação (`fix_delay_ms`) completa, o inimigo se auto-destrói
- O dano causado ao player é baseado no atributo `damage` do inimigo
- O slot é liberado após a auto-destruição

**Desalojar:**
- Acertar inimigo fixando com projétil remove fixação (antes que complete)
- Aplica knockback para dentro da arena
- Libera slot para uso novamente

---

## 5. Sistemas de Implementação

### 5.1 Sistema de Estados

**Implementação em `core/game.py`:**

```python
class GameState:
    MENU = "menu"
    RUNNING = "running"
    PAUSED = "paused"
    GAME_OVER = "game_over"

class Game:
    def __init__(self):
        self.state = GameState.MENU
        # ...
    
    def handle_events(self):
        if self.state == GameState.RUNNING:
            # Input handling durante jogo
            if event.key == pygame.K_ESCAPE:
                self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            if event.key == pygame.K_ESCAPE:
                self.state = GameState.RUNNING
```

### 5.2 Cooldown no Disparo

**Implementação:**

```python
class Game:
    def __init__(self):
        self.fire_cooldown_ms = 450
        self.last_fire_time = 0
    
    def shoot_ball(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_fire_time >= self.fire_cooldown_ms:
            # Criar nova orbe
            self.last_fire_time = current_time
```

### 5.3 Health System

**Manter sistema existente:**
- Player tem `hp_max` e `hp_current`
- Inimigos têm `hp_max` e `hp_current`
- Dano aplicado via `take_damage(amount)`
- Morte quando `hp_current <= 0`

### 5.4 Resource Collection

**Implementação:**
- Pickups (EXP/Moeda) são entidades com posição
- Detecção de coleta: player passa por cima (circle-circle collision)
- EXP acumula, moeda incrementa contador

### 5.5 Enemy System (Atualizado)

**Conforme GDD:**
- Inimigo genérico parametrizado via JSON
- Movimento em direção à linha final (não ao player)
- Sistema de fixação na linha final (futuro)

**Atualização necessária:**
aa Modificar movimento: topo → linha final (não em direção ao player)
- Adicionar parâmetros do JSON (hp, speed, size, etc.)

---

## 6. UI/UX

### 6.1 HUD Principal

**Elementos (MVP-0):**
1. **HP do Jogador**: Barra de vida no topo
2. **Barra da Linha Final**: 
   - Slots (retângulos vazios/preenchendo)
   - Número de slots fixando / Slots totais (ex: "3/12")
   - Indicador visual de progressão (mostrar quando próximo de expandir)
3. **Contador de Wave**: Wave atual / Total de waves
4. **Pontuação**: Score acumulado
5. **EXP e Nível**: Barra de EXP + nível atual
6. **Moedas**: Contador de moedas
7. **Tempo da Fase**: Timer mostrando tempo decorrido (opcional, para referência)

### 6.2 Overlay DEV

**Toggle**: Tecla `F1` (ou similar)

**Informações:**
- FPS atual
- Slots ancorados (na linha final)
- TTD médio (tempo para desalojar)
- Bounces úteis da última bola
- Quantidade de entidades ativas

### 6.3 Feedbacks Visuais

**Mínimos (MVP-0):**
- Cores por estado de slot (vazio/fixando/ancorado)
- Flash ao desalojar inimigo
- Números flutuantes de dano/XP
- Feedback ao coletar pickup

---

## 7. Estrutura de Dados

### 7.1 Arena (JSON)

```json
{
  "arena_id": "default_01",
  "width": 960,
  "height": 540,
  "line_final": {
    "slots_initial": 6,
    "slots_progression": [
      {
        "time_minutes": 0,
        "slots": 6
      },
      {
        "time_minutes": 3,
        "slots": 9
      },
      {
        "time_minutes": 6,
        "slots": 12
      },
      {
        "time_minutes": 9,
        "slots": 15
      },
      {
        "time_minutes": 12,
        "slots": 18
      }
    ],
    "fix_delay_ms": 900,
    "dot_per_slot": 2.0,
    "knockback_px": 60,
    "max_slots": 20
  }
}
```

**Notas:**
- `slots_initial`: Número de slots no início da fase
- `slots_progression`: Array de objetos definindo quando e quantos slots adicionar
- `time_minutes`: Tempo decorrido desde o início da fase (em minutos)
- `slots`: Número total de slots após este ponto
- `max_slots`: Limite máximo de slots (opcional, para evitar overflow)

### 7.2 Inimigo Genérico (JSON)

```json
{
  "id": "enemy_generic",
  "hp": 30,
  "speed": 80,
  "size": 20,
  "fix_delay_ms": 600,
  "dot_contrib": 1.0,
  "sprite": "placeholder_circle"
}
```

### 7.3 Orbe Básica (JSON)

```json
{
  "id": "orb_basic",
  "dano": 8,
  "vel": 620,
  "radius": 8,
  "restitution": 0.9,
  "bounce_max": 8,
  "knockback_px": 60
}
```

### 7.4 Fase & Waves (JSON)

```json
{
  "phase_id": "generic_01",
  "arena": "default_01",
  "waves": [
    {
      "t": 0,
      "spawn": [
        {
          "type": "enemy_generic",
          "count": 6,
          "lane": "mid",
          "interval_ms": 500
        }
      ]
    },
    {
      "t": 15,
      "spawn": [
        {
          "type": "enemy_generic",
          "count": 10,
          "lane": "wide",
          "interval_ms": 350
        }
      ]
    }
  ],
  "victory_on_wave_end": true
}
```

---

## 8. Roadmap de Implementação

### Fase 1: Fundação (Sem 1-2)
- [x] Janela e game loop básico
- [x] Sistema de estados (MENU, RUNNING, PAUSED, GAME_OVER)
- [x] Player com movimento 8-direções
- [x] Ricochete básico (ball-wall collision)
- [x] Colisão de parede funcionando

### Fase 2: Sistemas Core (Sem 3)
- [ ] Cooldown no disparo (450ms)
- [ ] Inimigo genérico parametrizado (atualizar movimento: topo → linha final)
- [ ] Sistema de dano (ball-enemy)
- [ ] Morte de inimigos
- [ ] Sistema de pontuação
- [ ] Drops EXP/Moeda

### Fase 3: Progressão (Sem 4)
- [ ] Sistema de coleta de pickups
- [ ] Acúmulo de EXP
- [ ] Level up system
- [ ] HUD mínimo (HP, EXP, Moedas)

### Fase 4: Linha Final (Sem 5)
- [ ] Sistema de linha final (slots, fixação, DoT)
- [ ] **Progressão dinâmica de slots** (expansão ao longo da fase)
- [ ] Desalojar inimigos (knockback)
- [ ] Barra de linha final na HUD (com contador de slots)
- [ ] Dano ao player quando inimigo se auto-destrói (após completar fixação)
- [ ] Sistema de timer para progressão de slots

### Fase 5: Waves & Fase (Sem 6)
- [ ] WaveSystem (leitura de JSON)
- [ ] Fase Genérica 01 jogável
- [ ] Overlay DEV completo
- [ ] Tuning inicial e playtest

---

## 9. Estado Atual vs Meta

### ✅ Já Implementado

1. **Game Loop**: Funcional com 60 FPS
2. **Player**: Movimento 8-direções, posicionamento
3. **Ball**: Física de ricochete, estados (active/returning/collected)
4. **Collision**: Circle-circle, wall collision
5. **Enemy**: Sistema básico (mas precisa atualizar movimento)
6. **Health System**: Funcional para player e enemies

### ⚠️ Precisa Atualizar

1. **Estados do Jogo**: Adicionar MENU, PAUSED, GAME_OVER
2. **Cooldown Disparo**: Implementar 450ms
3. **Enemy Movement**: Mudar de "em direção ao player" para "topo → linha final"
4. **Resource Collection**: Adicionar sistema de pickups (EXP/Moeda)
5. **Level Up**: Sistema de progressão
6. **Linha Final**: Sistema completo com progressão dinâmica de slots
7. **HUD**: Interface completa conforme GDD (incluindo contador de slots)

### ❌ Não Implementado (Futuro)

1. **Linha Final**: Sistema completo (slots, fixação, DoT, progressão dinâmica)
2. **WaveSystem**: Leitura de JSON e spawn de waves
3. **Overlay DEV**: Informações de debug
4. **JSON System**: Carregamento de dados de arquivos JSON
5. **Sistema de Timer**: Controle de tempo da fase para progressão de slots

---

## 10. Valores de Balance (MVP-0)

### Configurações Iniciais

- **TTD** (tempo para desalojar): < 2.0s early game
- **Slots Iniciais**: 6
- **Dano por Auto-Destruição**: 1-2 HP por inimigo (configurável por tipo de inimigo)
- **Progressão de Slots**: Aumentar a cada 3 minutos (exemplo)
- **Slots Máximos**: 18-20 (configurável)
- **Fixação**: 600-900 ms
- **Vel. Inimigo**: 70-90 px/s
- **N Waves**: 3-5 para playtest
- **Duração da Fase**: 15 minutos (exemplo)

### Parâmetros do Player

- `move_speed`: 5 px/frame (ajustar conforme necessário)
- `hp_max`: Configurável (inicial: 100?)
- `fire_cooldown_ms`: 450

### Parâmetros da Orbe

- `speed`: 620 px/s (conforme GDD)
- `bounce_max`: 8
- `restitution`: 0.9
- `damage`: 8

---

## 11. Próximos Passos Imediatos

1. **Adicionar sistema de estados** em `core/game.py`
2. **Implementar cooldown** no disparo (450ms)
3. **Atualizar enemy movement**: De "player-seeking" para "topo → linha final"
4. **Adicionar sistema de pickups**: EXP e Moeda
5. **Criar HUD básico**: HP, EXP, Moedas
6. **Implementar linha final**: Sistema de slots com progressão dinâmica
7. **Preparar estrutura JSON**: Pastas e arquivos de exemplo (incluindo progressão de slots)

---

**Este documento serve como guia definitivo para implementação do MVP-0. Todas as decisões de design e implementação devem seguir este documento.**

