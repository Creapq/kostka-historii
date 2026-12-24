"""Muzyka i miks filmu „jutro”: zimowy phonk z tykaniem zegara (ElevenLabs Music, audio/muzyka) od klatki 0, 13 dB pod lektorem,
przy Zosi muzyka cichnie, pauza jak zatrzymana taśma, przed odkryciem tylko pomruk i bicie serca, pełna moc przy „mamy jutro”,
a na „od jutra…” muzyka się urywa. Wzór: projects/gwiazdka/dzwiek.py.
usage: python3 projects/jutro/dzwiek.py  (po build-video.ts)  -> public/audio/jutro.wav (stereo)"""
import json, os, wave, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", ".."); SR = 48000
J = lambda n: json.load(open(os.path.join(HERE, n), encoding="utf-8"))
W = J("words.json")["words"]; SH = J("final.json")["shots"]["shots"]; total = sum(s["frames"] for s in SH) / 30; N = int(total * SR); PAD = SR * 4
START, _f = {}, 0
for s in SH: START[s["id"][3:]] = _f / 30; _f += s["frames"]
LI, _i = [], 0
for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): LI.append(_i); _i += len(l.split())
at = lambda n, k=0: W[LI[n - 1] + k]["t"]
SOUNDS = J("sounds.json"); T = lambda d: np.arange(int(d * SR)) / SR
def load(p, ch=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float64) / 32768; return a if ch == 1 else a.reshape(-1, 2).T
rms = lambda x: np.sqrt((x[np.abs(x) > 1e-3] ** 2).mean()); norm = lambda y: y / np.abs(y).max()
def eq(y, g): s = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); return np.fft.irfft(s * g(f), len(y))
lp = lambda y, c: eq(y, lambda f: 1 / np.sqrt(1 + (f / c) ** 6))
sweep = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
def boom(): t = T(2.4); return norm(np.tanh(2.2 * sweep(30 + 62 * np.exp(-t / 0.22)) * np.exp(-t / 0.7)))
def bell(f0=880, d=3.0):                                      # dzwon: kilka niecałkowitych alikwot, długie wybrzmienie
    t = T(d); return norm(sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t / (d * k)) for m, a, k in [(0.5, 0.5, 0.5), (1, 1, 0.35), (2.4, 0.5, 0.2), (3.0, 0.35, 0.15), (4.5, 0.2, 0.1)]) * np.minimum(1, t / 0.004))
def riser(d):
    t = T(d); k = t / d; r = np.random.default_rng(3); n = r.standard_normal(len(t)); return norm(lp(n, 6000) * k ** 2 * 0.6 + sweep(110 * 2 ** (2.5 * k ** 1.5)) * k ** 2 * 0.5) * np.minimum(1, (d - t) / 0.02)
def drone(d, f=55): t = T(d); return norm(np.tanh(1.5 * (sweep(np.full(len(t), f)) + 0.5 * sweep(np.full(len(t), f * 1.5)))) * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.3))
dry = np.zeros((2, N + PAD))
def put(y, t, g, pan=0.0):
    i = int(t * SR); y = y[: max(0, dry.shape[1] - i)]; e = i + len(y); L, R = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414; dry[0, i:e] += y * g * L; dry[1, i:e] += y * g * R
TR = {n: load(os.path.join(HERE, "audio", "muzyka", n + ".mp3"), 2) for n in ("jutro_a", "tlo")}
for n, y in TR.items(): TR[n] = y / np.sqrt((y[:, 10 * SR:50 * SR] ** 2).mean()) * 0.2
def onset(y, a, b, k=0.5): m = np.abs(y[:, int(a * SR):int(b * SR)]).max(0); return a + int(np.argmax(m > k * m.max())) / SR
def seg(name, src, t0, t1, g=1.0, fi=0.012, fo=0.05, cut=None):
    y = TR[name]; i, n = int(src * SR), int((t1 - t0) * SR); x = np.take(y, np.arange(i, i + n) % (y.shape[1] - 3 * SR), axis=1).copy()
    if cut: x = np.stack([lp(c, cut) for c in x])
    a, b = max(1, int(fi * SR)), max(1, int(fo * SR)); x[:, :a] *= np.linspace(0, 1, a); x[:, -b:] *= np.linspace(1, 0, b) ** 1.3; p = int(t0 * SR); m = min(n, dry.shape[1] - p); dry[:, p:p + m] += x[:, :m] * g
