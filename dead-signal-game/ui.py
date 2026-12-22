"""HUD, menus, dialogue panel, journal and full-screen cards.

UI is drawn after the world and lighting, so it is never darkened.
"""
import pygame

import sprites
import story as story_mod
from settings import (WIDTH, HEIGHT, UI_BG, UI_EDGE, WHITE, GREY, DIM, RED, DARK_RED, AMBER, CYAN,
                      MAG_SIZE, GREEN)

_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        f = pygame.font.Font(None, size)
        f.set_bold(bold)
        _fonts[key] = f
    return _fonts[key]


def text(surf, msg, pos, size=24, color=WHITE, anchor="topleft", bold=False, shadow=True):
    img = font(size, bold).render(msg, True, color)
    r = img.get_rect(**{anchor: pos})
    if shadow:
        surf.blit(font(size, bold).render(msg, True, (0, 0, 0)), r.move(1, 2))
    surf.blit(img, r)
    return r


def wrap(msg, size, width):
    f = font(size)
    words = msg.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if f.size(test)[0] <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def panel(surf, rect, alpha=225, edge=UI_EDGE):
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    s.fill(UI_BG + (alpha,))
    surf.blit(s, rect.topleft)
    pygame.draw.rect(surf, edge, rect, 1)


def bar(surf, x, y, w, h, ratio, color, back=(40, 30, 30)):
    pygame.draw.rect(surf, back, (x, y, w, h))
    pygame.draw.rect(surf, color, (x, y, int(w * max(0.0, min(1.0, ratio))), h))
    pygame.draw.rect(surf, (0, 0, 0), (x, y, w, h), 1)


# ---------------------------------------------------------------------------
class Button:
    def __init__(self, label, action, rect):
        self.label = label
        self.action = action
        self.rect = pygame.Rect(rect)


def menu_buttons(labels_actions, top, width=300, height=44, gap=12):
    out = []
    x = WIDTH // 2 - width // 2
    for i, (label, action) in enumerate(labels_actions):
        out.append(Button(label, action, (x, top + i * (height + gap), width, height)))
    return out


def draw_buttons(surf, buttons, selected):
    for i, b in enumerate(buttons):
        hot = i == selected
        panel(surf, b.rect, 235 if hot else 200, AMBER if hot else UI_EDGE)
        if hot:
            pygame.draw.rect(surf, AMBER, (b.rect.x, b.rect.y, 4, b.rect.h))
        text(surf, b.label, b.rect.center, 30, AMBER if hot else WHITE, "center")


