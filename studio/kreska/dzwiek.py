"""Miks filmu kreska: lektor + muzyka zmieniająca się z historią + efekty z studio/sfx.
usage: dzwiek.py <projekt> [--dynamika]   (najpierw: node studio/kreska/render.mjs info <projekt>)
Czyta /tmp/kreska/<projekt>/info.json, zapisuje projects/<projekt>/audio/mix.wav i public/<projekt>/mix.wav."""
import json
import os
import subprocess
import sys

import numpy as np

SR = 48000
STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
proj = sys.argv[1]
P = f"{STUDIO}/projects/{proj}"


def load(p, ch=1):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()


def rms(x):
    return float(np.sqrt((x ** 2).mean() + 1e-12))


def db(v):
    return 10 ** (v / 20)


info = json.load(open(f"/tmp/kreska/{proj}/info.json"))
n = int(info["N"] / 30 * SR)
v = load(f"{P}/audio/narration.wav")[:n]
v = np.pad(v, (0, n - len(v)))
v *= .16 / rms(v[abs(v) > .005])
v = np.tanh(v / .75) * .75

# muzyka: każda część historii ma swój utwór; cichnie pod głosem, oddycha w pauzach
mus = np.zeros((n, 2), np.float32)
czesci = info["muzyka"]
for i, (nm, a, *reszta) in enumerate(czesci):
    b = czesci[i + 1][1] if i + 1 < len(czesci) else n / SR
    plik = f"{P}/audio/muzyka/{nm}.mp3"
    # utwory wspólne dla całej serii (np. dramat) leżą w studio/kreska/muzyka
    m = load(plik if os.path.exists(plik) else f"{STUDIO}/kreska/muzyka/{nm}.mp3", 2)
    s0, s1 = int(a * SR), min(n, int((b + .35) * SR))
    # drugi raz ten sam utwór gra dalej, a nie od początku
    grane = sum((czesci[k + 1][1] - czesci[k][1]) for k in range(i) if czesci[k][0] == nm)
    od = int(grane * SR)
    glosnosc = rms(m[: 8 * SR])
    m = np.resize(np.roll(m, -od, 0), (s1 - s0, 2)) if od + s1 - s0 > len(m) else m[od: od + s1 - s0]
    m = m * (.16 * db(-11.5 + (reszta[0] if reszta else 0)) / glosnosc)
    fi, fo = int(.06 * SR), min(len(m) // 2, int(.35 * SR))
    m[:fi] *= np.linspace(0, 1, fi)[:, None]
    m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mus[s0: s0 + len(m)] += m
k = SR // 10
lev = np.sqrt(np.convolve(v ** 2, np.ones(k) / k, "same"))
talk = np.convolve(np.clip(lev / .07, 0, 1)[::48], np.ones(250) / 250, "same")
talk = np.interp(np.arange(n), np.arange(len(talk)) * 48, talk)
mus *= db(3 - 5.5 * talk)[:, None]

fx = np.zeros((n, 2), np.float32)
for e in info["sfx"]:
    p = f"{STUDIO}/sfx/{e['type']}.wav"
    if not os.path.exists(p):
        p = f"{P}/audio/sfx/{e['type']}.wav"
    x = load(p)
    d = e.get("dur")
    if d:                                   # tło: zapętlone, wyrównane do średniej głośności
        x = np.resize(x, int(d * SR))
        x *= .028 / rms(x)
        f = min(len(x) // 3, int(.12 * SR))
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
    else:                                   # pojedynczy dźwięk: wyrównany do szczytu
        x *= .22 / abs(x).max()
    i = int(e["t"] * SR)
    x = x[: max(0, n - i)] * db(e["gain"])
    fx[i: i + len(x)] += x[:, None]
fx = np.tanh(fx / .5) * .5

y = v[:, None] + mus + fx
f = int(.05 * SR)
y[-f:] *= np.linspace(1, 0, f)[:, None]
y = np.tanh(y / .95) * .95
print("dB: lektor", round(20 * np.log10(rms(v[abs(v) > .005])), 1), "muzyka", round(20 * np.log10(rms(mus)), 1),
      "efekty", round(20 * np.log10(rms(fx)), 1))
wyj = f"{P}/audio/mix.wav"
filtr = "loudnorm=I=-14:TP=-1.2:LRA=9"
if "--dynamika" in sys.argv:                # stały poziom i limiter: cisza zostaje cicha, uderzenia głośne (horror)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=(y * 32767).astype(np.int16).tobytes(), capture_output=True).stderr.decode()
    lufs = float(r.rsplit("I:", 1)[1].split()[0])
    filtr = f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", filtr, "-ar", str(SR), wyj],
               input=(y * 32767).astype(np.int16).tobytes(), check=True)
os.makedirs(f"{STUDIO}/public/{proj}", exist_ok=True)
subprocess.run(["cp", wyj, f"{STUDIO}/public/{proj}/mix.wav"], check=True)
