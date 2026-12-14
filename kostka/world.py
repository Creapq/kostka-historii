"""Rysowanie klockowego (izometrycznego) świata: sceneria, rekwizyty, postacie."""
import math
import random
from PIL import Image, ImageDraw

W, H = 1080, 1920
TILE = 62          # połowa szerokości kostki w px (izometria)
GRID = 9           # plansza GRID x GRID


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


SETTINGS = {
    "laka":    dict(sky=("#7ec8ff", "#d8f1ff"), top="#6cc644", side="#8b5a2b", cloud=True),
    "wioska":  dict(sky=("#86c5ff", "#e6f4ff"), top="#7bc950", side="#8b5a2b", cloud=True),
    "zamek":   dict(sky=("#9bb7e0", "#e9eef7"), top="#9aa3ad", side="#6b7280", cloud=True),
    "noc":     dict(sky=("#0b1533", "#2a3b6b"), top="#2f6b3a", side="#4a3220", cloud=False, stars=True),
    "pustynia": dict(sky=("#ffb46b", "#ffe7b8"), top="#f2d27a", side="#c9a24d", cloud=False),
    "zima":    dict(sky=("#b9d7ef", "#f3f8fc"), top="#f4f8fb", side="#9fb3c4", cloud=True, snow=True),
    "jaskinia": dict(sky=("#1a1410", "#3a2c22"), top="#5b5148", side="#3b342e", cloud=False),
    "plaza":   dict(sky=("#5ec4ff", "#d4f3ff"), top="#f5deA0", side="#d9b870", cloud=True, water=True),
}

# Rekwizyty jako listy wokseli (dx, dy, dz, kolor)
def _tree(c1="#3f9b3a", trunk="#7a4a21"):
    v = [(0, 0, z, trunk) for z in range(2)]
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            v.append((dx, dy, 2, c1))
    v.append((0, 0, 3, c1))
    return v


def _house():
    v = []
    for dx in range(2):
        for dy in range(2):
            for z in range(2):
                v.append((dx, dy, z, "#e8d3a9"))
    for dx in range(2):
        for dy in range(2):
            v.append((dx, dy, 2, "#c0392b"))
    v.append((0, 0, 3, "#c0392b"))
    return v


def _tower():
    v = [(0, 0, z, "#9ca3af") for z in range(4)]
    v += [(1, 0, z, "#9ca3af") for z in range(4)]
    v += [(0, 1, z, "#9ca3af") for z in range(4)]
    v += [(1, 1, z, "#9ca3af") for z in range(4)]
    v += [(0, 0, 4, "#6b7280"), (1, 1, 4, "#6b7280")]
    return v


PROPS = {
    "drzewo": _tree(),
    "choinka": [(0, 0, 0, "#7a4a21"), (-1, 0, 1, "#2e7d32"), (1, 0, 1, "#2e7d32"), (0, -1, 1, "#2e7d32"),
                (0, 1, 1, "#2e7d32"), (0, 0, 1, "#2e7d32"), (0, 0, 2, "#2e7d32"), (0, 0, 3, "#ffd400")],
    "dom": _house(),
    "wieza": _tower(),
    "skrzynia": [(0, 0, 0, "#b7791f")],
    "kamien": [(0, 0, 0, "#8d8d8d"), (1, 0, 0, "#7a7a7a")],
    "kaktus": [(0, 0, z, "#2f9e44") for z in range(3)] + [(1, 0, 1, "#2f9e44")],
    "balwan": [(0, 0, 0, "#ffffff"), (0, 0, 1, "#ffffff"), (0, 0, 2, "#f97316")],
    "ognisko": [(0, 0, 0, "#7a4a21"), (0, 0, 1, "#ff7a00")],
    "krysztal": [(0, 0, 0, "#7dd3fc"), (0, 0, 1, "#38bdf8")],
}

PROP_SPOTS = [(0, 0), (GRID - 2, 0), (0, GRID - 3), (3, 0), (GRID - 2, 3), (5, 0), (0, 5)]


