"""Regression checks for ranged enemies and projectile ownership."""
import unittest
import pygame
from test_logic import Held, new_game_in_town, no_walls
from enemy import Gunner
from player import Player
from bullet import Bullet


class TestGunners(unittest.TestCase):
    def test_guard_warns_then_fires_with_cooldown(self):
        guard = Gunner(100, 150)
        player = Player(260, 150)
        self.assertIsNone(guard.update(0.01, player, no_walls))
        self.assertGreater(guard.windup, 0)
        events = [guard.update(0.1, player, no_walls) for _ in range(10)]
        self.assertEqual(events.count("shoot"), 1)
        self.assertGreater(guard.attack_timer, 0)
        guard.take_damage(1000)
        self.assertIsNone(guard.update(1, player, no_walls))

    def test_wall_interrupts_aim(self):
        guard = Gunner(100, 150)
        player = Player(260, 150)
        guard.update(0.01, player, no_walls)
        wall = pygame.Rect(170, 0, 32, 300)
        events = [guard.update(0.1, player, lambda rect: [wall] if rect.colliderect(wall) else []) for _ in range(30)]
        self.assertNotIn("shoot", events)
        self.assertEqual(player.health, player.max_health)

    def test_hostile_bullet_hits_player_and_pause_freezes_it(self):
        game = new_game_in_town()
        area = game.run.area
        area.props = []
        area.point_solid = lambda x, y: False
        game.run.enemies[area.name] = []
        player = game.run.player
        player.x, player.y = 400, 400
        bullet = Bullet(370, 384, 1, 0, hostile=True)
        game.run.bullets = [bullet]
        game.key_down(pygame.K_ESCAPE)
        game.update(0.1, Held())
        self.assertEqual(bullet.x, 370)
        game.key_down(pygame.K_ESCAPE)
        for _ in range(10):
            game.update(0.01, Held())
        self.assertEqual(player.health, player.max_health - bullet.damage)
        self.assertFalse(game.run.bullets)

    def test_cover_absorbs_hostile_bullet(self):
        game = new_game_in_town()
        area = game.run.area
        area.props = [{"rect": pygame.Rect(375, 350, 10, 100)}]
        area.point_solid = lambda x, y: False
        game.run.enemies[area.name] = []
        player = game.run.player
        player.x, player.y = 400, 400
        game.run.bullets = [Bullet(370, 384, 1, 0, hostile=True)]
        for _ in range(10):
            game.update(0.01, Held())
        self.assertEqual(player.health, player.max_health)
        self.assertFalse(game.run.bullets)

