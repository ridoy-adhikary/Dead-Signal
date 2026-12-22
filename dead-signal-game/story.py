"""Story content: dialogue scripts, clues, chapters, objectives and flags.

Story progress is stored as named flags (never fragile numbers), e.g.
found_newspaper, obtained_pistol, puzzle_solved, facility_unlocked.
"""

# Speakers -> portrait key used by the UI.
PORTRAITS = {"EMILY (RADIO)": "emily_glitch", "DANIEL": "daniel", "RADIO": "radio",
             "EMILY": "emily", "TERMINAL": None, "": None}

DIALOGUES = {
    "intro": [
        ("RADIO", "...kssshhh... Danny? Danny, if you can hear this..."),
        ("EMILY (RADIO)", "Don't come to Black Hollow. Please. Whatever you hear, don't come."),
        ("DANIEL", "Emily...? Three years. Three years of nothing, and now this."),
        ("EMILY (RADIO)", "They're still listening. The town isn't empty, Danny. It never was."),
        ("DANIEL", "Not a chance I'm staying away. Hold on, Em. I'm coming."),
    ],
    "arrival": [
        ("DANIEL", "Black Hollow. No lights, no people... and that static won't stop."),
        ("DANIEL", "The signal was strongest near Main Street. There's an emergency radio up there."),
    ],
    "town_radio": [
        ("RADIO", "...kssshh... 47.3 megahertz... kssshh..."),
        ("EMILY (RADIO)", "Danny. You came anyway. Of course you did."),
        ("EMILY (RADIO)", "The police kept records. On the town. On me. Find them before the Hollowed find you."),
        ("DANIEL", "Emily! Where are you? Emily!"),
        ("RADIO", "...kssshhhhhhh..."),
    ],
    "police_radio": [
        ("RADIO", "...all units... Memorial Hospital... basement lockdown... do NOT engage..."),
        ("DANIEL", "That recording has to be fifteen years old. Why is it still playing?"),
    ],
    "breaker_panel": [
        ("", "EMERGENCY POWER - MANUAL RESTART."),
        ("", "Pull the four breakers in the correct order. A wrong order resets the panel."),
        ("DANIEL", "Someone must have written the order down. Hospitals always do."),
    ],
    "security_terminal": [
        ("TERMINAL", "HALVORSEN SECURITY // LOCKDOWN ACTIVE SINCE 3 YEARS, 41 DAYS."),
        ("TERMINAL", "Access card accepted: E. - RESEARCH ASSISTANT."),
        ("TERMINAL", "CORE CHAMBER DOOR: UNLOCKED."),
        ("DANIEL", "Her card still works. She was really here."),
    ],
    "research_log": [
        ("TERMINAL", "PROJECT ECHO - LOG 212."),
        ("TERMINAL", "The Core stores a mind as a signal. The body is no longer required."),
        ("TERMINAL", "Fifteen years ago, the whole town was the first trial. Every resident. Every voice."),
        ("TERMINAL", "Side effect: stored subjects broadcast without end. Empty bodies keep walking."),
        ("DANIEL", "The Hollowed... they're the people of Black Hollow."),
    ],
    "no_turning_back": [
        ("DANIEL", "The lift is dead. The only way out is through the Core."),
    ],
    "core_terminal": [
        ("TERMINAL", "ECHO CORE - ONLINE. STORED SIGNALS: 213."),
        ("EMILY", "Danny. You found me."),
        ("DANIEL", "Emily? Where are you? I can't see you."),
        ("EMILY", "I'm in here. I tried to shut it down from the inside, and it kept me."),
        ("EMILY", "Every voice on the radio is someone it took. If you shut it down, we all go quiet."),
        ("EMILY", "All of us. Me too. It's the only way the town can rest."),
        ("DANIEL", "...I came all this way."),
        ("EMILY", "I know. Thank you for coming, Danny. Now let us go."),
    ],
    "car_locked": [
        ("DANIEL", "Not leaving without her. Not this time."),
    ],
    "car_ready": [
        ("DANIEL", "The card says Halvorsen Facility, access road off the old highway."),
        ("DANIEL", "Fuel's low. I'll grab whatever's on the road. Let's go."),
    ],
    "depot_controls": [
        ("DANIEL", "Shutter open. The freight lift should take me down to the labs."),
    ],
    "facility_arrival": [
        ("DANIEL", "The facility gate. They told everyone this place was closed."),
        ("DANIEL", "That hum... it's the same sound as the radio static."),
    ],
}

