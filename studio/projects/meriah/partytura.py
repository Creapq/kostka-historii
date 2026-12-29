"""Składa ścieżkę orkiestry do filmu meriah: fragmenty nagrania ustawione na słowa lektora, krzywa głośności jak dyrygent.
usage: python studio/projects/meriah/partytura.py   (po każdej zmianie nagrania lektora)"""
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
KON = end(18) + 1.6; STOP = end(1) + .45; LAD = w[5]["end"] + .95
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
G, B, K_, L_, E, F_, Z, H, I, J = (T(n) for n in ("a_globus","b_sprzedany","c_dobroc","d_lancuch","e_ziemia","f_taniec","g_lzy","h_pole","i_list","j_final"))
CISZA = next(x["t"] for x in w if x["w"] == "stop.") + .12
KAJ = at(5,10)+.2; MER = at(6,8); OCZY = at(6,14); RED = at(7,15); ZNOW = at(15,18); WHY = at(17,9)
def bebny(t0, t1, b0, b1, c0, c1):
    """bębny rytuału: niski, wysoki, niski-niski, wysoki; coraz szybciej, urwane na t1"""
    t, k = t0, 0
    while t < t1 - .03:
        u = (t-t0)/(t1-t0); a = 10**((c0+(c1-c0)*u)/20); wz = [(1,1),(0,.45),(1,.75),(1,.8),(0,.6),(0,.4)][k % 6]
        m = int(.42*SR); q = np.arange(m)/SR
        if wz[0]: z = np.sin(2*np.pi*(62*q + 60*(1-np.exp(-q*30))/30))*np.exp(-q*9) + .25*rng.standard_normal(m)*np.exp(-q*90)
        else: z = np.sin(2*np.pi*(210*q + 50*(1-np.exp(-q*40))/40))*np.exp(-q*20)*.7 + .3*rng.standard_normal(m)*np.exp(-q*60)
        z = np.tanh(1.8*z)*a*wz[1]*2.4; o = int(t*SR); lim = min(m, int(t1*SR)-o, len(y)-o); p_ = .5+.28*np.sin(k*2.1)
        y[o:o+lim] += np.stack([z[:lim]*(1-p_), z[:lim]*p_], 1).astype(np.float32)*1.4
        t += 60/(b0+(b1-b0)*u**1.3)/2; k += 1
