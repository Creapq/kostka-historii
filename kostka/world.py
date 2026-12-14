"""Klockowy świat 2.5D: sceneria (dwór i wnętrza), rekwizyty, postacie z minami, kamera."""
import math
import random
from PIL import Image, ImageDraw

W, H = 1080, 1920
TILE = 62
GRID = 9


def hex2rgb(h):
    if isinstance(h, tuple):
        return h
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in hex2rgb(c))


# ---------------- sceneria ----------------
SETTINGS = {
    # na dworze
    "laka":     dict(sky=("#7ec8ff", "#d8f1ff"), top="#6cc644", side="#8b5a2b", sun=True),
    "wioska":   dict(sky=("#86c5ff", "#e6f4ff"), top="#7bc950", side="#8b5a2b", sun=True, path=True),
    "zamek":    dict(sky=("#9bb7e0", "#e9eef7"), top="#9aa3ad", side="#6b7280", sun=True),
    "noc":      dict(sky=("#0b1533", "#2a3b6b"), top="#2f6b3a", side="#4a3220", stars=True, dark=0.55),
    "pustynia": dict(sky=("#ffb46b", "#ffe7b8"), top="#f2d27a", side="#c9a24d", sun=True),
    "zima":     dict(sky=("#b9d7ef", "#f3f8fc"), top="#f4f8fb", side="#9fb3c4", snow=True),
    "jaskinia": dict(sky=("#1a1410", "#3a2c22"), top="#5b5148", side="#3b342e", dark=0.7),
    "plaza":    dict(sky=("#5ec4ff", "#d4f3ff"), top="#f5dea0", side="#d9b870", sun=True, water=True),
    "ulica":    dict(sky=("#9cc9f0", "#eef6fd"), top="#8a8f96", side="#5f646b", sun=True, road=True),
    # wnętrza (ściany z tyłu)
    "pokoj":    dict(sky=("#2b2135", "#46385a"), top="#c8935a", side="#8a5f35", walls="#a7c7e7", planks=True, window=True),
    "klasa":    dict(sky=("#2b2b2b", "#454545"), top="#b98b5e", side="#7d5a3a", walls="#e8e2c8", planks=True, window=True, board=True),
    "kuchnia":  dict(sky=("#2a2a2a", "#3e3e3e"), top="#e5e5e5", side="#9a9a9a", walls="#f3d9a4", checker=True, window=True),
    "korytarz": dict(sky=("#1e1e28", "#383848"), top="#9c8f80", side="#6c6157", walls="#cfd6dc", planks=False),
}


