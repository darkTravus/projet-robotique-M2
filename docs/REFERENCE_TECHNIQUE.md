# Référence Technique — Robot Survivor 2045

> Document détaillé : classes, méthodes et lignes de code importantes.

---

## Architecture globale

Le projet suit le patron **MVC (Modèle-Vue-Contrôleur)** complété par un agent IA autonome.

```
src/robot_survivor/
├── model/               ← Logique métier (état du jeu)
│   ├── entities.py      ← Entités de base (Robot, Zombie, Projectile, ReloadPoint)
│   ├── game_model.py    ← Orchestrateur du jeu
│   ├── combat_system.py ← Gestion des attaques et tirs
│   ├── zombie_manager.py← Spawn, update, respawn des zombies
│   ├── environment.py   ← Carte, collision, génération d'obstacles
│   ├── obstacles.py     ← Types d'obstacles (circulaire, rectangulaire, destructible)
│   └── systems/
│       ├── projectile_system.py ← Mise à jour et collisions des projectiles
│       └── reload_system.py     ← Points de rechargement de munitions
├── ai_agent.py          ← Agent autonome (machine à états)
├── controller.py        ← Entrées clavier (mode manuel)
├── view.py              ← Rendu graphique (Pygame)
├── sprites.py           ← Dessin procédural des entités
├── particles.py         ← Système de particules (effets visuels)
├── renderers/           ← Sous-rendus HUD, minimap, overlays
├── event_detector.py    ← Détection d'événements pour la vue
├── config.py            ← Chargement de la configuration JSON
└── utils.py             ← Fonctions utilitaires (normalize_angle, dist)
```

---

## 1. `utils.py` — Utilitaires mathématiques

### `normalize_angle(theta: float) -> float`
Ramène un angle dans l'intervalle **[-π, π]** en soustrayant ou ajoutant 2π en boucle.

```python
def normalize_angle(theta: float) -> float:
    while theta > math.pi:
        theta -= 2 * math.pi
    while theta < -math.pi:
        theta += 2 * math.pi
    return theta
```
> Utilisé à chaque mise à jour de la pose du robot pour éviter l'emballement des angles.

### `dist(a, b) -> float`
Distance euclidienne entre deux objets portant `.x` et `.y`.
```python
def dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)
```

---

## 2. `model/entities.py` — Hiérarchie d'entités

### Classe abstraite `Entity`
Classe de base commune à toutes les entités du jeu.

| Attribut | Type | Description |
|----------|------|-------------|
| `_x`, `_y` | `float` | Position en coordonnées monde |
| `_radius` | `float` | Rayon de collision |

Les trois attributs sont exposés via des **propriétés** Python (`@property`) pour protéger l'état interne.

---

### Interface abstraite `Damageable` (ABC)
Contrat que doivent respecter toutes les entités pouvant subir des dégâts.

| Méthode | Signature | Rôle |
|---------|-----------|------|
| `hp` | `@abstractmethod @property` | Retourne les points de vie |
| `take_damage(amount)` | `int → bool` | Applique `amount` dégâts ; retourne `True` si mort |
| `is_alive()` | `→ bool` | True si hp > 0 |

---

### Classe `Robot(Entity, Damageable)`
Le robot joueur / contrôlé par l'IA.

**Héritage multiple** : `Entity` (position/rayon) + `Damageable` (santé).

#### Attributs privés
| Attribut | Type | Description |
|----------|------|-------------|
| `_theta` | `float` | Orientation (radians) |
| `_hp` | `int` | Points de vie |
| `_energy` | `float` | Énergie (nécessaire pour attaquer) |
| `_v_max`, `_w_max` | `float` | Vitesses linéaire/angulaire maximales |
| `_slow_remaining` | `float` | Durée restante de l'effet ralentissement |
| `_attack_cd` | `float` | Cooldown d'attaque en cours |

#### Méthodes clés

**`update_pose(v, w, dt)`**
```python
def update_pose(self, v: float, w: float, dt: float):
    self._theta = normalize_angle(self._theta + w * dt)
    self._x += v * math.cos(self._theta) * dt
    self._y += v * math.sin(self._theta) * dt
```
> Cinématique unicycle différentielle. `w*dt` tourne d'abord, puis avance dans la nouvelle direction.

**`take_damage(amount)`**
```python
def take_damage(self, amount: int) -> bool:
    self._hp -= amount
    return self._hp <= 0
```

**`consume_energy(amount)`**
```python
def consume_energy(self, amount: float) -> bool:
    if self._energy >= amount:
        self._energy -= amount
        return True
    return False
```

