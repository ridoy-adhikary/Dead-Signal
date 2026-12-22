"""Driving section: a short top-down run along the old highway.

The road scrolls; the car moves forward (world y decreases) and steers left
and right. Obstacles damage the car and kill speed; fuel cans refill fuel.
Reaching ROAD_LENGTH exits driving mode at the facility gate.
"""
import math
import random

import pygame

from settings import (CAR_MAX_SPEED, CAR_REVERSE_SPEED, CAR_ACCEL, CAR_BRAKE, CAR_FRICTION,
                      CAR_STEER, CAR_MAX_HEALTH, CAR_START_FUEL, CAR_FUEL_BURN, CAR_IDLE_BURN,
                      FUEL_PICKUP, ROAD_LENGTH, ROAD_LEFT, ROAD_RIGHT)

CAR_W, CAR_H = 50, 86

OBSTACLE_SIZES = {
    "cone": (22, 22, 6, True),          # w, h, damage, destroyed on hit
    "wreck": (58, 90, 16, False),
    "fallen_tree": (150, 34, 18, False),
    "barrier": (64, 26, 10, True),
    "hollowed": (30, 30, 8, True),
    "fuel": (26, 26, 0, True),
}


class Obstacle:
    def __init__(self, kind, x, y):
        self.kind = kind
        w, h, dmg, breakable = OBSTACLE_SIZES[kind]
        self.rect = pygame.Rect(int(x - w / 2), int(y - h / 2), w, h)
        self.damage = dmg
        self.breakable = breakable
        self.alive = True
        self.frame = 0


def build_route(seed=3):
    """A fixed, fair route: every row of obstacles leaves a gap of at least 110px."""
    rnd = random.Random(seed)
    obs = []
    y = -500
    lane_w = ROAD_RIGHT - ROAD_LEFT
    fuel_every = 3
    i = 0
    while y > -(ROAD_LENGTH - 500):
        i += 1
        pattern = rnd.choice(["cones", "wreck", "tree_left", "tree_right", "hollowed", "barrier"])
        if pattern == "cones":
            gap = rnd.randint(0, 2)
            for k in range(3):
                if k != gap:
                    obs.append(Obstacle("cone", ROAD_LEFT + lane_w * (k + 0.5) / 3, y))
        elif pattern == "wreck":
            x = rnd.choice([ROAD_LEFT + 70, ROAD_RIGHT - 70, (ROAD_LEFT + ROAD_RIGHT) / 2])
            obs.append(Obstacle("wreck", x, y))
        elif pattern == "tree_left":
            obs.append(Obstacle("fallen_tree", ROAD_LEFT + 75, y))
        elif pattern == "tree_right":
            obs.append(Obstacle("fallen_tree", ROAD_RIGHT - 75, y))
        elif pattern == "hollowed":
            for _ in range(2):
                obs.append(Obstacle("hollowed", rnd.uniform(ROAD_LEFT + 30, ROAD_RIGHT - 30), y + rnd.uniform(-60, 60)))
        else:
            side = rnd.choice([0, 1])
            x0 = ROAD_LEFT + 40 if side == 0 else ROAD_RIGHT - 160
            obs.append(Obstacle("barrier", x0, y))
            obs.append(Obstacle("barrier", x0 + 70, y))
        if i % fuel_every == 0:
            obs.append(Obstacle("fuel", rnd.uniform(ROAD_LEFT + 40, ROAD_RIGHT - 40), y - 200))
        y -= rnd.randint(380, 520)
    return obs