def _tree(c1="#3f9b3a", trunk="#7a4a21"):
    v = [(0, 0, z, trunk) for z in range(2)]
    v += [(dx, dy, 2, c1) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    v.append((0, 0, 3, c1))
    return v


def _box(w, d, h, col, top=None):
    v = []
    for dx in range(w):
        for dy in range(d):
            for z in range(h):
                v.append((dx, dy, z, top if (top and z == h - 1) else col))
    return v


PROPS = {
    "drzewo": _tree(),
    "choinka": [(0, 0, 0, "#7a4a21"), (-1, 0, 1, "#2e7d32"), (1, 0, 1, "#2e7d32"), (0, -1, 1, "#2e7d32"),
                (0, 1, 1, "#2e7d32"), (0, 0, 1, "#2e7d32"), (0, 0, 2, "#2e7d32"), (0, 0, 3, "#ffd400")],
    "dom": _box(2, 2, 2, "#e8d3a9") + [(dx, dy, 2, "#c0392b") for dx in range(2) for dy in range(2)] + [(0, 0, 3, "#c0392b")],
    "wieza": _box(2, 2, 4, "#9ca3af") + [(0, 0, 4, "#6b7280"), (1, 1, 4, "#6b7280")],
    "skrzynia": [(0, 0, 0, "#b7791f")],
    "kamien": [(0, 0, 0, "#8d8d8d"), (1, 0, 0, "#7a7a7a")],
    "kaktus": [(0, 0, z, "#2f9e44") for z in range(3)] + [(1, 0, 1, "#2f9e44")],
    "balwan": [(0, 0, 0, "#ffffff"), (0, 0, 1, "#ffffff"), (0, 0, 2, "#f97316")],
    "ognisko": [(0, 0, 0, "#7a4a21"), (0, 0, 1, "#ff7a00")],
    "krysztal": [(0, 0, 0, "#7dd3fc"), (0, 0, 1, "#38bdf8")],
    "latarnia": [(0, 0, z, "#3a3a3a") for z in range(3)] + [(0, 0, 3, "#ffe680")],
    "samochod": _box(2, 1, 1, "#2563eb") + [(0, 0, 1, "#93c5fd")],
    # wnętrza
    "lozko": _box(2, 1, 1, "#7c4a2d", top="#f2f2f2"),
    "szafa": _box(1, 1, 3, "#8b5a2b"),
    "stol": [(0, 0, 0, "#6b4226"), (1, 0, 0, "#8b5a2b")],
    "krzeslo": [(0, 0, 0, "#a0522d")],
    "lodowka": _box(1, 1, 3, "#f8fafc"),
    "lampa": [(0, 0, 0, "#444444"), (0, 0, 1, "#ffe9a8")],
    "lawka": [(0, 0, 0, "#c08a55"), (1, 0, 0, "#c08a55")],
    "skrzynka": [(0, 0, 0, "#c0392b")],
    "telewizor": [(0, 0, 0, "#333333"), (0, 0, 1, "#111111")],
}

OUT_SPOTS = [(1, 1), (7, 1), (1, 7), (4, 1), (7, 4), (6, 0), (0, 5)]
IN_SPOTS = [(0, 0), (3, 0), (0, 3), (6, 0), (0, 6), (2, 2), (5, 2)]


class Camera:
    """Kamera izometryczna: cel (x,y,z) w świecie trafia w (cx, cy) ekranu, zoom = skala."""
    def __init__(self, target=(4.5, 4.5, 0.4), zoom=1.0, cx=W / 2, cy=960):
        self.tx, self.ty, self.tz = target
        self.s = TILE * zoom
        self.cx, self.cy = cx, cy

    def p(self, x, y, z):
        s = self.s
        dx, dy, dz = x - self.tx, y - self.ty, z - self.tz
        return (self.cx + (dx - dy) * s, self.cy + (dx + dy) * s * 0.5 - dz * s * 1.05)


class Cube:
    __slots__ = ("x", "y", "z", "s", "h", "c", "key", "face", "owner")

    def __init__(self, x, y, z, c, s=1.0, face=None, h=None, owner=None):
        self.x, self.y, self.z, self.s, self.c = x, y, z, s, hex2rgb(c)
        self.h = s if h is None else h
        self.owner = owner
        self.face = face  # funkcja rysująca twarz po narysowaniu kostki
        self.key = (x + y + s, z)


def draw_cube(d, cam, cb, light=1.0):
    x, y, z, s, c, hh = cb.x, cb.y, cb.z, cb.s, cb.c, cb.h
    P = cam.p
    top = [P(x, y, z + hh), P(x + s, y, z + hh), P(x + s, y + s, z + hh), P(x, y + s, z + hh)]
    xs = [pt[0] for pt in top]
    if max(xs) < -50 or min(xs) > W + 50:
        return
    yb = P(x + s, y + s, z)[1]
    if yb < -50 or top[0][1] > H + 50:
        return
    left = [P(x, y + s, z), P(x + s, y + s, z), P(x + s, y + s, z + hh), P(x, y + s, z + hh)]
    right = [P(x + s, y, z), P(x + s, y + s, z), P(x + s, y + s, z + hh), P(x + s, y, z + hh)]
    ol = shade(c, 0.5 * light)
    d.polygon(left, fill=shade(c, 0.70 * light), outline=ol)
    d.polygon(right, fill=shade(c, 0.86 * light), outline=ol)
    d.polygon(top, fill=shade(c, light), outline=ol)
    if cb.face:
        cb.face(d, cam, light)


def static_cubes(setting, props):
    st = SETTINGS.get(setting, SETTINGS["laka"])
    cubes = []
    indoor = "walls" in st
    for gx in range(GRID):
        for gy in range(GRID):
            col = st["top"]
            if st.get("planks"):
                col = shade(st["top"], 1.0 if (gx // 1 + (gy // 3)) % 2 else 0.9)
            if st.get("checker"):
                col = "#f5f5f5" if (gx + gy) % 2 else "#2f3640"
            if st.get("water") and gx + gy > GRID + 3:
                col = "#3ba3e8"
            if st.get("path") and gx in (4,):
                col = "#c9a56b"
            if st.get("road") and gy in (4, 5):
                col = "#3d3f43" if not (gy == 4 and gx % 2) else "#f5f5f5"
            cubes.append(Cube(gx, gy, -1, col))
            if gx == GRID - 1 or gy == GRID - 1:
                cubes.append(Cube(gx, gy, -2, st["side"]))
    if indoor:
        wc = st["walls"]
        for i in range(GRID):
            for z in range(4):
                c1 = c2 = wc
                if st.get("window") and z in (1, 2) and i in (5, 6):
                    c1 = "#bfe6ff"
                if st.get("board") and z in (1, 2) and i in (2, 3, 4):
                    c2 = "#1f4d3a"
                cubes.append(Cube(i, -1, z, c1))      # ściana tylna (wzdłuż x)
                cubes.append(Cube(-1, i, z, c2))      # ściana lewa (wzdłuż y)
        cubes.append(Cube(-1, -1, 0, wc))
    spots = IN_SPOTS if indoor else OUT_SPOTS
    for i, name in enumerate(props[:len(spots)]):
        if name not in PROPS:
            continue
        bx, by = spots[i]
        for dx, dy, dz, c in PROPS[name]:
            x, y = bx + dx, by + dy
            if 0 <= x < GRID and 0 <= y < GRID:
                cubes.append(Cube(x, y, dz, c))
    return cubes


def sky_image(setting, seed=0):
    st = SETTINGS.get(setting, SETTINGS["laka"])
    t, b = hex2rgb(st["sky"][0]), hex2rgb(st["sky"][1])
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    band = 24
    for y in range(0, H, band):
        f = y / H
        d.rectangle([0, y, W, y + band], fill=tuple(int(t[i] + (b[i] - t[i]) * f) for i in range(3)))
    rnd = random.Random(seed)
    if st.get("stars"):
        for _ in range(80):
            x, y = rnd.randrange(W), rnd.randrange(0, 900)
            r = rnd.choice((4, 6, 8))
            d.rectangle([x, y, x + r, y + r], fill=(255, 255, 220))
        d.rectangle([780, 160, 900, 280], fill=(245, 245, 210))
    elif st.get("sun"):
        d.rectangle([800, 170, 940, 310], fill=(255, 214, 64))
    return img


# ---------------- postacie ----------------
MOODS = ("normal", "radosc", "smutek", "szok", "strach", "zlosc")


def make_character(ch, x, y, t, mood="normal", talking=False, walking=False, k=1.7, blink_seed=0):
    body = ch.get("color", "#3b82f6")
    skin = ch.get("skin", "#f1c27d")
    legs = ch.get("legs", "#1f2937")
    hair = ch.get("hair")
    hat = ch.get("hat")
    shake = math.sin(t * 40) * 0.015 if mood in ("strach",) else 0.0
    bob = abs(math.sin(t * 9)) * 0.05 if talking else 0.0
    step = math.sin(t * 10) * 0.15 if walking else 0.0
    cubes = []

    owner = ch.get("id")

    def cube(dx, dy, dz, col, s, face=None, h=None):
        cubes.append(Cube(x + dx * k + shake, y + dy * k, dz * k, col, s * k, face,
                          None if h is None else h * k, owner))

    cube(0.1, 0.27, max(0, step), legs, 0.45)
    cube(0.1, -0.22, max(0, -step), legs, 0.45)
    cube(0, -0.25, 0.45, body, 0.52)
    cube(0, 0.25, 0.45, body, 0.52)
    arm = math.sin(t * 6) * 0.06 if talking else 0
    lift = 0.35 if mood in ("szok", "strach") else 0.0
    cube(0.08, -0.62, 0.5 + arm + lift, skin, 0.36)
    cube(0.08, 0.76, 0.5 - arm + lift, skin, 0.36)
    hz = 0.97 + bob
    hs = 0.72
    hx, hy = -0.1, -0.1

    # twarz na ściance +x głowy
    fxw = x + (hx + hs) * k + shake

    def face(d, cam, light):
        def q(y0, z0, y1, z1, col):
            pts = [cam.p(fxw, y + (hy + y0) * k, (hz + z0) * k), cam.p(fxw, y + (hy + y1) * k, (hz + z0) * k),
                   cam.p(fxw, y + (hy + y1) * k, (hz + z1) * k), cam.p(fxw, y + (hy + y0) * k, (hz + z1) * k)]
            d.polygon(pts, fill=shade(col, light))
        dark = "#1b1b24"
        blink = ((t + blink_seed) % 3.1) < 0.12
        big = mood in ("szok", "strach")
        for ey in (0.17, 0.43):
            if blink:
                q(ey, 0.40, ey + 0.12, 0.43, dark)
            elif big:
                q(ey - 0.02, 0.33, ey + 0.15, 0.53, "#ffffff")
                q(ey + 0.03, 0.37, ey + 0.10, 0.46, dark)
            else:
                q(ey, 0.36, ey + 0.11, 0.50, dark)
        # brwi
        if mood == "zlosc":
            q(0.13, 0.55, 0.28, 0.58, dark); q(0.42, 0.55, 0.57, 0.58, dark)
            q(0.24, 0.52, 0.30, 0.56, dark); q(0.40, 0.52, 0.46, 0.56, dark)
        elif mood in ("smutek", "strach"):
            q(0.13, 0.52, 0.19, 0.56, dark); q(0.18, 0.55, 0.30, 0.58, dark)
            q(0.40, 0.55, 0.52, 0.58, dark); q(0.51, 0.52, 0.57, 0.56, dark)
        elif mood == "szok":
            q(0.15, 0.6, 0.29, 0.63, dark); q(0.41, 0.6, 0.55, 0.63, dark)
        # usta
        red = "#7a1f1f"
        if talking:
            o = 0.04 + abs(math.sin(t * 13)) * 0.09
            q(0.25, 0.17 - o / 2, 0.47, 0.17 + o / 2, red)
        elif mood == "radosc":
            q(0.22, 0.13, 0.50, 0.17, dark); q(0.18, 0.16, 0.23, 0.22, dark); q(0.49, 0.16, 0.54, 0.22, dark)
        elif mood == "smutek":
            q(0.24, 0.17, 0.48, 0.21, dark); q(0.20, 0.12, 0.25, 0.18, dark); q(0.47, 0.12, 0.52, 0.18, dark)
        elif mood in ("szok", "strach"):
            q(0.29, 0.08, 0.43, 0.22, red)
        elif mood == "zlosc":
            q(0.24, 0.14, 0.48, 0.17, dark)
        else:
            q(0.27, 0.15, 0.45, 0.18, dark)

    cube(hx, hy, hz, skin, hs, face=face)
    if hair:
        cube(hx - 0.03, hy - 0.03, hz + hs - 0.04, hair, 0.78, h=0.2)
        cube(hx - 0.05, hy - 0.03, hz + 0.25, hair, 0.12, h=0.5)  # włosy z tyłu
    if hat:
        cube(hx - 0.06, hy - 0.06, hz + hs, hat, 0.84, h=0.3)
    head_top = (x + 0.25 * k, y + 0.25 * k, (hz + hs + (0.3 if (hat or hair) else 0.1)) * k)
    head_center = (x + (hx + hs / 2) * k, y + (hy + hs / 2) * k, (hz + hs / 2) * k)
    return cubes, head_top, head_center
