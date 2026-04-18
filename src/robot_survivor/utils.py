import math


def normalize_angle(theta: float) -> float:
    while theta > math.pi:
        theta -= 2 * math.pi
    while theta < -math.pi:
        theta += 2 * math.pi
    return theta


def dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)