n = len(y); t = np.arange(n)/SR; dron = sum(np.sin(2*np.pi*f*t + .8*np.sin(2*np.pi*.11*k*t))*g for k,(f,g) in enumerate([(34.6,.5),(36.7,.45),(69.3,.8),(73.4,.75),(103.8,.55),(110,.5),(207.6,.2),(220,.2),(293.7,.09),(311.1,.09)],1))
odd = pasmo(rng.standard_normal(n), 180, 900)*(.5+.5*np.sin(2*np.pi*.23*t))**2; dron = dron/np.sqrt((dron**2).mean()) + .5*odd/np.sqrt((odd**2).mean())
S = [(0,-24),(LAD,-21),(STOP,-22),(at(2),-28),(at(2,13),-22),(at(4),-32),(at(4,16),-26),(at(5),-26),(KAJ,-19),(at(6),-25),(OCZY,-17),(at(7),-24),(RED,-17),(at(8),-27),(at(9),-24),(at(11),-22),(at(12),-18),(CISZA-.01,-16),(CISZA,-90),(CISZA+1.9,-60),(at(13),-34),(at(13,6),-23),(at(14),-27),(at(15),-26),(ZNOW,-17),(at(16),-28),(at(17),-26),(WHY,-18),(at(18),-24),(KON,-18)]
y += (dron*10**(np.interp(t, *zip(*S))/20))[:,None].astype(np.float32)
daj(G, 0, 0, LAD, -19, .02, .05); pisk(LAD-2.2, LAD, -20, 300, 900); cios(L_, 0, LAD, 3.6, -13); cios(E, 0, LAD+2.2, 3.4, -18)      # koło losu, wskaźnik się wbija
daj(D, 0, STOP, STOP+1.6, -12, .01, .7)                                                                                        # szara pauza
daj(B, 0, STOP+1.0, at(4)+.4, -20, .4, .9); cofka(L_, 1.4, at(2,13), -19); cios(E, 4, at(2,13), 3, -15)                          # „sold”
daj(K_, 0, at(4)-.2, at(5)+.4, -21, .4, .8); pisk(at(4,16), end(4)+.1, -25, 300, 700, 6)                                          # za słodko: uśmiechy kwaśnieją
daj(E, 6, at(5), KAJ, -23, .6, .1); cofka(L_, 1.6, KAJ, -17); do_szczytu("d_lancuch", KAJ-.1, at(6)+.2, -16, wej=.05); cios(I, max(0,szczyt(I,1.0)), KAJ, 1.6, -14)   # łańcuch
serce(at(6), MER, 70, 100, -17); cios(L_, 0, MER, 2.6, -13); daj(E, 0, MER+.3, OCZY, -18, .4, .2); cios(J, szczyt(J,1.0), OCZY, 2.6, -14)                                # Meriah; oczy pod ziemią
daj(E, 5, OCZY+.6, RED, -20, .6, .1); serce(at(7,7), RED, 72, 126, -15); pisk(at(7,10), RED, -18, 380, 1600); cios(I, max(0,szczyt(I,1.0)), RED, 2.8, -12)               # „red”
daj(Z, 0, RED+1.2, at(9)+.3, -21, .8, .8)                                                                                       # obcięte włosy: wiolonczela
bebny(at(8,11), at(9), 84, 92, -34, -25); bebny(at(9), at(10), 96, 118, -20, -14); daj(F_, 0, at(9)-.1, at(10)+.2, -18, .3, .5); pisk(at(9,5), at(9,11), -21, 400, 1300)
bebny(at(10), at(11), 88, 96, -27, -24); daj(Z, 7, at(10)-.1, at(11,4), -18, .3, .8)                                             # płacz, bębny daleko
bebny(at(11), CISZA, 100, 210, -23, -11); do_szczytu("f_taniec", at(11,2), CISZA, -15, wej=1.2, wyj=.01); serce(at(11,4), CISZA-.1, 80, 150, -17); pisk(at(11,10), CISZA, -15, 350, 1900, 13)   # narasta i urywa się na „stop”
daj(H, 0, CISZA+2.1, at(14)+.6, -23, 1.0, .8); cios(E, 0, at(13,6), 3.4, -17)                                                     # pusto; „every field”
daj(H, 6, at(14)+.2, at(15)+.2, -24, .6, .6); cios(L_, 0, at(14,16), 3, -18)                                                      # 1852
od = max(0, szczyt(I, 1.0)-(ZNOW-at(15))); daj(I, od, at(15), ZNOW+.05, -18, .4, .1); serce(at(15,10), ZNOW, 70, 132, -16); pisk(at(15,13), ZNOW, -18, 380, 1800); cofka(L_, 1.2, ZNOW, -16); cios(I, max(0,szczyt(I,1.0)), ZNOW, 2.6, -11); bebny(ZNOW-1.2, ZNOW, 130, 190, -24, -15)
daj(B, 6, at(16)+.2, at(17)+.3, -22, .9, .9)                                                                                     # słup w muzeum, kołysanka
daj(K_, 2, at(17)-.1, WHY, -21, .3, .05); pisk(at(17,3), WHY, -20, 300, 1300, 7); cios(L_, 0, WHY, 2.4, -13)                       # uśmiechy wracają
daj(J, 3, at(18)-.2, KON, -20, .5, .3); bebny(at(18), KON-.55, 76, 140, -26, -15); pisk(end(18)-1.0, KON-.55, -15, 300, 1900); cios(J, szczyt(J,1.0), KON-.55, .55, -10)
y = np.tanh(y/.9)*.9
wyj = P/"audio/muzyka/partytura.mp3"
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-b:a","256k",str(wyj)],input=y.astype(np.float32).tobytes(),check=True)
m = y.mean(1)
for s in range(int(KON)):
    v = 20*np.log10(np.sqrt((m[s*SR:(s+1)*SR]**2).mean())+1e-6); z = [f"{i}" for i in range(19) if s <= at(i) < s+1]; print(s, f"{v:6.1f}", "#"*max(0,int((v+50)/1.3)), *z)
