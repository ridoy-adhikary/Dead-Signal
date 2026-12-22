"""Area layouts for Black Hollow.

Each map is a grid of 32x32 tiles. Letters in the grid are explained by the
legend. Single characters listed in an area's "objects" dict place an
interactable (door, item, clue, switch...) on top of that area's floor tile.

Tile legend (shared):
  F fence        g grass        d dirt        , road        = road + lane line
  . sidewalk     R roof         # brick wall  C concrete wall
  w wood floor   h hospital floor   H hospital wall
  m metal floor  M metal wall   ~ void (solid, black)
Prop / spawn legend (shared, drawn on the area's floor):
  P player spawn    G pistol guard    E Hollowed     S Facility Subject
  T tree   b bin   L street lamp (light)   l ceiling light   W wrecked car
  k filing cabinet   K locker   D desk   V evidence board   Z bed   z wheelchair
  c medical cart   r server rack   p pipes   n bench
"""

SOLID_TILES = set("FR#CHM~")

TOWN = {
    "name": "town",
    "title": "Black Hollow - Main Street",
    "floor": ".",
    "darkness": 95,
    "rain": True,
    "grid": [
        "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF",
        "FgggggggFgggggggggggFgTggggggggggggTgggggggggggggTgggggggTgFgggggggggggFgggggggF",
        "FgLgggTgFgggggggggggFgRRRRRRRRRRRggggggggggggggRRRRRRRRRRRgFgggggggggggFggLgggTF",
        "FgggggggFggLggggTgggFgRRRRRRRRRRRggggTgggggggggRRRRRRRRRRRgFgggLggggTggFgggggggF",
        "FgggGgggFgggggggggggFgRRRRRRRRRRRggggggggggggggRRRRRRRRRRRgFgggggggggggFggggGggF",
        "FgggggggFgggggEgggggFgRRRRRRRRRRRgggggggggTggggRRRRRRRRRRRgFggggggEggggFgggggggF",
        "FgggggggFgggggggggggFg#####1#####ggggggggggggggHHHH2HHHHHHgFgggggggggggFgggggggF",
        "FgLgggTgFgggggggggggF...L......b.....L....4n.....L.....b..7FgggggggggggFggLgggTF",
        "FggggggggggLggggTgggg,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,ggggLggggTggggggggggF",
        "Fgggggggggggggggggggg=,=,=,=,=,=,=,=,=,=,=,=,=,=,=,=,=,=,=,ggggggggggggggggggggF",
        "Fgggggggggggggggggggg,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,ggggggggggggggggggggF",
        "FgggggggFgggggggggggF...L...........L.......L..........L...FgggggggggggFgggggggF",
        "FgLgggTgFgggggggggggFggggggggTggggggg,,,,,,gggggggggggggTggFgggggggggggFggLgggTF",
        "FgggggggFggLggggTgggFgggggggggggggggL,,,,,,LgggggggggggggggFgggLggggTggFgggggggF",
        "FgggggggFgggggggggggFgTggggggggggggg.,,,,,,.gggggWgggggggggFgggggggggggFgggggggF",
        "FgggggggFgggggggggggFgggggddddddgggg.,,,,,,.gggggggggggggggFgggggggggggFgggggggF",
        "FgggggggFgggggggggggFgggggddddddgTgg.,,,,,,.ggggggggTEggg6gFgggggggggggFgggggggF",
        "FgLgggTgFgggggggggggFggggddEdddddggg.,,,,,,.ggggggggggggggTFgggggggggggFggLgggTF",
        "FgggggggFggLggggTgggFggggdddd5dddggg.,,,,,,.ggTggggggggggggFgggLggggTggFgggggggF",
        "FgggggggFgggggggggggFgggggddddddgggTL,,,,,,LgggggggggggggggFgggggggggggFgggggggF",
        "FgggggggFgggggggggggFgTgggggggggggggg,,,,,,gggggggggggTggggFgggggggggggFgggggggF",
        "FgggGgggFgggggEgggggFggggggggggggggg.,,,P,,.gggggggggggggggFggggggEggggFggggGggF",
        "FgLgggTgFgggggggggggFgggggggggTggggg.,,,,,,.ggggggTggggggggFgggggggggggFggLgggTF",
        "FgggvgggFggLqgggTgggFggggggggggggggg.,,3,,,.gggggggggggggggFgggLggguTggFggggvggF",
        "FgggggggFgggggggggggFggTgggggggggggg.,,,,,,.gggggggggggggggFgggggggggggFgggggggF",
        "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF",
    ],
    "tiles": {"T": "g", "W": "g", "E": "d", "5": "d", "6": "g", "L": "."},  # E/5 sit on the dirt lot
    "objects": {
        "v": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Patrol first aid"},
        "q": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "West wing first aid"},
        "u": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "East wing ammunition"},

        "1": {"type": "door", "sprite": "door", "target": "police", "spawn": "door_in",
              "label": "Police Station"},
        "2": {"type": "door", "sprite": "door", "target": "hospital", "spawn": "door_in",
              "label": "Memorial Hospital", "requires_item": "hospital_key",
              "locked_text": "Locked. A sign reads: QUARANTINE - POLICE ACCESS ONLY."},
        "3": {"type": "car", "label": "Your car"},
        "4": {"type": "clue", "sprite": ("item", "newspaper"), "clue": "newspaper",
              "label": "Newspaper", "verb": "Read"},
        "5": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Health pack"},
        "6": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "Ammunition"},
        "7": {"type": "radio", "sprite": ("prop", "radio"), "dialogue": "town_radio",
              "label": "Emergency radio", "verb": "Listen"},
    },
}

