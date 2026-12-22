"""Capture README media from the real renderer. Requires pygame and ffmpeg on PATH.

Run from the repository root: python tools/capture_previews.py
Scenes use scripted inputs; they are demonstrations, not an unassisted playthrough.
"""
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dead-signal-game'))

import pygame
from core import Game, Run


class Held(dict):
    def __getitem__(self, key):
        return self.get(key, False)


def capture(name, setup, inputs):
    random.seed(7)
    game = Game()
    game.run = Run()
    game.state = 'EXPLORATION'
    setup(game)
    with tempfile.TemporaryDirectory(prefix='dead-signal-frames-') as frames:
        for frame in range(72):
            for step in range(5):
                t = (frame * 5 + step) / 60
                keys, mouse = inputs(game, t)
                game.update(1 / 60, keys, mouse)
            game.draw(screen)
            small = pygame.transform.scale(screen, (640, 400))
            pygame.image.save(small, str(Path(frames) / f'{frame:03d}.png'))
        subprocess.run([
            'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
            '-framerate', '12', '-i', str(Path(frames) / '%03d.png'),
            '-filter_complex',
            '[0:v]split[a][b];[a]palettegen=max_colors=128[p];'
            '[b][p]paletteuse=dither=bayer:bayer_scale=3',
            '-loop', '0', str(output / f'{name}.gif'),
        ], check=True)


def town(game):
    game.run.player.x = 40 * 32
    game.run.player.y = 10 * 32
    game.run.story.set('sister_message_received')


def town_inputs(game, t):
    keys = Held({pygame.K_d: t < 3, pygame.K_a: t >= 3})
    return keys, (480 + 200 * math.cos(t), 250 + 100 * math.sin(t))


def highway(game):
    game._start_driving()
    game.banner = None


def highway_inputs(game, t):
    return Held({pygame.K_w: True, pygame.K_a: 2 < t < 2.5,
                 pygame.K_d: 4 < t < 4.5}), (480, 300)


if __name__ == '__main__':
    pygame.init()
    screen = pygame.display.set_mode((960, 600))
    output = ROOT / 'docs' / 'media'
    output.mkdir(parents=True, exist_ok=True)
    random.seed(7)
    Game().draw(screen)
    pygame.image.save(screen, str(output / 'title-screen.png'))
    capture('exploration', town, town_inputs)
    capture('highway', highway, highway_inputs)
    pygame.quit()
    print(f'Captured previews in {output}')
