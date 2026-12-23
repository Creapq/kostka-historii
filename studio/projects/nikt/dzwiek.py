"""Muzyka i miks filmu „nikt”: phonk cicho pod lektorem, w walkach bez słów kinowa wersja pełną mocą. Wszystko składane kodem, bez cudzych nagrań.
usage: python3 projects/nikt/dzwiek.py  (po build-video.ts)  -> public/audio/nikt.wav (stereo)"""
import json, os, sys, wave, subprocess
from functools import lru_cache
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", ".."); sys.path.insert(0, HERE)
from efekty import band, sat, sweep, T, tail, SR
J = lambda n: json.load(open(os.path.join(HERE, n), encoding="utf-8"))
W = J("words.json")["words"]; SH = J("final.json")["shots"]["shots"]; total = sum(s["frames"] for s in SH) / 30; N = int(total * SR); PAD = SR * 4
START, _f = {}, 0
for s in SH: START[s["id"][3:]] = _f / 30; _f += s["frames"]
LI, _i = [], 0
for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): LI.append(_i); _i += len(l.split())
at = lambda n, k=0: W[LI[n - 1] + k]["t"]; end = lambda n: W[(LI[n] if n < len(LI) else len(W)) - 1]["end"]
sh = lambda name: START[name]
SOUNDS = J("sounds.json"); hits = [s for s in SOUNDS if s["type"] == "cios" and s.get("gain", 0) >= 5]
def load(p):
    try: raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    except FileNotFoundError:
        import imageio_ffmpeg
        raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
rms = lambda x: np.sqrt((x[np.abs(x) > 1e-3] ** 2).mean()); norm = lambda y: y / np.abs(y).max(); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def eq(y, g): s = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); return np.fft.irfft(s * g(f), len(y))
lp = lambda y, c: eq(y, lambda f: 1 / np.sqrt(1 + (f / c) ** 6)); hp = lambda y, c: eq(y, lambda f: 1 / np.sqrt(1 + (c / np.maximum(f, 1)) ** 6))
def saws(m, d, n, spread, seed=1):
    t = T(d); r = np.random.default_rng(seed + int(m)); return sum(2 * ((hz(m) * (1 + r.uniform(-spread, spread)) * t + r.uniform()) % 1) - 1 for _ in range(n)) / n
# ---------------------------------------------------------------- instrumenty
@lru_cache(None)
def kick(): t = T(0.45); return norm(sat(sweep(47 + 170 * np.exp(-t / 0.028)) * np.exp(-t / 0.17), 2.4) + band(len(t), 1500, 6000) * np.exp(-t / 0.006) * 0.35)
@lru_cache(None)
def snare(): t = T(0.45); return norm(band(len(t), 900, 5000) * (np.exp(-t / 0.09) + 0.6 * np.exp(-np.abs(t - 0.016) / 0.005)) + sweep(185 + 60 * np.exp(-t / 0.02)) * np.exp(-t / 0.07) * 0.6)
@lru_cache(None)
def hat(o): t = T(0.3); return band(len(t), 7500, 15000) * np.exp(-t / (0.11 if o else 0.03))
@lru_cache(None)
def bell(m):                                                 # krowi dzwonek z przesterem
    t = T(0.5); f = hz(m); y = np.sign(np.sin(2 * np.pi * f * t)) + 0.8 * np.sign(np.sin(2 * np.pi * f * 1.503 * t)); return norm(hp(sat(y * np.exp(-t / 0.13), 1.4), 350))
@lru_cache(None)
def b808(m, d, drive): t = T(d); y = np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 0.6 * np.exp(-t / 0.03))) / SR); return lp(sat(y * np.minimum(1, (d - t) / 0.04) * np.exp(-t / (d * 1.1)), drive), 2600)
@lru_cache(None)
def choir(ms, d):
    y = sum(saws(m, d, 4, 0.005, 3) for m in ms); t = T(d)
    y = eq(y, lambda f: np.exp(-((f - 520) / 200) ** 2) + 0.55 * np.exp(-((f - 900) / 220) ** 2) + 0.14 * np.exp(-((f - 2600) / 400) ** 2) + 0.3 * np.exp(-(f / 260) ** 2)); return norm(y) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.25)
@lru_cache(None)
def brass(ms, d, bright):                                    # sekcja blach: ostry atak, otwierający się filtr
    t = T(d); y = sum(saws(m, d, 5, 0.006, 7) for m in ms); k = np.minimum(1, t / 0.05) * np.exp(-t / (d * 0.45)); return norm(sat(norm(lp(y, 420)) * (1 - k) + norm(lp(y, bright)) * k, 1.7)) * np.minimum(1, t / 0.012) * np.minimum(1, (d - t) / 0.12) * np.exp(-t / (d * 1.2))
