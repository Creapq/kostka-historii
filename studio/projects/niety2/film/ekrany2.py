"""Ekrany telefonu do części 2 (PIL); wideo(klatka) nakłada interfejs rozmowy na obraz z sali."""
import sys
from pathlib import Path
TU = Path(__file__).resolve().parent; sys.path.insert(0, str(TU.parent.parent/"niety/film"))
import ekrany as E
from PIL import Image, ImageDraw
E.O = TU/"ekrany"; W, H = E.W, E.Hh; F = lambda s: E.f(E.FP, s)
S4 = ("PRAWDZIWY TATA MRUGA.", 0)
E.czat("sms3b", "23:59", [E.S2, E.S3], True); E.czat("sms4", "23:59", [E.S2, E.S3, S4])
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
for y in range(H): d.line((0, y, W, y), fill=(int(70-40*y/H), int(30-10*y/H), int(85-30*y/H)))
E.stat(d, "23:59"); d.ellipse((215, 230, 515, 530), fill="#e0708f"); d.text((365, 380), "M", font=F(170), fill="white", anchor="mm"); d.text((365, 640), "Mama", font=F(120), fill="white", anchor="mm"); d.text((365, 760), "wideo…", font=F(64), fill="#d9c9ea", anchor="mm")
for x, c in ((185, "#e5373a"), (545, "#35c759")): d.ellipse((x-95, 1170, x+95, 1360), fill=c); d.rounded_rectangle((x-46, 1234, x+(46 if x < 300 else 20), 1296), 14, fill="white")
d.polygon([(570, 1265), (598, 1240), (598, 1290)], fill="white"); im.save(E.O/"wideo_dzwoni.png")
def wideo(src, dst):
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im); E.stat(d, "23:59"); d.text((365, 130), "Mama", font=F(64), fill="white", anchor="mm", stroke_width=3, stroke_fill="#222")
    d.ellipse((290, 1370, 440, 1520), fill="#e5373a"); d.rounded_rectangle((325, 1430, 405, 1460), 12, fill="white"); im.save(dst, quality=88)
