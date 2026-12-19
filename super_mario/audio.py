"""Pure-Python 8-bit NES chiptune synthesizer for Super Mario Bros. World 1-1.

Synthesizes pulse (square), triangle, and white-noise waveforms directly into
PCM buffers for pygame.mixer — zero external audio files required.
"""

from __future__ import annotations

import array
import math
import random
from typing import Dict, List, Optional, Tuple
import pygame

SAMPLE_RATE = 22050
MAX_AMP = 32767

# Musical note frequencies (Hz)
NOTE_FREQ: Dict[str, float] = {
    "R": 0.0,
    "C3": 130.81, "C#3": 138.59, "D3": 146.83, "Eb3": 155.56, "E3": 164.81,
    "F3": 174.61, "F#3": 185.00, "G3": 196.00, "G#3": 207.65, "A3": 220.00,
    "Bb3": 233.08, "B3": 246.94,
    "C4": 261.63, "C#4": 277.18, "D4": 293.66, "Eb4": 311.13, "E4": 329.63,
    "F4": 349.23, "F#4": 369.99, "G4": 392.00, "G#4": 415.30, "A4": 440.00,
    "Bb4": 466.16, "B4": 493.88,
    "C5": 523.25, "C#5": 554.37, "D5": 587.33, "Eb5": 622.25, "E5": 659.25,
    "F5": 698.46, "F#5": 739.99, "G5": 783.99, "G#5": 830.61, "A5": 880.00,
    "Bb5": 932.33, "B5": 987.77,
    "C6": 1046.50, "D6": 1174.66, "E6": 1318.51, "G6": 1567.98,
}


def _pulse(phase: float, duty: float = 0.5) -> float:
    return 1.0 if (phase % 1.0) < duty else -1.0


def _triangle(phase: float) -> float:
    p = phase % 1.0
    if p < 0.25:
        return p * 4.0
    if p < 0.75:
        return 2.0 - p * 4.0
    return p * 4.0 - 4.0


def _samples_to_sound(samples: List[float], volume: float = 0.28) -> pygame.mixer.Sound:
    buf = array.array("h")
    scale = MAX_AMP * volume
    for s in samples:
        v = int(max(-1.0, min(1.0, s)) * scale)
        buf.append(v)
    return pygame.mixer.Sound(buffer=buf.tobytes())


def _synth_sweep(
    f_start: float,
    f_end: float,
    duration: float,
    wave: str = "pulse",
    duty: float = 0.25,
    decay: bool = True,
) -> List[float]:
    n = int(SAMPLE_RATE * duration)
    out: List[float] = []
    phase = 0.0
    for i in range(n):
        t = i / max(1, n - 1)
        freq = f_start + (f_end - f_start) * t
        phase += freq / SAMPLE_RATE
        env = (1.0 - 0.75 * t) if decay else 1.0
        if wave == "pulse":
            val = _pulse(phase, duty)
        elif wave == "triangle":
            val = _triangle(phase)
        else:
            val = random.uniform(-1.0, 1.0)
        out.append(val * env)
    return out


def _synth_notes(
    notes: List[Tuple[str, float]],
    duty: float = 0.25,
    wave: str = "pulse",
    staccato: float = 0.85,
) -> List[float]:
    out: List[float] = []
    for note, dur in notes:
        freq = NOTE_FREQ.get(note, 0.0)
        n = int(SAMPLE_RATE * dur)
        active = int(n * staccato)
        phase = 0.0
        for i in range(n):
            if freq <= 0.0 or i >= active:
                out.append(0.0)
            else:
                phase += freq / SAMPLE_RATE
                env = min(1.0, (active - i) / max(1, active * 0.15))
                if wave == "pulse":
                    out.append(_pulse(phase, duty) * env)
                else:
                    out.append(_triangle(phase) * env)
    return out


def _mix_tracks(tracks: List[Tuple[List[float], float]]) -> List[float]:
    max_len = max((len(t) for t, _ in tracks), default=0)
    out = [0.0] * max_len
    for samples, gain in tracks:
        for i, s in enumerate(samples):
            out[i] += s * gain
    return [max(-1.0, min(1.0, x)) for x in out]