# ---------------------------------------------------------------- przebieg
pz = START["pauza"]; back = START["pusteRece"]; cien = START["cien"]; det = START["detektyw"]; cisza = START["ide"]; huk = START["huk"]; koniec = at(20, 6)
A0 = onset(TR["jutro_a"], 0, 3)
seg("jutro_a", A0, 0, cien, 1.0, fo=0.4)                                         # phonk od pierwszej klatki
put(bell(988, 3.0), 0.0, 0.35, -0.2); put(boom(), 0.0, 0.85)                      # klatka 0: uderzenie promienia i dzwon zegara razem z obrazem
seg("tlo", 20, cien - 0.2, det, 0.75, fi=0.5, fo=0.05)                           # Zosia i lampiony: muzyka cichnie
seg("jutro_a", A0 + 20, det, pz, 1.0, fi=0.02, fo=0.02); put(riser(0.9), START["lup"] - 0.9, 0.3)   # detektyw: z powrotem pełny bit
seg("tlo", 40, pz + 0.35, back - 0.05, 0.7, fi=0.3, cut=700); put(riser(back - START["graj"]), START["graj"], 0.25)   # pauza: muzyka zza ściany
seg("jutro_a", A0 + 40, back, cisza, 1.0, fo=0.5); put(boom(), back, 0.75)          # po pauzie: wraca z uderzeniem
put(drone(huk - cisza + 0.3, 46), cisza, 0.3); put(riser(huk - at(17, 7)), at(17, 7), 0.3)   # spacer do Zosi i wyznanie: pomruk, muzyka milknie
for k in range(int((huk - cisza) / 0.75)): put(boom()[: int(0.35 * SR)], cisza + 0.2 + 0.75 * k, 0.22)   # bicie serca
seg("jutro_a", A0 + 50, huk, koniec - 0.02, 1.15, fi=0.01, fo=0.03); put(boom(), huk + (at(18, 3) - huk), 0.95)   # „huknie”: pełna moc
for k in range(12): put(bell(784 if k % 2 else 659, 1.2), at(18, 4) + 0.11 * k, 0.16, -0.5 + k / 11)   # dwanaście uderzeń zegara
mus = dry[:, :N].copy()
a0, n0 = int((pz - 0.05) * SR), int(0.45 * SR); u = np.arange(n0) / n0; src = a0 + n0 * (u - u ** 2 / 2)   # pauza: zatrzymana taśma
for c in (0, 1): mus[c, a0:a0 + n0] = np.interp(src, np.arange(a0, a0 + n0), mus[c, a0:a0 + n0]) * (1 - u ** 4)
mus[:, a0 + n0:int((pz + 0.35) * SR)] = 0
mus = np.tanh(mus * 1.4) / 1.4
# ---------------------------------------------------------------- lektor i głośność muzyki (13 dB pod głosem)
v = load(os.path.join(HERE, "audio", "narration.wav")); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v *= 0.22 / rms(v)
def smooth(x, d): k = int(d * SR) | 1; c = np.cumsum(np.pad(x, (k // 2 + 1, k // 2), mode="edge")); return (c[k:] - c[:-k]) / k
speech = np.zeros(N)
for w in W: speech[max(0, int((w["t"] - 0.12) * SR)): int((w["end"] + 0.45) * SR)] = 1
free = np.clip(smooth(1 - speech, 0.24), 0, 1)
mus *= 0.22 / np.sqrt((mus[:, int(2 * SR):int(pz * SR)] ** 2).mean())
mus *= 10 ** ((-13.0 * (1 - free) - 3.0 * free) / 20)
# ---------------------------------------------------------------- efekty z sounds.json (build-video + własne w ujęciach)
fx = np.zeros(N + PAD); files = {}
for s in SOUNDS:
    p = os.path.join(ST, "sfx", s["type"] + ".wav")
    if not os.path.exists(p): print("brak dźwięku", s["type"]); continue
    if s["type"] not in files: files[s["type"]] = norm(load(p))
    y = files[s["type"]]
    if s.get("dur"): y = y[: int(s["dur"] * SR)]
    if s["t"] < pz < s["t"] + len(y) / SR: y = y[: int((pz - s["t"]) * SR)].copy(); z = min(len(y), int(0.12 * SR)); y[-z:] *= np.linspace(1, 0, z)   # na pauzie efekty też się urywają
    i = int(s["t"] * SR); y = y[: max(0, len(fx) - i)]; fx[i:i + len(y)] += y * 0.22 * 10 ** (s.get("gain", 0) / 20)
talk = smooth(np.clip(np.abs(v) / 0.1, 0, 1), 0.2)
fxs = np.tanh(fx[:N] / 0.6) * 0.6 * 10 ** (-(4.5 * talk) / 20); fxs = np.stack([fxs, fxs])
fade = int(1.4 * SR); fo = np.linspace(1, 0, fade) ** 1.4; mus[:, -fade:] *= fo; fxs[:, -fade:] *= fo
mix = v + mus + fxs; o = np.abs(mix) > 0.66; mix[o] = np.sign(mix[o]) * (0.66 + 0.30 * np.tanh((np.abs(mix[o]) - 0.66) / 0.30)); mix *= 0.88
out = os.path.join(ST, "public", "audio", "jutro.wav"); os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T * 32767).astype("<i2").tobytes())
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); m = talk > 0.8
print(f"{out}: {total:.2f} s, szczyt {np.abs(mix).max():.2f}; pod słowami: głos {db(v[m]):.1f}, muzyka {db(mus[:, m]):.1f}, efekty {db(fxs[:, m]):.1f} dB")
print("pierwsze 3 s:", sorted({s['type'] for s in SOUNDS if s['t'] < 3}))
