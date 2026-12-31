"""Kartki do windy (PIL): regulamin, taśma."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import random
H = Path(__file__).resolve().parent; O = H/"ekrany"; O.mkdir(exist_ok=True)
F = str(H/"../../../kreska/fonty/Poppins-ExtraBold.ttf"); f = lambda s: ImageFont.truetype(F, s)
W, Hh = 1000, 1414
im = Image.new("RGB", (W, Hh), "#efe9d6"); d = ImageDraw.Draw(im); T = "#17171a"; R = "#b3161b"
d.rectangle((34, 34, W-34, Hh-34), outline=T, width=7)
d.text((W/2, 130), "REGULAMIN", font=f(128), fill=T, anchor="mm"); d.text((W/2, 238), "WINDY", font=f(96), fill=T, anchor="mm")
d.text((W/2, 316), "obowiązuje od 1 stycznia", font=f(42), fill="#55534c", anchor="mm"); d.line((90, 362, W-90, 362), fill=T, width=6)
def punkt(y, n, a, b):
    d.text((84, y), f"{n}.", font=f(104), fill=R, anchor="lm")
    for i, l in enumerate(a): d.text((200, y-14+i*70), l, font=f(56), fill=T, anchor="lm")
    d.text((200, y+4+len(a)*70), b, font=f(76), fill=R, anchor="lm")
punkt(450, 1, ["Usłyszysz „dzień", "dobry”?"], "NIE ODPOWIADAJ")
punkt(770, 2, ["Pojedzie w górę?"], "NIE WYSIADAJ")
punkt(1040, 3, ["Nie patrz w LUSTRO.", "Kto go zobaczy,"], "TEN Z NIM JEDZIE")
d.text((W/2, 1330), "Administracja", font=f(38), fill="#55534c", anchor="mm")
rnd = random.Random(2)
for _ in range(260):
    x, y, r = rnd.random()*W, rnd.random()*Hh, rnd.random()*2.4; d.ellipse((x-r, y-r, x+r, y+r), fill="#cfc6ab")
im.save(O/"regulamin.png")
t = Image.new("RGB", (900, 330), "#3b3c40"); d = ImageDraw.Draw(t)
for i in range(330): d.line((0, i, 900, i), fill=tuple(int(56+10*((i//110)%2)+rnd.random()*5) for _ in range(3)))
for y in (110, 220): d.line((0, y, 900, y), fill="#232427", width=5)
t.save(O/"tasma.png")
