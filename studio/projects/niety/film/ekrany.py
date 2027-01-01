"""Ekrany telefonu (PIL)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H/"ekrany"; O.mkdir(exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FP = str(H/"../../../kreska/fonty/Poppins-ExtraBold.ttf")
W, Hh = 730, 1570
f = lambda p, s: ImageFont.truetype(p, s)
def stat(d, g, col="white"):
    d.text((60, 34), g, font=f(FP, 36), fill=col); d.rounded_rectangle((600, 46, 660, 74), 8, outline=col, width=4); d.rectangle((606, 52, 632, 68), fill=col); d.rounded_rectangle((270, 26, 460, 78), 26, fill="black")
def wrap(d, t, ft, w):
    out = []; cur = ""
    for x in t.split():
        if d.textlength((cur+" "+x).strip(), font=ft) > w: out.append(cur); cur = x
        else: cur = (cur+" "+x).strip()
    return out+[cur]
def czat(nazwa, godz, msgs, pisze=False):
    im = Image.new("RGB", (W, Hh), "#0d1014"); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 250), fill="#1b2027"); stat(d, godz)
    d.ellipse((50, 115, 160, 225), fill="#3d6fb5"); d.text((105, 170), "T", font=f(FP, 62), fill="white", anchor="mm"); d.text((190, 165), "Tata", font=f(FP, 60), fill="white", anchor="lm")
    ft = f(FP, 66); y = 300
    for t, moj in msgs:
        L = wrap(d, t, ft, 500); w = max(d.textlength(l, font=ft) for l in L)+76; h = len(L)*82+48; x = W-40-w if moj else 40
        d.rounded_rectangle((x, y, x+w, y+h), 44, fill="#2f6fed" if moj else "#343b45")
        for i, l in enumerate(L): d.text((x+38, y+20+i*82), l, font=ft, fill="white")
        y += h+26
    if pisze:
        d.rounded_rectangle((40, y, 230, y+96), 44, fill="#343b45")
        for i in range(3): d.ellipse((82+i*42, y+36, 106+i*42, y+60), fill="#c8ced8")
    d.rounded_rectangle((40, 1430, 690, 1520), 44, outline="#48505c", width=4); im.save(O/(nazwa+".png"))
S1 = ("NIE OTWIERAJ. To nie ja.", 0); K = ("Kto to jest???", 1); S2 = ("Zgaś światło. Niech myśli, że cię nie ma.", 0); S3 = ("ODWRÓĆ SIĘ.", 0)
czat("sms1", "23:52", [S1]); czat("sms1p", "23:53", [S1, K], True); czat("sms2", "23:53", [S1, K, S2]); czat("sms3", "23:59", [K, S2, S3])
im = Image.new("RGB", (W, Hh), "#dfe8ff"); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 230), fill="#3d6fb5"); d.text((365, 130), "Synek", font=f(FP, 130), fill="white", anchor="mm")
for i, l in enumerate(("ODWRÓĆ", "SIĘ")): d.rounded_rectangle((30, 420+i*300, 700, 690+i*300), 50, fill="#2f6fed"); d.text((365, 550+i*300), l, font=f(FP, 150), fill="white", anchor="mm")
im.save(O/"jego.png")
def tel(nazwa, godz, akt):
    im = Image.new("RGB", (W, Hh), "#2a1840"); d = ImageDraw.Draw(im)
    for y in range(Hh): d.line((0, y, W, y), fill=(int(70-40*y/Hh), int(30-10*y/Hh), int(85-30*y/Hh)))
    stat(d, godz); d.ellipse((235, 230, 495, 490), fill="#e0708f"); d.text((365, 360), "M", font=f(FP, 150), fill="white", anchor="mm")
    d.text((365, 590), "Mama", font=f(FP, 110), fill="white", anchor="mm"); d.text((365, 700), akt, font=f(FP, 48), fill="#d9c9ea", anchor="mm")
    if akt.startswith("dz"):
        for x, c in ((185, "#e5373a"), (545, "#35c759")): d.ellipse((x-85, 1180, x+85, 1350), fill=c); d.rounded_rectangle((x-45, 1250, x+45, 1282), 14, fill="white")
    else: d.ellipse((280, 1180, 450, 1350), fill="#e5373a"); d.rounded_rectangle((320, 1250, 410, 1282), 14, fill="white")
    im.save(O/(nazwa+".png"))
tel("mama", "23:57", "dzwoni…"); tel("mama2", "23:57", "0:07")
im = Image.new("RGB", (W, Hh), "#101a30"); d = ImageDraw.Draw(im); stat(d, ""); d.text((365, 330), "23:52", font=f(FP, 200), fill="white", anchor="mm"); d.text((365, 470), "czwartek, 31 grudnia", font=f(FP, 44), fill="#b9c4de", anchor="mm"); im.save(O/"blokada.png")
