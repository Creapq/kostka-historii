"""Montaż: usage: python zloz.py obraz.mp4 wyjscie.mp4 | - wyjscie (sam dźwięk) | --probka katalog_png wyjscie_png  (napisy, plansze, dźwięk)"""
import json, sys, subprocess, math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).resolve().parent; P = H.parent; O = json.load(open(H/"os.json")); Z = O["Z"]; FPS = O["fps"]; N = O["n"]; W, Hh = 1080, 1920; SR = 48000
G = {g["n"]: g for g in O["glosy"]}; A = lambda n: Z[str(n)][0]; B = lambda n: Z[str(n)][1]; S = lambda n, i: G[n]["slowa"][i]["t"]; KON = Z["koniec"][0]
s_ = (H/"film.py").read_text(); exec(s_[s_.index("OCZY ="):s_.index("class Film")])  # te same chwile i lista ujęć co w obrazie
F = str(H/"../../../kreska/fonty/Poppins-ExtraBold.ttf"); _f = {}
def ft(s): s = int(s); return _f.setdefault(s, ImageFont.truetype(F, s))
ZOL = "#ffd21f"; cl = lambda x: max(0., min(1., x)); out3 = lambda x: 1-(1-cl(x))**3
MOC = set("miesiące żył przeżył pytania trzydzieści pomoc środku szybciej noc godzinę czad poczujesz śnieg tydzień miesiąc miesiąca dwa śpiworze dach uratować iglo stopni niedźwiedź lutego szybę rusza wyjść wytrzymał liczbę".split())
czysc = lambda w: w.lower().strip(".,:?!„”…")
kaw = []
for g in O["glosy"]:
    sl = [(x["w"], x) for x in g["slowa"]]
    sl = [(a.replace("Umeo", "Umeå"), b) for a, b in sl]
    cur = []
    for i, (s, w) in enumerate(sl):
        cur.append((s, w)); nast = sl[i+1][0] if i+1 < len(sl) else ""; dl = sum(len(x[0])+1 for x in cur)
        if s[-1] in ".,:?!…”" and dl > 3 or dl+len(nast) > 16 or not nast or len(cur) >= 3: kaw.append(dict(sl=cur, a=cur[0][1]["t"], b=cur[-1][1]["end"])); cur = []
for a, b in zip(kaw, kaw[1:]): a["b"] = min(b["a"], a["b"]+.35)
def cien(im, r=10, m=.8): a = im.filter(ImageFilter.GaussianBlur(r)).split()[3].point(lambda v: int(v*m)); b = Image.new("RGBA", im.size, (0, 0, 0, 255)); b.putalpha(a); return b
def napis(img, t, y0=1130):
    for k in kaw:
        if k["a"]-.03 <= t < k["b"]:
            age = t-k["a"]; f = ft(88*(1+.12*max(0, 1-(age+.03)/.1))); im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); L = [[]]
            for s, w in k["sl"]:
                q = L[-1]+[s]
                if d.textlength(" ".join(q), font=f) > 920 and L[-1]: L.append([s])
                else: L[-1] = q
            y = 210-(len(L)-1)*54
            for l in L:
                x = (W-d.textlength(" ".join(l), font=f))/2
                for s in l: d.text((x, y), s, font=f, fill=ZOL if czysc(s) in MOC else "white", anchor="lm", stroke_width=11, stroke_fill="black"); x += d.textlength(s+" ", font=f)
                y += 108
            b = cien(im); img.paste(b, (0, y0+8), b); img.paste(im, (0, y0), im); return
