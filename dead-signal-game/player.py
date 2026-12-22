"""Daniel: movement, health, pistol, inventory and animation state."""
import math

import collision
from settings import (PLAYER_SPEED, PLAYER_MAX_HEALTH, PLAYER_HURT_INVULN, WALK_FRAME_TIME,
                      MAG_SIZE, FIRE_COOLDOWN, RELOAD_TIME, HEALTH_PACK_HEAL, AMMO_PICKUP)

HITBOX = (18, 12)


class Player:
    def __init__(self, x, y):
        self.x, self.y = x, y               # feet position (world)
        self.speed = PLAYER_SPEED
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        self.facing = "down"
        self.aim = (0.0, 1.0)               # unit vector towards the mouse
        self.moving = False
        self.anim_time = 0.0
        self.frame = 0
        self.hurt_timer = 0.0
        self.has_pistol = False
        self.unlimited_ammo = False
        self.ammo = 0
        self.reserve = 0
        self.fire_timer = 0.0
        self.reload_timer = 0.0
        self.inventory = set()               # keys / cards
        self.step_timer = 0.0

    # -- geometry ----------------------------------------------------------
    @property
    def center(self):
        return self.x, self.y - 16

    def rect(self):
        return collision.feet_rect(self.x, self.y, *HITBOX)

    # -- movement ----------------------------------------------------------
    def update(self, dt, move_x, move_y, blockers):
        """move_x / move_y are -1, 0 or 1 from the keyboard."""
        self.hurt_timer = max(0.0, self.hurt_timer - dt)
        self.fire_timer = max(0.0, self.fire_timer - dt)
        stepped = False
        if self.reload_timer > 0:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                self.reload_timer = 0
                self._finish_reload()
        nx, ny = collision.normalize(move_x, move_y)   # diagonal is not faster
        self.moving = bool(nx or ny)
        if self.moving:
            self.x, self.y, _, _ = collision.move(self.x, self.y, nx * self.speed * dt,
                                                  ny * self.speed * dt, HITBOX, blockers)
            if abs(nx) > abs(ny):
                self.facing = "right" if nx > 0 else "left"
            else:
                self.facing = "down" if ny > 0 else "up"
            self.anim_time += dt
            if self.anim_time >= WALK_FRAME_TIME:
                self.anim_time -= WALK_FRAME_TIME
                self.frame = (self.frame + 1) % 4
                stepped = self.frame in (1, 3)
        else:
            self.frame = 0
            self.anim_time = 0.0
        return stepped

    def face_towards(self, wx, wy):
        cx, cy = self.center
        dx, dy = wx - cx, wy - cy
        if dx == 0 and dy == 0:
            return
        self.aim = collision.normalize(dx, dy)
        if not self.moving:
            if abs(dx) > abs(dy):
                self.facing = "right" if dx > 0 else "left"
            else:
                self.facing = "down" if dy > 0 else "up"

    # -- health ------------------------------------------------------------
    def take_damage(self, amount):
        if self.hurt_timer > 0 or self.health <= 0:
            return False
        self.health = max(0, self.health - amount)
        self.hurt_timer = PLAYER_HURT_INVULN
        return True

    def heal(self, amount=HEALTH_PACK_HEAL):
        before = self.health
        self.health = min(self.max_health, self.health + amount)
        return self.health - before

    @property
    def dead(self):
        return self.health <= 0

    # -- pistol --------------------------------------------------------------
    def give_pistol(self):
        self.has_pistol = True
        self.ammo = MAG_SIZE

    def add_ammo(self, amount=AMMO_PICKUP):
        self.reserve += amount

    def can_fire(self):
        return self.has_pistol and self.fire_timer <= 0 and self.reload_timer <= 0 and self.ammo > 0

    def fire(self):
        """Consume one round. Returns True when a bullet should spawn."""
        if not self.can_fire():
            return False
        if not self.unlimited_ammo:
            self.ammo -= 1
        self.fire_timer = FIRE_COOLDOWN
        return True

    def start_reload(self):
        if not self.has_pistol or self.reload_timer > 0:
            return False
        if self.ammo >= MAG_SIZE or self.reserve <= 0:
            return False
        self.reload_timer = RELOAD_TIME
        return True

    def _finish_reload(self):
        need = MAG_SIZE - self.ammo
        take = min(need, self.reserve)
        self.ammo += take
        self.reserve -= take

    @property
    def reloading(self):
        return self.reload_timer > 0

    def aim_angle(self):
        return math.atan2(self.aim[1], self.aim[0])
