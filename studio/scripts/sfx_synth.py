"""Własne dźwięki syntezowane kodem (bez cudzych nagrań): dzwonek szkolny, klakson, gwizdek, silnik, klucze itp.
usage: python scripts/sfx_synth.py [nazwa ...]   (bez argumentów: wszystkie). Zapisuje sfx/<nazwa>.wav (48 kHz, mono, 16 bit)."""
import sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR

def bell():            # "bim": uderzenie w dzwon, częściowe tony nieharmoniczne
    t = T(1.8); y = np.zeros_like(t)
    for f, a, d in [(520, 1.0, 0.9), (1040 * 1.005, 0.55, 0.6), (1560 * 0.99, 0.35, 0.45), (2310, 0.25, 0.3), (3180, 0.12, 0.2), (260, 0.4, 1.2)]:
        y += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    y += np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, "same") * np.exp(-t / 0.01) * 0.5
    return y * 0.5

def horn():            # klakson: dwa tony naraz, krótkie
    t = T(0.55); env = np.minimum(1, t / 0.02) * np.minimum(1, (0.55 - t) / 0.05)
    y = sum(np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * t) for f in (392, 494))
    return np.convolve(y, np.ones(4) / 4, "same") * env * 0.22

def whistle():         # gwizdek: wysoki ton z drżeniem
    t = T(0.7); f = 2900 + 120 * np.sin(2 * np.pi * 38 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.minimum(1, (0.7 - t) / 0.06) * 0.35

def engine():          # silnik: niski warkot, rozruch i praca
    t = T(2.2); f = 38 + 22 * np.minimum(1, t / 0.8) + 3 * np.sin(2 * np.pi * 11 * t)
    ph = np.cumsum(f) / SR
    y = sum(np.sin(2 * np.pi * ph * k) / k for k in (1, 2, 3, 4)) * (1 + 0.5 * np.sin(2 * np.pi * 24 * t))
    y += np.convolve(rng.standard_normal(len(t)), np.ones(30) / 30, "same") * 3
    return y * np.minimum(1, t / 0.3) * np.minimum(1, (2.2 - t) / 0.3) * 0.22

def keys():            # klucze: brzęk metalu
    t = T(0.9); y = np.zeros_like(t)
    for s in (0, 0.07, 0.13, 0.22, 0.3, 0.41, 0.5):
        m = t >= s; tt = np.where(m, t - s, 0)
        for f in rng.uniform(3000, 7500, 3): y += m * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.05) * 0.25
    return y * 0.5

def squeak():          # pisk siedzenia
    t = T(0.35); f = 900 + 1400 * t / 0.35 + 80 * np.sin(2 * np.pi * 40 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.35) * 0.25

def snore():           # chrapanie: dwa wdechy
    t = T(1.8); y = np.zeros_like(t)
    for s in (0.1, 1.0):
        env = np.clip(np.sin(np.pi * (t - s) / 0.7), 0, None) ** 1.5 * ((t >= s) & (t < s + 0.7))
        y += env * np.sign(np.sin(2 * np.pi * 70 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)) * np.convolve(rng.standard_normal(len(t)), np.ones(8) / 8, "same") * 2
    return np.convolve(y, np.ones(20) / 20, "same") * 0.35

def chatter():         # szczękanie zębami
    t = T(1.0); y = np.zeros_like(t)
    for s in np.arange(0.0, 0.9, 0.055):
        m = t >= s; tt = np.where(m, t - s, 0); y += m * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.006) * 0.4
    return y

def creak():           # zgrzyt drzwiczek
    t = T(0.6); f = 300 + 180 * np.sin(2 * np.pi * 7 * t) + 200 * t
    y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    return np.convolve(y, np.ones(6) / 6, "same") * np.sin(np.pi * t / 0.6) * 0.5

def thump():           # łup: drzwiczki
    t = T(0.25); return np.sin(2 * np.pi * 120 * t * np.exp(-t * 5)) * np.exp(-t / 0.05) * 0.5

