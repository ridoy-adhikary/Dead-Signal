# DEAD SIGNAL - The Town That Disappeared

A 2D top-down horror / mystery / survival game in **Python + Pygame Zero**, built from the
Version 2.0 blueprint (`idea.txt`). Daniel follows a radio signal from his missing sister Emily
into the abandoned town of Black Hollow.

## Game preview

![Exploring Black Hollow with a flashlight in the rain](../docs/media/exploration.gif)

*Main Street exploration, captured from the game with scripted inputs.*

![Driving along the highway toward the facility](../docs/media/highway.gif)

*Highway driving with headlights, obstacles, fuel, and vehicle health.*

See the [repository README](../README.md#game-preview) for the title screen and capture instructions.

## Play

**Standalone Windows download:** get [Dead-Signal-Windows-x64.exe](https://github.com/ridoy-adhikary/Dead-Signal/releases/latest/download/Dead-Signal-Windows-x64.exe) and double-click it. No Python required. Windows 10/11, 64-bit.

The instructions below are for running the source code.

**Windows, easiest:** double-click `run_game.bat` (uses your installed Python and installs
dependencies if `pygame` is missing).

**Manual (any OS):**

```bash
python -m pip install -r requirements.txt
python game.py
```

With Pygame Zero installed, `python game.py` and `pgzrun game.py` use its windowed runner.
Without Pygame Zero, `python game.py` uses the plain-Pygame fullscreen fallback;
F11 / Alt+Enter toggles window mode in that fallback.

The current settings start Daniel with a pistol and unlimited ammunition. These assists
can be disabled in `settings.py`. Checkpoints last only for the current application session.

Python 3.11 or 3.12 is the safest choice. 3.13 also works with pygame 2.6.

## Controls

| Key | Action |
|---|---|
| W A S D / arrows | Move |
| Mouse | Aim flashlight and pistol |
| Left click | Fire (after you find the pistol) |
| R | Reload |
| E | Interact: read, pick up, open, pull, drive |
| J | Journal (clues) |
| Space / Enter / click | Continue dialogue |
| Esc | Pause (resume, journal, controls, checkpoint, restart, menu, quit) |
| M | Mute music, sound effects and narration |
| V | Toggle spoken narration (dialogue + objectives) |
| F11 / Alt+Enter | Toggle fullscreen (plain-Pygame fallback only) |
| E near the town car | Get in / get out |
| F inside the town car | Start the highway trip after finding the access card |
| Driving: W / S / A / D | Accelerate, brake/reverse, steer |

## The complete route

1. Title -> radio intro in the car (Esc skips).
2. **Chapter 1-2, Main Street:** emergency radio (Emily's message), newspaper clue. Hospital is locked.
3. **Chapter 3, Police Station:** pistol + ammo, missing persons file, hospital key in the evidence locker. Two Hollowed.
4. **Chapter 4, Memorial Hospital:** Emily's note gives the breaker order; pull breakers 3-1-4-2 to restore power and open the basement; take the access card and Emily's tape.
5. **Chapter 5, The Highway:** drive to the facility. Dodge wrecks, trees and barriers; grab fuel cans.
6. **Chapter 6, Service Depot:** cross the loading bays, open the security shutter at the controls, and take the freight lift down.
7. **Chapter 7, Underground Facility:** security terminal unlocks the core chamber, past the Facility Subject; the Echo Core terminal leads to the final choice.
8. Two endings, then credits and back to the title.

Dying or wrecking the car offers **Retry from checkpoint** (saved on every area change and when driving starts).

## Pistol guards and expanded areas

Each exploration map includes outer patrol sections on both sides, with lights,
cover and first-aid pickups. Pistol guards show a red aiming marker before firing.
Their red-orange bullets can be dodged or blocked by walls and solid props.
The town car also provides cover.

## Project layout

| File | Responsibility |
|---|---|
| `game.py` | Pygame Zero entry point; forwards `update`/`draw`/input to `core.Game` |
| `core.py` | Game coordinator: state machine, input routing, interaction, rendering |
| `settings.py` | Screen size, colours and every tuning constant |
| `player.py` / `enemy.py` / `bullet.py` / `vehicle.py` | Game objects with their own state and `update(dt)` |
| `world.py` / `maps.py` | Tile maps, props, interactables, collision geometry |
| `story.py` | Dialogue, clues, chapters, objectives, story flags, endings |
| `collision.py` | Axis-separated movement and collision helpers |
| `effects.py` | Darkness + flashlight, fog, rain, particles, screen shake |
| `ui.py` | HUD, menus, dialogue panel, journal |
| `sprites.py` | Procedural pixel art (no image files needed) |
| `audio.py` | Synthesized sound effects (no sound files needed) |
| `tests/` | Logic tests and an automated full playthrough |

## Tests

```bash
python -m unittest discover tests     # 25 logic tests (movement, collision, ammo, puzzle, pause, driving...)
python tests/playthrough.py            # a bot plays title -> ending using real input; --shots saves screenshots
```

## Art and sound

All sprites are painted in code (`sprites.py`) and all sounds, including the looping ambient music, are
synthesized (`audio.py`), so there are no third-party assets and nothing to license. Dialogue and
objectives are spoken through the built-in Windows SAPI voice (`voice.py`); press **V** to toggle it.
See `docs/asset-credits.md`. To move to hand-drawn art later, replace a `sprites.py` function with an
image load; names in blueprint section 24 are a good target.
