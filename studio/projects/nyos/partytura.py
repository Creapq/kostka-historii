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
T = lambda n: load(P/f"audio/muzyka/{n}.mp3"); D = load(P.parents[1]/"kreska/muzyka/dramat.mp3")
KON = end(20) + 1.7; STOP = w[13]["end"] + .45; LAD = w[5]["end"] + .95; PAD = end(8)
y = np.zeros((int(KON*SR), 2), np.float32)
def daj(src, od, start, stop, cel, wej=.5, wyj=.6):
    """src od sekundy `od` gra w filmie start..stop, wyrównane do `cel` dB; wej/wyj = przejścia"""
    a = int(start*SR); n = min(int((stop-start)*SR), len(y)-a, len(src)-int(od*SR)); x = src[int(od*SR):int(od*SR)+n].copy()
    glosne = np.sqrt((x**2).mean(1)); x *= 10**(cel/20)/np.sqrt((x[glosne > np.percentile(glosne, 40)]**2).mean()+1e-9)
    i, o = max(1,int(wej*SR)), max(1,int(wyj*SR)); x[:i] *= np.sin(np.linspace(0,np.pi/2,i))[:,None]; x[-o:] *= np.cos(np.linspace(0,np.pi/2,o))[:,None]
    y[a:a+n] += x
def szczyt(x, dl):
    """początek najgłośniejszego okna o długości dl s"""
    e = np.cumsum(np.concatenate([[0], (x[:, 0]**2)])); k = int(dl*SR); return int(np.argmax(e[k:] - e[:-k]))/SR if len(x) > k else 0
def do_szczytu(n, start, stop, cel, **k):
    """gra tak, żeby najmocniejsza sekunda utworu wypadła tuż przed stop"""
    x = T(n); p = szczyt(x, 1.0) + 1.0; od = max(0, p - (stop - start)); daj(x, od, start, stop, cel, **k)
rng = np.random.default_rng(7)
def pasmo(x, lo, hi):
    F = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); F *= 1/(1+(lo/np.maximum(q,1))**6)*1/(1+(q/hi)**6); return np.fft.irfft(F, len(x))