def plop():            # pac: sznurówka
    t = T(0.18); return np.sin(2 * np.pi * (300 - 900 * t) * t) * np.exp(-t / 0.03) * 0.5

def slam():            # trzask: drzwi zatrzaskują się (niski łomot + krótki suchy trzask zamka + pogłos)
    t = T(0.7)
    boom = np.sin(2 * np.pi * 70 * t * np.exp(-t * 3)) * np.exp(-t / 0.12)
    crack = rng.standard_normal(len(t)) * np.exp(-t / 0.012) * 0.8
    latch = np.sin(2 * np.pi * 1800 * t) * np.exp(-((t - 0.035) ** 2) / 0.00001) * 0.4
    tail = np.convolve(rng.standard_normal(len(t)) * np.exp(-t / 0.15), np.ones(40) / 40, "same") * 0.25
    return boom + crack + latch + tail

def wind():            # wiatr: szum filtrowany, powoli falujący (3 s, do zapętlania)
    t = T(3.0); n = rng.standard_normal(len(t))
    y = np.convolve(n, np.ones(60) / 60, "same") - np.convolve(n, np.ones(400) / 400, "same")
    env = 0.6 + 0.4 * np.sin(2 * np.pi * t / 3.0) ** 2
    fade = np.minimum(1, np.minimum(t / 0.3, (3.0 - t) / 0.3))
    return y * env * fade

def yawn():            # ziew: oddech w górę, otwarte "aaa" i opadający wydech (1.4 s)
    t = T(1.4); u = t / 1.4
    f = 210 + 170 * np.sin(np.pi * np.clip(u * 1.2, 0, 1)) - 80 * np.clip(u - 0.55, 0, 1)
    tone = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3)) * 0.18
    breath = np.convolve(rng.standard_normal(len(t)), np.ones(14) / 14, "same") * 0.9
    env = np.sin(np.pi * np.clip(u, 0, 1)) ** 1.6
    return (tone + breath * 0.5) * env

def rumble():          # dudnienie wulkanu: niski, falujący grzmot (3 s)
    t = T(3.0); n = rng.standard_normal(len(t))
    y = np.convolve(n, np.ones(700) / 700, "same") * 6 + np.sin(2 * np.pi * (38 + 6 * np.sin(2 * np.pi * 0.7 * t)) * t) * 0.8
    return y * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * t) ** 2) * np.minimum(1, np.minimum(t / 0.3, (3.0 - t) / 0.4))

def hum():             # nucenie: jedna nuta, lekko falująca (2 s), „nudna piosenka”
    t = T(2.0); f = 196 + 3 * np.sin(2 * np.pi * 5 * t)
    y = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3, 4)) * 0.3
    return y * np.minimum(1, np.minimum(t / 0.2, (2.0 - t) / 0.25))

def applause():        # oklaski: gęste, krótkie trzaski szumu, narastające i cichnące (2.6 s)
    t = T(2.6); y = np.zeros_like(t)
    for s in np.sort(rng.uniform(0.0, 2.5, 190)):
        m = t >= s; tt = np.where(m, t - s, 0)
        y += m * rng.standard_normal(len(t)) * np.exp(-tt / 0.012) * rng.uniform(0.2, 0.6)
    y = np.convolve(y, np.ones(3) / 3, "same")
    return y * np.minimum(1, np.minimum(t / 0.25, (2.6 - t) / 0.5))

def shine():           # blask: obietnica zapala się na dłoni, błyszczący, rosnący dzwoneczek (1.2 s)
    t = T(1.2); y = np.zeros_like(t)
    for i, f in enumerate((1320, 1760, 2217, 2640, 3520)):
        s0 = i * 0.06; m = t >= s0; tt = np.where(m, t - s0, 0)
        y += m * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) * (0.9 - i * 0.12)
    y += np.sin(2 * np.pi * (600 + 900 * np.minimum(1, t / 0.25)) * t) * np.exp(-t / 0.12) * 0.3
    return y * np.minimum(1, t / 0.01)

