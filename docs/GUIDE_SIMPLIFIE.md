# Guide simplifié — Robot Survivor 2045

> Ce document explique de manière claire et accessible à quoi servent les grandes classes du projet.

---

## C'est quoi ce projet ?

**Robot Survivor 2045** est un jeu en vue du dessus où un robot doit survivre à des vagues de zombies, gérer ses munitions, et atteindre une porte de sortie.  
Le robot peut être contrôlé **au clavier** ou laissé à un **agent IA** qui prend toutes les décisions tout seul.

Le code est organisé selon le pattern **MVC** :
- Le **Modèle** contient les règles du jeu (ce qui se passe)
- La **Vue** affiche tout à l'écran (ce qu'on voit)
- Le **Contrôleur** capte les entrées du joueur (ce qu'on touche)

---

## Les grandes classes, simplement

---

### `Robot` — Le personnage principal
**Fichier :** `model/entities.py`

C'est le robot que le joueur (ou l'IA) contrôle. Il a :
- Des **points de vie** (HP) — s'ils tombent à zéro, c'est game over  
- De l'**énergie** — consommée pour attaquer  
- Une **vitesse** maximale linéaire et angulaire  
- Un **cooldown d'attaque** pour ne pas frapper en boucle  

Il peut se déplacer (avancer/reculer/tourner), frapper au corps à corps, et subir des dégâts des zombies.

---

### `Zombie` — Les ennemis
**Fichier :** `model/entities.py`

Les zombies courent vers le robot et l'attaquent au contact. Il existe plusieurs types :
- **Normaux** : rapides ou lents selon la config  
- **Boss** : plus coriaces, plus dangereux, repoussent l'IA plus fortement  

Chaque zombie a des HP, une vitesse, et des dégâts d'attaque.

---

### `Projectile` — Les balles
**Fichier :** `model/entities.py`

Quand le robot tire, un projectile est créé. Il voyage en ligne droite dans la direction du robot, inflige des dégâts à ce qu'il touche, et disparaît après une durée de vie ou en sortant du monde.

---

### `ReloadPoint` — Les points de rechargement
**Fichier :** `model/entities.py`

Quand les munitions sont faibles, un point de recharge apparaît sur la carte. Le robot n'a qu'à passer dessus pour récupérer des munitions.

---

### `DestructibleObstacle` — Les obstacles cassables
**Fichier :** `model/obstacles.py`

Ce sont des barricades ou débris qui bloquent le passage mais peuvent être détruits. Le robot peut les frapper pour les éliminer (et gagner des points).

---

### `CircleObstacle` / `RectangleObstacle` — Les murs
**Fichier :** `model/obstacles.py`

Ce sont les obstacles fixes de la carte (colonnes, murs). Ils ne peuvent pas être détruits. Le robot et les zombies rebondissent dessus (annulation de mouvement si collision).

---

### `Environment` — La carte du jeu
**Fichier :** `model/environment.py`

Gère toute la carte : les dimensions du monde, les obstacles fixes, les obstacles destructibles. Elle peut générer des niveaux selon différents styles :
- Obstacles aléatoires
- Murs longs (couloirs)
- Structures organisées
- Grille

Elle fournit aussi des méthodes pour tester si une position est libre ou dans les limites du monde.

---

### `GameModel` — Le chef d'orchestre
**Fichier :** `model/game_model.py`

C'est la classe principale du jeu. Elle fait le lien entre toutes les pièces :
- Elle contient le robot, les zombies, les obstacles, les projectiles…
- À chaque frame, elle lit les commandes (clavier ou IA) et met à jour tout le monde
- Elle gère les règles : dégâts, mort, victoire, ouverture de la sortie, regénération d'énergie

En gros : c'est le moteur du jeu.

---

### `CombatSystem` — Le système de combat
**Fichier :** `model/combat_system.py`

Centralise toute la logique de combat pour éviter de l'éparpiller partout :
- Peut le robot attaquer ? (énergie disponible, cooldown terminé)
- Qui est dans la portée d'attaque ?
- Créer un projectile dans la bonne direction
- Gérer les cooldowns entre les coups

---

### `ZombieManager` — Le gestionnaire de zombies
**Fichier :** `model/zombie_manager.py`

S'occupe de tout ce qui concerne les zombies au niveau du jeu :
- Faire apparaître les zombies en début de partie  
- Les déplacer vers le robot à chaque frame  
- Gérer leurs attaques au contact  
- Faire réapparaître une nouvelle vague si tous les zombies sont morts (mode survie)

---

### `ProjectileSystem` — Le gestionnaire de projectiles
**Fichier :** `model/systems/projectile_system.py`

Fait avancer chaque projectile, vérifie les collisions avec les zombies et les obstacles destructibles, et notifie le `GameModel` quand quelque chose est touché (via un système de callbacks).

---

### `ReloadPointSystem` — Le gestionnaire de rechargement
**Fichier :** `model/systems/reload_system.py`

Surveille le niveau de munitions. Quand il est trop bas et qu'il n'y a aucun point de recharge, il en fait apparaître un. Vérifie aussi si le robot passe dessus pour lui redonner des munitions.

---

### `AIAgent` — L'intelligence artificielle
**Fichier :** `ai_agent.py`

L'agent autonome qui remplace le joueur. Il choisit quoi faire à chaque instant selon **4 états** :

| État | Ce que fait le robot |
|------|----------------------|
| **COMBAT** | S'approche du zombie le plus menaçant, frappe ou tire |
| **FUITE** | S'éloigne des zombies (HP bas, trop entouré) |
| **RECHARGE** | Va chercher un point de rechargement de munitions |
| **SORTIE** | Se dirige vers la porte de sortie pour gagner |

Il gère aussi des situations délicates : se débloquer s'il est coincé, contourner les obstacles, tirer en opportuniste même en fuite.

---

### `Controller` — Le clavier du joueur
**Fichier :** `controller.py`

Lit les touches appuyées et les convertit en commandes identiques à celles de l'IA : `{v, w, attack, shoot}`. Cela permet de **brancher** soit le joueur, soit l'IA, sans changer le reste du code.

| Touche | Action |
|--------|--------|
| ↑ / ↓ | Avancer / Reculer |
| ← / → | Tourner à gauche / droite |
| Espace | Attaque au corps à corps |
| Ctrl | Tirer |
| P | Pause |
| Échap | Quitter |

---

### `GameView` — L'affichage
**Fichier :** `view.py`

Dessine tout ce qu'on voit à l'écran à chaque frame :
- Le sol avec sa grille sombre
- Les obstacles, zombies, robot, projectiles, points de reload
- Les effets visuels (particules de sang, flash d'explosion)
- Le HUD (barre de vie, énergie, munitions, score)
- La minimap dans un coin
- Les écrans de game over ou victoire

Elle réagit aussi aux événements du jeu pour ajouter des effets : tremblement d'écran quand un zombie meurt ou que le robot prend un coup.

---

## En résumé : qui parle à qui ?

```
Joueur / IA
     │
     ▼ commandes {v, w, attack, shoot}
  GameModel ─────────────────────────────────┐
     │                                        │
     ├─► Robot (se déplace)                   │
     ├─► CombatSystem (attaque / tir)         │
     ├─► ZombieManager (zombies bougent)      │
     ├─► ProjectileSystem (balles volent)     │
     └─► ReloadPointSystem (munitions)        │
                                              │
  GameView ◄────────────────────────────────-┘
     │ (lit l'état du GameModel)
     └─► Affichage Pygame
```

Chaque classe a **une seule responsabilité** : c'est ce qui rend le code lisible et facile à tester.
