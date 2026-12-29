"""Składa ścieżkę orkiestry do filmu nyos: fragmenty nagrania ustawione na słowa lektora, krzywa głośności jak dyrygent.
usage: python studio/projects/nyos/partytura.py   (po każdej zmianie nagrania lektora)"""
import json, subprocess
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parent; SR = 48000
w = json.loads((P/"words.json").read_text())["words"]
L = [len(l.split()) for l in (P/"script.txt").read_text().strip().split("\n")]
at = lambda l, k=0: w[sum(L[:l]) + k]["t"]
end = lambda l: w[sum(L[:l + 1]) - 1]["end"]
def load(p):
    r = subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","2","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(r, np.int16).reshape(-1,2).astype(np.float32)/32768
O, F, D = load(P/"audio/muzyka/orkiestra.mp3"), load(P/"audio/muzyka/final.mp3"), load(P.parents[1]/"kreska/muzyka/dramat.mp3")
KON = end(20) + 1.7; STOP = w[15]["end"] + .45; PAD = end(8)
y = np.zeros((int(KON*SR), 2), np.float32)
def daj(src, od, start, stop, cel, wej=.5, wyj=.6):
    """src od sekundy `od` gra w filmie start..stop, wyrównane do `cel` dB; wej/wyj = przejścia"""
    a = int(start*SR); n = min(int((stop-start)*SR), len(y)-a, len(src)-int(od*SR)); x = src[int(od*SR):int(od*SR)+n].copy()
    glosne = np.sqrt((x**2).mean(1)); x *= 10**(cel/20)/np.sqrt((x[glosne > np.percentile(glosne, 40)]**2).mean()+1e-9)
    i, o = max(1,int(wej*SR)), max(1,int(wyj*SR)); x[:i] *= np.sin(np.linspace(0,np.pi/2,i))[:,None]; x[-o:] *= np.cos(np.linspace(0,np.pi/2,o))[:,None]
    y[a:a+n] += x
daj(O, 0, 0, STOP+.05, -21, .02, .25)                               # globus: tykające pizzicato
daj(D, 0, STOP, STOP+1.6, -13, .01, .7)                             # szara pauza
daj(O, 9.5, STOP+1.0, at(3)+.6, -22, .4, 1.2)                       # wieczór: klarnet i harfa
daj(O, 15.2, at(3)-.5, at(4,4)+.5, -20, .8, .8)                     # dudnienie; „Then… nothing” = prawie cisza
daj(O, 22.2, at(5)-.1, at(7)-.6, -20, .3, 1.0)                      # pełznie
t_tutti = at(8,10)                                                  # „No sound comes out”: cała orkiestra
daj(O, 37.0-(t_tutti-(at(7)-1.2)), at(7)-1.2, t_tutti+.15, -16, 1.0, .2)
daj(O, 39.05, t_tutti, PAD-.02, -15.5, .02, .03)                    # urwane dokładnie na „falls”
daj(O, 44.2, PAD+1.0, at(11)+.4, -27, 1.2, 1.2)                     # samotne skrzypce
daj(O, 51.6, at(11)-.7, at(13)+.4, -17, 1.2, 1.2)                   # żałobny chorał
daj(O, 60.95-(at(13,8)+.45-(at(13)-.6)), at(13)-.6, at(13,8)+1.0, -15.5, 1.0, .5)  # blacha na „red”
daj(O, 63.0, at(14), at(16)+.4, -18.5, .15, 1.0)                    # śledztwo
daj(O, 74.0-(end(16)-(at(16)-.6)), at(16)-.6, end(16)+.35, -14, 1.0, .35)          # pełna potęga do „let go”
daj(F, 2.2, end(16)+.15, KON, -17, .3, 1.5)                           # pytanie, nadzieja, finał
# dyrygent: narastanie i oddech
K = [(0,0),(at(3),0),(at(3,7),3),(at(4,4),-6),(at(5),-2),(at(6,12),1),(at(7),0),(PAD,3),(PAD+.1,0),(at(16),-1),(end(16),3),(end(16)+.5,0),(at(19),-.5),(at(20),-2.5),(end(20),-2),(end(20)+.4,1),(KON,1)]
y *= (10**(np.interp(np.arange(len(y))/SR, *zip(*K))/20))[:,None]
y = np.tanh(y/.9)*.9
wyj = P/"audio/muzyka/partytura.mp3"
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-b:a","256k",str(wyj)],input=y.astype(np.float32).tobytes(),check=True)
m = y.mean(1)
for s in range(int(KON)):
    v = 20*np.log10(np.sqrt((m[s*SR:(s+1)*SR]**2).mean())+1e-6); z = [f"{i}" for i in range(21) if s <= at(i) < s+1]; print(s, f"{v:6.1f}", "#"*max(0,int((v+50)/1.3)), *z)
