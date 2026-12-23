"""Dociąga czasy słów do prawdziwego nagrania. ElevenLabs podaje czasy przybliżone, które w dłuższym tekście odjeżdżają od głosu
(film „nikt”, 23.12.2026: pod koniec napisy i obraz szły prawie 0,4 s za lektorem).
usage: python dopasuj_slowa.py projects/<nazwa>   (audio/narration.wav + words.json, poprawia words.json; bez --zapisz tylko pokazuje)
Jak: ciche miejsca w nagraniu są przypisywane do przecinków i kropek (po kolei, z możliwie równym przesunięciem),
a słowa między nimi są rozciągane proporcjonalnie."""
import json, re, sys, wave
from pathlib import Path
import numpy as np


def silences(a, sr, least=0.07):
    """[(początek, koniec)] cichych miejsc, w sekundach (krok 5 ms)"""
    k = sr // 200
    lev = np.sqrt((a[:len(a) // k * k].reshape(-1, k).astype(np.float64) ** 2).mean(1))
    lev = np.convolve(lev, np.ones(3) / 3, "same")
    quiet = np.r_[False, lev < max(40.0, np.percentile(lev, 90) * 0.05), False]
    d = np.flatnonzero(np.diff(quiet.astype(int)))
    return [(s / 200, e / 200) for s, e in zip(d[::2], d[1::2]) if (e - s) / 200 >= least]


def match(W, sil, far=0.9, skip=0.05):
    """programowanie dynamiczne: granica po znaku przestankowym -> ciche miejsce, przesunięcie zmienia się łagodnie"""
    B = [i for i in range(len(W) - 1) if re.search(r"[.,?!:…][”\"»]?$", W[i]["w"])]
    states, back = [(0.0, 0.0, -1, None)], []          # (koszt, przesunięcie, ostatnia cisza, ścieżka)
    for i in B:
        c = (W[i]["end"] + W[i + 1]["t"]) / 2; new = [(k + skip, d, j, p) for k, d, j, p in states]
        for j, (s, e) in enumerate(sil):
            off = (s + e) / 2 - c
            if abs(off) > far: continue
            prev = [(k + 3 * (off - d) ** 2 + abs(off - d) * 0.12 - min(0.03, (e - s) * 0.08), p) for k, d, jj, p in states if jj < j]
            if prev:
                k, p = min(prev, key=lambda q: q[0]); new.append((k, off, j, (p, i, j)))
        best = {}
        for st in new:
            if st[2] not in best or st[0] < best[st[2]][0]: best[st[2]] = st
        states = sorted(best.values(), key=lambda q: q[0])[:60]
    out, p = [], min(states, key=lambda q: q[0])[3]
    while p: out.append((p[1], p[2])); p = p[0]
    return out[::-1], len(B)


def fit(W, a, sr):
    """nowe czasy słów [(t, end)] i lista poprawek na granicach"""
    sil = silences(a, sr); pairs, total = match(W, sil)
    loud0 = sil[0][1] if sil and sil[0][0] < 0.02 else 0.0
    last = sil[-1][0] if sil and sil[-1][1] > len(a) / sr - 0.03 else len(a) / sr
    xs, ys = [W[0]["t"]], [loud0]
    for i, j in pairs:
        s, e = sil[j]; x0, x1 = W[i]["end"], max(W[i + 1]["t"], W[i]["end"] + 0.001)
        if x0 <= xs[-1] or s <= ys[-1]: continue
        xs += [x0, x1]; ys += [s, e]
    if W[-1]["end"] > xs[-1] and last > ys[-1]: xs.append(W[-1]["end"]); ys.append(last)
    f = lambda t: float(np.interp(t, xs, ys))
    return [(f(w["t"]), f(w["end"])) for w in W], [ys[k] - xs[k] for k in range(len(xs))], len(pairs), total


def apply(wav, W):
    with wave.open(str(wav)) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    new, off, n, total = fit(W, a, sr)
    return [{**w, "t": round(t, 3), "end": round(max(e, t + 0.02), 3)} for w, (t, e) in zip(W, new)], max(map(abs, off)), n, total


if __name__ == "__main__":
    proj = Path(sys.argv[1]); f = proj / "words.json"; D = json.loads(f.read_text(encoding="utf-8")); old = D["words"]
    D["words"], worst, n, total = apply(proj / "audio" / "narration.wav", old)
    print(f"dopasowane {n} z {total} przerw, największa poprawka {worst:.2f} s")
    for i in range(0, len(old), 12): print(f"{old[i]['w']:>14s} {old[i]['t']:7.2f} -> {D['words'][i]['t']:7.2f} ({D['words'][i]['t'] - old[i]['t']:+.2f})")
    if "--zapisz" in sys.argv:
        D["speech_end"] = D["words"][-1]["end"]; f.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8"); print("zapisane:", f)
