"""Montaż: usage: python zloz.py obraz.mp4 wyjscie.mp4 [--podglad]  (napisy, zasady, tętno, karty A/B, dźwięk)"""
import json, sys, subprocess, math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).resolve().parent; P = H.parent; O = json.load(open(H/"os.json")); Z = O["Z"]; FPS = O["fps"]; N = O["n"]; W, Hh = 1080, 1920
src, out = sys.argv[1:3]; SR = 48000
F = str(H/"../../../kreska/fonty/Poppins-ExtraBold.ttf"); ft = lambda s: ImageFont.truetype(F, s)
A = lambda k: Z[k][0]
ZOL = "#ffd21f"
# ---------- napisy
MOC = set("lewego mrugnął mieszkania wizjer obaj nauczyli tata mały mój lustro nikogo ja puka nisko otwieram nie prawdziwy który?".split())
czysc = lambda w: w.lower().strip(".,:?!„”…")
kaw = []
for k in O["glosy"]:
    cur = []
    for i, w in enumerate(k["slowa"]):
        s = w["w"].replace("Be:", "B:"); cur.append((s, w))
        nast = k["slowa"][i+1]["w"] if i+1 < len(k["slowa"]) else ""
        dl = sum(len(x[0])+1 for x in cur)
        if s[-1] in ".,:?!…”" and dl > 3 or dl+len(nast) > 15 or not nast or len(cur) >= 3:
            kaw.append(dict(g=k["g"], nr=k["nr"], sl=cur, a=cur[0][1]["t"], b=cur[-1][1]["end"])); cur = []
for a, b in zip(kaw, kaw[1:]): a["b"] = min(b["a"], a["b"]+.35)
def napis(d_img, t, y0=1150):
    for k in kaw:
        if k["a"]-.03 <= t < k["b"]:
            age = t-k["a"]; sz = int(84*(1+.14*max(0, 1-(age+.03)/.1))); f = ft(sz); im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            linie = [[]]; 
            for s, w in k["sl"]:
                L = linie[-1]+[(s, w)]
                if d.textlength(" ".join(x[0] for x in L), font=f) > 900 and linie[-1]: linie.append([(s, w)])
                else: linie[-1] = L
            y = 210-(len(linie)-1)*52
            for L in linie:
                tw = d.textlength(" ".join(x[0] for x in L), font=f); x = (W-tw)/2
                for s, w in L:
                    kol = ZOL if czysc(s) in {czysc(m) for m in MOC}|{"on"} and not (k["g"] == "N" and k.get("nr") in (4, 5) and czysc(s) == "nie") else "white"
                    if k["g"] == "T": kol = "#ff5a4d"
                    if k["g"] == "S": kol = "#8fd0ff"
                    d.text((x, y), s, font=f, fill=kol, anchor="lm", stroke_width=11, stroke_fill="black"); x += d.textlength(s+" ", font=f)
                y += 104
            sh = im.filter(ImageFilter.GaussianBlur(10)); a = sh.split()[3].point(lambda v: int(v*.8)); bl = Image.new("RGBA", im.size, (0, 0, 0, 255)); bl.putalpha(a)
            d_img.paste(bl, (0, y0+8), bl); d_img.paste(im, (0, y0), im); return
# ---------- nakładki
def pigulka(w, h, r, kol, a): im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w-1, h-1), r, fill=(*kol, a)); return im
def baner(t):  # SMS z własnego numeru, tuż przed końcem
    a = t-Z["sms"][1]
    if not 0 <= a < Z["obrot"][1]-Z["sms"][1]+.1: return None, 0
    im = pigulka(960, 250, 46, (28, 32, 40), 248); d = ImageDraw.Draw(im); d.ellipse((34, 70, 144, 180), fill="#6b7078"); d.text((89, 125), "JA", font=ft(54), fill="white", anchor="mm")
    d.text((176, 50), "Ja (mój numer) · teraz", font=ft(38), fill="#b9c2d0", anchor="lm"); d.text((176, 120), "NIE OTWIERAJ.", font=ft(64), fill="white", anchor="lm"); d.text((176, 198), "To nie ja.", font=ft(64), fill="white", anchor="lm"); return im, 1-(1-min(1, a/.14))**3
