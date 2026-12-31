"""Rysowane banknoty i tabliczki (PIL). Własne projekty wzorowane na układzie dawnych banknotów, nie skany."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import math, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; T = H/"tex"; T.mkdir(exist_ok=True); FO = H/"../../../kreska/fonty"
POP = lambda s: ImageFont.truetype(str(FO/"Poppins-ExtraBold.ttf"), int(s)); SER = lambda s: ImageFont.truetype(str(FO/"IMFell.ttf"), int(s)); ODR = lambda s: ImageFont.truetype(str(FO/"CaveatBrush.ttf"), int(s))
def hx(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def mix(a, b, u): return tuple(int(p+(q-p)*u) for p, q in zip(a, b))
def tlo(W, Hh, kol):
    """poziome przejście kolorów + drobna fala"""
    x = np.linspace(0, len(kol)-1, W); a = np.array([hx(k) for k in kol], float); i = np.minimum(x.astype(int), len(kol)-2); f = (x-i)[:, None]; r = a[i]*(1-f)+a[i+1]*f
    return Image.fromarray(np.repeat(r[None], Hh, 0).astype(np.uint8))
def fale(im, kol, n=46, gr=2, amp=.05, fz=0):
    W, Hh = im.size; d = ImageDraw.Draw(im)
    for i in range(n):
        y0 = Hh*(i+.5)/n; p = [(x, y0+Hh*amp*math.sin(x/W*math.tau*5+i*.33+fz)+Hh*amp*.5*math.sin(x/W*math.tau*13-i*.5)) for x in range(0, W+12, 12)]; d.line(p, fill=kol, width=gr)
def rozeta(d, cx, cy, R, kol, k=12, warstw=9, gr=2, a=.16):
    for w in range(warstw):
        r0 = R*(1-w/warstw*.86); f = w*math.pi/warstw
        p = [(cx+(r0*(1+a*math.sin(k*t+f)))*math.cos(t), cy+(r0*(1+a*math.sin(k*t+f)))*math.sin(t)) for t in [i/360*math.tau for i in range(361)]]; d.line(p, fill=kol, width=gr)
        p = [(cx+(r0*(1+a*math.sin(k*t-f+1.5)))*math.cos(t), cy+(r0*(1+a*math.sin(k*t-f+1.5)))*math.sin(t)) for t in [i/360*math.tau for i in range(361)]]; d.line(p, fill=kol, width=gr)
def orzel(S, jasny, ciemny):
    """orzeł z piór, symetryczny; zwraca RGBA SxS"""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S/2; g = max(2, S//230)
    def pioro(x, y, dl, sz, kat, lustro=True):
        for s in ((1, -1) if lustro else (1,)):
            p = []
            for i in range(25):
                t = i/24*math.tau; u = (math.cos(t)+1)/2*dl; v = math.sin(t)*sz*(.55+.45*u/dl); a = kat
                p.append((c+s*(x+u*math.cos(a)-v*math.sin(a)), y+u*math.sin(a)+v*math.cos(a)))
            d.polygon(p, fill=jasny, outline=ciemny, width=g); d.line([(c+s*x, y), (c+s*(x+dl*.85*math.cos(kat)), y+dl*.85*math.sin(kat))], fill=ciemny, width=max(1, g-1))
    for i in range(7): pioro(0, S*.64, S*(.29-.012*abs(i-3)), S*.026, math.pi/2+(i-3)*.17, False)  # ogon
    for i in range(9):  # lotki
        u = i/8; pioro(S*(.10+.27*u), S*(.43-.23*u+.05*math.sin(u*3)), S*(.30-.03*abs(i-4)), S*.026, math.pi*(.47-.10*u))
    for i in range(7): u = i/6; pioro(S*(.08+.27*u), S*(.40-.215*u), S*.14, S*.024, math.pi*(.45-.10*u))
    for s in (1, -1): d.line([(c+s*S*.07, S*.42), (c+s*S*.2, S*.30), (c+s*S*.31, S*.185), (c+s*S*.37, S*.20)], fill=ciemny, width=int(S*.052), joint='curve'); d.line([(c+s*S*.07, S*.42), (c+s*S*.2, S*.30), (c+s*S*.31, S*.185), (c+s*S*.366, S*.20)], fill=jasny, width=int(S*.04), joint='curve')
    [d.ellipse((c+q*S*.37-S*.026, S*.174, c+q*S*.37+S*.026, S*.226), fill=jasny, outline=ciemny, width=g) for q in (1, -1)]; d.ellipse((c-S*.115, S*.34, c+S*.115, S*.72), fill=jasny, outline=ciemny, width=g)
    for r in range(6):
        for q in range(-2, 3):
            x = c+q*S*.04+(r % 2)*S*.02; y = S*(.42+r*.042)
            if abs(x-c) < S*.085: d.arc((x-S*.02, y-S*.02, x+S*.02, y+S*.02), 10, 170, fill=ciemny, width=max(1, g-1))
    d.polygon([(c-S*.10, S*.44), (c-S*.05, S*.25), (c+S*.055, S*.25), (c+S*.10, S*.44)], fill=jasny, outline=ciemny, width=g); d.ellipse((c-S*.065, S*.185, c+S*.06, S*.30), fill=jasny, outline=ciemny, width=g)
    d.polygon([(c-S*.045, S*.205), (c-S*.10, S*.215), (c-S*.135, S*.245), (c-S*.128, S*.30), (c-S*.105, S*.268), (c-S*.045, S*.275)], fill='#d9a441', outline=ciemny, width=g); d.ellipse((c-S*.035, S*.22, c-S*.015, S*.24), fill=ciemny)
    d.polygon([(c-S*.06, S*.19), (c-S*.075, S*.115), (c-S*.035, S*.155), (c, S*.095), (c+S*.035, S*.155), (c+S*.075, S*.115), (c+S*.055, S*.19)], fill=jasny, outline=ciemny, width=g)
    for s in (1, -1):
        d.line([(c+s*S*.06, S*.69), (c+s*S*.13, S*.78)], fill=ciemny, width=int(S*.03))
        for q in (-.5, 0, .5): a = math.pi/2-s*(.35+q); d.line([(c+s*S*.13, S*.78), (c+s*S*.13+S*.055*math.cos(a), S*.78+S*.055*math.sin(a))], fill=ciemny, width=int(S*.016))
    return im
def papier(im, s=3, zg=()):
    a = np.asarray(im).astype(np.float32); r = np.random.default_rng(2); n = r.normal(0, s, a.shape[:2]); a += n[..., None]
    b = np.asarray(Image.fromarray((r.random((9, 18))*255).astype(np.uint8)).resize(im.size, Image.BICUBIC), np.float32)/255-.5; a *= (1+b*.07)[..., None]
    x = np.arange(a.shape[1])/a.shape[1]
    for z in zg: a *= (1-.10*np.exp(-((x-z)/.0022)**2)+.05*np.exp(-((x-z-.005)/.004)**2))[None, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def rewers(nazwa, blad=True):
    """rewers 2 000 000 zł z 1992 r.: orzeł, SEJM / KONSTYTUCYJY / 1919 r. po lewej u dołu"""
    W, Hh = 4096, 1870; C = "#33180f"; im = tlo(W, Hh, ["#d9b98a", "#e6cf9f", "#dcae95", "#c9b7a9", "#e3c794", "#cfa574"]); fale(im, "#c08f63", 60, 3, .035); fale(im, "#b9a0a0", 40, 2, .06, 2); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 60), fill="#f1e6cd"); d.rectangle((0, Hh-60, W, Hh), fill="#f1e6cd"); d.rectangle((0, 0, 60, Hh), fill="#f1e6cd"); d.rectangle((W-60, 0, W, Hh), fill="#f1e6cd")
    for q in (74, 92): d.rectangle((q, q, W-q, Hh-q), outline=C, width=6)
    rozeta(d, W*.52, Hh*.5, 800, "#a3603f", 16, 14, 4, .1); rozeta(d, W*.52, Hh*.5, 560, "#7b3a2c", 24, 8, 3, .06); rozeta(d, 560, 560, 330, "#a8713f", 9, 9, 4); rozeta(d, W-560, Hh-560, 420, "#9b5b3d", 11, 10, 4); rozeta(d, W-560, Hh-560, 220, "#6e3325", 8, 6, 4)
    s = 1290; cx, cy = int(W*.52), int(Hh*.5)  # tarcza z orłem
    t = [(cx-560, cy-640), (cx+560, cy-640), (cx+560, cy+200), (cx+380, cy+500), (cx, cy+690), (cx-380, cy+500), (cx-560, cy+200)]; d.polygon(t, fill="#7a2a1f", outline=C, width=14)
    for y in range(cy-630, cy+680, 13): d.line([(cx-556, y), (cx+556, y)], fill="#8f3b2c", width=3) if y < cy+195 else None
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(t, fill=255); d.line(t+[t[0]], fill=C, width=16, joint="curve"); e = orzel(s, "#f3e3c2", C); im.paste(e, (cx-s//2, cy-s//2-20), e); d = ImageDraw.Draw(im)
    def nap(x, y, tx, f, kol=C, an="mm", o=0): d.text((x, y), tx, font=f, fill=kol, anchor=an, stroke_width=o, stroke_fill="#ecd6a8" if o else None)
    nap(150, 150, "NARODOWY BANK POLSKI", SER(150), an="lt", o=5)
    nap(620, 560, "2 000 000", POP(180), "#4a1d12", o=8)
    x = 760
    nap(x, 1270, "SEJM", SER(150), o=5); nap(x, 1430, "KONSTYTUCYJY" if blad else "KONSTYTUCYJNY", SER(150), o=5); nap(x, 1590, "1919 r.", SER(150), o=5)
    nap(W-150, 150, "2 000 000", POP(230), "#4a1d12", "rt", 8); nap(W-560, Hh-560, "ZŁ", POP(230), "#4a1d12", o=8)
    for i, l in enumerate(("BANKNOTY EMITOWANE PRZEZ", "NARODOWY BANK POLSKI SĄ PRAWNYM", "ŚRODKIEM PŁATNICZYM W POLSCE")): nap(W-170, 520+i*70, l, SER(56), an="rt")
    im = papier(im, 3, (.25, .5, .75)); im.save(T/f"{nazwa}.jpg", quality=93); return im
def popiersie(d, x, y, s, k1, k2, styl):
    """prosta rycina: głowa, włosy/korona, ramiona"""
    d.polygon([(x-s*.62, y+s*.95), (x-s*.45, y+s*.38), (x-s*.15, y+s*.22), (x+s*.15, y+s*.22), (x+s*.45, y+s*.38), (x+s*.62, y+s*.95)], fill=k1); d.ellipse((x-s*.24, y-s*.38, x+s*.24, y+s*.28), fill=k2, outline=k1, width=int(s*.02))
    for q in range(16): yy = y+s*(.40+q*.034); d.line([(x-s*.55, yy), (x+s*.55, yy)], fill=k2, width=max(1, int(s*.006)))
    for q in (-1, 1): d.ellipse((x+q*s*.1-s*.03, y-s*.08, x+q*s*.1+s*.03, y-s*.04), fill=k1); d.line([(x+q*s*.05, y-s*.125), (x+q*s*.15, y-s*.12)], fill=k1, width=int(s*.02))
    d.line([(x, y-s*.05), (x-s*.03, y+s*.07), (x+s*.02, y+s*.08)], fill=k1, width=int(s*.014)); d.line([(x-s*.07, y+s*.15), (x+s*.07, y+s*.15)], fill=k1, width=int(s*.018))
    if styl == "korona": d.polygon([(x-s*.25, y-s*.22), (x-s*.32, y-s*.55), (x-s*.14, y-s*.40), (x, y-s*.62), (x+s*.14, y-s*.40), (x+s*.32, y-s*.55), (x+s*.25, y-s*.22)], fill=k1); d.pieslice((x-s*.25, y-s*.05, x+s*.25, y+s*.45), 20, 160, fill=k1)
    elif styl == "broda": d.pieslice((x-s*.25, y-s*.10, x+s*.25, y+s*.48), 10, 170, fill=k1); d.pieslice((x-s*.27, y-s*.45, x+s*.27, y+s*.12), 180, 360, fill=k1)
    else: d.pieslice((x-s*.29, y-s*.48, x+s*.29, y+s*.16), 175, 365, fill=k1); d.rectangle((x-s*.29, y-s*.17, x-s*.21, y+s*.05), fill=k1); d.rectangle((x+s*.21, y-s*.17, x+s*.29, y+s*.05), fill=k1)
def awers(nazwa, kw, slownie, kol, c, jas, styl, stary=True):
    W, Hh = 2048, 936; im = tlo(W, Hh, kol); fale(im, c+"55" if 0 else jas, 40, 2, .05); d = ImageDraw.Draw(im)
    for q, z in ((0, 34),): d.rectangle((0, 0, W, z), fill="#f2ead8"); d.rectangle((0, Hh-z, W, Hh), fill="#f2ead8"); d.rectangle((0, 0, z, Hh), fill="#f2ead8"); d.rectangle((W-z, 0, W, Hh), fill="#f2ead8")
    d.rectangle((44, 44, W-44, Hh-44), outline=c, width=5); rozeta(d, 640, 520, 330, c, 14, 9, 2, .12); rozeta(d, 1500, 480, 400, c, 18, 9, 2, .08); popiersie(d, 1500, 470, 560, c, jas, styl)
    e = orzel(200, jas, c); im.paste(e, (70, 70), e); d = ImageDraw.Draw(im); d.text((300, 80), "NARODOWY BANK POLSKI" if not stary else "RZECZPOSPOLITA POLSKA", font=SER(70), fill=c)
    s = 215 if len(kw) < 8 else 178
    d.text((620, 490), kw, font=POP(s), fill=c, anchor="mm", stroke_width=9, stroke_fill="#f6ecd4"); d.text((620, 670), slownie, font=SER(78), fill=c, anchor="mm", stroke_width=4, stroke_fill="#f6ecd4"); d.text((90, Hh-150), kw, font=POP(70), fill=c); papier(im, 3, (.5,)).save(T/f"{nazwa}.jpg", quality=90)
def tab(nazwa, w, h, tx, f, tl, kol, ramka=None, dop=None):
    im = Image.new("RGB", (w, h), tl); d = ImageDraw.Draw(im)
    if ramka: d.rectangle((14, 14, w-15, h-15), outline=ramka, width=10)
    d.multiline_text((w/2, h/2), tx, font=f, fill=kol, anchor="mm", align="center", spacing=8); dop(d) if dop else None; im.save(T/f"{nazwa}.png")
if __name__ == "__main__":
    rewers("rewers"); rewers("rewers_ok", False)
    awers("n100k", "100 000", "STO TYSIĘCY ZŁOTYCH", ["#cfe0c0", "#a9c79a", "#d5d9b0", "#9fbf9a"], "#1f4a33", "#e3ecd0", "wlos"); awers("n500k", "500 000", "PIĘĆSET TYSIĘCY ZŁOTYCH", ["#e3cdb0", "#c9a37c", "#e5d2a8", "#b98f6c"], "#54301c", "#f0e2c4", "broda"); awers("n1m", "1 000 000", "JEDEN MILION ZŁOTYCH", ["#d8c3d9", "#a78fb8", "#dcc6cf", "#9a86b4"], "#3a2456", "#ece0ee", "broda")
    awers("n50", "50", "PIĘĆDZIESIĄT ZŁOTYCH", ["#bcd3ea", "#7fa8d4", "#c4dbe6", "#7b9fd0"], "#173a6b", "#dcebf5", "korona", False)
    tab("cena_jajko", 900, 420, "2 000 zł", POP(190), "#ffe94a", "#c01818", "#c01818"); tab("cena_cukier", 900, 420, "9 900 zł", POP(190), "#ffe94a", "#c01818", "#c01818"); tab("cena_nowa", 900, 420, "0,20 zł", POP(200), "#ffe94a", "#c01818", "#c01818")
    tab("cukier", 512, 700, "CUKIER\n1 kg", POP(96), "#f3f1ea", "#1f4fa0", "#1f4fa0"); tab("wymiana", 1400, 300, "WYMIANA STARYCH\nPIENIĘDZY", POP(110), "#123a63", "#ffffff"); tab("zamkniete", 1300, 760, "KONIEC\nWYMIANY\n31.12.2010", POP(150), "#f4efe4", "#c01818", "#c01818"); tab("odcinek", 1100, 620, "WYPŁATA\n5 328 000 zł", POP(150), "#f7f3e6", "#1a1a1a", "#8a8a8a")
    def kart(n, dz, mies, rok, k): 
        im = Image.new("RGB", (900, 1200), "#fbf7ec"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 260), fill=k); d.text((450, 135), mies, font=POP(120), fill="white", anchor="mm"); d.text((450, 610), dz, font=POP(520), fill=k, anchor="mm"); d.text((450, 1050), rok, font=POP(200), fill="#1a1a1a", anchor="mm"); im.save(T/f"{n}.png")
    kart("k94", "31", "GRUDZIEŃ", "1994", "#22252c")
    for r in range(1995, 2028): kart(f"k{r}", "1", "STYCZEŃ", str(r), "#c01818")
    im = Image.new("RGB", (1024, 1024), "#f4ecd6"); d = ImageDraw.Draw(im); d.ellipse((20, 20, 1004, 1004), outline="#3a2414", width=14)
    for i in range(60): a = i/60*math.tau; r = 440 if i % 5 else 420; d.line([(512+r*math.sin(a), 512-r*math.cos(a)), (512+465*math.sin(a), 512-465*math.cos(a))], fill="#2a1a10", width=6 if i % 5 else 14)
    for i, s in enumerate("XII I II III IV V VI VII VIII IX X XI".split()): a = i/12*math.tau; d.text((512+345*math.sin(a), 512-345*math.cos(a)), s, font=SER(120), fill="#2a1a10", anchor="mm")
    im.save(T/"zegar.png")
    im = Image.new("RGB", (1024, 1024), "#e9dfc9"); d = ImageDraw.Draw(im)  # cerata w kratę z kwiatkami
    for i in range(8):
        for j in range(8):
            if (i+j) % 2: d.rectangle((i*128, j*128, i*128+127, j*128+127), fill="#c9d6c4")
            x, y = i*128+64, j*128+64; [d.ellipse((x+20*math.cos(q*1.257)-13, y+20*math.sin(q*1.257)-13, x+20*math.cos(q*1.257)+13, y+20*math.sin(q*1.257)+13), fill="#b8523f" if (i+j) % 2 else "#4d6f9a") for q in range(5)]; d.ellipse((x-9, y-9, x+9, y+9), fill="#e7b93c")
    im.save(T/"cerata.png")
    im = tlo(600, 400, ["#1b2f8a", "#5a2f9a", "#b03a7a"]); d = ImageDraw.Draw(im); r = np.random.default_rng(1)
    for i in range(70): x, y, q = r.uniform(0, 600), r.uniform(0, 400), r.uniform(1, 4); d.ellipse((x-q, y-q, x+q, y+q), fill="#fff3c0")
    d.text((300, 200), "1995", font=POP(190), fill="#ffe14a", anchor="mm", stroke_width=8, stroke_fill="#3a1050"); im.save(T/"tv.png")
