"""Areas (tile maps), props, interactables and their collision geometry.

All positions here are world coordinates in pixels. The camera offset is
applied only when drawing.
"""
import pygame

import maps
import sprites
from settings import TILE

TILE_NAMES = {
    "g": "grass", "d": "dirt", ",": "road", "=": "road_line", ".": "sidewalk",
    "R": "roof", "#": "brick", "C": "concrete", "w": "wood", "h": "hosp",
    "H": "hosp_wall", "m": "metal", "M": "metal_wall", "F": "fence",
}


class Interactable:
    def __init__(self, key, spec, col, row):
        self.key = key
        self.spec = spec
        self.type = spec["type"]
        self.col, self.row = col, row
        self.x = col * TILE + TILE / 2
        self.y = row * TILE + TILE / 2
        self.used = False       # pickups taken / clues read
        self.open = False       # gates
        self.on = False         # switches
        self.rect = None        # solid rect while blocking
        if self.type in ("door", "gate") or (self.type == "flavor" and spec.get("solid")):
            self.rect = pygame.Rect(col * TILE, row * TILE, TILE, TILE)
        elif self.type == "car":
            self.rect = pygame.Rect(self.x - 26, (row + 2) * TILE - 84, 52, 80)
            self.y = self.rect.centery
        elif spec.get("solid"):
            self.rect = pygame.Rect(col * TILE + 2, row * TILE + 4, TILE - 4, TILE - 6)

    @property
    def label(self):
        return self.spec.get("label", "")

    @property
    def verb(self):
        if self.type == "door":
            return "Enter"
        if self.type == "gate":
            return "Open"
        if self.type == "car":
            return "Get in"
        return self.spec.get("verb", "Take" if self.type == "pickup" else "Inspect")

    def active(self):
        """Can the player still interact with this object?"""
        if self.type == "pickup" and self.used:
            return False
        if self.type == "gate" and self.open:
            return False
        return True

    def solid_rect(self):
        if self.type == "gate" and self.open:
            return None
        return self.rect

    def highlight(self):
        """Important / unread objects get an amber or cyan marker."""
        if not self.active():
            return None
        if self.type in ("clue",) and self.used:
            return None
        if self.type in ("pickup", "clue", "radio", "terminal", "car"):
            return "amber"
        if self.type in ("door", "gate", "switch"):
            return "cyan"
        return "grey"