def plansza(img, t, t0, t1, tx, y, s, kol="white", tlo=None, obr=12):
    """duży napis wskakujący na chwilę"""
    if not t0 <= t < t1: return
    a = t-t0; z = 1+.35*max(0, 1-a/.12) if t0 > 0 else 1; f = ft(s*z); im = Image.new("RGBA", (W, int(s*2.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = d.textlength(tx, font=f); cy = im.height/2
    if tlo: d.rounded_rectangle((W/2-w/2-44, cy-s*.72*z, W/2+w/2+44, cy+s*.72*z), 34, fill=tlo); d.text((W/2, cy), tx, font=f, fill=kol, anchor="mm")
    else: d.text((W/2, cy), tx, font=f, fill=kol, anchor="mm", stroke_width=obr, stroke_fill="black")
    b = cien(im, 12, .7); img.paste(b, (0, int(y-cy)+8), b); img.paste(im, (0, int(y-cy)), im)
def karta(img, l, tx, y, k, t, ts, kon, stan):
    """karta odpowiedzi; stan: 0 czeka, 1 dobra, -1 zła"""
    if not ts <= t < kon: return
    q = out3((t-ts)/.2); w, h = 900+(24 if stan == 1 else 0), 128; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); kol = (22, 150, 74) if stan == 1 else (60, 64, 74) if stan == -1 else k
    d.rounded_rectangle((0, 0, w-1, h-1), 36, fill=(*kol, 246), outline="white" if stan == 1 else None, width=7); d.ellipse((18, 18, 110, 110), fill="white"); d.text((64, 64), l, font=ft(60), fill=kol, anchor="mm"); d.text((136, 64), tx, font=ft(54), fill="white" if stan >= 0 else "#a9adb8", anchor="lm")
    if stan == -1: d.line((136, 66, 136+d.textlength(tx, font=ft(54)), 66), fill="#ff4b3e", width=8)
    img.paste(im, (int(W/2-w/2+(1-q)*(-1000 if l == "A" else 1000)), y), im)
# pytanie: (linia, słowo A, słowo B, tekst A, tekst B, poprawna, linia odpowiedzi, koniec)
QZ = [(5, S(5, 1), S(5, 4), "IDĘ PO POMOC", "ZOSTAJĘ W AUCIE", "B", A(6), B(6)+.1), (7, S(7, 1), S(7, 5), "SILNIK CAŁĄ NOC", "10 MIN NA GODZINĘ", "B", A(8), S(8, 2)-.1), (9, S(9, 5), S(9, 7), "TYDZIEŃ", "OKOŁO MIESIĄCA", "B", A(10), S(10, 3)-.1)]
def quiz(img, t):
    for i, (n, sa, sb, ta, tb, ok, odp, kon) in enumerate(QZ):
        if A(n)-.05 <= t < kon: plansza(img, t, A(n)-.05, kon, f"PYTANIE {i+1}/3", 165, 74, "white", (200, 28, 36, 245))
        st = lambda l: 0 if t < odp else 1 if l == ok else -1
        karta(img, "A", ta, 280, (30, 98, 220), t, sa-.05, kon, st("A")); karta(img, "B", tb, 424, (214, 120, 20), t, sb-.05, kon, st("B"))
        if B(n)+.05 <= t < odp:  # pasek odliczania
            u = (t-B(n)-.05)/(odp-B(n)-.05); im = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((90, 10, W-90, 50), 20, fill=(10, 12, 18, 210)); w = (W-196)*(1-u); d.rounded_rectangle((98, 17, 98+max(28, w), 43), 13, fill=ZOL if u < .6 else "#ff4b3e"); img.paste(im, (0, 572), im)
DNI = [(A(11)+.2, 1), (A(12)-.1, 1), (S(12, 7)+.4, 24), (B(13), 31), (A(14), 32), (B(14), 59), (A(15), 61), (B(15), 61)]
def dzien(img, t):
    a, b = A(11)+.2, S(15, 2)-.05
    if not a <= t < b: return
    d_ = int(np.interp(t, [x[0] for x in DNI], [x[1] for x in DNI])); plansza(img, t, a, b, f"DZIEŃ {d_}", 190, 92, "white", (14, 22, 40, 225))
def tabl(img, t, a, b, tx, x, y, s, kol, tlo):
    if not a <= t < b: return
    q = out3((t-a)/.2); f = ft(s*(.7+.3*q)); im = Image.new("RGBA", (560, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = d.textlength(tx, font=f); d.rounded_rectangle((280-w/2-26, 75-s*.72, 280+w/2+26, 75+s*.72), 24, fill=tlo); d.text((280, 75), tx, font=f, fill=kol, anchor="mm"); img.paste(im, (int(x-280), int(y-75)), im)
yy, xx = np.mgrid[0:Hh, 0:W]; rr = np.hypot((xx-W/2)/(W/2), (yy-Hh/2)/(Hh/2)); VIN = (1-.30*np.clip(rr-.6, 0, 1)**1.5)[..., None].astype(np.float32); rng = np.random.default_rng(1); ZI = [rng.normal(0, 1, (Hh//2, W//2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]
CIOS = [OCZY, S(10, 5), RUCH]
_n = np.random.default_rng(3).normal(0, 1, (12, 8)).astype(np.float32); MGLA = np.asarray(Image.fromarray(_n).resize((W*2, Hh*2), Image.BICUBIC)); MGLA = (MGLA-MGLA.min())/(MGLA.max()-MGLA.min())
def obrob(fr, i):
    t = i/FPS; u, t0, t1 = ujecie(t); x = fr.astype(np.float32); x = 255*(x/255)**.88
    if u == "czad":  # czad jest niewidoczny: zielonkawa mgła i ciemnienie pokazują, że słabniesz
        q = cl((t-t0)/(t1-t0)); a = int((t-t0)*90) % W; b = int((t-t0)*60) % Hh; m = MGLA[b:b+Hh, a:a+W][..., None]*.75*q; x = x*(1-m)+np.array([128, 150, 70], np.float32)*m; x *= 1-.45*q*np.clip(rr*1.25-.15, 0, 1)[..., None]
    x *= VIN; x += ZI[i % 6]*1.8
    for h in CIOS:
        a = t-h
        if 0 <= a < .3: k = (1-a/.3)*16; x = np.roll(x, (int(k*math.sin(a*95)), int(k*.6*math.cos(a*80))), (0, 1))
        if 0 <= a < .05: x = x*.85+30
    if t0 > 0 and t-t0 < .09 and u in ("las", "kopiec", "spiwor", "skutery", "policja"): x = x*.75+45
    img = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
    plansza(img, t, 0, A(2)-.05, "2 MIESIĄCE", 200, 122, ZOL); plansza(img, t, A(2)-.05, A(3)-.1, "PRAWDZIWA HISTORIA", 200, 74, "white", (200, 28, 36, 245)); plansza(img, t, A(3)-.05, A(4)-.1, "PRZEŻYŁBYŚ?", 200, 122, ZOL); plansza(img, t, S(4, 2)-.05, S(4, 4)-.1, "–30°C", 230, 170, "#8fd0ff")
    quiz(img, t); plansza(img, t, S(10, 5)-.05, B(10)+.5, "60 DNI", 260, 190, ZOL); dzien(img, t)
    c0, c1 = S(13, 6)+.25, B(13)+.35; tabl(img, t, c0, c1, "–30°C", 250, 400, 74, "#bfe3ff", (16, 40, 84, 235)); tabl(img, t, S(13, 8), c1, "ok. 0°C", 800, 400, 74, "#1b1204", (255, 196, 90, 245))
    a, b = S(14, 2)-.05, S(14, 7)-.05
    if a <= t < b: v = np.interp(t, [a, S(14, 5)+.1], [36.6, 31.0]); tabl(img, t, a, b, f"{v:.1f}°C".replace(".", ","), W/2, 350, 96, "white", (200, 28, 36, 240) if v > 34 else (30, 98, 220, 245))
    plansza(img, t, A(17), S(17, 1)-.05, "PRZEŻYŁ", 220, 130, "white", (22, 150, 74, 245)); plansza(img, t, S(18, 2)-.05, KON+1, "ILE DNI?", 220, 140, ZOL)
    if t >= OSTAT:
        q = out3((t-OSTAT)/.25); im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((90, 15, W-90, 135), 58, fill=(250, 250, 252, 250)); d.text((140, 75), "Ja wytrzymam"+(" |" if int(t*3) % 2 else ""), font=ft(50), fill="#8a8f9a", anchor="lm"); d.text((W-130, 75), "dni", font=ft(50), fill="#111111", anchor="rm"); img.paste(im, (0, int(1330+(1-q)*200)), im)
    napis(img, t, 1190 if u in ("spiwor", "lezy", "zasypuje", "iglo", "iglo2") else 1060 if t >= A(18) else 1130)
    return img
robota = lambda a: obrob(*a).tobytes()
def rob(a): return robota(a)
# ---------- dźwięk
def wcz(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
def dzwiek(plik):
    D = N/FPS; L = int(D*SR)+SR; glos = np.zeros(L, np.float32); tlo = np.zeros((L, 2), np.float32); sfx = np.zeros((L, 2), np.float32)
    def dod(b, a, t, db=0, pan=0):
        i = int(t*SR); a = a*10**(db/20)
        if i < 0: a = a[-i:]; i = 0
        a = a[:max(0, L-i)]; b[i:i+len(a)] += np.stack([a*math.sqrt((1-pan)/2), a*math.sqrt((1+pan)/2)], 1)*1.414 if b.ndim == 2 else a
    def rms(a): h = 960; e = np.sqrt((a[:len(a)//h*h].reshape(-1, h)**2).mean(1)); return np.sqrt((e[e > e.max()*.12]**2).mean())
    nar = wcz(P/"audio/narration.wav")
    for k in O["glosy"]:
        a = nar[max(0, int((k["src"]-.06)*SR)):int((k["end"]+.12)*SR)].copy(); f = int(.02*SR); a[:f] *= np.linspace(0, 1, f); a[-f*3:] *= np.linspace(1, 0, f*3); r = rms(a); dod(glos, a*(.115/r)**.85, k["t"]-min(.06, k["src"]))
    E = {}
    for p in (P/"audio/efekty").glob("*.mp3"):
        a = wcz(p); a = a/max(1e-4, np.abs(a).max())*.9; i = int(np.argmax(np.abs(a) > .12)); E[p.stem] = a[max(0, i-int(.008*SR)):]  # od pierwszego dźwięku
    x = np.arange(int(.12*SR))/SR; E["pop"] = (.8*np.sin(2*np.pi*(420*x+1900*x*x))*np.exp(-x*42)*np.minimum(1, x*900)).astype(np.float32)  # nagrany był niemy
    X = lambda n, t, db=0, pan=0, dl=None: dod(sfx, wygas(E[n], dl), t, db, pan)
    def wygas(a, dl):
        if not dl: return a
        a = a[:int(dl*SR)].copy(); f = min(len(a), int(.12*SR)); a[-f:] *= np.linspace(1, 0, f); return a
    # muzyka: największe uderzenie orkiestry trafia w otwarcie oczu w środku (RUCH)
    mz = wcz(P/"audio/muzyka/mroz.mp3"); h = int(.1*SR); e = np.array([np.sqrt((mz[i:i+h]**2).mean()) for i in range(0, len(mz)-h, h)]); i0 = 560; sk = np.array([e[i:i+3].mean()-.6*e[i-8:i].mean() for i in range(i0, min(len(e)-3, 800))]); uder = (i0+int(sk.argmax()))*.1; print("uderzenie w muzyce", round(uder, 1), "z", round(len(mz)/SR, 1), "s, ruch", round(RUCH, 2))
    off = RUCH-uder; m = mz[int(max(0, -off)*SR):]; m = m*.085/np.sqrt((m**2).mean()); ti = np.arange(len(m))/SR+max(0, off)
    w = int(2.5*SR); ob = np.sqrt(np.convolve(m**2, np.ones(w)/w, "same")+1e-7); m = m*(.075/ob)**.55
    m *= np.interp(ti, [0, A(4), A(6), A(10), S(10, 5)-.05, S(10, 5), A(11), A(13), A(15), A(16)-.2, A(16)+.1, RUCH-.06, RUCH, RUCH+1, A(17), KON-.6, KON], [1, .85, .85, .9, .5, 1.2, .9, .85, 1.05, 1.1, .35, .25, 1.45, 1.1, .8, .9, 0]).astype(np.float32); dod(tlo, m, max(0, off))
    def petla(n, a, b, db):  # tło pod ujęcia, z łagodnym wejściem i wyjściem
        q = E[n]; L_ = int((b-a+.3)*SR); q = np.tile(q, L_//len(q)+1)[:L_].copy(); f = int(.25*SR); q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f); dod(tlo, q, max(0, a-.15), db-8)
    DB = dict(hak=("zamiec", -17), oko=("cisza", -14), las=("zamiec", -12), noc=("zamiec", -11), kluczyk=("kabina", -13), wyjscie=("zamiec", -9), kabina=("kabina", -13), wiatr=("zamiec", -7), rura=("silnik", -11), radio=("kabina", -13), zatyka=("zamiec", -14), czad=("kabina", -16), garsc=("kabina", -13), kopiec=("zamiec", -18), dwa=("zamiec", -18), spiwor=("zamiec", -14), lezy=("kabina", -13), zasypuje=("zamiec", -10), iglo=("cisza", -12), iglo2=("cisza", -10), twarz=("cisza", -10), mis=("cisza", -11), skutery=("zamiec", -22), skrob=("cisza", -12), ruch=("cisza", -12), przezyl=("zamiec", -22), policja=("zamiec", -18), pytanie=("zamiec", -15))
    for i, (n, a) in enumerate(UJ): q = DB[n]; petla(q[0], a, UJ[i+1][1] if i+1 < len(UJ) else KON, q[1])
    X("uderzenie", 0, -7); X("dobrze", OCZY, -6); X("uderzenie", OCZY, -8); X("swist", A(3)-.15, -9); X("uderzenie", S(4, 2)-.05, -10); X("rozruch", S(4, 4)-.1, -7, dl=1.3)
    for q in QZ:
        X("uderzenie", q[0] and A(q[0])-.05, -13, dl=1.2); X("swist", q[1]-.1, -13, -.4); X("swist", q[2]-.1, -13, .4); X("tik", B(q[0])+.02, -5, 0, q[6]-B(q[0])-.05); X("dobrze", q[6]-.02, -5)
    X("dlawi", S(8, 4)-.1, -7, -.2, 1.6); X("oddech", S(8, 6), -6, dl=2.6); X("serce", S(8, 6), -7, dl=2.6); X("snieg", A(9)+1.2, -12); X("uderzenie", S(10, 5)-.02, -4)
    for q, k in ((2, -9), (3, -7), (7, -3)): X("snieg", S(12, q)+.1, k, (q-4)*.1)
    X("oddech", S(11, 7), -10, dl=2); X("serce", A(14)-.2, -5, dl=5.2); X("skutery", A(15)-.1, -7, .2, 3.4); X("skrob", SZYBA, -4, .2, A(16)-SZYBA+.3); X("uderzenie", RUCH, -2); X("dobrze", RUCH, -7); X("oddech", RUCH+.25, -7, dl=1.2)
    X("swist", A(18)-.15, -10); X("uderzenie", S(18, 2)-.05, -12); X("swist", OSTAT-.1, -8); X("serce", A(18), -9)
    pod = tlo+sfx; duck = np.ones(L, np.float32)
    for k in O["glosy"]:
        i, j = int(k["t"]*SR), int((k["t"]+k["end"]-k["src"])*SR); snr = 20*math.log10(np.sqrt((glos[i:j]**2).mean())/np.sqrt((pod[i:j]**2).mean())); q = min(.85, 10**((snr-10)/20)); duck[max(0, i-int(.08*SR)):j+int(.05*SR)] = np.minimum(duck[max(0, i-int(.08*SR)):j+int(.05*SR)], q); print(k["n"], round(snr, 1), round(float(q), 2), end="; ")
    w = int(.12*SR); duck = np.convolve(np.pad(duck, w, mode="edge"), np.ones(w)/w, "same")[w:-w]; mix = (glos[:, None]+pod*duck[:, None])[:int(D*SR)]; mix[-int(.15*SR):] *= np.linspace(1, 0, int(.15*SR))[:, None]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(plik)], input=np.tanh(mix*1.1).astype(np.float32).tobytes(), check=True); print()
if __name__ == "__main__":
    if sys.argv[1] == "--probka":
        for p in sorted(Path(sys.argv[2]).glob("*.png")): Path(sys.argv[3]).mkdir(exist_ok=True); obrob(np.asarray(Image.open(p).convert("RGB").resize((W, Hh))), int(p.stem)).save(Path(sys.argv[3])/p.name)
        sys.exit()
    from multiprocessing import Pool
    src, wy = sys.argv[1:3]; wav = Path(wy).with_suffix(".wav"); dzwiek(wav)
    if src == "-": sys.exit()
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{Hh}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{Hh}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", wy], stdin=subprocess.PIPE)
    def kl():
        for i in range(N):
            b = r.stdout.read(W*Hh*3)
            if len(b) < W*Hh*3: return
            yield np.frombuffer(b, np.uint8).reshape(Hh, W, 3), i
    with Pool(4) as p:
        for b in p.imap(rob, kl(), 4): w.stdin.write(b)
    w.stdin.close(); w.wait(); print("gotowe", wy)
