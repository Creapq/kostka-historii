"""Składa ścieżkę orkiestry do filmu quicavi: fragmenty nagrania ustawione na słowa lektora, krzywa głośności jak dyrygent.
usage: python studio/projects/quicavi/partytura.py   (po każdej zmianie nagrania lektora)"""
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
G, B, C, D_, E, F_, W, H, I, J = (T(n) for n in ("a_globus","b_noc","c_krol","d_taniec","e_potwory","f_jaskinia","g_wyspa","h_trucizna","i_sad","j_final"))
MEAT = at(2,15); WAR = at(3,15); OTW = at(4,15); DARK = at(5,2); CZW = at(5,23); FOR = at(6,6); INV = at(7,6); BABY = at(7,13); PAY = at(8,13); DIE = at(8,19); DEAD = at(9,15); GRAVE = at(11,5); BAJ = end(12)-0; TALE = at(12,4)+.35; JUDGE = at(12,17); NIC = at(14); FED = at(16,20); YOU = at(17,11)
def krok(start, stop, co, cel):
    """ciężkie kroki w błocie: niski, matowy stuk z chrzęstem"""
    t = start; k = 0
    while t < stop:
        n = int(.3*SR); u = np.arange(n)/SR; z = (np.sin(2*np.pi*(48*u+70*(1-np.exp(-u*35))/35))*np.exp(-u*13) + .3*pasmo(rng.standard_normal(n), 300, 1400)*np.exp(-u*24))*10**(cel/20)*2.2; o = int(t*SR); p_ = .35 if k % 2 else .65
        if o+n < len(y): y[o:o+n] += np.stack([z*(1-p_), z*p_], 1).astype(np.float32)*1.5
        t += co; k += 1
def skrzypki(t0, t1, b0, b1, c0, c1, ton=293.7):
    """fałszująca skrzypka czarownika: krótka, kulejąca figura, coraz szybciej, urwana na t1"""
    nuty = [0,1,6,1,0,3,1,-1,0,1,6,7,6,3,1,0]; t = t0; k = 0
    while t < t1-.04:
        u = (t-t0)/(t1-t0); dl = 60/(b0+(b1-b0)*u)/2*(1.35 if k % 2 == 0 else .65); m = int(min(dl*1.05, t1-t)*SR); q = np.arange(m)/SR; fr = ton*2**((nuty[k%16]+.35*rng.standard_normal())/12)
        z = sum(np.sin(2*np.pi*j*fr*q*(1+.004*np.sin(2*np.pi*6*q)))/j for j in range(1,9)) + .8*sum(np.sin(2*np.pi*j*fr*1.062*q)/j for j in range(1,6)) + .5*rng.standard_normal(m)
        z = pasmo(z, 350, 4200)*np.minimum(1, q*60)*np.exp(-q*3.2)*10**((c0+(c1-c0)*u)/20)*.55; f_ = min(200, m); z[-f_:] *= np.linspace(1,0,f_); o = int(t*SR)
        if o+m < len(y): y[o:o+m] += np.stack([z*.62, z*.38], 1).astype(np.float32)
        t += dl; k += 1
