"""Żywa muzyka pod Shorty, liczona w kodzie (bez cudzych nagrań). Używa jej mix_audio.py, gdy nie ma --music.
Nastroje: zwawa (112 bpm, marimba, bas, klaskanie: opowieść i żarty), napiecie (ten sam puls, moll, tykanie: gonitwa, strach),
ciepla (spokojniejsze akordy i dzwoneczki: finał), frytki (imprezowy phonk 135 bpm do tańca Papafritasa, własna melodia). Pierwsze trzy grają w jednym tempie, więc zmiana wypada równo na takt.
Próba: python scripts/music_bed.py out.wav [sekundy] [nastrój]"""
import os, sys, wave
import numpy as np

BPM = 112
midi = lambda m: 440.0 * 2 ** ((m - 69) / 12)
CHORDS = {"zwawa": [(60, 64, 67), (67, 71, 74), (57, 60, 64), (65, 69, 72)], "napiecie": [(57, 60, 64), (53, 57, 60), (62, 65, 69), (52, 56, 59)], "ciepla": [(65, 69, 72), (60, 64, 67), (62, 65, 69), (55, 59, 62)]}
FRYTKI_BPM = 135
# melodia Papafritasa (własna): (szesnastka taktu, nuta midi); takty 1-2 pytają, 3-4 odpowiadają
FRYTKI = [[(0, 69), (3, 69), (6, 72), (8, 71), (11, 69), (14, 64)], [(0, 65), (3, 65), (6, 69), (8, 68), (12, 64), (14, 62)],
          [(0, 69), (3, 69), (6, 72), (8, 74), (11, 72), (14, 69)], [(0, 76), (2, 74), (4, 72), (6, 71), (8, 69), (12, 69), (14, 81)]]
SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sfx")