@lru_cache(None)
def braam():                                                 # wielki, zwiastunowy cios blach
    d = 3.2; t = T(d); y = sum(saws(m, d, 6, 0.007, 5) * g for m, g in [(28, 1), (40, 1), (47, 0.7), (52, 0.6), (53, 0.35)]); k = np.exp(-t / 0.7); return norm(sat(norm(lp(y, 300)) * (1 - k) + norm(lp(y, 2600)) * k, 2.6) + 0.5 * sweep(41.2 + 25 * np.exp(-t / 0.1))) * np.minimum(1, t / 0.02) * np.clip((d - t) / 1.8, 0, 1)
@lru_cache(None)
def string(m): t = T(0.24); return norm(lp(saws(m, 0.24, 6, 0.006, 9), 3600)) * np.minimum(1, t / 0.008) * np.exp(-t / 0.075)
@lru_cache(None)
def taiko(f): t = T(1.0); return norm(sat(sweep(f + f * 0.9 * np.exp(-t / 0.035)) * np.exp(-t / 0.24), 1.7) + band(len(t), 180, 1400) * np.exp(-t / 0.035) * 0.7)
@lru_cache(None)
def boom(): t = T(2.6); return norm(sat(sweep(30 + 62 * np.exp(-t / 0.22)) * np.exp(-t / 0.75), 2.2) + band(len(t), 60, 320) * np.exp(-t / 0.35) * 0.6)
@lru_cache(None)
def crash(): t = T(2.6); return band(len(t), 3500, 13000) * np.exp(-t / 0.75)
def riser(d):
    t = T(d); k = t / d; return norm(band(len(t), 500, 2400) * k ** 2 * 0.5 + band(len(t), 3000, 12000) * k ** 3 * 0.8 + norm(sweep(110 * 2 ** (2.5 * k ** 1.5)) + sweep(111.3 * 2 ** (2.52 * k ** 1.5))) * k ** 2 * 0.5) * np.minimum(1, (d - t) / 0.02)
def subdrop(d): t = T(d); return sat(sweep(95 * np.exp(-t / d * 1.4)) * np.exp(-t / (d * 0.7)), 1.8)
# ---------------------------------------------------------------- szyny: stereo na sucho i wysyłka na pogłos
dry = np.zeros((2, N + PAD)); wet = np.zeros((2, N + PAD))
def put(y, t, g, pan=0.0, rev=0.0):
    i = int(t * SR); y = y[: max(0, dry.shape[1] - i)]; e = i + len(y); L, R = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    dry[0, i:e] += y * g * L; dry[1, i:e] += y * g * R
    if rev: wet[0, i:e] += y * g * rev * L; wet[1, i:e] += y * g * rev * R