n = len(y); t = np.arange(n)/SR; dron = sum(np.sin(2*np.pi*f*t + .8*np.sin(2*np.pi*.09*k*t))*g for k,(f,g) in enumerate([(32.7,.5),(34.6,.5),(65.4,.8),(69.3,.75),(98,.5),(103.8,.5),(196,.2),(207.6,.2),(277.2,.09),(293.7,.09)],1))
odd = pasmo(rng.standard_normal(n), 140, 700)*(.5+.5*np.sin(2*np.pi*.27*t))**2; dron = dron/np.sqrt((dron**2).mean()) + .6*odd/np.sqrt((odd**2).mean())
S = [(0,-24),(LAD,-21),(STOP,-22),(at(2),-28),(MEAT,-21),(at(3),-24),(WAR,-18),(at(4),-27),(OTW,-18),(at(5)-.4,-22),(DARK,-16),(at(5,18),-20),(CZW,-15),(end(5)+.3,-24),(at(6),-26),(FOR,-18),(at(7),-24),(INV,-18),(at(7,7),-27),(BABY,-19),(at(8),-26),(PAY,-19),(DIE,-17),(at(9),-27),(DEAD,-18),(at(10),-25),(at(11),-30),(GRAVE,-17),(TALE,-19),(TALE+.1,-60),(at(12,5),-36),(JUDGE,-23),(at(13),-25),(NIC-.35,-17),(NIC-.3,-90),(end(14)+.2,-60),(at(15),-32),(at(16),-28),(at(16,10),-21),(FED,-14),(FED+.9,-26),(at(17),-26),(YOU,-17),(at(18),-24),(KON,-17)]
y += (dron*10**(np.interp(t, *zip(*S))/20))[:,None].astype(np.float32)
def uderz(x, kiedy, dl=2.6, cel=-13): cios(x, max(0, szczyt(x, .6)), kiedy, dl, cel)
daj(G, 0, 0, LAD, -19, .02, .05); pisk(LAD-2.2, LAD, -20, 300, 900); uderz(E, LAD, 3.4, -13)                                # koło losu, wskaźnik się wbija
daj(D, 0, STOP, STOP+1.6, -12, .01, .7)                                                                                      # szara pauza
daj(B, 0, STOP+1.0, at(3)+.2, -20, .4, .5); cofka(E, 1.3, MEAT, -18); uderz(I, MEAT, 2.2, -14); serce(at(2,17), at(3), 62, 78, -17)   # noc, worek
daj(C, 0, at(3)-.1, WAR+.1, -20, .2, .1); cofka(D_, 1.2, WAR, -17); uderz(C, WAR, 2.4, -12)                                   # król czarowników
krok(at(4), at(4,5)-.1, .42, -19); daj(B, 9, at(4), at(4,6), -23, .4, .3)                                                     # wąwóz: kroki
skrzypki(at(4,5)-.05, OTW-.05, 118, 230, -19, -14); do_szczytu("d_taniec", at(4,5), OTW+.1, -18, wej=.4, wyj=.05)             # taniec przyspiesza i urywa się
uderz(D_, OTW, 1.8, -13); daj(F_, 0, OTW+.1, DARK, -20, .3, .05); pisk(at(5)-.4, DARK, -18, 340, 1500)                        # zbocze się otwiera
uderz(E, DARK, 2.0, -11); daj(E, 0, DARK+.1, at(5,18)+.2, -15, .05, .8); krok(DARK+.3, at(5,18), .21, -15)                     # wybiegają
serce(at(5,18), CZW, 90, 170, -16); pisk(at(5,20), CZW, -17, 420, 1900, 13); uderz(J, CZW, 2.0, -11)                          # na czterech nogach
serce(at(6)-.5, FOR, 66, 84, -15); daj(F_, 4, at(6)-.4, FOR, -23, .3, .1); uderz(I, FOR, 2.2, -13)                             # dla kogo mięso
daj(F_, 9, FOR+.5, at(7,8), -20, .4, .8); uderz(C, INV, 2.4, -14); daj(F_, 16, at(7,7), at(8)+.2, -22, .6, .5); cofka(E, 1.2, BABY, -18); uderz(H, BABY, 2.0, -15)   # invunche, pusta kołyska
daj(W, 0, at(8)-.2, at(9)+.3, -20, .3, .6); uderz(E, PAY, 1.4, -14); pisk(at(8,16), DIE, -20, 360, 1300); uderz(W, DIE, 2.4, -13)   # haracz, owce
daj(H, 0, at(9), DEAD, -22, .5, .05); serce(at(9,7), DEAD, 64, 108, -17); uderz(I, DEAD, 1.8, -13)                             # zlecenie
daj(H, 8, at(10)-.2, at(11), -21, .4, .4); serce(at(10), at(10,7), 70, 88, -17)                                                # cena
daj(W, 11, at(11)-.1, TALE, -23, .5, .02); cofka(D_, 1.2, GRAVE, -18); uderz(W, GRAVE, 2.0, -13)                               # grób; „fairy tale?” ucina muzykę
daj(I, 0, at(12,5), JUDGE, -25, .8, .05); uderz(C, JUDGE, 2.0, -16); daj(I, 6, JUDGE+.2, at(13), -22, .3, .3)                  # sąd
do_szczytu("i_sad", at(13), NIC-.32, -17, wej=.4, wyj=.01); serce(at(13,7), NIC-.4, 72, 150, -16); pisk(at(13,12), NIC-.32, -17, 350, 1700, 13)   # szukają, narasta i urywa się w pustkę
daj(B, 12, at(15)-.2, at(16)+.2, -23, .5, .5); skrzypki(at(15,5), end(15)+.3, 84, 78, -27, -26, 220)                           # wychodzą wolni, daleka skrzypka
daj(H, 3, at(16), at(16,10), -23, .4, .4); do_szczytu("j_final", at(16,10), FED+.05, -16, wej=.6, wyj=.03); serce(at(16,10), FED, 60, 148, -14); pisk(at(16,17), FED, -15, 320, 1900, 13); uderz(J, FED, 2.6, -10); uderz(E, FED, 1.6, -13)   # głodne
krok(at(17), at(17,4), .5, -18); daj(B, 0, at(17)-.1, YOU, -21, .4, .05); pisk(at(17,8), YOU, -20, 300, 1300, 7); uderz(C, YOU, 2.2, -13)   # obcy z workiem
daj(J, 0, at(18)-.2, KON, -20, .5, .3); skrzypki(at(18), KON-.55, 72, 170, -25, -17, 246.9); pisk(end(18)-1.0, KON-.55, -15, 300, 1900); uderz(J, KON-.55, .55, -10)
# ciszej pod zdaniami, które ginęły w orkiestrze
dol = [(0,0)]
for l, w0, l1, ile in ((3,10,3,-1.5),(4,5,4,-3),(5,3,5,-5),(7,0,7,-2),(8,0,8,-2),(11,1,11,-2),(13,0,13,-2),(16,0,16,-3.5),(17,0,17,-1.5),(18,0,18,-1)):
    p, q = at(l, w0), end(l1); dol += [(p-.12,0),(p,ile),(q-.05,ile),(q+.15,0)]
y *= (10**(np.interp(np.arange(len(y))/SR, *zip(*dol))/20))[:,None].astype(np.float32)
y = np.tanh(y/.9)*.9
wyj = P/"audio/muzyka/partytura.mp3"
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-b:a","256k",str(wyj)],input=y.astype(np.float32).tobytes(),check=True)
m = y.mean(1)
for s in range(int(KON)):
    v = 20*np.log10(np.sqrt((m[s*SR:(s+1)*SR]**2).mean())+1e-6); z = [f"{i}" for i in range(19) if s <= at(i) < s+1]; print(s, f"{v:6.1f}", "#"*max(0,int((v+50)/1.3)), *z)