POLICE = {
    "name": "police",
    "title": "Black Hollow Police Station",
    "floor": "w",
    "darkness": 85,
    "grid": [
        "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC",
        "CwwwwwwwCwwwwwwwwwwwC1wwww2CwVwwwwwwwwkkkwwCwwwwwwwwwwwCwwwwwwwC",
        "CwlwwwDwCwwwwwwwwwwwCwwwwwwCwwwwwwwwwwwwwwwCwwwwwwwwwwwCwwlwwwDC",
        "CwwwwwwwCwwlwwwwDwwwCKwwwwwCwwwwwEwwwwwwwwwCwwwlwwwwDwwCwwwwwwwC",
        "CwwwGwwwCwwwwwwwwwwwCKwwwwwCwwwDwwwwwwDwwwwCwwwwwwwwwwwCwwwwGwwC",
        "CwwwwwwwCwwwwwEwwwwwCwwwwwwCwwwwww3wwwwwwwwCwwwwwwEwwwwCwwwwwwwC",
        "CwwwwwwwCwwwwwwwwwwwCwwlwwwCwwwwwwwwwwwwEwwCwwwwwwwwwwwCwwwwwwwC",
        "CwlwwwDwCwwwwwwwwwwwCCCCwCCCCCCCCCCwCCCCCCCCwwwwwwwwwwwCwwlwwwDC",
        "CwwwwwwwCwwlwwwwDwwwCwwwwwwwwwwwwwwwwwwwwwwCwwwlwwwwDwwCwwwwwwwC",
        "CwwwwwwwCwwwwwwwwwwwCwkkwwwwwwwwlwwwwwwwwkkCwwwwwwwwwwwCwwwwwwwC",
        "CwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwC",
        "CwwwwwwwwwwwwwwwwwwwwwwwwwwDwwwwwwwwDwwwwwwwwwwwwwwwwwwwwwwwwwwC",
        "CwlwGwDwwwwwwwEwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwEwwwwwwwlwGwDC",
        "CwwwwwwwCwwlwwwwDwwwCw6wwwwwwwwwwwwwwwwww7wCwwwlwwww4wwCwwwwwwwC",
        "CwwwvwwwCwwwqwwwwwwwCwwwwwwwwwwwwwwwwwwwwwwCwwwwwwwuwwwCwwwwvwwC",
        "CwwwwwwwCwwwwwwwwwwwCwwwwwwwwwwwPwwwwwwwwwwCwwwwwwwwwwwCwwwwwwwC",
        "CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC5CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC",
    ],
    "objects": {
        "v": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Patrol first aid"},
        "q": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "West wing first aid"},
        "u": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "East wing ammunition"},

        "1": {"type": "pickup", "sprite": ("item", "pistol"), "item": "pistol",
              "label": "Weapon cabinet", "verb": "Take"},
        "2": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "Ammunition"},
        "3": {"type": "clue", "sprite": ("item", "note"), "clue": "police_report",
              "label": "Missing persons file", "verb": "Read"},
        "4": {"type": "pickup", "sprite": ("prop", "locker"), "item": "hospital_key", "solid": True,
              "label": "Evidence locker", "verb": "Search", "keep_sprite": True},
        "5": {"type": "door", "sprite": "door", "target": "town", "spawn": "police_out", "label": "Exit to Main Street"},
        "6": {"type": "flavor", "sprite": ("prop", "radio"), "label": "Police radio", "verb": "Listen",
              "dialogue": "police_radio"},
        "7": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Health pack"},
    },
}

