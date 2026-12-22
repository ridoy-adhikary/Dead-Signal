# DEAD SIGNAL - Presentation / Explainer Script

A spoken script for demonstrating and explaining the game, plus a future
development roadmap. Target length: about 6-8 minutes with the live demo.
Lines in _italics_ are stage directions; everything else is spoken.

---

## 1. Opening hook (about 45 seconds)

> Imagine getting a radio call from your missing sister after three years.
> She tells you to stay away. You go anyway.

_Start on the title screen. Let the music play._

> This is **DEAD SIGNAL: The Town That Disappeared** - a short, complete 2D
> top-down horror and mystery game. It is built in **Python** on top of
> **Pygame**, and it runs completely offline.

> It was built from a written game-design blueprint as a vertical slice: a
> small but finished game that shows the full experience from title screen to
> ending, rather than an unfinished large one.

---

## 2. What the game is (about 45 seconds)

> The player is Daniel, searching for his sister Emily in the abandoned town
> of Black Hollow. To reach the end you explore and investigate, collect clues
> and keys, solve a small puzzle, fight or avoid monsters, drive a car along a
> dangerous highway, and finally make a choice that changes the ending.

> Everything you see and hear is generated in code: the pixel-art sprites are
> painted procedurally, and the sound effects and background music are
> synthesized at start-up. There are no third-party assets to download or
> license.

_Show the Controls screen briefly._

> Keyboard and mouse controls: **WASD** or the arrow keys to move, the mouse
> to aim the flashlight and pistol, left-click to fire, **E** to interact,
> **R** to reload, **J** for the journal, **Esc** to pause, **M** to mute, and
> **V** to toggle spoken narration. **F11** or **Alt+Enter** switches between
> fullscreen and windowed.

---

## 3. Live demo route (about 3-4 minutes)

### Main Street

_Start a new game. Let the intro play for a few seconds, then skip or continue._

> The game opens with the radio transmission. Daniel drives into town anyway.
> The HUD keeps the objective visible at all times, so the player always knows
> what to do next.

_Walk east to the emergency radio and interact._

> The emergency radio updates the objective and plays the next part of the
> story. This is how the game paces itself: story flags drive the objectives,
> the chapter banner, and the dialogue.

_Read the newspaper on the bench._

> Clues are stored in the journal, which you can open at any time with **J**.
> The journal records what the player has found, so the mystery can be read in
> order later.

### Police Station

_Enter the police station. Show the weapon cabinet, file, and key._

> The police station is where the game opens up. Here the player finds the
> pistol, ammunition, the missing-persons file, and the hospital key. Two
> Hollowed enemies patrol the station, so this is also where combat becomes
> important.

_Fire a few shots at an enemy. Point out the ammo counter._

> For demonstration purposes this build starts with the pistol and unlimited
> ammo, shown as **UNLIMITED** in the HUD. In the normal configuration the
> player has to find the pistol and manage an eight-round magazine, reserve
> ammo, and reloading. These are two settings in `settings.py`:
> `START_WITH_PISTOL` and `UNLIMITED_AMMO`.

### Memorial Hospital

_Enter the hospital and walk to the breaker room. Pull the breakers in the
wrong order first, then the correct order: 3, 1, 4, 2._

> The hospital contains the game's environmental puzzle. Emily's note gives the
> breaker order, and pulling them in the wrong order resets the panel. Solving
> it restores emergency power, opens the sealed basement, and makes the
> hospital brighter.

_Take the access card and play the tape._

> The basement rewards the player with the Halvorsen Facility access card and
> Emily's tape recording, which pushes the story toward its final location.

### The Highway

_Return to the car and start driving. Accelerate, steer around obstacles, and
let the fuel and car-health bars change._

> The driving section changes the pace completely. The road scrolls, the car
> has speed, fuel, and damage, and obstacles like wrecks, trees, barriers, and
> even Hollowed in the road force the player to steer. Reaching the facility
> gate ends the section, and checkpoints mean a crash sends the player back
> rather than to the very beginning.

### Underground Facility and ending

_Enter the facility, read the research log, use the security terminal to
unlock the core chamber, then use the Echo Core terminal._

> The last area ties the mystery together. The player learns that the Hollowed
> are the missing people of Black Hollow and that the Echo Core stores minds as
> signals. The final terminal presents the choice: shut the Core down and let
> everyone, including Emily, go quiet - or stay and keep listening.

