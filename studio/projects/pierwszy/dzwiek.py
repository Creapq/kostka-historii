"""Muzyka i miks filmu „pierwszy”: prawdziwy phonk (ElevenLabs Music, audio/muzyka) cicho pod lektorem, bliżej głosu w walkach, pełną mocą w ciosach bez słów.
usage: python3 projects/pierwszy/dzwiek.py  (po build-video.ts)  -> public/audio/pierwszy.wav (stereo)"""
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
first_hit = lambda t: next(s["t"] for s in hits if s["t"] > t)
oko = [s["t"] for s in SOUNDS if s["type"] == "oko"]          # księżyc otwiera oko, mruga i otwiera drugi raz
hand = first_hit(sh("reka") - 0.05); flick = first_hit(sh("pstryk") + 0.1); burp = sh("bek"); three = sh("trojca"); sky = first_hit(sh("ciosNieba") + 0.05)
pz = sh("pauza"); shot = sh("strzal"); space_ = sh("zKsiezyca"); boomT = sh("wybuch"); wanna = sh("dalejWanna"); two = at(20)
CISZA = [(two, at(21)), (at(22) + 0.05, shot), (at(24), at(24, 4)), (sh("mowiZero") - 0.05, at(25, 3)), (at(29) - 0.1, oko[0])]   # tu muzyka milknie całkiem
A0 = onset(TR["walka_a"], 0, 3); B0 = onset(TR["walka_b"], 4, 11, 0.8); BA, BB = 240 / 147, 240 / 132     # początek i długość taktu
rise = lambda a, b, g=0.3: put(riser(b - a), a, g, 0, 0.3)
seg("walka_a", A0, 0, at(4), 1.0, fo=0.2)                      # phonk od pierwszej klatki
seg("tlo", 24, at(4) - 0.15, hand, 1.0, fi=0.2); rise(at(6, 5), hand)
seg("walka_b", B0, hand, at(10), 1.05, fo=0.15)                # ręka spod ziemi = drop
seg("tlo", 40, at(10) - 0.1, flick, 0.9, fi=0.2); rise(at(10, 4), flick)
seg("walka_a", A0 + 8 * BA, flick, at(12) - 0.02, 1.1, fo=0.08)  # pstryk
seg("walka_b", B0 + 2 * BB, at(12), burp - 0.12, 0.85, fo=0.05); put(boom(), burp, 0.6, 0, 0.4)
seg("tlo", 52, at(13), pz, 1.0, fi=0.1); rise(at(13), sh("piesc"), 0.25)
seg("tlo", 52 + pz - at(13), pz + 0.4, sh("graj"), 0.8, fi=0.2, cut=700); rise(sh("graj"), at(15), 0.28)   # pauza: phonk zza ściany
seg("walka_b", B0 + 4 * BB, at(15), at(17), 1.0)
seg("walka_b", B0 + 4 * BB + at(17) - at(15), at(17), three - 0.06, 1.0, fo=0.04); rise(at(17), three, 0.4)   # z trzech jeden
put(subdrop(1.8), three, 0.8, 0, 0.3); seg("walka_a", A0 + 16 * BA, three, sh("cierpliwosc"), 1.15, fo=0.1)
seg("tlo", 60, sh("cierpliwosc") - 0.05, at(19), 0.9, cut=500); rise(sh("cierpliwosc"), sky, 0.35)
seg("walka_a", A0 + 24 * BA, sky, wanna, 1.15)                 # najcięższa walka
seg("walka_a", A0 + 24 * BA + wanna - sky, wanna, two, 0.9, cut=380, fo=0.03)   # burmistrz w wannie: bitwa słyszana spod wody
seg("tlo", 66, at(21), at(22), 1.0, fi=0.1); rise(at(21), at(22) + 0.05, 0.4)
put(subdrop(2.2), shot, 0.9, 0, 0.3); seg("walka_b", B0 + 8 * BB, shot, space_, 1.2, fo=0.04)
seg("walka_b", B0 + 8 * BB + space_ - shot, space_, boomT, 0.8, cut=260); beats(space_ + 0.2, boomT, 0.7, 0.3)   # z księżyca prawie nic nie słychać
seg("walka_b", B0 + 12 * BB, boomT, at(24), 1.15, fo=0.3)
seg("tlo", 70, at(24, 4), at(25), 0.7, fi=0.5, cut=900); beats(at(25, 3), at(26), 0.85, 0.35)
seg("tlo", 78, at(26), at(29), 0.8, fi=0.6, cut=1400); rise(at(28), at(29) - 0.1, 0.35)
put(boom(), oko[0], 0.7, 0, 0.4); beats(oko[0] + 0.3, oko[1], 0.45, 0.4)
put(subdrop(1.8), oko[1], 0.8, 0, 0.3); seg("walka_a", A0 + 8 * BA, oko[1], total + 1.0, 1.15)
# ---------------------------------------------------------------- pogłos hali i sklejenie muzyki
def reverb(x, d, seed):
    n = int(d * SR); r = np.random.default_rng(seed); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (d / 5.5)); ir = lp(hp(ir, 180), 5500); ir /= np.sqrt((ir ** 2).sum()); L = 1 << int(np.ceil(np.log2(len(x) + n))); return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
