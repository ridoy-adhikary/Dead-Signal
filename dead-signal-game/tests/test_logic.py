"""Logic tests for the blueprint's verification gates (no window needed).

Run from the project folder:
    python -m unittest discover tests
"""
import os
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402

pygame.init()
pygame.display.set_mode((960, 600))

import maps  # noqa: E402
import world  # noqa: E402
from core import Game, PUZZLE_SOLUTION  # noqa: E402
from enemy import Enemy  # noqa: E402
from player import Player  # noqa: E402
from settings import (MAG_SIZE, PLAYER_SPEED, TILE, CAR_MAX_SPEED, HOLLOWED,  # noqa: E402
                      RELOAD_TIME, FIRE_COOLDOWN)
from story import Story  # noqa: E402
from vehicle import Vehicle  # noqa: E402


class Held(dict):
    def __getitem__(self, k):
        return self.get(k, False)


def no_walls(rect):
    return []


def new_game_in_town():
    g = Game()
    g.new_game()
    g.key_down(pygame.K_ESCAPE)          # skip intro
    for _ in range(300):
        g.update(1 / 60, Held())
        if g.fade_dir == 0 and g.state != "INTRO":
            break
    while g.state == "DIALOGUE":
        g.key_down(pygame.K_SPACE)
    return g


class TestMaps(unittest.TestCase):
    def test_rectangular_and_enclosed(self):
        for name, data in maps.AREAS.items():
            widths = {len(r) for r in data["grid"]}
            self.assertEqual(len(widths), 1, name)
            area = world.Area(data)
            for c in range(area.cols):
                self.assertTrue(area.solid[0][c] or any(i.row == 0 and i.col == c for i in area.interactables), name)


class TestPlayer(unittest.TestCase):
    def test_diagonal_not_faster(self):
        a = Player(500, 500)
        a.update(1.0, 1, 0, no_walls)
        b = Player(500, 500)
        b.update(1.0, 1, 1, no_walls)
        straight = abs(a.x - 500)
        diag = ((b.x - 500) ** 2 + (b.y - 500) ** 2) ** 0.5
        self.assertAlmostEqual(straight, PLAYER_SPEED, places=3)
        self.assertAlmostEqual(diag, PLAYER_SPEED, places=3)

    def test_cannot_pass_wall(self):
        wall = pygame.Rect(600, 0, 32, 1000)

        def blockers(rect):
            return [wall] if rect.colliderect(wall) else []
        p = Player(560, 500)
        for _ in range(200):
            p.update(1 / 60, 1, 0, blockers)
        self.assertLessEqual(p.rect().right, wall.left)
        # and can still walk away (not trapped)
        x = p.x
        p.update(0.2, -1, 0, blockers)
        self.assertLess(p.x, x)

    def test_slides_along_wall(self):
        wall = pygame.Rect(600, 0, 32, 1000)

        def blockers(rect):
            return [wall] if rect.colliderect(wall) else []
        p = Player(590, 500)
        p.update(0.5, 1, 1, blockers)
        self.assertGreater(p.y, 500)

    def test_health_clamps(self):
        p = Player(0, 0)
        p.health = 90
        p.heal(40)
        self.assertEqual(p.health, p.max_health)
        p.take_damage(500)
        self.assertEqual(p.health, 0)
        self.assertTrue(p.dead)

    def test_ammo_and_reload(self):
        p = Player(0, 0)
        self.assertFalse(p.fire(), "no pistol yet")
        p.give_pistol()
        p.add_ammo(5)
        shots = 0
        for _ in range(20):
            if p.fire():
                shots += 1
            p.update(FIRE_COOLDOWN + 0.01, 0, 0, no_walls)
        self.assertEqual(shots, MAG_SIZE)
        self.assertEqual(p.ammo, 0)
        self.assertTrue(p.start_reload())
        p.update(RELOAD_TIME + 0.01, 0, 0, no_walls)
        self.assertEqual(p.ammo, 5)             # reload never exceeds reserve
        self.assertEqual(p.reserve, 0)
        self.assertFalse(p.start_reload())


class TestEnemy(unittest.TestCase):
    def test_detect_chase_cooldown_and_death(self):
        p = Player(400, 400)
        far = Enemy("hollowed", 400 + HOLLOWED["detect"] + 200, 400)
        far.update(0.1, p, no_walls)
        self.assertEqual(far.state, "idle")
        e = Enemy("hollowed", 420, 400)
        hits = 0
        for _ in range(int(60 * 3)):
            p.hurt_timer = 0
            if e.update(1 / 60, p, no_walls) == "attack":
                hits += 1
        self.assertEqual(e.state, "chase")
        # 3 seconds with a 1.1s cooldown + wind-up: at most 3 hits, never every frame
        self.assertTrue(1 <= hits <= 3, hits)
        for _ in range(2):
            e.take_damage(34)
        self.assertTrue(e.alive)
        e.take_damage(34)              # three pistol hits kill a Hollowed
        self.assertFalse(e.alive)