---

### Classe `Zombie(Entity, Damageable)`
Ennemi standard ou boss.

#### Attributs notables
| Attribut | Description |
|----------|-------------|
| `_damage` | Dégâts infligés par contact |
| `_speed` | Vitesse de déplacement |
| `_enemy_type` | `"normal"`, `"fast"`, etc. |
| `_boss` | `True` si c'est un boss |
| `_attack_cd` | Cooldown entre deux attaques |

#### Méthodes
- **`take_damage(amount)`** : même logique que Robot.
- **`is_alive()`** : `return self._hp > 0`

---

### Classe `Projectile(Entity)`
Balle tirée par le robot.

| Attribut | Description |
|----------|-------------|
| `_dx`, `_dy` | Direction unitaire |
| `_speed` | Vitesse scalaire |
| `_lifespan` | Durée de vie maximale (secondes) |
| `_damage` | Dégâts à l'impact |
| `_age` | Âge courant |

**`update(dt) -> bool`**
```python
def update(self, dt: float) -> bool:
    self._x += self._dx * self._speed * dt
    self._y += self._dy * self._speed * dt
    self._age += dt
    return self._age >= self._lifespan   # True = expiré
```

**`collides_circle(x, y, r) -> bool`**
```python
def collides_circle(self, x, y, r):
    d = math.hypot(self._x - x, self._y - y)
    return d < (self._radius + r)
```

---

### Classe `ReloadPoint(Entity)`
Point de collecte de munitions.

- **`collides_circle(x, y, r)`** : même logique que `Projectile`.
- **`recharge_amount`** : munitions accordées au ramassage.

---

## 3. `model/obstacles.py` — Obstacles

### Classe abstraite `Obstacle`
Une méthode abstraite : `collides_circle(x, y, r) -> bool`.

### `CircleObstacle(Obstacle)`
```python
def collides_circle(self, x, y, r):
    d = math.hypot(self._x - x, self._y - y)
    return d < (self._radius + r)
```

### `RectangleObstacle(Obstacle)`
Algorithme **clamp** : trouve le point du rectangle le plus proche du cercle.
```python
def collides_circle(self, x, y, r):
    nearest_x = max(self._x - half_w, min(x, self._x + half_w))
    nearest_y = max(self._y - half_h, min(y, self._y + half_h))
    dx, dy = x - nearest_x, y - nearest_y
    return (dx*dx + dy*dy) < (r*r)
```

### `DestructibleObstacle(Obstacle, Damageable)`
Obstacle **destructible** à HP. Hérite à la fois de `Obstacle` et de `Damageable`. Il peut être détruit par les coups du robot ou par des projectiles.

---

## 4. `model/environment.py` — Environnement

### Classe `Environment`
Génère et gère la carte du jeu.

#### `__init__(config, seed)`
Choisit le pattern de génération selon `config["obstacles"]["pattern"]` :
- `"random"` → `_generate_random()`
- `"walls"` → `_generate_walls()`
- `"corridor"` → `_generate_corridor()`
- `"structured"` → `_generate_structured()`
- `"grid"` → `_generate_grid()`

Ensuite appelle `_generate_destructibles()`.

#### Méthodes critiques
- **`collides(x, y, r)`** : renvoie `True` si la position `(x,y)` avec rayon `r` chevauche un obstacle ou sort du monde.
- **`inside(x, y, r)`** : renvoie `True` si le cercle est entièrement dans les limites du monde.

---

## 5. `model/combat_system.py` — Système de combat

### Classe `CombatSystem`
Centralise toute la logique de combat (attaque, tir, cooldowns).

#### `__init__(config)`
Stocke la config. `self.robot = None` (fixé plus tard via `set_robot()`).

#### Méthodes

| Méthode | Description |
|---------|-------------|
| `set_robot(robot)` | Injecte la référence au robot (injection de dépendances) |
| `update_cooldowns(dt)` | Décrémente `robot.attack_cd` chaque frame |
| `can_attack()` | Vérifie énergie disponible ET cooldown terminé |
| `find_attack_target(zombies, destructibles)` | Cherche la cible la plus proche dans la portée d'attaque |
| `perform_attack(target)` | Inflige les dégâts ; retourne `True` si la cible est détruite |
| `create_projectile(robot)` | Crée un objet `Projectile` dans la direction du robot |

**Ligne clé — portée d'attaque :**
```python
attack_reach = self.config["combat"].get("attack_range", 1.2) + self.robot.radius
```

