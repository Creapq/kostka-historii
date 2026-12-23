"""Pauzy w lektorze na walkę bez słów (Michał 23.12.2026: „niech to trwa dłużej, ale wygląda przekozacko”).
usage: python projects/nikt/przerwy.py   (z folderu studio; pierwsze uruchomienie odkłada surowe nagranie do audio/lektor_surowy.wav)
Czyta audio/lektor_surowy.wav + words_surowe.json, wstawia ciszę po wskazanych zdaniach, zapisuje audio/narration.wav + words.json."""
import json, os, shutil, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda n: os.path.join(HERE, n)
PO = {9: 5.2, 10: 1.4, 11: 11.5, 13: 0.5, 20: 4.6, 24: 1.0, 27: 1.6}   # po zdaniu nr: ile sekund
if __name__ == "__main__":
    if not os.path.exists(P("words_surowe.json")): shutil.copy(P("words.json"), P("words_surowe.json")); shutil.copy(P("audio/narration.wav"), P("audio/lektor_surowy.wav"))
    D = json.load(open(P("words_surowe.json"), encoding="utf-8")); W = D["words"]
    with wave.open(P("audio/lektor_surowy.wav")) as w: sr = w.getframerate(); par = w.getparams(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    ends, i = [], 0
    for l in open(P("script.txt"), encoding="utf-8").read().strip().split("\n"): i += len(l.split()); ends.append(i)
    out, prev, shift, moved = [], 0, 0.0, [0.0] * len(W)
    for n, s in sorted(PO.items()):
        e = ends[n - 1]; cut = int((W[e - 1]["end"] * 0.4 + W[e]["t"] * 0.6) * sr); out += [a[prev:cut], np.zeros(int(s * sr), np.int16)]; prev = cut; shift += s
        for k in range(e, len(W)): moved[k] = shift
    out.append(a[prev:]); y = np.concatenate(out)
    for w_, m in zip(W, moved): w_["t"] = round(w_["t"] + m, 3); w_["end"] = round(w_["end"] + m, 3)
    D["speech_end"] = round(D["speech_end"] + shift, 3)
    with wave.open(P("audio/narration.wav"), "wb") as w: w.setparams(par); w.writeframes(y.tobytes())
    json.dump(D, open(P("words.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("mowa do", D["speech_end"], "s; wstawiono", shift, "s")
