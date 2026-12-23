"""Dźwięki filmu „nikt”, syntezowane kodem (bez cudzych nagrań). Reszta pochodzi z projects/zero/efekty.py. usage: python3 projects/nikt/efekty.py  -> sfx/ryk_nikt.wav"""
import os, wave
import numpy as np
SR = 48000; rng = np.random.default_rng(11); T = lambda d: np.arange(int(d * SR)) / SR
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "sfx")
def band(n, lo, hi):                                   # szum w paśmie
    s = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); s *= np.exp(-((np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 2)) ** 2)); y = np.fft.irfft(s, n); return y / np.abs(y).max()
sweep = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR); sat = lambda x, k: np.tanh(x * k)
def tail(y, d, k):                                     # pogłos: zanikający szum
    n = int(d * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (d / 5)); ir[0] = 0; L = len(y) + n; w = np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L), L); return np.pad(y, (0, n)) + k * w / np.abs(w).max()
def ryk_nikt():                                       # ryk kolosa: wdech, trzy gardła naraz, metaliczny skowyt na górze i sub
    d = 3.0; t = T(d); r = np.random.default_rng(5); e = np.minimum(1, t / 0.07) * np.clip((d - t) / 1.5, 0, 1) ** 1.4; y = 0 * t
    wob = np.cumsum(r.standard_normal(len(t))); wob -= np.linspace(0, wob[-1], len(t)); wob /= np.abs(wob).max(); bend = 1 + 0.5 * np.exp(-((t - 0.45) / 0.35) ** 2) - 0.25 * t / d + 0.12 * wob
    for f0, g, tr in [(33, 1.0, 19), (49.5, 0.8, 26), (71, 0.6, 33)]:
        p = np.cumsum(f0 * bend * (1 + 0.03 * np.sin(2 * np.pi * 7 * t + f0))) / SR; y += g * np.tanh(3 * (2 * (p % 1) - 1)) * (0.5 + 0.5 * np.sin(2 * np.pi * tr * t + 4 * wob))
    y = y / np.abs(y).max() + band(len(t), 180, 1500) * 0.8 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t + 5 * wob))
    k = np.fft.rfft(y); q = np.fft.rfftfreq(len(y), 1 / SR); k *= 0.3 + np.exp(-((q - 290) / 150) ** 2) + 0.9 * np.exp(-((q - 690) / 230) ** 2) + 0.5 * np.exp(-((q - 1900) / 600) ** 2); k[q > 7000] = 0; y = np.fft.irfft(k, len(y)); y /= np.abs(y).max()
    m = 2 * np.pi * np.cumsum(410 * bend ** 1.6) / SR; scream = np.sin(m + 3.2 * np.sin(m * 1.414) * (0.6 + 0.4 * wob)) * np.exp(-((t - 0.6) / 0.55) ** 2) * 0.22
    return tail(sat(y * 2.4 + scream, 1.6) * e + sweep(38 + 20 * np.exp(-t / 0.2)) * e * 0.55, 2.2, 0.4)
if __name__ == "__main__":
    y = ryk_nikt(); y = y / np.abs(y).max() * 0.9; y[-480:] *= np.linspace(1, 0, 480)
    with wave.open(os.path.join(OUT, "ryk_nikt.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
