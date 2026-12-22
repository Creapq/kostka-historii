"""Własne dźwięki walki do filmu „zero”, syntezowane kodem (bez cudzych nagrań). usage: python projects/zero/efekty.py  -> sfx/<nazwa>.wav"""
import os, wave
import numpy as np
SR = 48000; rng = np.random.default_rng(11); T = lambda d: np.arange(int(d * SR)) / SR
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "sfx")
def band(n, lo, hi):                                   # szum w paśmie
    s = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); s *= np.exp(-((np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 2)) ** 2)); y = np.fft.irfft(s, n); return y / np.abs(y).max()
sweep = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR); sat = lambda x, k: np.tanh(x * k)
def tail(y, d, k):                                     # pogłos: zanikający szum
    n = int(d * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (d / 5)); ir[0] = 0; L = len(y) + n; w = np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L), L); return np.pad(y, (0, n)) + k * w / np.abs(w).max()
def cios():
    t = T(1.1); b = sat(sweep(38 + 130 * np.exp(-t / 0.045)) * np.exp(-t / 0.3), 2.2); return tail(b + band(len(t), 900, 5000) * np.exp(-t / 0.02) * 0.9 + band(len(t), 90, 500) * np.exp(-t / 0.16) * 0.8, 1.4, 0.35)
def ryk(f0, d, seed):
    t = T(d); e = np.minimum(1, t / 0.12) * np.clip((d - t) / (d * 0.45), 0, 1) ** 1.3; r = np.random.default_rng(seed); wob = np.cumsum(r.standard_normal(len(t))) ; wob -= np.linspace(0, wob[-1], len(t)); wob /= np.abs(wob).max()
    f = f0 * (1 + 0.35 * np.sin(np.pi * np.minimum(1, t / d * 1.3)) + 0.1 * wob); ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1 + 0.8 * (2 * ((ph * 1.017) % 1) - 1) + 0.9 * (2 * ((ph * 0.5) % 1) - 1)
    y = saw * (0.55 + 0.45 * np.sin(2 * np.pi * 27 * t + 3 * wob)) + band(len(t), 250, 1600) * 1.6; s = np.fft.rfft(y); q = np.fft.rfftfreq(len(y), 1 / SR); s *= 0.25 + np.exp(-((q - 330) / 170) ** 2) + 0.8 * np.exp(-((q - 780) / 260) ** 2) + 0.35 * np.exp(-((q - 2100) / 600) ** 2); s[q > 6000] = 0; y = np.fft.irfft(s, len(y)); return tail(sat(y / np.abs(y).max(), 2.6) * e, 1.6, 0.4)
def grzmot():
    t = T(2.4); return band(len(t), 1500, 7000) * np.exp(-t / 0.05) * 0.7 + band(len(t), 35, 260) * (np.exp(-t / 0.7) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t + 2 * np.sin(9 * t)))) * 1.3
def aura():
    t = T(1.7); e = np.minimum(1, t / 0.05) * np.exp(-t / 0.7); return sat(sweep(60 + 50 * np.minimum(1, t / 0.25)) * e, 2) * 0.7 + band(len(t), 500, 4500) * e * (0.6 + 0.4 * np.sin(2 * np.pi * 19 * t)) + band(len(t), 120, 600) * e
def ladowanie():
    t = T(1.8); k = t / 1.8; e = np.minimum(1, t / 0.2) * np.minimum(1, (1.8 - t) / 0.15); return (sweep(90 + 520 * k ** 2) * 0.5 + sweep(91.5 + 780 * k ** 2) * 0.35 + band(len(t), 400, 3000) * k) * e * (0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(8 + 30 * k) / SR))
def promien():
    t = T(1.9); e = np.minimum(1, t / 0.015) * np.clip((1.9 - t) / 0.7, 0, 1); return sat((sweep(900 * np.exp(-t / 0.12) + 95) + sweep(143 + 0 * t) * 0.6) * e, 3) * 0.6 + band(len(t), 700, 6000) * e * (0.65 + 0.35 * np.sin(2 * np.pi * 43 * t)) * 0.8 + band(len(t), 50, 200) * e
def krysztal():
    t = T(1.9); y = 0 * t
    for i, f in enumerate([1318.5, 1976, 2637, 3322, 4186]): s = i * 0.045; q = np.maximum(0, t - s); y += (t >= s) * np.sin(2 * np.pi * f * q) * np.exp(-q / (0.7 - i * 0.08)) * (0.9 - i * 0.13)
    return y
def puls():
    t = T(1.2); return sat(sweep(44 + 40 * np.exp(-t / 0.06)) * np.exp(-t / 0.45), 1.8)
def gruz():
    d = 2.0; t = T(d); y = band(len(t), 60, 400) * np.exp(-t / 0.7)
    for _ in range(38): s = int(rng.uniform(0, 1.6) ** 1.2 * SR); n = int(0.09 * SR); f = rng.uniform(140, 900); q = np.arange(n) / SR; m = min(n, len(y) - s); y[s:s + m] += (band(n, f, f * 3) * np.exp(-q / 0.018))[:m] * rng.uniform(0.3, 0.9)
    return y
def krok():
    t = T(0.8); return sat(sweep(34 + 50 * np.exp(-t / 0.04)) * np.exp(-t / 0.2), 2) + band(len(t), 120, 700) * np.exp(-t / 0.07) * 0.6
def smiech_tlum():
    d = 1.8; t = T(d); y = 0 * t
    for i in range(26):
        f0 = rng.uniform(120, 330); rate = rng.uniform(4.2, 6); ph0 = rng.uniform(0, 1); vow = rng.uniform(600, 950); f = f0 * (1.15 - 0.2 * t / d + 0.06 * np.sin(2 * np.pi * rate * t)); p = np.cumsum(f) / SR; src = 2 * (p % 1) - 1; s = np.fft.rfft(src); q = np.fft.rfftfreq(len(src), 1 / SR); s *= np.exp(-((q - vow) / 130) ** 2) + 0.6 * np.exp(-((q - vow * 1.7) / 180) ** 2) + 0.15 * np.exp(-((q - 2600) / 300) ** 2)
        y += np.fft.irfft(s, len(src)) * np.clip(np.sin(2 * np.pi * (rate * t + ph0)), 0, 1) ** 0.7 * rng.uniform(0.4, 1)
    return y / np.abs(y).max() * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.5)
def miau():                                            # ryk kociego potworka: wysoki, cienki
    t = T(0.55); f = 620 + 420 * np.sin(np.pi * t / 0.55); p = np.cumsum(f) / SR; return sat((2 * (p % 1) - 1) * 0.5 + np.sin(2 * np.pi * p), 1.5) * np.sin(np.pi * np.minimum(1, t / 0.55)) ** 0.6 * (0.75 + 0.25 * np.sin(2 * np.pi * 31 * t))
if __name__ == "__main__":
    for name, y in {"cios": cios(), "ryk_krol": ryk(62, 1.9, 1), "ryk_gora": ryk(41, 2.4, 2), "grzmot": grzmot(), "aura": aura(), "ladowanie": ladowanie(), "promien": promien(), "krysztal": krysztal(), "puls": puls(), "gruz": gruz(), "krok": krok(), "smiech_tlum": smiech_tlum(), "miau": miau()}.items():
        y = y / np.abs(y).max() * 0.9; y[-480:] *= np.linspace(1, 0, 480)
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
        print(name, round(len(y) / SR, 2))