def pisk(start, stop, cel, f0=440, f1=1250, puls=11):
    """klaster smyczków: 16 rozstrojonych głosów sunie w górę i urywa się na stop"""
    n = int((stop-start)*SR); u = np.linspace(0, 1, n); L_ = np.zeros((n, 2))
    for i in range(16):
        r = 2**((i-8)*.55/12 + .02*rng.standard_normal()); fr = f0*r*(f1/f0)**(u**1.6*(.8+.4*rng.random()))*(1+.006*np.sin(2*np.pi*(5+rng.random()*2)*u*(stop-start)+i))
        ph = 2*np.pi*np.cumsum(fr)/SR + rng.random()*6; v = sum(np.sin(k*ph)/k for k in range(1, 7))*(.75+.25*np.sin(2*np.pi*(puls+rng.random())*u*(stop-start)+i)); p = rng.random(); L_[:,0] += v*p; L_[:,1] += v*(1-p)
    L_ = np.stack([pasmo(L_[:,k], 300, 5200) for k in (0,1)], 1); L_ *= (.04+.96*u**2.2)[:,None]
    L_ *= 10**(cel/20)/np.sqrt((L_[-n//4:]**2).mean()); k = int(.02*SR); L_[-k:] *= np.linspace(1,0,k)[:,None]; o = int(start*SR); y[o:o+n] += L_[:len(y)-o].astype(np.float32)
def cofka(x, dl, stop, cel):
    """uderzenie puszczone od tyłu: wsysa w moment stop"""
    z = x[:int(dl*SR)][::-1].copy(); z *= 10**(cel/20)/np.sqrt((z[-SR:]**2).mean()); k = int(.3*SR); z[:k] *= np.linspace(0,1,k)[:,None]; o = int(stop*SR)-len(z); c = max(0,-o); y[o+c:o+len(z)] += z[c:]
def cios(x, od, start, dl, cel):
    z = x[int(od*SR):int((od+dl)*SR)].copy(); z *= 10**(cel/20)/np.sqrt((z[:SR]**2).mean()); k = int(min(.6, dl*.8)*SR); z[-k:] *= np.linspace(1,0,k)[:,None]; o = int(start*SR); n = min(len(z), len(y)-o); y[o:o+n] += z[:n]
def serce(start, stop, b0, b1, cel):
    t = start
    while t < stop:
        for d, g in ((0,1), (.17 if b1 > 90 else .24, .7)):
            n = int(.26*SR); u = np.arange(n)/SR; z = np.tanh(2.2*np.sin(2*np.pi*(58*u + 95*(1-np.exp(-u*28))/28)))*.8*np.exp(-u*15)*np.minimum(1,u*400)*g*10**(cel/20)*2.2; o = int((t+d)*SR)
            if o+n < len(y): y[o:o+n] += z[:,None].astype(np.float32)
        t += 60/(b0+(b1-b0)*(t-start)/(stop-start))
G, C, Dp, A, F_, N, J, I = (T(n) for n in ("a_globus","c_dudni","d_pelznie","e_atak","f_pusto","g_liczba","j_final","i_erupcja")); H = T("h_czerwone")
RED, GO, OCZY = at(13,8), end(16)-.25, at(18,15)
# pomruk pod całym filmem: dwa niskie dźwięki o sekundę małą i „oddech”, siła według grozy
n = len(y); t = np.arange(n)/SR; dron = sum(np.sin(2*np.pi*f*t + .8*np.sin(2*np.pi*.11*k*t))*g for k,(f,g) in enumerate([(36.7,.5),(38.9,.45),(73.4,.8),(77.8,.75),(110,.55),(116.5,.55),(220,.2),(233.1,.2),(311.1,.09),(329.6,.09)],1))
odd = pasmo(rng.standard_normal(n), 180, 900)*(.5+.5*np.sin(2*np.pi*.23*t))**2; dron = dron/np.sqrt((dron**2).mean()) + .5*odd/np.sqrt((odd**2).mean())
S = [(0,-24),(LAD,-21),(STOP,-22),(at(3),-27),(at(3,7),-19),(at(4,4),-34),(at(5),-24),(at(7),-20),(PAD-.02,-17),(PAD,-90),(PAD+.9,-60),(PAD+1.6,-27),(at(11),-22),(at(13),-25),(RED,-18),(at(14),-24),(GO,-17),(at(17),-26),(at(18,10),-25),(OCZY,-18),(at(19),-23),(KON,-19)]
y += (dron*10**(np.interp(t, *zip(*S))/20))[:,None].astype(np.float32)
daj(G, 0, 0, LAD, -19, .02, .05); pisk(LAD-2.2, LAD, -20, 300, 900); cios(C, 0, LAD, 4.2, -13); cios(C, 8, LAD+2.6, 3, -17)   # przeklęta pozytywka, wskaźnik się wbija
daj(D, 0, STOP, STOP+1.6, -12, .01, .7)                                     # szara pauza
daj(T("b_wieczor"), 0, STOP+1.0, at(3)+.5, -23, .4, 1.0)                    # fałszywy spokój
cios(C, 0, at(3,3), 4, -16); cios(C, 4, at(4), 3.4, -17)                    # coś budzi się pod ziemią; „nothing” = prawie cisza
cofka(A, 2.2, at(5,3), -17); cios(I, 17.8, at(5,3), 3.2, -15)               # wychodzi z wody
daj(Dp, 0, at(6)-.3, at(8)+.6, -18, .6, .8); serce(at(6,4), at(8,5), 62, 104, -15); pisk(at(7), end(7), -23, 500, 1000)       # pełznie do ciebie
ATAK = at(8,5); serce(ATAK, PAD-.1, 118, 160, -13); cios(A, 0, ATAK, 2.2, -16); daj(Dp, 5.5, ATAK, PAD-.02, -18, .3, .03); cios(I, 17.8, at(8,9), 3, -15); pisk(ATAK+.2, PAD-.02, -16, 420, 1900, 13)   # duszenie, urwane na „fall”
daj(F_, 0, PAD+.9, at(11)+.3, -26, .8, .8); cios(F_, 13, at(10,4), 4, -23)  # wszyscy nie żyją
cofka(N, 1.6, at(11), -20); daj(N, 0, at(11)-.05, at(12)+.3, -17, .02, .8); daj(N, 7, at(12)-.3, at(13)+.4, -19, .5, 1.0)     # dzwon i niska blacha
daj(H, 1, at(13)-.2, RED, -26, .5, .1); pisk(at(13,6)-.6, RED, -18, 350, 1500); cios(J, 0, RED, 3.2, -12)                     # krzyk i uderzenie na „red”
od = szczyt(I, 1.0) - (GO - at(14)); daj(I, od, at(14), GO+.55, -17, .3, .35) # polowanie aż do „let go”
serce(at(15), GO, 66, 128, -16); pisk(at(16,13), GO, -18, 380, 1700); cios(A, 0, GO, 1.6, -13)
daj(J, 5, end(16)+.5, OCZY, -20, .4, .3); cofka(J, 1.8, OCZY, -18); cios(J, 11, OCZY, 4, -12.5)                                # oczy na dnie
daj(G, 0, at(19)-.2, at(20)+.6, -22, .8, .8); serce(at(19), at(20), 60, 84, -16)                                               # pozytywka wraca przy pytaniu
daj(J, 5, at(20)-.1, KON, -21, .5, .3); pisk(end(20)-1.2, KON-.55, -15, 300, 1900); cios(J, 0, KON-.55, .55, -10)              # ostatni krzyk
K = [(0,0),(KON,0)]
y *= (10**(np.interp(np.arange(len(y))/SR, *zip(*K))/20))[:,None]
y = np.tanh(y/.9)*.9
wyj = P/"audio/muzyka/partytura.mp3"
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-b:a","256k",str(wyj)],input=y.astype(np.float32).tobytes(),check=True)
m = y.mean(1)
for s in range(int(KON)):
    v = 20*np.log10(np.sqrt((m[s*SR:(s+1)*SR]**2).mean())+1e-6); z = [f"{i}" for i in range(21) if s <= at(i) < s+1]; print(s, f"{v:6.1f}", "#"*max(0,int((v+50)/1.3)), *z)
