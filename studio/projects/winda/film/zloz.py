"""Montaż: usage: python zloz.py obraz.mp4 wyjscie.mp4 | python zloz.py - x.mp4 (sam dźwięk) | python zloz.py --kadry obraz.mp4 dir 10,20"""
import json, sys, subprocess, math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).resolve().parent; P = H.parent; O = json.load(open(H/"os.json")); Z = O["Z"]; FPS = O["fps"]; N = O["n"]; W, Hh = 1080, 1920; SR = 48000
F = str(H/"../../../kreska/fonty/Poppins-ExtraBold.ttf"); ft = lambda s: ImageFont.truetype(F, int(s))
A = lambda k: Z[k][0]
ZOL = "#ffd21f"; CZE = "#ff4a3d"
def ujecia():
    s = (H/"film.py").read_text(); a = s.index("UJ = ["); b = s.index("NAG ="); ns = dict(Z=Z, A=A, E_=lambda k: Z[k][1]); exec(s[a:b], ns); return ns["ujecie"]
UJ = ujecia()
MOC = set("dziesięć jedenastym śmieci nowy regulamin nie odpowiadaj włosy sąsiad państwu sam górę wysiadaj jedenaste mamy niżej udało zakleił lustro jedzie patrzyłem ty cofnij film ile osób".split())
czysc = lambda w: w.lower().strip(".,:?!„”…»«")
kaw = []
for k in O["glosy"]:
    cur = []
    for i, w in enumerate(k["slowa"]):
        s = w["w"]; cur.append((s, w)); nast = k["slowa"][i+1]["w"] if i+1 < len(k["slowa"]) else ""; dl = sum(len(x[0])+1 for x in cur)
        if s.rstrip("”»")[-1] in ".,:?!…" and dl > 3 or dl+len(nast) > 15 or not nast or len(cur) >= 3: kaw.append(dict(g=k["g"], sl=cur, a=cur[0][1]["t"], b=cur[-1][1]["end"])); cur = []
for a, b in zip(kaw, kaw[1:]): a["b"] = min(b["a"], a["b"]+.35)
def napis(img, t, y0):
    for k in kaw:
        if k["a"]-.03 <= t < k["b"]:
            age = t-k["a"]; sz = 84*(1+.14*max(0, 1-(age+.03)/.1))*(1.25 if k["g"] == "D" else 1); f = ft(sz); im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); linie = [[]]
            for s, w in k["sl"]:
                L = linie[-1]+[(s, w)]
                if d.textlength(" ".join(x[0] for x in L), font=f) > 900 and linie[-1]: linie.append([(s, w)])
                else: linie[-1] = L
            y = 210-(len(linie)-1)*52
            for L in linie:
                x = (W-d.textlength(" ".join(q[0] for q in L), font=f))/2
                for s, w in L:
                    kol = {"S": "#8fd0ff", "M": "#ff9ed2", "D": CZE}.get(k["g"]) or (ZOL if czysc(s) in MOC else "white")
                    d.text((x, y), s, font=f, fill=kol, anchor="lm", stroke_width=11, stroke_fill="black"); x += d.textlength(s+" ", font=f)
                y += 104
            a = im.filter(ImageFilter.GaussianBlur(10)).split()[3].point(lambda v: int(v*.8)); bl = Image.new("RGBA", im.size, (0, 0, 0, 255)); bl.putalpha(a); img.paste(bl, (0, y0+8), bl); img.paste(im, (0, y0), im); return
