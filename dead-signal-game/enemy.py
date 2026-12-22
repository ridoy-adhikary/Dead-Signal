"""The Hollowed (standard enemy) and the Facility Subject (stronger enemy).

States: idle (shamble around home point) -> chase -> attack (wind-up, then
hit if still in range) -> hurt flash -> dead (fade out, then removed).
"""
import math
import random

import collision
from settings import HOLLOWED, SUBJECT, GUNNER_RANGE, GUNNER_WINDUP, GUNNER_COOLDOWN

ANIM_TIME = 0.18
WINDUP = 0.35


class Enemy:
    def __init__(self, kind, x, y, seed=0):
        stats = SUBJECT if kind == "subject" else HOLLOWED
        self.kind = kind
        self.stats = stats
        self.x, self.y = x, y
        self.home = (x, y)
        self.health = stats["health"]
        self.max_health = stats["health"]
        self.state = "idle"
        self.attack_timer = 0.0
        self.windup = 0.0
        self.flash = 0.0
        self.dead_timer = 0.0
        self.anim_time = 0.0
        self.frame = 0
        self.flip = False
        self.rnd = random.Random(seed)
        self.wander_target = None
        self.wander_wait = self.rnd.uniform(0.5, 2.0)
        self.growled = False
        self.radius = stats["radius"]
        self.size = (self.radius * 2, 14 if kind == "hollowed" else 20)

    @property
    def center(self):
        return self.x, self.y - (18 if self.kind == "hollowed" else 26)

    @property
    def alive(self):
        return self.state != "dead"

    @property
    def removable(self):
        return self.state == "dead" and self.dead_timer <= 0

    def take_damage(self, amount, from_x=None, from_y=None, blockers=None):
        if not self.alive:
            return False
        self.health -= amount
        self.flash = 0.12
        self.state = "chase"            # being shot always alerts
        if from_x is not None and blockers is not None:
            kx, ky = collision.normalize(self.x - from_x, self.y - from_y)
            push = 10 if self.kind == "hollowed" else 3
            self.x, self.y, _, _ = collision.move(self.x, self.y, kx * push, ky * push, self.size, blockers)
        if self.health <= 0:
            self.health = 0
            self.state = "dead"
            self.dead_timer = 0.8
            return True
        return False

    def update(self, dt, player, blockers):
        """Returns 'attack' when the player was hit this frame, 'alert' when first spotted."""
        event = None
        self.flash = max(0.0, self.flash - dt)
        if self.state == "dead":
            self.dead_timer -= dt
            return None
        self.attack_timer = max(0.0, self.attack_timer - dt)
        px, py = player.x, player.y
        dist = collision.distance(self.x, self.y, px, py)
        s = self.stats

        if self.state == "idle" and dist < s["detect"] and not player.dead:
            self.state = "chase"
        elif self.state == "chase" and dist > s["lose"]:
            self.state = "idle"
            self.growled = False
        if self.state == "chase" and not self.growled:
            self.growled = True
            event = "alert"

        move_x = move_y = 0.0
        speed = s["speed"]
        if self.windup > 0:
            # committed to an attack: stand still, then strike
            self.windup -= dt
            if self.windup <= 0:
                self.attack_timer = s["attack_cooldown"]
                if dist <= s["attack_range"] + 8 and player.take_damage(s["attack_damage"]):
                    event = "attack"
        elif self.state == "chase":
            speed = s["chase_speed"]
            if dist <= s["attack_range"]:
                if self.attack_timer <= 0:
                    self.windup = WINDUP
            else:
                move_x, move_y = collision.normalize(px - self.x, py - self.y)
        else:
            # idle shamble around the home point
            if self.wander_target is None:
                self.wander_wait -= dt
                if self.wander_wait <= 0:
                    hx, hy = self.home
                    self.wander_target = (hx + self.rnd.uniform(-60, 60), hy + self.rnd.uniform(-40, 40))
            else:
                tx, ty = self.wander_target
                if collision.distance(self.x, self.y, tx, ty) < 4:
                    self.wander_target = None
                    self.wander_wait = self.rnd.uniform(1.0, 3.0)
                else:
                    move_x, move_y = collision.normalize(tx - self.x, ty - self.y)

        if move_x or move_y:
            nx, ny, bx, by = collision.move(self.x, self.y, move_x * speed * dt, move_y * speed * dt,
                                            self.size, blockers)
            if self.state == "idle" and (bx or by):
                self.wander_target = None
                self.wander_wait = 1.0
            self.x, self.y = nx, ny
            if abs(move_x) > 0.2:
                self.flip = move_x < 0
            self.anim_time += dt
            if self.anim_time >= ANIM_TIME * (1.0 if self.state == "chase" else 1.5):
                self.anim_time = 0.0
                self.frame = (self.frame + 1) % 4
        return event

    def health_ratio(self):
        return self.health / self.max_health


def angle_to(ax, ay, bx, by):
    return math.atan2(by - ay, bx - ax)


class Gunner(Enemy):
    """Human pistol guard who aims before firing at the last acquired position."""

    def __init__(self, x, y, seed=0):
        super().__init__("hollowed", x, y, seed)
        self.kind = "gunner"
        self.aim = (0.0, 1.0)

    @property
    def center(self):
        return self.x, self.y - 18

    def update(self, dt, player, blockers):
        import pygame
        self.flash = max(0, self.flash - dt)
        if not self.alive:
            self.dead_timer -= dt
            return None
        self.attack_timer = max(0, self.attack_timer - dt)
        x, y = self.center
        px, py = player.center
        distance = math.hypot(px - x, py - y)
        sight = pygame.Rect(int(min(x, px)), int(min(y, py)),
                            int(abs(px - x)) + 2, int(abs(py - y)) + 2)
        visible = not any(rect.clipline((x, y), (px, py)) for rect in blockers(sight))
        if self.windup > 0:
            self.windup = max(0, self.windup - dt)
            if not visible or player.dead:
                self.windup = 0
                self.attack_timer = 0.4
            elif self.windup == 0:
                self.attack_timer = GUNNER_COOLDOWN
                return "shoot"
            return None
        if distance > 500 or player.dead:
            self.state = "idle"
            return None
        self.state = "chase"
        self.flip = px < x
        if visible and distance <= GUNNER_RANGE:
            if self.attack_timer == 0:
                self.aim = collision.normalize(px - x, py - y)
                self.windup = GUNNER_WINDUP
            return None
        dx, dy = collision.normalize(px - x, py - y)
        self.x, self.y, _, _ = collision.move(
            self.x, self.y, dx * 70 * dt, dy * 70 * dt, self.size, blockers)
        self.anim_time += dt
        self.frame = int(self.anim_time / ANIM_TIME) % 4
        return None
