"""Dźwięki filmu „lampka”, syntezowane kodem (bez cudzych nagrań).
usage: python3 projects/lampka/efekty.py  (z folderu studio) -> sfx/stuk.wav, brzdek.wav, brzuch.wav, bzyk.wav, plask.wav"""
import os, wave
import numpy as np
SR = 48000; rng = np.random.default_rng(54); T = lambda d: np.arange(int(d * SR)) / SR
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "sfx")
def band(n, lo, hi):
    s = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); s[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(s, n); return y / np.abs(y).max()
def stuk():      # drewniany pionek o szachownicę: krótki, suchy klik z ciałem drewna
    t = T(0.35); y = band(len(t), 1200, 5200) * np.exp(-t / 0.006) * 0.9
    for f, a, d in ((640, 1.0, 0.035), (1130, 0.6, 0.025), (1870, 0.35, 0.015), (310, 0.5, 0.05)): y += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    return y
def brzdek():    # porcelanowe talerze: jasne, nieharmoniczne dzwonienie
    t = T(0.9); y = band(len(t), 2500, 9000) * np.exp(-t / 0.01) * 0.6
    for f, a, d in ((2210, 1.0, 0.25), (3480, 0.7, 0.18), (5120, 0.45, 0.12), (1460, 0.5, 0.3), (2790, 0.4, 0.2)): y += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    return y * 0.6
def brzuch():    # burczenie w brzuchu: niski, falujący pomruk z bulgotem
    t = T(1.4); f = 70 + 25 * np.sin(2 * np.pi * 2.2 * t) + 40 * t
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.6 * np.sin(2 * np.pi * 9 * t)) + 0.3 * np.sin(2 * np.pi * np.cumsum(2.02 * f) / SR)
    y += band(len(t), 80, 400) * 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t))
    return y * np.minimum(1, t / 0.08) * np.minimum(1, (1.4 - t) / 0.3) * 0.6
def bzyk():      # żarówka: ciche, ciepłe buczenie 100 Hz z harmonicznymi
    t = T(1.6); y = sum(np.sin(2 * np.pi * 100 * k * t) / k for k in (1, 2, 3, 5)) + band(len(t), 2000, 6000) * 0.05
    return y * np.minimum(1, t / 0.15) * np.minimum(1, (1.6 - t) / 0.4) * 0.35
def plask():     # kapeć w śniegu: miękkie, krótkie plaśnięcie
    t = T(0.3); return band(len(t), 200, 2500) * np.exp(-t / 0.03) + np.sin(2 * np.pi * 150 * t) * np.exp(-t / 0.04) * 0.5
for name, fn in (("stuk", stuk), ("brzdek", brzdek), ("brzuch", brzuch), ("bzyk", bzyk), ("plask", plask)):
    y = fn(); y = y / np.abs(y).max() * 0.9
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
    print("sfx/" + name + ".wav")