# ---------------------------------------------------------------------------
def draw_title(surf, t):
    flick = 1.0 if int(t * 7) % 23 else 0.55
    c = tuple(int(v * flick) for v in (210, 40, 40))
    text(surf, "DEAD SIGNAL", (WIDTH // 2, 120), 104, c, "center", bold=True)
    text(surf, "The Town That Disappeared", (WIDTH // 2, 185), 32, GREY, "center")


def draw_controls(surf):
    r = pygame.Rect(150, 70, WIDTH - 300, HEIGHT - 150)
    panel(surf, r, 240)
    text(surf, "CONTROLS", (WIDTH // 2, r.y + 30), 44, AMBER, "center", bold=True)
    rows = [
        ("W A S D / Arrows", "Move"),
        ("Mouse", "Aim flashlight and pistol"),
        ("Left click", "Fire (once you find the pistol)"),
        ("R", "Reload"),
        ("E", "Interact / enter or exit car"),
        ("J", "Journal (clues found)"),
        ("Space / Enter / click", "Continue dialogue"),
        ("Esc", "Pause"),
        ("M", "Mute sound and narration"),
        ("V", "Toggle spoken narration"),
        ("F (inside town car)", "Take highway (access card needed)"),
        ("Driving: W / S", "Accelerate / brake and reverse"),
        ("Driving: A / D", "Steer"),
    ]
    y = r.y + 70
    for k, v in rows:
        if k:
            text(surf, k, (r.x + 60, y), 26, CYAN)
            text(surf, v, (r.x + 330, y), 26, WHITE)
        y += 30


def draw_rules(surf):
    r = pygame.Rect(40, 25, WIDTH - 80, HEIGHT - 50)
    panel(surf, r, 245)
    text(surf, "RULES", (r.centerx, r.y + 14), 40, AMBER, "midtop", bold=True)

    left_x = r.x + 35
    right_x = r.x + r.w // 2 + 20
    col_w = r.w // 2 - 55

    def block(x, y, header, lines):
        text(surf, header, (x, y), 23, CYAN, bold=True)
        y += 27
        for line in lines:
            for wrapped in wrap(line, 19, col_w):
                text(surf, wrapped, (x, y), 19, WHITE)
                y += 21
            y += 2
        return y + 10

    y = r.y + 64
    y = block(left_x, y, "GOAL", [
        "Follow the objective at the top-right and the chapter banners.",
        "Find Emily and reach the Echo Core.",
    ])
    y = block(left_x, y, "MOVE & INTERACT", [
        "W A S D / arrows - move",
        "Mouse - aim flashlight and pistol",
        "E - read / take / open / pull / drive",
        "J - journal (all clues found)",
        "Space / Enter / click - continue dialogue",
        "Esc - pause menu",
    ])
    y = block(left_x, y, "SURVIVE", [
        "Health packs restore health.",
        "At 0 health you can retry from the last checkpoint.",
        "Checkpoints save on area change and when driving starts.",
    ])
    y = block(left_x, y, "DISPLAY & AUDIO", [
        "M - mute    V - spoken narration",
        "F11 / Alt+Enter - toggle fullscreen",
    ])

    y = r.y + 64
    y = block(right_x, y, "COMBAT", [
        "Left click - fire    R - reload",
        "Hollowed die in 3 pistol hits.",
        "The Facility Subject is much tougher: shoot from a distance or avoid it.",
    ])
    y = block(right_x, y, "PUZZLES & KEYS", [
        "Keys and access cards open locked doors.",
        "Read notes and files for hints.",
        "Hospital: pull the breakers in the order written on Emily's note. A wrong order resets them.",
    ])
    y = block(right_x, y, "DRIVING", [
        "W - accelerate    S - brake / reverse",
        "A / D - steer",
        "Collect fuel cans; avoid wrecks, trees and barriers.",
        "A wrecked or empty car means retry from the checkpoint.",
    ])
    text(surf, "Esc / Enter to return", (r.centerx, r.bottom - 24), 19, DIM, "midtop")


def draw_hud(surf, player, story, area_title, objective, clue_count, show_weapon=True):
    # health
    panel(surf, pygame.Rect(12, 12, 250, 74), 200)
    text(surf, "HEALTH", (24, 20), 20, GREY)
    ratio = player.health / player.max_health
    bar(surf, 24, 38, 226, 14, ratio, RED if ratio < 0.35 else (170, 60, 60))
    text(surf, f"{int(player.health)}/{player.max_health}", (250, 20), 20, WHITE, "topright")
    if show_weapon:
        if player.has_pistol:
            if getattr(player, "unlimited_ammo", False):
                label = f"PISTOL  {player.ammo}/{MAG_SIZE}   UNLIMITED"
                col = WHITE
            else:
                label = f"PISTOL  {player.ammo}/{MAG_SIZE}   +{player.reserve}"
                col = WHITE if player.ammo else RED
            text(surf, label, (24, 60), 22, col)
            if not getattr(player, "unlimited_ammo", False):
                if player.reloading:
                    text(surf, "RELOADING", (250, 60), 20, AMBER, "topright")
                elif player.ammo == 0 and player.reserve > 0:
                    text(surf, "PRESS R", (250, 60), 20, AMBER, "topright")
        else:
            text(surf, "NO WEAPON - flashlight only", (24, 60), 20, DIM)
    # objective
    lines = wrap("OBJECTIVE: " + objective, 22, 330)
    h = 16 + 20 * len(lines)
    panel(surf, pygame.Rect(WIDTH - 362, 12, 350, h), 200)
    for i, line in enumerate(lines):
        text(surf, line, (WIDTH - 350, 20 + i * 20), 22, AMBER if i == 0 else WHITE)
    # bottom-left: area + clue count
    text(surf, f"{area_title}", (14, HEIGHT - 28), 20, DIM)
    text(surf, f"Clues: {clue_count}  (J)", (WIDTH - 14, HEIGHT - 28), 20, DIM, "topright")


def draw_prompt(surf, sx, sy, verb, label):
    msg = f"E: {verb}"
    w = max(font(22).size(msg)[0], font(18).size(label)[0]) + 20
    r = pygame.Rect(int(sx - w / 2), int(sy - 58), w, 40)
    panel(surf, r, 220, AMBER)
    text(surf, msg, (r.centerx, r.y + 4), 22, AMBER, "midtop")
    text(surf, label, (r.centerx, r.y + 22), 18, WHITE, "midtop")


def draw_marker(surf, sx, sy, kind, t):
    import math
    bob = math.sin(t * 4) * 3
    col = {"amber": AMBER, "cyan": CYAN, "grey": GREY}.get(kind, GREY)
    pts = [(sx, sy - 22 + bob), (sx - 5, sy - 30 + bob), (sx + 5, sy - 30 + bob)]
    pygame.draw.polygon(surf, col, pts)


def draw_toasts(surf, toasts, high=False):
    y = HEIGHT - 250 if high else HEIGHT - 120
    for msg, ttl in toasts[-3:]:
        a = min(1.0, ttl)
        img = font(24).render(msg, True, WHITE)
        r = img.get_rect(center=(WIDTH // 2, y))
        bg = pygame.Surface((r.w + 24, r.h + 10), pygame.SRCALPHA)
        bg.fill((10, 12, 16, int(200 * a)))
        surf.blit(bg, (r.x - 12, r.y - 5))
        img.set_alpha(int(255 * a))
        surf.blit(img, r)
        y += 34


def draw_dialogue(surf, speaker, line, shown_chars, t):
    r = pygame.Rect(40, HEIGHT - 190, WIDTH - 80, 168)
    panel(surf, r, 235)
    key = story_mod.PORTRAITS.get(speaker)
    tx = r.x + 20
    if key:
        if key == "emily_glitch":
            img = sprites.portrait("emily", glitch=1 + int(t * 8) % 6)
        else:
            img = sprites.portrait(key)
        surf.blit(img, (r.x + 20, r.y + 20))
        pygame.draw.rect(surf, UI_EDGE, (r.x + 20, r.y + 20, 128, 128), 1)
        tx = r.x + 170
    if speaker:
        col = CYAN if "EMILY" in speaker else (AMBER if speaker == "DANIEL" else GREY)
        text(surf, speaker, (tx, r.y + 18), 26, col, bold=True)
    body = line[:shown_chars]
    for i, ln in enumerate(wrap(body, 28, r.right - tx - 24)):
        text(surf, ln, (tx, r.y + 50 + i * 28), 28, WHITE)
    if shown_chars >= len(line) and int(t * 2) % 2 == 0:
        text(surf, "SPACE >", (r.right - 16, r.bottom - 26), 20, DIM, "topright")


def draw_journal(surf, story):
    r = pygame.Rect(120, 60, WIDTH - 240, HEIGHT - 120)
    panel(surf, r, 245)
    text(surf, "JOURNAL", (r.centerx, r.y + 20), 40, AMBER, "midtop", bold=True)
    if not story.clues:
        text(surf, "No clues yet. Look for papers, radios and terminals.", (r.centerx, r.y + 90), 24, GREY, "midtop")
    y = r.y + 76
    for cid in story.clues:
        info = story_mod.CLUES.get(cid, {})
        text(surf, "- " + info.get("title", cid), (r.x + 30, y), 26, WHITE)
        y += 30
        for _, ln in info.get("lines", [])[:2]:
            for w in wrap(ln, 20, r.w - 90):
                text(surf, w, (r.x + 52, y), 20, GREY)
                y += 20
        y += 8
    text(surf, "J / Esc to close", (r.centerx, r.bottom - 30), 20, DIM, "midtop")


def draw_banner(surf, number, name, alpha):
    if alpha <= 0:
        return
    a = int(255 * min(1.0, alpha))
    s = pygame.Surface((WIDTH, 110), pygame.SRCALPHA)
    s.fill((0, 0, 0, int(170 * min(1.0, alpha))))
    surf.blit(s, (0, HEIGHT // 2 - 150))
    img = font(30).render(number.upper(), True, GREY)
    img.set_alpha(a)
    surf.blit(img, img.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 125)))
    img = font(56, True).render(name, True, (220, 210, 200))
    img.set_alpha(a)
    surf.blit(img, img.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 82)))


def draw_driving_hud(surf, car, objective):
    panel(surf, pygame.Rect(12, 12, 250, 100), 200)
    text(surf, "CAR", (24, 18), 20, GREY)
    bar(surf, 24, 36, 226, 12, car.health / 100.0, (170, 60, 60))
    text(surf, "FUEL", (24, 54), 20, GREY)
    bar(surf, 24, 72, 226, 12, car.fuel / 100.0, AMBER if car.fuel > 20 else RED)
    text(surf, f"{int(abs(car.speed) * 0.36)} km/h", (24, 88), 22, WHITE)
    # progress strip
    x, y, h = WIDTH - 40, 40, HEIGHT - 120
    pygame.draw.rect(surf, (40, 44, 50), (x, y, 10, h))
    pygame.draw.rect(surf, CYAN, (x, y + h - int(h * car.progress), 10, int(h * car.progress)))
    text(surf, "FACILITY", (x + 10, y - 26), 18, CYAN, "topright")
    lines = wrap("OBJECTIVE: " + objective, 22, 330)
    panel(surf, pygame.Rect(WIDTH / 2 - 180, 12, 360, 16 + 20 * len(lines)), 200)
    for i, ln in enumerate(lines):
        text(surf, ln, (WIDTH / 2 - 170, 20 + 20 * i), 22, AMBER if i == 0 else WHITE)


def draw_game_over(surf, reason):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    s.fill((40, 0, 0, 170))
    surf.blit(s, (0, 0))
    text(surf, "YOU DIED" if "died" in reason.lower() or not reason else "GAME OVER",
         (WIDTH // 2, 150), 88, RED, "center", bold=True)
    text(surf, reason, (WIDTH // 2, 215), 28, WHITE, "center")


def draw_choice(surf, buttons, selected):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    s.fill((0, 10, 14, 190))
    surf.blit(s, (0, 0))
    text(surf, "The master switch is under your hand.", (WIDTH // 2, 170), 36, CYAN, "center")
    text(surf, "What do you do?", (WIDTH // 2, 210), 28, GREY, "center")
    draw_buttons(surf, buttons, selected)


def draw_ending(surf, ending, t):
    surf.fill((4, 5, 8))
    text(surf, ending["title"], (WIDTH // 2, 90), 56, CYAN, "center", bold=True)
    y = 170
    shown = int(t / 2.2) + 1
    for i, ln in enumerate(ending["lines"][:shown]):
        a = min(1.0, (t - i * 2.2) / 1.2)
        img = font(30).render(ln, True, WHITE)
        img.set_alpha(int(255 * max(0.0, a)))
        surf.blit(img, img.get_rect(center=(WIDTH // 2, y)))
        y += 46
    if t > len(ending["lines"]) * 2.2 + 1:
        text(surf, "DEAD SIGNAL - a Python + Pygame Zero vertical slice", (WIDTH // 2, HEIGHT - 110), 22, GREY, "center")
        text(surf, "Thank you for playing.", (WIDTH // 2, HEIGHT - 80), 24, GREY, "center")
        if int(t * 2) % 2 == 0:
            text(surf, "Press Enter to return to the title screen", (WIDTH // 2, HEIGHT - 44), 22, AMBER, "center")


def draw_pause_title(surf):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    s.fill((0, 0, 0, 160))
    surf.blit(s, (0, 0))
    text(surf, "PAUSED", (WIDTH // 2, 130), 72, WHITE, "center", bold=True)


def draw_health_vignette(surf, ratio, flash):
    if ratio > 0.35 and flash <= 0:
        return
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    a = 0
    if ratio <= 0.35:
        a = int(70 * (1 - ratio / 0.35))
    if flash > 0:
        a = max(a, int(120 * flash / 0.3))
    for i in range(6):
        pygame.draw.rect(s, (150, 0, 0, max(0, a - i * 12)), (i * 10, i * 10, WIDTH - i * 20, HEIGHT - i * 20), 10)
    surf.blit(s, (0, 0))


_ = GREEN, DARK_RED