class SoundEngine:
    """Manages synthesized NES sound effects and background music tracks."""

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self.muted = False
        self.sfx: Dict[str, pygame.mixer.Sound] = {}
        self.bgm: Dict[str, pygame.mixer.Sound] = {}
        self._bgm_channel: Optional[pygame.mixer.Channel] = None
        self._current_bgm: Optional[str] = None

        if not enabled:
            return

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
            pygame.mixer.set_num_channels(12)
            self._bgm_channel = pygame.mixer.Channel(0)
            self._build_sfx()
            self._build_bgm()
        except pygame.error:
            self.enabled = False

    def _build_sfx(self) -> None:
        # Jump (small & super)
        self.sfx["jump"] = _samples_to_sound(_synth_sweep(210, 620, 0.16, "pulse", 0.25), 0.24)
        self.sfx["jump_big"] = _samples_to_sound(_synth_sweep(150, 480, 0.20, "pulse", 0.5), 0.25)

        # Coin (classic B5 -> E6 chime)
        self.sfx["coin"] = _samples_to_sound(
            _synth_notes([("B5", 0.075), ("E6", 0.28)], duty=0.5, staccato=0.95), 0.26
        )

        # Stomp enemy
        self.sfx["stomp"] = _samples_to_sound(
            _synth_sweep(380, 110, 0.08, "pulse", 0.5)
            + _synth_sweep(160, 420, 0.07, "pulse", 0.25),
            0.28,
        )

        # Head bump on solid/used block
        self.sfx["bump"] = _samples_to_sound(_synth_sweep(145, 72, 0.09, "triangle"), 0.35)

        # Brick smash (noise burst + low punch)
        noise = _synth_sweep(120, 40, 0.14, "noise")
        punch = _synth_sweep(180, 55, 0.14, "pulse", 0.5)
        self.sfx["brick"] = _samples_to_sound(_mix_tracks([(noise, 0.65), (punch, 0.45)]), 0.30)

        # Power-up spawns from ?-block
        self.sfx["powerup_spawn"] = _samples_to_sound(
            _synth_notes(
                [("C4", 0.05), ("E4", 0.05), ("G4", 0.05), ("C5", 0.05), ("E5", 0.05), ("G5", 0.08)],
                duty=0.25,
            ),
            0.22,
        )

        # Collect Super Mushroom / Fire Flower
        self.sfx["powerup"] = _samples_to_sound(
            _synth_notes(
                [
                    ("G4", 0.055), ("B4", 0.055), ("D5", 0.055), ("G5", 0.055),
                    ("A4", 0.055), ("C#5", 0.055), ("E5", 0.055), ("A5", 0.055),
                    ("B4", 0.055), ("D5", 0.055), ("F#5", 0.055), ("B5", 0.10),
                ],
                duty=0.5,
                staccato=0.9,
            ),
            0.25,
        )

        # 1-UP chime
        self.sfx["1up"] = _samples_to_sound(
            _synth_notes(
                [("E5", 0.09), ("G5", 0.09), ("E6", 0.09), ("C6", 0.09), ("D6", 0.09), ("G6", 0.14)],
                duty=0.25,
                staccato=0.9,
            ),
            0.27,
        )

        # Pipe warp / shrink damage
        pipe_seg = _synth_sweep(420, 120, 0.09, "pulse", 0.5)
        self.sfx["pipe"] = _samples_to_sound(pipe_seg + [0.0] * 400 + pipe_seg + [0.0] * 400 + pipe_seg, 0.25)

        # Fireball throw
        self.sfx["fireball"] = _samples_to_sound(_synth_sweep(780, 260, 0.075, "pulse", 0.25), 0.22)

        # Kick shell
        self.sfx["kick"] = _samples_to_sound(_synth_sweep(260, 660, 0.085, "pulse", 0.5), 0.26)

        # Pause chime
        self.sfx["pause"] = _samples_to_sound(
            _synth_notes([("E5", 0.06), ("C5", 0.06), ("E5", 0.06), ("C5", 0.10)], duty=0.5),
            0.24,
        )

        # Flagpole slide
        self.sfx["flagpole"] = _samples_to_sound(_synth_sweep(580, 180, 0.65, "pulse", 0.25), 0.22)

        # Stage clear fanfare
        self.sfx["stage_clear"] = _samples_to_sound(
            _synth_notes(
                [
                    ("G4", 0.10), ("C5", 0.10), ("E5", 0.10), ("G5", 0.10),
                    ("C6", 0.10), ("E6", 0.10), ("G6", 0.26), ("E6", 0.24),
                    ("G#4", 0.10), ("C5", 0.10), ("Eb5", 0.10), ("G#5", 0.10),
                    ("C6", 0.10), ("Eb6", 0.10), ("G#5", 0.26), ("Eb5", 0.24),
                    ("Bb4", 0.10), ("D5", 0.10), ("F5", 0.10), ("Bb5", 0.10),
                    ("D6", 0.10), ("F5", 0.10), ("Bb5", 0.24),
                    ("B5", 0.10), ("B5", 0.10), ("B5", 0.10), ("C6", 0.45),
                ],
                duty=0.25,
                staccato=0.88,
            ),
            0.26,
        )

        # Mario death jingle
        self.sfx["die"] = _samples_to_sound(
            _synth_notes(
                [
                    ("B4", 0.08), ("F5", 0.12), ("R", 0.08),
                    ("F5", 0.11), ("F5", 0.11), ("E5", 0.11), ("D5", 0.11),
                    ("C5", 0.14), ("E4", 0.11), ("R", 0.05), ("E4", 0.11), ("C4", 0.24),
                ],
                duty=0.5,
                staccato=0.85,
            ),
            0.28,
        )

        # Game over jingle
        self.sfx["game_over"] = _samples_to_sound(
            _synth_notes(
                [
                    ("C5", 0.18), ("R", 0.08), ("G4", 0.18), ("R", 0.08), ("E4", 0.24),
                    ("A4", 0.14), ("B4", 0.14), ("A4", 0.14),
                    ("G#4", 0.20), ("Bb4", 0.20), ("G#4", 0.20), ("G4", 0.45),
                ],
                duty=0.5,
                staccato=0.88,
            ),
            0.26,
        )

        # Firework boom
        self.sfx["firework"] = _samples_to_sound(_synth_sweep(260, 50, 0.22, "noise"), 0.26)

        # Hurry-up warning
        self.sfx["hurry"] = _samples_to_sound(
            _synth_notes(
                [("C5", 0.07), ("E5", 0.07), ("G5", 0.07), ("C6", 0.14),
                 ("D5", 0.07), ("F#5", 0.07), ("A5", 0.07), ("D6", 0.14)],
                duty=0.25,
            ),
            0.25,
        )

    def _build_bgm(self) -> None:
        # Classic Overworld upbeat 8-bit melody + bassline (loopable)
        q = 0.15  # 8th note step
        melody = [
            ("E5", q), ("E5", q), ("R", q), ("E5", q),
            ("R", q), ("C5", q), ("E5", q * 2),
            ("G5", q * 2), ("R", q * 2), ("G4", q * 2), ("R", q * 2),
            # Phrase A1
            ("C5", q * 2), ("R", q), ("G4", q * 2), ("R", q), ("E4", q * 2),
            ("R", q), ("A4", q * 2), ("B4", q * 2), ("Bb4", q), ("A4", q * 2),
            ("G4", q * 1.33), ("E5", q * 1.33), ("G5", q * 1.34),
            ("A5", q * 2), ("F5", q), ("G5", q),
            ("R", q), ("E5", q * 2), ("C5", q), ("D5", q), ("B4", q * 2), ("R", q),
            # Phrase A2
            ("C5", q * 2), ("R", q), ("G4", q * 2), ("R", q), ("E4", q * 2),
            ("R", q), ("A4", q * 2), ("B4", q * 2), ("Bb4", q), ("A4", q * 2),
            ("G4", q * 1.33), ("E5", q * 1.33), ("G5", q * 1.34),
            ("A5", q * 2), ("F5", q), ("G5", q),
            ("R", q), ("E5", q * 2), ("C5", q), ("D5", q), ("B4", q * 2), ("R", q),
            # Phrase B
            ("R", q * 2), ("G5", q), ("F#5", q), ("F5", q), ("Eb5", q * 2), ("E5", q),
            ("R", q), ("G#4", q), ("A4", q), ("C5", q), ("R", q), ("A4", q), ("C5", q), ("D5", q),
            ("R", q * 2), ("G5", q), ("F#5", q), ("F5", q), ("Eb5", q * 2), ("E5", q),
            ("R", q), ("C6", q * 2), ("C6", q), ("C6", q * 2), ("R", q * 2),
            ("R", q * 2), ("G5", q), ("F#5", q), ("F5", q), ("Eb5", q * 2), ("E5", q),
            ("R", q), ("G#4", q), ("A4", q), ("C5", q), ("R", q), ("A4", q), ("C5", q), ("D5", q),
            ("R", q * 2), ("Eb5", q * 2), ("R", q), ("D5", q * 2), ("R", q),
            ("C5", q * 2), ("R", q * 4),
        ]
        bass_pattern = [
            ("D3", q), ("D3", q), ("R", q), ("D3", q),
            ("R", q), ("D3", q), ("D3", q * 2),
            ("G3", q * 2), ("R", q * 2), ("G3", q * 2), ("R", q * 2),
        ] + [
            ("G3", q * 2), ("R", q), ("E3", q * 2), ("R", q), ("C3", q * 2),
            ("R", q), ("F3", q * 2), ("G3", q * 2), ("F#3", q), ("F3", q * 2),
            ("E3", q * 1.33), ("C4", q * 1.33), ("E4", q * 1.34),
            ("F4", q * 2), ("D4", q), ("E4", q),
            ("R", q), ("C4", q * 2), ("A3", q), ("B3", q), ("G3", q * 2), ("R", q),
        ] * 2 + [
            ("C3", q * 2), ("G3", q * 2), ("C4", q * 2), ("G3", q * 2),
            ("F3", q * 2), ("C4", q * 2), ("F3", q * 2), ("C4", q * 2),
            ("C3", q * 2), ("G3", q * 2), ("G3", q * 2), ("C4", q * 2),
            ("G3", q * 2), ("G3", q * 2), ("G3", q * 2), ("G3", q * 2),
            ("C3", q * 2), ("G3", q * 2), ("C4", q * 2), ("G3", q * 2),
            ("F3", q * 2), ("C4", q * 2), ("F3", q * 2), ("C4", q * 2),
            ("G#3", q * 3), ("Bb3", q * 3), ("C4", q * 4),
        ]
        overworld_mix = _mix_tracks([
            (_synth_notes(melody, duty=0.25, wave="pulse", staccato=0.78), 0.55),
            (_synth_notes(bass_pattern, wave="triangle", staccato=0.82), 0.48),
        ])
        self.bgm["overworld"] = _samples_to_sound(overworld_mix, 0.20)

        # Underground dark bass groove
        u = 0.14
        ug_notes = [
            ("C3", u), ("C4", u), ("A3", u), ("A4", u), ("Bb3", u), ("Bb4", u), ("R", u * 6),
            ("C3", u), ("C4", u), ("A3", u), ("A4", u), ("Bb3", u), ("Bb4", u), ("R", u * 6),
            ("F3", u), ("F4", u), ("D3", u), ("D4", u), ("Eb3", u), ("Eb4", u), ("R", u * 6),
            ("F3", u), ("F4", u), ("D3", u), ("D4", u), ("Eb3", u), ("Eb4", u), ("R", u * 6),
        ]
        self.bgm["underground"] = _samples_to_sound(
            _synth_notes(ug_notes, wave="triangle", staccato=0.75), 0.24
        )

        # Starman fast pulsing invincible theme
        s = 0.105
        star_melody = (
            [("C5", s), ("C5", s), ("C5", s), ("R", s * 0.5), ("C5", s * 0.5), ("C5", s), ("R", s), ("C5", s), ("C5", s)]
            + [("B4", s), ("B4", s), ("B4", s), ("R", s * 0.5), ("B4", s * 0.5), ("B4", s), ("R", s), ("B4", s), ("B4", s)]
        ) * 2
        star_bass = (
            [("F3", s * 2), ("C4", s * 2), ("F3", s * 2), ("C4", s * 2)]
            + [("E3", s * 2), ("B3", s * 2), ("E3", s * 2), ("B3", s * 2)]
        ) * 2
        star_mix = _mix_tracks([
            (_synth_notes(star_melody, duty=0.5, wave="pulse", staccato=0.7), 0.55),
            (_synth_notes(star_bass, wave="triangle", staccato=0.8), 0.5),
        ])
        self.bgm["starman"] = _samples_to_sound(star_mix, 0.22)

    def play(self, name: str) -> None:
        if not self.enabled or self.muted:
            return
        snd = self.sfx.get(name)
        if snd is not None:
            snd.play()

    def play_bgm(self, track: str) -> None:
        if not self.enabled or self._bgm_channel is None:
            return
        if self._current_bgm == track and self._bgm_channel.get_busy():
            return
        self._current_bgm = track
        if self.muted:
            self._bgm_channel.stop()
            return
        snd = self.bgm.get(track)
        if snd is not None:
            self._bgm_channel.play(snd, loops=-1)

    def stop_bgm(self) -> None:
        self._current_bgm = None
        if self.enabled and self._bgm_channel is not None:
            self._bgm_channel.stop()

    def toggle_mute(self) -> bool:
        self.muted = not self.muted
        if self.muted:
            if self._bgm_channel is not None:
                self._bgm_channel.stop()
        elif self._current_bgm is not None:
            track = self._current_bgm
            self._current_bgm = None
            self.play_bgm(track)
        return self.muted
