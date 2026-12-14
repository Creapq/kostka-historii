"""Własna muzyka w tle generowana kodem (bez praw autorskich osób trzecich).

Nastroje: tajemnicza, wesola, smutna, napiecie. Wynik: mono WAV 44.1 kHz.
"""
import math
import random
import wave

import numpy as np

SR = 44100
A4 = 440.0
NOTES = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def freq(note, octave):
    return A4 * 2 ** ((NOTES[note] + 12 * (octave - 4) - 9) / 12)


# akordy jako (prymy, tryb) ; tryb m/M
MOODS = {
    "tajemnicza": dict(bpm=78, chords=[("A", "m"), ("F", "M"), ("D", "m"), ("E", "M")], arp=True, pad=0.5, bell=True),
    "wesola": dict(bpm=104, chords=[("C", "M"), ("G", "M"), ("A", "m"), ("F", "M")], arp=True, pad=0.3, bell=False, beat=True),
    "smutna": dict(bpm=66, chords=[("D", "m"), ("A#", "M"), ("F", "M"), ("C", "M")], arp=False, pad=0.6, bell=True),
    "napiecie": dict(bpm=90, chords=[("E", "m"), ("C", "M"), ("E", "m"), ("D#", "M")], arp=True, pad=0.45, bell=False, pulse=True),
}


def chord_notes(root, mode):
    r = NOTES[root]
    third = 3 if mode == "m" else 4
    names = list(NOTES)
    return [names[r % 12], names[(r + third) % 12], names[(r + 7) % 12]]


def env(n, a=0.01, r=0.3):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4))
    rel = np.exp(-t / max(r, 1e-4))
    return e * rel


def pad_tone(f, n):
    t = np.arange(n) / SR
    s = np.zeros(n)
    for det in (-0.25, 0.0, 0.25):
        ff = f * 2 ** (det / 12 / 4)
        s += np.sin(2 * np.pi * ff * t) + 0.3 * np.sin(4 * np.pi * ff * t) + 0.1 * np.sin(6 * np.pi * ff * t)
    fade = np.minimum(1, np.minimum(t / 0.6, (n / SR - t) / 0.6))
    return s / 3 * np.clip(fade, 0, 1)


def pluck(f, n, decay=0.35):
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.08)
    return s * env(n, 0.003, decay)


def bell(f, n):
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t)
    return s * env(n, 0.002, 0.9)


def kick(n):
    t = np.arange(n) / SR
    f = 110 * np.exp(-t / 0.05) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.12)


def generate(seconds, mood="tajemnicza", seed=0, out_path=None):
    cfg = MOODS.get(mood, MOODS["tajemnicza"])
    rnd = random.Random(seed)
    total = int(seconds * SR) + SR
    mix = np.zeros(total)
    beat = 60.0 / cfg["bpm"]
    bar = beat * 4
    t = 0.0
    ci = 0
    while t < seconds + 1:
        root, mode = cfg["chords"][ci % len(cfg["chords"])]
        notes = chord_notes(root, mode)
        start = int(t * SR)
        nbar = int(bar * SR)
        seg = np.zeros(nbar)
        # pad
        for k, nm in enumerate(notes):
            seg += cfg["pad"] * 0.22 * pad_tone(freq(nm, 3 if k == 0 else 4), nbar)
        seg += 0.25 * pad_tone(freq(notes[0], 2), nbar)  # bas
        # arpeggio ósemkami
        if cfg.get("arp"):
            pattern = [0, 1, 2, 1, 0, 2, 1, 2]
            for i, p in enumerate(pattern):
                s0 = int(i * beat / 2 * SR)
                nn = int(beat * 1.2 * SR)
                tone = 0.18 * pluck(freq(notes[p], 5), nn)
                end = min(nbar, s0 + nn)
                seg[s0:end] += tone[:end - s0]
        # dzwoneczek co takt
        if cfg.get("bell") and rnd.random() < 0.7:
            s0 = int(rnd.choice([0, 2]) * beat * SR)
            nn = int(2 * beat * SR)
            tone = 0.12 * bell(freq(rnd.choice(notes), 6), nn)
            end = min(nbar, s0 + nn)
            seg[s0:end] += tone[:end - s0]
        if cfg.get("beat") or cfg.get("pulse"):
            for i in range(4):
                s0 = int(i * beat * SR)
                nn = int(0.3 * SR)
                k_ = (0.35 if cfg.get("beat") else 0.22) * kick(nn)
                end = min(nbar, s0 + nn)
                seg[s0:end] += k_[:end - s0]
        end = min(total, start + nbar)
        mix[start:end] += seg[:end - start]
        t += bar
        ci += 1
    mix = mix[:int(seconds * SR)]
    # wyciszenie na początku/końcu i normalizacja
    n = len(mix)
    fade = np.ones(n)
    fi, fo = int(0.8 * SR), int(1.5 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    mix *= fade
    mix = np.tanh(mix * 1.2)
    mix /= max(1e-6, np.max(np.abs(mix)))
    data = (mix * 0.8 * 32767).astype(np.int16)
    if out_path:
        with wave.open(str(out_path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(data.tobytes())
    return out_path


if __name__ == "__main__":
    import sys
    generate(float(sys.argv[1]), sys.argv[2], 0, sys.argv[3])