_Choose an ending. Let the ending text appear._

> The game has two endings, then credits, and then it returns to the title
> screen. That completes the full loop from menu to ending.

---

## 4. How it is built (about 60-90 seconds)

> The project is split into small modules, each with one responsibility:

- `game.py` - entry point; forwards Pygame callbacks to the game coordinator.
- `core.py` - the state machine, input routing, interaction, updating, and
  drawing. Only the active state reads input, so you cannot shoot during
  dialogue or move during a menu.
- `world.py` and `maps.py` - tile maps, props, interactables, and collision
  geometry. The maps are text grids, so levels can be edited as text.
- `player.py`, `enemy.py`, `bullet.py`, and `vehicle.py` - the game objects and
  their own update logic.
- `story.py` - dialogue, clues, chapters, objectives, and story flags.
- `effects.py` - darkness, the flashlight cone, fog, rain, particles, and
  screen shake.
- `ui.py`, `sprites.py`, and `audio.py` - HUD and menus, procedural pixel art,
  and synthesized sound.
- `voice.py` - spoken narration through the built-in Windows SAPI voice.
- `collision.py` - reusable axis-separated collision so the player slides along
  walls instead of sticking to corners.

> Story progress is stored as named flags, not fragile numbers, and the
> objective text and chapter banners are derived from those flags. That makes
> the story easy to extend without breaking progression.

---

## 5. Quality and testing (about 45 seconds)

> The project is covered by two automated checks. The unit tests cover movement,
> collision, health, ammo and reloading, enemy behaviour, menu isolation,
> locked doors, one-time pickups, clue recording, the breaker puzzle, pause
> behaviour, checkpoints, restarting, and the driving system.

> The second check is an automated full playthrough. A bot plays the real game
> using only the real input path - held keys, interaction, mouse aim, and
> clicks - from the title screen to an ending. It proves that every area is
> reachable and the route has no soft locks.

_If asked, mention the current result: all 21 logic tests pass, and the bot
completes the route with all five clues collected._

---

## 6. Future development roadmap

### Near term - polish the vertical slice

- Add more enemy variety and a proper boss encounter for the facility.
- Improve animation: attack, hurt, death, and environmental props.
- Expand the flashlight and darkness system with shadows and light flicker.
- Add more clues, optional rooms, and small side stories.
- Add controller support and remappable keys.
- Add an options screen for music, effects, narration, and fullscreen.

### Mid term - deepen the systems

- A real inventory with consumables and a few weapon classes.
- More environmental puzzles and keys that interconnect areas.
- Smarter enemy AI: patrol routes, sound detection, and group behaviour.
- A save system with multiple slots, not just a single checkpoint.
- More branching dialogue and at least one additional ending.
- Localization support, starting with English and Chinese text.

### Long term - production quality

- Replace procedural sprites with hand-drawn or higher-resolution art where it
  matters most, keeping the current palette and 3/4 view.
- Add a composed soundtrack and recorded voice acting, while keeping the
  synthesized audio as a fallback.
- Package the game as a standalone Windows executable so players do not need
  Python installed.
- Add accessibility options: larger text, reduced flashing, subtitles on by
  default, and adjustable narration speed.
- Performance and compatibility passes across screen sizes, refresh rates, and
  lower-end hardware.

---

## 7. Closing (about 20 seconds)

> DEAD SIGNAL is a complete, testable vertical slice: it has a story, combat,
> puzzles, driving, a choice, and two endings. The architecture is intentionally
> modular, so each part - art, audio, enemies, maps, or story - can grow without
> rewriting the whole game.

> Thank you. I am happy to answer questions about the design, the code, or what
> comes next.

---

## Optional Q&A notes

- **Why Python and Pygame?** Fast to prototype, easy to read, and Pygame gives
  direct control over rendering and input.
- **Why procedural art and audio?** It keeps the project self-contained, avoids
  licensing, and keeps the download small.
- **How is progression tracked?** Named story flags in `story.py`; objectives,
  chapters, and endings are derived from them.
- **How do checkpoints work?** The whole run is deep-copied and restored, then
  bullets are cleared and the player gets a small health buffer.
- **Why fullscreen scaling?** The game renders at a fixed 960x600 logical
  resolution and scales to the monitor, preserving the aspect ratio.
