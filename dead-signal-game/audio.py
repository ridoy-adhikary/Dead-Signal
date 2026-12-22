"""Synthesized sound effects.

Sounds are generated once at start-up from simple waveforms so the game runs
with no audio files. If the computer has no audio device the game stays
silent instead of crashing.
"""
import array
import math
import random

import pygame

_sounds = {}
_enabled = False
_volume = 0.7
_engine_channels = None
muted = False


def _render(duration, fn, volume=0.5):
    freq, _size, channels = pygame.mixer.get_init()
    n = int(freq * duration)
    data = array.array("h")
    for i in range(n):
        t = i / freq
        v = fn(t, i / max(1, n - 1))
        v = max(-1.0, min(1.0, v)) * volume
        sample = int(v * 32767)
        for _ in range(channels):
            data.append(sample)
    return pygame.mixer.Sound(buffer=data.tobytes())


MUSIC_DURATION = 32.0


def _music_vibe(t, p):
    """Original horror underscore with a low drone, soft keys and distant pulses."""
    tau = math.tau
    # Octaves keep the bass audible on laptop speakers.
    breath = 0.78 + 0.22 * math.cos(tau * t / 8)
    drone = (math.sin(tau * 55 * t) * 0.10
             + math.sin(tau * 110 * t) * 0.055
             + math.sin(tau * 165 * t) * 0.025) * breath

    # Slow minor harmonies swell and dissolve over eight seconds.
    chords = ((110, 130.81, 164.81), (110, 146.83, 174.61),
              (103.83, 130.81, 164.81), (110, 123.47, 164.81))
    chord = chords[int(t / 8) % len(chords)]
    swell = math.sin(math.pi * (t % 8) / 8) ** 2
    pad = sum(math.sin(tau * frequency * t
                      + 0.12 * math.sin(tau * t / 4)) for frequency in chord)
    pad *= swell * 0.028

    # Sparse minor-key notes with a gentle attack and a decaying overtone.
    notes = (329.63, 261.63, 246.94, 220, 329.63, 349.23, 261.63, 246.94)
    note = notes[int(t / 4) % len(notes)]
    age = t % 4
    envelope = (1 - math.exp(-age * 35)) * math.exp(-age * 1.45)
    envelope *= min(1.0, (4 - age) / 0.25)
    keys = (math.sin(tau * note * age)
            + 0.24 * math.sin(tau * note * 2 * age) * math.exp(-age * 2))
    keys *= envelope * 0.14

    # Two low, rounded heartbeat pulses every four seconds.
    pulse_age = t % 4
    heartbeat = 0.0
    for delay, strength in ((0.0, 0.065), (0.32, 0.04)):
        age = pulse_age - delay
        if age >= 0:
            heartbeat += (math.sin(tau * 65 * age) * (1 - math.exp(-age * 70))
                          * math.exp(-age * 14) * strength)

    # Quiet high harmonics add tension without a sudden sting.
    shimmer = math.sin(tau * 659.25 * t) * 0.012
    shimmer *= math.sin(math.pi * (t % 16) / 16) ** 4
    fade = min(1.0, t / 1.5, max(0.0, (MUSIC_DURATION - t) / 1.5))
    return (drone + pad + keys + heartbeat + shimmer) * fade


