"""Pauzy w lektorze na ciosy (Michał 23.12.2026: „niech to trwa dłużej, ale wygląda przekozacko”; 24.12: „efekty dojebane”).
usage: python projects/pierwszy/przerwy.py   (z folderu studio; pierwsze uruchomienie odkłada surowe nagranie do audio/lektor_surowy.wav)
Czyta audio/lektor_surowy.wav + words_surowe.json, wstawia ciszę po wskazanych słowach, zapisuje audio/narration.wav + words.json."""
import json, os, shutil, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda n: os.path.join(HERE, n)
PO = {(1, 13): 0.25, (7, 11): 0.6, (9, 17): 1.0, (10, 6): 0.35, (11, 3): 0.45, (11, 14): 0.35, (12, 12): 0.3, (12, 17): 0.5, (17, 13): 1.7, (19, 7): 1.3, (19, 8): 0.35, (19, 9): 0.45, (19, 11): 0.8, (19, 18): 0.3, (21, 9): 0.9, (22, 1): 1.7, (23, 6): 1.7, (24, 13): 0.5, (25, 1): 0.4, (25, 7): 0.2, (26, 3): 0.3, (27, 5): 0.3, (28, 5): 0.9}  # (zdanie, po ilu słowach): ile sekund
if __name__ == "__main__":
    if not os.path.exists(P("words_surowe.json")): shutil.copy(P("words.json"), P("words_surowe.json")); shutil.copy(P("audio/narration.wav"), P("audio/lektor_surowy.wav"))
    D = json.load(open(P("words_surowe.json"), encoding="utf-8")); W = D["words"]
    with wave.open(P("audio/lektor_surowy.wav")) as w: sr = w.getframerate(); par = w.getparams(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    ends, i = [], 0
    for l in open(P("script.txt"), encoding="utf-8").read().strip().split("\n"): i += len(l.split()); ends.append(i)
    out, prev, shift, moved = [], 0, 0.0, [0.0] * len(W)
    for (n, q), s in sorted(PO.items()):
        e = (ends[n - 2] if n > 1 else 0) + q; cut = int((W[e - 1]["end"] * 0.4 + W[e]["t"] * 0.6) * sr); out += [a[prev:cut], np.zeros(int(s * sr), np.int16)]; prev = cut; shift += s
        for k in range(e, len(W)): moved[k] = shift
    out.append(a[prev:]); y = np.concatenate(out)
    for w_, m in zip(W, moved): w_["t"] = round(w_["t"] + m, 3); w_["end"] = round(w_["end"] + m, 3)
    assert len(y) / sr >= W[-1]["end"] - 0.05, "nagranie krótsze niż czasy słów"
    D["speech_end"] = round(D["speech_end"] + shift, 3)
    with wave.open(P("audio/narration.wav"), "wb") as w: w.setparams(par); w.writeframes(y.tobytes())
    json.dump(D, open(P("words.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("mowa do", D["speech_end"], "s; wstawiono", shift, "s")