HOSPITAL = {
    "name": "hospital",
    "title": "Black Hollow Memorial Hospital",
    "floor": "h",
    "darkness": 115,
    "darkness_powered": 65,
    "grid": [
        "HHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH",
        "HhhhhhhhHhhhhhhhhhhhHmmmmmmmmHhhhhhhhHhhh5h6h7h8hHhhhhhhhhhhhHhhhhhhhH",
        "HhlhhhZhHhhhhhhhhhhhHmmrmmmrmHhZhhZhhHhhhhhhhhhhhHhhhhhhhhhhhHhhlhhhZH",
        "HhhhhhhhHhhlhhhhZhhhHmmmEmmmmHhhhhh4hHhhhhhhhhhhhHhhhlhhhhZhhHhhhhhhhH",
        "HhhhGhhhHhhhhhhhhhhhHmabmmmmmHhhhhhhhHhhhhh9hhhhhHhhhhhhhhhhhHhhhhGhhH",
        "HhhhhhhhHhhhhhEhhhhhHmmmmmmmmHhhhlhhhHhhhhhlhhhhhHhhhhhhEhhhhHhhhhhhhH",
        "HhhhhhhhHhhhhhhhhhhhHHHH0HHHHHHHhHHHHHHHHHHhHHHHHHhhhhhhhhhhhHhhhhhhhH",
        "HhlhhhZhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhlhhhZH",
        "HhhhhhhhhhhlhhhhZhhhhhhlhhhhhhhhhzhhhhhhlhhhhhhhhhhhhlhhhhZhhhhhhhhhhH",
        "HhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhH",
        "HhhhhhhhHhhhhhhhhhhhHHHHHhHHHHHHHHHHHHHHHHHhHHHHHHhhhhhhhhhhhHhhhhhhhH",
        "HhhhhhhhHhhhhhhhhhhhHhhhhhhhhhhhHhhhhhhhhhhhhhhhhHhhhhhhhhhhhHhhhhhhhH",
        "HhlhhhZhHhhhhhhhhhhhHhZhZhhZhhhhHhhhhhDhhhhhhhhchHhhhhhhhhhhhHhhlhhhZH",
        "HhhhhhhhHhhlhhhhZhhhHhhhhhhhhhhhHhhhhhhhhhhhhhhhhHhhhlhhhhZhhHhhhhhhhH",
        "HhhhhhhhHhhhhhhhhhhhHhhhhhEhhhhhHhhhhhhhhhhhhhhhhHhhhhhhhhhhhHhhhhhhhH",
        "HhhhGhhhHhhhhhEhhhhhHhhhhhhhhhh1Hhhhhhhhhhhhhh2hhHhhhhhhEhhhhHhhhhGhhH",
        "HhhhhhhhHhhhhhhhhhhhHhlhhhhhhhhhHhhhhlhhhhhhhhhhhHhhhhhhhhhhhHhhhhhhhH",
        "HhlhvhZhHhhhqhhhhhhhHhhhhhhhhhhhHhhhhhhhhhhhhhhhhHhhhhhhhuhhhHhhlhvhZH",
        "HhhhhhhhHhhhhhhhhhhhHhhhhhhhhhhhHhhhhhPhhhhhhhhhhHhhhhhhhhhhhHhhhhhhhH",
        "HHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH3HHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH",
    ],
    "tiles": {"a": "m", "b": "m", "r": "m", "0": "h", "E": "h"},
    "objects": {
        "v": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Patrol first aid"},
        "q": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "West wing first aid"},
        "u": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "East wing ammunition"},

        "0": {"type": "gate", "sprite": "metal_door", "requires_flag": "puzzle_solved",
              "label": "Basement door",
              "locked_text": "Sealed by an electronic lock. No power."},
        "1": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Health pack"},
        "2": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "Ammunition"},
        "3": {"type": "door", "sprite": "door", "target": "town", "spawn": "hospital_out", "label": "Exit to Main Street"},
        "4": {"type": "clue", "sprite": ("item", "note"), "clue": "breaker_note", "label": "Handwritten note", "verb": "Read"},
        "5": {"type": "switch", "n": 1, "label": "Breaker 1", "verb": "Pull"},
        "6": {"type": "switch", "n": 2, "label": "Breaker 2", "verb": "Pull"},
        "7": {"type": "switch", "n": 3, "label": "Breaker 3", "verb": "Pull"},
        "8": {"type": "switch", "n": 4, "label": "Breaker 4", "verb": "Pull"},
        "9": {"type": "flavor", "sprite": ("prop", "fusebox"), "label": "Emergency power panel", "verb": "Inspect",
              "dialogue": "breaker_panel"},
        "a": {"type": "pickup", "sprite": ("item", "keycard"), "item": "keycard", "label": "Access card", "verb": "Take"},
        "b": {"type": "clue", "sprite": ("item", "tape"), "clue": "emily_tape", "label": "Tape recorder", "verb": "Play"},
    },
}

