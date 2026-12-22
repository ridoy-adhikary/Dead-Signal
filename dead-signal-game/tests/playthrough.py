"""Automated full playthrough: title screen -> ending, using only game input.

A bot walks Daniel with held movement keys along a breadth-first path over
the tile map, presses E at each objective, solves the puzzle (after one
deliberate wrong attempt), drives the highway section, and picks an ending.
It proves every required area is reachable and the route has no softlock.

Run from the project folder:
    python tests/playthrough.py            (headless)
    python tests/playthrough.py --shots    (also saves screenshots to tests/shots/)
"""
import os
import sys
from collections import deque

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pygame  # noqa: E402

pygame.mixer.pre_init(22050, -16, 2)
pygame.init()
SCREEN = pygame.display.set_mode((960, 600))

import audio  # noqa: E402
import collision  # noqa: E402
from core import Game  # noqa: E402
from player import HITBOX  # noqa: E402
from settings import TILE, ROAD_LEFT, ROAD_RIGHT  # noqa: E402

audio.init()
DT = 1 / 60
SHOTS = "--shots" in sys.argv
SHOT_DIR = os.path.join(ROOT, "tests", "shots")
GOD = "--mortal" not in sys.argv


class Held(dict):
    def __getitem__(self, k):
        return self.get(k, False)


