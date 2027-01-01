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
MOC = set("tata drzwiami nie ja sam północy mrugnął światło cichnie wizjer… mama tata? obcy mojego mieszkania odwróć się otwieram zostaję ostrzegł dziesięć widzę otwórz telefon! mnie!".split())
czysc = lambda w: w.lower().strip(".,:?!„”…")
kaw = []
for k in O["glosy"]:
    cur = []
    for i, w in enumerate(k["slowa"]):
        s = w["w"].replace("Be:", "B:"); cur.append((s, w))
        nast = k["slowa"][i+1]["w"] if i+1 < len(k["slowa"]) else ""
        dl = sum(len(x[0])+1 for x in cur)
        if s[-1] in ".,:?!…”" and dl > 3 or dl+len(nast) > 15 or not nast or len(cur) >= 3:
            kaw.append(dict(g=k["g"], sl=cur, a=cur[0][1]["t"], b=cur[-1][1]["end"])); cur = []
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
                    kol = ZOL if czysc(s) in {czysc(m) for m in MOC} else "white"
                    if k["g"] == "T": kol = "#ff5a4d"
                    if k["g"] == "M": kol = "#ff9ed2"
                    d.text((x, y), s, font=f, fill=kol, anchor="lm", stroke_width=11, stroke_fill="black"); x += d.textlength(s+" ", font=f)
                y += 104
            sh = im.filter(ImageFilter.GaussianBlur(10)); a = sh.split()[3].point(lambda v: int(v*.8)); bl = Image.new("RGBA", im.size, (0, 0, 0, 255)); bl.putalpha(a)
            d_img.paste(bl, (0, y0+8), bl); d_img.paste(im, (0, y0), im); return
# ---------- nakładki
def pigulka(w, h, r, kol, a): im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w-1, h-1), r, fill=(*kol, a)); return im
def baner(t):  # powiadomienie o SMS-ie w pierwszych sekundach
    a = t-A("sms")
    if not 0 <= a < .55: return None, 0
    im = pigulka(960, 190, 46, (28, 32, 40), 242); d = ImageDraw.Draw(im); d.ellipse((34, 40, 144, 150), fill="#3d6fb5"); d.text((89, 95), "T", font=ft(62), fill="white", anchor="mm")
    d.text((176, 62), "Tata · teraz", font=ft(38), fill="#b9c2d0", anchor="lm"); d.text((176, 126), "NIE OTWIERAJ. To nie ja.", font=ft(54), fill="white", anchor="lm"); return im, 1-(1-min(1, a/.14))**3
ZAS = [(A("N2")+3.9, "NIE OTWIERAJ"), (Z["N7"][0]+3.6, "ZGAŚ ŚWIATŁO"), (Z["N14"][0]+1.6, "ODWRÓĆ SIĘ")]
def zasady(img, t):
    if t >= A("N15")-.1: return
    for i, (s, tx) in reversed(list(enumerate(ZAS))):
        if t >= s:
            f = ft(40); n = f"SMS {i+1}/3"; w = int(f.getlength(n)+f.getlength(tx)+110); q = 1-(1-min(1, (t-s)/.18))**3
            im = pigulka(w, 78, 39, (12, 13, 17), 190); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 44+f.getlength(n), 70), 31, fill="#d8232a"); d.text((26, 39), n, font=f, fill="white", anchor="lm"); d.text((66+f.getlength(n), 39), tx, font=f, fill="white", anchor="lm")
            img.paste(im, (int((W-w)/2), int(180-70*(1-q))), im); return
