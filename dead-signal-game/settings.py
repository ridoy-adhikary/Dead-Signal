"""Screen size, colours and tuning constants for DEAD SIGNAL.

Every gameplay number lives here so it can be tuned in one place.
"""

WIDTH = 960
HEIGHT = 600
TITLE = "DEAD SIGNAL - The Town That Disappeared"
TILE = 32

# --- Game states -----------------------------------------------------------
MENU = "MENU"
CONTROLS = "CONTROLS"
RULES = "RULES"
INTRO = "INTRO"
EXPLORATION = "EXPLORATION"
DIALOGUE = "DIALOGUE"
PUZZLE = "PUZZLE"
DRIVING = "DRIVING"
PAUSED = "PAUSED"
GAME_OVER = "GAME_OVER"
CHOICE = "CHOICE"
ENDING = "ENDING"
JOURNAL = "JOURNAL"

# --- Cheats / assist ---------------------------------------------------------
START_WITH_PISTOL = True    # Daniel begins armed
UNLIMITED_AMMO = True       # firing never consumes rounds

# --- Audio -------------------------------------------------------------------
# Keep the music bed, but do not loop ambience / hum / engine drones.
AMBIENT_LOOPS = False

# --- Player ------------------------------------------------------------------
PLAYER_SPEED = 150          # pixels per second
PLAYER_MAX_HEALTH = 100
PLAYER_HURT_INVULN = 0.6    # seconds of invulnerability after a hit
INTERACT_RANGE = 46         # pixels from player centre to object centre
WALK_FRAME_TIME = 0.12      # seconds per walk frame

# --- Pistol ------------------------------------------------------------------
MAG_SIZE = 8
START_RESERVE = 16
FIRE_COOLDOWN = 0.28
RELOAD_TIME = 1.1
BULLET_SPEED = 620
BULLET_LIFETIME = 0.9
BULLET_DAMAGE = 34
AMMO_PICKUP = 8

# --- Enemies -----------------------------------------------------------------
HOLLOWED = {
    "health": 100, "speed": 62, "chase_speed": 92, "detect": 230,
    "lose": 360, "attack_range": 30, "attack_damage": 14,
    "attack_cooldown": 1.1, "radius": 13,
}
SUBJECT = {
    "health": 340, "speed": 48, "chase_speed": 74, "detect": 300,
    "lose": 520, "attack_range": 38, "attack_damage": 24,
    "attack_cooldown": 1.4, "radius": 20,
}

GUNNER_RANGE = 340
GUNNER_WINDUP = 0.8
GUNNER_COOLDOWN = 1.8
GUNNER_BULLET_SPEED = 290
GUNNER_DAMAGE = 10

# --- Items -------------------------------------------------------------------
HEALTH_PACK_HEAL = 40

# --- Driving -----------------------------------------------------------------
CAR_MAX_SPEED = 330
CAR_REVERSE_SPEED = 90
CAR_ACCEL = 220
CAR_BRAKE = 380
CAR_FRICTION = 120
CAR_STEER = 240            # sideways pixels per second at full input
CAR_MAX_HEALTH = 100
CAR_START_FUEL = 70
CAR_FUEL_BURN = 2.4         # fuel per second while accelerating
CAR_IDLE_BURN = 0.4
FUEL_PICKUP = 35
ROAD_LENGTH = 9000          # pixels to the facility access road
ROAD_LEFT = 300
ROAD_RIGHT = 660

# --- Colours (charcoal / blue-gray / desaturated green / muted brown) ------
BLACK = (6, 7, 10)
BG = (12, 14, 18)
UI_BG = (16, 19, 25)
UI_EDGE = (70, 84, 98)
WHITE = (228, 230, 232)
GREY = (140, 146, 152)
DIM = (90, 96, 104)
RED = (190, 46, 46)
DARK_RED = (110, 20, 22)
AMBER = (236, 176, 64)
CYAN = (90, 210, 220)
GREEN = (110, 170, 110)
