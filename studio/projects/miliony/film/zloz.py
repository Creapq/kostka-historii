"""Montaż: usage: python zloz.py obraz.mp4 wyjscie.mp4 | - wyjscie (sam dźwięk) | --probka katalog_png wyjscie_png  (napisy, plansze, dźwięk)"""
import json, sys, subprocess, math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).resolve().parent; P = H.parent; O = json.load(open(H/"os.json")); Z = O["Z"]; FPS = O["fps"]; N = O["n"]; W, Hh = 1080, 1920; SR = 48000
G = {g["n"]: g for g in O["glosy"]}; A = lambda n: Z[str(n)][0]; B = lambda n: Z[str(n)][1]; S = lambda n, i: G[n]["slowa"][i]["t"]; KON = Z["koniec"][0]
s_ = (H/"film.py").read_text(); exec(s_[s_.index("GONG ="):s_.index("def usta")])  # te same chwile i lista ujęć co w obrazie
F = str(H/"../../../kreska/fonty/Poppins-ExtraBold.ttf"); _f = {}
def ft(s): s = int(s); return _f.setdefault(s, ImageFont.truetype(F, s))
ZOL = "#ffd21f"; cl = lambda x: max(0., min(1., x)); out3 = lambda x: 1-(1-cl(x))**3
MOC = set("błąd prawdziwy skończę 1994 milionów milionerzy bogaty północ zera stówami lata groszy szesnaście siedemdziesiąt przyjmie kolekcjoner powoli konstytucyjy literę milionach tysiąc szuflady razu teraz tysiące dziesięć".split())
czysc = lambda w: w.lower().strip(".,:?!„”…")
LICZ = {4: {1: ("Rok 1994.", 5)}}  # rok zapisany cyframi: od słowa, ile słów
kaw = []
for g in O["glosy"]:
    sl = [(x["w"], x) for x in g["slowa"]]
    if g["n"] == 4: a = g["slowa"]; sl = [(a[0]["w"], a[0]), ("Rok", a[1]), ("1994.", dict(w="1994.", t=a[2]["t"], end=a[-1]["end"]))]
    if g["n"] == 18: continue  # napis „KONSTYTUCYJY” widać na banknocie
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
def zegar(img, t):  # odliczanie, ile zostało na znalezienie błędu: pasek u góry aż do rozwiązania
    a, b = A(3)+.2, A(18)
    if not a <= t < b: return
    q = out3((t-a)/.25); y = int(150-120*(1-q)); im = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((60, 8, W-60, 78), 35, fill=(12, 13, 17, 205)); u = (t-a)/(b-a); w = (W-136)*(1-u)
    if w > 54: d.rounded_rectangle((68, 16, 68+w, 70), 27, fill="#d8232a" if u < .8 or int(t*4) % 2 else "#ff7a2a")
    d.text((W/2, 43), "Widzisz już błąd na banknocie?" if t > B(3)+.1 else "SZUKAJ BŁĘDU", font=ft(38), fill="white", anchor="mm", stroke_width=3, stroke_fill="#1a0506"); img.paste(im, (0, y), im)
def karty(img, t):
    if t < A(22): return
    a, b = S(22, 5)-.05, S(22, 7)-.05
    plansza(img, t, A(22)-.05, KON+1, "Kiedy go znalazłeś?" if 0 else "Widać było błąd?", 200, 84)
    for i, (l, tx, k, s) in enumerate((("A", "OD RAZU", (30, 98, 220), a), ("B", "DOPIERO TERAZ", (200, 28, 36), b))):
        if t < s: continue
        q = out3((t-s)/.2); akt = (int((t-B(22))*3) % 2 == i) if t > B(22) else (t < b) == (i == 0); w, h = 860+(30 if akt else 0), 120; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w-1, h-1), 34, fill=(*k, 248), outline="white" if akt else None, width=6); d.ellipse((18, 18, 102, 102), fill="white"); d.text((60, 60), l, font=ft(58), fill=k, anchor="mm"); d.text((130, 60), tx, font=ft(62), fill="white", anchor="lm"); img.paste(im, (int(W/2-w/2+(1-q)*(-950 if i == 0 else 950)), 1065+i*140), im)
