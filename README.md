# Robot Survivor 2045 - NeoTech Labs Incident

Jeu 2D de survie en Python/Pygame, realise dans le cadre du cours de POO robotique mobile.
Le joueur controle le robot RX-7 dans une ville infectee, combat des vagues de zombies et doit atteindre la sortie pour gagner.

## Objectifs du projet

- Mettre en oeuvre une architecture orientee objet (MVC + separation par responsabilites).
- Proposer un gameplay temps reel avec combat, munitions, energie, obstacles et vague d'ennemis.
- Produire un projet configurable, testable et executable via une CLI.

## Scenario

En 2045, une experience scientifique de la societe NeoTech Labs tourne mal.
Un virus inconnu transforme les humains en zombies agressifs. La ville est en quarantaine,
les batiments sont detruits, les rues encombrees d'obstacles.

Seul un robot militaire experimental, RX-7, peut survivre et combattre les zombies.
Le joueur incarne RX-7 et doit eliminer les menaces puis atteindre la sortie (EXIT).

## Fonctionnalites principales

- Architecture MVC avec modules specialises.
- Rendu procedural des entites (robot, zombies, boss, obstacles).
- Systeme de combat melee + projectiles.
- Gestion munitions, points de recharge et energie du robot.
- 4 types de zombies + boss, avec comportements differencies.
- HUD, minimap, overlays victoire/defaite et effets visuels (particules, shake).
- Generation proceduralle de l'environnement et obstacles destructibles.
- Mode manuel clavier et mode IA autonome.
- Configuration JSON + options en ligne de commande.

## Prerequis

- Python 3.11 ou plus recent.
- Environnement virtuel recommande.
- OS testes: Windows et Linux.

## Installation

```bash
# Se placer a la racine du projet
cd robotique-V2

# Creer un environnement virtuel
python -m venv .venv

# Activer l'environnement
source .venv/bin/activate            # Linux/Mac
# .\.venv\Scripts\Activate.ps1         # Windows PowerShell
# .venv\Scripts\activate.bat          # Windows CMD

# Installer le package en editable
pip install -e .
```

La commande pip install -e . installe les dependances runtime necessaires au lancement du jeu (pygame) et enregistre le script CLI robot-survivor.

## Lancement rapide

```bash
# Lancement par defaut
robot-survivor

# Avec options utiles
robot-survivor --seed 42 --fps 30 --debug
robot-survivor --mode ai
robot-survivor --config config/default.json
```

Sous Windows, si le venv n'est pas active:

```powershell
.\.venv\Scripts\robot-survivor.exe --help
```

## Commandes CLI

| Option | Description |
|---|---|
| --config | Chemin vers un fichier JSON de configuration |
| --seed | Seed aleatoire pour reproduire une partie |
| --debug | Active les logs detailes |
| --fps | Force la limite FPS |
| --mode {manual,ai} | Mode clavier ou agent autonome |

## Controles (mode manuel)

| Touche | Action |
|---|---|
| Fleches Haut/Bas | Avancer / Reculer |
| Fleches Gauche/Droite | Rotation gauche / droite |
| Espace | Attaque melee |
| Ctrl gauche/droite | Tir projectile |
| P | Pause |
| Echap | Quitter |

## Entites de jeu

| Entite | PV | Attaque | Particularite |
|---|---|---|---|
| Robot RX-7 | 100 | 2 / coup | Canon + melee, energie limitee |
| Zombie normal | 4 | 1 | Poursuit le robot |
| Zombie rapide | 4 | 1 | Plus rapide |
| Zombie tank | 6 | 1.25 | Plus resistant, plus lent |
| Zombie lurker | 4 | 1 | Mobilite contextuelle |
| Boss zombie | 12 | 3 | Plus dangereux, effets speciaux |

## Architecture technique

Le code est organise en package Python sous src/robot_survivor avec un point d'entree CLI.

```text
src/robot_survivor/
|- main.py                 # Boucle principale, parsing CLI, wiring MVC
|- config.py               # Chargement de la configuration JSON
|- input_provider.py       # Strategie d'entree (humain / IA)
|- ai_agent.py             # Logique de decision de l'agent autonome
|- view.py                 # Rendu global pygame (camera, HUD, overlays)
|- renderers/              # Rendus specialises (HUD, minimap, overlays)
|- particles.py            # Effets visuels particulaires
|- sprites.py              # Dessin procedural des entites
|- event_detector.py       # Detection d'evenements de gameplay
`- model/
   |- game_model.py        # Etat global du jeu + update frame
   |- entities.py          # Entites et structures metier
   |- combat_system.py     # Regles de combat et collisions d'attaque
   |- zombie_manager.py    # Gestion spawn/comportements zombies
   |- environment.py       # Monde, limites et placement
   `- systems/             # Sous-systemes projectiles et recharge
```

### Flux d'execution

- main.py lit les arguments et la config.
- Un provider d'entree est choisi selon le mode (manual ou ai).
- A chaque frame: lecture commandes -> update model -> rendu view.
- Les overlays de fin (victoire/defaite) s'affichent selon l'etat du model.

## Configuration

Le fichier [config/default.json](config/default.json) centralise les parametres de gameplay.
Sections importantes:

- world: dimensions et echelle du monde.
- robot: PV, rayon, vitesses maximale lineaire/angulaire.
- combat: degats, cooldowns, munitions et projectile.
- energy: couts et regeneration.
- spawn: nombre/types d'ennemis, boss, logique de vagues.
- obstacles: generation et densite des obstacles.
- ai: niveau de logs et comportement de l'agent.

## Tests et qualite

```bash
# Outils de developpement
pip install -e ".[dev]"

# Lancer les tests
pytest

# Lint (optionnel)
ruff check .
```

Le projet contient des tests unitaires sur la cinematique, collisions, combat, IA, spawns et conditions de victoire/defaite.

## Depannage rapide

- Commande robot-survivor introuvable: verifier que le venv est active.
- Fenetre qui ne s'ouvre pas: verifier l'installation de pygame et le support graphique local.
- Erreur de config JSON: valider la syntaxe du fichier passe a --config.

## Documentation complementaire

- Guide simplifie: [docs/GUIDE_SIMPLIFIE.md](docs/GUIDE_SIMPLIFIE.md)
- Reference technique: [docs/REFERENCE_TECHNIQUE.md](docs/REFERENCE_TECHNIQUE.md)

## Auteurs

- **Imen Ben Mansour**
- **Ariel DJOUE**

Projet realise dans le cadre du cours POO pour la robotique mobile,
M2 Universite Catholique de Lille / IMT Nord Europe, 2025-2026.