class TestGameFlow(unittest.TestCase):
    def test_menu_input_does_not_move(self):
        g = Game()
        held = Held({pygame.K_w: True})
        for _ in range(30):
            g.update(1 / 60, held)
        self.assertIsNone(g.run)
        self.assertEqual(g.state, "MENU")

    def test_locked_door_and_key(self):
        g = new_game_in_town()
        door = g.run.area.find("2")
        p = g.run.player
        p.x, p.y = door.x, (door.row + 2) * TILE - 4
        g.update(1 / 60, Held())
        self.assertIs(g.nearest_interactable(), door)
        g.key_down(pygame.K_e)
        self.assertEqual(g.fade_dir, 0, "hospital must be locked without the key")
        p.inventory.add("hospital_key")
        g.key_down(pygame.K_e)
        for _ in range(40):
            g.update(1 / 60, Held())
        self.assertEqual(g.run.area_name, "hospital")

    def test_items_collected_once(self):
        g = new_game_in_town()
        ammo = g.run.area.find("6")
        p = g.run.player
        p.x, p.y = ammo.x, ammo.y + 20
        g.key_down(pygame.K_e)
        self.assertEqual(p.reserve, 8)
        self.assertFalse(ammo.active())
        g.key_down(pygame.K_e)
        self.assertEqual(p.reserve, 8)

    def test_clue_recorded_once(self):
        s = Story()
        self.assertTrue(s.add_clue("newspaper"))
        self.assertFalse(s.add_clue("newspaper"))
        self.assertEqual(s.clues, ["newspaper"])
        self.assertTrue(s.has("found_newspaper"))

    def test_puzzle(self):
        g = new_game_in_town()
        g._enter_area("hospital", "door_in")
        area = g.run.area
        switches = {it.spec["n"]: it for it in area.interactables if it.type == "switch"}
        gate = area.find("0")
        # wrong order
        g._press_switch(switches[3])
        g._press_switch(switches[2])
        self.assertFalse(g.run.story.has("puzzle_solved"))
        for _ in range(60):
            g.update(1 / 60, Held())
        self.assertFalse(any(s.on for s in switches.values()))
        self.assertFalse(gate.open)
        # right order
        for n in PUZZLE_SOLUTION:
            g._press_switch(switches[n])
        self.assertTrue(g.run.story.has("puzzle_solved"))
        self.assertTrue(gate.open)
        # cannot be re-triggered to break progression
        g._press_switch(switches[1])
        self.assertTrue(gate.open)

    def test_pause_freezes_world(self):
        g = new_game_in_town()
        g.run.player.give_pistol()
        g.shoot()
        e = g.run.enemies["town"][0]
        before = (e.x, e.y, [(b.x, b.y) for b in g.run.bullets])
        g.key_down(pygame.K_ESCAPE)
        self.assertEqual(g.state, "PAUSED")
        for _ in range(60):
            g.update(1 / 60, Held({pygame.K_d: True}))
        self.assertEqual(before, (e.x, e.y, [(b.x, b.y) for b in g.run.bullets]))
        g.mouse_down((0, 0), 1)                 # clicking empty space in pause does not fire
        self.assertEqual(len(g.run.bullets), 1)

    def test_no_shooting_in_dialogue(self):
        g = new_game_in_town()
        g.run.player.give_pistol()
        g.start_dialogue([("DANIEL", "test")])
        g.mouse_down((500, 300), 1)
        self.assertEqual(g.run.bullets, [])
        self.assertEqual(g.run.player.ammo, MAG_SIZE)

    def test_restart_resets(self):
        g = new_game_in_town()
        g.run.player.health = 10
        g.run.story.set("puzzle_solved")
        g._set_game_over("test")
        g._do_button("restart")
        self.assertEqual(g.run.player.health, 100)
        self.assertFalse(g.run.story.has("puzzle_solved"))

    def test_retry_from_checkpoint(self):
        g = new_game_in_town()
        g._enter_area("police", "door_in")
        g.run.player.health = 0
        g.update(1 / 60, Held())
        self.assertEqual(g.state, "GAME_OVER")
        g._do_button("retry")
        self.assertEqual(g.state, "EXPLORATION")
        self.assertEqual(g.run.area_name, "police")
        self.assertGreater(g.run.player.health, 0)

    def test_game_over_at_zero_health(self):
        g = new_game_in_town()
        g.run.player.health = 0
        g.update(1 / 60, Held())
        self.assertEqual(g.state, "GAME_OVER")


class TestVehicle(unittest.TestCase):
    def test_speed_limit_and_fuel(self):
        v = Vehicle()
        v.obstacles = []
        fuel0 = v.fuel
        for _ in range(60 * 5):
            v.update(1 / 60, True, False, 0)
        self.assertLessEqual(v.speed, CAR_MAX_SPEED)
        self.assertLess(v.fuel, fuel0)

    def test_obstacle_damages(self):
        v = Vehicle()
        v.obstacles = []
        from vehicle import Obstacle
        v.obstacles.append(Obstacle("wreck", v.x, v.y - 200))
        for _ in range(120):
            v.update(1 / 60, True, False, 0)
        self.assertLess(v.health, 100)
        self.assertFalse(v.rect().colliderect(v.obstacles[0].rect))

    def test_out_of_fuel_fails(self):
        v = Vehicle()
        v.obstacles = []
        v.fuel = 0.5
        for _ in range(60 * 10):
            v.update(1 / 60, True, False, 0)
        self.assertIsNotNone(v.failed)

    def test_route_always_has_a_gap(self):
        from settings import ROAD_LEFT, ROAD_RIGHT
        from vehicle import build_route
        rows = {}
        for ob in build_route():
            if ob.kind == "fuel":
                continue
            rows.setdefault(round(ob.rect.centery / 150), []).append(ob.rect)
        for rects in rows.values():
            covered = sorted((r.left, r.right) for r in rects)
            x, best = ROAD_LEFT, 0
            for l, r in covered:
                best = max(best, l - x)
                x = max(x, r)
            best = max(best, ROAD_RIGHT - x)
            self.assertGreaterEqual(best, 70)


if __name__ == "__main__":
    unittest.main()