def karty(img, t):
    if t < A("N15"): return
    tb = A("N16"); 
    for i, (lit, tx, k, s) in enumerate((("A", "OTWIERAM DRZWI", (30, 98, 220), A("N15")), ("B", "ZOSTAJĘ Z NIM", (200, 28, 36), tb))):
        if t < s: continue
        q = 1-(1-min(1, (t-s)/.2))**3; akt = (t < tb) == (i == 0) if t < A("N17") else (int((t-A("N17"))*3) % 2 == i)
        z = 1+.04*akt; w, h = int(880*z), int(116*z); im = pigulka(w, h, 34, k, 245 if akt else 200); d = ImageDraw.Draw(im); d.ellipse((16, h/2-42, 100, h/2+42), fill="white"); d.text((58, h/2), lit, font=ft(58), fill=k, anchor="mm"); d.text((126, h/2), tx, font=ft(62), fill="white", anchor="lm")
        if akt: d.rounded_rectangle((2, 2, w-3, h-3), 34, outline="white", width=6)
        img.paste(im, (int(W/2-w/2+(1-q)*(-900 if i == 0 else 900)), 180+i*136-(h-116)//2), im)
def haczyk(img, t):  # tytuł od pierwszej klatki; na końcu prośba o A albo B
    d = ImageDraw.Draw(img)
    if t < A("sms"):
        for i, (x, k) in enumerate((("TO NIE JEST", "white"), ("MÓJ TATA", ZOL))): d.text((W/2, 186+i*150), x, font=ft(124), fill=k, anchor="mm", stroke_width=12, stroke_fill="black")
    if Z["N17"][1]+.1 <= t < A("cios"): d.text((W/2, 1360), "Napisz: A czy B?", font=ft(96), fill=ZOL, anchor="mm", stroke_width=12, stroke_fill="black")
def tetno(t):
    b = 78+14*min(1, t/12)+24*max(0, min(1, (t-28)/6))
    for h, m in ((Z["hit"][0], 46), (Z["obrot"][0], 30), (Z["hit"][1], 34)): b += m*(t > h)*math.exp(-max(0, t-h)/9)
    return b
faza = np.cumsum([tetno(i/FPS)/60/FPS for i in range(N+1)])
def puls(img, i):
    t = i/FPS
    if t >= A("N15")-.1 or t < A("sms")+.6: return
    b = tetno(t); s = math.exp(-(faza[i] % 1)*5); d = ImageDraw.Draw(img); x, y, r = 78, 337, 17+5*s; k = "#ff3b3b"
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
    s = (H/"film.py").read_text(); a = s.index("UJ = ["); b = s.index("class Film"); ns = dict(Z=Z, SMS=Z["sms"], HIT=Z["hit"], A=A, B=lambda k: Z[k][1]); exec(s[a:b], ns); return ns["ujecie"]
UJ = ujecia(); rng = np.random.default_rng(1); ZIARNO = [rng.normal(0, 1, (Hh//2, W//2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]
def obrob(fr, i):
    t = i/FPS; u, t0, t1 = UJ(t); x = fr.astype(np.float32)
    ciem = t > Z["gasi"][0] and u not in ("pusto", "twarz")
    if ciem: x = 255*(x/255)**.86
    # aberracja barwna przy brzegach
    s = 5 if u in ("twarz", "cios") else 3; x[:, :, 0] = np.roll(x[:, :, 0], s, 1)*.5+x[:, :, 0]*.5; x[:, :, 2] = np.roll(x[:, :, 2], -s, 1)*.5+x[:, :, 2]*.5
    if u in ("wiz1", "wiz2", "pusto", "twarz"): x *= maska(1, 1.0)
    elif u in ("cechy", "oczy"): x *= maska(2, 1.22)
    x *= VIN; x += ZIARNO[i % 6]*(3.2 if ciem else 2.2)
    for h in Z["hit"]+[A("cios")]:
        a = t-h
        if 0 <= a < .45:  # wstrząs
            k = (1-a/.45)*26; x = np.roll(x, (int(k*math.sin(a*95)), int(k*math.cos(a*80))), (0, 1))
        if 0 <= a < .06: x = x*.6+100
    if u == "czern": x *= 0
    img = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
    if u in ("sms1", "sms2", "pisze", "sms3", "mama", "mama2"):  # powolny najazd i skok na treść wiadomości
        z = 1.0+.05*(t-t0)/(t1-t0); sk = {"sms1": A("N2")+2.55, "sms2": Z["sms"][1]+.75, "sms3": A("N14")+1.25}.get(u, 99); z += .16*(1-math.exp(-max(0, t-sk)*14))
        w, h = W/z, Hh/z; cx, cy = W*.5, Hh*(.40 if u != "sms3" else .5); l = min(max(0, cx-w/2), W-w); g = min(max(0, cy-h/2), Hh-h); img = img.resize((W, Hh), Image.BICUBIC, (l, g, l+w, g+h))
    if u != "czern":
        haczyk(img, t); zasady(img, t); puls(img, i) if u != "cios" else None; karty(img, t) if u != "cios" else None; b, q = baner(t)
        if b: img.paste(b, (60, int(-200+360*q)), b)
        napis(img, t, 1265 if u in ("sms2", "pisze") else 1150)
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
    nag = {"N": wcz(P/"audio/narration.wav"), "T": wcz(P.parent/"niety_tata/audio/narration.wav"), "M": wcz(P.parent/"niety_mama/audio/narration.wav")}
    def pog(a, n, sila, sek=.5, ton=3000):  # pogłos klatki schodowej
        r = np.random.default_rng(3).normal(0, 1, int(sek*SR*2)).astype(np.float32)*np.exp(-np.arange(int(sek*SR*2))/SR/sek*3.5).astype(np.float32); r = filtr(r, 200, ton); r /= np.sqrt((r**2).sum())
        m = len(a)+len(r); w = np.fft.irfft(np.fft.rfft(a, m)*np.fft.rfft(r, m), m).astype(np.float32); w[:len(a)] += a/sila if sila else 0; return w*sila
    for k in O["glosy"]:
        a = nag[k["g"]][max(0, int((k["src"]-.05)*SR)):int((k["end"]+.14)*SR)].copy(); f = int(.02*SR); a[:f] *= np.linspace(0, 1, f); a[-f*3:] *= np.linspace(1, 0, f*3)
        g = k["g"]
        if g == "T": a = pog(filtr(a, 90, 3800 if k["t"] < Z["hit"][0] or k["t"] > A("N15") else 6500), 0, .55, .45)
        if g == "M": a = np.tanh(filtr(a, 380, 3300)*3)
        a *= .115/rms(a); dod(glos, a, k["t"]-.05, {"N": 0, "T": .5, "M": -1}[g])
    env = np.convolve(np.abs(glos), np.ones(4800)/4800, "same"); duck = 1-.55*np.clip(env/.05, 0, 1); duck = np.convolve(duck, np.ones(7200)/7200, "same")[:, None]
    E = {p.stem: wcz(p) for p in (P/"audio/efekty").glob("*.mp3")}
    for n in E: E[n] = E[n]/max(1e-4, np.abs(E[n]).max())*.9
    tlo = np.zeros((L, 2), np.float32); mz = wcz(P/"audio/muzyka/horror.mp3")
    # muzyka przycięta tak, żeby jej uderzenie (ok. 33 s) trafiło w twarz przy wizjerze
    h = int(.25*SR); e = np.array([np.abs(mz[i:i+h]).mean() for i in range(0, len(mz)-h, h)]); i0 = int(26/.25); sk = np.array([e[i:i+4].mean()/(e[i-4:i].mean()+.004) for i in range(i0, int(42/.25))]); uder = (i0+int(sk.argmax()))*.25; print("uderzenie w muzyce", uder)
    off = Z["hit"][0]-uder; m = mz[int(max(0, -off)*SR):]; m *= .09/np.sqrt((m**2).mean()); g = np.ones(len(m), np.float32)
    ti = np.arange(len(m))/SR+max(0, off); g *= np.interp(ti, [0, A("pusto")-.3, A("pusto"), Z["hit"][0]-.02, Z["hit"][0], Z["hit"][0]+3, A("koniecM"), A("obrot"), Z["hit"][1], A("cios"), A("cios")+.2], [.75, .95, .12, .1, 1.3, .8, .75, 1.0, 1.5, 1.7, 0]); dod(tlo, m*g, max(0, off), -1)
    for i in range(0, int(D)+1, 9):
        q = E["mieszkanie"][:10*SR].copy(); q[:SR] *= np.linspace(0, 1, SR); q[9*SR:10*SR] *= np.linspace(1, 0, SR); dod(tlo, q, i, -24)
    for a, b in ((0, A("N2")-.1), (Z["puk2"][0]-.12, Z["sms"][1]-.35), (A("pusto"), A("dzwonek"))): q = E["klatka"][:int((b-a)*SR)].copy(); dod(tlo, q, a, -21)
    dod(tlo, E["fajerwerki_daleko"], A("N4"), -17, .3); dod(tlo, E["fajerwerki_daleko"], 48, -14, .2); dod(tlo, E["fajerwerki_daleko"][:int(9*SR)], 60, -12, -.2)
    bal = E["bal"]; dod(tlo, filtr(bal[:int((A("koniecM")-A("odbior"))*SR)], 300, 3500), A("odbior"), -15)
    sfx = np.zeros((L, 2), np.float32); S = lambda n, t, db=0, pan=0: dod(sfx, E[n], t, db, pan)
    S("pukanie_echo", 0, -5); S("pukanie_echo", Z["puk2"][0], -6)
    for t in Z["sms"]: S("wibracja", t, -13); S("sms", t, -7)
    S("wlacznik", A("gasi")-.03, -4); S("uderzenie", Z["hit"][0], -2); S("uderzenie", Z["hit"][1], -2); S("uderzenie", A("cios"), -1)
    q = E["dzwonek"][:int((A("odbior")-A("dzwonek"))*SR)]; dod(sfx, q, A("dzwonek"), -17); S("wlacznik", A("odbior"), -14); S("wlacznik", A("koniecM"), -12)
    S("skrzypniecie", A("skrzyp"), -10, .5); S("sms", Z["sms"][2]+.35, -15, .6); S("obrot", A("obrot"), -9); S("fajerwerk_a", A("fa")-.02, -5, .3); S("fajerwerk_b", A("fb")-.1, -3, -.2); S("fajerwerk_b", Z["hit"][1]-.1, -4)
    S("klamka", A("klamka")-.85, -4); S("fajerwerk_a", A("N16")+1.5, -9); S("fajerwerk_b", A("N17")+.4, -8); S("fajerwerk_a", A("N17")+1.5, -7)
    dod(sfx, E["oddech"], A("N9")-.4, -11); dod(sfx, E["oddech"], A("obrot")+.2, -9)
    for i in range(1, N):  # serce w rytmie licznika na ekranie, od zgaszenia światła
        t = i/FPS
        if int(faza[i]) > int(faza[i-1]) and t > A("gasi") and not A("pusto") < t < A("dzwonek"):
            x = np.arange(int(.16*SR))/SR; b = np.sin(2*np.pi*(52*x-60*x*x))*np.exp(-x*24); dod(sfx, b.astype(np.float32), t, -11); dod(sfx, b.astype(np.float32), t+.17, -15)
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