class Projector:
    def __init__(self, ox=W // 2, oy=800, s=TILE):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, x, y, z):
        s = self.s
        return (self.ox + (x - y) * s, self.oy + (x + y) * s * 0.5 - z * s * 1.05)


def draw_cube(d, pr, x, y, z, color, size=1.0, outline=True):
    c = hex2rgb(color) if isinstance(color, str) else color
    s = size
    P = lambda a, b, cz: pr.p(x + a, y + b, z + cz)
    top = [P(0, 0, s), P(s, 0, s), P(s, s, s), P(0, s, s)]
    left = [P(0, s, 0), P(s, s, 0), P(s, s, s), P(0, s, s)]
    right = [P(s, 0, 0), P(s, s, 0), P(s, s, s), P(s, 0, s)]
    ol = shade(c, 0.45) if outline else None
    d.polygon(left, fill=shade(c, 0.72), outline=ol)
    d.polygon(right, fill=shade(c, 0.86), outline=ol)
    d.polygon(top, fill=c, outline=ol)


def sky(img, top, bottom):
    t, b = hex2rgb(top), hex2rgb(bottom)
    d = ImageDraw.Draw(img)
    band = 24  # blokowy gradient (pasy)
    for y in range(0, H, band):
        f = y / H
        col = tuple(int(t[i] + (b[i] - t[i]) * f) for i in range(3))
        d.rectangle([0, y, W, y + band], fill=col)


def render_background(setting, props, seed=0):
    st = SETTINGS.get(setting, SETTINGS["laka"])
    img = Image.new("RGB", (W, H))
    sky(img, *st["sky"])
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    if st.get("stars"):
        for _ in range(70):
            x, y = rnd.randrange(W), rnd.randrange(0, 700)
            r = rnd.choice((4, 6, 8))
            d.rectangle([x, y, x + r, y + r], fill=(255, 255, 220))
        d.rectangle([780, 140, 900, 260], fill=(245, 245, 210))
    elif setting not in ("jaskinia",):
        d.rectangle([800, 150, 940, 290], fill=(255, 214, 64))
    pr = Projector()
    top = st["top"]
    for gx in range(GRID):
        for gy in range(GRID):
            col = top
            if st.get("water") and gx + gy > GRID + 3:
                col = "#3ba3e8"
            draw_cube(d, pr, gx, gy, -1, col)
            # boki planszy tylko na krawędziach
            if gx == GRID - 1 or gy == GRID - 1:
                draw_cube(d, pr, gx, gy, -2, st["side"])
                draw_cube(d, pr, gx, gy, -3, shade(hex2rgb(st["side"]), 0.85))
    # rekwizyty z tyłu planszy
    items = []
    for i, name in enumerate(props[:len(PROP_SPOTS)]):
        if name not in PROPS:
            continue
        bx, by = PROP_SPOTS[i]
        for dx, dy, dz, c in PROPS[name]:
            items.append((bx + dx + 1, by + dy + 1, dz, c))
    items.sort(key=lambda v: (v[0] + v[1], v[2]))
    for x, y, z, c in items:
        if 0 <= x < GRID and 0 <= y < GRID:
            draw_cube(d, pr, x, y, z, c)
    return img, pr


def draw_character(d, pr, x, y, ch, t, talking=False, walking=False, k=1.7):
    """Klockowa postać: nogi, tułów, ręce, głowa. x,y w kratkach planszy, k = skala."""
    body = ch.get("color", "#3b82f6")
    skin = ch.get("skin", "#f1c27d")
    legs = ch.get("legs", "#1f2937")
    hat = ch.get("hat")
    bob = abs(math.sin(t * 9)) * 0.08 if talking else 0.0
    step = math.sin(t * 10) * 0.15 if walking else 0.0

    def cube(dx, dy, dz, col, s):
        draw_cube(d, pr, x + dx * k, y + dy * k, dz * k, col, s * k)

    cube(0, 0.25, max(0, step), legs, 0.5)
    cube(0, -0.25, max(0, -step), legs, 0.5)
    cube(0, -0.25, 0.5, body, 0.5)
    cube(0, 0.25, 0.5, body, 0.5)
    arm = math.sin(t * 6) * 0.08 if talking else 0
    cube(0.05, -0.62, 0.55 + arm, skin, 0.38)
    cube(0.05, 0.74, 0.55 - arm, skin, 0.38)
    hz = 1.0 + bob
    cube(-0.1, -0.1, hz, skin, 0.7)
    fx = x + (-0.1 + 0.7) * k
    for oy in (0.15, 0.42):
        px, py = pr.p(fx, y + oy * k, (hz + 0.45) * k)
        d.rectangle([px - 7, py - 10, px + 7, py + 7], fill=(25, 25, 35))
    if talking:
        mx, my = pr.p(fx, y + 0.3 * k, (hz + 0.17) * k)
        o = 5 + int(abs(math.sin(t * 14)) * 10)
        d.rectangle([mx - 12, my - o // 2, mx + 12, my + o // 2], fill=(120, 30, 30))
    if hat:
        cube(-0.15, -0.15, hz + 0.7, hat, 0.8)
        cube(0.0, 0.0, hz + 0.95, hat, 0.5)
    return pr.p(x + 0.25 * k, y + 0.25 * k, (hz + (1.6 if hat else 1.0)) * k)