mus = np.stack([dry[c] + 0.7 * reverb(wet[c], 2.4, 21 + c) for c in (0, 1)])[:, :N]
k = int(0.03 * SR); g = np.ones(N)
for a, b in CISZA: i0, i1 = int(a * SR), int(b * SR); g[i0:i1] = 0; g[i0 - k:i0] = np.linspace(1, 0, k)
mus *= g                                                      # twarde cięcia w ciszę, bez ogona pogłosu
a0, n0 = int((pz - 0.1) * SR), int(0.45 * SR); u = np.arange(n0) / n0; src = a0 + n0 * (u - u ** 2 / 2)   # muzyka staje jak zatrzymana taśma
for c in (0, 1): mus[c, a0:a0 + n0] = np.interp(src, np.arange(a0, a0 + n0), mus[c, a0:a0 + n0]) * (1 - u ** 4)
mus = np.tanh(mus * 1.4) / 1.4
# ---------------------------------------------------------------- lektor i głośność muzyki
v = load(os.path.join(HERE, "audio", "narration.wav")); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v *= 0.22 / rms(v)
def smooth(x, d): k = int(d * SR) | 1; c = np.cumsum(np.pad(x, (k // 2 + 1, k // 2), mode="edge")); return (c[k:] - c[:-k]) / k
_e = np.abs(v) > 0.02; _r = np.sqrt(smooth(v ** 2 * _e, 1.6) / np.maximum(smooth(_e.astype(float), 1.6), 1e-3)); v *= smooth(np.clip((0.24 / np.maximum(_r, 1e-3)) ** 0.7, 0.7, 2.2), 0.5); v = np.tanh(v * 1.1) / 1.1   # ciche zdania bliżej reszty
talk = smooth(np.clip(np.sqrt(np.maximum(0, smooth(v ** 2, 0.05))) / 0.1, 0, 1), 0.2)
speech = np.zeros(N)                                          # zdania z marginesem: między słowami muzyka nie podskakuje
for w in W: speech[max(0, int((w["t"] - 0.12) * SR)): int((w["end"] + 0.45) * SR)] = 1
free = np.clip(smooth(1 - speech, 0.24), 0, 1)                # 1 = scena bez lektora
loud = 0.22 / np.sqrt((mus[:, int(three * SR): int(at(18) * SR)] ** 2).mean()); mus *= loud
war = np.zeros(N)
for a, b in ((0, at(2)), (hand, at(10)), (flick, at(12)), (at(17), at(18)), (sky, wanna), (shot, space_), (boomT, at(24)), (oko[1], total)): war[int(a * SR):int(b * SR)] = 1     # w walkach phonk bliżej głosu
mus *= 10 ** ((-8.5 + 3.5 * smooth(war, 0.3) - 1.5 * talk) * (1 - free) / 20) * 10 ** (-1.5 * free / 20)
# ---------------------------------------------------------------- efekty: warstwy, przestrzeń, ugięcie muzyki pod ciosem
fx = np.zeros(N + PAD); space = np.zeros(N + PAD); duck = np.ones(N); files = {}
def add(bus, y, t, g): i = int(t * SR); y = y[: max(0, len(bus) - i)]; bus[i:i + len(y)] += y * g
for s in SOUNDS:
    if s["type"] not in files: files[s["type"]] = norm(load(os.path.join(ST, "sfx", s["type"] + ".wav")))
    y = files[s["type"]]
    if s["t"] < pz < s["t"] + len(y) / SR: y = y[: int((pz - s["t"]) * SR)].copy(); z = min(len(y), int(0.12 * SR)); y[-z:] *= np.linspace(1, 0, z)   # na pauzie efekty też się urywają
    g = 0.22 * 10 ** (s.get("gain", 0) / 20); add(fx, y, s["t"], g)
    if s["type"] in ("cios", "ryk_nikt", "ryk_gora", "ryk_krol", "ryk_pierwszy", "ryk_trojca", "glos_pierwszego", "bek", "oko", "promien", "grzmot", "trzask", "lup"): add(space, y, s["t"], g * 0.5)
for s in hits:                                                # każdy cios olbrzyma: bas, trzask, chwila ugięcia muzyki
    k = 10 ** ((s["gain"] - 9) / 20); add(fx, boom(), s["t"], 0.62 * k); add(fx, crash()[: SR], s["t"], 0.10 * k)
    n = int(0.55 * SR); i = int(s["t"] * SR); q = np.arange(n) / n; m = min(n, N - i); duck[i:i + m] = np.minimum(duck[i:i + m], (0.32 + 0.68 * q ** 1.4)[:m])
fxs = np.stack([fx + 0.5 * reverb(space, 3.0, 31 + c) for c in (0, 1)])[:, :N]
fxs = np.tanh(fxs / 0.62) * 0.62 * 10 ** (-(4.5 * talk + 1.5 * (1 - free)) / 20)
q0, q1 = int((at(24) + 0.05) * SR), int(at(24, 4) * SR); ramp = np.exp(-np.arange(q1 - q0) / SR / 0.25) * 0.75 + 0.25; fxs[:, q0:q1] *= ramp   # pogłos też gaśnie w ciszy
mus *= duck; fade = int(1.6 * SR); fo = np.linspace(1, 0, fade) ** 1.4; mus[:, -fade:] *= fo; fxs[:, -fade:] *= fo
mix = v + mus + fxs; o = np.abs(mix) > 0.66; mix[o] = np.sign(mix[o]) * (0.66 + 0.30 * np.tanh((np.abs(mix[o]) - 0.66) / 0.30)); mix *= 0.88   # zapas na szczyty po AAC
out = os.path.join(ST, "public", "audio", "pierwszy.wav"); os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T * 32767).astype("<i2").tobytes())
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); m = talk > 0.8; fr = free > 0.95
print(f"{out}: {total:.2f} s, szczyt {np.abs(mix).max():.2f}\npod słowami: głos {db(v[m]):.1f}, muzyka {db(mus[:, m]):.1f}, efekty {db(fxs[:, m]):.1f} dB\nbez słów ({fr.sum() / SR:.1f} s): muzyka {db(mus[:, fr]):.1f}, efekty {db(fxs[:, fr]):.1f}, razem {db(mix[:, fr]):.1f} dB")
if os.environ.get("PO_KOLEI"):
    for name, a in list(START.items()): b = a + 1; q = slice(int(a * SR), int(min(b, total) * SR)); print(f"{a:6.1f} {name:14s} głos {db(v[q]):6.1f} muzyka {db(mus[:, q]):6.1f} efekty {db(fxs[:, q]):6.1f} razem {db(mix[:, q]):6.1f}")