def pigulka(w, h, r, kol, a): im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w-1, h-1), r, fill=(*kol, a)); return im
def tyt(d, y, x, k, s): d.text((W/2, y), x, font=ft(s), fill=k, anchor="mm", stroke_width=12, stroke_fill="black")
ZAS = [(A("N4")+3.3, "NIE ODPOWIADAJ"), (A("N9")+2.7, "NIE WYSIADAJ"), (A("N14")+1.2, "NIE PATRZ W LUSTRO")]
def zasady(img, t, u):
    if t > A("cofnij") or u in ("lustro", "punkt1", "punkt2", "punkt3", "tasma"): return
    for i, (s, tx) in reversed(list(enumerate(ZAS))):
        if t >= s:
            f = ft(40); n = f"PUNKT {i+1}/3"; w = int(f.getlength(n)+f.getlength(tx)+110); q = 1-(1-min(1, (t-s)/.18))**3; im = pigulka(w, 78, 39, (12, 13, 17), 200); d = ImageDraw.Draw(im)
            d.rounded_rectangle((8, 8, 44+f.getlength(n), 70), 31, fill="#d8232a"); d.text((26, 39), n, font=f, fill="white", anchor="lm"); d.text((66+f.getlength(n), 39), tx, font=f, fill="white", anchor="lm"); img.paste(im, ((W-w)//2, int(180-70*(1-q))), im); return
SEK = f"0:{int(A('lustro')+1):02d}"
def nakladki(img, t, u, t0):
    d = ImageDraw.Draw(img)
    if u == "hak":
        tyt(d, 200, "W BLOKU JEST", "white", 92); tyt(d, 318, "10 PIĘTER", "white", 128)
        if t > A("jeden"): tyt(d, 850, "TO JEST 11.", CZE, 128*(1+.35*math.exp(-(t-A("jeden"))*14)))
    if u == "cofnij":
        q = t-t0; im = pigulka(620, 150, 40, (200, 28, 36), 240); e = ImageDraw.Draw(im)
        for x in (50, 100): e.polygon([(x+44, 38), (x+44, 112), (x, 75)], fill="white")
        e.text((180, 75), f"COFNIJ {SEK}", font=ft(58), fill="white", anchor="lm"); img.paste(im, (230, 190), im)
        if q > 1.5: tyt(d, 450, "ILE OSÓB?", ZOL, 124*(1+.3*math.exp(-(q-1.5)*12)))
    if u == "final" and t > Z["D1"][0]+1.1: tyt(d, 300, "NIE ODPOWIADAJ", "white", 104)
yy, xx = np.mgrid[0:Hh, 0:W]; rr = np.hypot((xx-W/2)/(W/2), (yy-Hh/2)/(Hh/2)); VIN = (1-.42*np.clip(rr-.55, 0, 1)**1.5)[..., None].astype(np.float32)
rng = np.random.default_rng(1); ZIARNO = [rng.normal(0, 1, (Hh//2, W//2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]
def obrob(fr, i):
    t = i/FPS; u, t0, t1 = UJ(t); x = fr.astype(np.float32); ciem = u in ("hak", "ciemno", "mama", "zamyka", "final", "obrot")
    if ciem: x = 255*(x/255)**.86
    s = 5 if u in ("final", "cofnij") or 0 <= t-A("hit") < .6 else 3; x[:, :, 0] = np.roll(x[:, :, 0], s, 1)*.5+x[:, :, 0]*.5; x[:, :, 2] = np.roll(x[:, :, 2], -s, 1)*.5+x[:, :, 2]*.5
    if u == "cofnij":  # taśma wideo przy cofaniu
        x = x*.9+x.mean(2, keepdims=True)*.1; x[::4] *= .8; b = int(((t-t0)*900) % Hh); x[b:b+90] = np.roll(x[b:b+90], 40, 1)*1.15+14
        if t-t0 < .35: x = np.roll(x, int(260*(1-(t-t0)/.35)), 0); x += rng.normal(0, 26, (Hh, W, 1))
    x *= VIN; x += ZIARNO[i % 6]*(3.2 if ciem else 2.2)
    for h, m in ((A("jeden"), .5), (A("hit"), 1), (A("D1")-.45, .6)):
        a = t-h
        if 0 <= a < .45: k = (1-a/.45)*26*m; x = np.roll(x, (int(k*math.sin(a*95)), int(k*math.cos(a*80))), (0, 1))
        if 0 <= a < .06 and m == 1: x = x*.6+100
    if u == "czern": return Image.new("RGB", (W, Hh))
    img = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)); zasady(img, t, u); nakladki(img, t, u, t0)
    napis(img, t, {"punkt1": 1330, "punkt2": 1330, "punkt3": 1430, "kartka": 1330, "tasma": 1370}.get(u, 1190)); return img
def robota(a): return obrob(*a).tobytes()
# ---------- dźwięk
def wcz(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
def filtr(a, lo, hi): f = np.fft.rfft(a); q = np.fft.rfftfreq(len(a), 1/SR); return np.fft.irfft(f/(1+(lo/np.maximum(q, 1))**4)/(1+(q/hi)**4), len(a)).astype(np.float32)
def dzwiek(plik):
    D = N/FPS; L = int(D*SR)+SR; tlo = np.zeros((L, 2), np.float32); sfx = np.zeros((L, 2), np.float32); glos = np.zeros((L, 2), np.float32)
    def dod(b, a, t, db=0, pan=0):
        i = int(t*SR); a = a*10**(db/20)
        if i < 0: a = a[-i:]; i = 0
        a = a[:L-i]; b[i:i+len(a)] += np.stack([a*math.sqrt((1-pan)/2), a*math.sqrt((1+pan)/2)], 1)*1.414
    def rms(a): h = 960; e = np.sqrt((a[:len(a)//h*h].reshape(-1, h)**2).mean(1)); return np.sqrt((e[e > e.max()*.12]**2).mean())
    def pog(a, sek, ton, mok):
        r = np.random.default_rng(3).normal(0, 1, int(sek*SR*2)).astype(np.float32)*np.exp(-np.arange(int(sek*SR*2))/SR/sek*3.5).astype(np.float32); r = filtr(r, 200, ton); r /= np.sqrt((r**2).sum()); m = len(a)+len(r)
        w = np.fft.irfft(np.fft.rfft(a, m)*np.fft.rfft(r, m), m).astype(np.float32)*mok; w[:len(a)] += a; return w
    nag = {g: wcz(P.parent/n/"audio/narration.wav") for g, n in (("N", "winda"), ("S", "winda_sasiad"), ("M", "winda_mama"), ("D", "winda_on"))}
    for k in O["glosy"]:
        g = k["g"]; a = nag[g][max(0, int((k["src"]-.05)*SR)):int((k["end"]+.14)*SR)].copy(); f = int(.02*SR); a[:f] *= np.linspace(0, 1, f); a[-f*3:] *= np.linspace(1, 0, f*3)
        if g == "N":  # wyrównanie głośności fraz, żeby szept nie ginął
            h = int(.4*SR); e = np.sqrt(np.convolve(a*a, np.ones(h)/h, "same"))+1e-5; q = np.clip((np.median(e[e > e.max()*.2])/e)**.6, .6, 2.2); a *= np.convolve(q, np.ones(h)/h, "same").astype(np.float32)
        a *= .115/rms(a)
        if g == "S": a = pog(a, .4, 4000, .35)
        if g == "M": a = pog(filtr(a, 160, 3200), 1.3, 2600, .9)*.85
        if g == "D": a = pog(a+.5*filtr(a, 40, 260), .25, 5000, .15)*1.15
        dod(glos, a, k["t"]-.05, 0, {"N": 0, "S": .05, "M": 0, "D": -.6}[g])
    E = {p.stem: wcz(p) for p in [*(P/"audio/efekty").glob("*.mp3"), *(P.parent/"niety/audio/efekty").glob("*.mp3")]}
    for n in E: E[n] = E[n]/max(1e-4, np.abs(E[n]).max())*.9
    mz = wcz(P/"audio/muzyka/winda.mp3"); mz *= .085/np.sqrt((mz**2).mean()); ti = np.arange(len(mz))/SR
    mz *= np.interp(ti, [0, 4, A("panstwu")-.1, A("panstwu")+.1, A("N7"), A("gora"), A("otw11"), A("otw11")+.3, A("hit")-.5, A("hit"), A("hit")+.1, A("hit")+1, A("N14"), A("ty") if "ty" in Z else A("N15b"), A("final"), A("final")+.6, A("D1")+1.5, A("cios")], [1.2, .75, .75, .15, .55, .9, 1.25, .55, .5, .25, 1.3, .7, .75, 1.0, 1.0, .35, .5, 1.0]).astype(np.float32); dod(tlo, mz, 0, -1)
    def petla(n, a, b, db):
        x = E[n]; s = 0; f = int(.25*SR); t = a
        while t < b-.05:
            q = x[:int(min(len(x)/SR, b-t+.25)*SR)].copy(); m = min(f, len(q)//3); q[:m] *= np.linspace(0, 1, m); q[-m:] *= np.linspace(1, 0, m); dod(tlo, q, t, db); t += len(q)/SR-.25
    for a, b in ((0, A("jeden")), (A("jazda"), A("stop9")+.1), (A("gora")+.4, A("p11")+.3), (A("wdol"), A("cios"))): petla("winda_jedzie", a, b, -15)
    for a, b in ((A("jeden"), A("dom")), (A("otw11"), A("hit")+.7)): petla("korytarz", a, b, -13)
    petla("klatka", A("dom"), A("zam10")+1, -20); petla("klatka", A("otw9"), A("zam9")+.6, -18); petla("bal", A("dom"), A("zam10")+1.1, -30)
    S = lambda n, t, db=0, pan=0: dod(sfx, E[n], t, db, pan)
    S("uderzenie", 0, -9); S("winda_stop", A("jeden")-.05, -3); S("uderzenie", A("jeden"), -8); S("drzwi_otw", A("jeden")+.3, -9)
    S("worek", A("dom")+.1, -9, .4); S("drzwi_zam", A("zam10")-.2, -8); S("winda_start", A("jazda"), -7); S("winda_stop", A("stop9"), -7); S("drzwi_otw", A("otw9")-.2, -8)
    S("skrzypniecie", A("N7")+.8, -14, -.6); S("oddech_za", A("N7")+1.0, -13, -.7); S("drzwi_zam", A("zam9")-.45, -7); S("guzik", A("guzik0")+.33, -3, .2); S("winda_start", A("gora"), -4)
    S("winda_stop", A("p11"), -3); S("swietlowka", A("p11"), -14); S("drzwi_otw", A("otw11")-.2, -6); S("drzwi_zam", A("zam11"), -10); S("uderzenie", A("hit"), -1); S("drzwi_zam", A("hit")+.05, -3)
    S("winda_start", A("wdol")-.5, -7); S("tasma", A("zrywa")+.05, -4, .1); S("oddech_za", A("N14")+2.6, -10, -.8); S("swietlowka", A("obrot"), -13); S("obrot", A("cofnij")-.15, -7); S("swietlowka", A("final"), -12); S("oddech_za", A("final")-.4, -6, -.7); S("uderzenie", A("D1")-.47, -7); S("uderzenie", A("cios"), -1)
    for a, b, bpm in ((A("N7")+.5, A("zam9"), 88), (A("otw11"), A("hit"), 112), (A("N14"), A("cofnij"), 104), (A("final"), A("cios"), 132)):
        t = a; x = np.arange(int(.16*SR))/SR; h = (np.sin(2*np.pi*(52*x-60*x*x))*np.exp(-x*24)).astype(np.float32)
        while t < b: dod(sfx, h, t, -9); dod(sfx, h, t+.17, -13); t += 60/bpm
    pod = tlo+sfx; duck = np.ones(L, np.float32); gm = glos.mean(1); pm = pod.mean(1)
    for k in O["glosy"]:
        i, j = int(k["t"]*SR), int((k["t"]+k["end"]-k["src"])*SR); snr = 20*math.log10(np.sqrt((gm[i:j]**2).mean())/np.sqrt((pm[i:j]**2).mean())); q = min(.85, 10**((snr-9)/20)); i = max(0, i-int(.08*SR)); duck[i:j+int(.05*SR)] = np.minimum(duck[i:j+int(.05*SR)], q); print(k["g"], k["slowa"][0]["w"], round(snr, 1), round(q, 2))
    w = int(.12*SR); duck = np.convolve(np.pad(duck, w, mode="edge"), np.ones(w)/w, "same")[w:-w]; mix = glos+pod*duck[:, None]; K = int(A("cios")*SR)+int(.25*SR); og = int(.25*SR); mix[K:K+og] *= np.linspace(1, .25, og)[:, None]; mix[K+og:] *= .25; mix = np.tanh(mix[:int(D*SR)]*1.15)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(plik)], input=mix.astype(np.float32).tobytes(), check=True)
def czytaj(src): return subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{Hh}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
if __name__ == "__main__":
    from multiprocessing import Pool
    if sys.argv[1] == "--kadry":  # z katalogu klatek PNG
        for p in sorted(Path(sys.argv[2]).glob("*.png")): im = Image.open(p).convert("RGB").resize((W, Hh)); obrob(np.asarray(im), int(p.stem)).resize((360, 640)).save(Path(sys.argv[3])/p.name)
        sys.exit()
    src, out = sys.argv[1:3]; wav = Path(out).with_suffix(".wav"); dzwiek(wav)
    if src == "-": sys.exit()
    r = czytaj(src); w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{Hh}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    def kl():
        for i in range(N):
            b = r.stdout.read(W*Hh*3)
            if len(b) < W*Hh*3: return
            yield np.frombuffer(b, np.uint8).reshape(Hh, W, 3), i
    with Pool(4) as p:
        for b in p.imap(robota, kl(), 4): w.stdin.write(b)
    w.stdin.close(); w.wait(); print("gotowe", out)