def init():
    global _enabled, _engine_channels
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(22050, -16, 2)
        pygame.mixer.set_num_channels(max(16, pygame.mixer.get_num_channels()))
        pygame.mixer.set_reserved(2)
        _engine_channels = (pygame.mixer.Channel(0), pygame.mixer.Channel(1))
        _enabled = True
    except pygame.error:
        _enabled = False
        return
    rnd = random.Random(7)
    noise = [rnd.uniform(-1, 1) for _ in range(4096)]

    def nz(i):
        return noise[i % 4096]

    def env(p, a=0.02, power=2.0):
        return min(1.0, p / a) * (1 - p) ** power

    _sounds["shot"] = _render(0.22, lambda t, p: (nz(int(t * 22050)) * 0.9 +
                                                  math.sin(t * 2 * math.pi * 90) * 0.6) * env(p, 0.005, 4), 0.55)
    _sounds["empty"] = _render(0.06, lambda t, p: math.copysign(1, math.sin(t * 2 * math.pi * 900)) * (1 - p) ** 3, 0.18)
    _sounds["reload"] = _render(0.35, lambda t, p: (math.copysign(1, math.sin(t * 2 * math.pi * 420)) *
                                                    (1 if (p < 0.12 or 0.7 < p < 0.82) else 0)), 0.15)
    _sounds["pickup"] = _render(0.25, lambda t, p: math.sin(t * 2 * math.pi * (520 + 500 * p)) * env(p, 0.02, 1.5), 0.3)
    _sounds["hit"] = _render(0.14, lambda t, p: (nz(int(t * 11025)) * 0.7 +
                                                 math.sin(t * 2 * math.pi * 140) * 0.5) * env(p, 0.005, 2), 0.45)
    _sounds["enemy_die"] = _render(0.7, lambda t, p: (math.sin(t * 2 * math.pi * (180 - 120 * p) +
                                                               math.sin(t * 40) * 3) * 0.7 + nz(int(t * 6000)) * 0.3) * env(p, 0.05, 1.5), 0.4)
    _sounds["growl"] = _render(0.6, lambda t, p: (math.sin(t * 2 * math.pi * 70 + math.sin(t * 2 * math.pi * 9) * 4) * 0.8 +
                                                  nz(int(t * 3000)) * 0.3) * env(p, 0.15, 1.2), 0.35)
    _sounds["hurt"] = _render(0.25, lambda t, p: (math.sin(t * 2 * math.pi * (260 - 140 * p)) * 0.7 +
                                                  nz(int(t * 9000)) * 0.3) * env(p, 0.01, 2), 0.45)
    _sounds["door"] = _render(0.45, lambda t, p: (math.sin(t * 2 * math.pi * (120 + 40 * math.sin(p * 9))) * 0.6 +
                                                  nz(int(t * 2000)) * 0.4) * env(p, 0.05, 1), 0.35)
    _sounds["locked"] = _render(0.18, lambda t, p: math.copysign(1, math.sin(t * 2 * math.pi * 160)) * env(p, 0.01, 1), 0.18)
    _sounds["switch"] = _render(0.1, lambda t, p: (nz(int(t * 22050)) * 0.6 +
                                                   math.sin(t * 2 * math.pi * 1200) * 0.4) * (1 - p) ** 4, 0.35)
    _sounds["wrong"] = _render(0.45, lambda t, p: math.copysign(1, math.sin(t * 2 * math.pi * (140 if p < 0.5 else 110))) * env(p, 0.01, 0.5), 0.16)
    _sounds["solved"] = _render(0.8, lambda t, p: (math.sin(t * 2 * math.pi * (440 if p < 0.33 else 554 if p < 0.66 else 659))) * env(p, 0.02, 1), 0.28)
    _sounds["static"] = _render(0.36, lambda t, p: (
        math.sin(math.tau * t * (640 - 125 * p)) * 0.8
        + math.sin(math.tau * t * 220) * 0.2
    ) * env(p, 0.12, 1.6), 0.13)
    _sounds["radio_cue"] = _render(0.28, lambda t, p: (
        math.sin(math.tau * t * 520) * 0.7
        + math.sin(math.tau * t * 780) * 0.3
    ) * env(p, 0.10, 2), 0.11)
    _sounds["step"] = _render(0.07, lambda t, p: nz(int(t * 5000)) * (1 - p) ** 3, 0.12)
    _sounds["crash"] = _render(0.5, lambda t, p: (nz(int(t * 22050)) * 0.8 +
                                                  math.sin(t * 2 * math.pi * 60) * 0.5) * env(p, 0.005, 2), 0.55)
    # Integer frequencies and modulation periods make both loops join cleanly.
    _sounds["engine"] = _render(1.0, lambda t, p: (
        math.sin(math.tau * 45 * t) * 0.55
        + math.sin(math.tau * 90 * t) * 0.30
        + math.sin(math.tau * 135 * t) * 0.15
    ) * (0.8 + 0.2 * math.cos(math.tau * 15 * t)), 0.45)
    _sounds["engine_rev"] = _render(1.0, lambda t, p: (
        math.sin(math.tau * 95 * t) * 0.50
        + math.sin(math.tau * 190 * t) * 0.30
        + math.sin(math.tau * 285 * t) * 0.20
    ) * (0.85 + 0.15 * math.cos(math.tau * 25 * t)), 0.55)
    _sounds["ambience"] = _render(6.0, lambda t, p: (nz(int(t * 700)) * 0.5 * (0.6 + 0.4 * math.sin(t * 0.9)) +
                                                     math.sin(t * 2 * math.pi * 47) * 0.12 * math.sin(t * 0.5)) *
                                  min(1, t * 2, (6 - t) * 2), 0.22)
    _sounds["hum"] = _render(4.0, lambda t, p: (math.sin(t * 2 * math.pi * 60) * 0.5 + math.sin(t * 2 * math.pi * 120) * 0.25 +
                                                nz(int(t * 400)) * 0.15) * min(1, t * 2, (4 - t) * 2), 0.2)
    _sounds["ending"] = _render(3.5, lambda t, p: (math.sin(t * 2 * math.pi * 220) * 0.4 + math.sin(t * 2 * math.pi * 277) * 0.3 +
                                                   math.sin(t * 2 * math.pi * 330) * 0.3) * env(p, 0.2, 1.4), 0.3)
    _sounds["music"] = _render(MUSIC_DURATION, _music_vibe, 0.65)
    apply_volume()


def apply_volume():
    for name, s in _sounds.items():
        vol = _volume
        if name == "music":
            vol *= 0.5          # keep the loop behind the sound effects
        s.set_volume(0 if muted else vol)


def toggle_mute():
    global muted
    muted = not muted
    apply_volume()
    return muted


def play(name, loops=0):
    if not _enabled or name not in _sounds:
        return
    try:
        _sounds[name].play(loops=loops)
    except pygame.error:
        pass


def stop(name):
    if _enabled and name in _sounds:
        _sounds[name].stop()


def loop(name):
    """Start a looping sound if it is not already playing."""
    if not _enabled or name not in _sounds:
        return
    if _sounds[name].get_num_channels() == 0:
        _sounds[name].play(loops=-1)


def stop_all():
    if _enabled:
        pygame.mixer.stop()


def engine(speed_ratio=None):
    """Blend idle and running loops on reserved channels; None stops the engine."""
    if not _enabled or _engine_channels is None:
        return
    if speed_ratio is None:
        for channel in _engine_channels:
            channel.stop()
        return
    ratio = max(0.0, min(1.0, abs(speed_ratio)))
    for channel, name, gain in zip(
            _engine_channels, ("engine", "engine_rev"),
            (0.8 - 0.55 * ratio, 0.85 * ratio)):
        channel.set_volume(gain)
        if not channel.get_busy():
            channel.play(_sounds[name], loops=-1)
