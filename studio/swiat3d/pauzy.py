"""Lektor do filmu: pauzy między częściami historii, wyrównane szepty i żółte słowa.
usage: pauzy.py <projekt>
Czyta z projektu audio/narration.wav, words.json, script.txt, lektor.txt i pauzy.json (może go nie być):
  {"po": {"5": 0.45}, "slowo": {"9:0": 0.28}}  sekundy ciszy po linii 5 i po słowie 0 w linii 9 (numery od 0)
Zapisuje /tmp/swiat3d/<projekt>/nar.wav i words.json."""
import json
import os
import re
import sys
import wave

import numpy as np

proj = sys.argv[1]
P = f"{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/projects/{proj}"
ROB = f"/tmp/swiat3d/{proj}"
os.makedirs(ROB + "/pl", exist_ok=True)

w = wave.open(f"{P}/audio/narration.wav")
sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, w.getnchannels()).mean(1) / 32768
d = json.load(open(f"{P}/words.json"))
W = d["words"]
L = [z.split() for z in open(f"{P}/script.txt") if z.strip()]
if sum(map(len, L)) != len(W):
    sys.exit(f"script.txt ma {sum(map(len, L))} słów, a words.json {len(W)}: nagraj lektora jeszcze raz")

# żółte słowa w napisach = WIELKIE w lektor.txt
lek = [q for q in re.sub(r"\[[^\]]*\]", " ", open(f"{P}/lektor.txt").read()).split() if re.search(r"\w", q)]
emfaza = [i for i, q in enumerate(lek) if len(re.sub(r"\W", "", q)) > 1 and re.sub(r"\W", "", q).isupper()]
if len(lek) != len(W):
    print(f"UWAGA: lektor.txt ma {len(lek)} słów, nagranie {len(W)}: żółte słowa mogą się przesunąć")

pz = json.load(open(f"{P}/pauzy.json")) if os.path.exists(f"{P}/pauzy.json") else {}
start = np.cumsum([0] + [len(z) for z in L])
cut = {int(start[i + 1]) - 1: .10 for i in range(len(L) - 1)}
cut |= {int(start[int(a) + 1]) - 1: s for a, s in pz.get("po", {}).items()}
for k, s in pz.get("slowo", {}).items():
    a, b = map(int, k.split(":"))
    cut[int(start[a]) + b] = s

# szept podciągnięty mniej więcej do -25 dB, reszta bez zmian
g = np.ones(len(x), np.float32)
for i, z in enumerate(L):
    a, b = W[start[i]]["t"], W[start[i + 1] - 1]["end"]
    seg = x[int(a * sr):int(b * sr)]
    db = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
    g[max(0, int((a - .08) * sr)):int((b + .08) * sr)] = 10 ** (float(np.clip((-23 - db) * .75, -3, 8)) / 20)
kk = int(.05 * sr)
x = x * np.convolve(g, np.ones(kk) / kk, "same")

out, pos, add, new = [], 0, 0.0, []
n, f = int(.02 * sr), int(.012 * sr)
for i, q in enumerate(W):
    new.append({**q, "t": round(q["t"] + add, 3), "end": round(q["end"] + add, 3)})
    if cut.get(i, 0) > 0 and i + 1 < len(W):
        lo, hi = int(q["end"] * sr), int(W[i + 1]["t"] * sr)
        hi = max(hi, lo + int(.03 * sr))
        # tniemy w najcichszym miejscu między słowami
        m = min((np.sqrt((x[j:j + n] ** 2).mean()), j + n // 2) for j in range(max(0, lo - n), hi + n, n // 4))[1]
        a = x[pos:m].copy()
        a[-f:] *= np.linspace(1, 0, f)
        out += [a, np.zeros(int(cut[i] * sr), np.float32)]
        x[m:m + f] *= np.linspace(0, 1, f)
        pos = m
        add += cut[i]
y = np.concatenate(out + [x[pos:]])
y /= max(1, abs(y).max() / .97)
o = wave.open(f"{ROB}/nar.wav", "wb")
o.setnchannels(1)
o.setsampwidth(2)
o.setframerate(sr)
o.writeframes((y * 32767).astype(np.int16).tobytes())
o.close()
json.dump({"speech_end": round(d["speech_end"] + add, 3), "tail": pz.get("ogon", 1.4), "words": new, "emfaza": emfaza},
          open(f"{ROB}/words.json", "w"), ensure_ascii=False)
print("dodane pauzy", round(add, 2), "s, koniec mowy", round(d["speech_end"] + add, 2), "s")
