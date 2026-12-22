"""The Game coordinator: state machine, input routing, update and draw.

This module only uses plain pygame, so it can be driven by Pygame Zero
(game.py) or by automated tests without opening a window.
"""
import copy
import math
import random

import pygame

import audio
import effects as fx
import maps
import sprites
import story as story_mod
import ui
import voice
import world
from bullet import Bullet
from enemy import Enemy, Gunner
from player import Player
from settings import (WIDTH, HEIGHT, MENU, CONTROLS, RULES, INTRO, EXPLORATION, DIALOGUE, DRIVING, PAUSED,
                      GAME_OVER, CHOICE, ENDING, JOURNAL, INTERACT_RANGE, AMMO_PICKUP, ROAD_LEFT,
                      ROAD_RIGHT, ROAD_LENGTH, BG, AMBER, GREY, CYAN, WHITE, START_RESERVE, TILE,
                      AMBIENT_LOOPS, START_WITH_PISTOL, UNLIMITED_AMMO)
from story import Story
from vehicle import Vehicle, TownCar

PUZZLE_SOLUTION = [3, 1, 4, 2]
FADE_TIME = 0.35
TEXT_SPEED = 55        # characters per second in dialogue

# key codes (pygame constants; Pygame Zero's keys enum uses the same values)
K = pygame


class Run:
    """Everything that belongs to one playthrough. Deep-copied for checkpoints."""

    def __init__(self):
        self.story = Story()
        self.areas = {name: world.Area(data) for name, data in maps.AREAS.items()}
        self.area_name = "town"
        sx, sy = self.areas["town"].spawn
        self.player = Player(sx, sy)
        self.player.unlimited_ammo = UNLIMITED_AMMO
        if START_WITH_PISTOL:
            self.player.give_pistol()
        self.enemies = {}
        seed = 1
        for name, area in self.areas.items():
            self.enemies[name] = []
            for kind, x, y in area.enemy_spawns:
                self.enemies[name].append(Gunner(x, y, seed) if kind == "gunner" else Enemy(kind, x, y, seed))
                seed += 1
        self.bullets = []
        self.vehicle = None
        self.town_car = TownCar(self.areas["town"].find("3"))
        self.switch_seq = []
        self.switch_reset = 0.0

    @property
    def area(self):
        return self.areas[self.area_name]