def frytki(n, SR=48000):
    """Taniec Papafritasa: imprezowy phonk (135 bpm, przester na basie, krowie dzwonki, okrzyki). Liczy się od zera,
    więc uderzenie wypada dokładnie tam, gdzie wchodzi nastrój. Pierwsze pół taktu to okrzyk i rozbieg, potem drop."""
    rng = np.random.default_rng(5); out = np.zeros(n + 2 * SR, np.float32); kicks = np.ones(n + 2 * SR, np.float32)
    T = lambda d: np.arange(int(d * SR)) / SR
    s16 = 15 / FRYTKI_BPM; bar = 16 * s16; drop = bar / 2
    def put(t, y, g, side=False):
        i = int(t * SR)
        if 0 <= i < n: y = y[: len(out) - i]; out[i:i + len(y)] += y * g * (kicks[i:i + len(y)] if side else 1)
    def cowbell(f):   # dwa prostokąty w stosunku dzwonka 808
        t = T(0.26); y = np.tanh(4 * np.sin(2 * np.pi * f * t)) + 0.7 * np.tanh(4 * np.sin(2 * np.pi * f * 1.504 * t))
        return y * (0.35 * np.exp(-t / 0.012) + np.exp(-t / 0.085)) * np.minimum(1, t / 0.001)
    def bass(f, d):
        t = T(d); y = np.tanh(7 * np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t / 0.02))) / SR) * np.exp(-t / 0.35))
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.02, 0, 1)
    t = T(0.3); kick = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(48 + 150 * np.exp(-t / 0.022)) / SR) * np.exp(-t / 0.11))
    t = T(0.2); x = rng.standard_normal(len(t)); clap = (x - np.convolve(x, np.ones(10) / 10, "same")) * (np.exp(-t / 0.05) + 0.7 * np.exp(-np.abs(t - 0.011) / 0.004) + 0.7 * np.exp(-np.abs(t - 0.022) / 0.004))
    t = T(0.05); hat = np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-t / 0.014)
    t = T(0.14); ohat = np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-t / 0.05)
    bars = int((n / SR - drop) / bar) + 1
    for b in range(max(0, bars)):                     # najpierw „pompowanie”: wszystko schodzi pod stopę
        for q in range(4):
            i = int((drop + b * bar + q * 4 * s16) * SR); w = 1 - 0.75 * np.exp(-T(0.22) / 0.07); m = max(0, min(len(w), len(kicks) - i)); kicks[i:i + m] = w[:m]
    roots = [33, 29, 33, 28]                          # A, F, A, E
    for b in range(max(0, bars)):
        t0 = drop + b * bar; r = 440 * 2 ** ((roots[b % 4] - 69) / 12); full = b % 8 != 7
        for e in range(16):
            t = t0 + e * s16
            if e % 4 == 0 and (full or e < 12): put(t, kick, 0.34)
            if e in (4, 12) or (not full and e > 12): put(t, clap, 0.32)
            if e in (2, 6, 10, 14): put(t, ohat, 0.22); put(t, bass(r * (2 if e in (6, 14) else 1), 2 * s16), 0.24, True)
            put(t, hat, 0.16 if e % 2 else 0.09)
        for e, m in FRYTKI[b % 4]:
            f = 440 * 2 ** ((m - 69) / 12); put(t0 + e * s16, cowbell(f), 0.34, True)
            if b % 8 > 3: put(t0 + e * s16, cowbell(f * 2), 0.20, True)
    t = T(drop); k = t / drop; put(0, np.diff(rng.standard_normal(len(t)), prepend=0) * k ** 2, 0.16)      # rozbieg
    for e in range(4, 8): put(e * s16, clap, 0.06 + 0.03 * (e - 4))
    shouts = {}
    for k in ("okrzyk_papafritas", "okrzyk_papapapa", "okrzyk_hej", "okrzyk_tancz"):
        p = os.path.join(SFX, k + ".wav")
        if os.path.exists(p):
            with wave.open(p) as w: a = np.frombuffer(w.readframes(-1), np.int16).astype(np.float32) / 32768; sr = w.getframerate()
            shouts[k] = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
    plan = [(-0.5, "okrzyk_papafritas"), (1.75, "okrzyk_hej"), (3.0, "okrzyk_papapapa"), (4.75, "okrzyk_tancz"), (7.0, "okrzyk_papafritas")]
    for b, k in plan + [(b + 8, k) for b, k in plan[1:]] + [(b + 16, k) for b, k in plan[1:]]:
        if k in shouts: put(drop + b * bar, np.tanh(shouts[k] * 1.6), 0.7)
    return np.tanh(out[:n] * 1.25)


