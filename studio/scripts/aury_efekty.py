"""Dźwięki części 4 i 5 aur, syntezowane kodem: ryk Ostatniego (kamień, próżnia i odwrócony chór), kamienienie, gong pustki.
Użycie: python3 scripts/aury_efekty.py -> sfx/*.wav"""
import os, sys, wave
import numpy as np
ST = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(ST, "projects", "pierwszy"))
from efekty import SR, T, band, formant, norm, sat, saw, sweep, tail, wobble
def ryk_ostatni():
    d = 3.6; t = T(d); w = wobble(len(t), 31); e = np.minimum(1, t / 0.5) ** 1.5 * np.clip((d - t) / 1.4, 0, 1) ** 1.3; b = 1 + 0.18 * np.sin(np.pi * np.clip(t / 1.4, 0, 1)) - 0.22 * t / d + 0.05 * w
    y = sum(g * np.tanh(3 * saw(f * b)) * (0.6 + 0.4 * np.sin(2 * np.pi * r * t + 5 * w)) for f, g, r in ((31, 1, 11), (46.5, 0.9, 15), (62.2, 0.8, 19), (93.7, 0.5, 23))); y = formant(norm(y) + 0.5 * band(len(t), 150, 1500), ((210, 90, 1.2), (560, 170, 1.0), (1250, 320, 0.6), (2700, 700, 0.35)), 6000)
    choir = sum(np.sin(2 * np.pi * np.cumsum(f * b) / SR + 2 * w) * a for f, a in ((185, 0.5), (196, 0.45), (277, 0.35), (294, 0.3), (415, 0.2))) * np.clip(t / 1.6, 0, 1) ** 2 * (t < 1.7)
    return tail(sat(y * 2.4 + 0.5 * choir, 1.5) * e + 0.8 * sweep(27 + 30 * np.exp(-t / 0.4)) * e, 3.0, 0.5)
def pobudka():                                        # kamień pęka i wraca życie: trzask skorupy, rosnący ton, oddech
    d = 1.6; t = T(d); crack = np.zeros(len(t)); r = np.random.default_rng(5)
    for q in r.uniform(0, 0.55, 22): i = int(q * SR); m = min(len(t) - i, int(0.07 * SR)); crack[i:i + m] += band(m, 700, 6000) * np.exp(-np.arange(m) / SR / 0.014) * r.uniform(0.3, 1)
    glow = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.clip(t / 0.6, 0, 1))) / SR) * a for f, a in ((110, 1), (165, 0.7), (220, 0.5), (440, 0.25))) * np.minimum(1, t / 0.4) * np.exp(-np.maximum(0, t - 0.6) / 0.4)
    return tail(norm(crack) * 0.8 + 0.7 * norm(glow), 1.8, 0.4)
if __name__ == "__main__":
    for fn in (ryk_ostatni, pobudka):
        y = norm(fn()) * 0.9; y[-480:] *= np.linspace(1, 0, 480)
        with wave.open(os.path.join(ST, "sfx", fn.__name__ + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
        print(fn.__name__, round(len(y) / SR, 2))