def licznik(t):  # 0 -> 174,8 mln
    u = out3((t-S(14, 8))/1.5); return f"{int(174.8e6*u):,}".replace(",", " ")+" zł"
yy, xx = np.mgrid[0:Hh, 0:W]; rr = np.hypot((xx-W/2)/(W/2), (yy-Hh/2)/(Hh/2)); VIN = (1-.30*np.clip(rr-.6, 0, 1)**1.5)[..., None].astype(np.float32); rng = np.random.default_rng(1); ZI = [rng.normal(0, 1, (Hh//2, W//2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]
CIOS = [GONG]+[z+.24 for z in ZERA]+[MLOT, KRATA+.02]
def obrob(fr, i):
    t = i/FPS; u, t0, t1 = ujecie(t); x = fr.astype(np.float32); x = 255*(x/255)**.90
    x *= VIN; x += ZI[i % 6]*1.8
    for h in CIOS:
        a = t-h
        if 0 <= a < .3: k = (1-a/.3)*(16 if h != GONG else 22); x = np.roll(x, (int(k*math.sin(a*95)), int(k*.6*math.cos(a*80))), (0, 1))
        if 0 <= a < .05: x = x*.85+30
    img = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
    plansza(img, t, 0, S(2, 0)-.1, "TU JEST BŁĄD", 200, 122, ZOL); plansza(img, t, S(2, 0)-.1, A(3)-.05, "TO NIE ŻART", 200, 96, "white", (200, 28, 36, 245))
    zegar(img, t)
    plansza(img, t, S(9, 0), S(9, 3)-.05, "WYPŁATA", 330, 96, "white", (30, 98, 220, 245)); plansza(img, t, S(9, 3)-.05, ZERA[0]-.33, "CENY", 330, 96, "white", (30, 98, 220, 245)); plansza(img, t, ZERA[0]+.24, B(9)+1.25, "–"+"0"*min(4, sum(t > z+.24 for z in ZERA)), 330, 150, "#ff4b3e")
    if ZERA[3]+.6 <= t < B(9)+1.25: plansza(img, t, ZERA[3]+.6, B(9)+1.25, "500 zł", 1310, 150, ZOL)
    plansza(img, t, S(11, 5)-.1, B(11)+.3, "MINĘŁY 32 LATA", 335, 100, "white", (200, 28, 36, 245))
    if S(14, 8) <= t < B(14)+.15: plansza(img, t, S(14, 8), B(14)+.15, licznik(t), 1520, 104, ZOL)
    plansza(img, t, S(18, 0), KOLKO+.5, "SEJM…", 1330, 100); plansza(img, t, KOLKO+.5, A(19)-.05, "KONSTYTUCYJ?Y", 1330, 112, "#ff4b3e")
    plansza(img, t, S(20, 6)-.1, B(20)+.35, "ok. 950 zł", 330, 130, "white", (22, 140, 70, 245))
    if t >= A(22): karty(img, t); napis(img, t, 1290)
    else: napis(img, t, {"kartki": 1240, "kal94": 1240, "bank": 1240, "krata": 1240}.get(u, 1130))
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
    # muzyka: uderzenie orkiestry (ok. 26 s) trafia w północ
    mz = wcz(P/"audio/muzyka/tajemnica.mp3"); h = int(.1*SR); e = np.array([np.sqrt((mz[i:i+h]**2).mean()) for i in range(0, len(mz)-h, h)]); i0 = 200; sk = np.array([e[i:i+3].mean()/(e[i-8:i].mean()+.006) for i in range(i0, min(len(e)-3, 330))]); uder = (i0+int(sk.argmax()))*.1; print("uderzenie w muzyce", round(uder, 1), "z", round(len(mz)/SR, 1), "s, gong", GONG)
    off = GONG-uder; m = mz[int(max(0, -off)*SR):]; m = m*.085/np.sqrt((m**2).mean()); ti = np.arange(len(m))/SR+max(0, off)
    # wyrównanie cichych części (orkiestra ma być słyszalna przez cały film)
    w = int(2.5*SR); ob = np.sqrt(np.convolve(m**2, np.ones(w)/w, "same")+1e-7); m = m*(.075/ob)**.55
    m *= np.interp(ti, [0, A(8)-.2, GONG-.25, GONG-.02, GONG, GONG+2.5, A(11), A(16), A(18)-.05, A(18), KOLKO+.4, A(19), A(22), KON-.5, KON], [.9, .85, .25, .15, 1.35, 1, .85, .95, 1, .25, .3, 1.15, .95, .9, 0]).astype(np.float32); dod(tlo, m, max(0, off))
    if off > 0: dod(tlo, wygas(E["zegar"], off+.5), 0, -12)
    dod(tlo, wygas(E["fajerwerki"], 6.5), S(4, 2), -20, .3); dod(tlo, wygas(E["fajerwerki"], 9), GONG+.8, -9, .2); dod(tlo, wygas(E["zegar"], GONG-A(8)+.1), A(8)-.1, -5); dod(tlo, wygas(E["zegar"], 1.9), A(10)-.1, -14)
    X("uderzenie", 0, -9); X("blysk", S(1, 4)-.05, -13); X("swist", A(2)+1.8, -13, .3); X("pop", A(3)+.2, -6); X("szelest", A(3)-.05, -9)
    X("uderzenie", B(3)+.12, -14); X("papier", A(5)-.1, -12, dl=1.3); X("szelest", S(5, 2)-.15, -6); X("zero_b", S(6, 1)+.25, -13, .3, .8); X("zero_b", S(6, 3)+.25, -11, -.3, .9); X("pop", S(6, 6)+.2, -9)
    for q in (0, .15, .3): X("pop", S(7, 0)+.38+q, -7, (0, .4, -.4)[int(q/.15+.1)])
    X("gong", GONG, -1); X("uderzenie", GONG, -5)
    for i, z in enumerate(ZERA): X(("zero", "zero_b")[i % 2], z+.22, -1, (.5, .25, .05, -.1)[i], 1.1); X("moneta", z+.62, -15, .2, .8)
    X("swist", ZERA[3]+.25, -8); X("swist", S(10, 4)-.15, -9); X("uderzenie", S(10, 4)-.02, -12, dl=1.2)
    for i in range(14): X("szelest", A(11)+.2+(S(11, 5)-A(11)-.3)*(i/14)**.9, -13, (-1)**i*.3, .3)
    X("uderzenie", S(11, 5)-.05, -10); X("pop", S(12, 8)+.25, -8); X("moneta", S(12, 9)+.35, -8, .2); X("zero_b", A(13)+.5, -14, 0, .6); X("zero_b", A(13)+1.1, -14, .2, .6)
    X("szuflada", A(14)+.35, -5, dl=1.7); X("papier", WYPAD, -7); X("papier", WYPAD+1.1, -11, .3, 1.0); X("zero", KRATA, -4, 0, 1.4); X("uderzenie", KRATA, -9, dl=1.2)
    X("blysk", A(16)-.4, -8); X("swist", A(17)+.2, -14); X("olowek", KOLKO+.5, -3, dl=.9); X("uderzenie", KOLKO+.5, -8); X("olowek", LITERA+.05, -4, dl=.8); X("zero", MLOT, -2, .3, 1.2); X("blysk", MLOT+.15, -13)
    X("moneta", A(21)+.1, -20); X("szuflada", S(21, 6)+.05, -6, dl=1.4); X("szelest", A(22)-.05, -7); X("pop", S(22, 5)-.05, -4, -.3); X("pop", S(22, 7)-.05, -4, .3)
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