ROOT = [28, 28, 31, 26, 28, 28, 33, 29]                       # e, e, g, d, e, e, a, f (własna linia)
RIFF = [[76, None, None, 76, 79, None, 76, None, 74, None, 71, None, 74, None, 76, None], [76, None, None, 76, 81, None, 79, None, 77, None, 76, None, 74, None, 71, None]]
OST = [0, 0, 12, 0, 1, 0, 12, 0, 0, 0, 12, 0, 7, 0, 3, 1]     # smyczkowe ostinato szesnastkami
def part(t0, t1, drums=0, mel=0, ch=0, bass=0, epic=0, first=0):
    """Fragment od t0 do t1. Tempo dociąga się do pełnych taktów (ok. 140 BPM), więc zmiana części zawsze wypada na raz."""
    bars = max(0.5, round((t1 - t0) / (240 / 140) * 2) / 2); B = (t1 - t0) / bars / 4
    for k in range(int(np.ceil(bars))):
        bar = k + first; t = t0 + k * 4 * B; left = t1 - t; r = ROOT[bar % 8]; L = round(min(4 * B, left), 3)
        if ch: put(choir((r + 24, r + 31, r + 36, r + 39), L + 0.2), t, 0.30 * ch, 0, 0.6)
        if bass:
            for b, d, o in [(0, 1.45, 0), (1.5, 0.95, 0), (2.5, 1.0, 12 if bar % 2 else 0), (3.5, 0.48, -2 if bar % 4 == 3 else 0)]:
                if b * B < left - 0.02: put(b808(r + o, round(min(d * B, left - b * B), 3), 2.8 if epic < 0.5 else 3.6), t + b * B, 0.5 * bass)
        if epic:
            for b, d in [(0, 1.3), (1.5, 0.5), (2.5, 1.3)]:
                if b * B < left - 0.02: put(brass((r + 12, r + 19, r + 24, r + 31, r + 36), round(d * B, 3), 3000), t + b * B, 0.30 * epic, 0, 0.5)
            if bar % 4 == 0: put(crash(), t, 0.22 * epic, 0.2, 0.3)
        for q in range(16):
            x = q * B / 4
            if x >= left - 0.02: break
            fill = q >= 12 and (bar % 4 == 3 or left <= 4 * B + 0.01)
            if drums:
                if q in ((0, 3, 6, 10) if epic else (0, 6, 10)): put(kick(), t + x, 0.62 * drums)
                if q in (4, 12): put(snare(), t + x, 0.42 * drums, 0, 0.35)
                if drums > 0.6 or q % 2 == 0: put(hat(q % 8 == 6), t + x, (0.10 if q % 2 else 0.16) * drums, 0.35 if q % 4 < 2 else -0.35)
                if drums > 0.6 and q in (7, 15): put(hat(0), t + x + B / 8, 0.12 * drums, -0.3)
            if epic:
                if q in (0, 3, 6, 8, 11, 14) or fill: put(taiko(62 if q % 8 == 0 else 88 if q % 2 else 74), t + x, (0.42 if q % 8 == 0 else 0.28) * epic * (0.7 + 0.1 * (q - 12) if fill else 1), 0.5 if q % 4 == 3 else -0.4 if q % 4 == 2 else 0, 0.45)
                put(string(r + 36 + OST[q]), t + x, (0.24 if q % 4 == 0 else 0.16) * epic, -0.55, 0.3); put(string(r + 48 + OST[q]), t + x, 0.10 * epic, 0.55, 0.3)
            m = RIFF[bar % 2][q]
            if mel and m: put(bell(m), t + x, 0.17 * mel, 0.15 if q % 4 else -0.1, 0.25); epic and put(bell(m - 12), t + x, 0.10 * mel, -0.3, 0.2)
def beats(t0, t1, step, g):                                   # bicie serca w zwolnieniu
    t = t0
    while t < t1 - 0.1: put(taiko(52), t, g, 0, 0.6); put(taiko(48), t + 0.2, g * 0.7, 0, 0.6); t += step
