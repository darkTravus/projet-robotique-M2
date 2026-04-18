import random
import math
from .obstacles import CircleObstacle, RectangleObstacle, DestructibleObstacle


class Environment:

    def __init__(self, config, seed=None):

        self.width = config["world"]["width"]
        self.height = config["world"]["height"]

        rng = random.Random(seed)

        self.obstacles = []
        self.destructibles = []

        ocfg = config.get("obstacles", {})
        pattern = ocfg.get("pattern", "random")

        if pattern == "walls":
            self._generate_walls(ocfg, rng)
        elif pattern == "corridor":
            self._generate_corridor(ocfg, rng)
        elif pattern == "structured":
            self._generate_structured(ocfg, rng)
        elif pattern == "grid":
            self._generate_grid(ocfg, rng)
        else:  # default: random
            self._generate_random(ocfg, rng)

        # Générer obstacles destructibles après les obstacles statiques
        self._generate_destructibles(ocfg, rng)

    def _generate_random(self, ocfg, rng):
        """Génération aléatoire pure d'obstacles"""
        types = ocfg.get("types", ["circle"])

        for _ in range(ocfg.get("count", 0)):
            shape = rng.choice(types)

            if shape == "rectangle":
                w = rng.uniform(
                    ocfg.get("rect_width_min", 1.0),
                    ocfg.get("rect_width_max", 3.0),
                )
                h = rng.uniform(
                    ocfg.get("rect_height_min", 1.0),
                    ocfg.get("rect_height_max", 3.0),
                )
                x = rng.uniform(w / 2, self.width - w / 2)
                y = rng.uniform(h / 2, self.height - h / 2)
                self.obstacles.append(RectangleObstacle(x, y, w, h))

            else:
                r = rng.uniform(
                    ocfg.get("radius_min", 0.4),
                    ocfg.get("radius_max", 1.2),
                )
                x = rng.uniform(r, self.width - r)
                y = rng.uniform(r, self.height - r)
                self.obstacles.append(CircleObstacle(x, y, r))

    def _rect_collides_with_obstacles(self, x, y, w, h, margin=0.3):
        """Vérifie si un rectangle colliderat avec les obstacles existants + marge"""
        test_rect = RectangleObstacle(x, y, w + margin * 2, h + margin * 2)
        
        for o in self.obstacles:
            if o.collides_circle(x, y, max(w, h) / 2 + margin):
                return True
        
        return False

    def _generate_walls(self, ocfg, rng):
        """Génération avec murs horizontaux et verticaux + cercles sans chevauchement"""
        wall_width = ocfg.get("wall_width", 0.5)
        wall_length = ocfg.get("wall_length", 5.0)
        num_walls = ocfg.get("count", 4)
        max_attempts = ocfg.get("max_placement_attempts", 20)

        # 70% rectangles (murs), 30% cercles
        num_rect = max(1, int(num_walls * 0.7))
        num_circle = num_walls - num_rect

        # Diviser l'espace en zones pour meilleure distribution
        zones_x = ocfg.get("zones_x", 2)
        zones_y = ocfg.get("zones_y", 2)
        zone_width = self.width / zones_x
        zone_height = self.height / zones_y

        placed_walls = 0

        # Générer murs rectangulaires avec vérification collision
        for wall_idx in range(num_rect):
            zone_ix = wall_idx % zones_x
            zone_iy = (wall_idx // zones_x) % zones_y

            zone_x_min = zone_ix * zone_width + 1
            zone_x_max = (zone_ix + 1) * zone_width - 1
            zone_y_min = zone_iy * zone_height + 1
            zone_y_max = (zone_iy + 1) * zone_height - 1

            for attempt in range(max_attempts):
                is_horizontal = rng.choice([True, False])

                if is_horizontal:
                    w = rng.uniform(wall_length * 0.6, wall_length * 0.95)
                    h = wall_width
                    x = rng.uniform(max(w / 2 + 0.5, zone_x_min), min(zone_x_max - w / 2, self.width - w / 2 - 1))
                    y = rng.uniform(max(h / 2 + 0.5, zone_y_min), min(zone_y_max - h / 2, self.height - h / 2 - 1))
                else:
                    w = wall_width
                    h = rng.uniform(wall_length * 0.6, wall_length * 0.95)
                    x = rng.uniform(max(w / 2 + 0.5, zone_x_min), min(zone_x_max - w / 2, self.width - w / 2 - 1))
                    y = rng.uniform(max(h / 2 + 0.5, zone_y_min), min(zone_y_max - h / 2, self.height - h / 2 - 1))

                # Vérifier absence de collision
                if not self._rect_collides_with_obstacles(x, y, w, h, margin=0.4):
                    self.obstacles.append(RectangleObstacle(x, y, w, h))
                    placed_walls += 1
                    break

        # Générer cercles dispersés sans chevauchement
        for circle_idx in range(num_circle):
            for attempt in range(max_attempts):
                r = rng.uniform(0.4, 0.9)
                x = rng.uniform(r + 1.5, self.width - r - 1.5)
                y = rng.uniform(r + 1.5, self.height - r - 1.5)

                # Vérifier collision avec obstacles existants
                collision = False
                for o in self.obstacles:
                    if o.collides_circle(x, y, r + 0.3):
                        collision = True
                        break

                if not collision:
                    self.obstacles.append(CircleObstacle(x, y, r))
                    break

    def _generate_corridor(self, ocfg, rng):
        """Génération avec couloirs (passages sûrs entre sections)"""
        wall_thickness = ocfg.get("wall_thickness", 0.6)
        min_passage_width = ocfg.get("corridor_width", 2.0)
        num_sections = ocfg.get("count", 3)

        for i in range(num_sections):
            y_pos = (self.height / (num_sections + 1)) * (i + 1)

            # Passage aléatoire assurant un minimum de largeur libre
            passage_x = rng.uniform(min_passage_width + 1, self.width - min_passage_width - 1)

            # Mur gauche (n'atteint pas le passage)
            left_length = passage_x - min_passage_width / 2 - 0.5
            if left_length > 1:
                left_x = left_length / 2
                self.obstacles.append(RectangleObstacle(left_x, y_pos, left_length, wall_thickness))

            # Mur droit (ne coupe pas le passage)
            right_start = passage_x + min_passage_width / 2 + 0.5
            right_length = self.width - right_start
            if right_length > 1:
                right_x = right_start + right_length / 2
                self.obstacles.append(RectangleObstacle(right_x, y_pos, right_length, wall_thickness))

    def _generate_structured(self, ocfg, rng):
        """Génération structurée: couloirs + obstacles divers garantissant navigation"""
        wall_thickness = ocfg.get("wall_thickness", 0.6)
        min_passage_width = ocfg.get("corridor_width", 2.5)
        num_sections = ocfg.get("count", 4)

        # Créer couloirs verticaux structurés
        for i in range(num_sections):
            y_pos = (self.height / (num_sections + 1)) * (i + 1)

            # Passage central aléatoire
            passage_x = rng.uniform(min_passage_width + 2, self.width - min_passage_width - 2)

            # Mur gauche partiel
            left_length = passage_x - min_passage_width / 2 - 0.8
            if left_length > 1.5:
                left_x = left_length / 2 + 0.5
                left_gap = rng.uniform(0, left_x - 1) if left_x > 2 else 0.5
                self.obstacles.append(RectangleObstacle(left_gap, y_pos, left_length - left_gap * 2, wall_thickness))

            # Mur droit partiel
            right_start = passage_x + min_passage_width / 2 + 0.8
            right_length = self.width - right_start
            if right_length > 1.5:
                right_gap = rng.uniform(0, right_length - 1) if right_length > 2 else 0.5
                right_x = right_start + right_gap
                self.obstacles.append(RectangleObstacle(right_x, y_pos, right_length - right_gap * 2, wall_thickness))

        # Ajouter décoration: cercles et petits obstacles dans les passages
        decorations = ocfg.get("decorations", 5)
        for _ in range(decorations):
            r = rng.uniform(0.3, 0.8)
            x = rng.uniform(r + 1, self.width - r - 1)
            y = rng.uniform(r + 1, self.height - r - 1)
            self.obstacles.append(CircleObstacle(x, y, r))

    def _generate_grid(self, ocfg, rng):
        """Génération en grille régulière d'obstacles"""
        grid_x = ocfg.get("grid_cols", 3)
        grid_y = ocfg.get("grid_rows", 2)
        cell_width = self.width / grid_x
        cell_height = self.height / grid_y

        for iy in range(grid_y):
            for ix in range(grid_x):
                if rng.random() < ocfg.get("grid_fill", 0.5):
                    x = (ix + 0.5) * cell_width + rng.uniform(-cell_width * 0.2, cell_width * 0.2)
                    y = (iy + 0.5) * cell_height + rng.uniform(-cell_height * 0.2, cell_height * 0.2)
                    r = rng.uniform(0.4, 1.0)
                    self.obstacles.append(CircleObstacle(x, y, r))

    def _generate_destructibles(self, ocfg, rng):
        """Génère des obstacles destructibles sans chevauchement"""
        destructible_count = ocfg.get("destructible_count", 3)
        destructible_hp = ocfg.get("destructible_hp", 5)
        destructible_radius_min = ocfg.get("destructible_radius_min", 0.3)
        destructible_radius_max = ocfg.get("destructible_radius_max", 0.7)
        max_attempts = ocfg.get("max_placement_attempts", 20)

        for _ in range(destructible_count):
            for attempt in range(max_attempts):
                r = rng.uniform(destructible_radius_min, destructible_radius_max)
                x = rng.uniform(r + 1.5, self.width - r - 1.5)
                y = rng.uniform(r + 1.5, self.height - r - 1.5)

                # Vérifier collision avec obstacles statiques ET destructibles
                collision = False

                # Vérifier avec obstacles statiques
                for o in self.obstacles:
                    if o.collides_circle(x, y, r + 0.3):
                        collision = True
                        break

                # Vérifier avec destructibles déjà générés
                if not collision:
                    for d in self.destructibles:
                        if d.collides_circle(x, y, r + 0.3):
                            collision = True
                            break

                if not collision:
                    self.destructibles.append(DestructibleObstacle(x, y, r, hp=destructible_hp))
                    break


    def inside(self, x, y, r):
        return r <= x <= self.width - r and r <= y <= self.height - r

    def is_in_obstacle(self, x, y, r):
        for o in self.obstacles:
            if o.collides_circle(x, y, r):
                return True
        return False

    def collides(self, x, y, r):
        if not self.inside(x, y, r):
            return True

        for o in self.obstacles:
            if o.collides_circle(x, y, r):
                return True

        for d in self.destructibles:
            if d.collides_circle(x, y, r):
                return True

        return False