"""Oś czasu części 3: z nagrań trzech głosów składa kolejność i zapisuje os.json."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; P = H.parent.parent; FPS = 24
def linie(n):
    ws = json.load(open(P/n/"words.json"))["words"]; out = []; i = 0
    for l in (P/n/"script.txt").read_text().strip().splitlines(): k = len(l.split()); out.append(ws[i:i+k]); i += k
    assert i == len(ws), (n, i, len(ws))
    for l in out: l[0]["w"] = l[0]["w"][0].upper()+l[0]["w"][1:]
    return out
G = {"N": linie("niety3"), "T": linie("niety3_tata"), "S": linie("niety3_syn")}
for a, b in (("nisko.", "Nisko."), ("który?", "Który?")):
    for l in G["N"]:
        for w in l:
            if w["w"] == a: w["w"] = b
t = 0.0; Z = {}; kl = []
def mow(g, i, przerwa):
    global t
    w = G[g][i-1]; a = w[0]["t"]; t += przerwa; Z[f"{g}{i}"] = [t, t+w[-1]["end"]-a]
    kl.append(dict(g=g, nr=i, src=a, end=w[-1]["end"], t=t, slowa=[dict(w=x["w"], t=t+x["t"]-a, end=t+x["end"]-a) for x in w])); t += w[-1]["end"]-a
def zn(n, dt=0): Z.setdefault(n, []).append(t+dt)
def pauza(x): global t; t += x
mow("N", 1, .15); zn("mrug", -.72); pauza(.1); zn("wciaga"); mow("N", 2, .15); zn("zamyka"); pauza(.35); zn("trzask"); pauza(.45); zn("lampa"); mow("T", 1, .2); pauza(.1)
mow("N", 3, .25); pauza(.25); zn("mrugaja"); zn("hit"); mow("N", 4, .6); pauza(.1); mow("N", 5, .35)
mow("N", 6, .35); mow("N", 7, .3); pauza(1.5); mow("T", 2, 0); mow("N", 8, .35); pauza(.45); zn("drapie"); zn("hit", .15); mow("T", 3, .75); pauza(.35)
zn("sms"); mow("N", 9, .35); pauza(.15); zn("lustro"); mow("N", 10, .35); pauza(.35); zn("hit"); mow("N", 11, .7); pauza(.55); zn("obrot"); mow("T", 4, .6); pauza(1.25); zn("stop", -1.0)
zn("puka"); pauza(1.0); mow("N", 12, .2); zn("wizjer"); mow("N", 13, .85); zn("hit", -.2); mow("S", 1, .45); pauza(.6)
mow("N", 14, .1); mow("N", 15, .25); mow("N", 16, .3); pauza(.45); zn("sms"); pauza(2.4); zn("obrot"); pauza(.95); zn("cios"); pauza(.45); zn("koniec")
json.dump(dict(fps=FPS, n=round(t*FPS), Z=Z, glosy=kl), open(H/"os.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for k, v in Z.items(): print(k, [round(x, 2) for x in v], end="; ")