# ---------------------------------------------------------------- przebieg
h1 = next(s["t"] for s in hits if s["t"] > at(10) - 0.5)       # pierwszy cios
hk = next(s["t"] for s in hits if s["t"] > at(20, 0) + 1)      # Król trafia
hs = at(24, 5) + 0.0; stop = next(s["t"] for s in SOUNDS if s["type"] == "wiatr" and s["t"] > sh("przedNosem") + 0.1)   # pięść staje
put(braam(), 0, 0.55, 0, 0.6); part(0, at(3), 0.8, 0.9, 0.5, 0.9)
part(at(3), at(6), 0.7, 0.55, 0.4, 0.8, first=2)
part(at(6), at(7), 0, 0, 0.7, 0.4)
put(braam(), at(7), 0.75, 0, 0.7); part(at(7), at(8), 0, 0, 1.0, 0.6); put(braam(), at(7) + 1.9, 0.6, 0, 0.7)
part(at(8), at(9), 0.7, 0.5, 0.9, 0.9)
part(at(9), sh("skok"), 0.9, 0.7, 0.8, 1.0, 0.75)              # mój potwór rusza
part(sh("skok"), sh("zwolnienie"), 1.0, 1.0, 1.0, 1.0, 1.0, first=2)
put(subdrop(1.6), sh("zwolnienie"), 0.6, 0, 0.4); beats(sh("zwolnienie") + 0.1, h1, 0.62, 0.5); put(riser(h1 - sh("zwolnienie") - 0.12), sh("zwolnienie"), 0.42, 0, 0.3)
part(h1, at(11), 1.0, 1.0, 0.8, 1.0, 1.0)                      # pierwszy cios: pełne wejście
put(braam(), at(11), 0.8, 0, 0.7)
part(end(11) + 0.15, sh("laduje"), 1.0, 1.0, 1.0, 1.0, 1.0, first=4)             # duża walka
put(riser(sh("strzelaja") - sh("laduje")), sh("laduje"), 0.45, 0, 0.3); part(sh("laduje"), sh("strzelaja"), 0.5, 0, 1.0, 0.8, 0.5)
put(braam(), sh("strzelaja"), 0.7, 0, 0.6); part(sh("strzelaja"), at(12), 1.05, 1.1, 1.1, 1.05, 1.15)
part(at(12), at(14), 0.7, 0.4, 1.0, 0.9, 0.3)
part(at(14), at(15), 0.4, 0, 1.0, 0.7)
put(braam(), at(15) + 1.2, 0.5, 0, 0.7); part(at(15), at(16, 5), 0, 0, 0.9, 0.4)
pz = sh("pauza"); part(pz + 0.35, at(16, 13), 0.4, 0.45, 0, 0.5)     # pauza: świat staje, zostaje sam lekki phonk
put(riser(at(17) - at(16, 13)), at(16, 13), 0.4, 0, 0.3)
part(at(17), at(19), 0.9, 0.9, 0.6, 1.0)                       # Kasjan biegnie
part(at(19), at(20), 0.3, 0, 0.6, 0.5); put(riser(hk - at(19)), at(19), 0.35, 0, 0.3)
part(at(20), hk, 0.8, 0, 1.0, 0.9, 0.8)
part(hk, at(21), 1.1, 1.1, 1.1, 1.05, 1.2)                     # trzy sekundy Króla
put(braam(), at(21), 0.55, 0, 0.7); part(at(21), at(22), 0, 0, 0.8, 0.5)
beats(at(23), at(24), 0.85, 0.5); part(at(23), at(24), 0, 0, 0.5, 0.3)   # „Mnie wystarczyły” zostaje w ciszy, potem tylko serce
part(at(24), stop, 0.9, 0, 1.1, 1.0, 1.1); put(riser(stop - at(24)), at(24), 0.5, 0, 0.3)
#   pięść staje przed nosem: kompletna cisza, tylko wiatr
part(at(25), at(27), 0, 0, 0.5, 0.25)
part(at(27), at(27, 5), 0, 0, 0.9, 0.5); put(riser(at(27, 5) - at(27)), at(27), 0.4, 0, 0.4)
put(braam(), at(27, 5), 0.6, 0, 0.6); part(at(27, 5), at(29), 1.0, 0.9, 0.9, 1.0, 0.7)
part(at(29), at(30) - 0.02, 1.0, 1.2, 0.8, 1.0, 0.8)            # wyjście jak szef
part(at(30), at(31), 0, 0, 0.8, 0.4)
for k in range(3): put(taiko(50), at(31, k), 0.7 + 0.1 * k, 0, 0.7)
part(at(31), at(32), 0, 0, 1.0, 0.5); put(riser(sh("oczyZiemi") - at(31)), at(31), 0.45, 0, 0.4)
put(braam(), sh("oczyZiemi"), 1.0, 0, 0.7); put(boom(), sh("oczyZiemi"), 0.8, 0, 0.3); part(sh("oczyZiemi"), total + 1.5, 0, 0, 1.0, 0.6)
# ---------------------------------------------------------------- pogłos hali i sklejenie muzyki
def reverb(x, d, seed):
    n = int(d * SR); r = np.random.default_rng(seed); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (d / 5.5)); ir = lp(hp(ir, 180), 5500); ir /= np.sqrt((ir ** 2).sum()); L = 1 << int(np.ceil(np.log2(len(x) + n))); return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
