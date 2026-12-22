<div align="center">

### 🎮 Your journey into Black Hollow starts here

**A missing sister. A mysterious signal. A town hiding the truth.**

📻 Follow the signal, survive the darkness, and uncover the full story.

[![Download for Windows](https://img.shields.io/badge/⬇_DOWNLOAD_FOR_WINDOWS-Dead_Signal.exe-B91C1C?style=for-the-badge)](https://github.com/ridoy-adhikary/Dead-Signal/releases/latest/download/Dead-Signal-Windows-x64.exe)

🖥️ **Windows 10/11 · 64-bit** &nbsp; | &nbsp; 📦 **Full game included** &nbsp; | &nbsp; 🐍 **No Python needed**

Download the `.exe`, double-click to launch, and step into Black Hollow. Play offline once downloaded.

</div>

---

# DEAD SIGNAL — The Town That Disappeared

An offline, single-player, top-down horror mystery made with **Python and Pygame**, with Pygame Zero support.

Daniel receives a radio transmission from his sister Emily, who disappeared three years ago. Following her signal into Black Hollow, he explores abandoned buildings, fights creatures and armed guards, restores emergency power, and uncovers the experiment beneath the town.

## Game preview

![DEAD SIGNAL title screen with the main menu](docs/media/title-screen.png)

*Figure 1. The game's title screen and main menu.*

### Explore Black Hollow

![Animated gameplay showing Daniel walking through rainy Main Street and aiming his flashlight](docs/media/exploration.gif)

*Figure 2. Main Street exploration: movement, mouse-directed flashlight, rain, and the objective HUD.*

### Drive to the facility

![Animated highway gameplay showing the car, headlights, road obstacles, fuel, and health](docs/media/highway.gif)

*Figure 3. The highway section, with steering, obstacles, headlights, and vehicle status.*

These looping six-second GIFs are captured from the actual game renderer using scripted inputs. To regenerate them, install the game dependencies, put FFmpeg on PATH, and run `python tools/capture_previews.py` from the repository root.

## Features

- Five exploration areas: Main Street, Police Station, Memorial Hospital, Service Depot, and Underground Facility.
- Mouse-aimed combat, enemy attack warnings, health pickups, and cover.
- Clues, a journal, contextual objectives, locked routes, and a breaker puzzle.
- A steerable town car and a separate highway survival section.
- Two endings and in-session retry checkpoints.
- Procedural pixel art, flashlight lighting, fog, rain, synthesized music and sound.
- Optional Windows speech narration for dialogue and objectives.

## Download and play (Windows)

Download **[Dead-Signal-Windows-x64.exe](https://github.com/ridoy-adhikary/Dead-Signal/releases/latest/download/Dead-Signal-Windows-x64.exe)** from the [latest release](https://github.com/ridoy-adhikary/Dead-Signal/releases/latest), then double-click it. The complete game is included. No Python installation, separate assets, or internet connection is needed to play.

Requires **Windows 10/11, 64-bit**. F11 or Alt+Enter toggles fullscreen. The executable is unsigned, so Windows may display an unrecognized-app warning. Checkpoints last only for the current session.

## Run from source

Use Python 3.11 or 3.12. From this repository's root:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Then install and launch:

```bash
python -m pip install -r dead-signal-game/requirements.txt
cd dead-signal-game
python game.py
```

On Windows, you can also double-click `dead-signal-game/run_game.bat` with Python installed and available on PATH.

When Pygame Zero is installed, `python game.py` uses its windowed runner. Without Pygame Zero, the plain-Pygame fallback starts fullscreen and supports F11 or Alt+Enter to toggle window mode.

## Controls

| Input | Action |
|---|---|
| WASD / arrows | Move; control the car while driving |
| Mouse / left click | Aim / fire |
| E | Interact or enter/exit the town car |
| F inside town car | Start highway trip once the access card is found |
| R | Reload |
| J | Journal |
| Space / Enter / click | Advance dialogue |
| Esc | Pause |
| M | Mute audio |
| V | Toggle narration |

The current configuration starts Daniel with a pistol and unlimited ammunition. Change `START_WITH_PISTOL` and `UNLIMITED_AMMO` in `dead-signal-game/settings.py` to disable these assists. Checkpoints are kept in memory and are lost when the application closes.

## Tests

From `dead-signal-game/`:

```bash
python -m unittest discover tests
python tests/playthrough.py
```

Both run with headless SDL drivers. The playthrough bot follows the story route through one ending and back to the title; it restores player health by default, so it checks progression rather than survival balance. Add `--shots` to save screenshots locally or `--mortal` to disable the health assist.

GitHub Actions runs the logic tests on Windows and Linux with Python 3.12, plus the automated playthrough on Linux.

## Project structure

| Path | Purpose |
|---|---|
| `dead-signal-game/game.py` | Application entry point and event loop adapters |
| `dead-signal-game/core.py` | State machine, game coordination, interactions, checkpoints, rendering |
| `dead-signal-game/player.py`, `enemy.py`, `bullet.py` | Characters and combat |
| `dead-signal-game/maps.py`, `world.py`, `collision.py` | Tile layouts, objects, collision |
| `dead-signal-game/story.py` | Dialogue, clues, objectives, endings |
| `dead-signal-game/vehicle.py` | Town and highway driving |
| `dead-signal-game/sprites.py`, `effects.py`, `ui.py` | Art, lighting, effects, interface |
| `dead-signal-game/audio.py`, `voice.py` | Synthesized audio and Windows narration |
| `dead-signal-game/tests/` | Logic tests and playthrough bot |
| `dead-signal-game/docs/` | Design notes, testing history, presentation script, credits |
| `idea.txt` | Original development blueprint; some plans differ from the current implementation |

See the [game guide](dead-signal-game/README.md) for the story route (spoilers), [design notes](dead-signal-game/docs/design.md), and [asset credits](dead-signal-game/docs/asset-credits.md).

## Build the Windows executable

On Windows with standard 64-bit CPython 3.12, create and activate a virtual environment, then run:

```bash
python -m pip install -r requirements-build.txt
python tools/build_windows.py
```

The standalone game is written to `dist/Dead-Signal-Windows-x64.exe`. GitHub Actions builds it when a `v*` tag is pushed, tests the story route inside the executable, and publishes the verified executable with a SHA-256 checksum. Packaging uses [PyInstaller one-file mode](https://pyinstaller.org/en/stable/usage.html).

## License

Licensed under the [MIT License](LICENSE). Copyright (c) 2026 Ridoy Kumar Adhikary. Dependencies retain their own licenses.