def fadeout():         # gaśnie: miękkie „pff” i opadający ton (0.8 s)
    t = T(0.8); f = 1500 * np.exp(-t / 0.18) + 220
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22) * 0.6
    y += np.convolve(rng.standard_normal(len(t)), np.ones(20) / 20, "same") * np.exp(-t / 0.08) * 2.5
    return y * np.minimum(1, t / 0.005)

def fountain():        # fontanna: szemrząca woda (3 s, do zapętlania)
    t = T(3.0); n = rng.standard_normal(len(t))
    y = np.convolve(n, np.ones(3) / 3, "same") - np.convolve(n, np.ones(40) / 40, "same")
    y *= 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.3 * t + np.sin(2 * np.pi * 0.4 * t)))
    for s0 in rng.uniform(0, 2.9, 40):
        m = t >= s0; tt = np.where(m, t - s0, 0)
        y += m * np.sin(2 * np.pi * rng.uniform(900, 2200) * tt * (1 + 2 * tt)) * np.exp(-tt / 0.03) * 0.5
    fade = np.minimum(1, np.minimum(t / 0.05, (3.0 - t) / 0.05))
    return y * fade

def steps():           # kroki: kilka miękkich kroków po bruku (2 s, do zapętlania)
    t = T(2.0); y = np.zeros_like(t)
    for k in range(6):
        s0 = 0.05 + k * 0.33; m = t >= s0; tt = np.where(m, t - s0, 0)
        y += m * (np.sin(2 * np.pi * 95 * tt) * np.exp(-tt / 0.03) + rng.standard_normal(len(t)) * np.exp(-tt / 0.012) * 0.5) * (1 if k % 2 else 0.8)
    return y

# ---- zestaw „żywiej” (22.12.2026): ciche dźwięki, które build-video.ts sam dokłada do cięć, min i miejsc ----
def boing():           # sprężyna: śmieszna mina, podskok
    t = T(0.45); f = 210 + 160 * np.exp(-t / 0.12) * np.sin(2 * np.pi * 13 * t) + 160 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16) * np.minimum(1, t / 0.004)

def ding():            # dzyn: radość, dwa jasne dzwoneczki w górę
    t = T(0.7); y = np.zeros_like(t)
    for s0, f in ((0, 1318.5), (0.075, 1975.5)):
        m = t >= s0; tt = np.where(m, t - s0, 0); y += m * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt / 0.16)
    return y

def boom():            # bum: szok, niskie uderzenie z krótkim ogonem
    t = T(0.8); y = np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t / 0.045)) / SR) * np.exp(-t / 0.2)
    return y + np.convolve(rng.standard_normal(len(t)), np.ones(30) / 30, "same") * np.exp(-t / 0.05) * 1.2

def slide():           # zjazd: „ojoj”, gwizdek opadający
    t = T(0.42); f = 980 * np.exp(-t / 0.42) + 60 * np.sin(2 * np.pi * 9 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.42) ** 0.7

def plink():           # plum: zadowolona mina, kropla z marimby
    t = T(0.35); return (np.sin(2 * np.pi * 523 * t * (1 + 0.05 * np.exp(-t / 0.02))) + 0.4 * np.sin(2 * np.pi * 2093 * t) * np.exp(-t / 0.03)) * np.exp(-t / 0.09)

def swish():           # swisz: miękkie cięcie
    t = T(0.26); n = rng.standard_normal(len(t)); k = np.sin(np.pi * t / 0.26) ** 2
    return (np.convolve(n, np.ones(5) / 5, "same") * k + np.convolve(n, np.ones(40) / 40, "same") * 3 * (1 - k)) * k

