"""Dźwięki filmu „pierwszy”, syntezowane kodem (bez cudzych nagrań): ryk kolosa, ryk zlanego potwora, beknięcie, głos Pierwszego, otwierające się oko księżyca.
usage: python3 projects/pierwszy/efekty.py  -> sfx/*.wav"""
import os, wave
import numpy as np
SR = 48000; rng = np.random.default_rng(24); T = lambda d: np.arange(int(d * SR)) / SR
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "sfx")
def band(n, lo, hi):                                   # szum w paśmie
    s = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); s *= np.exp(-((np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 2)) ** 2)); y = np.fft.irfft(s, n); return y / np.abs(y).max()
sweep = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR); sat = lambda x, k: np.tanh(x * k); norm = lambda y: y / np.abs(y).max()
def tail(y, d, k):                                     # pogłos: zanikający szum
    n = int(d * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (d / 5)); L = len(y) + n; w = np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L), L); return np.pad(y, (0, n)) + k * np.abs(y).max() * w / np.abs(w).max()
def wobble(n, seed): w = np.cumsum(np.random.default_rng(seed).standard_normal(n)); w -= np.linspace(0, w[-1], n); return w / np.abs(w).max()
def saw(f): return 2 * ((np.cumsum(f) / SR) % 1) - 1
def formant(y, peaks, top):
    k = np.fft.rfft(y); q = np.fft.rfftfreq(len(y), 1 / SR); g = 0.12 + sum(a * np.exp(-((q - f) / w) ** 2) for f, w, a in peaks); g[q > top] *= np.exp(-(q[q > top] - top) / 900); return norm(np.fft.irfft(k * g, len(y)))
def ryk_pierwszy():                                   # kamienne gardło: bardzo nisko, powoli, z pękającą skałą i rogiem okrętowym
    d = 3.6; t = T(d); w = wobble(len(t), 3); e = np.minimum(1, t / 0.12) * np.clip((d - t) / 1.6, 0, 1) ** 1.3; b = 1 + 0.35 * np.exp(-((t - 0.5) / 0.45) ** 2) - 0.2 * t / d + 0.06 * w
    y = sum(g * np.tanh(2.5 * saw(f * b)) for f, g in ((27, 1), (40.5, 0.9), (54.3, 0.8), (81, 0.5))) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t + 5 * w)); y = formant(norm(y) + 0.55 * band(len(t), 120, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 17 * t)), ((170, 90, 1.2), (420, 160, 1.0), (980, 300, 0.7), (2300, 700, 0.3)), 5000)
    crack = np.zeros(len(t))
    for q in rng.uniform(0.05, 2.4, 26): i = int(q * SR); n = min(len(t) - i, int(0.09 * SR)); crack[i:i + n] += band(n, 500, 5000) * np.exp(-np.arange(n) / SR / 0.018) * rng.uniform(0.2, 0.7)
    return tail(sat(y * 2.6 + 0.4 * crack, 1.4) * e + 0.7 * sweep(31 + 22 * np.exp(-t / 0.25)) * e, 2.8, 0.45)
def ryk_trojca():                                     # trzy ryki naraz: skała, gardło króla i skowyt Nikta, w kwincie
    d = 2.8; t = T(d); w = wobble(len(t), 8); e = np.minimum(1, t / 0.05) * np.clip((d - t) / 1.2, 0, 1) ** 1.3; b = 0.85 + 0.45 * np.exp(-((t - 0.55) / 0.5) ** 2) + 0.07 * w
    y = sum(g * np.tanh(3 * saw(f * b)) * (0.55 + 0.45 * np.sin(2 * np.pi * r * t + 4 * w)) for f, g, r in ((41, 1, 21), (61.5, 0.9, 27), (92, 0.7, 34), (138, 0.4, 41))); y = formant(norm(y) + 0.6 * band(len(t), 250, 2200), ((320, 130, 1.0), (760, 240, 1.0), (1700, 450, 0.7), (3100, 700, 0.35)), 7000)
    m = 2 * np.pi * np.cumsum(520 * b ** 1.5) / SR; s = np.sin(m + 2.8 * np.sin(m * 1.414)) * np.exp(-((t - 0.6) / 0.6) ** 2) * 0.24
    return tail(sat(y * 2.4 + s, 1.5) * e + 0.6 * sweep(36 + 30 * np.exp(-t / 0.18)) * e, 2.2, 0.4)
def bek():                                            # olbrzymie beknięcie: bulgot, który zwalnia i na końcu się urywa
    d = 1.5; t = T(d); w = wobble(len(t), 12); e = np.minimum(1, t / 0.03) * np.clip((d - t) / 0.25, 0, 1); f = 74 * (1 + 0.25 * np.exp(-t / 0.15)) * (1 - 0.28 * t / d) * (1 + 0.1 * w); g = (np.cumsum(f / 2.6) / SR) % 1
    y = formant(saw(f) * (0.35 + np.exp(-g * 3.5)) + 0.25 * band(len(t), 200, 1500), ((430 , 120, 1.3), (900, 170, 1.0), (2300, 400, 0.35)), 3800); return tail(sat(y, 2.4) * e, 1.6, 0.35)
def glos_pierwszego():                                # dwie sylaby spod ziemi („Zeee-ro”): sam ton, słowo mówi lektor
    d = 1.7; t = T(d); w = wobble(len(t), 5); e = np.exp(-((t - 0.45) / 0.36) ** 4) + 0.9 * np.exp(-((t - 1.15) / 0.33) ** 4); f = (43 - 7 * t / d) * (1 + 0.03 * w); s = np.tanh(2 * saw(f)) + 0.7 * np.tanh(2 * saw(f * 1.5)); a = formant(s, ((400, 90, 1.2), (1900, 250, 0.4)), 3000); o = formant(s, ((420, 90, 1.2), (780, 130, 0.9)), 2500); k = np.clip((t - 0.6) / 0.3, 0, 1)
    return tail((a * (1 - k) + o * k) * e * 0.8 + 0.5 * sweep(33 + 0 * t) * e, 2.6, 0.5)
def oko():                                            # powieka księżyca: ssanie wstecz, uderzenie szkła i zimny, rozjechany akord
    r = 0.35; d = 3.0; t = T(d); u = np.clip(t / r, 0, 1); back = band(len(t), 400, 6000) * u ** 4 * (t < r); q = np.maximum(0, t - r); on = t >= r
    bell = sum(np.sin(2 * np.pi * f * (1 - 0.02 * q) * q + 1.5 * np.sin(2 * np.pi * f * 1.41 * q)) * a * np.exp(-q / z) for f, a, z in ((92.5, 1, 1.4), (131, 0.8, 1.2), (196.5, 0.6, 1.0), (371, 0.4, 0.8), (787, 0.25, 0.5), (1571, 0.15, 0.3)))
    return tail(back * 0.7 + on * (0.8 * norm(bell) + sat(sweep(28 + 70 * np.exp(-q / 0.12)), 2) * np.exp(-q / 0.6)), 2.6, 0.45)
if __name__ == "__main__":
    for fn in (ryk_pierwszy, ryk_trojca, bek, glos_pierwszego, oko):
        y = norm(fn()) * 0.9; y[-480:] *= np.linspace(1, 0, 480)
        with wave.open(os.path.join(OUT, fn.__name__ + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
        print(fn.__name__, round(len(y) / SR, 2))