FACILITY = {
    "name": "facility",
    "title": "Halvorsen Facility - Sublevel 3",
    "floor": "m",
    "darkness": 95,
    "grid": [
        "MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM",
        "MmmmmmmmMmmmmmmmmmmmMMMMMMMMMmmmmmmmmmmmmmmMMMMMMMMMmmmmmmmmmmmMmmmmmmmM",
        "MmlmmmrmMmmmmmmmmmmmMMMMMMMMMmrmmmmmmmmmmrmMMMMMMMMMmmmmmmmmmmmMmmlmmmrM",
        "MmmmmmmmMmmlmmmmrmmmMMMMMMMMMmmmmmmOmmmmmmmMMMMMMMMMmmmlmmmmrmmMmmmmmmmM",
        "MmmmGmmmMmmmmmmmmmmmMMMMMMMMMmrmmmmmmmmmmrmMMMMMMMMMmmmmmmmmmmmMmmmmGmmM",
        "MmmmmmmmMmmmmmEmmmmmMMMMMMMMMmmmmmmm1mmmmmmMMMMMMMMMmmmmmmEmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMMMMMMMMMmmlmmmmmmmmmlmMMMMMMMMMmmmmmmmmmmmMmmmmmmmM",
        "MmlmmmrmMmmmmmmmmmmmMMMMMMMMMMMMMMMM3MMMMMMMMMMMMMMMmmmmmmmmmmmMmmlmmmrM",
        "MmmmmmmmMmmlmmmmrmmmMMMMMMMMMmmmmmmmmmmmmmmMMMMMMMMMmmmlmmmmrmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMMMMMMMMMmrmmmmmmmmmmrmMMMMMMMMMmmmmmmmmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMMMMMMMMMmmmmmmSmmmmmmmMMMMMMMMMmmmmmmmmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMMMMMMMMMmmmmmmmmmmmmmmMMMMMMMMMmmmmmmmmmmmMmmmmmmmM",
        "MmlmmmrmMmmmmmmmmmmmMmmmmmmmMmrmmmmlmmmmmrmMmmmmmmmMmmmmmmmmmmmMmmlmmmrM",
        "MmmmmmmmMmmlmmmmrmmmMmmmmrmmMMMMMMMmMMMMMMMMmmrmm4mMmmmlmmmmrmmMmmmmmmmM",
        "MmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmM",
        "MmmmmmmmmmmmmmmmmmmmmmmlmmmmmmmmmmmmmmmmmmmmmmmlmmmmmmmmmmmmmmmmmmmmmmmM",
        "MmmmGmmmmmmmmmEmmmmmmmmmmEmmmmmmmmmmmmmmmmmmmEmmmmmmmmmmmmEmmmmmmmmmGmmM",
        "MmlmmmrmMmmmmmmmmmmmMmmmmmmmMppppppmmppppppMmmmmmmmMmmmmmmmm2mmMmmlmmmrM",
        "MmmmvmmmMmmlqmmmrmmmMmm6mmmmMmmmmmmmmmmmmmmMmmmm7mmMmmmlmmmurmmMmmmmvmmM",
        "MmmmmmmmMmmmmmmmmmmmMMMMMMMMMmmmmmmmPmmmmmmMMMMMMMMMmmmmmmmmmmmMmmmmmmmM",
        "MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM5MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM",
    ],
    "tiles": {"O": "m", "S": "m", "p": "m"},
    "objects": {
        "v": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Patrol first aid"},
        "q": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "West wing first aid"},
        "u": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "East wing ammunition"},

        "1": {"type": "terminal", "sprite": ("prop", "terminal"), "label": "Echo Core control terminal",
              "verb": "Use", "dialogue": "core_terminal", "final": True},
        "2": {"type": "terminal", "sprite": ("prop", "terminal"), "label": "Security terminal",
              "verb": "Use", "dialogue": "security_terminal", "sets_flag": "facility_unlocked"},
        "3": {"type": "gate", "sprite": "metal_door", "requires_flag": "facility_unlocked",
              "label": "Core chamber door", "locked_text": "CORE CHAMBER - SECURITY LOCKDOWN. Override at a security terminal."},
        "4": {"type": "terminal", "sprite": ("prop", "terminal"), "label": "Research log", "verb": "Read",
              "dialogue": "research_log", "clue": "echo_log"},
        "5": {"type": "flavor", "sprite": "metal_door", "label": "Lift to surface", "verb": "Use",
              "dialogue": "no_turning_back", "solid": True},
        "6": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "Ammunition"},
        "7": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Health pack"},
    },
    "core": "O",
}

