"""Muzyka (własna, mroczny phonk składany kodem) i miks filmu „zero”.
usage: python projects/zero/dzwiek.py  (po build-video.ts)  -> public/audio/zero.wav
Muzyka 15 dB pod głosem, cichnie pod słowami, gra do końca obrazu i gaśnie; głos i ostatnie pytanie zostają na wierzchu."""
import json, os, re, sys, wave, subprocess
import numpy as np, imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", ".."); sys.path.insert(0, HERE)
from efekty import band, sat, sweep, T
SR = 48000; J = lambda n: json.load(open(os.path.join(HERE, n), encoding="utf-8"))
D = J("words.json"); W = D["words"]; F = J("final.json"); total = sum(s["frames"] for s in F["shots"]["shots"]) / 30; N = int(total * SR)
_S, _i = [], 0
for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(re.findall(r"[\w'-]+", l))
at = lambda n, k=0: W[_S[n - 1] + k]["t"]
def load(p):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
rms = lambda x: np.sqrt((x[np.abs(x) > 1e-3] ** 2).mean())
# ---------------------------------------------------------------- muzyka: 140 BPM, e-moll frygijski
BPM = 140; B = 60 / BPM; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick(): t = T(0.4); return sat(sweep(46 + 150 * np.exp(-t / 0.03)) * np.exp(-t / 0.15), 2)
def clap(): t = T(0.3); return band(len(t), 900, 4500) * (np.exp(-t / 0.07) + 0.6 * np.exp(-np.abs(t - 0.015) / 0.005))
def hat(d=0.05): t = T(0.12); return band(len(t), 7000, 14000) * np.exp(-t / d) * 0.5
def bell(m): t = T(0.4); f = hz(m); return sat((np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.503 * t))) * np.exp(-t / 0.11), 0.9) * 0.5   # krowi dzwonek
def sub(m, d): t = T(d); return sat(np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 0.25 * np.exp(-t / 0.03))) / SR) * np.minimum(1, (d - t) / 0.05) * np.exp(-t / (d * 0.9)), 2.6)
def choir(ms, d):
    t = T(d); y = 0 * t; r = np.random.default_rng(3)
    for m in ms:
        for _ in range(3): y += 2 * ((hz(m) * (1 + r.uniform(-0.004, 0.004)) * t + r.uniform()) % 1) - 1
    s = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); s *= np.exp(-((f - 520) / 200) ** 2) + 0.55 * np.exp(-((f - 900) / 220) ** 2) + 0.12 * np.exp(-((f - 2600) / 400) ** 2) + 0.3 * np.exp(-(f / 260) ** 2); y = np.fft.irfft(s, len(y))
    return y / np.abs(y).max() * np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.3)
mus = np.zeros(N + SR * 4)
def put(y, t, g): i = int(t * SR); y = y[: max(0, len(mus) - i)]; mus[i:i + len(y)] += y * g
ROOT = [28, 28, 29, 26]; MEL = [64, None, 64, 65, None, 64, 62, None, 64, None, 67, 65, None, 64, 62, 59]
def part(t0, t1, drums, mel, ch, bass=1.0):                 # takty od t0; pełne wejście dokładnie na słowie
    bar, t = 0, t0
    while t < t1 - 0.05:
        r = ROOT[bar % 4]; left = t1 - t; L = min(4 * B, left)
        if ch: put(choir([r + 24, r + 31, r + 36, r + 39], L + 0.2), t, 0.34 * ch)
        if bass:
            for b, d in [(0, 1.5), (1.5, 1.0), (2.5, 1.5)]:
                if b * B < left: put(sub(r + (12 if b == 2.5 and bar % 2 else 0), min(d * B, left - b * B)), t + b * B, 0.55 * bass)
        for q in range(16):
            x = q * B / 4
            if x >= left: break
            if drums:
                if q in (0, 6, 10): put(kick(), t + x, 0.7 * drums)
                if q in (4, 12): put(clap(), t + x, 0.42 * drums)
                if drums > 0.6 or q % 2 == 0: put(hat(), t + x, (0.22 if q % 2 else 0.3) * drums)
            m = MEL[(q + 16 * (bar % 2) * 0) % 16]
            if mel and m: put(bell(m + (0 if bar % 4 < 2 else (1 if bar % 4 == 2 else -2))), t + x, 0.2 * mel)
        t += 4 * B; bar += 1
part(0, at(4), 0.75, 0.8, 0.6)                              # otwarcie: od razu mocno
part(at(4), at(7), 0, 0, 0.7, 0.45)                         # kryształ i śmiech: cicho, groza
part(at(7), at(9), 0.7, 0.5, 0.9)                           # Kasjan, Król wstaje
part(at(9), at(11), 0.35, 0, 1.0)
#   11. „Ja nie, bo miałem nowe spodnie”: muzyka milknie
part(at(12), at(13), 0.8, 0.4, 0.8)
part(at(14), at(15), 0.8, 0, 1.0)
part(at(15), at(18), 0.3, 0.25, 0.7, 0.6)
part(at(18), at(19, 6), 0, 0, 1.0, 0.8)                     # oczy góry
part(at(19, 6), at(20), 1.0, 1.0, 1.0); part(at(20), at(21), 0.5, 0.4, 0.9)
part(at(21), at(24, 6) + 0.1, 1.0, 1.0, 1.0)                # walka
part(at(25), at(25, 2) - 0.12, 0, 0, 1.0)                   # cisza przed „Raz.”
part(at(26), at(28), 0, 0, 0.8, 0.5)
part(at(28), at(30), 0.75, 0.9, 0.5)                        # wyjście jak szef
part(at(30), total, 0, 0, 0.9, 0.6)
mus = mus[:N]; mus *= 1 / np.abs(mus).max(); mus = np.tanh(mus * 1.6)
fade = int(1.5 * SR); mus[-fade:] *= np.linspace(1, 0, fade) ** 1.5
# ---------------------------------------------------------------- miks
v = load(os.path.join(HERE, "audio", "narration.wav")); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v *= 0.22 / rms(v)
k = SR // 20; lev = np.sqrt(np.maximum(0, np.convolve(v ** 2, np.ones(k) / k, "same"))); talk = np.convolve(np.clip(lev / 0.1, 0, 1), np.ones(k * 4) / (k * 4), "same")
mus *= 0.22 / rms(mus) * 10 ** ((-10.0 - 5.0 * talk) / 20)
fx = np.zeros(N); files = {}
for s in J("sounds.json"):
    if s["type"] not in files: y = load(os.path.join(ST, "sfx", s["type"] + ".wav")); files[s["type"]] = y / np.abs(y).max()
    y = files[s["type"]]; i = int(s["t"] * SR); y = y[: N - i]; fx[i:i + len(y)] += y * 0.24 * 10 ** (s.get("gain", 0) / 20)
fx = np.tanh(fx / 0.5) * 0.5 * 10 ** (-3.5 * talk / 20); fx[-fade:] *= np.linspace(1, 0, fade)
mix = v + mus + fx; o = np.abs(mix) > 0.7; mix[o] = np.sign(mix[o]) * (0.7 + 0.26 * np.tanh((np.abs(mix[o]) - 0.7) / 0.26))
mix *= 0.85                                                 # zapas na szczyty po kompresji AAC
out = os.path.join(ST, "public", "audio", "zero.wav"); os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
m = talk > 0.8; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()))
print(f"{out}: {total:.2f} s; pod słowami: głos {db(v[m]):.1f}, muzyka {db(mus[m]):.1f}, efekty {db(fx[m]):.1f} dB")
