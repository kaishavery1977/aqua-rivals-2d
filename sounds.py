# sounds.py
# Simple sound system for Aqua Rivals.
# Sounds are generated as small WAV files (no external assets needed)
# and played with pygame.mixer. If audio is unavailable, the game
# keeps running silently.

import math
import os
import struct
import wave

import pygame

SOUND_DIR = os.path.join("assets", "sounds")

# sound name -> (start frequency, end frequency, duration seconds, volume)
SOUND_RECIPES = {
    "click":          (600, 600, 0.06, 0.35),
    "coin":           (900, 1400, 0.10, 0.40),
    "catch":          (500, 900, 0.15, 0.40),
    "feed":           (380, 520, 0.12, 0.35),
    "sell":           (700, 1100, 0.18, 0.40),
    "buy":            (500, 750, 0.15, 0.40),
    "level_complete": (520, 1040, 0.45, 0.45),
    "mission":        (660, 1320, 0.35, 0.45),
    "victory":        (440, 1320, 0.80, 0.50),
}


# Note frequencies used by the menu background music
_NOTES = {
    "C3": 130.81, "E3": 164.81, "F3": 174.61, "G3": 196.00, "A3": 220.00,
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00,
    "A4": 440.00, "B4": 493.88,
}

# Chord progression: C - Am - F - G (each chord lasts 2 seconds)
_MUSIC_CHORDS = [
    ("C3", ["C4", "E4", "G4", "E4"]),
    ("A3", ["A3", "C4", "E4", "C4"]),
    ("F3", ["F3", "A3", "C4", "A3"]),
    ("G3", ["G3", "B4", "D4", "B4"]),
]


def _add_note(buf, rate, start, dur, freq, amp=0.2):
    """Mix one gently fading sine note into the buffer."""
    s0 = int(start * rate)
    n = int(dur * rate)
    for i in range(n):
        idx = s0 + i
        if idx >= len(buf):
            break
        t = i / rate
        env = min(1.0, t / 0.02) * (1.0 - i / n) ** 1.5
        buf[idx] += math.sin(2 * math.pi * freq * t) * amp * env


def _write_bgm(path, rate=22050):
    """Create a soft looping background melody for the menu."""
    chord_len = 2.0
    total = chord_len * len(_MUSIC_CHORDS)
    buf = [0.0] * int(total * rate)
    for c, (bass, arp) in enumerate(_MUSIC_CHORDS):
        start = c * chord_len
        _add_note(buf, rate, start, chord_len * 0.9, _NOTES[bass], amp=0.16)
        step = chord_len / (len(arp) * 2)
        for k in range(len(arp) * 2):
            _add_note(buf, rate, start + k * step, step * 0.9, _NOTES[arp[k % len(arp)]], amp=0.10)
    # normalize a little so it stays gentle
    peak = max(1e-6, max(abs(v) for v in buf))
    scale = 0.55 / peak
    data = bytearray()
    for v in buf:
        data += struct.pack("<h", int(max(-1.0, min(1.0, v * scale)) * 32767))
    with wave.open(path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(bytes(data))


def _write_tone(path, start_freq, end_freq, duration, volume, rate=22050):
    """Generate a smooth tone that slides from start_freq to end_freq."""
    frames = int(rate * duration)
    data = bytearray()
    phase = 0.0
    for i in range(frames):
        t = i / frames
        freq = start_freq + (end_freq - start_freq) * t
        phase += 2 * math.pi * freq / rate
        # fade out at the end so it does not click
        fade = 1.0 - t
        sample = math.sin(phase) * volume * fade
        data += struct.pack("<h", int(sample * 32767))
    with wave.open(path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(bytes(data))


BGM_FILE = os.path.join(SOUND_DIR, "bgm_menu.wav")


def ensure_sound_files():
    """Create the WAV files if they are missing."""
    os.makedirs(SOUND_DIR, exist_ok=True)
    for name, (f1, f2, dur, vol) in SOUND_RECIPES.items():
        path = os.path.join(SOUND_DIR, name + ".wav")
        if not os.path.exists(path):
            _write_tone(path, f1, f2, dur, vol)
    if not os.path.exists(BGM_FILE):
        _write_bgm(BGM_FILE)


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        self.music_on = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            ensure_sound_files()
            for name in SOUND_RECIPES:
                path = os.path.join(SOUND_DIR, name + ".wav")
                self.sounds[name] = pygame.mixer.Sound(path)
            self.enabled = True
        except Exception:
            # no audio device or file problem -> stay silent
            self.enabled = False

    def play(self, name):
        if not self.enabled:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            try:
                snd.play()
            except Exception:
                pass

    def start_music(self):
        """Loop the menu background music."""
        if not self.enabled or self.music_on:
            return
        try:
            pygame.mixer.music.load(BGM_FILE)
            pygame.mixer.music.set_volume(0.35)
            pygame.mixer.music.play(-1)
            self.music_on = True
        except Exception:
            self.music_on = False

    def stop_music(self):
        """Stop the menu background music."""
        if not self.enabled or not self.music_on:
            return
        try:
            pygame.mixer.music.fadeout(400)
        except Exception:
            pass
        self.music_on = False
