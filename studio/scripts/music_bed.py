"""Żywa muzyka pod Shorty, liczona w kodzie (bez cudzych nagrań). Używa jej mix_audio.py, gdy nie ma --music.
Nastroje: zwawa (112 bpm, marimba, bas, klaskanie: opowieść i żarty), napiecie (ten sam puls, moll, tykanie: gonitwa, strach),
ciepla (spokojniejsze akordy i dzwoneczki: finał), frytki (skoczna cumbia z trąbką do tańca Papafritasa, własna melodia). Wszystkie grają w jednym tempie, więc zmiana wypada równo na takt.
Próba: python scripts/music_bed.py out.wav [sekundy] [nastrój]"""
import sys, wave
import numpy as np

BPM = 112
midi = lambda m: 440.0 * 2 ** ((m - 69) / 12)
CHORDS = {"zwawa": [(60, 64, 67), (67, 71, 74), (57, 60, 64), (65, 69, 72)], "napiecie": [(57, 60, 64), (53, 57, 60), (62, 65, 69), (52, 56, 59)], "ciepla": [(65, 69, 72), (60, 64, 67), (62, 65, 69), (55, 59, 62)],
          "frytki": [(57, 60, 64), (57, 60, 64), (52, 56, 59), (57, 60, 64)]}
# melodia tańca: (ósemka taktu, nuta midi, długość w ósemkach); takty 1 i 3 wołają „pa-pas-fri-tas”, 2 i 4 odpowiadają
FRYTKI = [[(0, 69, 1), (1, 69, 1), (2, 72, 1), (3, 76, 2), (6, 74, 1), (7, 72, 1)], [(0, 74, 1), (2, 72, 1), (3, 71, 1), (4, 69, 3)],
          [(0, 71, 1), (1, 71, 1), (2, 74, 1), (3, 77, 2), (6, 76, 1), (7, 74, 1)], [(0, 76, 1), (1, 74, 1), (2, 72, 1), (3, 71, 1), (4, 69, 2), (7, 81, 1)]]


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
        elif kind.startswith("brass"):   # trąbka; liczba po nazwie = długość w ósemkach
            t = T(int(kind[5:]) * 30 / BPM * 0.9); d = t[-1]; v = 2 * np.pi * f * t + 0.12 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.2, 0, 1)
            y = sum(np.sin(k * v) / k * np.clip(t / (0.006 * k), 0, 1) for k in range(1, 8)) * np.clip((d - t) / 0.04, 0, 1) * (0.7 + 0.3 * np.exp(-t / 0.08)) * 0.6
        elif kind == "guiro": t = T(0.13); y = rng.standard_normal(len(t)) * (np.sin(2 * np.pi * 45 * t) > 0) * np.sin(np.pi * t / 0.13)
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
        ch = CHORDS[mood][b % 4]; note = lambda k: ch[k % 3] + 12 * (k // 3)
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
            elif mood == "frytki":
                for k, m, d in FRYTKI[b % 4]:
                    if k == e: put(t, tone(f"brass{d}", midi(m)), 0.24); put(t, tone("marimba", midi(m + 12)), 0.12)
                if e in (0, 3, 4, 7): put(t, tone("bass", midi(ch[0] - 24 + (7 if e in (3, 7) else 0))), 0.46)
                if e % 2 == 1: [put(t, tone("pluck", midi(m + 12)), 0.09) for m in ch]
                if e % 2 == 0: put(t, tone("kick"), 0.42)
                if e in (2, 6): put(t, tone("clap"), 0.16)
                put(t, tone("guiro" if e % 4 == 0 else "shaker"), 0.05)
            else:
                if e % 2 == 0: put(t, tone("pluck", midi(note(hook[e]))), 0.17)
                if e in (0, 5): put(t, tone("bell", midi(note(e % 4) + 12)), 0.12)
                if e in (0, 4): put(t, tone("bass", midi(ch[0] - 24)), 0.36)
                if e == 0: put(t, tone("kick"), 0.28)
                put(t, tone("shaker"), 0.025)
    y = out[:n]
    return np.tanh(y * 1.3)


if __name__ == "__main__":
    d = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
    y = bed(int(d * 48000), [{"t": 0, "mood": sys.argv[3]}] if len(sys.argv) > 3 else [{"t": 0, "mood": "zwawa"}, {"t": d * 0.45, "mood": "napiecie"}, {"t": d * 0.75, "mood": "ciepla"}])
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((y / max(1e-6, np.abs(y).max()) * 0.8 * 32767).astype(np.int16).tobytes())