CLUES = {
    "newspaper": {
        "title": "Black Hollow Gazette (15 years ago)",
        "flag": "found_newspaper",
        "lines": [
            ("", "BLACK HOLLOW GAZETTE - 'BLACKOUT DISASTER'"),
            ("", "212 residents missing after a power surge at the Halvorsen Research Facility. Officials blame a gas leak."),
            ("", "The facility has been sealed. 'There is no further danger,' says the company."),
            ("DANIEL", "Halvorsen... Emily took a research job with them. Three years ago. Right before she vanished."),
        ],
    },
    "police_report": {
        "title": "Missing persons file #2231",
        "flag": "found_police_report",
        "lines": [
            ("", "MISSING PERSON: EMILY (age 22). Last seen entering Memorial Hospital, Black Hollow."),
            ("", "Handwritten in the margin: 'Hospital basement holds Halvorsen access cards. Facility is NOT closed.'"),
            ("DANIEL", "The hospital. The front door is locked... there has to be a key here."),
        ],
    },
    "breaker_note": {
        "title": "Emily's note: breaker order",
        "flag": "found_breaker_note",
        "lines": [
            ("", "A note in Emily's handwriting:"),
            ("", "'Emergency breakers: 3 - 1 - 4 - 2. Don't forget again, Em.'"),
            ("DANIEL", "Three, one, four, two. The breaker room is across the corridor."),
        ],
    },
    "emily_tape": {
        "title": "Emily's tape recording",
        "flag": "found_tape",
        "lines": [
            ("EMILY", "Day 41. They say Project ECHO only copies memories. It doesn't. It takes them."),
            ("EMILY", "The people we 'copy' stop waking up. Then they start walking."),
            ("EMILY", "The town was the first test, Danny. Fifteen years ago. I'm going to shut it down from inside."),
            ("DANIEL", "This access card is hers. The facility... the old highway leads there."),
        ],
    },
    "echo_log": {
        "title": "Project ECHO research log",
        "flag": "found_echo_log",
        "lines": [],
    },
}

CHAPTERS = [
    ("arrival", "Chapter 1", "Arrival"),
    ("town", "Chapter 2", "Silent Town"),
    ("police", "Chapter 3", "Police Station"),
    ("hospital", "Chapter 4", "Memorial Hospital"),
    ("highway", "Chapter 5", "The Highway"),
    ("depot", "Chapter 6", "Service Depot"),
    ("facility", "Chapter 7", "Underground Facility"),
]

ENDINGS = {
    "shutdown": {
        "title": "ENDING: SILENCE",
        "lines": [
            "Daniel pulls the master switch. The Echo Core dims, ring by ring.",
            "Across Black Hollow, every radio falls silent at once.",
            "In the dark, one last whisper: 'Thank you, Danny.'",
            "At dawn, the Hollowed are gone. So is the signal.",
            "Daniel drives home with the radio off. He doesn't turn it on again.",
        ],
    },
    "listen": {
        "title": "ENDING: THE SIGNAL",
        "lines": [
            "Daniel's hand stops above the switch.",
            "He sits down beside the Core and listens to his sister's voice.",
            "By morning, the Core reports a new count: 214 stored signals.",
            "Somewhere far away, a radio crackles to life:",
            "'...Emily? ...I found you.'",
        ],
    },
}


class Story:
    """Holds flags, inventory-like story items, clues and the current objective."""

    def __init__(self):
        self.flags = set()
        self.clues = []          # clue ids in the order they were found
        self.chapter = "arrival"

    def set(self, flag):
        self.flags.add(flag)

    def has(self, flag):
        return flag in self.flags

    def add_clue(self, clue_id):
        """Record a clue once. Returns True when it is new."""
        if clue_id in self.clues:
            return False
        self.clues.append(clue_id)
        flag = CLUES.get(clue_id, {}).get("flag")
        if flag:
            self.flags.add(flag)
        return True

    def objective(self, inventory):
        f = self.flags
        if "ending" in f:
            return "..."
        if "in_facility" in f:
            if "facility_unlocked" not in f:
                return "Find a way into the core chamber (security terminal, west lab)."
            return "Reach the Echo Core at the heart of the facility."
        if "entered_depot" in f:
            if "depot_gate_open" in f:
                return "Go through the shutter and take the lift to Sublevel 3."
            return "Find the loading bay controls on the east side of the depot."
        if "keycard" in inventory:
            return "Enter your car with E, then press F to take the highway to the facility."
        if "puzzle_solved" in f:
            return "The basement is open. Search it."
        if "entered_hospital" in f:
            if "found_breaker_note" in f:
                return "Restore emergency power: pull the breakers in the right order."
            return "Restore emergency power to open the basement."
        if "hospital_key" in inventory:
            return "Use the key on Memorial Hospital (north-east of Main Street)."
        if "found_police_report" in f or "obtained_pistol" in f or "entered_police" in f:
            return "Search the police station for the missing persons file and a key."
        if "found_newspaper" in f:
            return "Find the police station (north-west of Main Street)."
        if "sister_message_received" in f:
            return "Find out what happened here. Check the newspaper on the bench."
        return "Find the emergency radio at the east end of Main Street."

    def update_chapter(self):
        """Return the new chapter id when it changes, else None."""
        f = self.flags
        if "in_facility" in f:
            new = "facility"
        elif "entered_depot" in f:
            new = "depot"
        elif "driving" in f:
            new = "highway"
        elif "entered_hospital" in f:
            new = "hospital"
        elif "entered_police" in f:
            new = "police"
        elif "sister_message_received" in f:
            new = "town"
        else:
            new = "arrival"
        if new != self.chapter:
            self.chapter = new
            return new
        return None


def chapter_info(chapter_id):
    for cid, number, name in CHAPTERS:
        if cid == chapter_id:
            return number, name
    return "", ""