DEPOT = {
    "name": "depot",
    "title": "Halvorsen Facility - Service Depot",
    "floor": "m",
    "darkness": 85,
    "grid": [
        "MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM",
        "MmmmmmmmMmmmmmmmmmmmMmmmm3mmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmlmmmrmMmmmmmmmmmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmmmmmmmmmMmmlmmmrM",
        "MmmmmmmmMmmlmmmmrmmmMmmmmmmlmmmmmmmEmmmmmmmmmrmmmmmmmMmmmlmmmmrmmMmmmmmmmM",
        "MmmmGmmmMmmmmmmmmmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmmmmmmmmmMmmmmGmmM",
        "MmmmmmmmMmmmmmEmmmmmMmmmmmmmmmmrmmmmmmmmmmlmmmmmmmrmmMmmmmmmEmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmlmmmrmMmmmmmmmmmmmMMMMMMMMMMMMMMMMMMMMMMMM2MMMMMMMMMmmmmmmmmmmmMmmlmmmrM",
        "MmmmmmmmMmmlmmmmrmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmlmmmmmMmmmlmmmmrmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmmmmmrmmmmmmmlmmmmmmmmmmEmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmlmmmrmMmmmmmmmmmmmMmmmmlmmmmmmmmmEmmmmmmmmmmmrmmmmmMmmmmmmmmmmmMmmlmmmrM",
        "MmmmmmmmMmmlmmmmrmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmlmmmmrmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmlmmmmmmmmmmmmmmmmrmmmmmmmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMMMMMmmmMMMMMMMMMMMMMMMMMMMMMMMMMMmmmmmmmmmmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmlmmmrmMmmmmmmmmmmmMmmmmlmmmmmEmmmmmmmmrmmmmmmmlmmmmMmmmmmmmmmmmMmmlmmmrM",
        "MmmmmmmmMmmlmmmmrmmmMmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmMmmmlmmmmrmmMmmmmmmmM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmm4mmmmmmmlmmmmmmmrmmmmmmmmmMmmmmmmmmmmmMmmmmmmmM",
        "MmmmGmmmmmmmmmEmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmEmmmmmmmmmGmmM",
        "MmmmmmmmmmmmmmmmmmmmmmmmmmrmmmmmmmmmmrmmmmmmmmEmmmmmmmmmmmmmmm1mmmmmmmmmmM",
        "MmlmvmrmmmmmqmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmummmmmmlmvmrM",
        "MmmmmmmmMmmmmmmmmmmmMmmmmmmmmmmmmmmmmmmmlmmmmmmmmPmmmMmmmmmmmmmmmMmmmmmmmM",
        "MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM",
    ],
    "objects": {
        "v": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Patrol first aid"},
        "q": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "West wing first aid"},
        "u": {"type": "pickup", "sprite": ("item", "ammo"), "item": "ammo", "label": "East wing ammunition"},

        "1": {"type": "terminal", "sprite": ("prop", "terminal"), "label": "Loading bay controls",
              "verb": "Use", "dialogue": "depot_controls", "sets_flag": "depot_gate_open"},
        "2": {"type": "gate", "sprite": "metal_door", "requires_flag": "depot_gate_open",
              "label": "Loading bay shutter", "locked_text": "Shutter locked. Use the loading bay controls."},
        "3": {"type": "door", "sprite": "metal_door", "label": "Lift to Sublevel 3",
              "target": "facility", "spawn": "start"},
        "4": {"type": "pickup", "sprite": ("item", "medkit"), "item": "medkit", "label": "Health pack"},
    },
}

AREAS = {"town": TOWN, "police": POLICE, "hospital": HOSPITAL,
         "depot": DEPOT, "facility": FACILITY}

# Where the player appears when entering an area through a named entry point.
# Values are tile (column, row); the player stands at the bottom-centre of it.
SPAWNS = {
    ("town", "start"): None,            # uses the P marker
    ("town", "police_out"): (27, 7),
    ("town", "hospital_out"): (51, 7),
    ("town", "car"): (39, 21),
    ("police", "door_in"): None,
    ("hospital", "door_in"): None,
    ("depot", "start"): None,
    ("facility", "start"): None,
}

PROPS = {
    "T": ("tree", True), "b": ("bin", True), "L": ("lamp", False), "W": ("wreck", True),
    "k": ("cabinet", True), "K": ("locker", True), "D": ("desk", True), "V": ("board", True),
    "Z": ("bed", True), "z": ("wheelchair", True), "c": ("cart", True), "r": ("rack", True),
    "p": ("pipes", True), "n": ("bench", False), "l": ("ceiling_light", False),
}
