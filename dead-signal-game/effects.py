"""Lightweight visual effects: darkness + flashlight, fog, rain, particles, shake.

Everything is capped and cached so effects never cause stutter.
"""
import math
import random

import pygame

from settings import WIDTH, HEIGHT

MAX_PARTICLES = 220
MAX_RAIN = 160


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size")

    def __init__(self, x, y, vx, vy, life, color, size=2):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.color = color
        self.size = size


class Effects:
    def __init__(self):
        self.particles = []
        self.rain = []
        self.shake_time = 0.0
        self.shake_mag = 0.0
        self.time = 0.0
        self.rnd = random.Random(11)
        self.hurt_flash = 0.0
        self.static = 0.0          # radio-interference overlay strength

    # -- particles -----------------------------------------------------------
    def burst(self, x, y, color, n=8, speed=120, life=0.4, size=2):
        for _ in range(n):
            if len(self.particles) >= MAX_PARTICLES:
                break
            a = self.rnd.uniform(0, math.tau)
            s = self.rnd.uniform(speed * 0.3, speed)
            self.particles.append(Particle(x, y, math.cos(a) * s, math.sin(a) * s,
                                           self.rnd.uniform(life * 0.5, life), color, size))

    def shake(self, magnitude=6, duration=0.25):
        self.shake_mag = max(self.shake_mag, magnitude)
        self.shake_time = max(self.shake_time, duration)

    def update(self, dt, raining=False):
        self.time += dt
        self.hurt_flash = max(0.0, self.hurt_flash - dt)
        self.static = max(0.0, self.static - dt * 0.8)
        if self.shake_time > 0:
            self.shake_time -= dt
            if self.shake_time <= 0:
                self.shake_mag = 0
        alive = []
        for p in self.particles:
            p.life -= dt
            if p.life > 0:
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.vx *= 0.92
                p.vy *= 0.92
                alive.append(p)
        self.particles = alive
        if raining:
            while len(self.rain) < MAX_RAIN:
                self.rain.append([self.rnd.uniform(0, WIDTH + 100), self.rnd.uniform(-HEIGHT, HEIGHT),
                                  self.rnd.uniform(420, 620)])
            for d in self.rain:
                d[1] += d[2] * dt
                d[0] -= d[2] * 0.25 * dt
                if d[1] > HEIGHT:
                    d[0] = self.rnd.uniform(0, WIDTH + 100)
                    d[1] = self.rnd.uniform(-60, -10)
        else:
            self.rain.clear()

    def offset(self):
        if self.shake_time <= 0:
            return 0, 0
        m = self.shake_mag * (self.shake_time / 0.25)
        return int(self.rnd.uniform(-m, m)), int(self.rnd.uniform(-m, m))

    def draw_particles(self, surf, cam_x, cam_y):
        for p in self.particles:
            a = p.life / p.max_life
            c = tuple(int(v * (0.4 + 0.6 * a)) for v in p.color)
            pygame.draw.rect(surf, c, (int(p.x - cam_x), int(p.y - cam_y), p.size, p.size))

    def draw_rain(self, surf):
        for x, y, s in self.rain:
            pygame.draw.line(surf, (110, 124, 140), (int(x), int(y)), (int(x - s * 0.02), int(y + s * 0.03)))


# -- lighting -----------------------------------------------------------------
_mask_cache = {}


def radial_mask(radius, inner_alpha=0):
    """A square surface whose alpha grows from inner_alpha at the centre to 255 at the edge."""
    key = (radius, inner_alpha)
    if key not in _mask_cache:
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        s.fill((0, 0, 0, 255))
        steps = 14
        for i in range(steps):
            t = i / steps                      # 0 = edge, 1 = centre
            r = int(radius * (1 - t))
            a = int(255 - (255 - inner_alpha) * (t ** 0.7))
            pygame.draw.circle(s, (0, 0, 0, a), (radius, radius), max(1, r))
        _mask_cache[key] = s
    return _mask_cache[key]


class Lighting:
    """Darkness overlay with light holes combined using BLEND_RGBA_MIN."""

    def __init__(self):
        self.dark = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.cone = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def render(self, surf, darkness, lights, cone=None, tint=None):
        """lights: list of (screen_x, screen_y, radius, inner_alpha, color or None).
        cone: (sx, sy, angle, length, half_angle) for the flashlight."""
        self.dark.fill((0, 0, 0, darkness))
        self.glow.fill((0, 0, 0, 0))
        for (x, y, radius, inner, color) in lights:
            if x < -radius or y < -radius or x > WIDTH + radius or y > HEIGHT + radius:
                continue
            m = radial_mask(int(radius), inner)
            self.dark.blit(m, (int(x - radius), int(y - radius)), special_flags=pygame.BLEND_RGBA_MIN)
            if color:
                pygame.draw.circle(self.glow, color + (16,), (int(x), int(y)), int(radius * 0.6))
        if cone:
            sx, sy, ang, length, half = cone
            self.cone.fill((0, 0, 0, 255))
            layers = 6
            for i in range(layers):
                t = i / (layers - 1)          # 0 outer .. 1 inner
                ln = length * (1 - 0.35 * t)
                ha = half * (1 - 0.45 * t)
                a = int(min(darkness, 255) * (0.75 - 0.7 * t))
                pts = [(sx, sy)]
                for k in range(9):
                    aa = ang - ha + 2 * ha * k / 8
                    pts.append((sx + math.cos(aa) * ln, sy + math.sin(aa) * ln))
                pygame.draw.polygon(self.cone, (0, 0, 0, max(0, a)), pts)
            self.dark.blit(self.cone, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surf.blit(self.glow, (0, 0))
        surf.blit(self.dark, (0, 0))
        if tint:
            t = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            t.fill(tint)
            surf.blit(t, (0, 0))


_fog = None


def fog_surface():
    global _fog
    if _fog is None:
        rnd = random.Random(5)
        _fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for _ in range(26):
            w = rnd.randint(200, 420)
            h = rnd.randint(60, 140)
            x = rnd.randint(-100, WIDTH)
            y = rnd.randint(-40, HEIGHT)
            for i in range(6):
                ring = pygame.Surface((w, h), pygame.SRCALPHA)
                pygame.draw.ellipse(ring, (150, 160, 170, 3), (i * w // 14, i * h // 14, w - i * w // 7, h - i * h // 7))
                _fog.blit(ring, (x, y))
    return _fog


def draw_fog(surf, offset_x, offset_y):
    """Two slowly drifting fog layers (parallax: scenery only, no collision)."""
    f = fog_surface()
    for layer, speed in ((0, 0.25), (1, 0.45)):
        ox = int((offset_x * speed + layer * 300) % WIDTH)
        oy = int((offset_y * speed + layer * 170) % HEIGHT)
        for dx in (-WIDTH, 0):
            for dy in (-HEIGHT, 0):
                surf.blit(f, (ox + dx, oy + dy))


def draw_static(surf, strength, rnd):
    """Radio interference: scan lines + noise blocks."""
    if strength <= 0:
        return
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    a = int(60 * min(1.0, strength))
    for y in range(0, HEIGHT, 4):
        pygame.draw.line(s, (200, 220, 230, a // 3), (0, y), (WIDTH, y))
    for _ in range(int(40 * min(1.0, strength))):
        x = rnd.randrange(WIDTH)
        y = rnd.randrange(HEIGHT)
        pygame.draw.rect(s, (220, 230, 240, a), (x, y, rnd.randint(10, 80), 2))
    surf.blit(s, (0, 0))