class Vehicle:
    def __init__(self):
        self.x = (ROAD_LEFT + ROAD_RIGHT) / 2
        self.y = 0.0                      # world y; goal is at -ROAD_LENGTH
        self.speed = 0.0
        self.steer = 0.0
        self.fuel = float(CAR_START_FUEL)
        self.health = float(CAR_MAX_HEALTH)
        self.max_speed = CAR_MAX_SPEED
        self.hit_timer = 0.0
        self.obstacles = build_route()
        self.finished = False
        self.failed = None                # reason string when failed
        self.stall_timer = 0.0

    @property
    def progress(self):
        return max(0.0, min(1.0, -self.y / ROAD_LENGTH))

    def rect(self):
        return pygame.Rect(int(self.x - CAR_W / 2), int(self.y - CAR_H / 2), CAR_W, CAR_H)

    def update(self, dt, accel, brake, steer):
        """accel / brake are booleans, steer is -1..1. Returns a list of event names."""
        events = []
        if self.finished or self.failed:
            return events
        self.hit_timer = max(0.0, self.hit_timer - dt)
        has_fuel = self.fuel > 0
        if accel and has_fuel:
            self.speed += CAR_ACCEL * dt
            self.fuel -= CAR_FUEL_BURN * dt
        elif brake:
            if self.speed > 0:
                self.speed -= CAR_BRAKE * dt
            elif has_fuel:
                self.speed -= CAR_ACCEL * 0.5 * dt
                self.fuel -= CAR_FUEL_BURN * 0.5 * dt
        else:
            if self.speed > 0:
                self.speed = max(0.0, self.speed - CAR_FRICTION * dt)
            elif self.speed < 0:
                self.speed = min(0.0, self.speed + CAR_FRICTION * dt)
        if has_fuel:
            self.fuel -= CAR_IDLE_BURN * dt
        self.fuel = max(0.0, self.fuel)
        self.speed = max(-CAR_REVERSE_SPEED, min(self.max_speed, self.speed))

        # steering only works while rolling, and is gentler at a crawl
        grip = min(1.0, abs(self.speed) / 120.0)
        self.steer = steer
        self.x += steer * CAR_STEER * grip * dt
        if self.x - CAR_W / 2 < ROAD_LEFT:
            self.x = ROAD_LEFT + CAR_W / 2
            if abs(self.speed) > 80:
                self.speed *= 0.9
        if self.x + CAR_W / 2 > ROAD_RIGHT:
            self.x = ROAD_RIGHT - CAR_W / 2
            if abs(self.speed) > 80:
                self.speed *= 0.9
        self.y -= self.speed * dt
        self.y = min(self.y, 120.0)       # can't reverse far past the start

        car = self.rect()
        for ob in self.obstacles:
            if not ob.alive or not car.colliderect(ob.rect):
                continue
            if ob.kind == "fuel":
                ob.alive = False
                self.fuel = min(100.0, self.fuel + FUEL_PICKUP)
                events.append("fuel")
                continue
            impact = abs(self.speed) / self.max_speed
            if ob.breakable:
                ob.alive = False
                self.health = max(0.0, self.health - ob.damage * (0.3 + 0.7 * impact))
                self.speed *= 0.65
                self.hit_timer = 0.3
                events.append("splat" if ob.kind == "hollowed" else "bump")
                continue
            axis, amount = self._push_out(ob)
            if self.hit_timer > 0:
                continue          # already hurt by this obstacle: just keep the car out
            self.hit_timer = 0.6
            if axis == "x":
                # side scrape: small damage, keep most of the speed
                self.health = max(0.0, self.health - ob.damage * 0.25)
                self.speed *= 0.8
                events.append("bump")
            else:
                self.health = max(0.0, self.health - ob.damage * (0.3 + 0.7 * impact))
                self.speed = -40.0 if self.speed > 0 else 40.0
                events.append("crash")

        if self.health <= 0:
            self.failed = "The car is wrecked."
            events.append("wrecked")
        elif self.fuel <= 0 and abs(self.speed) < 1:
            self.stall_timer += dt
            if self.stall_timer > 1.0:
                self.failed = "Out of fuel on the highway."
                events.append("stalled")
        else:
            self.stall_timer = 0.0
        if self.y <= -ROAD_LENGTH:
            self.finished = True
            events.append("finished")
        return events

    def _push_out(self, ob):
        """Move the car out of a solid obstacle along the smallest overlap (never forwards)."""
        car = self.rect()
        options = [
            (car.right - ob.rect.left, "x", -1),     # push left
            (ob.rect.right - car.left, "x", 1),      # push right
            (ob.rect.bottom - car.top, "y", 1),      # push back (down the screen)
        ]
        amount, axis, sign = min(options)
        if axis == "x":
            self.x += sign * (amount + 1)
            if self.x - CAR_W / 2 < ROAD_LEFT or self.x + CAR_W / 2 > ROAD_RIGHT:
                # no room on that side: push back instead
                self.x -= sign * (amount + 1)
                axis, amount = "y", ob.rect.bottom - car.top
                self.y += amount + 1
        else:
            self.y += amount + 1
        return axis, amount


class TownCar:
    """Persistent town car with steering, collision and safe dismount positions."""

    def __init__(self, interactable):
        self.item = interactable
        self.x, self.y = interactable.rect.center
        self.angle = 0.0
        self.speed = 0.0
        self.occupied = False

    def update(self, dt, throttle, steer, area):
        self.speed += throttle * 180 * dt
        if not throttle:
            self.speed *= max(0.0, 1 - 4 * dt)
        self.speed = max(-100, min(260, self.speed))
        steps = max(1, math.ceil(abs(self.speed) * dt / 6))
        for _ in range(steps):
            step = dt / steps
            angle = self.angle - steer * 100 * step * min(1, abs(self.speed) / 60)
            if self.speed < 0:
                angle = self.angle + steer * 100 * step
            radians = math.radians(angle)
            x = self.x - math.sin(radians) * self.speed * step
            y = self.y - math.cos(radians) * self.speed * step
            width = math.ceil(abs(math.cos(radians)) * 52 + abs(math.sin(radians)) * 80)
            height = math.ceil(abs(math.cos(radians)) * 80 + abs(math.sin(radians)) * 52)
            rect = pygame.Rect(0, 0, width, height)
            rect.center = (round(x), round(y))
            hits = [r for r in area.blockers(rect) if r is not self.item.rect]
            if hits:
                self.speed = 0.0
                break
            self.x, self.y, self.angle = x, y, angle
            self.item.rect = rect
            self.item.x, self.item.y = x, y

    def exit_position(self, area):
        from collision import feet_rect
        from player import HITBOX
        rect = self.item.rect
        for x, y in ((rect.left - 16, rect.centery + 6),
                     (rect.right + 16, rect.centery + 6),
                     (rect.centerx, rect.bottom + 20),
                     (rect.centerx, rect.top - 8)):
            if not area.blockers(feet_rect(x, y, *HITBOX)):
                return x, y
        return None
