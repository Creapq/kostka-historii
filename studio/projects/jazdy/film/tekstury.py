"""Rysuje płaskie tekstury: plakat, karta (żartobliwy wzór, nie kopia dokumentu), ekran, słownik, mapa."""
from PIL import Image, ImageDraw, ImageFont
import math, random
from pathlib import Path
H = Path(__file__).resolve().parent; T = H/"tex"; T.mkdir(exist_ok=True); FP = str(H/"../../../kreska/fonty/Poppins-ExtraBold.ttf"); ft = lambda s: ImageFont.truetype(FP, s)
def karta():
    im = Image.new("RGB", (1280, 820), "#f3b6c4"); d = ImageDraw.Draw(im)
    for i in range(-20, 60): d.line([(i*40+30*math.sin(y/60), y) for y in range(0, 830, 20)], fill="#f0a8b9", width=4)
    d.rectangle((0, 0, 1280, 170), fill="#e88ba2"); d.rectangle((36, 26, 190, 146), fill="#2442a8"); [d.ellipse((113+44*math.cos(a)-6, 86+44*math.sin(a)-6, 113+44*math.cos(a)+6, 86+44*math.sin(a)+6), fill="#ffd21f") for a in [i/12*math.tau for i in range(12)]]; d.text((113, 86), "PL", font=ft(38), fill="white", anchor="mm"); d.text((740, 88), "PRAWO JAZDY", font=ft(122), fill="#3a1020", anchor="mm")
    d.rounded_rectangle((50, 560, 250, 790), 14, fill="#d9d2d6"); d.ellipse((110, 600, 190, 690), fill="#8d8490"); d.pieslice((75, 695, 225, 860), 180, 360, fill="#8d8490"); d.rectangle((50, 786, 250, 800), fill="#f3b6c4")
    for i, (a, b) in enumerate((("1.", "KOWALSKI"), ("2.", "ADAM"), ("3.", "WZÓR"))): d.text((300, 590+i*70), a, font=ft(40), fill="#7a3a4c", anchor="lm"); d.text((360, 590+i*70), b, font=ft(52), fill="#2a0f18", anchor="lm")
    im.save(T/"karta.png")
def plakat():
    im = Image.new("RGB", (900, 1200), "#e5d5ae"); d = ImageDraw.Draw(im); r = random.Random(1)
    for _ in range(1500): x, y = r.randrange(900), r.randrange(1200); d.point((x, y), fill="#cdb98a")
    d.rectangle((30, 30, 870, 1170), outline="#3b2a18", width=10); d.text((450, 130), "POSZUKIWANY", font=ft(104), fill="#9c1c1c", anchor="mm"); d.rectangle((150, 220, 750, 900), fill="#bfae86"); d.ellipse((300, 400, 600, 760), fill="#17130f"); d.rectangle((270, 400, 630, 455), fill="#17130f"); d.rounded_rectangle((320, 270, 580, 440), 50, fill="#17130f"); d.pieslice((180, 720, 720, 1120), 180, 360, fill="#17130f"); d.rectangle((150, 900, 750, 930), fill="#e5d5ae"); d.text((450, 590), "?", font=ft(240), fill="#e5d5ae", anchor="mm"); d.text((450, 990), "ponad 50 mandatów", font=ft(58), fill="#3b2a18", anchor="mm"); d.text((450, 1080), "IRLANDIA 2007", font=ft(66), fill="#3b2a18", anchor="mm"); im.save(T/"plakat.png")
def ekran():
    M = ["Dublin", "Cork", "Galway", "Limerick", "Kilkenny", "Sligo", "Waterford", "Tralee", "Ennis", "Athlone"]; r = random.Random(2)
    for n in range(8):
        im = Image.new("RGB", (1000, 760), "#04140a"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1000, 86), fill="#0f5a2a"); d.text((30, 43), "KIEROWCA:", font=ft(46), fill="#c8ffd8", anchor="lm"); d.rectangle((330, 18, 760, 68), fill="#c8ffd8")
        for i in range(9): k = n*3+i; d.text((30, 130+i*70), f"#{k+1:02d}", font=ft(42), fill="#37e06e", anchor="lm"); d.text((140, 130+i*70), M[(k*7) % 10], font=ft(42), fill="#9dffbd", anchor="lm"); d.text((970, 130+i*70), ("PRĘDKOŚĆ", "PARKOWANIE")[(k*5 % 3) == 1], font=ft(42), fill="#ffd060" if (k*5 % 3) == 1 else "#ff7a6a", anchor="rm")
        im.save(T/f"ekran{n}.png")
def slownik():
    im = Image.new("RGB", (1400, 1000), "#efe6cf"); d = ImageDraw.Draw(im); r = random.Random(5); d.rectangle((690, 0, 710, 1000), fill="#cbbf9f")
    for x0 in (60, 760):
        for i in range(17):
            if x0 == 760 and 6 <= i <= 10: continue
            d.rectangle((x0, 70+i*53, x0+r.randrange(330, 560), 70+i*53+16), fill="#a69b82")
    d.rounded_rectangle((740, 375, 1370, 640), 20, fill="#ffe45c"); d.text((1055, 455), "prawo jazdy", font=ft(88), fill="#1c1408", anchor="mm"); d.text((1055, 565), "= driving licence", font=ft(64), fill="#b01c1c", anchor="mm"); im.save(T/"slownik.png")
    im = Image.new("RGB", (900, 1200), "#8a1f2b"); d = ImageDraw.Draw(im); d.rectangle((50, 50, 850, 1150), outline="#e2b54a", width=12); d.text((450, 420), "SŁOWNIK", font=ft(150), fill="#e2b54a", anchor="mm"); d.text((450, 600), "POLSKO-", font=ft(90), fill="#e2b54a", anchor="mm"); d.text((450, 710), "ANGIELSKI", font=ft(90), fill="#e2b54a", anchor="mm"); im.save(T/"okladka.png")
def mapa():
    im = Image.new("RGB", (1000, 1200), "#b98d5a"); d = ImageDraw.Draw(im); r = random.Random(3)
    for _ in range(6000): x, y = r.randrange(1000), r.randrange(1200); d.point((x, y), fill=r.choice(("#a87c4a", "#c99f6c")))
    d.rectangle((90, 90, 910, 1110), fill="#a9d3e8"); P = [(560, 190), (640, 170), (700, 260), (760, 330), (700, 400), (720, 520), (740, 650), (720, 790), (690, 900), (560, 930), (450, 980), (330, 1030), (230, 1040), (270, 970), (200, 950), (280, 880), (230, 830), (320, 760), (290, 690), (350, 640), (230, 610), (200, 540), (260, 480), (330, 470), (420, 420), (400, 360), (440, 290), (500, 250)]; d.polygon(P, fill="#5fae5a", outline="#2f6a35"); d.line(P+[P[0]], fill="#2f6a35", width=8); im.save(T/"mapa.png")
for f in (karta, plakat, ekran, slownik, mapa): f()