def street():          # ulica: tło miasta w słoneczny dzień: szum, ptaki, daleki gwar (12 s, do zapętlania)
    d = 12.0; t = T(d); n = rng.standard_normal(len(t))
    y = np.convolve(n, np.ones(120) / 120, "same") * 1.6
    for _ in range(26):
        s0 = rng.uniform(0.1, d - 0.8); f0 = rng.uniform(2600, 4600); reps = rng.integers(2, 6); amp = rng.uniform(0.05, 0.2)
        for r in range(reps):
            a = int((s0 + r * 0.11) * SR); tt = T(0.08); y[a:a + len(tt)] += amp * np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.sin(np.pi * tt / 0.08)) / SR) * np.sin(np.pi * tt / 0.08)
    for _ in range(60):                                    # gwar: niewyraźne „sylaby”
        a = int(rng.uniform(0, d - 0.4) * SR); tt = T(rng.uniform(0.12, 0.3)); f = rng.uniform(130, 330)
        y[a:a + len(tt)] += 0.05 * sum(np.sin(2 * np.pi * f * k * tt) / k for k in (1, 2, 3, 4)) * np.sin(np.pi * tt / tt[-1])
    x = int(0.4 * SR); y[:x] = y[:x] * np.linspace(0, 1, x) + y[-x:] * np.linspace(1, 0, x)
    return y[:-x]

def home():            # dom: cichy pokój: lodówka, zegar (8 s, do zapętlania)
    t = T(8.0); y = 0.05 * np.sin(2 * np.pi * 100 * t) + 0.03 * np.sin(2 * np.pi * 200 * t) + np.convolve(rng.standard_normal(len(t)), np.ones(200) / 200, "same") * 0.7
    for k in range(8):
        a = int((k + 0.02) * SR); tt = T(0.03); y[a:a + len(tt)] += 0.16 * np.sin(2 * np.pi * (2100 if k % 2 else 1700) * tt) * np.exp(-tt / 0.006)
    return y

# tła nowych miejsc (params/places.json), po 10-12 s, do zapętlania
def _loop(y, x=0.4):
    x = int(x * SR); y[:x] = y[:x] * np.linspace(0, 1, x) + y[-x:] * np.linspace(1, 0, x); return y[:-x]

def _murmur(y, n, amp, lo=130, hi=330):                    # gwar: niewyraźne „sylaby”
    for _ in range(n):
        tt = T(rng.uniform(0.12, 0.3)); a = int(rng.uniform(0, len(y) / SR - 0.4) * SR); f = rng.uniform(lo, hi)
        y[a:a + len(tt)] += amp * sum(np.sin(2 * np.pi * f * k * tt) / k for k in (1, 2, 3, 4)) * np.sin(np.pi * tt / tt[-1])

def _birds(y, n, lo, hi, amp):
    for _ in range(n):
        s0 = rng.uniform(0.1, len(y) / SR - 1.0); f0 = rng.uniform(lo, hi)
        for r in range(rng.integers(2, 6)):
            a = int((s0 + r * 0.12) * SR); tt = T(0.085); y[a:a + len(tt)] += amp * np.sin(2 * np.pi * np.cumsum(f0 + 800 * np.sin(np.pi * tt / 0.085)) / SR) * np.sin(np.pi * tt / 0.085)

def _air(d, k, g):
    return np.convolve(rng.standard_normal(int(d * SR)), np.ones(k) / k, "same") * g

def lunapark():        # wesołe miasteczko: katarynka (własny walczyk), gwar, piski radości
    d = 12.4; y = _air(d, 140, 1.0); _murmur(y, 110, 0.06, 150, 420)
    for i, m in enumerate([72, 76, 79, 76, 79, 84, 83, 79, 74, 77, 74, 71, 72, 79, 76, 74, 71, 67, 69, 72, 76, 74, 72, 72] * 2):
        a = int((0.05 + i * 0.25) * SR); tt = T(0.3); f = 440 * 2 ** ((m - 69) / 12)
        if a + len(tt) < len(y): y[a:a + len(tt)] += 0.075 * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(4 * np.pi * f * tt) + 0.2 * np.sin(6 * np.pi * f * tt)) * np.minimum(1, tt / 0.01) * np.exp(-tt / 0.16)
    for _ in range(4):
        a = int(rng.uniform(0.5, 10.5) * SR); tt = T(0.7); y[a:a + len(tt)] += 0.05 * np.sin(2 * np.pi * np.cumsum(900 + 420 * np.sin(np.pi * tt / 0.7) + 25 * np.sin(2 * np.pi * 7 * tt)) / SR) * np.sin(np.pi * tt / 0.7)
    return _loop(y)