class Area:
    def __init__(self, data):
        self.data = data
        self.name = data["name"]
        self.title = data["title"]
        self.grid = data["grid"]
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.width = self.cols * TILE
        self.height = self.rows * TILE
        self.base_darkness = data.get("darkness", 200)
        self.powered = False
        self.rain = data.get("rain", False)
        self.props = []          # decorative / solid props
        self.lights = []         # (x, y, radius, flicker)
        self.interactables = []
        self.enemy_spawns = []   # (kind, x, y)
        self.spawn = (self.width / 2, self.height / 2)
        self.core = None
        self.solid = [[False] * self.cols for _ in range(self.rows)]
        floor = data["floor"]
        extra_tiles = data.get("tiles", {})
        self.tile_types = [[floor] * self.cols for _ in range(self.rows)]
        for r, line in enumerate(self.grid):
            for c, ch in enumerate(line):
                cx = c * TILE + TILE / 2
                bottom = (r + 1) * TILE
                if ch in TILE_NAMES:
                    self.tile_types[r][c] = ch
                    self.solid[r][c] = ch in maps.SOLID_TILES
                    continue
                self.tile_types[r][c] = extra_tiles.get(ch, floor)
                if ch == "~":
                    self.solid[r][c] = True
                elif ch == "P":
                    self.spawn = (cx, bottom - 4)
                elif ch == "E":
                    self.enemy_spawns.append(("hollowed", cx, bottom - 4))
                elif ch == "G":
                    self.enemy_spawns.append(("gunner", cx, bottom - 4))
                elif ch == "S":
                    self.enemy_spawns.append(("subject", cx, bottom - 4))
                elif ch == data.get("core"):
                    self.core = (cx, r * TILE + TILE)
                    self.props.append({"kind": "echo_core", "x": cx, "y": bottom + 40,
                                       "rect": pygame.Rect(cx - 56, bottom - 30, 112, 64)})
                    self.lights.append((cx, r * TILE + TILE, 190, 0.08, (90, 210, 220)))
                elif ch in data.get("objects", {}):
                    spec = data["objects"][ch]
                    if spec["type"] in ("door", "gate") or spec.get("sprite") == "metal_door":
                        # doors sit in the wall line; the tile under them is wall material
                        self.tile_types[r][c] = self._neighbour_wall(r, c, floor)
                    self.interactables.append(Interactable(ch, spec, c, r))
                elif ch in maps.PROPS:
                    kind, is_solid = maps.PROPS[ch]
                    rect = None
                    if is_solid:
                        rect = self._prop_rect(kind, cx, bottom)
                    self.props.append({"kind": kind, "x": cx, "y": bottom, "rect": rect})
                    if kind == "lamp":
                        self.lights.append((cx, bottom - 50, 120, 0.25, (250, 220, 150)))
                    elif kind == "ceiling_light":
                        self.lights.append((cx, bottom - 16, 105, 0.35, (210, 230, 240)))

    def _neighbour_wall(self, r, c, floor):
        for dc in (-1, 1):
            if 0 <= c + dc < self.cols and self.grid[r][c + dc] in maps.SOLID_TILES:
                return self.grid[r][c + dc]
        return floor

    @staticmethod
    def _prop_rect(kind, cx, bottom):
        sizes = {"tree": (20, 14), "bin": (22, 18), "wreck": (56, 84), "cabinet": (28, 20),
                 "locker": (28, 20), "desk": (60, 22), "board": (60, 16), "bed": (36, 56),
                 "wheelchair": (26, 20), "cart": (26, 18), "rack": (28, 24), "pipes": (32, 22)}
        w, h = sizes.get(kind, (24, 20))
        return pygame.Rect(int(cx - w / 2), int(bottom - h), w, h)

    # -- collision -----------------------------------------------------------
    def blockers(self, rect):
        hits = []
        c0 = max(0, rect.left // TILE)
        c1 = min(self.cols - 1, (rect.right - 1) // TILE)
        r0 = max(0, rect.top // TILE)
        r1 = min(self.rows - 1, (rect.bottom - 1) // TILE)
        if rect.left < 0 or rect.top < 0 or rect.right > self.width or rect.bottom > self.height:
            hits.append(pygame.Rect(-1000, -1000, 1, 1))  # world bounds
            if rect.left < 0:
                hits[-1] = pygame.Rect(-TILE, -TILE, TILE, self.height + 2 * TILE)
            elif rect.right > self.width:
                hits[-1] = pygame.Rect(self.width, -TILE, TILE, self.height + 2 * TILE)
            elif rect.top < 0:
                hits[-1] = pygame.Rect(-TILE, -TILE, self.width + 2 * TILE, TILE)
            else:
                hits[-1] = pygame.Rect(-TILE, self.height, self.width + 2 * TILE, TILE)
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if self.solid[r][c]:
                    hits.append(pygame.Rect(c * TILE, r * TILE, TILE, TILE))
        for p in self.props:
            if p["rect"] is not None and p["rect"].colliderect(rect):
                hits.append(p["rect"])
        for it in self.interactables:
            sr = it.solid_rect()
            if sr is not None and sr.colliderect(rect):
                hits.append(sr)
        return hits

    def point_solid(self, x, y):
        """Bullets: walls and closed doors stop them; props do not."""
        c, r = int(x // TILE), int(y // TILE)
        if c < 0 or r < 0 or c >= self.cols or r >= self.rows:
            return True
        if self.solid[r][c]:
            return True
        for it in self.interactables:
            sr = it.solid_rect()
            if sr is not None and it.type in ("door", "gate") and sr.collidepoint(x, y):
                return True
        return False

    def darkness(self):
        if self.powered and "darkness_powered" in self.data:
            return self.data["darkness_powered"]
        return self.base_darkness

    def find(self, key):
        for it in self.interactables:
            if it.key == key:
                return it
        return None

    def spawn_for(self, entry):
        pos = maps.SPAWNS.get((self.name, entry))
        if pos is None:
            return self.spawn
        c, r = pos
        return (c * TILE + TILE / 2, (r + 1) * TILE - 4)


# -- rendering ------------------------------------------------------------------
_bg_cache = {}


def background(area):
    key = area.name
    if key not in _bg_cache:
        surf = pygame.Surface((area.width, area.height))
        for r in range(area.rows):
            for c in range(area.cols):
                t = area.tile_types[r][c]
                name = TILE_NAMES.get(t, "concrete")
                if t == "~":
                    pygame.draw.rect(surf, (0, 0, 0), (c * TILE, r * TILE, TILE, TILE))
                    continue
                surf.blit(sprites.tile(name, (c * 7 + r * 13) % 11), (c * TILE, r * TILE))
                # 3/4 view: a solid tile above a walkable tile shows its front face
                if t in maps.SOLID_TILES and r + 1 < area.rows and not area.solid[r + 1][c]:
                    pygame.draw.rect(surf, (0, 0, 0), (c * TILE, r * TILE + TILE - 3, TILE, 3))
                    if t == "R":
                        pygame.draw.rect(surf, (52, 40, 36), (c * TILE, r * TILE + 18, TILE, 11))
        _bg_cache[key] = surf
    return _bg_cache[key]
