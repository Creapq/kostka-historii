"""Ekrany telefonu do części 3 (PIL)."""
import sys
from pathlib import Path
TU = Path(__file__).resolve().parent; sys.path.insert(0, str(TU.parent.parent/"niety/film"))
import ekrany as E
from PIL import Image, ImageDraw
E.O = TU/"ekrany"; E.O.mkdir(exist_ok=True); W, H = E.W, E.Hh; F = lambda s: E.f(E.FP, s)
S3, S4, S5 = E.S3, ("PRAWDZIWY TATA MRUGA.", 0), ("SPÓJRZ W LUSTRO.", 0)
E.czat("sms4b", "00:07", [S3, S4], True); E.czat("sms5", "00:07", [S3, S4, S5])
im = Image.new("RGB", (W, H), "#dfe8ff"); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 230), fill="#3d6fb5"); d.text((365, 130), "Synek", font=F(130), fill="white", anchor="mm")
d.rounded_rectangle((30, 420, 700, 690), 50, fill="#2f6fed"); d.text((365, 550), "LUSTRO", font=F(140), fill="white", anchor="mm"); im.save(E.O/"jego3.png")
