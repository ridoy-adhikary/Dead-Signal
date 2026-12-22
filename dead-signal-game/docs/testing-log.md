# Testing log

Automated checks run in a headless Linux container (SDL dummy video/audio), 2026-12-03.

## Logic tests: `python -m unittest discover tests` -> 21 passed
- Maps rectangular and enclosed
- Diagonal movement not faster than straight
- Player cannot pass a wall, can walk away from it, slides along it
- Health clamps at max on heal and at 0 on damage
- Fire only with pistol and ammo; ammo decreases once per shot; reload never exceeds reserve
- Enemy idle outside detection range, chases inside it, attack cooldown (1-3 hits in 3 s), dies at 0 HP
- Menu input does not start/move the player
- Hospital door locked without key, opens with key
- Items collected once
- Clue recorded once and sets its flag
- Puzzle: wrong order resets switches and keeps the gate shut; right order opens it; cannot be re-broken
- Pause freezes enemies and bullets; clicking in pause does not fire
- No shooting during dialogue
- Restart resets all state; retry from checkpoint restores the area
- Game over at zero health
- Car speed limited, fuel burns, wreck damages and pushes car out, out of fuel fails
- Every obstacle row on the highway leaves a gap wide enough for the car

## Full playthrough: `python tests/playthrough.py` -> PLAYTHROUGH OK
A bot uses only held keys, E, mouse aim and clicks: title -> intro -> radio -> newspaper -> police station
(pistol, ammo, file, key, kills both Hollowed) -> hospital (locked basement, wrong breaker order, correct
order) -> access card + tape -> car -> full highway drive (finished with 63% car, 24 fuel) -> facility
(locked door, logs, security terminal) -> Echo Core -> choice -> ending -> back to title.
All 5 clues collected. About 156 s of game time at bot speed.

With `--mortal` (no god mode) the bot survives the town, police station, hospital and highway, and is
killed by the Facility Subject because it walks straight into it without fighting. That is expected:
the Subject is meant to be shot or avoided.

## Still to check by hand on Windows
- [ ] Window opens with `pgzrun game.py` and `run_game.bat`
- [ ] Sound plays on laptop speakers and volume is comfortable
- [ ] Mouse aiming feels right at your screen scaling
- [ ] Darkness level readable on your monitor
