# Design notes

## States
`MENU`, `CONTROLS`, `INTRO`, `EXPLORATION`, `DIALOGUE`, `DRIVING`, `PAUSED`, `JOURNAL`, `GAME_OVER`,
`CHOICE`, `ENDING`. Only the active state reads input or updates the world, so nothing leaks between
states (no shooting in dialogue/menus/driving, pause freezes enemies, bullets, timers and the car).
The puzzle runs inside `EXPLORATION` as in-world switches rather than a separate screen.

## Story flags
`sister_message_received`, `found_newspaper`, `entered_police`, `obtained_pistol`, `found_police_report`,
`hospital_key`, `entered_hospital`, `found_breaker_note`, `puzzle_solved`, `hospital_power_restored`,
`has_keycard`, `found_tape`, `driving`, `in_facility`, `found_echo_log`, `facility_unlocked`, `ending`.
The objective text and chapter banners are derived from these flags (`story.Story.objective`).

## Chapters
| Chapter | Entry | Required | Exit |
|---|---|---|---|
| 1 Arrival | Start | Reach Main Street | Hear the radio |
| 2 Silent Town | Radio heard | Newspaper, find police station | Enter police station |
| 3 Police Station | Enter | Pistol, file, hospital key | Unlock hospital |
| 4 Memorial Hospital | Enter | Note, breakers 3-1-4-2, access card | Use the car |
| 5 The Highway | Car | Reach the gate with fuel and car health left | Facility gate |
| 6 Underground Facility | Gate | Security terminal, core terminal | Final choice |

## Tuning
Everything numeric lives in `settings.py` (player speed 150 px/s, pistol 8-round magazine, Hollowed
100 HP = 3 hits, Facility Subject 340 HP, car top speed 330 px/s, fuel 70 + 35 per can).

## Map legend
See the docstring at the top of `maps.py`. Maps are 32 px tile grids; letters place props, enemies and
interactables, so layouts can be edited as text.
