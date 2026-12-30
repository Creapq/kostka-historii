"""Oś czasu: z nagrań trzech głosów składa kolejność i zapisuje os.json (czasy linii, słów, dźwięków)."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; P = H.parent.parent; FPS = 24
def linie(n):
    ws = json.load(open(P/n/"words.json"))["words"]; out = []; i = 0
    for l in (P/n/"script.txt").read_text().strip().splitlines(): k = len(l.split()); out.append(ws[i:i+k]); i += k
    return out
G = {"N": linie("niety"), "T": linie("niety_tata"), "M": linie("niety_mama")}
t = 0.0; Z = {}; kl = []; dz = []
def mow(g, i, przerwa):
    global t
    w = G[g][i-1]; a = w[0]["t"]; t += przerwa; Z[f"{g}{i}"] = [t, t+w[-1]["end"]-a]
    kl.append(dict(g=g, src=a, end=w[-1]["end"], t=t, slowa=[dict(w=x["w"], t=t+x["t"]-a, end=t+x["end"]-a) for x in w])); t += w[-1]["end"]-a
def dzw(n, dt=0, **k): dz.append(dict(n=n, t=t+dt, **k)); Z.setdefault(n, []).append(t+dt)
def pauza(x): global t; t += x
dzw("puk1"); mow("N", 1, .5); dzw("sms", -.12); mow("N", 2, .28); mow("N", 3, .35); mow("N", 4, .22)
pauza(.25); dzw("puk2"); mow("T", 1, 1.35); mow("N", 5, .3); mow("N", 6, .3); pauza(.75); dzw("sms"); mow("N", 7, .4)
mow("N", 8, .35); Z["gasi"] = [Z["N8"][0]+.62]; mow("N", 9, .35); pauza(.1); Z["pusto"] = [t]; pauza(1.15); dzw("hit"); mow("T", 3, .8); pauza(.45)
dzw("dzwonek"); mow("N", 10, .55); pauza(.2); Z["odbior"] = [t]; mow("M", 1, .25); mow("N", 11, .3); mow("M", 2, .3); Z["koniecM"] = [t+.25]
mow("N", 12, .75); mow("N", 13, .35); pauza(.2); dzw("skrzyp"); pauza(.7); dzw("sms"); mow("N", 14, .4); pauza(.3)
dzw("obrot"); pauza(1.25); dzw("fa"); pauza(1.15); dzw("fb"); pauza(1.15); dzw("hit"); pauza(1.3)
mow("N", 15, .1); dzw("klamka", .05); mow("T", 2, .15); mow("N", 16, .3); mow("N", 17, .3); pauza(.75); Z["cios"] = [t]; pauza(.45); Z["koniec"] = [t]
json.dump(dict(fps=FPS, n=round(t*FPS), Z=Z, glosy=kl, dzw=dz), open(H/"os.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for k, v in Z.items(): print(k, [round(x, 2) for x in v])
