"""Pistol bullets: straight line, finite lifetime, removed on hit."""
import math

from settings import BULLET_SPEED, BULLET_LIFETIME, BULLET_DAMAGE


class Bullet:
    def __init__(self, x, y, dx, dy, hostile=False):
        self.x, self.y = x, y
        self.dx, self.dy = dx, dy
        from settings import GUNNER_BULLET_SPEED, GUNNER_DAMAGE
        self.hostile = hostile
        self.speed = GUNNER_BULLET_SPEED if hostile else BULLET_SPEED
        self.life = 2.0 if hostile else BULLET_LIFETIME
        self.damage = GUNNER_DAMAGE if hostile else BULLET_DAMAGE
        self.alive = True
        self.prev = (x, y)

    def update(self, dt):
        self.prev = (self.x, self.y)
        self.x += self.dx * self.speed * dt
        self.y += self.dy * self.speed * dt
        self.life -= dt
        if self.life <= 0:
            self.alive = False

    def segment_points(self, steps=4):
        """Sample points between the last and current position so fast bullets don't tunnel."""
        steps = max(steps, math.ceil(math.hypot(self.x - self.prev[0], self.y - self.prev[1]) / 4))
        px, py = self.prev
        return [(px + (self.x - px) * i / steps, py + (self.y - py) * i / steps) for i in range(1, steps + 1)]