def bed(n, sections, SR=48000):
    rng = np.random.default_rng(11)
    T = lambda d: np.arange(int(d * SR)) / SR
    cache = {}
    def tone(kind, f=0.0):
        key = (kind, round(f, 2))
        if key in cache: return cache[key]
        if kind == "marimba": t = T(0.45); y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.03)) * np.exp(-t / 0.13)
        elif kind == "pluck": t = T(0.6); y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * k / 0.22) / k for k in (1, 2, 3, 4))
        elif kind == "bass": t = T(0.32); y = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * np.exp(-t / 0.16)
        elif kind == "bell": t = T(1.4); y = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.2)) * np.exp(-t / 0.5)
        elif kind == "kick": t = T(0.22); y = np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.08)
        elif kind == "clap": t = T(0.16); x = rng.standard_normal(len(t)); y = (x - np.convolve(x, np.ones(12) / 12, "same")) * (np.exp(-t / 0.035) + 0.6 * np.exp(-np.abs(t - 0.012) / 0.004))
        elif kind == "shaker": t = T(0.06); x = rng.standard_normal(len(t)); y = np.diff(x, prepend=0) * np.sin(np.pi * t / 0.06) ** 2
        else: t = T(0.05); y = np.sin(2 * np.pi * 1900 * t) * np.exp(-t / 0.008)   # tick
        y = y * np.minimum(1, np.arange(len(y)) / (0.002 * SR))
        cache[key] = y.astype(np.float32); return cache[key]
    out = np.zeros(n + 2 * SR, np.float32)
    def put(t, y, g):
        i = int(t * SR)
        if 0 <= i < n: out[i:i + len(y)] += y[: len(out) - i] * g
    beat = 60 / BPM; bar = 4 * beat; sections = sorted(sections, key=lambda s: s["t"])
    hook = [0, 2, 1, 2, 4, 2, 1, 0]                       # powtarzany motyw: stopnie akordu (3 i więcej = oktawa wyżej)
    for b in range(int(n / SR / bar) + 1):
        t0 = b * bar
        mood = [s["mood"] for s in sections if s["t"] <= t0 + bar / 2] or [sections[0]["mood"]]; mood = mood[-1]
        ch = CHORDS.get(mood, CHORDS["zwawa"])[b % 4]; note = lambda k: ch[k % 3] + 12 * (k // 3)
        fill = b % 8 == 7
        for e in range(8):
            t = t0 + e * beat / 2 + (0.02 if e % 2 and mood == "zwawa" else 0)     # lekki swing
            if mood == "zwawa":
                if not (b % 4 == 3 and e in (3, 6)): put(t, tone("marimba", midi(note(hook[(e + (b % 2) * 2) % 8]) + 12)), 0.30 if e % 2 == 0 else 0.22)
                if e in (2, 6) or (e == 5 and b % 2): [put(t, tone("pluck", midi(m)), 0.09) for m in ch]
                if e in (0, 3, 4): put(t, tone("bass", midi(ch[0] - 24 + (7 if e == 3 else 0))), 0.42)
                if e in (0, 4) or (fill and e >= 6): put(t, tone("kick"), 0.42)
                if e in (2, 6): put(t, tone("clap"), 0.13)
                put(t, tone("shaker"), 0.05 if e % 2 else 0.03)
            elif mood == "napiecie":
                put(t, tone("bass", midi(ch[0] - 24)), 0.36 if e % 2 == 0 else 0.22)
                put(t, tone("tick"), 0.07 if e % 2 else 0.12)
                if e % 2 == 0: put(t, tone("kick"), 0.38)
                if e in (0, 3, 6): [put(t, tone("pluck", midi(m + 12)), 0.10) for m in ch]
                if e in (2, 6): put(t, tone("clap"), 0.09)
            else:
                if e % 2 == 0: put(t, tone("pluck", midi(note(hook[e]))), 0.17)
                if e in (0, 5): put(t, tone("bell", midi(note(e % 4) + 12)), 0.12)
                if e in (0, 4): put(t, tone("bass", midi(ch[0] - 24)), 0.36)
                if e == 0: put(t, tone("kick"), 0.28)
                put(t, tone("shaker"), 0.025)
    y = np.tanh(out[:n] * 1.3)
    for k, s in enumerate(sections):                      # taniec Papafritasa ma własne tempo i zaczyna się równo ze słowem
        if s["mood"] != "frytki": continue
        a = int(s["t"] * SR); b = min(n, int(sections[k + 1]["t"] * SR)) if k + 1 < len(sections) else n
        if b > a:                                         # wchodzi od razu, wychodzi krótkim wyciszeniem zamiast ucięcia
            d = frytki(b - a, SR); f = min(len(d) // 3, int(0.5 * SR))
            if b < n: d[-f:] *= np.linspace(1, 0, f)
            y[a:b] = d
    # każdy nastrój tak samo głośny; taniec tylko odrobinę głośniej (był wyraźnie głośniejszy od reszty)
    for k, s in enumerate(sections):
        a = int(s["t"] * SR); b = min(n, int(sections[k + 1]["t"] * SR)) if k + 1 < len(sections) else n
        if b > a: y[a:b] *= (0.2 if s["mood"] == "frytki" else 0.17) / max(1e-4, float(np.sqrt((y[a:b] ** 2).mean())))
    return y


if __name__ == "__main__":
    d = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
    y = bed(int(d * 48000), [{"t": 0, "mood": sys.argv[3]}] if len(sys.argv) > 3 else [{"t": 0, "mood": "zwawa"}, {"t": d * 0.45, "mood": "napiecie"}, {"t": d * 0.75, "mood": "ciepla"}])
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((y / max(1e-6, np.abs(y).max()) * 0.8 * 32767).astype(np.int16).tobytes())
