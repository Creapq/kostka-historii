"""Oś czasu części 2: z nagrań trzech głosów składa kolejność i zapisuje os.json."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; P = H.parent.parent; FPS = 24
def linie(n):
    ws = json.load(open(P/n/"words.json"))["words"]; out = []; i = 0
    for l in (P/n/"script.txt").read_text().strip().splitlines(): k = len(l.split()); out.append(ws[i:i+k]); i += k
    assert i == len(ws), (n, i, len(ws)); return out
G = {"N": linie("niety2"), "T": linie("niety2_tata"), "M": linie("niety2_mama")}
t = 0.0; Z = {}; kl = []; dz = []
def mow(g, i, przerwa, kto=None):
    global t
    w = G[g][i-1]; a = w[0]["t"]; t += przerwa; Z[f"{g}{i}"] = [t, t+w[-1]["end"]-a]
    kl.append(dict(g=g, nr=i, src=a, end=w[-1]["end"], t=t, slowa=[dict(w=x["w"], t=t+x["t"]-a, end=t+x["end"]-a) for x in w])); t += w[-1]["end"]-a
def zn(n, dt=0): Z.setdefault(n, []).append(t+dt)
def pauza(x): global t; t += x
zn("puk"); mow("N", 1, .2); mow("N", 2, .2); pauza(.15); zn("zamek"); mow("N", 3, .2); zn("otw", .1); pauza(1.0)
mow("N", 4, .2); mow("T", 1, .3); pauza(.15); zn("obrot"); pauza(.45); zn("hit"); mow("N", 5, .45); mow("T", 2, .3)
mow("N", 6, .2); mow("N", 7, .25); zn("walenie", -.1); pauza(.35); mow("T", 3, .3); pauza(.45); zn("dzwonek"); mow("N", 8, .4); pauza(.2); zn("odbior"); mow("M", 1, .25)
pauza(.35); zn("hit"); pauza(1.0); zn("glitch"); mow("N", 9, .1); mow("N", 10, .25); pauza(.35); zn("sms"); mow("N", 11, .4); pauza(.1); zn("patrzy"); pauza(1.5)
zn("polnoc"); mow("N", 12, .2); zn("gasnie", -.15); pauza(.3); zn("kroki"); pauza(2.3); zn("zapala"); zn("hit"); mow("N", 13, .8); mow("T", 4, .3); mow("N", 14, .35); zn("oczy"); pauza(1.35); zn("mrug"); pauza(1.25)
mow("N", 15, .1); mow("N", 16, .25); mow("N", 17, .3); pauza(.55); zn("sms"); pauza(1.9); zn("winda"); pauza(.35); zn("obrot"); pauza(.75); zn("drzwiw"); pauza(1.55); zn("cios"); pauza(.45); zn("koniec")
json.dump(dict(fps=FPS, n=round(t*FPS), Z=Z, glosy=kl), open(H/"os.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for k, v in Z.items(): print(k, [round(x, 2) for x in v])
