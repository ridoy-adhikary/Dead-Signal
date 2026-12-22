"""Procedural pixel art.

Sprites are painted in code and cached. Most use small surfaces scaled up
2x with nearest-neighbour scaling. Daniel is drawn at his display size.
Drop PNGs into assets/images later to replace any of these.
"""
import math
import random
import pygame

SCALE = 2

# Palette (art bible: charcoal, blue-gray, desaturated green, muted brown)
SKIN = (214, 180, 150)
SKIN_SH = (170, 136, 112)
HAIR = (34, 28, 26)
JACKET = (208, 202, 180)
JACKET_HI = (239, 234, 214)
JACKET_SH = (128, 127, 114)
SHIRT = (66, 82, 96)
TROUSER = (69, 86, 100)
BOOT = (49, 53, 56)
BAG = (110, 80, 50)
TORCH = (190, 190, 196)
BEAM = (250, 232, 160)

HOL = (96, 112, 92)
HOL_SH = (62, 74, 60)
HOL_DK = (40, 48, 40)
HOL_RED = (140, 36, 36)

_cache = {}


def _new(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def _up(surf, scale=SCALE):
    w, h = surf.get_size()
    return pygame.transform.scale(surf, (w * scale, h * scale))


def _r(s, c, x, y, w, h):
    pygame.draw.rect(s, c, (x, y, w, h))


# ---------------------------------------------------------------------------
# Daniel
# ---------------------------------------------------------------------------
def _daniel(direction, frame, pose="walk"):
    s = _new(44, 64)
    stride = (0, 1, 0, -1)[frame % 4] if pose == "walk" else 0
    bob = abs(stride)
    side = direction in ("left", "right")
    back = direction == "up"

    def polygon(color, points):
        pygame.draw.polygon(s, color, [(x, y + bob) for x, y in points])

    # Articulated legs with alternating steps. Keep the stance near the foot anchor.
    for hip, step, color in ((18, -stride, TROUSER), (26, stride, (99, 118, 132))):
        knee = hip + step * (5 if side else 1)
        foot = hip + step * (8 if side else 2)
        sole = 63 - bob - max(0, step if not back else -step) * 4
        polygon(color, [(hip - 4, 38), (hip + 4, 38), (knee + 4, 49),
                        (foot + 3, sole - 5), (foot - 3, sole - 5), (knee - 4, 49)])
        toe = 6 if side else 4
        polygon(BOOT, [(foot - 3, sole - 6), (foot + 3, sole - 6),
                       (foot + toe, sole - 2), (foot + toe, sole),
                       (foot - 4, sole), (foot - 4, sole - 3)])

    # Tapered coat, sleeves and shoulder bag.
    polygon(BAG, [(9, 27), (17, 27), (18, 43), (8, 44), (6, 37)])
    polygon(JACKET_SH, [(15, 17), (28, 17), (35, 22), (32, 33),
                        (30, 42), (14, 42), (12, 31), (9, 23)])
    polygon(JACKET, [(16, 18), (28, 18), (32, 23), (28, 40),
                      (15, 40), (13, 24)])
    if back:
        polygon(BAG, [(16, 23), (28, 23), (29, 36), (16, 37)])
        polygon((142, 106, 70), [(16, 23), (28, 23), (28, 26), (16, 27)])
    elif not side:
        polygon(SHIRT, [(18, 18), (26, 18), (24, 32), (21, 39)])
        polygon((142, 106, 70), [(13, 21), (16, 20), (29, 39), (27, 40)])

    if side:
        polygon(JACKET_HI, [(22, 20), (28, 22), (28, 29), (35, 27),
                            (37, 32), (25, 36), (21, 32)])
        polygon(SKIN, [(34, 28), (39, 28), (39, 32), (35, 33)])
        _r(s, SHIRT, 33, 28 + bob, 4, 5)
        _r(s, TORCH, 37, 27 + bob, 6, 4)
        _r(s, BEAM, 42, 27 + bob, 2, 4)
    else:
        for x, swing in ((11, stride), (33, -stride)):
            wrist = 36 + swing * 2
            polygon(JACKET_HI, [(x - 3, 22), (x + 3, 23), (x + 2, wrist),
                                (x - 4, wrist), (x - 5, 29)])
            _r(s, SHIRT, x - 4, wrist - 2 + bob, 6, 3)
            _r(s, SKIN_SH, x - 3, wrist + bob, 5, 4)
        _r(s, TORCH, 33, 39 + bob - stride * 2, 5, 5)
        _r(s, BEAM, 34, 43 + bob - stride * 2, 4, 2)

    # A smaller head and longer limbs give Daniel adult proportions.
    _r(s, SKIN_SH, 19, 13 + bob, 6, 7)
    if side:
        polygon(SKIN, [(17, 5), (26, 5), (28, 9), (30, 11), (27, 12),
                       (26, 16), (21, 17), (17, 13)])
        polygon(HAIR, [(16, 6), (19, 3), (26, 3), (28, 6), (23, 7),
                       (20, 13), (17, 13)])
        _r(s, HAIR, 26, 9 + bob, 1, 1)
    else:
        polygon(SKIN_SH if back else SKIN, [(16, 7), (18, 4), (26, 4),
                (28, 7), (28, 12), (25, 17), (19, 17), (16, 12)])
        polygon(HAIR, [(16, 6), (19, 3), (25, 3), (28, 5), (29, 9),
                       (27, 14 if back else 9), (17, 14 if back else 9)])
        if not back:
            _r(s, HAIR, 19, 10 + bob, 2, 1)
            _r(s, HAIR, 24, 10 + bob, 2, 1)
            _r(s, SKIN_SH, 21, 14 + bob, 3, 1)
    return pygame.transform.flip(s, True, False) if direction == "left" else s


def daniel(direction, frame, pose="walk"):
    key = ("daniel", direction, frame % 4, pose)
    if key not in _cache:
        _cache[key] = _daniel(direction, frame, pose)
    return _cache[key]


def daniel_tinted(direction, frame, color=(255, 70, 70)):
    """Hurt flash: same frame with a red tint."""
    key = ("daniel_hurt", direction, frame % 4)
    if key not in _cache:
        s = daniel(direction, frame).copy()
        tint = _new(*s.get_size())
        tint.fill(color + (0,))
        s.fill(color + (0,), special_flags=pygame.BLEND_RGBA_MAX)
        _cache[key] = s
    return _cache[key]


# ---------------------------------------------------------------------------
# The Hollowed and the Facility Subject
# ---------------------------------------------------------------------------
def _hollowed(frame, big=False):
    """Human adversaries wearing rust uniforms; the subject wears dark armor."""
    s = _new(44, 64)
    stride = (0, 2, 0, -2)[frame % 4]
    uniform = (153, 80, 61) if not big else (65, 78, 92)
    highlight = (189, 110, 79) if not big else (103, 119, 136)
    skin = (187, 150, 125)
    for x, step in ((15, stride), (26, -stride)):
        pygame.draw.polygon(s, (49, 54, 62),
                            [(x - 3, 38), (x + 4, 38), (x + step + 4, 59),
                             (x + step - 3, 59)])
        _r(s, (30, 32, 36), x + step - 3, 58, 8, 6)
        _r(s, highlight, x - 3, 45, 6, 4)
    pygame.draw.polygon(s, uniform, [(12, 18), (29, 18), (34, 25),
                                     (30, 42), (12, 42), (8, 25)])
    _r(s, (48, 43, 42), 13, 23, 17, 15)
    _r(s, highlight, 14, 25, 6, 7)
    _r(s, highlight, 22, 25, 6, 7)
    _r(s, (38, 34, 32), 11, 39, 20, 4)
    for x, step in ((6, stride), (32, -stride)):
        _r(s, uniform, x, 23 + step, 6, 14)
        _r(s, skin, x, 37 + step, 6, 5)
        _r(s, (42, 41, 40), x, 39 + step, 6, 4)
    _r(s, skin, 18, 14, 7, 6)
    pygame.draw.ellipse(s, skin, (15, 4, 14, 15))
    _r(s, (43, 36, 32), 15, 4, 14, 5)
    _r(s, (42, 33, 29), 18, 11, 2, 2)
    _r(s, (42, 33, 29), 24, 11, 2, 2)
    _r(s, (119, 85, 68), 20, 16, 5, 1)
    if big:
        _r(s, (71, 83, 97), 13, 3, 18, 7)
        _r(s, (156, 66, 50), 15, 10, 14, 3)
        return pygame.transform.scale(s, (55, 80))
    return s


def hollowed(frame, flip=False, big=False):
    key = ("hol", frame % 4, flip, big)
    if key not in _cache:
        s = _hollowed(frame, big)
        if flip:
            s = pygame.transform.flip(s, True, False)
        _cache[key] = s
    return _cache[key]



def gunner(frame, flip=False):
    key = ("gunner", frame % 4, flip)
    if key not in _cache:
        s = _hollowed(frame)
        _r(s, (50, 68, 81), 12, 19, 18, 7)
        _r(s, (187, 150, 125), 27, 29, 8, 5)
        _r(s, (27, 30, 35), 33, 27, 10, 4)
        _r(s, (185, 194, 201), 34, 27, 9, 1)
        _r(s, (27, 30, 35), 34, 30, 4, 7)
        _cache[key] = pygame.transform.flip(s, True, False) if flip else s
    return _cache[key]


def white_flash(surf):
    key = ("flash", id(surf))
    if key not in _cache:
        s = surf.copy()
        s.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
        _cache[key] = s
    return _cache[key]


# ---------------------------------------------------------------------------
# Vehicles
# ---------------------------------------------------------------------------
def car(damaged=False, color=(46, 52, 62)):
    key = ("car", damaged, color)
    if key in _cache:
        return _cache[key]
    s = _new(32, 48)
    _r(s, (10, 10, 12), 2, 6, 3, 9)     # tyres
    _r(s, (10, 10, 12), 27, 6, 3, 9)
    _r(s, (10, 10, 12), 2, 33, 3, 9)
    _r(s, (10, 10, 12), 27, 33, 3, 9)
    pygame.draw.rect(s, color, (4, 2, 24, 44), border_radius=5)
    hi = tuple(min(255, c + 24) for c in color)
    _r(s, hi, 6, 4, 20, 6)              # bonnet highlight
    _r(s, (70, 96, 120), 7, 12, 18, 7)  # windscreen
    _r(s, (50, 66, 84), 7, 32, 18, 5)   # rear window
    _r(s, tuple(max(0, c - 14) for c in color), 7, 19, 18, 13)   # roof
    _r(s, (250, 240, 190), 6, 1, 5, 2)  # headlights
    _r(s, (250, 240, 190), 21, 1, 5, 2)
    _r(s, (150, 30, 30), 6, 45, 5, 2)   # tail lights
    _r(s, (150, 30, 30), 21, 45, 5, 2)
    if damaged:
        _r(s, (20, 20, 22), 9, 13, 2, 5)
        _r(s, (20, 20, 22), 18, 6, 6, 2)
        _r(s, (90, 50, 30), 22, 24, 4, 6)
    _cache[key] = _up(s)
    return _cache[key]


# ---------------------------------------------------------------------------
# Tiles (32 x 32, painted at full size with deterministic noise)
# ---------------------------------------------------------------------------
def _noise(s, base, var, n, rnd, size=1):
    w, h = s.get_size()
    for _ in range(n):
        d = rnd.randint(-var, var)
        c = tuple(max(0, min(255, v + d)) for v in base)
        _r(s, c, rnd.randrange(w), rnd.randrange(h), size, size)


def tile(name, variant=0):
    key = ("tile", name, variant)
    if key in _cache:
        return _cache[key]
    rnd = random.Random(hash((name, variant)) & 0xFFFF)
    s = pygame.Surface((32, 32))
    if name == "road":
        s.fill((40, 42, 46))
        _noise(s, (40, 42, 46), 8, 70, rnd)
        if rnd.random() < 0.35:
            x = rnd.randrange(4, 26)
            pygame.draw.lines(s, (26, 27, 30), False,
                              [(x, 0), (x + 3, 10), (x - 2, 20), (x + 2, 32)])
        if rnd.random() < 0.12:
            pygame.draw.ellipse(s, (34, 40, 52), (6, 10, 18, 9))   # puddle
    elif name == "road_line":
        s.blit(tile("road", variant), (0, 0))
        _r(s, (150, 140, 90), 14, 4, 4, 14)
    elif name == "sidewalk":
        s.fill((70, 72, 74))
        _noise(s, (70, 72, 74), 8, 50, rnd)
        _r(s, (54, 56, 58), 0, 0, 32, 1)
        _r(s, (54, 56, 58), 0, 0, 1, 32)
        if rnd.random() < 0.3:
            _r(s, (52, 74, 46), rnd.randrange(28), rnd.randrange(28), 3, 2)  # weeds
    elif name == "grass":
        s.fill((34, 46, 34))
        _noise(s, (40, 56, 38), 10, 90, rnd)
    elif name == "dirt":
        s.fill((56, 48, 38))
        _noise(s, (56, 48, 38), 8, 60, rnd)
    elif name == "brick":
        s.fill((58, 40, 36))
        for row in range(4):
            y = row * 8
            off = 8 if row % 2 else 0
            _r(s, (36, 26, 24), 0, y, 32, 1)
            for x in range(-off, 32, 16):
                _r(s, (36, 26, 24), x, y, 1, 8)
        _noise(s, (66, 46, 40), 10, 30, rnd)
    elif name == "concrete":
        s.fill((62, 66, 72))
        _noise(s, (62, 66, 72), 8, 60, rnd)
        _r(s, (46, 50, 56), 0, 31, 32, 1)
    elif name == "roof":
        s.fill((30, 32, 38))
        for y in range(0, 32, 6):
            _r(s, (24, 26, 30), 0, y, 32, 1)
        _noise(s, (34, 36, 42), 6, 30, rnd)
    elif name == "wood":
        s.fill((70, 54, 40))
        for y in range(0, 32, 8):
            _r(s, (52, 40, 30), 0, y, 32, 1)
            _r(s, (52, 40, 30), (y * 3 + rnd.randrange(20)) % 32, y, 1, 8)
        _noise(s, (74, 58, 44), 6, 30, rnd)
    elif name == "hosp":
        s.fill((96, 106, 104))
        _r(s, (78, 88, 86), 0, 0, 32, 1)
        _r(s, (78, 88, 86), 0, 0, 1, 32)
        _r(s, (78, 88, 86), 16, 0, 1, 32)
        _r(s, (78, 88, 86), 0, 16, 32, 1)
        _noise(s, (100, 110, 108), 6, 30, rnd)
        if rnd.random() < 0.08:
            pygame.draw.line(s, (60, 26, 26), (rnd.randrange(32), rnd.randrange(32)),
                             (rnd.randrange(32), rnd.randrange(32)), 2)
    elif name == "hosp_wall":
        s.fill((120, 128, 124))
        _r(s, (84, 92, 90), 0, 22, 32, 10)
        _r(s, (64, 70, 70), 0, 22, 32, 1)
        _noise(s, (120, 128, 124), 6, 30, rnd)
    elif name == "metal":
        s.fill((48, 54, 60))
        _r(s, (36, 40, 46), 0, 0, 32, 1)
        _r(s, (36, 40, 46), 0, 0, 1, 32)
        for (x, y) in ((4, 4), (27, 4), (4, 27), (27, 27)):
            _r(s, (78, 86, 94), x, y, 1, 1)
        for i in range(0, 32, 4):
            _r(s, (52, 58, 66), i, (i * 7) % 32, 2, 1)
    elif name == "metal_wall":
        s.fill((34, 38, 44))
        _r(s, (52, 58, 66), 0, 0, 32, 3)
        _r(s, (24, 26, 30), 0, 29, 32, 3)
        for x in range(4, 32, 10):
            _r(s, (60, 66, 74), x, 8, 2, 16)
        if variant % 5 == 0:
            _r(s, (160, 120, 40), 0, 12, 32, 3)   # hazard stripe
            for x in range(0, 32, 6):
                _r(s, (30, 30, 30), x, 12, 3, 3)
    elif name == "fence":
        s.fill((34, 46, 34))
        _noise(s, (40, 56, 38), 10, 60, rnd)
        for x in range(0, 32, 8):
            _r(s, (70, 70, 74), x, 4, 2, 26)
        _r(s, (70, 70, 74), 0, 8, 32, 2)
        _r(s, (70, 70, 74), 0, 22, 32, 2)
    else:
        s.fill((255, 0, 255))
    _cache[key] = s
    return s


# ---------------------------------------------------------------------------
# Props and items (painted at 1x then scaled 2x)
# ---------------------------------------------------------------------------
def prop(name, state=0):
    key = ("prop", name, state)
    if key in _cache:
        return _cache[key]
    s = None
    if name == "lamp":
        s = _new(16, 32)
        _r(s, (50, 54, 60), 7, 6, 2, 26)
        _r(s, (50, 54, 60), 4, 4, 8, 3)
        _r(s, (250, 220, 140) if state else (80, 76, 60), 5, 7, 6, 2)
        _r(s, (30, 32, 36), 5, 30, 6, 2)
    elif name == "bin":
        s = _new(16, 16)
        _r(s, (40, 60, 46), 3, 4, 10, 11)
        _r(s, (56, 80, 62), 2, 2, 12, 3)
        _r(s, (30, 44, 34), 5, 6, 1, 8)
        _r(s, (30, 44, 34), 10, 6, 1, 8)
    elif name == "bench":
        s = _new(32, 16)
        _r(s, (80, 60, 40), 2, 4, 28, 3)
        _r(s, (80, 60, 40), 2, 8, 28, 3)
        _r(s, (40, 40, 44), 4, 11, 2, 4)
        _r(s, (40, 40, 44), 26, 11, 2, 4)
    elif name == "barrier":
        s = _new(32, 16)
        _r(s, (200, 200, 200), 1, 4, 30, 6)
        for x in range(1, 31, 8):
            _r(s, (180, 40, 40), x, 4, 4, 6)
        _r(s, (40, 40, 44), 4, 10, 2, 5)
        _r(s, (40, 40, 44), 26, 10, 2, 5)
    elif name == "desk":
        s = _new(32, 16)
        _r(s, (90, 68, 46), 0, 2, 32, 12)
        _r(s, (110, 84, 58), 0, 2, 32, 3)
        _r(s, (200, 200, 180), 4, 5, 6, 4)    # papers
        _r(s, (60, 60, 64), 20, 4, 6, 5)      # monitor
    elif name == "cabinet":
        s = _new(16, 24)
        _r(s, (80, 86, 92), 1, 1, 14, 22)
        for y in (4, 11, 18):
            _r(s, (60, 64, 70), 2, y, 12, 1)
            _r(s, (150, 150, 150), 7, y + 2, 2, 1)
    elif name == "locker":
        s = _new(16, 28)
        _r(s, (56, 70, 84), 1, 1, 14, 26)
        _r(s, (40, 50, 60), 8, 1, 1, 26)
        for y in (4, 6, 8):
            _r(s, (30, 38, 46), 3, y, 4, 1)
            _r(s, (30, 38, 46), 10, y, 4, 1)
    elif name == "board":
        s = _new(32, 20)
        _r(s, (110, 84, 56), 0, 0, 32, 20)
        _r(s, (150, 120, 84), 2, 2, 28, 16)
        for (x, y) in ((4, 4), (14, 6), (22, 3), (8, 12), (20, 12)):
            _r(s, (220, 220, 200), x, y, 5, 4)
        pygame.draw.line(s, (180, 30, 30), (6, 6), (24, 5))
        pygame.draw.line(s, (180, 30, 30), (16, 8), (10, 14))
    elif name == "bed":
        s = _new(20, 32)
        _r(s, (120, 124, 130), 1, 1, 18, 30)
        _r(s, (190, 196, 196), 2, 2, 16, 28)
        _r(s, (230, 230, 226), 4, 3, 12, 6)
        _r(s, (140, 150, 160), 2, 14, 16, 14)
    elif name == "wheelchair":
        s = _new(16, 16)
        pygame.draw.circle(s, (60, 60, 64), (4, 11), 4, 1)
        pygame.draw.circle(s, (60, 60, 64), (12, 11), 4, 1)
        _r(s, (40, 60, 90), 4, 4, 8, 6)
    elif name == "cart":
        s = _new(16, 16)
        _r(s, (170, 174, 176), 2, 3, 12, 9)
        _r(s, (120, 124, 126), 2, 7, 12, 1)
        _r(s, (200, 60, 60), 5, 4, 3, 2)
    elif name == "rack":
        s = _new(16, 32)
        _r(s, (24, 26, 30), 1, 1, 14, 30)
        for y in range(3, 30, 4):
            _r(s, (40, 44, 50), 2, y, 12, 3)
            _r(s, (60, 220, 120) if (y + state) % 8 else (220, 160, 40), 3, y + 1, 1, 1)
    elif name == "terminal":
        s = _new(16, 20)
        _r(s, (50, 56, 64), 1, 6, 14, 14)
        _r(s, (30, 34, 40), 2, 0, 12, 9)
        _r(s, (40, 160, 150) if state == 0 else (200, 60, 50), 3, 1, 10, 6)
        _r(s, (90, 210, 220) if state == 0 else (250, 120, 90), 4, 2, 5, 1)
        _r(s, (90, 210, 220) if state == 0 else (250, 120, 90), 4, 4, 7, 1)
    elif name == "radio":
        s = _new(16, 16)
        _r(s, (70, 60, 48), 2, 6, 12, 9)
        _r(s, (40, 34, 28), 3, 8, 6, 5)
        pygame.draw.circle(s, (180, 170, 140), (11, 10), 2)
        pygame.draw.line(s, (160, 160, 160), (12, 6), (15, 0))
        if state:
            _r(s, (90, 210, 220), 4, 9, 4, 1)
    elif name == "pipes":
        s = _new(32, 16)
        _r(s, (70, 60, 54), 0, 3, 32, 4)
        _r(s, (90, 80, 70), 0, 3, 32, 1)
        _r(s, (60, 70, 70), 0, 10, 32, 3)
    elif name == "tree":
        s = _new(32, 32)
        _r(s, (50, 38, 30), 14, 18, 4, 14)
        pygame.draw.circle(s, (26, 38, 28), (16, 14), 13)
        pygame.draw.circle(s, (34, 50, 36), (12, 11), 7)
        pygame.draw.circle(s, (22, 32, 24), (20, 18), 6)
    elif name == "fallen_tree":
        s = _new(48, 20)
        _r(s, (70, 52, 36), 0, 7, 48, 7)
        _r(s, (90, 68, 46), 0, 7, 48, 2)
        pygame.draw.circle(s, (30, 44, 30), (6, 10), 8)
        pygame.draw.circle(s, (30, 44, 30), (42, 8), 7)
    elif name == "cone":
        s = _new(12, 12)
        pygame.draw.polygon(s, (220, 110, 30), [(6, 0), (10, 10), (2, 10)])
        _r(s, (230, 230, 230), 4, 5, 4, 2)
        _r(s, (40, 40, 40), 1, 10, 10, 2)
    elif name == "wreck":
        s = _new(32, 48)
        s.blit(pygame.transform.rotate(pygame.transform.scale(car(True, (70, 46, 40)), (32, 48)), 0), (0, 0))
        _r(s, (20, 20, 20), 6, 12, 20, 8)
    elif name == "echo_core":
        s = _new(64, 64)
        pygame.draw.circle(s, (40, 46, 56), (32, 32), 30)
        pygame.draw.circle(s, (70, 80, 92), (32, 32), 30, 3)
        pygame.draw.circle(s, (60, 70, 80), (32, 32), 21, 2)
        glow = [(90, 210, 220), (120, 230, 240), (160, 240, 250)][state % 3]
        pygame.draw.circle(s, (30, 90, 100), (32, 32), 14)
        pygame.draw.circle(s, glow, (32, 32), 9 + state % 3)
        pygame.draw.circle(s, (230, 255, 255), (32, 32), 4)
        for a in range(0, 360, 45):
            x = 32 + math.cos(math.radians(a)) * 26
            y = 32 + math.sin(math.radians(a)) * 26
            _r(s, (24, 26, 30), int(x) - 2, int(y) - 2, 4, 4)
    elif name == "door":
        # state: 0 closed, 1 open, 2 locked (closed + red light)
        s = _new(16, 16)
        if state == 1:
            _r(s, (14, 14, 16), 0, 0, 16, 16)
            _r(s, (60, 48, 36), 0, 0, 2, 16)
        else:
            _r(s, (78, 60, 42), 0, 0, 16, 16)
            _r(s, (60, 46, 32), 1, 1, 14, 14)
            _r(s, (90, 70, 50), 2, 2, 12, 5)
            _r(s, (90, 70, 50), 2, 9, 12, 5)
            _r(s, (200, 50, 40) if state == 2 else (90, 200, 90), 12, 7, 2, 2)
    elif name == "metal_door":
        s = _new(16, 16)
        if state == 1:
            _r(s, (10, 12, 14), 0, 0, 16, 16)
            _r(s, (60, 66, 74), 0, 0, 1, 16)
            _r(s, (60, 66, 74), 15, 0, 1, 16)
        else:
            _r(s, (70, 78, 88), 0, 0, 16, 16)
            _r(s, (50, 56, 64), 7, 0, 2, 16)
            _r(s, (160, 120, 40), 0, 0, 16, 2)
            _r(s, (200, 50, 40) if state == 2 else (90, 200, 90), 11, 7, 2, 2)
    elif name == "switch":
        # state: 0 off, 1 on
        s = _new(16, 16)
        _r(s, (50, 54, 60), 2, 1, 12, 14)
        _r(s, (30, 32, 36), 6, 3, 4, 10)
        if state:
            _r(s, (90, 210, 220), 5, 3, 6, 4)
        else:
            _r(s, (150, 60, 50), 5, 9, 6, 4)
    elif name == "fusebox":
        s = _new(16, 16)
        _r(s, (70, 74, 70), 1, 1, 14, 14)
        _r(s, (160, 120, 40), 2, 2, 12, 2)
        _r(s, (40, 40, 40), 4, 6, 8, 7)
    else:
        s = _new(16, 16)
        s.fill((255, 0, 255))
    _cache[key] = _up(s)
    return _cache[key]


def item(name):
    key = ("item", name)
    if key in _cache:
        return _cache[key]
    s = _new(12, 12)
    if name == "key":
        pygame.draw.circle(s, (236, 176, 64), (3, 6), 3, 2)
        _r(s, (236, 176, 64), 5, 5, 7, 2)
        _r(s, (236, 176, 64), 9, 7, 1, 2)
        _r(s, (236, 176, 64), 11, 7, 1, 3)
    elif name == "keycard":
        _r(s, (220, 220, 210), 1, 3, 10, 7)
        _r(s, (90, 210, 220), 1, 3, 10, 2)
        _r(s, (60, 60, 60), 2, 7, 3, 2)
    elif name == "ammo":
        _r(s, (70, 80, 50), 1, 3, 10, 8)
        _r(s, (236, 176, 64), 1, 6, 10, 2)
        _r(s, (200, 170, 90), 3, 1, 2, 2)
        _r(s, (200, 170, 90), 7, 1, 2, 2)
    elif name == "medkit":
        _r(s, (220, 220, 216), 1, 2, 10, 9)
        _r(s, (190, 40, 40), 5, 3, 2, 7)
        _r(s, (190, 40, 40), 2, 5, 8, 2)
    elif name == "note":
        _r(s, (220, 214, 190), 2, 1, 8, 10)
        for y in (3, 5, 7):
            _r(s, (120, 110, 100), 3, y, 6, 1)
    elif name == "newspaper":
        _r(s, (200, 196, 180), 0, 2, 12, 9)
        _r(s, (40, 40, 40), 1, 3, 10, 2)
        for y in (6, 8):
            _r(s, (120, 116, 108), 1, y, 10, 1)
    elif name == "pistol":
        _r(s, (50, 52, 56), 1, 3, 10, 3)
        _r(s, (50, 52, 56), 2, 5, 3, 5)
        _r(s, (80, 84, 90), 1, 3, 10, 1)
    elif name == "fuel":
        _r(s, (170, 40, 36), 2, 2, 8, 9)
        _r(s, (120, 28, 26), 2, 2, 8, 2)
        _r(s, (200, 200, 200), 7, 0, 3, 2)
    elif name == "tape":
        _r(s, (30, 30, 34), 1, 3, 10, 7)
        pygame.draw.circle(s, (200, 200, 200), (4, 6), 1)
        pygame.draw.circle(s, (200, 200, 200), (8, 6), 1)
    else:
        s.fill((255, 0, 255))
    _cache[key] = _up(s)
    return _cache[key]


# ---------------------------------------------------------------------------
# Portraits (64x64 painted, shown at 128x128)
# ---------------------------------------------------------------------------
def portrait(who, glitch=0):
    key = ("portrait", who, glitch)
    if key in _cache:
        return _cache[key]
    s = pygame.Surface((64, 64))
    s.fill((16, 20, 26))
    if who == "emily":
        hair, jacket = (52, 40, 34), (110, 124, 142)
    elif who == "daniel":
        hair, jacket = HAIR, JACKET
    else:  # radio / unknown
        s.fill((14, 16, 18))
        _r(s, (70, 60, 48), 12, 26, 40, 26)
        _r(s, (40, 34, 28), 16, 30, 20, 18)
        pygame.draw.circle(s, (180, 170, 140), (44, 38), 5)
        pygame.draw.line(s, (160, 160, 160), (46, 26), (56, 8), 2)
        _cache[key] = _up(s)
        return _cache[key]
    # shoulders
    pygame.draw.ellipse(s, jacket, (6, 46, 52, 30))
    _r(s, SHIRT if who == "daniel" else (200, 200, 196), 28, 48, 8, 16)
    # neck + face
    _r(s, SKIN_SH, 26, 38, 12, 10)
    pygame.draw.ellipse(s, SKIN, (18, 12, 28, 32))
    # hair
    pygame.draw.ellipse(s, hair, (16, 8, 32, 16))
    if who == "emily":
        _r(s, hair, 15, 14, 6, 26)        # longer hair
        _r(s, hair, 43, 14, 6, 26)
        _r(s, (236, 176, 64), 30, 52, 4, 4)   # pendant / ID tag
        _r(s, (220, 220, 210), 40, 54, 9, 6)  # researcher card
        _r(s, (90, 210, 220), 40, 54, 9, 2)
    else:
        _r(s, hair, 17, 12, 4, 10)
        _r(s, hair, 43, 12, 4, 10)
        _r(s, JACKET_HI, 10, 46, 10, 6)   # raised collar
        _r(s, JACKET_HI, 44, 46, 10, 6)
    # eyes, brows, mouth
    _r(s, (30, 26, 24), 24, 25, 4, 2)
    _r(s, (30, 26, 24), 36, 25, 4, 2)
    _r(s, hair, 23, 22, 6, 1)
    _r(s, hair, 35, 22, 6, 1)
    _r(s, SKIN_SH, 31, 28, 2, 6)
    _r(s, (140, 90, 84), 28, 36, 8, 1)
    if glitch:
        rnd = random.Random(glitch)
        for _ in range(6):
            y = rnd.randrange(64)
            h = rnd.randint(1, 3)
            strip = s.subsurface((0, y, 64, min(h, 64 - y))).copy()
            s.blit(strip, (rnd.randint(-6, 6), y))
        for y in range(0, 64, 3):
            _r(s, (0, 0, 0), 0, y, 64, 1)
        tint = pygame.Surface((64, 64))
        tint.fill((0, 40, 50))
        s.blit(tint, (0, 0), special_flags=pygame.BLEND_ADD)
    _cache[key] = _up(s)
    return _cache[key]