class Bot:
    def __init__(self):
        self.g = Game()
        self.held = Held()
        self.frames = 0
        self.shot_n = 0

    # -- basic stepping ---------------------------------------------------
    def step(self, n=1):
        for _ in range(n):
            if GOD and self.g.run is not None:
                self.g.run.player.health = self.g.run.player.max_health
            self.g.update(DT, self.held)
            self.frames += 1
            if self.frames % 7 == 0:
                self.g.draw(SCREEN)

    def shot(self, name):
        if not SHOTS:
            return
        os.makedirs(SHOT_DIR, exist_ok=True)
        self.g.draw(SCREEN)
        self.shot_n += 1
        pygame.image.save(SCREEN, os.path.join(SHOT_DIR, f"{self.shot_n:02d}_{name}.png"))

    def press(self, key):
        self.g.key_down(key)
        self.step(2)

    def finish_dialogue(self):
        guard = 0
        while self.g.state == "DIALOGUE":
            self.press(pygame.K_SPACE)
            guard += 1
            assert guard < 200, "dialogue never ended"

    def wait_fade(self):
        guard = 0
        while self.g.fade_dir != 0:
            self.step()
            guard += 1
            assert guard < 300, "fade stuck"

    # -- navigation ---------------------------------------------------------
    def walkable(self, area, c, r):
        x = c * TILE + TILE / 2
        y = r * TILE + TILE - 6
        return not area.blockers(collision.feet_rect(x, y, *HITBOX))

    def path(self, goal_tiles):
        area = self.g.run.area
        p = self.g.run.player
        start = (int(p.x // TILE), int((p.y - 4) // TILE))
        goals = set(goal_tiles)
        prev = {start: None}
        q = deque([start])
        while q:
            cur = q.popleft()
            if cur in goals:
                out = []
                while cur is not None:
                    out.append(cur)
                    cur = prev[cur]
                return out[::-1]
            c, r = cur
            for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c + dc, r + dr)
                if n in prev or not (0 <= n[0] < area.cols and 0 <= n[1] < area.rows):
                    continue
                if self.walkable(area, *n):
                    prev[n] = cur
                    q.append(n)
        raise AssertionError(f"no path in {area.name} from {start} to {sorted(goals)}")

    def walk_path(self, tiles):
        for (c, r) in tiles[1:]:
            tx, ty = c * TILE + TILE / 2, r * TILE + TILE - 6
            for _ in range(240):
                p = self.g.run.player
                dx, dy = tx - p.x, ty - p.y
                if abs(dx) < 3 and abs(dy) < 3:
                    break
                self.held.clear()
                if dx > 2:
                    self.held[pygame.K_d] = True
                elif dx < -2:
                    self.held[pygame.K_a] = True
                if dy > 2:
                    self.held[pygame.K_s] = True
                elif dy < -2:
                    self.held[pygame.K_w] = True
                self.step()
                if self.g.state != "EXPLORATION":
                    self.finish_dialogue()
            else:
                raise AssertionError(f"stuck walking to {(c, r)} in {self.g.run.area_name}, at {(p.x, p.y)}, state {self.g.state}")
        self.held.clear()

    def use(self, key, expect_type=None):
        """Walk next to the interactable placed with map letter `key` and press E."""
        area = self.g.run.area
        it = area.find(key)
        assert it is not None, f"no object {key} in {area.name}"
        goals = []
        cand = [(it.col + dc, it.row + dr) for dc in (-1, 0, 1) for dr in (-2, -1, 0, 1, 2) if (dc, dr) != (0, 0)]
        for (c, r) in cand:
            if 0 <= c < area.cols and 0 <= r < area.rows and self.walkable(area, c, r):
                cx, cy = c * TILE + TILE / 2, r * TILE + TILE - 6 - 16
                if it.rect is not None:
                    nx = max(it.rect.left, min(cx, it.rect.right))
                    ny = max(it.rect.top, min(cy, it.rect.bottom))
                    d = ((cx - nx) ** 2 + (cy - ny) ** 2) ** 0.5 + 8
                else:
                    d = ((cx - it.x) ** 2 + (cy - it.y) ** 2) ** 0.5
                if d < 44:
                    goals.append((d, (c, r)))
        assert goals, f"no standing spot near {key} in {area.name}"
        best = min(d for d, _ in goals)
        goals = [t for d, t in goals if d <= best + 6]
        self.walk_path(self.path(goals))
        self.step(2)
        near = self.g.nearest_interactable()
        assert near is it, f"expected to be next to {it.label}, nearest is {near and near.label}"
        if expect_type:
            assert it.type == expect_type
        self.press(pygame.K_e)
        return it


def drive(bot):
    """Simple autopilot: steer toward the clearest lane, prefer fuel cans."""
    g = bot.g
    car = g.run.vehicle
    lanes = [ROAD_LEFT + 30 + i * 10 for i in range(int((ROAD_RIGHT - ROAD_LEFT - 60) / 10) + 1)]
    guard = 0
    while g.state == "DRIVING" and not car.finished:
        guard += 1
        assert guard < 60 * 120, "driving took too long"
        best, best_score = car.x, None
        for lx in lanes:
            score = abs(lx - car.x) * 0.02
            for ob in car.obstacles:
                if not ob.alive:
                    continue
                ahead = car.y - ob.rect.bottom
                if -40 < ahead < 420 and ob.rect.left - 34 < lx < ob.rect.right + 34:
                    score += -30 if ob.kind == "fuel" else 100
            if best_score is None or score < best_score:
                best, best_score = lx, score
        bot.held.clear()
        bot.held[pygame.K_w] = True
        if best > car.x + 6:
            bot.held[pygame.K_d] = True
        elif best < car.x - 6:
            bot.held[pygame.K_a] = True
        bot.step()
    bot.held.clear()
    return car


def main():
    bot = Bot()
    g = bot.g
    bot.shot("title")
    assert g.state == "MENU"
    bot.press(pygame.K_RETURN)
    assert g.state == "INTRO"
    bot.step(60)
    bot.shot("intro")
    while g.state == "INTRO":
        bot.press(pygame.K_SPACE)
    bot.wait_fade()
    bot.finish_dialogue()
    assert g.run.area_name == "town" and g.state == "EXPLORATION"
    st = g.run.story
    p = g.run.player
    bot.shot("town_start")

    # Chapter 1-2: town
    print("objective:", st.objective(p.inventory))
    bot.use("2")                       # hospital door: must be locked
    assert g.run.area_name == "town" and g.fade_dir == 0, "hospital opened without key"
    bot.use("7", "radio")
    bot.shot("radio")
    bot.finish_dialogue()
    assert st.has("sister_message_received")
    bot.use("4", "clue")
    bot.finish_dialogue()
    assert st.has("found_newspaper")
    print("objective:", st.objective(p.inventory))
    hp_before = p.health
    bot.use("1", "door")               # police station
    bot.wait_fade()
    assert g.run.area_name == "police"
    bot.shot("police")

    # Chapter 3: police station
    bot.use("1", "pickup")
    bot.finish_dialogue()
    assert p.has_pistol and p.ammo == 8
    bot.use("2", "pickup")
    bot.use("3", "clue")
    bot.finish_dialogue()
    bot.use("4", "pickup")
    bot.finish_dialogue()
    assert "hospital_key" in p.inventory
    # shoot every enemy in the station (tests combat end-to-end)
    kills = 0
    for e in list(g.run.enemies["police"]):
        for _ in range(400):
            if not e.alive:
                break
            ex, ey = e.center
            cx, cy = g.camera()
            g.mouse = (ex - cx, ey - cy)
            if p.ammo == 0:
                bot.press(pygame.K_r)
                bot.step(70)
            g.mouse_down(g.mouse, 1)
            bot.step(18)
        if not e.alive:
            kills += 1
    print("police kills:", kills, "ammo", p.ammo, "+", p.reserve)
    bot.shot("police_combat")
    bot.use("5", "door")
    bot.wait_fade()
    assert g.run.area_name == "town"

    # Chapter 4: hospital
    bot.use("2", "door")
    bot.wait_fade()
    assert g.run.area_name == "hospital", "key did not open the hospital"
    bot.use("0")                      # basement: sealed
    assert not g.run.area.find("0").open
    bot.use("9")
    bot.finish_dialogue()
    bot.use("4", "clue")
    bot.finish_dialogue()
    # one wrong attempt first: 3 then 2 (wrong) -> reset
    bot.use("7")
    assert g.run.area.find("7").on
    bot.use("6")
    assert not st.has("puzzle_solved")
    bot.step(50)
    assert all(not g.run.area.find(k).on for k in "5678"), "switches did not reset"
    for k in "7586":                  # breakers 3, 1, 4, 2
        bot.use(k, "switch")
    assert st.has("puzzle_solved") and g.run.area.find("0").open
    bot.shot("puzzle_solved")
    bot.use("a", "pickup")
    bot.use("b", "clue")
    bot.finish_dialogue()
    assert "keycard" in p.inventory
    print("objective:", st.objective(p.inventory))
    bot.use("3", "door")
    bot.wait_fade()

    # Chapter 5: highway
    bot.use("3", "car")
    assert g.run.town_car.occupied
    bot.press(pygame.K_f)
    bot.finish_dialogue()
    assert g.state == "DRIVING"
    bot.step(240)
    bot.shot("driving")
    car = drive(bot)
    print(f"drive done: health {car.health:.0f} fuel {car.fuel:.1f} state {g.state}")
    bot.wait_fade()
    bot.finish_dialogue()
    assert g.run.area_name == "depot" and g.state == "EXPLORATION"
    assert not g.run.area.find("2").open
    bot.use("1", "terminal")
    bot.finish_dialogue()
    assert st.has("depot_gate_open") and g.run.area.find("2").open
    bot.use("3", "door")
    bot.wait_fade()
    assert g.run.area_name == "facility" and g.state == "EXPLORATION"
    bot.shot("facility")

    # Chapter 7: facility
    bot.use("3")                      # core door locked
    assert not g.run.area.find("3").open
    bot.use("4", "terminal")
    bot.finish_dialogue()
    bot.use("2", "terminal")
    bot.finish_dialogue()
    assert st.has("facility_unlocked") and g.run.area.find("3").open
    bot.use("1", "terminal")
    bot.shot("core")
    bot.finish_dialogue()
    assert g.state == "CHOICE", g.state
    bot.shot("choice")
    bot.press(pygame.K_RETURN)
    assert g.state == "ENDING"
    bot.step(60 * 14)
    bot.shot("ending")
    bot.press(pygame.K_RETURN)
    assert g.state == "MENU"
    print("clues:", st.clues)
    print(f"PLAYTHROUGH OK in {bot.frames / 60:.0f}s of game time")


if __name__ == "__main__":
    main()
