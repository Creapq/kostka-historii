"""Oś czasu: z czterech głosów składa kolejność, piętra i ruch drzwi; zapisuje os.json."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; P = H.parent.parent; FPS = 24
def linie(n):
    ws = json.load(open(P/n/"words.json"))["words"]; out = []; i = 0
    for l in (P/n/"script.txt").read_text().strip().splitlines(): k = len(l.split()); out.append(ws[i:i+k]); i += k
    return out
G = {"N": linie("winda"), "S": linie("winda_sasiad"), "M": linie("winda_mama"), "D": linie("winda_on")}
t = 0.0; Z = {}; kl = []; dz = []
def mow(g, i, przerwa, a=0, b=None, nazwa=None):
    global t
    w = G[g][i-1][a:b]; s = w[0]["t"]; t += przerwa; Z[nazwa or f"{g}{i}"] = [t, t+w[-1]["end"]-s]
    kl.append(dict(g=g, src=s, end=w[-1]["end"], t=t, slowa=[dict(w=x["w"], t=t+x["t"]-s, end=t+x["end"]-s) for x in w])); t += w[-1]["end"]-s
def zn(n, dt=0): Z[n] = [t+dt]
def pauza(x): global t; t += x
S = lambda i: kl[-1]["slowa"][i]["t"]
mow("N", 1, .12); Z["jeden"] = [S(-1)]; pauza(.35)
zn("dom"); mow("N", 2, .1); zn("zam10", -1.5); mow("N", 3, .35); mow("N", 4, .25); pauza(.1)
zn("lustro"); mow("N", 5, .15); zn("jazda", -.35); pauza(.45)
zn("stop9"); mow("N", 6, .2); zn("otw9", -.75); mow("S", 1, .35); Z["panstwu"] = [S(-1)]; pauza(.55); mow("N", 7, .1); mow("S", 2, .3); pauza(.1); zn("zam9"); pauza(.75)
zn("guzik0"); mow("N", 8, .1); Z["gora"] = [S(-1)-.35]; mow("N", 9, .35); pauza(.15)
zn("wsk"); mow("N", 10, .1); Z["p10"] = [Z["N10"][0]-.05]; Z["p11"] = [S(-1)]; pauza(.25); zn("otw11"); pauza(1.5)
mow("M", 1, .1); mow("N", 11, .45); pauza(.35)
zn("zam11"); mow("N", 12, .05, 0, 2, "N12a"); mow("N", 12, .15, 2, 5, "N12b"); pauza(.12); zn("hit"); pauza(1.05); mow("N", 12, .1, 5, None, "N12c"); pauza(.2)
zn("wdol"); mow("N", 13, .3); pauza(.1); zn("zrywa"); pauza(.95); mow("N", 14, .05); pauza(.45)
zn("obrot"); mow("N", 15, .1, 0, 4, "N15a"); pauza(.1); mow("N", 15, .1, 4, None, "N15b"); pauza(.15)
zn("cofnij"); mow("N", 16, .1); pauza(.45); zn("final"); pauza(1.35); mow("D", 1, 0); pauza(.3); zn("cios"); pauza(.7); zn("koniec")
json.dump(dict(fps=FPS, n=round(t*FPS), Z=Z, glosy=kl), open(H/"os.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for k, v in Z.items(): print(k, [round(x, 2) for x in v], end="  ")
