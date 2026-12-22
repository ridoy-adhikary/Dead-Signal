"""DEAD SIGNAL - The Town That Disappeared.

Pygame Zero entry point. Launch with:
    pgzrun game.py
or:
    python game.py

This file only forwards Pygame Zero's callbacks to the Game coordinator in
core.py, which owns the state machine and all game rules.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame  # noqa: E402

import audio  # noqa: E402
from settings import WIDTH, HEIGHT, TITLE  # noqa: E402,F401

_game = None


def _get():
    global _game
    if _game is None:
        from core import Game
        audio.init()
        pygame.mouse.set_visible(True)
        _game = Game()
    return _game


def update(dt):
    g = _get()
    g.update(dt, pygame.key.get_pressed(), pygame.mouse.get_pos())
    # hide the OS cursor while the in-game crosshair is shown
    pygame.mouse.set_visible(g.state != "EXPLORATION")
    if g.want_quit:
        sys.exit(0)


def draw():
    _get().draw(screen.surface)  # noqa: F821  (screen is injected by Pygame Zero)


def on_key_down(key):
    _get().key_down(int(key))


def on_mouse_down(pos, button):
    _get().mouse_down(pos, int(button))


def on_mouse_move(pos):
    _get().mouse_move(pos)


class _ScreenProxy:
    def __init__(self, surface):
        self.surface = surface


def _make_screen(fullscreen):
    flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE)
    return pygame.display.set_mode((WIDTH, HEIGHT), flags, vsync=1)


def _run_standalone():
    """Pygame-only fallback used when Pygame Zero is not installed.

    Starts fullscreen, scaled from the 960x600 logical resolution. F11 or
    Alt+Enter toggles fullscreen.
    """
    os.environ.setdefault("SDL_VIDEO_FULLSCREEN_DISPLAY", "0")
    os.environ.setdefault("SDL_VIDEO_WINDOW_POS", "0,0")
    pygame.mixer.pre_init(22050, -16, 2)
    pygame.init()
    fullscreen = True
    proxy = _ScreenProxy(_make_screen(fullscreen))
    globals()["screen"] = proxy
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    try:
        while True:
            dt = clock.tick(60) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F11 or (
                            event.key == pygame.K_RETURN and event.mod & pygame.KMOD_ALT):
                        fullscreen = not fullscreen
                        proxy.surface = _make_screen(fullscreen)
                        continue
                    on_key_down(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    on_mouse_down(event.pos, event.button)
                elif event.type == pygame.MOUSEMOTION:
                    on_mouse_move(event.pos)
            update(dt)
            draw()
            pygame.display.flip()
    except SystemExit:
        return
    finally:
        pygame.quit()


if __name__ == "__main__":
    try:
        import pgzrun
    except ImportError:
        _run_standalone()
    else:
        pgzrun.go()