---

## 6. `model/zombie_manager.py` — Gestionnaire de zombies

### Classe `ZombieManager`

#### `__init__(config, world_w, world_h, env, seed)`
Initialise la liste `self.zombies`, les types de spawn, le timer de respawn.

#### Méthodes clés

| Méthode | Description |
|---------|-------------|
| `find_spawn_position(radius, min_dist_from_robot, robot_pos, max_attempts)` | Tire aléatoirement des positions jusqu'à en trouver une libre et éloignée du robot |
| `spawn_all(robot_pos)` | Instancie tous les zombies initiaux selon la config |
| `update_all(dt, robot, env)` | Déplace chaque zombie vers le robot, gère les attaques de contact |
| `handle_respawn(dt, robot_pos)` | Fait apparaître une nouvelle vague si le timer est écoulé |
| `on_zombie_killed(callback)` | Enregistre un callback pour les événements de mort |

**Ligne clé — spawn sécurisé :**
```python
d_robot = math.hypot(x - robot_pos[0], y - robot_pos[1])
if d_robot < min_dist_from_robot:
    continue  # trop près du robot, on réessaie
```

---

## 7. `model/systems/projectile_system.py` — Système de projectiles

### Classe `ProjectileSystem`

#### `update(dt, env, zombies, destructibles, obstacles)`
Boucle principale :
1. Avance chaque projectile (`p.update(dt)`).
2. Supprime si expiré ou hors-monde (`env.inside()`).
3. Teste les collisions avec zombies → `_emit_zombie_hit()`.
4. Teste les collisions avec destructibles → `_emit_destructible_hit()`.
5. Supprime le projectile en cas d'impact.

**Pattern Observer** : les callbacks `on_zombie_hit` et `on_destructible_hit` permettent au `GameModel` de gérer scoring et suppression sans couplage direct.

---

## 8. `model/systems/reload_system.py` — Système de rechargement

### Classe `ReloadPointSystem`

#### `update(dt, ammo) -> bool`
Si `ammo <= ammo_critical` et aucun point présent, génère un `ReloadPoint` aléatoire hors obstacle.

#### `check_pickup(robot_x, robot_y, robot_radius) -> int`
Vérifie la collision avec chaque point de reload ; retourne les munitions à ajouter et supprime le point collecté.

---

## 9. `model/game_model.py` — Modèle principal

### Classe `GameModel`
**Orchestrateur** : assemble toutes les sous-classes et expose `update()`.

#### `__init__(config, seed)`
Ordre d'initialisation :
1. Crée `Environment` (carte + obstacles).
2. Cherche une position sûre pour le robot (hors obstacles).
3. Instancie `Robot`.
4. Instancie `CombatSystem` et lui injecte le robot.
5. Instancie `ZombieManager` et spawn les zombies.
6. Instancie `ProjectileSystem` et `ReloadPointSystem`.
7. Définit les listes de raccourcis (`self.zombies`, `self.projectiles`, etc.).
8. Initialise les flags (`win`, `game_over`, `exit_unlocked`…).

#### `update(dt, commands)`
Boucle de jeu appelée chaque frame :

```python
def update(self, dt, commands):
    if self.win or self.game_over: return

    self.combat_system.update_cooldowns(dt)
    r.energy += self.energy_regen * dt          # régénération énergie
    r.energy = min(self.energy_max, r.energy)

    v = commands["v"] * r.v_max                  # normalisation vitesse
    w = commands["w"] * r.w_max

    # Effet ralentissement
    if r.slow_remaining > 0:
        v *= 0.5
        w *= 0.5

    r.update_pose(v, w, dt)
    if self.env.collides(r.x, r.y, r.radius):
        r.x, r.y, r.theta = old                 # annulation collision mur

    if commands["attack"]:  self.attack()
    if commands["shoot"]:   self.shoot()

    self.update_projectiles(dt)
    self.reload_system.update(dt, self.ammo)
    # ...
    game_over, score_gain = self.zombie_manager.update_all(dt, self.robot, self.env)
```

**Ligne critique — annulation de collision :**
```python
if self.env.collides(r.x, r.y, r.radius):
    r.x, r.y, r.theta = old   # rollback complet de la pose
```

#### `attack()`
Délègue à `CombatSystem.find_attack_target()` puis `perform_attack()`. Gère scoring et suppression.

#### `shoot()`
Délègue à `CombatSystem.create_projectile()` puis `ProjectileSystem.add_projectile()`. Décrémente `self.ammo`.

