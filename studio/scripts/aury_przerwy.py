"""Pauzy w lektorze na ciosy i zwroty. Użycie (z folderu studio): python scripts/aury_przerwy.py projects/<p>
Czyta projects/<p>/przerwy.json {"zdanie,po_ilu_słowach": sekundy}; surowe nagranie odkłada raz do audio/lektor_surowy.wav + words_surowe.json."""
import json, os, shutil, sys, wave
import numpy as np
P = lambda n: os.path.join(sys.argv[1], n)
if not os.path.exists(P("words_surowe.json")): shutil.copy(P("words.json"), P("words_surowe.json")); shutil.copy(P("audio/narration.wav"), P("audio/lektor_surowy.wav"))
PO = {tuple(map(int, k.split(","))): v for k, v in json.load(open(P("przerwy.json"), encoding="utf-8")).items()}
D = json.load(open(P("words_surowe.json"), encoding="utf-8")); W = D["words"]
with wave.open(P("audio/lektor_surowy.wav")) as w: sr = w.getframerate(); par = w.getparams(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
ends, i = [], 0
for l in open(P("script.txt"), encoding="utf-8").read().strip().split("\n"): i += len(l.split()); ends.append(i)
out, prev, shift, moved = [], 0, 0.0, [0.0] * len(W)
for (n, q), s in sorted(PO.items()):
    e = (ends[n - 2] if n > 1 else 0) + q; assert e <= ends[n - 1], (n, q)
    if e >= len(W): continue
    cut = int((W[e - 1]["end"] * 0.4 + W[e]["t"] * 0.6) * sr); out += [a[prev:cut], np.zeros(int(s * sr), np.int16)]; prev = cut; shift += s
    for k in range(e, len(W)): moved[k] = shift
out.append(a[prev:]); y = np.concatenate(out)
for w_, m in zip(W, moved): w_["t"] = round(w_["t"] + m, 3); w_["end"] = round(w_["end"] + m, 3)
D["speech_end"] = round(D["speech_end"] + shift, 3)
with wave.open(P("audio/narration.wav"), "wb") as w: w.setparams(par); w.writeframes(y.tobytes())
json.dump(D, open(P("words.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("mowa do", D["speech_end"], "s; wstawiono", round(shift, 2), "s")
