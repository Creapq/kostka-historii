"""Tekstury twarzy (własny projekt KostkaHistorii): oczy+brwi wg miny i usta wg stanu."""
from pathlib import Path
from PIL import Image, ImageDraw

S = 512
INK = (28, 24, 30, 255)
MOODS = ("normal", "radosc", "smutek", "szok", "strach", "zlosc", "mrug")
MOUTHS = ("normal", "radosc", "smutek", "szok", "strach", "zlosc", "otwarte1", "otwarte2")


def _eyes(d, mood):
    # duże owalne oczy z odblaskiem; pozycje w px tekstury
    for cx in (176, 336):
        if mood == "mrug":
            d.rounded_rectangle([cx - 38, 236, cx + 38, 250], 7, fill=INK)
            continue
        if mood in ("szok", "strach"):
            d.ellipse([cx - 46, 168, cx + 46, 290], fill=(255, 255, 255, 255), outline=INK, width=8)
            d.ellipse([cx - 20, 210, cx + 20, 260], fill=INK)
            d.ellipse([cx - 8, 214, cx + 4, 228], fill=(255, 255, 255, 255))
        else:
            h = 46 if mood != "radosc" else 40
            d.ellipse([cx - 30, 240 - h, cx + 30, 240 + h], fill=INK)
            d.ellipse([cx - 14, 240 - h + 12, cx + 2, 240 - h + 30], fill=(255, 255, 255, 255))
            if mood == "radosc":  # „uśmiechnięte” policzki
                d.ellipse([cx - 52, 300, cx - 4, 322], fill=(255, 140, 140, 140))
    # brwi
    if mood == "zlosc":
        d.line([(120, 150), (215, 182)], fill=INK, width=18)
        d.line([(392, 150), (297, 182)], fill=INK, width=18)
    elif mood in ("smutek", "strach"):
        d.line([(125, 178), (215, 148)], fill=INK, width=16)
        d.line([(387, 178), (297, 148)], fill=INK, width=16)
    elif mood == "szok":
        d.arc([125, 100, 225, 160], 200, 340, fill=INK, width=16)
        d.arc([287, 100, 387, 160], 200, 340, fill=INK, width=16)
    else:
        d.line([(135, 160), (215, 155)], fill=INK, width=14)
        d.line([(297, 155), (377, 160)], fill=INK, width=14)


def _mouth(d, m):
    red = (150, 40, 50, 255)
    if m == "radosc":
        d.chord([176, 300, 336, 430], 0, 180, fill=INK)
        d.chord([206, 360, 306, 428], 0, 180, fill=(225, 90, 100, 255))
    elif m == "smutek":
        d.arc([196, 360, 316, 440], 200, 340, fill=INK, width=14)
    elif m == "szok":
        d.ellipse([226, 340, 286, 420], fill=INK)
    elif m == "strach":
        pts = [(196, 390), (226, 372), (256, 392), (286, 372), (316, 390)]
        d.line(pts, fill=INK, width=12, joint="curve")
    elif m == "zlosc":
        d.rounded_rectangle([206, 372, 306, 388], 6, fill=INK)
    elif m == "otwarte1":
        d.ellipse([216, 350, 296, 400], fill=INK)
        d.ellipse([236, 378, 276, 398], fill=red)
    elif m == "otwarte2":
        d.ellipse([206, 340, 306, 425], fill=INK)
        d.ellipse([226, 385, 286, 422], fill=red)
    else:
        d.arc([206, 330, 306, 395], 20, 160, fill=INK, width=12)


def build(out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    for m in MOODS:
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        _eyes(ImageDraw.Draw(im), m)
        im.save(out / f"eyes_{m}.png")
    for m in MOUTHS:
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        _mouth(ImageDraw.Draw(im), m)
        im.save(out / f"mouth_{m}.png")
    return out


if __name__ == "__main__":
    import sys
    build(sys.argv[1])