ZAS = [(A("N3")-.1, "CZĘŚĆ 3", "WERSJA A: IDĘ Z LEWYM"), (A("N5")+.4, "SMS 4", "PRAWDZIWY TATA MRUGA?"), (A("N9")+1.2, "SMS 5", "SPÓJRZ W LUSTRO")]
def zasady(img, t):
    if t >= A("N14")-.1: return
    for i, (s, n, tx) in reversed(list(enumerate(ZAS))):
        if t >= s:
            f = ft(38); w = int(f.getlength(n)+f.getlength(tx)+110); q = 1-(1-min(1, (t-s)/.18))**3
            im = pigulka(w, 78, 39, (12, 13, 17), 190); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 44+f.getlength(n), 70), 31, fill="#d8232a"); d.text((26, 39), n, font=f, fill="white", anchor="lm"); d.text((66+f.getlength(n), 39), tx, font=f, fill="white", anchor="lm")
            img.paste(im, (int((W-w)/2), int(180-70*(1-q))), im); return
def karty(img, t):  # A otwieram mu, B nie otwieram
    if t < A("N14"): return
    tb = A("N15")
    for i, (lit, tx, k, s) in enumerate((("A", "OTWIERAM", (30, 98, 220), A("N14")), ("B", "NIE OTWIERAM", (200, 28, 36), tb))):
        if t < s: continue
        q = 1-(1-min(1, (t-s)/.2))**3; akt = (t < tb) == (i == 0) if t < A("N16") else (int((t-A("N16"))*3) % 2 == i)
        z = 1+.03*akt; w, h = int((430, 560)[i]*z), int(136*z); im = pigulka(w, h, 40, k, 245 if akt else 205); d = ImageDraw.Draw(im); d.ellipse((16, h/2-46, 108, h/2+46), fill="white"); d.text((62, h/2), lit, font=ft(64), fill=k, anchor="mm"); d.text((124, h/2), tx, font=ft(52), fill="white", anchor="lm")
        if akt: d.rounded_rectangle((2, 2, w-3, h-3), 40, outline="white", width=6)
        img.paste(im, (int((245, 765)[i]-w/2+(1-q)*(-700 if i == 0 else 700)), 190-(h-136)//2), im)
def haczyk(img, t):  # tytuł od pierwszej klatki; na końcu prośba o A albo B
    d = ImageDraw.Draw(img)
    if t < A("zamyka"):
        for i, (x, k) in enumerate((("CZĘŚĆ 3", "white"), ("IDĘ Z LEWYM", ZOL))): d.text((W/2, 186+i*150), x, font=ft(124), fill=k, anchor="mm", stroke_width=12, stroke_fill="black")
    if Z["N16"][1]+.1 <= t < A("cios"): d.text((W/2, 1400), "Napisz: A czy B?", font=ft(96), fill=ZOL, anchor="mm", stroke_width=12, stroke_fill="black")
def tetno(t):
    b = 104+8*min(1, t/10)
    for h, m in ((A("wciaga"), 34), (A("trzask"), 20), (Z["hit"][0], 40), (Z["hit"][1], 42), (Z["hit"][2], 50)): b += m*(t > h)*math.exp(-max(0, t-h)/7)
    return b*(1-.55*min(1, max(0, t-A("T4"))/max(.1, A("stop")-A("T4"))))
STOP = A("stop")  # „dlaczego ty nie mrugasz?”: od tej chwili licznik pokazuje 0
faza = np.cumsum([tetno(i/FPS)/60/FPS for i in range(N+1)])
def puls(img, i):
    t = i/FPS
    if t >= A("N14")-.1 or t < A("zamyka"): return
    mart = t >= STOP; b = 0 if mart else tetno(t); s = 0 if mart else math.exp(-(faza[i] % 1)*5); d = ImageDraw.Draw(img); x, y, r = 78, 337, 17+5*s; k = "#8a8f98" if mart else "#ff3b3b"
    im = pigulka(196, 74, 37, (10, 10, 13), 165); img.paste(im, (36, 300), im)
    d.ellipse((x-r, y-r*.95, x+1, y+r*.1), fill=k); d.ellipse((x-1, y-r*.95, x+r, y+r*.1), fill=k); d.polygon([(x-r*.95, y-r*.2), (x+r*.95, y-r*.2), (x, y+r)], fill=k); d.text((112, 337), f"{int(b)}", font=ft(46), fill="white", anchor="lm")
WIZ = {}
def maska(f, zoom):
    k = round(f, 2)
    if k not in WIZ:
        w, h = 270, 480; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot(xx-w/2, yy-h/2)/(w/2); R = zoom
        m = 1-np.clip((r-(R-.10))/.10, 0, 1)**1.4; WIZ[k] = np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((W, Hh), Image.BICUBIC), np.float32)[..., None]/255
    return WIZ[k]
yy, xx = np.mgrid[0:Hh, 0:W]; rr = np.hypot((xx-W/2)/(W/2), (yy-Hh/2)/(Hh/2)); VIN = (1-.42*np.clip(rr-.55, 0, 1)**1.5)[..., None].astype(np.float32)
sys.argv = [sys.argv[0]]
def ujecia():
    import re, types
    s = (H/"film.py").read_text(); a = s.index("UJ = ["); b = s.index("class Film"); ns = dict(Z=Z, A=A, B=lambda k: Z[k][1]); exec(s[a:b], ns); return ns["ujecie"]
UJ = ujecia(); rng = np.random.default_rng(1); ZIARNO = [rng.normal(0, 1, (Hh//2, W//2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]
def obrob(fr, i):
    t = i/FPS; u, t0, t1 = UJ(t); x = fr.astype(np.float32)
    ciem = u in ("wciaga", "puka", "A", "B", "odwrot", "wizjer2", "syn", "final")
    if ciem: x = 255*(x/255)**.86
    # aberracja barwna przy brzegach
    s = 7 if u in ("ja", "cios") else 3; x[:, :, 0] = np.roll(x[:, :, 0], s, 1)*.5+x[:, :, 0]*.5; x[:, :, 2] = np.roll(x[:, :, 2], -s, 1)*.5+x[:, :, 2]*.5
    if u == "ja" and (i % 13 in (0, 1) or t < t0+.12):  # zacięcie obrazu przy pustym miejscu w lustrze
        g = np.random.default_rng(i)
        for _ in range(4): y = int(g.integers(0, Hh-160)); hh = int(g.integers(20, 120)); x[y:y+hh] = np.roll(x[y:y+hh], int(g.integers(-60, 60)), 1)
    if u in ("wizjer1", "mrugaja", "nauczyli", "wizjer2", "syn", "final"): x *= maska(1, 1.2 if u in ("wizjer2", "syn", "final") else 1.1)
    x *= VIN; x += ZIARNO[i % 6]*(3.2 if ciem else 2.2)
    for h in Z["hit"]+[A("cios")]:
        a = t-h
        if 0 <= a < .45:  # wstrząs
            k = (1-a/.45)*26; x = np.roll(x, (int(k*math.sin(a*95)), int(k*math.cos(a*80))), (0, 1))
        if 0 <= a < .06: x = x*.6+100
    if u == "czern": x *= 0
    img = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
    if u == "sms5":  # powolny najazd i skok na treść wiadomości
        z = 1.0+.05*(t-t0)/(t1-t0); z += .16*(1-math.exp(-max(0, t-Z["sms"][0]-.1)*14))
        w, h = W/z, Hh/z; cx, cy = W*.5, Hh*.42; l = min(max(0, cx-w/2), W-w); g = min(max(0, cy-h/2), Hh-h); img = img.resize((W, Hh), Image.BICUBIC, (l, g, l+w, g+h))
    if u != "czern":
        haczyk(img, t); zasady(img, t); puls(img, i) if u != "cios" else None; karty(img, t) if u != "cios" else None; b, q = baner(t)
        if b: img.paste(b, (60, int(-200+550*q)), b)
        napis(img, t, 1265 if u in ("sms5", "wizjer2", "syn", "final") else 1150)
    return img
def robota(a): return obrob(*a).tobytes()
# ---------- dźwięk
def wcz(p, sr=SR): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
def dzwiek(plik):
    D = N/FPS; L = int(D*SR)+SR; mix = np.zeros((L, 2), np.float32); glos = np.zeros(L, np.float32)
    def dod(b, a, t, db=0, pan=0, sz=1):
        i = int(t*SR); a = a*10**(db/20)
        if i < 0: a = a[-i:]; i = 0
        a = a[:L-i]; b[i:i+len(a)] += np.stack([a*math.sqrt((1-pan)/2), a*math.sqrt((1+pan)/2)], 1)*1.414 if b.ndim == 2 else a
    def filtr(a, lo, hi):
        f = np.fft.rfft(a); q = np.fft.rfftfreq(len(a), 1/SR); g = 1/(1+(lo/np.maximum(q, 1))**4)/(1+(q/hi)**4); return np.fft.irfft(f*g, len(a)).astype(np.float32)
    def rms(a): h = 960; e = np.sqrt((a[:len(a)//h*h].reshape(-1, h)**2).mean(1)); return np.sqrt((e[e > e.max()*.12]**2).mean())
    nag = {"N": wcz(P/"audio/narration.wav"), "T": wcz(P.parent/"niety3_tata/audio/narration.wav"), "S": wcz(P.parent/"niety3_syn/audio/narration.wav")}
    def pog(a, n, sila, sek=.5, ton=3000):  # pogłos klatki schodowej
        r = np.random.default_rng(3).normal(0, 1, int(sek*SR*2)).astype(np.float32)*np.exp(-np.arange(int(sek*SR*2))/SR/sek*3.5).astype(np.float32); r = filtr(r, 200, ton); r /= np.sqrt((r**2).sum())
        m = len(a)+len(r); w = np.fft.irfft(np.fft.rfft(a, m)*np.fft.rfft(r, m), m).astype(np.float32); w[:len(a)] += a/sila if sila else 0; return w*sila
    def wyzej(a, k):  # głos dziecka: wyżej, to samo tempo
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"asetrate={int(SR*k)},aresample={SR},atempo={1/k:.4f}", "-f", "f32le", "-"], input=a.tobytes(), capture_output=True).stdout; return np.frombuffer(r, np.float32).copy()
    for k in O["glosy"]:
        a = nag[k["g"]][max(0, int((k["src"]-.05)*SR)):int((k["end"]+.14)*SR)].copy(); f = int(.02*SR); a[:f] *= np.linspace(0, 1, f); a[-f*3:] *= np.linspace(1, 0, f*3)
        g = k["g"]
        if g == "T" and k["nr"] in (1, 2, 4): a = pog(filtr(a, 70, 7000), 0, .14, .2)
        if g == "T" and k["nr"] == 3:  # dwaj naraz zza drzwi: drugi głos niżej i spóźniony
            n2 = np.interp(np.arange(int(len(a)/.93))*.93, np.arange(len(a)), a).astype(np.float32); w = np.zeros(len(n2)+int(.06*SR), np.float32); w[:len(a)] += a; w[int(.06*SR):] += n2*.9; a = pog(filtr(w, 90, 1900), 0, .5, .45)
        if g == "S": a = pog(filtr(wyzej(a, 1.19), 200, 4200), 0, .4, .4)
        if g == "N" and A("wciaga") > k["t"]: a = pog(a, 0, .16, .35)
        a *= .115/rms(a); dod(glos, a, k["t"]-.05, {"N": 0, "T": .5, "S": .5}[g])
    env = np.convolve(np.abs(glos), np.ones(4800)/4800, "same"); duck = 1-.55*np.clip(env/.05, 0, 1); duck = np.convolve(duck, np.ones(7200)/7200, "same")[:, None]
    E = {p.stem: wcz(p) for D_ in (P.parent/"niety/audio/efekty", P.parent/"niety2/audio/efekty", P/"audio/efekty") for p in D_.glob("*.mp3")}
    for n in E: E[n] = E[n]/max(1e-4, np.abs(E[n]).max())*.9
    tlo = np.zeros((L, 2), np.float32); mz = wcz(P/"audio/muzyka/horror3.mp3"); H1, H2, H3, H4 = Z["hit"]
    # muzyka: kawałki utworu ustawione pod sceny, sklejone na zakładkę w miejscach cięć
    e = np.array([np.sqrt((mz[i:i+SR//4]**2).mean()) for i in range(0, len(mz)-SR//4, SR//4)]); print("muzyka co 2 s:", [round(float(e[i:i+8].mean())*100, 1) for i in range(0, len(e)-7, 8)])
    def uder(a, b): q = [(e[i:i+3].mean()/(e[i-3:i].mean()+.006), i/4) for i in range(int(a*4), int(b*4))]; return max(q)[1]
    u1 = uder(13, 22); print("uderzenie", u1); mz = mz*(.09/np.sqrt((mz**2).mean())); mu = np.zeros(L, np.float32)
    konc = len(mz)/SR
    while np.abs(mz[int((konc-.25)*SR):int(konc*SR)]).mean() < .012: konc -= .25  # koniec narastania = cios
    SEG = [(0, H1, max(0, u1-H1)), (H1, H2, u1+(0 if u1-H1 >= 0 else 0)), (H2, H3, u1+.0), (H3, A("puka"), 37), (A("puka"), A("cios")+.1, konc-(A("cios")-A("puka")))]
    SEG[1] = (H1, A("N6")-.1, u1); SEG.insert(2, (A("N6")-.1, H2, 23.5))
    for a, b, zr in SEG:
        m = mz[int(zr*SR):int((zr+b-a+.25)*SR)].copy(); f = int(.25*SR); m[:int(.02*SR)] *= np.linspace(0, 1, int(.02*SR)); m[-f:] *= np.linspace(1, 0, f); i = int(a*SR); m = m[:L-i]; lok = np.sqrt((m**2).mean()); m *= min(2.2, .085/max(.005, lok)); mu[i:i+len(m)] += m
    ti = np.arange(L)/SR; g = np.interp(ti, [0, A("wciaga"), A("trzask"), A("trzask")+.3, H1-.1, H1, A("N6"), A("zabka") if "zabka" in Z else A("N7"), A("T2")-.3, A("N8"), H2-.3, H2-.02, H2, A("sms"), A("lustro"), H3-.3, H3-.02, H3, A("obrot"), A("T4"), A("stop"), A("puka"), A("N13"), H4, A("N14"), A("N16"), Z["sms"][1], A("cios"), A("cios")+.15], [.9, 1.3, 1.2, .5, .6, 1.5, .8, .7, .8, .9, .8, .05, 1.4, .7, .7, .5, .1, 1.5, .8, .35, .15, .3, .5, 1.1, 1, 1.15, 1.3, 1.9, 0]); dod(tlo, mu*g, 0, -1)
    for a, b, n, db in ((0, A("trzask"), "klatka", -20), (A("wciaga"), A("stop"), "mieszkanie", -22), (A("puka"), D, "mieszkanie", -26)):
        x = E[n]; i = a
        while i < b: q = x[:int(min(9, b-i)*SR)].copy(); f = min(len(q)//2, SR//2); q[:f] *= np.linspace(0, 1, f); q[len(q)-f:] *= np.linspace(1, 0, f); dod(tlo, q, i, db); i += 8.5
    for a in (1, 13): dod(tlo, E["fajerwerki_daleko"][:12*SR], a, -19, .2)
    sfx = np.zeros((L, 2), np.float32); S = lambda n, t, db=0, pan=0: dod(sfx, E[n], t, db, pan)
    S("fajerwerk_b", 0, -6); S("uderzenie", 0, -9); S("obrot", A("wciaga")-.05, -8); S("bieg", A("wciaga")+.05, -5); S("trzask", A("trzask")-.07, -1); S("zamek", A("trzask")+.25, -5); S("wlacznik", A("lampa"), -5)
    dod(sfx, E["walenie"][:int(1.8*SR)], A("trzask")+.6, -14); S("zgrzyt", H1-.5, -14); S("uderzenie", H1, -2); S("lustro", A("N5"), -14)
    for x in (A("mrugaja")+.12, A("mrugaja")+.72): S("wlacznik", x, -8)
    S("drapanie", A("drapie")-.1, -5); S("uderzenie", H2, -4); S("klamka", A("T3")+.1, -7); S("wibracja", Z["sms"][0], -12); S("sms", Z["sms"][0], -7)
    S("lustro", A("lustro")+.2, -10); S("zarowka", H3-.5, -7); S("uderzenie", H3, -2); S("zgrzyt", H3-.6, -14); S("zarowka", A("obrot")+.4, -13); S("swiatlo", A("puka")-.05, -2)
    S("pukanie_niskie", A("puka")+.2, -2); S("skrzypniecie", A("wizjer"), -10); S("uderzenie", H4, -6); S("lustro", H4, -12); S("klamka", A("N14")+.45, -8); S("obrot", A("B") if "B" in Z else A("N15")-.05, -11)
    S("wibracja", Z["sms"][1], -10); S("sms", Z["sms"][1], -4); S("obrot", Z["obrot"][1], -7); S("uderzenie", A("cios"), 0); S("zgrzyt", A("cios")-.7, -8); S("fajerwerk_a", Z["obrot"][1]+.3, -8)
    dod(sfx, E["oddech"], A("trzask")+.5, -11); dod(sfx, E["oddech"], A("N10")+.5, -12); dod(sfx, E["oddech"][:int(3*SR)], A("N13")-.5, -10); dod(sfx, E["oddech"][:int(2*SR)], Z["sms"][1]+.4, -9)
    for i in range(1, N):  # serce w rytmie licznika
        t = i/FPS
        if int(faza[i]) > int(faza[i-1]) and t < STOP:
            x = np.arange(int(.16*SR))/SR; b = np.sin(2*np.pi*(52*x-60*x*x))*np.exp(-x*24); v = 6 if t > A("obrot") else 0; dod(sfx, b.astype(np.float32), t, -12+v); dod(sfx, b.astype(np.float32), t+.17, -16+v)
    pod = tlo+sfx; duck = np.ones(L, np.float32)
    for k in O["glosy"]:  # tło zawsze co najmniej 9 dB pod głosem
        i, j = int(k["t"]*SR), int((k["t"]+k["end"]-k["src"])*SR); snr = 20*math.log10(np.sqrt((glos[i:j]**2).mean())/np.sqrt((pod[i:j]**2).mean())); q = min(.8, 10**((snr-9)/20)); i = max(0, i-int(.08*SR)); duck[i:j+int(.05*SR)] = np.minimum(duck[i:j+int(.05*SR)], q); print(k["g"], k["slowa"][0]["w"], round(snr, 1), round(q, 2))
    w = int(.12*SR); duck = np.convolve(np.pad(duck, w, mode="edge"), np.ones(w)/w, "same")[w:-w]
    mix = glos[:, None]+pod*duck[:, None]; K = int(A("cios")*SR)+int(.2*SR); og = int(.25*SR); mix[K:K+og] *= np.linspace(1, .25, og)[:, None]; mix[K+og:] *= .25; mix = mix[:int(D*SR)]
    mix = np.tanh(mix*1.15)/1.0; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(plik)], input=mix.astype(np.float32).tobytes(), check=True)
if __name__ == "__main__":
    from multiprocessing import Pool
    wav = Path(out).with_suffix(".wav"); dzwiek(wav)
    if src == "-": sys.exit()
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{Hh}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{Hh}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    def kl():
        for i in range(N):
            b = r.stdout.read(W*Hh*3)
            if len(b) < W*Hh*3: return
            yield np.frombuffer(b, np.uint8).reshape(Hh, W, 3), i
    with Pool(4) as p:
        for b in p.imap(robota, kl(), 4): w.stdin.write(b)
    w.stdin.close(); w.wait(); print("gotowe", out)