class Game:
    def __init__(self):
        self.state = MENU
        self.run = None
        self.checkpoint = None
        self.effects = fx.Effects()
        self.lighting = fx.Lighting()
        self.rnd = random.Random(1)
        self.t = 0.0
        self.mouse = (WIDTH // 2, HEIGHT // 2)
        self.menu_sel = 0
        self.buttons = []
        self.controls_return = MENU
        self.rules_return = MENU
        self.dialogue = []
        self.dialogue_index = 0
        self.dialogue_chars = 0.0
        self.dialogue_then = None
        self.dialogue_return = EXPLORATION
        self.toasts = []
        self.fade = 0.0              # 0 = clear, 1 = black
        self.fade_dir = 0
        self.fade_action = None
        self.banner = None           # (number, name, time_left)
        self.ending = None
        self.ending_t = 0.0
        self.game_over_reason = ""
        self.want_quit = False
        self.intro_y = 0.0
        self.pending_banner = None
        self.last_objective = None
        self._set_menu()

    # =====================================================================
    # Menus
    # =====================================================================
    def _set_menu(self):
        self.state = MENU
        self.menu_sel = 0
        self.buttons = ui.menu_buttons([("Start Game", "start"), ("Controls", "controls"),
                                        ("Rules", "rules"), ("Quit", "quit")], 250)
        audio.stop_all()
        audio.loop("music")
        voice.stop()

    def _set_pause(self):
        self.state = PAUSED
        self.menu_sel = 0
        self.buttons = ui.menu_buttons([("Resume", "resume"), ("Journal", "journal"), ("Controls", "controls"),
                                        ("Restart from checkpoint", "retry"), ("Restart game", "restart"),
                                        ("Main menu", "menu"), ("Quit", "quit")], 190, 340, 40, 8)

    def _set_game_over(self, reason):
        self.state = GAME_OVER
        self.game_over_reason = reason
        self.menu_sel = 0
        self.buttons = ui.menu_buttons([("Retry from checkpoint", "retry"), ("Restart game", "restart"),
                                        ("Main menu", "menu")], 290)
        voice.stop()
        audio.engine()
        audio.play("hurt")

    def _set_choice(self):
        self.state = CHOICE
        self.menu_sel = 0
        self.buttons = ui.menu_buttons([("Shut down the Echo Core", "end_shutdown"),
                                        ("Stay and keep listening", "end_listen")], 280, 420)

    def _do_button(self, action):
        if action == "start" or action == "restart":
            self.new_game()
        elif action == "controls":
            self.controls_return = self.state
            self.state = CONTROLS
        elif action == "rules":
            self.rules_return = self.state
            self.state = RULES
        elif action == "quit":
            self.want_quit = True
        elif action == "resume":
            self.state = DRIVING if self.run.vehicle else EXPLORATION
        elif action == "journal":
            self.state = JOURNAL
        elif action == "retry":
            self.load_checkpoint()
        elif action == "menu":
            self.run = None
            self._set_menu()
        elif action == "end_shutdown":
            self._start_ending("shutdown")
        elif action == "end_listen":
            self._start_ending("listen")

    # =====================================================================
    # Game flow
    # =====================================================================
    def new_game(self):
        self.run = Run()
        self.run.player.reserve = 0
        self.toasts = []
        self.effects = fx.Effects()
        self.banner = None
        self.checkpoint = None
        self.intro_y = 0.0
        self.last_objective = None
        self.state = INTRO
        audio.stop_all()
        audio.loop("music")
        audio.play("static")
        if AMBIENT_LOOPS:
            audio.engine(0)
        self.start_dialogue(story_mod.DIALOGUES["intro"], then="intro_done", return_state=INTRO)

    def save_checkpoint(self):
        self.checkpoint = copy.deepcopy(self.run)

    def load_checkpoint(self):
        if self.checkpoint is None:
            self.new_game()
            return
        self.run = copy.deepcopy(self.checkpoint)
        p = self.run.player
        p.health = max(p.health, 60)
        p.hurt_timer = 1.0
        self.run.bullets = []
        self.toasts = []
        self.effects = fx.Effects()
        self.last_objective = None
        voice.stop()
        audio.stop_all()
        audio.loop("music")
        if self.run.vehicle:
            self.state = DRIVING
            if AMBIENT_LOOPS:
                audio.engine(0)
        else:
            self.state = EXPLORATION
            self._area_audio()
        self.toast("Checkpoint loaded.")

    def _area_audio(self):
        audio.stop("ambience")
        audio.stop("hum")
        audio.engine()
        if AMBIENT_LOOPS:
            audio.loop("hum" if self.run.area_name == "facility" else "ambience")

    def go_to(self, area_name, entry):
        self.fade_dir = 1
        self.fade_action = ("area", area_name, entry)

    def _enter_area(self, area_name, entry):
        run = self.run
        run.area_name = area_name
        x, y = run.area.spawn_for(entry)
        run.player.x, run.player.y = x, y
        run.bullets = []
        run.story.set("entered_" + area_name)
        if area_name == "facility":
            run.story.set("in_facility")
        self.toast(run.area.title)
        voice.speak(run.area.title)
        self._area_audio()
        self.save_checkpoint()

    def start_dialogue(self, lines, then=None, return_state=None):
        self.dialogue = list(lines)
        self.dialogue_index = 0
        self.dialogue_chars = 0.0
        self.dialogue_then = then
        self.dialogue_return = return_state or (self.state if self.state not in (DIALOGUE,) else EXPLORATION)
        if self.state != INTRO:
            self.state = DIALOGUE
        if any("RADIO" in spk for spk, _ in self.dialogue):
            self.effects.static = 1.2
        if self.dialogue:
            voice.speak(self.dialogue[0][1], speaker=self.dialogue[0][0])

    def _advance_dialogue(self):
        if not self.dialogue:
            return
        line = self.dialogue[self.dialogue_index][1]
        if self.dialogue_chars < len(line):
            self.dialogue_chars = len(line)
            return
        self.dialogue_index += 1
        self.dialogue_chars = 0.0
        if self.dialogue_index < len(self.dialogue) and "RADIO" in self.dialogue[self.dialogue_index][0]:
            self.effects.static = 1.0
            audio.play("static")
        if self.dialogue_index < len(self.dialogue):
            voice.speak(self.dialogue[self.dialogue_index][1],
                        speaker=self.dialogue[self.dialogue_index][0])
        if self.dialogue_index >= len(self.dialogue):
            then = self.dialogue_then
            self.dialogue = []
            self.dialogue_then = None
            if self.state == DIALOGUE:
                self.state = self.dialogue_return
            self._after_dialogue(then)

    def _after_dialogue(self, then):
        if then == "intro_done":
            self.fade_dir = 1
            self.fade_action = ("intro_done",)
        elif then == "start_driving":
            self._start_driving()
        elif then == "core_choice":
            self._set_choice()
        elif then == "pistol_tip":
            pass

    def toast(self, msg, ttl=3.0):
        self.toasts.append([msg, ttl])
        self.toasts = self.toasts[-4:]

    def _start_driving(self):
        run = self.run
        run.town_car.occupied = False
        run.town_car.speed = 0.0
        run.story.set("driving")
        run.vehicle = Vehicle()
        run.bullets = []
        self.state = DRIVING
        audio.stop("ambience")
        if AMBIENT_LOOPS:
            audio.engine(0)
        self.save_checkpoint()
        self._check_chapter()
        voice.speak("Driving. W accelerates, S brakes, A and D steer. Reach the Halvorsen Facility.")

    def _finish_driving(self):
        run = self.run
        run.vehicle = None
        self.state = EXPLORATION
        self._enter_area("depot", "start")
        self._check_chapter()
        self.start_dialogue(story_mod.DIALOGUES["facility_arrival"])

    def _start_ending(self, which):
        self.run.story.set("ending")
        self.ending = story_mod.ENDINGS[which]
        self.ending_t = 0.0
        self.state = ENDING
        voice.stop()
        audio.stop_all()
        audio.play("ending")

    def _check_chapter(self):
        new = self.run.story.update_chapter()
        if new:
            number, name = story_mod.chapter_info(new)
            self.banner = [number, name, 3.2]
            obj = self.run.story.objective(self.run.player.inventory)
            self.last_objective = obj
            voice.speak(f"{number}. {name}. Objective: {obj}")

    # =====================================================================
    # Input
    # =====================================================================
    def key_down(self, key):
        if key == K.K_m:
            muted = audio.toggle_mute()
            if muted:
                voice.stop()
            self.toast("Sound muted" if muted else "Sound on", 1.5)
            if not muted:
                voice.speak("Sound on")
            return
        if key == K.K_v:
            on = voice.toggle()
            self.toast("Spoken narration on" if on else "Spoken narration off", 1.5)
            if on:
                voice.speak("Narration on")
            return
        s = self.state
        if s in (MENU, PAUSED, GAME_OVER, CHOICE):
            if key in (K.K_UP, K.K_w):
                self.menu_sel = (self.menu_sel - 1) % len(self.buttons)
                audio.play("switch")
            elif key in (K.K_DOWN, K.K_s):
                self.menu_sel = (self.menu_sel + 1) % len(self.buttons)
                audio.play("switch")
            elif key in (K.K_RETURN, K.K_KP_ENTER, K.K_SPACE):
                self._do_button(self.buttons[self.menu_sel].action)
            elif key == K.K_ESCAPE and s == PAUSED:
                self._do_button("resume")
            return
        if s == CONTROLS:
            if key in (K.K_ESCAPE, K.K_RETURN, K.K_SPACE, K.K_BACKSPACE):
                self._back_from_controls()
            return
        if s == RULES:
            if key in (K.K_ESCAPE, K.K_RETURN, K.K_SPACE, K.K_BACKSPACE):
                self._back_from_rules()
            return
        if s == JOURNAL:
            if key in (K.K_j, K.K_ESCAPE, K.K_RETURN):
                self.state = EXPLORATION if self.run.vehicle is None else DRIVING
            return
        if s == ENDING:
            if key in (K.K_RETURN, K.K_SPACE, K.K_ESCAPE) and self.ending_t > len(self.ending["lines"]) * 2.2 + 1:
                self.run = None
                self._set_menu()
            elif key in (K.K_RETURN, K.K_SPACE):
                self.ending_t = len(self.ending["lines"]) * 2.2 + 1.01
            return
        if s in (DIALOGUE, INTRO):
            if key in (K.K_SPACE, K.K_RETURN, K.K_e, K.K_KP_ENTER):
                self._advance_dialogue()
            elif key == K.K_ESCAPE and s == INTRO:
                # skip the intro
                voice.stop()
                self.dialogue = []
                self._after_dialogue("intro_done")
            return
        if self.fade_dir:
            return
        if s == EXPLORATION:
            if key == K.K_ESCAPE:
                self._set_pause()
            elif key == K.K_e:
                self.interact()
            elif key == K.K_f and self.run.town_car.occupied:
                if "keycard" in self.run.player.inventory:
                    self.start_dialogue(story_mod.DIALOGUES["car_ready"], then="start_driving")
                else:
                    self.toast("Find the facility access card before taking the highway.")
            elif key == K.K_r:
                if self.run.player.start_reload():
                    audio.play("reload")
            elif key == K.K_j:
                self.state = JOURNAL
        elif s == DRIVING:
            if key == K.K_ESCAPE:
                self._set_pause()

    def _back_from_controls(self):
        if self.controls_return == PAUSED:
            self._set_pause()
        else:
            self._set_menu()

    def _back_from_rules(self):
        if self.rules_return == PAUSED:
            self._set_pause()
        else:
            self._set_menu()

    def mouse_move(self, pos):
        self.mouse = pos
        if self.state in (MENU, PAUSED, GAME_OVER, CHOICE):
            for i, b in enumerate(self.buttons):
                if b.rect.collidepoint(pos):
                    self.menu_sel = i

    def mouse_down(self, pos, button):
        self.mouse = pos
        s = self.state
        if s in (MENU, PAUSED, GAME_OVER, CHOICE):
            for i, b in enumerate(self.buttons):
                if b.rect.collidepoint(pos):
                    self.menu_sel = i
                    self._do_button(b.action)
                    return
            return
        if s == CONTROLS:
            self._back_from_controls()
            return
        if s == RULES:
            self._back_from_rules()
            return
        if s in (DIALOGUE, INTRO):
            self._advance_dialogue()
            return
        if s == EXPLORATION and button == 1 and not self.fade_dir:
            self.shoot()

    # =====================================================================
    # Gameplay actions
    # =====================================================================
    def camera(self):
        area = self.run.area
        p = self.run.player
        if area.width <= WIDTH:
            cx = -(WIDTH - area.width) / 2
        else:
            cx = max(0, min(area.width - WIDTH, p.x - WIDTH / 2))
        if area.height <= HEIGHT:
            cy = -(HEIGHT - area.height) / 2
        else:
            cy = max(0, min(area.height - HEIGHT, p.y - 16 - HEIGHT / 2))
        return cx, cy

    def mouse_world(self):
        cx, cy = self.camera()
        return self.mouse[0] + cx, self.mouse[1] + cy

    def shoot(self):
        p = self.run.player
        if self.run.town_car.occupied:
            return False
        if not p.has_pistol:
            self.toast("You have no weapon. Find one, or avoid them.", 2)
            return False
        if p.reloading:
            return False
        if p.ammo <= 0:
            audio.play("empty")
            if p.reserve > 0:
                self.toast("Empty! Press R to reload.", 1.5)
            else:
                self.toast("Out of ammunition.", 1.5)
            return False
        mx, my = self.mouse_world()
        p.face_towards(mx, my)
        if not p.fire():
            return False
        cx, cy = p.center
        dx, dy = p.aim
        self.run.bullets.append(Bullet(cx + dx * 14, cy + dy * 14, dx, dy))
        self.effects.burst(cx + dx * 18, cy + dy * 18, (255, 220, 140), 5, 90, 0.12, 3)
        self.effects.shake(2, 0.08)
        audio.play("shot")
        return True

    def nearest_interactable(self):
        p = self.run.player
        px, py = p.center
        best, best_d = None, INTERACT_RANGE
        for it in self.run.area.interactables:
            if not it.active():
                continue
            if it.rect is not None:
                nx = max(it.rect.left, min(px, it.rect.right))
                ny = max(it.rect.top, min(py, it.rect.bottom))
                d = math.hypot(px - nx, py - ny) + 8
            else:
                d = math.hypot(px - it.x, py - it.y)
            if d < best_d:
                best, best_d = it, d
        return best

    def interact(self):
        car = self.run.town_car
        if car.occupied:
            position = car.exit_position(self.run.area)
            if position is None:
                self.toast("No room to get out. Move the car to an open space.")
                return None
            self.run.player.x, self.run.player.y = position
            self.run.player.hurt_timer = 1.0
            car.occupied = False
            car.speed = 0.0
            audio.engine()
            return car.item
        it = self.nearest_interactable()
        if it is None:
            return None
        run = self.run
        p = run.player
        st = run.story
        t = it.type
        if t == "pickup":
            item = it.spec["item"]
            if item == "medkit":
                if p.health >= p.max_health:
                    self.toast("Health is already full.")
                    return it
                gained = p.heal()
                self.toast(f"Used a health pack (+{gained} health).")
            elif item == "ammo":
                p.add_ammo(AMMO_PICKUP)
                self.toast(f"Picked up {AMMO_PICKUP} rounds.")
            elif item == "pistol":
                p.give_pistol()
                p.add_ammo(START_RESERVE)
                st.set("obtained_pistol")
                self.toast("Picked up the service pistol.")
                self.start_dialogue([("DANIEL", "A service pistol and two spare magazines. Left-click to fire, R to reload.")])
            elif item == "hospital_key":
                p.inventory.add("hospital_key")
                st.set("hospital_key")
                self.toast("Found: Memorial Hospital key.")
                self.start_dialogue([("", "Evidence tag: 'MEMORIAL HOSPITAL - MAIN ENTRANCE. Seized after the lockdown.'"),
                                     ("DANIEL", "The hospital. That's where Emily was last seen.")])
            elif item == "keycard":
                p.inventory.add("keycard")
                st.set("has_keycard")
                self.toast("Found: Halvorsen Facility access card.")
            it.used = True
            audio.play("pickup")
            self.effects.burst(it.x, it.y, (236, 176, 64), 10, 80, 0.4)
        elif t == "clue":
            new = st.add_clue(it.spec["clue"])
            it.used = True
            if new:
                self.toast("Clue added to journal (J).")
                audio.play("pickup")
            self.start_dialogue(story_mod.CLUES[it.spec["clue"]]["lines"])
        elif t == "radio":
            st.set("sister_message_received")
            audio.play("static")
            it.used = True
            self.start_dialogue(story_mod.DIALOGUES[it.spec["dialogue"]])
        elif t == "flavor":
            self.start_dialogue(story_mod.DIALOGUES[it.spec["dialogue"]])
            if "RADIO" in story_mod.DIALOGUES[it.spec["dialogue"]][0][0]:
                audio.play("static")
        elif t == "terminal":
            if it.spec.get("sets_flag"):
                st.set(it.spec["sets_flag"])
                self._open_gates()
            if it.spec.get("clue"):
                if st.add_clue(it.spec["clue"]):
                    self.toast("Clue added to journal (J).")
            then = "core_choice" if it.spec.get("final") else None
            audio.play("radio_cue")
            self.start_dialogue(story_mod.DIALOGUES[it.spec["dialogue"]], then=then)
        elif t == "door":
            need = it.spec.get("requires_item")
            if need and need not in p.inventory:
                self.toast(it.spec.get("locked_text", "Locked."))
                audio.play("locked")
                return it
            audio.play("door")
            if need and not st.has("unlocked_" + it.spec["target"]):
                st.set("unlocked_" + it.spec["target"])
                self.toast("Unlocked.")
            self.go_to(it.spec["target"], it.spec["spawn"])
        elif t == "gate":
            flag = it.spec.get("requires_flag")
            if flag and not st.has(flag):
                self.toast(it.spec.get("locked_text", "Locked."))
                audio.play("locked")
            else:
                it.open = True
                audio.play("door")
        elif t == "switch":
            self._press_switch(it)
        elif t == "car":
            car.occupied = True
            car.speed = 0.0
            p.x, p.y = car.x, car.y + 16
            run.bullets = []
            self.toast("W/S: forward/reverse   A/D: steer   E: get out   F: highway", 6)
            if AMBIENT_LOOPS:
                audio.engine(0)
        return it

    def _press_switch(self, it):
        run = self.run
        st = run.story
        if st.has("puzzle_solved"):
            self.toast("Emergency power is already restored.")
            return
        if it.on or run.switch_reset > 0:
            return
        it.on = True
        audio.play("switch")
        run.switch_seq.append(it.spec["n"])
        n = len(run.switch_seq)
        if run.switch_seq != PUZZLE_SOLUTION[:n]:
            audio.play("wrong")
            self.toast("The breakers clunk and reset. Wrong order.")
            run.switch_reset = 0.6
            self.effects.shake(3, 0.15)
        elif n == len(PUZZLE_SOLUTION):
            st.set("puzzle_solved")
            st.set("hospital_power_restored")
            run.area.powered = True
            self._open_gates()
            audio.play("solved")
            self.effects.shake(5, 0.3)
            self.toast("Power restored! Somewhere, a heavy lock disengages.")

    def _open_gates(self):
        st = self.run.story
        for area in self.run.areas.values():
            for it in area.interactables:
                if it.type == "gate" and st.has(it.spec.get("requires_flag", "")) and not it.open:
                    it.open = True

    # =====================================================================
    # Update
    # =====================================================================
    def update(self, dt, held, mouse=None):
        """held: indexable by pygame key constants (pygame.key.get_pressed())."""
        dt = min(dt, 1 / 20)
        self.t += dt
        if mouse is not None:
            self.mouse = mouse
        for tst in self.toasts:
            tst[1] -= dt
        self.toasts = [x for x in self.toasts if x[1] > 0]
        if self.banner:
            self.banner[2] -= dt
            if self.banner[2] <= 0:
                self.banner = None
        self._update_fade(dt)

        s = self.state
        raining = self.run is not None and s in (EXPLORATION, DIALOGUE) and self.run.area.rain
        self.effects.update(dt, raining)

        if s in (DIALOGUE, INTRO) and self.dialogue:
            self.dialogue_chars = min(len(self.dialogue[self.dialogue_index][1]),
                                      self.dialogue_chars + TEXT_SPEED * dt)
        if s == INTRO:
            self.intro_y -= 260 * dt
        elif s == EXPLORATION:
            self._update_exploration(dt, held)
        elif s == DRIVING:
            self._update_driving(dt, held)
        elif s == ENDING:
            self.ending_t += dt

        if self.state == EXPLORATION and self.run.town_car.occupied:
            audio.engine(self.run.town_car.speed / 260)
        elif self.state == DRIVING and not self.run.vehicle.finished and not self.run.vehicle.failed:
            audio.engine(self.run.vehicle.speed / self.run.vehicle.max_speed)
        else:
            audio.engine()

    def _update_fade(self, dt):
        if self.fade_dir == 1:
            self.fade = min(1.0, self.fade + dt / FADE_TIME)
            if self.fade >= 1.0:
                action = self.fade_action
                self.fade_action = None
                self.fade_dir = -1
                if action and action[0] == "area":
                    self._enter_area(action[1], action[2])
                elif action and action[0] == "finish_drive":
                    self._finish_driving()
                elif action and action[0] == "intro_done":
                    self.state = EXPLORATION
                    audio.engine()
                    self._area_audio()
                    self.save_checkpoint()
                    self.banner = ["Chapter 1", "Arrival", 3.2]
                    self.start_dialogue(story_mod.DIALOGUES["arrival"])
        elif self.fade_dir == -1:
            self.fade = max(0.0, self.fade - dt / FADE_TIME)
            if self.fade <= 0:
                self.fade_dir = 0

    def _update_exploration(self, dt, held):
        run = self.run
        p = run.player
        area = run.area
        if self.fade_dir:
            return
        mx = (1 if (held[K.K_d] or held[K.K_RIGHT]) else 0) - (1 if (held[K.K_a] or held[K.K_LEFT]) else 0)
        my = (1 if (held[K.K_s] or held[K.K_DOWN]) else 0) - (1 if (held[K.K_w] or held[K.K_UP]) else 0)
        car = run.town_car
        if car.occupied:
            car.update(dt, -my, mx, area)
            p.x, p.y = car.x, car.y + 16
            p.hurt_timer = 1.0
            p.aim = (-math.sin(math.radians(car.angle)), -math.cos(math.radians(car.angle)))
        else:
            if p.update(dt, mx, my, area.blockers):
                audio.play("step")
            wx, wy = self.mouse_world()
            p.face_towards(wx, wy)

        if run.switch_reset > 0:
            run.switch_reset -= dt
            if run.switch_reset <= 0:
                run.switch_seq = []
                for it in area.interactables:
                    if it.type == "switch":
                        it.on = False

        # enemies
        enemies = run.enemies[area.name]
        for e in enemies:
            ev = e.update(dt, p, area.blockers)
            if ev == "shoot":
                ex, ey = e.center
                dx, dy = e.aim
                run.bullets.append(Bullet(ex, ey, dx, dy, hostile=True))
                self.effects.burst(ex + dx * 18, ey + dy * 18, (255, 150, 60), 5, 70, 0.15)
                audio.play("shot")
            elif ev == "attack":
                audio.play("hurt")
                self.effects.shake(7, 0.25)
                self.effects.hurt_flash = 0.3
                self.effects.burst(p.x, p.y - 20, (170, 20, 20), 8, 100, 0.4)
            elif ev == "alert":
                audio.play("growl")
        run.enemies[area.name] = [e for e in enemies if not e.removable]

        # bullets
        for b in run.bullets:
            b.update(dt)
            for (x, y) in b.segment_points():
                if area.point_solid(x, y) or any(
                        prop["rect"] is not None and prop["rect"].collidepoint(x, y)
                        for prop in area.props):
                    b.alive = False
                    self.effects.burst(x, y, (200, 190, 150), 4, 60, 0.2)
                    break
                if b.hostile:
                    if run.town_car.item.rect.collidepoint(x, y) and area.name == "town":
                        b.alive = False
                        break
                    px, py = p.center
                    if not run.town_car.occupied and math.hypot(px - x, py - y) <= 14:
                        b.alive = False
                        if p.take_damage(b.damage):
                            audio.play("hurt")
                            self.effects.hurt_flash = 0.3
                            self.effects.shake(4, 0.15)
                        break
                    continue
                hit = None
                for e in run.enemies[area.name]:
                    if e.alive:
                        ex, ey = e.center
                        if math.hypot(ex - x, ey - y) <= e.radius + 4:
                            hit = e
                            break
                if hit:
                    b.alive = False
                    killed = hit.take_damage(b.damage, p.x, p.y, area.blockers)
                    self.effects.burst(x, y, (120, 20, 20), 10, 140, 0.35)
                    audio.play("enemy_die" if killed else "hit")
                    if killed:
                        run.story.set("killed_enemy")
                    break
        run.bullets = [b for b in run.bullets if b.alive]

        if p.dead:
            self._set_game_over("You died in the dark.")
            return
        self._check_chapter()
        obj = run.story.objective(p.inventory)
        if obj != self.last_objective:
            self.last_objective = obj
            if obj and obj != "...":
                voice.speak("Objective. " + obj)

    def _update_driving(self, dt, held):
        car = self.run.vehicle
        accel = held[K.K_w] or held[K.K_UP]
        brake = held[K.K_s] or held[K.K_DOWN]
        steer = (1 if (held[K.K_d] or held[K.K_RIGHT]) else 0) - (1 if (held[K.K_a] or held[K.K_LEFT]) else 0)
        for ev in car.update(dt, accel, brake, steer):
            if ev == "fuel":
                audio.play("pickup")
                self.toast("Fuel can (+fuel).", 1.5)
            elif ev in ("crash", "bump", "splat"):
                audio.play("crash" if ev == "crash" else "hit")
                self.effects.shake(8 if ev == "crash" else 4, 0.25)
            elif ev == "finished":
                audio.engine()
                self.fade_dir = 1
                self.fade_action = ("finish_drive",)
        if car.failed:
            self._set_game_over(car.failed)
        if self.fade_action and self.fade_action[0] == "finish_drive" and self.fade >= 0.99:
            pass

    # =====================================================================
    # Draw
    # =====================================================================
    def draw(self, surf):
        s = self.state
        surf.fill(BG)
        if s == MENU or (s in (CONTROLS, RULES) and (
                self.controls_return == MENU if s == CONTROLS else self.rules_return == MENU)):
            self._draw_menu(surf)
            if s == CONTROLS:
                ui.draw_controls(surf)
            elif s == RULES:
                ui.draw_rules(surf)
        elif s == INTRO:
            self._draw_road(surf, None)
            self._draw_dialogue(surf)
            ui.text(surf, "Esc: skip intro", (WIDTH - 12, 12), 18, (90, 96, 104), "topright")
        elif s == ENDING:
            ui.draw_ending(surf, self.ending, self.ending_t)
        else:
            if self.run.vehicle is not None:
                self._draw_road(surf, self.run.vehicle)
                if s in (DRIVING, PAUSED, GAME_OVER, CONTROLS, JOURNAL):
                    ui.draw_driving_hud(surf, self.run.vehicle, "Reach the Halvorsen Facility. Don't run out of fuel.")
            else:
                self._draw_world(surf)
            if s == DIALOGUE:
                self._draw_dialogue(surf)
            elif s == PAUSED:
                ui.draw_pause_title(surf)
                ui.draw_buttons(surf, self.buttons, self.menu_sel)
            elif s == CONTROLS:
                ui.draw_controls(surf)
            elif s == RULES:
                ui.draw_rules(surf)
            elif s == JOURNAL:
                ui.draw_journal(surf, self.run.story)
            elif s == GAME_OVER:
                ui.draw_game_over(surf, self.game_over_reason)
                ui.draw_buttons(surf, self.buttons, self.menu_sel)
            elif s == CHOICE:
                ui.draw_choice(surf, self.buttons, self.menu_sel)
        ui.draw_toasts(surf, self.toasts, self.state in (DIALOGUE, INTRO))
        if self.banner:
            ui.draw_banner(surf, self.banner[0], self.banner[1], min(1.0, self.banner[2]))
        if self.fade > 0:
            f = pygame.Surface((WIDTH, HEIGHT))
            f.fill((0, 0, 0))
            f.set_alpha(int(255 * self.fade))
            surf.blit(f, (0, 0))
        # a finished drive switches area while the screen is black
        if self.fade_action is None and self.fade_dir == -1 and self.state == DRIVING and self.run.vehicle and self.run.vehicle.finished:
            pass

    def _draw_menu(self, surf):
        surf.fill((8, 9, 12))
        # a lone figure on the road under a flickering lamp
        for x in range(0, WIDTH, 32):
            for y in range(380, HEIGHT, 32):
                surf.blit(sprites.tile("road", (x // 32 + y) % 5), (x, y))
        lamp_on = int(self.t * 6) % 17 != 0
        surf.blit(sprites.prop("lamp", 1 if lamp_on else 0), (690, 312))
        surf.blit(sprites.daniel("up", 0), (WIDTH // 2 - 16, 430))
        lights = [(WIDTH // 2, 446, 90, 120, None)]
        if lamp_on:
            lights.append((706, 330, 200, 40, (250, 220, 150)))
        fx.draw_fog(surf, self.t * 20, self.t * 4)
        self.lighting.render(surf, 230, lights, (WIDTH // 2, 446, -math.pi / 2 + math.sin(self.t * 0.7) * 0.4, 300, 0.42))
        ui.draw_title(surf, self.t)
        ui.draw_buttons(surf, self.buttons, self.menu_sel)
        ui.text(surf, "A short horror vertical slice. Mouse + keyboard. M toggles sound.",
                (WIDTH // 2, HEIGHT - 24), 20, (90, 96, 104), "center")

    def _draw_dialogue(self, surf):
        if not self.dialogue:
            return
        spk, line = self.dialogue[self.dialogue_index]
        if self.effects.static > 0:
            fx.draw_static(surf, self.effects.static, self.rnd)
        ui.draw_dialogue(surf, spk, line, int(self.dialogue_chars), self.t)

    # -- exploration rendering --------------------------------------------
    def _draw_world(self, surf):
        run = self.run
        area = run.area
        p = run.player
        cx, cy = self.camera()
        ox, oy = self.effects.offset()
        cx -= ox
        cy -= oy
        surf.blit(world.background(area), (-int(cx), -int(cy)))

        drawables = []
        for prop in area.props:
            drawables.append((prop["y"], "prop", prop))
        for it in area.interactables:
            drawables.append((it.rect.bottom if it.rect is not None else it.y + 10, "it", it))
        for e in run.enemies[area.name]:
            drawables.append((e.y, "enemy", e))
        if not run.town_car.occupied:
            drawables.append((p.y, "player", p))
        drawables.sort(key=lambda d: d[0])
        for _, kind, obj in drawables:
            if kind == "prop":
                self._draw_prop(surf, obj, cx, cy)
            elif kind == "it":
                self._draw_interactable(surf, obj, cx, cy)
            elif kind == "enemy":
                self._draw_enemy(surf, obj, cx, cy)
            else:
                self._draw_player(surf, p, cx, cy)
        for b in run.bullets:
            bx, by = b.x - cx, b.y - cy
            pygame.draw.line(surf, (255, 90, 60) if b.hostile else (255, 230, 160), (bx, by), (bx - b.dx * 10, by - b.dy * 10), 2)
        self.effects.draw_particles(surf, cx, cy)

        # lighting
        lights = []
        for (lx, ly, radius, flick, color) in area.lights:
            inner = 30
            if flick and self.rnd.random() < flick * 0.08:
                continue    # flicker off this frame
            if area.name == "hospital" and not area.powered and color == (210, 230, 240):
                continue    # ceiling lights need power
            lights.append((lx - cx, ly - cy, radius, inner, color))
        pcx, pcy = p.center
        lights.append((pcx - cx, pcy - cy, 70, 110, None))
        for e in run.enemies[area.name]:
            if e.kind == "subject":
                lights.append((e.x - cx, e.y - 30 - cy, 60, 150, (200, 40, 40)))
        cone = (pcx - cx, pcy - cy, p.aim_angle(), 330, 0.5)
        dark = area.darkness()
        fx.draw_fog(surf, cx + self.t * 14, cy + self.t * 3)
        self.lighting.render(surf, dark, lights, cone)
        if area.rain:
            self.effects.draw_rain(surf)

        # markers + prompt stay readable above the darkness
        for it in area.interactables:
            h = it.highlight()
            if h and math.hypot(it.x - pcx, it.y - pcy) < 420:
                top = (it.rect.top if it.rect is not None else it.y - 6)
                ui.draw_marker(surf, it.x - cx, top - cy + 4, h, self.t)
        near = self.nearest_interactable() if self.state == EXPLORATION and not run.town_car.occupied else None
        if near is not None and not self.fade_dir:
            top = near.rect.top if near.rect is not None else near.y - 10
            ui.draw_prompt(surf, near.x - cx, top - cy, near.verb, near.label)

        if run.town_car.occupied:
            ui.text(surf, "W/S Drive   A/D Steer   E Get out   F Highway",
                    (WIDTH // 2, HEIGHT - 90), 22, WHITE, "center")
        ui.draw_health_vignette(surf, p.health / p.max_health, self.effects.hurt_flash)
        if self.state in (EXPLORATION, DIALOGUE, JOURNAL, PAUSED):
            ui.draw_hud(surf, p, run.story, area.title, run.story.objective(p.inventory), len(run.story.clues))
        if self.state == EXPLORATION:
            self._draw_crosshair(surf)

    def _draw_crosshair(self, surf):
        x, y = self.mouse
        col = AMBER if self.run.player.has_pistol else GREY
        pygame.draw.circle(surf, col, (int(x), int(y)), 9, 1)
        pygame.draw.line(surf, col, (x - 14, y), (x - 5, y))
        pygame.draw.line(surf, col, (x + 5, y), (x + 14, y))
        pygame.draw.line(surf, col, (x, y - 14), (x, y - 5))
        pygame.draw.line(surf, col, (x, y + 5), (x, y + 14))

    def _draw_prop(self, surf, prop, cx, cy):
        kind = prop["kind"]
        if kind == "ceiling_light":
            return
        if kind == "echo_core":
            img = sprites.prop("echo_core", int(self.t * 3) % 3)
            surf.blit(img, img.get_rect(center=(prop["x"] - cx, prop["y"] - 40 - 32 - cy)))
            return
        img = sprites.prop(kind, 1)
        surf.blit(img, img.get_rect(midbottom=(prop["x"] - cx, prop["y"] - cy)))

    def _draw_interactable(self, surf, it, cx, cy):
        spec = it.spec
        sx, sy = it.x - cx, it.y - cy
        t = it.type
        if t in ("door",):
            locked = spec.get("requires_item") and spec["requires_item"] not in self.run.player.inventory
            img = sprites.prop("door", 2 if locked else 0)
            surf.blit(img, (it.col * TILE - cx, it.row * TILE - cy))
        elif t == "gate":
            img = sprites.prop("metal_door", 1 if it.open else 2)
            surf.blit(img, (it.col * TILE - cx, it.row * TILE - cy))
        elif spec.get("sprite") == "metal_door":
            surf.blit(sprites.prop("metal_door", 0), (it.col * TILE - cx, it.row * TILE - cy))
        elif t == "switch":
            img = sprites.prop("switch", 1 if (it.on or self.run.story.has("puzzle_solved")) else 0)
            surf.blit(img, img.get_rect(center=(sx, sy)))
            ui.text(surf, str(spec["n"]), (sx, sy - 26), 22, CYAN, "center")
        elif t == "car":
            img = pygame.transform.rotate(sprites.car(), self.run.town_car.angle)
            surf.blit(img, img.get_rect(center=(it.rect.centerx - cx, it.rect.centery - cy)))
        else:
            sp = spec.get("sprite")
            if not sp:
                return
            if t == "pickup" and it.used and not spec.get("keep_sprite"):
                return
            group, name = sp
            if group == "item":
                bob = math.sin(self.t * 3 + it.col) * 2 if it.active() and not (t == "clue" and it.used) else 0
                img = sprites.item(name)
                surf.blit(img, img.get_rect(center=(sx, sy + bob)))
            else:
                state = 0
                if name == "radio":
                    state = int(self.t * 3) % 2
                img = sprites.prop(name, state)
                surf.blit(img, img.get_rect(midbottom=(sx, (it.row + 1) * TILE - cy)))

    def _draw_enemy(self, surf, e, cx, cy):
        img = sprites.hollowed(e.frame, e.flip, e.kind == "subject")
        if e.kind == "gunner":
            img = sprites.gunner(e.frame, e.flip)
        if e.flash > 0:
            img = sprites.white_flash(img)
        r = img.get_rect(midbottom=(e.x - cx, e.y + 4 - cy))
        if e.state == "dead":
            img = img.copy()
            img.set_alpha(int(255 * max(0.0, e.dead_timer / 0.8)))
            r.y += int((0.8 - e.dead_timer) * 10)
        elif e.windup > 0:
            r.x += self.rnd.randint(-1, 1)
        surf.blit(img, r)
        if e.kind == "gunner" and e.alive and e.windup > 0:
            pygame.draw.circle(surf, (255, 95, 55), (r.centerx, r.top - 12), 5, 2)
        if e.alive and e.health < e.max_health:
            ui.bar(surf, r.centerx - 18, r.top - 6, 36, 4, e.health_ratio(), (170, 40, 40))

    def _draw_player(self, surf, p, cx, cy):
        if p.hurt_timer > 0 and int(self.t * 20) % 2 == 0:
            img = sprites.daniel_tinted(p.facing, p.frame)
        else:
            img = sprites.daniel(p.facing, p.frame)
        surf.blit(img, img.get_rect(midbottom=(p.x - cx, p.y + 3 - cy)))

    # -- road rendering (intro + driving) -----------------------------------
    def _draw_road(self, surf, car):
        cam_y = (car.y if car else self.intro_y) - HEIGHT * 0.70
        surf.fill((22, 30, 24))
        # verge texture
        off = int(-cam_y) % 32
        for y in range(-32, HEIGHT + 32, 32):
            for x in range(0, ROAD_LEFT - 16, 32):
                surf.blit(sprites.tile("grass", (x // 32 + (y - off) // 32) % 4), (x, y + off))
            for x in range(ROAD_RIGHT + 16, WIDTH, 32):
                surf.blit(sprites.tile("grass", (x // 32 + (y - off) // 32 + 2) % 4), (x, y + off))
        pygame.draw.rect(surf, (40, 42, 46), (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, HEIGHT))
        for y in range(-64, HEIGHT + 64, 64):
            yy = y + int(-cam_y) % 64
            mid = (ROAD_LEFT + ROAD_RIGHT) // 2
            pygame.draw.rect(surf, (150, 140, 90), (mid - 3, yy, 6, 30))
        pygame.draw.rect(surf, (120, 124, 130), (ROAD_LEFT - 10, 0, 6, HEIGHT))   # guardrails
        pygame.draw.rect(surf, (120, 124, 130), (ROAD_RIGHT + 4, 0, 6, HEIGHT))
        # roadside trees (deterministic from world position: parallax-free, aligned with road)
        start = int(cam_y // 140) - 1
        for i in range(start, start + HEIGHT // 140 + 3):
            r = random.Random(i)
            for side in (0, 1):
                if r.random() < 0.7:
                    x = r.randint(40, ROAD_LEFT - 60) if side == 0 else r.randint(ROAD_RIGHT + 40, WIDTH - 40)
                    img = sprites.prop("tree")
                    surf.blit(img, img.get_rect(midbottom=(x, i * 140 - cam_y)))
        lights = []
        if car:
            # facility gate
            gy = -ROAD_LENGTH - cam_y
            if gy > -200:
                pygame.draw.rect(surf, (34, 38, 44), (ROAD_LEFT - 60, gy - 80, ROAD_RIGHT - ROAD_LEFT + 120, 60))
                pygame.draw.rect(surf, (160, 120, 40), (ROAD_LEFT - 60, gy - 30, ROAD_RIGHT - ROAD_LEFT + 120, 8))
                ui.text(surf, "HALVORSEN RESEARCH - RESTRICTED", ((ROAD_LEFT + ROAD_RIGHT) // 2, gy - 60), 26, AMBER, "center")
                lights.append(((ROAD_LEFT + ROAD_RIGHT) / 2, gy - 50, 220, 40, (236, 176, 64)))
            for ob in car.obstacles:
                if not ob.alive:
                    continue
                ry = ob.rect.centery - cam_y
                if ry < -120 or ry > HEIGHT + 120:
                    continue
                rx = ob.rect.centerx
                if ob.kind == "hollowed":
                    img = sprites.hollowed(int(self.t * 5) % 4)
                elif ob.kind == "fuel":
                    img = sprites.item("fuel")
                    lights.append((rx, ry, 40, 120, (236, 120, 60)))
                elif ob.kind == "wreck":
                    img = sprites.prop("wreck")
                else:
                    img = sprites.prop(ob.kind)
                surf.blit(img, img.get_rect(center=(rx, ry)))
            img = sprites.car(car.health < 40)
            if car.hit_timer > 0 and int(self.t * 20) % 2:
                img = sprites.white_flash(img)
            ang = -car.steer * 6 * min(1.0, abs(car.speed) / 120)
            rimg = pygame.transform.rotate(img, ang)
            sx, sy = car.x, car.y - cam_y
            surf.blit(rimg, rimg.get_rect(center=(sx, sy)))
        else:
            sx, sy = (ROAD_LEFT + ROAD_RIGHT) / 2 + 60, HEIGHT * 0.70
            img = sprites.car()
            surf.blit(img, img.get_rect(center=(sx, sy)))
        lights.append((sx, sy, 80, 120, None))
        fx.draw_fog(surf, self.t * 10, cam_y * 0.3)
        self.lighting.render(surf, 205, lights, (sx, sy - 40, -math.pi / 2, 380, 0.38))


_unused = (GREY, CYAN, WHITE)