#### `reached_exit() -> bool`
```python
return math.hypot(self.robot.x - self.exit_x,
                  self.robot.y - self.exit_y) < self.exit_radius
```

#### Gestion de la sortie (exit unlocking)
- **Mode vague unique** (`single_wave`) : la sortie s'ouvre dès que tous les zombies sont morts.
- **Mode survie** : une fenêtre temporaire s'ouvre (`exit_grace_duration`), puis une nouvelle vague apparaît.

---

## 10. `ai_agent.py` — Agent autonome

### Classe `AIAgent`
Machine à états finis (FSM) à **4 états** qui pilote le robot sans intervention humaine.

#### Constantes de classe

| Constante | Valeur | Rôle |
|-----------|--------|------|
| `STATE_FIGHT` | `"COMBAT"` | État par défaut : attaque le zombie le plus menaçant |
| `STATE_FLEE` | `"FUITE"` | Fuite lorsque HP bas ou zombies proches nombreux |
| `STATE_COLLECT` | `"RECHARGE"` | Va chercher un point de reload |
| `STATE_EXIT` | `"SORTIE"` | Se dirige vers la porte de sortie |
| `LOW_HP_FLEE` | `0.25` | Seuil HP critique (25%) |
| `MID_HP_FLEE` | `0.5` | Seuil HP moyen (50%) |
| `NEARBY_RANGE` | `3.0` | Rayon "zombies proches" (en unités monde) |
| `FIGHT_RANGE` | `10.0` | Rayon d'engagement au combat |
| `STUCK_EPSILON` | `0.01` | Mouvement minimal pour ne pas être considéré bloqué |
| `DETOUR_OFFSET` | `1.8` | Décalage latéral pour contournement d'obstacle |

#### `__init__(model)`
Initialise les timers (`stuck_timer`, `flee_timer`, `state_lock_timer`), les cooldowns de combat, et la position initiale pour le suivi du mouvement.

---

#### `decide(dt) -> dict`
Point d'entrée principal (appelé chaque frame par `main.py`).
```python
def decide(self, dt):
    # Retour immédiat si partie terminée
    if m.win or m.game_over:
        return {"v": 0.0, "w": 0.0, "attack": False, "shoot": False}

    # Décrémentation de tous les timers
    for attr in ("shoot_cd", "attack_cd", "flee_timer", "state_lock_timer", "_log_cooldown"):
        val = getattr(self, attr) - dt
        setattr(self, attr, val if val > 0 else 0.0)

    # Détection de blocage
    moved = math.hypot(r.x - self.last_x, r.y - self.last_y)
    self.stuck_timer = self.stuck_timer + dt if moved < self.STUCK_EPSILON else 0.0

    # Transition directe vers EXIT si plus de zombies
    if getattr(m, "exit_unlocked", False) or not m.zombies:
        self.state = self.STATE_EXIT
        return self._act_exit(dt, peaceful=True)

    self._choose_state()

    dispatch = {
        self.STATE_FLEE:    self._act_flee,
        self.STATE_FIGHT:   self._act_fight,
        self.STATE_COLLECT: self._act_collect,
        self.STATE_EXIT:    lambda dt: self._act_exit(dt, peaceful=False),
    }
    return dispatch[self.state](dt)
```

---

#### `_choose_state()` — Machine à états
Logique de transition (par priorité décroissante) :

| Priorité | Condition | État → |
|----------|-----------|--------|
| 1 | Plus aucun zombie | `EXIT` |
| 2 | Zombie à distance < 0,55 | `FLEE` (urgence) |
| 3 | Pas de munitions + zombies proches + pas de reload | `FLEE` |
| 4 | State lock actif | Maintien de l'état courant |
| 5 | HP < 25% ET ≥ 2 zombies proches | `FLEE` (HP critique) |
| 6 | `flee_timer` > 0 | `FLEE` (timer en cours) |
| 7 | ≥ 4 zombies proches ET HP < 50% | `FLEE` (pression) |
| 8 | Munitions faibles ET reload disponible | `COLLECT` (si sécurisé) ou `FLEE` |
| 9 | Zombie à < 10 unités | `FIGHT` |
| 10 | (défaut) | `EXIT` |

---

#### `_act_fight(dt) -> dict`
```python
attack = d < atk_range and abs(ad) < 0.6 and self.attack_cd <= 0
shoot  = abs(ad) < 0.35 and m.ammo > 0 and self.shoot_cd <= 0 and 1.5 < d < 10.0
```
- **Melee** si dans la portée et angle < 0,6 rad.
- **Tir** si très bien aligné (< 0,35 rad) et à bonne distance (1,5–10 unités).
- Navigation avec `_nav()` + évitement d'obstacles `_avoid()` + désenlisement `_unstuck()`.