def seaside():         # morze: fale przychodzą i odchodzą, mewy
    d = 12.4; t = T(d); w = rng.standard_normal(len(t)); s = np.maximum(0, np.sin(2 * np.pi * t / 6.0 - 1.2)) ** 1.6
    y = np.convolve(w, np.ones(6) / 6, "same") * (0.1 + 0.9 * s) * 0.7 + np.convolve(w, np.ones(90) / 90, "same") * 2.2 * (0.4 + s)
    for _ in range(7):
        a = int(rng.uniform(0.3, 10.8) * SR); tt = T(0.34); y[a:a + len(tt)] += 0.13 * np.sin(2 * np.pi * np.cumsum(1500 - 1300 * (tt / 0.34 - 0.35) ** 2 * 2) / SR) * np.sin(np.pi * tt / 0.34)
    return _loop(y)

def woods():           # las: dużo ptaków, kukułka, liście
    d = 12.4; t = T(d); y = _air(d, 30, 0.35) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 5.0)); _birds(y, 34, 2300, 5200, 0.1)
    for s0 in (2.0, 3.1, 8.2, 9.3):
        for f, o in ((660, 0.0), (523, 0.28)):
            a = int((s0 + o) * SR); tt = T(0.24); y[a:a + len(tt)] += 0.09 * np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / 0.24)
    return _loop(y)

def classroom():       # klasa: cichy gwar dzieci, zegar, skrzypienie krzesła
    d = 10.4; y = _air(d, 180, 0.8); _murmur(y, 80, 0.06, 260, 520)
    for k in range(10):
        a = int((k + 0.05) * SR); tt = T(0.03); y[a:a + len(tt)] += 0.1 * np.sin(2 * np.pi * (2100 if k % 2 else 1700) * tt) * np.exp(-tt / 0.006)
    return _loop(y)

def market():          # sklep: szum lodówek, gwar, piknięcia kasy
    d = 10.4; t = T(d); y = 0.05 * np.sin(2 * np.pi * 100 * t) + _air(d, 160, 1.0); _murmur(y, 60, 0.06)
    for s0 in (1.2, 1.9, 4.6, 5.2, 5.9, 8.8):
        a = int(s0 * SR); tt = T(0.09); y[a:a + len(tt)] += 0.12 * np.sin(2 * np.pi * 1760 * tt) * np.sin(np.pi * tt / 0.09)
    return _loop(y)

def fair():            # jarmark: zimowy wiatr, gwar, dzwoneczki sań
    d = 12.4; t = T(d); y = _air(d, 70, 0.8) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 6.2)); _murmur(y, 80, 0.05)
    for k in range(44):
        a = int((0.1 + k * 0.27) * SR); tt = T(0.16); f = 3100 + 260 * (k % 3); amp = 0.09 * (1 if k % 4 == 0 else 0.5)
        y[a:a + len(tt)] += amp * (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.51 * tt)) * np.exp(-tt / 0.04)
    return _loop(y)

SOUNDS = dict(lunapark=lunapark, morze=seaside, las=woods, klasa=classroom, sklep=market, jarmark=fair, boing=boing, dzyn=ding, bum=boom, zjazd=slide, plum=plink, swisz=swish, ulica=street, dom=home, blask=shine, gasnie=fadeout, fontanna=fountain, kroki=steps, oklaski=applause, ziew=yawn, dudnienie=rumble, nucenie=hum, bim=bell, klakson=horn, gwizdek=whistle, silnik=engine, klucze=keys, pisk=squeak, chrapanie=snore, szczek=chatter, zgrzyt=creak, lup=thump, pac=plop, trzask=slam, wiatr=wind)
for name in (sys.argv[1:] or SOUNDS):
    y = SOUNDS[name](); y = y / max(1e-6, np.abs(y).max()) * 0.8
    with wave.open(f"sfx/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
    print(name, f"{len(y) / SR:.2f}s")
