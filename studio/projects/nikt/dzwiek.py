"""Muzyka i miks filmu „nikt”: prawdziwy phonk (ElevenLabs Music, audio/muzyka) cicho pod lektorem, bliżej głosu w walkach, pełną mocą w ciosach bez słów.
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
# ---------------------------------------------------------------- phonk (ElevenLabs Music, opis w muzyka.json)
def stereo(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(raw, np.int16).reshape(-1, 2).T / 32768
def phone(y):                                                 # mniej samego dołu, więcej dzwonka i werbla: w głośniku telefonu bas poniżej 100 Hz znika
    return np.stack([eq(c, lambda f: 10 ** ((-5.0 / (1 + (f / 95) ** 4) + 6.0 * np.exp(-((np.log2(np.maximum(f, 20) / 1500)) / 1.9) ** 2)) / 20)) for c in y])
TR = {}
for name in ("walka_a", "walka_b", "tlo"): y = phone(stereo(os.path.join(HERE, "audio", "muzyka", name + ".mp3"))); TR[name] = y / np.sqrt((y[:, 15 * SR:60 * SR] ** 2).mean()) * 0.2
def onset(y, a, b, k=0.5):                                    # pierwsze mocne uderzenie w odcinku (a, b) utworu
    m = np.abs(y[:, int(a * SR):int(b * SR)]).max(0); return a + int(np.argmax(m > k * m.max())) / SR
def seg(name, src, t0, t1, g=1.0, fi=0.012, fo=0.05, cut=None):
    """kawałek utworu od sekundy src, zagrany w filmie od t0 do t1; cut = filtr dolnoprzepustowy (muzyka „zza ściany”)"""
    y = TR[name]; i, n = int(src * SR), int((t1 - t0) * SR); x = np.take(y, np.arange(i, i + n) % (y.shape[1] - 3 * SR), axis=1).copy()
    if cut: x = np.stack([lp(c, cut) for c in x])
    a, b = max(1, int(fi * SR)), max(1, int(fo * SR)); x[:, :a] *= np.linspace(0, 1, a); x[:, -b:] *= np.linspace(1, 0, b) ** 1.3; p = int(t0 * SR); m = min(n, dry.shape[1] - p); dry[:, p:p + m] += x[:, :m] * g
def beats(t0, t1, step, g):                                   # bicie serca w zwolnieniu
    t = t0
    while t < t1 - 0.1: put(taiko(52), t, g, 0, 0.6); put(taiko(48), t + 0.2, g * 0.7, 0, 0.6); t += step
# ---------------------------------------------------------------- przebieg
h1 = next(s["t"] for s in hits if s["t"] > at(10) - 0.5)       # pierwszy cios
hk = next(s["t"] for s in hits if s["t"] > at(20, 0) + 1)      # Król trafia
hs = at(24, 5) + 0.0; stop = next(s["t"] for s in SOUNDS if s["type"] == "wiatr" and s["t"] > sh("przedNosem") + 0.1)   # pięść staje
pz = sh("pauza"); eyes = sh("oczyZiemi"); slow = sh("zwolnienie"); boss = at(27, 5)
A0 = onset(TR["walka_a"], 0, 3); B0 = onset(TR["walka_b"], 4, 11, 0.8); BA, BB = 240 / 147, 240 / 132     # początek i długość taktu
seg("walka_a", A0, 0, at(7), 0.9, fo=0.3)                      # phonk od pierwszej klatki
seg("tlo", 24, at(7) - 0.2, at(9), 1.0, fi=0.3, fo=0.2)        # Nikt wstaje: ciemno
seg("walka_b", B0, at(9), slow, 1.0, fo=0.08)                  # mój potwór rusza
seg("walka_b", B0 + BB, slow, h1 - 0.1, 0.8, cut=260); beats(slow + 0.1, h1, 0.62, 0.35); put(riser(h1 - slow - 0.12), slow, 0.28, 0, 0.3)   # zwolnienie: muzyka jak spod wody
seg("walka_a", A0 + 8 * BA, h1, at(14), 1.1, fo=0.25)          # pierwszy cios = drop
seg("tlo", 40, at(14) - 0.15, pz, 1.0, fi=0.2)
seg("tlo", 40 + pz - at(14), pz + 0.4, at(16, 13), 0.8, fi=0.2, cut=700); put(riser(at(17) - at(16, 13)), at(16, 13), 0.25, 0, 0.3)   # pauza: phonk zza ściany
seg("walka_b", B0 + 4 * BB, at(17), at(20) - 0.05, 0.95, fo=0.1)
seg("walka_a", A0 + 24 * BA, at(20) - 0.02, at(22) - 0.25, 1.1, fo=0.05)       # trzy sekundy Króla
beats(at(23), at(24), 0.85, 0.4)                               # „Mnie wystarczyły” w ciszy, potem tylko serce
seg("walka_a", A0 + 8 * BA, at(24), stop, 1.1); put(riser(stop - at(24)), at(24), 0.3, 0, 0.3)
#   pięść staje przed nosem: kompletna cisza, tylko wiatr
seg("tlo", 60, at(25), boss, 0.7, fi=0.8, cut=900); put(riser(boss - at(27)), at(27), 0.25, 0, 0.4)
seg("walka_a", A0 + 32 * BA, boss, at(30) - 0.05, 1.0, fo=0.4)  # wypluwa wszystko i wychodzi jak szef
seg("tlo", 70, at(30) - 0.1, eyes, 0.9, fi=0.3, fo=0.1); put(riser(eyes - at(31)), at(31), 0.3, 0, 0.4)
put(boom(), eyes, 0.7, 0, 0.3); seg("walka_b", B0, eyes, total + 1.0, 1.1)
# ---------------------------------------------------------------- pogłos hali i sklejenie muzyki
def reverb(x, d, seed):
    n = int(d * SR); r = np.random.default_rng(seed); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (d / 5.5)); ir = lp(hp(ir, 180), 5500); ir /= np.sqrt((ir ** 2).sum()); L = 1 << int(np.ceil(np.log2(len(x) + n))); return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
mus = np.stack([dry[c] + 0.7 * reverb(wet[c], 2.4, 21 + c) for c in (0, 1)])[:, :N]
i0, i1 = int(stop * SR), int(at(25) * SR); g = np.ones(N); g[i0:i1] = 0; k = int(0.03 * SR); g[i0 - k:i0] = np.linspace(1, 0, k); mus *= g   # twarde cięcie w ciszę, bez ogona pogłosu
a0, n0 = int((pz - 0.1) * SR), int(0.45 * SR); u = np.arange(n0) / n0; src = a0 + n0 * (u - u ** 2 / 2)   # muzyka staje jak zatrzymana taśma
for c in (0, 1): mus[c, a0:a0 + n0] = np.interp(src, np.arange(a0, a0 + n0), mus[c, a0:a0 + n0]) * (1 - u ** 4)
mus = np.tanh(mus * 1.4) / 1.4
# ---------------------------------------------------------------- lektor i głośność muzyki
v = load(os.path.join(HERE, "audio", "narration.wav")); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v *= 0.22 / rms(v)
def smooth(x, d): k = int(d * SR) | 1; c = np.cumsum(np.pad(x, (k // 2 + 1, k // 2), mode="edge")); return (c[k:] - c[:-k]) / k
talk = smooth(np.clip(np.sqrt(np.maximum(0, smooth(v ** 2, 0.05))) / 0.1, 0, 1), 0.2)
speech = np.zeros(N)                                          # zdania z marginesem: między słowami muzyka nie podskakuje
for w in W: speech[max(0, int((w["t"] - 0.12) * SR)): int((w["end"] + 0.45) * SR)] = 1
free = np.clip(smooth(1 - speech, 0.24), 0, 1)                # 1 = scena bez lektora
loud = 0.22 / np.sqrt((mus[:, int(h1 * SR): int(at(14) * SR)] ** 2).mean()); mus *= loud
war = np.zeros(N)
for a, b in ((at(9, 8), at(14)), (at(20), at(22)), (boss, at(30)), (0, at(2))): war[int(a * SR):int(b * SR)] = 1     # w walkach phonk bliżej głosu
mus *= 10 ** ((-12.0 + 3.5 * smooth(war, 0.3) - 1.5 * talk) * (1 - free) / 20) * 10 ** (-1.5 * free / 20)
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