mus = np.stack([dry[c] + 0.7 * reverb(wet[c], 2.4, 21 + c) for c in (0, 1)])[:, :N]
i0, i1 = int(stop * SR), int(at(25) * SR); g = np.ones(N); g[i0:i1] = 0; k = int(0.03 * SR); g[i0 - k:i0] = np.linspace(1, 0, k); mus *= g   # twarde cięcie w ciszę, bez ogona pogłosu
a0, n0 = int((pz - 0.1) * SR), int(0.45 * SR); u = np.arange(n0) / n0; src = a0 + n0 * (u - u ** 2 / 2)   # muzyka staje jak zatrzymana taśma
for c in (0, 1): mus[c, a0:a0 + n0] = np.interp(src, np.arange(a0, a0 + n0), mus[c, a0:a0 + n0]) * (1 - u ** 4)
mus /= 1.6; mus = np.tanh(mus * 1.15) / np.tanh(1.15)
# ---------------------------------------------------------------- lektor i głośność muzyki
v = load(os.path.join(HERE, "audio", "narration.wav")); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v *= 0.22 / rms(v)
def smooth(x, d): k = int(d * SR) | 1; c = np.cumsum(np.pad(x, (k // 2 + 1, k // 2), mode="edge")); return (c[k:] - c[:-k]) / k
talk = smooth(np.clip(np.sqrt(np.maximum(0, smooth(v ** 2, 0.05))) / 0.1, 0, 1), 0.2)
speech = np.zeros(N)                                          # zdania z marginesem: między słowami muzyka nie podskakuje
for w in W: speech[max(0, int((w["t"] - 0.12) * SR)): int((w["end"] + 0.45) * SR)] = 1
free = np.clip(smooth(1 - speech, 0.24), 0, 1)                # 1 = scena bez lektora
loud = 0.22 / np.sqrt((mus[:, int(sh("strzelaja") * SR): int(at(12) * SR)] ** 2).mean()); mus *= loud
mus *= 10 ** ((-9.5 - 2.5 * talk) * (1 - free) / 20) * 10 ** (-1.0 * free / 20)
# ---------------------------------------------------------------- efekty: warstwy, przestrzeń, ugięcie muzyki pod ciosem
fx = np.zeros(N + PAD); space = np.zeros(N + PAD); duck = np.ones(N); files = {}
def add(bus, y, t, g): i = int(t * SR); y = y[: max(0, len(bus) - i)]; bus[i:i + len(y)] += y * g
for s in SOUNDS:
    if s["type"] not in files: files[s["type"]] = norm(load(os.path.join(ST, "sfx", s["type"] + ".wav")))
    y = files[s["type"]]
    if s["t"] < pz < s["t"] + len(y) / SR: y = y[: int((pz - s["t"]) * SR)].copy(); z = min(len(y), int(0.12 * SR)); y[-z:] *= np.linspace(1, 0, z)   # na pauzie efekty też się urywają
    g = 0.22 * 10 ** (s.get("gain", 0) / 20); add(fx, y, s["t"], g)
    if s["type"] in ("cios", "ryk_nikt", "ryk_gora", "ryk_krol", "promien", "grzmot", "trzask", "lup"): add(space, y, s["t"], g * 0.5)
for s in hits:                                                # każdy cios olbrzyma: bas, trzask, chwila ugięcia muzyki
    k = 10 ** ((s["gain"] - 9) / 20); add(fx, boom(), s["t"], 0.62 * k); add(fx, crash()[: SR], s["t"], 0.10 * k)
    n = int(0.55 * SR); i = int(s["t"] * SR); q = np.arange(n) / n; m = min(n, N - i); duck[i:i + m] = np.minimum(duck[i:i + m], (0.32 + 0.68 * q ** 1.4)[:m])
fxs = np.stack([fx + 0.5 * reverb(space, 3.0, 31 + c) for c in (0, 1)])[:, :N]
fxs = np.tanh(fxs / 0.62) * 0.62 * 10 ** (-(4.5 * talk + 1.5 * (1 - free)) / 20)
q0 = int((stop + 0.05) * SR); q1 = int((at(25) - 0.1) * SR); ramp = np.exp(-np.arange(q1 - q0) / SR / 0.25) * 0.75 + 0.25; fxs[:, q0:q1] *= ramp   # pogłos też gaśnie w ciszy
mus *= duck; fade = int(1.6 * SR); fo = np.linspace(1, 0, fade) ** 1.4; mus[:, -fade:] *= fo; fxs[:, -fade:] *= fo
mix = v + mus + fxs; o = np.abs(mix) > 0.66; mix[o] = np.sign(mix[o]) * (0.66 + 0.30 * np.tanh((np.abs(mix[o]) - 0.66) / 0.30)); mix *= 0.88   # zapas na szczyty po AAC
out = os.path.join(ST, "public", "audio", "nikt.wav"); os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T * 32767).astype("<i2").tobytes())
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); m = talk > 0.8; fr = free > 0.95
print(f"{out}: {total:.2f} s, szczyt {np.abs(mix).max():.2f}\npod słowami: głos {db(v[m]):.1f}, muzyka {db(mus[:, m]):.1f}, efekty {db(fxs[:, m]):.1f} dB\nbez słów ({fr.sum() / SR:.1f} s): muzyka {db(mus[:, fr]):.1f}, efekty {db(fxs[:, fr]):.1f}, razem {db(mix[:, fr]):.1f} dB")
if os.environ.get("PO_KOLEI"):
    for name, a in list(START.items()): b = a + 1; q = slice(int(a * SR), int(min(b, total) * SR)); print(f"{a:6.1f} {name:14s} głos {db(v[q]):6.1f} muzyka {db(mus[:, q]):6.1f} efekty {db(fxs[:, q]):6.1f} razem {db(mix[:, q]):6.1f}")