#### `_act_flee(dt) -> dict`
Calcule un vecteur de répulsion pondéré par la distance à chaque zombie :
```python
f = (5.0 / (d * d)) * (2.0 if z.boss else 1.0)  # boss repousse plus fort
fx += dx / d * f
fy += dy / d * f
```
Aussi répulsé par les murs. Tire de façon opportuniste si bien aligné.

#### `_act_collect(dt) -> dict`
Navigation vers le `ReloadPoint` le plus proche. Si à sec (`ammo=0`), tourne aussi vers le zombie le plus proche pour se défendre.

#### `_act_exit(dt, peaceful) -> dict`
Navigation vers `(exit_x, exit_y)`. Surveille la progression :
- Si pas de progrès depuis 1,5 s → `_open_direction()` pour chercher un passage alternatif.
- Si `peaceful=False`, tire de façon opportuniste sur les zombies en chemin.

---

#### Navigation interne

**`_nav(angle, dist, min_dist)`** — Navigation proportionnelle :
```python
def _nav(self, angle, dist, min_dist):
    ad = self._adiff(self.model.robot.theta, angle)
    if abs(ad) > 0.2:
        return max(0, 1.0 - abs(ad)*1.2) if dist > min_dist else 0, \
               max(-1.0, min(1.0, ad * 3.0))
    return (1.0 if dist > min_dist else 0.3), ad * 2.0
```

**`_clear(tx, ty)`** — Vérifie si le chemin direct est libre en sondant 10 points.

**`_detour(tx, ty)`** — Teste deux points latéraux décalés de `DETOUR_OFFSET` ; retourne le meilleur.

**`_avoid(v, w)`** — Sonde 5 angles × 2 distances devant le robot ; si obstacle détecté, réduit `v` et dévie `w`. Corrige aussi les bords du monde.

**`_unstuck(v, w)`** — Gère 3 phases de désenlisement selon `stuck_timer` :
1. `> 0.5 s` : marche arrière + rotation.
2. `> 1.5 s` : avance en courbe.
3. `> 3.0 s` : reset du timer + inversion de direction.

---

## 11. `controller.py` — Contrôleur clavier

### Classe `Controller`

#### `poll() -> (dict, bool, bool)`
Lit les événements Pygame et l'état du clavier. Retourne :
- `commands` : `{"v", "w", "attack", "shoot"}` (mêmes clés que l'IA)
- `running` : `False` si Échap ou fermeture fenêtre
- `toggle_pause` : `True` si touche `P`

| Touche | Commande |
|--------|----------|
| ↑ / ↓ | `v = +1 / -1` (avancer/reculer) |
| ← / → | `w = -1 / +1` (tourner gauche/droite) |
| Espace | `attack = True` |
| Ctrl | `shoot = True` |
| P | `toggle_pause` |
| Échap | Quitter |

---

## 12. `view.py` — Vue graphique

### Classe `GameView`

#### `__init__(model)`
Crée la fenêtre Pygame, instancie :
- `SpriteRenderer` (dessin procédural robot/zombies/obstacles)
- `ParticleSystem` (effets visuels)
- `HUDRenderer`, `MinimapRenderer`, `OverlayRenderer` (sous-rendus SRP)
- `EventDetector` (détecte les changements d'état du modèle)

#### `render()`
Pipeline de rendu :
1. Détecter les événements (`event_detector.detect()`).
2. Mettre à jour les particules.
3. Déclencher le screen-shake si nécessaire.
4. Dessiner le fond (`world_surf`).
5. Dessiner particules, obstacles, reload points, projectiles, zombies, robot.
6. Appliquer le screen-shake sur la surface finale.
7. Dessiner HUD, minimap.
8. Afficher overlay (pause, game over, victoire).

---

## Flux de données global (une frame)

```
[Entrées]  Controller.poll()  ou  AIAgent.decide(dt)
               ↓
          commands = {"v", "w", "attack", "shoot"}
               ↓
          GameModel.update(dt, commands)
          ├── Robot.update_pose()
          ├── CombatSystem (attaque/tir)
          ├── ProjectileSystem.update()
          ├── ZombieManager.update_all()
          ├── ReloadPointSystem.update() + check_pickup()
          └── [flags: win / game_over / exit_unlocked]
               ↓
          GameView.render()
          └── Affichage Pygame
```
