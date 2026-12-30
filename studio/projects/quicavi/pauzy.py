"""Raz po każdym nagraniu lektora: wyrównuje głośność zdań i wstawia cisze (początek, wskaźnik, szara pauza, bębny)."""
import json, wave
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parent
with wave.open(str(P/"audio/narration.wav")) as f: par = f.getparams(); a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32)
sr = par.framerate; d = json.loads((P/"words.json").read_text()); w = d["words"]
assert "pauzy" not in d, "cisze już wstawione"
s = [0]
for l in (P/"script.txt").read_text().strip().split("\n"): s.append(s[-1] + len(l.split()))
n = len(s) - 1; rms = lambda x: np.sqrt((x[abs(x) > 160]**2).mean())
R = [rms(a[int(w[s[i]]["t"]*sr):int(w[s[i+1]-1]["end"]*sr)]) for i in range(n)]; ref = np.median(R)
print("dB zdań:", [round(float(20*np.log10(r/ref)), 1) for r in R])
G = [float(np.clip((ref/r)**.8, .55, 2.6)) for r in R]; ts = []; gs = []
for i in range(n): ts += [w[s[i]]["t"], w[s[i+1]-1]["end"]]; gs += [G[i]]*2
a = np.tanh(a*np.interp(np.arange(len(a))/sr, ts, gs)/32768/.95)*.95*32768
mid = lambda k: (w[k]["end"] + w[k+1]["t"])/2
cut = [(0., -1, .45), (mid(s[1]-1), s[1]-1, 1.5), (mid(s[2]-1), s[2]-1, 1.7), (mid(s[5]-1), s[5]-1, .7), (mid(s[6]-1), s[6]-1, .5), (mid(s[7]-1), s[7]-1, .4), (mid(s[12]-1), s[12]-1, .8), (mid(s[14]-1), s[14]-1, .6), (mid(s[15]-1), s[15]-1, .7), (mid(s[17]-1), s[17]-1, .6)]
out = []; p = 0
for t, _, ile in cut: i = int(t*sr); out += [a[p:i], np.zeros(int(ile*sr), np.float32)]; p = i
a = np.concatenate(out + [a[p:]])
for k, x in enumerate(w):
    dt = sum(ile for _, m, ile in cut if k > m); x["t"] = round(x["t"]+dt, 3); x["end"] = round(x["end"]+dt, 3)
d["speech_end"] = round(d["speech_end"] + sum(c[2] for c in cut), 3); d["tail"] = 1.6; d["pauzy"] = True
with wave.open(str(P/"audio/narration.wav"), "wb") as f: f.setparams(par); f.writeframes(a.astype(np.int16).tobytes())
(P/"words.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
k = 0
for i, l in enumerate((P/"script.txt").read_text().strip().split("\n")): print(i, f"{w[s[i]]['t']:.2f}-{w[s[i+1]-1]['end']:.2f}", l)
