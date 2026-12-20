"""story.json dla „W moim mieście drzwi nie dają się zamknąć” (zgłoszenie #14).
usage: python projects/drzwi/make_story.py   (z folderu studio)
Dwa miejsca: ulica zimą (sunnyStreet) i dom Leny (set kitchen: przedpokój z drzwiami po prawej, kuchnia po lewej)."""
import json, os, math, re

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# początki zdań (indeksy słów) ze script.txt
_SENT, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"):
    _SENT.append(_i); _i += len(re.findall(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż'-]+", _l))
c = lambda n, k=0: _SENT[n - 1] + k

# ---------------------------------------------------------------- światło
WINTER = {"sky": {"top": "#4f7fd0", "horizon": "#f4cfa8", "gradientHeight": 0.5, "haze": "#f2dcc8", "hazeHeight": 0.06, "cloudLight": "#fff4ea", "cloudDark": "#c8b8c8", "cloudCover": 0.3, "cloudScale": 1.2, "cloudSeed": 6},
          "fog": {"color": "#e8dcd8", "density": 0.0035},
          "lights": {"hemi": {"sky": "#e2e8ff", "ground": "#d8d8e4", "intensity": 1.0}, "key": {"color": "#ffd6a8", "intensity": 2.7, "from": [0.65, 0.42, 0.55], "shadow": True}},
          "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.22, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.97], "gamma": 1, "vignette": 0.12}}}
DUSK = {"sky": {"top": "#3a5a9a", "horizon": "#f0a88a", "gradientHeight": 0.5, "haze": "#e8b8a8", "hazeHeight": 0.06, "cloudLight": "#f8d0c0", "cloudDark": "#8a7090", "cloudCover": 0.3, "cloudScale": 1.2, "cloudSeed": 6},
        "fog": {"color": "#c8b8c8", "density": 0.004},
        "lights": {"hemi": {"sky": "#b8c0e8", "ground": "#a8a8bc", "intensity": 1.0}, "key": {"color": "#ffc090", "intensity": 2.0, "from": [0.6, 0.3, 0.6], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.32, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 0.99, 0.95], "gamma": 1, "vignette": 0.12}}}
HOME_L = {"lights": {"hemi": {"sky": "#e8ddd2", "ground": "#8a7a6a", "intensity": 1.5}, "key": {"color": "#ffe2bc", "intensity": 2.4, "from": [-0.55, 0.6, 0.6], "shadow": True}},
          "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.26, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.08, "contrast": 1.02, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.94], "gamma": 1, "vignette": 0.1}}}
STREET_P = {"road": 7, "pavement": 4, "trees": False, "lamps": False, "benches": False, "walls": ["#f3d27a", "#e9a98f", "#a9cbe0", "#b8d8b0", "#d9785c", "#f0c0a8"]}
HOME_P = {"table": None, "chairs": [], "floor": "#a8764c", "floorDark": "#8a5c3a", "wall": "#d8c0a0", "wallDark": "#c0a688", "tile": "#5a8a7a", "tileDark": "#4a7464", "window": {"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.95, "sky": "#f0c8a8"}}
SCENES = {
    "ulica": dict(set="sunnyStreet", setParams=STREET_P, look="SUNNY_TOY", lookOverrides=WINTER, shadow={"focus": [-6, 0, -12], "extent": 40}),
    "zmrok": dict(set="sunnyStreet", setParams=STREET_P, look="SUNNY_TOY", lookOverrides=DUSK, shadow={"focus": [-6, 0, -12], "extent": 40}),
    "dom": dict(set="kitchen", setParams=HOME_P, look="INTERIOR_NEUTRAL", lookOverrides=HOME_L, shadow={"focus": [0, 3, -4], "extent": 26}),
}

# ---------------------------------------------------------------- aktorzy i kamera
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), talk=False, **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": cl, "word": w} if isinstance(w, int) and w >= 0 else {"clip": cl, "at": -w - 1000}) for cl, w in clips]
    if talk: a["talk"] = True
    a.update(kw); return a
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk"}
HELD = lambda clip: (clip, -990)

def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.7):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.06) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": t, "ease": "linear"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def kid(x, z, side=1.2, dist=6.4, lift=0.0, ty=2.85, h=3.2, **kw): return cam([x, ty + lift, z], [x + side, h + lift, z + dist], **kw)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]

def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, **kw}
SNOW = lambda c=(0, 12, -8), n=900, box_=(46, 26, 40), op=0.85, size=0.08: {"type": "snow", "count": n, "box": list(box_), "centre": list(c), "speed": 0.05, "size": size, "drift": 0.8, "wind": 0.15, "opacity": op}

# ---------------------------------------------------------------- drzwi z licznikiem (wspólny kształt dla ulicy i domu)
# ściana: origin (u=0, v=0 na płaszczyźnie ściany), kierunek u wzdłuż ściany, v na zewnątrz ściany
WALLS = {
    "L": dict(f=lambda zc: (lambda u, y, v: [-11 + v, y, zc + u]), sz=lambda su, sy, sv: [sv, sy, su], prot=90, leaf=80),     # lewa pierzeja ulicy, front na +x
    "R": dict(f=lambda zc: (lambda u, y, v: [11 - v, y, zc - u]), sz=lambda su, sy, sv: [sv, sy, su], prot=-90, leaf=80),     # prawa pierzeja, front na -x
    "H": dict(f=lambda xc: (lambda u, y, v: [xc + u, y, -10.7 + v]), sz=lambda su, sy, sv: [su, sy, sv], prot=0, leaf=-80),   # tylna ściana domu, front na +z
}
AMBER, AMBER_INK, DIM, DIM_INK = "#ffb436", "#3a1a06", "#5c5866", "#dcd8e4"
def SIGN(T, ws, y, text, lit, hide_at=None, show_at=None, w=2.4, h=1.1):
    """tablica z licznikiem nad drzwiami; hide_at/show_at = klatka, w której tablica znika (chowa się za ścianę) albo się pojawia"""
    far = T(0, y, -40)
    base = dict(shape="plate", size=[w, h, 0.18], color="#4a3a2e", text=text, bg=AMBER if lit else DIM, ink=AMBER_INK if lit else DIM_INK, rotY=ws["prot"])
    out = []
    p = T(0, y, 0.32)
    if show_at is not None: out.append({**base, "pos": far, "to": p, "f0": show_at, "f1": show_at + 1})
    elif hide_at is not None: out.append({**base, "pos": p, "to": far, "f0": hide_at, "f1": hide_at + 1})
    else: out.append({**base, "pos": p})
    if lit:   # bursztynowa poświata za tablicą
        g = dict(shape="box", size=ws["sz"](w + 0.5, h + 0.4, 0.06), color="#ffa020", glow=0.9)
        gp = T(0, y, 0.12)
        if show_at is not None: out.append({**g, "pos": far, "to": gp, "f0": show_at, "f1": show_at + 1})
        elif hide_at is not None: out.append({**g, "pos": gp, "to": far, "f0": hide_at, "f1": hide_at + 1})
        else: out.append({**g, "pos": gp})
    return out
def DOOR(wall, at, n0="2/3", n1="3/3", state="open", close_at=None, height=7.0, width=3.6, inside="#e8a860", frame="#f4efe6", leafc="#2f6a4a", base=0.0):
    """drzwi z licznikiem. state: open | closed. close_at = klatka (lokalna) trzasku: skrzydło się zamyka, tablica n0 -> n1, światło gaśnie"""
    ws = WALLS[wall]; T = ws["f"](at); S_ = ws["sz"]; hw = width / 2
    it = [box(T(0, height / 2 + base, 0.05), S_(width, height, 0.06), inside, glow=0.55)]                      # wnętrze / światło za drzwiami
    it += [box(T(-hw - 0.25, height / 2 + 0.24 + base, 0.29), S_(0.5, height + 0.4, 0.5), frame), box(T(hw + 0.25, height / 2 + 0.24 + base, 0.29), S_(0.5, height + 0.4, 0.5), frame),
           box(T(0, height + 0.47 + base, 0.31), S_(width + 1.2, 0.5, 0.58), frame), box(T(0, 0.08 + base, 0.55), S_(width + 0.6, 0.12, 1.0), "#b8b0a4")]
    piv = T(-hw, height / 2 + base + 0.1, 0.42)
    open_, shut = ws["leaf"], 0
    r0 = open_ if state == "open" else shut
    leaf = dict(pos=T(0, height / 2 + base + 0.1, 0.42), size=S_(width - 0.1, height - 0.1, 0.24), pivot=piv, rotY=r0)
    knob = dict(shape="sphere", pos=T(hw - 0.5, height * 0.47 + base, 0.68), size=[0.2], pivot=piv, color="#e0b040", rotY=r0)
    if close_at is not None:
        for d in (leaf, knob): d.update(rotY1=shut, f0=close_at - 6, f1=close_at)
    it += [dict(shape="box", color=leafc, **leaf), knob]
    sy = height + 1.6 + base
    if close_at is not None: it += SIGN(T, ws, sy, n0, True, hide_at=close_at) + SIGN(T, ws, sy, n1, False, show_at=close_at)
    else: it += SIGN(T, ws, sy, n0 if state == "open" else n1, state == "open")
    return it

# ---------------------------------------------------------------- ulica
LZ = -12.0                 # drzwi Leny: lewa pierzeja, środek z = -12
OZ = -27.0                 # drzwi Olka: dalej po tej samej stronie
SZ = -16.0                 # drzwi sąsiadki: prawa pierzeja
PAV = 0.39                 # chodnik ze śniegiem (wysokość stóp)
GROUND = [box([0, 0.02, -100], [14, 0.04, 300], "#eef2f8"), box([-9, 0.37, -100], [3.9, 0.04, 300], "#f6f8fc"), box([9, 0.37, -100], [3.9, 0.04, 300], "#f6f8fc")]
for k in range(10): GROUND.append(box([-4 + (k * 5.3) % 9, 0.05, -4 - k * 7.7], [1.6 + (k % 3) * 0.6, 0.06, 1.1], "#ffffff", rotY=(k * 37) % 90))
def BENCH(x, z, jacket=False):
    it = [box([x, 1.6, z], [1.4, 0.2, 3.2], "#8a5a32"), box([x - 0.6, 2.25, z], [0.2, 1.1, 3.2], "#7a4a28"), box([x + 0.05, 1.76, z], [1.3, 0.12, 3.0], "#fbfcff"),
          box([x, 1.0, z - 1.3], [1.0, 1.2, 0.2], "#2a2a30"), box([x, 1.0, z + 1.3], [1.0, 1.2, 0.2], "#2a2a30")]
    if jacket: it += [box([x + 0.1, 2.05, z + 0.2], [1.1, 0.45, 1.6], "#f08a24", rotY=10), box([x + 0.1, 2.32, z + 0.2], [0.1, 0.05, 1.3], "#2a2a30", rotY=10), box([x + 0.15, 1.95, z + 1.4], [0.9, 0.35, 0.5], "#f08a24", rotY=30)]
    return it
def WINDOW3(lit=True):
    """okno nad drzwiami Leny w finale: ciepłe światło i trzy cienie (tata, mama, Lena)"""
    T = WALLS["L"]["f"](LZ)
    it = [box(T(0, 10.6, 0.06), [0.06, 2.6, 3.4], "#ffcc70", glow=0.45), box(T(0, 10.6, 0.15), [0.12, 2.9, 0.25], "#f4efe6"), box(T(0, 9.25, 0.2), [0.3, 0.2, 3.8], "#f4efe6")]
    for u, hh, ww in ((-0.9, 1.9, 0.7), (0.0, 1.6, 0.65), (0.85, 1.05, 0.5)):   # tata, mama, Lena
        it += [box(T(u, 9.3 + hh / 2, 0.11), [0.04, hh, ww], "#5a3a2a"), box(T(u, 9.3 + hh + 0.3, 0.11), [0.04, 0.55, 0.55], "#5a3a2a")]
    return it
def STREET(lena=("open", None), olek=("open", None), sas=("open", None), bench=False, window=False, extra=()):
    it = list(GROUND)
    it += DOOR("L", LZ, "2/3", "3/3", state=lena[0], close_at=lena[1], height=5.6, leafc="#2f6a4a", base=PAV)
    it += DOOR("L", OZ, "3/4", "4/4", state=olek[0], close_at=olek[1], height=5.6, leafc="#8a3a3a", base=PAV)
    it += DOOR("R", SZ, "1/2", "2/2", state=sas[0], close_at=sas[1], height=5.6, leafc="#3a4a7a", base=PAV)
    it += BENCH(-8.6, -6.4, jacket=bench)
    if window: it += WINDOW3()
    return props(*it, *extra)
def TOWN(seed=1, z0=-90, z1=-36, n=22):
    w = dict(mood="calm", walk=0.5, walkDir=0, bothWays=True)
    return [crowd([-5, z0, 6, z1], n, "water", 0, seed, **w), crowd([-5, z0, 6, z1], max(2, n - 6), "fire", 0, seed + 7, **w)]

# ---------------------------------------------------------------- dom
DX = 5.6                   # środek drzwi wejściowych w domu (tylna ściana)
HX = 0.6                   # haczyk taty
FLOOR = [box([DX + 0.6, 0.07, -8.6], [3.2, 0.04, 2.4], "#f6f8fc"), box([DX - 1.2, 0.071, -7.0], [1.4, 0.042, 1.0], "#f6f8fc"), box([DX + 2.4, 0.072, -6.8], [1.0, 0.044, 0.8], "#f6f8fc")]
def HOOK(jacket=False, coat=False):
    it = [box([HX, 5.0, -10.62], [0.9, 0.5, 0.12], "#6a4a30"), dict(shape="cyl", pos=[HX, 5.0, -10.3], size=[0.12, 0.6], color="#c8a040", rotX=90)]
    if jacket: it += [box([HX, 4.1, -10.2], [1.4, 1.8, 0.42], "#f08a24"), box([HX - 0.85, 3.9, -10.2], [0.38, 1.6, 0.38], "#f08a24"), box([HX + 0.85, 3.9, -10.2], [0.38, 1.6, 0.38], "#f08a24"), box([HX, 4.9, -10.0], [0.9, 0.3, 0.1], "#2a2a30")]
    if coat: it += [box([HX, 3.7, -10.15], [2.0, 2.8, 0.5], "#8a5a32"), box([HX - 1.15, 3.6, -10.15], [0.5, 2.4, 0.5], "#8a5a32"), box([HX + 1.15, 3.6, -10.15], [0.5, 2.4, 0.5], "#8a5a32"), box([HX, 5.0, -10.05], [1.3, 0.35, 0.2], "#5a3a1e"),
                    box([HX, 4.6, -9.88], [2.0, 0.08, 0.06], "#ffffff")]
    return it
KITCHEN = [box([-11, 1.6, -9.6], [6, 3.2, 2], "#f2ece0"), box([-11, 3.3, -9.6], [6.2, 0.2, 2.2], "#8a6a48"), box([-6.6, 1.6, -9.6], [2.8, 3.2, 2], "#3a3a40"),
           dict(shape="cyl", pos=[-7.2, 3.7, -9.6], size=[0.5, 0.6], color="#c8502a"), dict(shape="cyl", pos=[-6.0, 3.6, -9.6], size=[0.45, 0.4], color="#b0b4ba"),
           box([-11, 7.6, -10.2], [6, 2.4, 1.0], "#f2ece0"), box([-12.6, 7.6, -9.68], [0.1, 0.5, 0.05], "#c8a040"), box([-9.4, 7.6, -9.68], [0.1, 0.5, 0.05], "#c8a040"),
           box([-14.8, 1.6, -2], [0.3, 3.2, 3.0], "#2a2a30"), box([-12.0, 0.03, -3.5], [5, 0.04, 4], "#c8503a"), box([-12.0, 0.04, -3.5], [4.2, 0.04, 3.2], "#e8c070")]
HALL = [box([DX + 5.2, 1.5, -9.8], [2.6, 3.0, 1.4], "#8a5a3a"), box([DX + 5.2, 3.1, -9.8], [2.8, 0.2, 1.6], "#5a3a26"), dict(shape="cyl", pos=[DX + 4.6, 3.6, -9.8], size=[0.35, 0.8], color="#4a7a9a"),
        box([-2.6, 6.6, -10.62], [2.4, 1.8, 0.12], "#e8d8a8"), box([-2.6, 6.6, -10.54], [1.9, 1.3, 0.06], "#6a9ac0"),
]
def PRINTS(n=7, small=False):
    """duże ślady ze śniegu od drzwi do kuchni (i jeden mały but Leny obok)"""
    it = []
    for k in range(n):
        u = k / max(1, n - 1); x = DX - 0.5 - u * 13.5; z = -8.2 + u * 4.6 + (0.45 if k % 2 else -0.45)
        it += [box([x, 0.1, z], [1.1, 0.05, 0.6], "#e8f0fa", rotY=-20), box([x - 1.0, 0.1, z - 0.36], [0.45, 0.05, 0.55], "#e8f0fa", rotY=-20)]
    if small: it += [box([DX - 2.2, 0.1, -6.6], [0.5, 0.05, 0.3], "#e8f0fa", rotY=-20), box([DX - 2.7, 0.1, -6.78], [0.22, 0.05, 0.28], "#e8f0fa", rotY=-20)]
    return it
def HOME(door=("open", None), jacket=False, coat=False, prints=0, small=False, snowin=True, extra=()):
    it = FLOOR + HOOK(jacket, coat) + KITCHEN + HALL + DOOR("H", DX, "2/3", "3/3", state=door[0], close_at=door[1], height=7.0, inside="#a8c4ec", leafc="#2f6a4a")
    if prints: it += PRINTS(prints, small)
    v = [props(*it, *extra)]
    if snowin and door[0] == "open": v.append(SNOW(c=(DX + 1.8, 4, -9.2), n=90, box_=(4.5, 8, 2.4), op=0.9, size=0.06))
    return v

# ---------------------------------------------------------------- ujęcie
MANUAL_SFX = {}
def sfx(cue, kind, at_=0, gain=-4, **kw): MANUAL_SFX.setdefault(cue, []).append({"type": kind, "at": at_, "gain": gain, **kw})
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), **over):
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if scene in ("ulica", "zmrok"): vfx = list(vfx) + [SNOW(c=(-4, 12, -14), n=900)]
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    s.update(over)
    ex = list(MANUAL_SFX.get(cue, []))
    keys = camera.get("keys", [])
    if any(k.get("f") == -1 for k in keys): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if shots and shots[-1]["set"] != s["set"]: ex.append({"type": "transition", "at": 0, "gain": -5})
    if scene in ("ulica", "zmrok"): ex.append({"type": "wiatr", "at": 0, "dur": "shot", "gain": -12})
    pops = ["pop_soft", "pop_c", "pop_soft_in", "pop_b"]
    for a in actors:
        for fc in a["faces"][1:2]:
            if "word" in fc: ex.append({"type": pops[(len(shots) + fc["word"]) % 4], "word": fc["word"], "gain": -8})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"
    shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)     # klatka lokalna słowa w ujęciu zaczynającym się na cue
LENA = lambda x, z, face="neutralTalk", ch="lena", **k: A(ch, x, z, k.pop("yaw", 0), face, **k)

# ================================================================ A. zasada (1-4)
cu = c(1); sfx(cu, "wiatr", 0, -6, dur=1.6)
S("rule", cu, "ulica", [LENA(-8.4, LZ + 2.2, "blank", yaw=60, lift=PAV, look=[0.03, 0])], cam([-9.6, 4.3, LZ + 0.8], [-2.6, 4.0, LZ + 6.0], push=0.12, whip=5), vfx=[STREET()], crowds=TOWN(1))
cu = c(1, 5)
S("sign", cu, "ulica", [], crowds=TOWN(11, z0=-120, z1=-50, n=8), camera=cam([-10.4, 8.0, LZ], [-3.2, 4.6, LZ + 3.0], push=0.12), vfx=[STREET()])
cu = c(2)
S("neighbour", cu, "ulica", [A("sasiadka", 2.0, SZ + 6, None, "dotSmile", clips=[("walk", -1000)], path=[{"f": 0, "pos": [2.0, SZ + 6]}, {"f": L(c(2, 5), cu), "pos": [8.6, SZ + 0.6]}], lift=0.04)],
  cam([5.5, 3.8, SZ + 2.5], [2.0, 4.6, SZ - 6.5], push=0.1), vfx=[STREET()], crowds=TOWN(2, z0=-90, z1=-40))
cu = c(2, 5); sfx(cu, "trzask", L(c(2, 6), cu) - 1, -2)
S("slamS", cu, "ulica", [], crowds=TOWN(12, z0=-120, z1=-50, n=8), camera=cam([10.4, 4.4, SZ], [2.5, 4.6, SZ + 6.5], push=0.12, shake=IMPACT(L(c(2, 6), cu))), vfx=[STREET(sas=("open", L(c(2, 6), cu)))])
cu = c(3)
S("olek", cu, "ulica", [A("olek", -1.0, OZ + 12, None, "dotSmile", clips=[("walk", -1000)], path=[{"f": 0, "pos": [-1.0, OZ + 12]}, {"f": L(c(4), cu), "pos": [-7.4, OZ + 1.0]}], lift=0.04)],
  cam([-4.0, 3.4, OZ + 6], [-1.5, 4.4, OZ - 5], push=0.0, to=[-3.5, 4.4, OZ - 3]), vfx=[STREET()], crowds=TOWN(3, z0=-100, z1=-50))
cu = c(3, 6)
S("olekFace", cu, "ulica", [A("olek", -7.6, OZ + 1.4, 110, "happyArcs", lift=PAV)], close(-7.6, OZ + 1.4, side=5.0, dist=4.5, ty=4.0 + PAV, h=4.2 + PAV), vfx=[STREET()])
cu = c(4); sfx(cu, "trzask", 0, -1)
S("slamO", cu, "ulica", [], crowds=TOWN(13, z0=-120, z1=-50, n=8), camera=cam([-10.4, 4.6, OZ], [-2.0, 4.6, OZ + 5.5], push=0.1, shake=IMPACT(2)), vfx=[STREET(olek=("open", 2)), {"type": "steam", "pos": WALLS["L"]["f"](OZ)(0, 7.6, 0.8), "count": 10, "spread": 3, "rise": -5, "size": 2.5, "color": "#ffffff", "opacity": 0.8}])
cu = c(4, 1)
S("watch", cu, "ulica", [LENA(-5.6, LZ + 2.5, "deadpan", yaw=195, lift=0.04, look=[-0.03, 0])], kid(-5.6, LZ + 2.5, side=1.8, dist=-5.6, lift=0.04), vfx=[STREET(olek=("closed", None))])

# ================================================================ B. czekanie na tatę (5-10)
cu = c(5)
S("doorway", cu, "ulica", [LENA(-9.4, LZ, "worried", yaw=90, lift=PAV, look=[0.04, 0])], cam([-9.4, 3.0, LZ - 1], [-1.0, 3.8, LZ + 7.5], push=0.2), vfx=[STREET()], crowds=TOWN(4, z0=-110, z1=-60, n=8))
cu = c(5, 6)
S("sea", cu, "ulica", [LENA(-9.0, LZ, "worried", yaw=60, lift=PAV, look=[0.05, 0.0], talk=True)], kid(-9.0, LZ, side=4.2, dist=4.6, lift=PAV), vfx=[STREET()])
cu = c(6)
S("twoOfThree", cu, "ulica", [LENA(-9.2, LZ - 0.8, "blank", yaw=90, lift=PAV, look=[0, -0.04]), A("mama", -9.6, LZ + 1.0, 90, "dotSmile", lift=PAV, look=[0, -0.04])],
  cam([-10.4, 5.6, LZ], [-1.5, 2.2, LZ + 3.0], push=0.1, fov=52), vfx=[STREET()])
cu = c(6, 6)
S("mamaAndMe", cu, "ulica", [A("mama", -9.4, LZ + 1.0, 90, "dotSmile", lift=PAV, clips=[("wave", c(6, 7))]), LENA(-9.0, LZ - 0.9, "happyArcs", yaw=90, lift=PAV)],
  med(-9.2, LZ, side=9.0, dist=3.5, ty=3.6 + PAV, h=4.2 + PAV), vfx=[STREET()])
cu = c(7)
S("hook", cu, "dom", [LENA(HX + 2.6, -8.2, "worried", yaw=-20, look=[-0.04, -0.04])], cam([HX + 1.3, 3.8, -9.6], [HX + 1.6, 4.2, -1.6], push=0.15), vfx=HOME())
cu = c(7, 6); sfx(cu, "clock_tick", 0, -10, dur=2.0)
S("fear", cu, "dom", [LENA(HX + 2.4, -7.6, "nervous", yaw=10, look=[0.02, -0.04], talk=True)], kid(HX + 2.4, -7.6, side=1.0, dist=6.0), vfx=HOME())
cu = c(8); sfx(cu, "wiatr", 0, -4, dur=2.5)
S("snowIn", cu, "dom", [], cam([DX, 3.6, -9.0], [DX - 3.0, 5.6, 3.0], push=0.2), vfx=HOME())
cu = c(8, 7)
S("snowPile", cu, "dom", [A("mama", DX - 5.0, -7.6, 40, "worried")], camera=cam([DX + 0.4, 0.4, -8.4], [DX - 1.2, 3.0, -3.2], push=0.12), vfx=HOME())
cu = c(9)
S("bundled", cu, "dom", [LENA(-6.0, -6.4, "nervous", yaw=15, talk=True)], kid(-6.0, -6.4, side=1.6, dist=6.6), vfx=HOME() + [{"type": "steam", "pos": [-6.0, 3.0, -5.6], "count": 6, "spread": 0.6, "rise": 2, "size": 1.0, "color": "#f2f4f8", "opacity": 0.5, "period": 40}])
cu = c(10)
S("mamaShrug", cu, "dom", [A("mama", -7.6, -6.0, 15, "dotSmile", clips=[("shrugOut", c(10, 2))], talk=True)], close(-7.6, -6.0, side=1.8, dist=8.2), vfx=HOME())

# ================================================================ C. podstęp (11-15)
cu = c(11)
S("plan", cu, "dom", [LENA(DX - 4.0, -6.0, "smug", yaw=25, prop="jacket", propColor="#f08a24", look=[0.04, 0], talk=True)], kid(DX - 4.0, -6.0, side=-1.4, dist=6.2, whip=-4), vfx=HOME())
cu = c(11, 5)
S("eyeDoor", cu, "dom", [LENA(DX - 4.2, -6.2, "smug", yaw=40, prop="jacket", propColor="#f08a24")], med(DX - 2.0, -8.0, side=-2.0, dist=11.5, h=4.6, ty=3.8), vfx=HOME())
cu = c(12)
S("sneak", cu, "dom", [LENA(DX - 2.2, -6.2, "nervous", yaw=None, prop="jacket", propColor="#f08a24", clips=[("walk", -1000)], path=[{"f": 0, "pos": [DX - 2.2, -6.2]}, {"f": L(c(12, 6), cu), "pos": [HX + 0.4, -8.6]}], look=[0.05, 0])],
  cam([HX + 2.0, 3.0, -7.6], [HX + 4.0, 4.2, 2.0], push=0.12), vfx=HOME())
cu = c(12, 6)
S("fooled", cu, "dom", [LENA(HX + 0.4, -8.6, "smug", yaw=20, prop="jacket", propColor="#f08a24", talk=True)], kid(HX + 0.4, -8.6, side=-1.2, dist=6.0), vfx=HOME())
cu = c(13)
S("tiptoe", cu, "dom", [LENA(HX, -9.0, "worried", yaw=180, prop="jacket", propColor="#f08a24", lift=0.35, clips=[("armsUp", c(13, 4))])], cam([HX + 1.2, 3.6, -9.2], [HX + 4.5, 4.2, -1.0], push=0.15), vfx=HOME())
cu = c(13, 7)
S("hatDown", cu, "dom", [LENA(HX, -8.8, "nervous", ch="lenaOczy", yaw=20, lift=0.35, prop="jacket", propColor="#f08a24", clips=[HELD("armsUp")])], kid(HX, -8.8, side=1.4, dist=6.0, lift=0.35), vfx=HOME())
cu = c(14); sfx(cu, "pop_b", L(c(14, 2), cu), -4)
S("hang", cu, "dom", [], cam([HX, 4.2, -10.2], [HX + 1.6, 4.4, -2.8], push=0.1), vfx=HOME(extra=[dict(shape="box", pos=[HX, 4.1, -9.0], to=[HX, 4.1, -10.2], f0=L(c(14, 1), cu), f1=L(c(14, 2), cu), size=[1.4, 1.8, 0.42], color="#f08a24")]))
cu = c(14, 5); T14 = L(c(14, 7), cu); sfx(cu, "trzask", T14 - 1, 0)
S("slamHome", cu, "dom", [LENA(HX, -8.6, "blank", ch="lenaOczy", yaw=20, lift=0.35, faces=[(c(14, 7), "hollowShock")])], cam([2.8, 4.0, -9.4], [2.6, 4.8, 4.5], push=0.08, shake=IMPACT(T14)), vfx=HOME(door=("open", T14), jacket=True))
cu = c(15)
S("fixHat", cu, "dom", [LENA(HX + 0.6, -8.0, "blank", yaw=30, clips=[("handUpQuick", c(15, 0))], look=[0.04, -0.03])], kid(HX + 0.6, -8.0, side=-1.2, dist=6.0), vfx=HOME(door=("closed", None), jacket=True))
cu = c(15, 3)
S("threeThree", cu, "dom", [LENA(DX - 2.8, -6.6, "blank", yaw=150, look=[0, -0.05])], camera=cam([DX, 6.4, -10.4], [DX - 2.4, 3.2, -3.0], push=0.15), vfx=HOME(door=("closed", None), jacket=True, prints=5))

# ================================================================ D. komplet (16-19)
cu = c(16)
S("proud", cu, "dom", [LENA(HX + 1.4, -7.6, "bigHappy", yaw=10, clips=[("castUpBoth", c(16, 0))], talk=True)], kid(HX + 1.4, -7.6, side=1.4, dist=6.2, whip=4), vfx=HOME(door=("closed", None), jacket=True, prints=5))
cu = c(16, 5); sfx(cu, "clock_tick", 0, -6, dur=1.5)
S("threeSec", cu, "dom", [LENA(HX + 1.4, -7.6, "happyArcs", yaw=10, faces=[(c(17) - 1, "blank")])], kid(HX + 1.4, -7.6, side=0.4, dist=5.8), vfx=HOME(door=("closed", None), jacket=True))
cu = c(17)
S("realize", cu, "dom", [LENA(DX - 1.2, -6.6, "worried", yaw=-15, talk=True)], kid(DX - 1.2, -6.6, side=-1.0, dist=6.0, ty=3.4, h=3.6), vfx=HOME(door=("closed", None), jacket=True))
cu = c(17, 5); sfx(cu, "riser", 0, -6)
S("full", cu, "dom", [], cam([DX, 8.6, -10.4], [DX - 1.0, 6.2, -4.6], push=0.1, whip=-3), vfx=HOME(door=("closed", None), jacket=True))
cu = c(18); sfx(cu, "whoosh_quick", L(c(18, 1), cu), -4)
S("grab", cu, "dom", [LENA(HX, -8.8, "angryFrown", yaw=180, lift=0.35, clips=[("reachForward", c(18, 0))])], cam([HX + 1.0, 3.6, -9.2], [HX + 4.0, 4.4, -1.4], push=0.12),
  vfx=HOME(door=("closed", None), extra=[dict(shape="box", pos=[HX, 4.1, -10.2], to=[HX, 4.1, -60], f0=L(c(18, 1), cu), f1=L(c(18, 1), cu) + 1, size=[1.4, 1.8, 0.42], color="#f08a24")]))
cu = c(18, 5)
S("stillThree", cu, "dom", [LENA(DX - 1.6, -7.4, "worried", yaw=-30, prop="jacket", propColor="#f08a24", look=[0.02, -0.05])], cam([DX - 0.4, 5.6, -8.4], [DX - 5.0, 2.0, -0.4], push=0.12, fov=52), vfx=HOME(door=("closed", None)))
cu = c(19)
S("shout", cu, "dom", [LENA(DX - 2.0, -6.8, "scream", yaw=-20, prop="jacket", propColor="#f08a24", clips=[("pointUp", c(19, 2))], talk=True)], kid(DX - 2.0, -6.8, side=-1.4, dist=6.4), vfx=HOME(door=("closed", None)))

# ================================================================ E. mama i kurtka (20-24)
cu = c(20)
S("tea", cu, "dom", [A("mama", -9.0, -6.4, None, "dotSmile", prop="tray", clips=[("walk", -1000)], path=[{"f": 0, "pos": [-9.0, -6.4]}, {"f": L(c(21), cu), "pos": [-3.0, -5.6]}])],
  cam([-5.6, 3.6, -6.0], [-3.0, 4.6, 5.0], push=0.0, to=[-1.0, 4.6, 5.0]), vfx=HOME(door=("closed", None)) + [{"type": "steam", "pos": [-9.0, 4.2, -5.4], "count": 5, "spread": 1.0, "rise": 2.5, "size": 1.0, "color": "#f2f4f8", "opacity": 0.4, "period": 40}])
cu = c(20, 8)
S("calm", cu, "dom", [A("mama", -3.0, -5.6, 20, "happyArcs", prop="tray")], close(-3.0, -5.6, side=1.6, dist=8.2), vfx=HOME(door=("closed", None)))
cu = c(21)
S("explain", cu, "dom", [A("mama", -2.8, -5.6, 30, "smug", prop="tray", talk=True, look=[0.04, 0])], close(-2.8, -5.6, side=-1.8, dist=8.0), vfx=HOME(door=("closed", None)))
cu = c(22)
S("scold", cu, "dom", [LENA(DX + 2.6, -8.4, "angryTalk", yaw=-90, clips=[("pointUp", c(22, 1))], talk=True)], cam([DX + 2.2, 3.0, -8.8], [DX - 1.4, 3.6, -5.2], push=0.08), vfx=HOME(door=("closed", None)))
cu = c(22, 5)
S("cantCount", cu, "dom", [LENA(DX + 2.6, -8.4, "grittedAngry", yaw=-90, clips=[HELD("pointUp")], talk=True)], cam([DX + 2.2, 3.0, -8.8], [DX - 1.4, 3.6, -5.2], push=0.08), vfx=HOME(door=("closed", None)))
cu = c(23)
S("outside", cu, "ulica", [LENA(-9.2, -8.0, "angryFrown", yaw=None, prop="jacket", propColor="#f08a24", lift=PAV, clips=[("walk", -1000)], path=[{"f": 0, "pos": [-9.2, LZ + 1.0]}, {"f": L(c(23, 5), cu), "pos": [-6.4, -6.4]}])],
  cam([-8.4, 3.4, -9.0], [1.0, 4.4, -2.0], push=0.12), vfx=[STREET()], crowds=TOWN(5, z0=-110, z1=-60, n=8))
cu = c(23, 5); sfx(cu, "pop_soft", L(c(23, 9), cu), -5)
S("bench", cu, "ulica", [LENA(-6.6, -6.4, "smug", yaw=-90, lift=PAV, clips=[("reachForward", c(23, 8))])], cam([-8.2, 2.6, -6.4], [-2.0, 3.8, -1.6], push=0.12),
  vfx=[STREET(extra=[dict(shape="box", pos=[-7.6, 2.6, -6.2], to=[-8.5, 2.05, -6.2], f0=L(c(23, 9), cu), f1=L(c(23, 9), cu) + 4, size=[1.1, 0.45, 1.6], color="#f08a24")])])
cu = c(24); T24 = L(c(24, 5), cu); sfx(cu, "trzask", T24 - 1, 0)
S("backIn", cu, "dom", [LENA(DX, -7.4, "smug", yaw=0, faces=[(c(24, 5), "hollowShock")], look=[0, 0.04])], cam([DX, 3.6, -9.0], [DX - 2.4, 4.4, -0.6], push=0.1, shake=IMPACT(T24)), vfx=HOME(door=("open", T24)))
cu = c(24, 6)
S("again33", cu, "dom", [], cam([DX, 8.6, -10.4], [DX + 1.2, 6.0, -4.8], push=0.12, whip=3), vfx=HOME(door=("closed", None)))

# ================================================================ F. ślady (25-28)
cu = c(25)
S("wipe", cu, "dom", [A("mama", DX - 3.4, -6.0, 60, "angryTalk", clips=[("pointUp", c(25, 1))], talk=True, look=[0.03, 0.05]), LENA(DX - 1.2, -6.6, "nervous", yaw=-60)],
  med(DX - 2.4, -6.2, side=0.5, dist=11, h=4.8, ty=3.6), vfx=HOME(door=("closed", None), prints=7))
cu = c(26)
S("bend", cu, "dom", [LENA(DX - 1.6, -6.4, "blank", yaw=-20, look=[0, 0.06], pitch=-14)], kid(DX - 1.6, -6.4, side=0.8, dist=5.8, ty=2.6, h=3.6), vfx=HOME(door=("closed", None), prints=7))
cu = c(26, 4); sfx(cu, "pop_c", 3, -6)
S("prints", cu, "dom", [], cam([DX - 2.6, 0.1, -6.8], [DX - 2.0, 4.6, -3.6], push=0.1), vfx=HOME(door=("closed", None), prints=7, small=True))
cu = c(27)
S("trail", cu, "dom", [LENA(DX + 1.2, -8.0, "worried", yaw=-110)], camera=cam([-2.0, 0.6, -6.2], [DX + 2.0, 9.0, 3.0], push=0.12), vfx=HOME(door=("closed", None), prints=7, small=True))
cu = c(27, 5)
S("noReturn", cu, "dom", [], cam([-8.4, 1.4, -4.4], [DX - 1.4, 2.0, -5.0], push=0.15, fov=50), vfx=HOME(door=("closed", None), prints=7, small=True))
cu = c(28); sfx(cu, "riser_burst", 0, -5, lead=2.0)
S("click", cu, "dom", [LENA(DX - 1.6, -6.4, "hollowShock", yaw=-40, look=[-0.04, 0])], kid(DX - 1.6, -6.4, side=-1.2, dist=6.0, whip=-4), vfx=HOME(door=("closed", None), prints=7, small=True))
cu = c(28, 7)
S("itWasDad", cu, "dom", [LENA(DX - 1.6, -6.4, "worried", yaw=-60, faces=[(c(28, 9), "bigHappy")], look=[-0.05, 0])], kid(DX - 1.6, -6.4, side=-0.4, dist=5.4), vfx=HOME(door=("closed", None), prints=7, small=True))

# ================================================================ G. tata (29-34)
cu = c(29); sfx(cu, "bell_pop", 2, -6)
S("dad", cu, "dom", [A("tata", -8.0, -5.4, 40, "dotSmile", prop="boot")], med(-8.0, -5.4, side=2.6, dist=12.5, h=5.0, ty=4.6), vfx=HOME(door=("closed", None), prints=7))
cu = c(29, 6)
S("early", cu, "dom", [A("tata", -8.0, -5.4, 30, "happyArcs", prop="boot", clips=[("handUpQuick", c(29, 6))])], close(-8.0, -5.4, side=1.8, dist=8.6, h=5.2, ty=5.1), vfx=HOME(door=("closed", None), prints=7))
cu = c(30)
S("hug", cu, "dom", [A("tata", -6.0, -6.6, 15, "happyArcs", clips=[("castUpBoth", c(30, 0))]), LENA(-5.8, -4.9, "dotSmile", yaw=190)], cam([-5.8, 4.2, -5.6], [-3.6, 4.8, 2.6], push=0.1), vfx=HOME(door=("closed", None), prints=7))
cu = c(31)
S("since", cu, "dom", [A("tata", -6.4, -6.4, 25, "smug", talk=True, clips=[("pointUp", c(31, 1))]), LENA(-4.6, -5.4, "nervous", ch="lenaOczy", yaw=-60)], med(-5.6, -6.0, side=1.0, dist=11.0, h=4.6, ty=3.9), vfx=HOME(door=("closed", None), prints=7))
cu = c(32)
S("boot", cu, "dom", [A("tata", -6.4, -6.4, 15, "smug", talk=True, prop="boot", clips=[("handUpQuick", c(32, 1))])], close(-6.4, -6.4, side=1.4, dist=8.6, h=5.2, ty=5.0), vfx=HOME(door=("closed", None), prints=7))
cu = c(32, 5)
S("rules", cu, "dom", [A("mama", -9.6, -7.4, 30, "deadpan", prop="tray"), A("tata", -5.8, -6.0, -20, "nervous", prop="boot", talk=True)], med(-7.6, -6.6, side=1.0, dist=13.0, h=5.0, ty=4.4), vfx=HOME(door=("closed", None), prints=7))
cu = c(33)
S("coat", cu, "dom", [LENA(HX + 2.8, -8.2, "dotSmile", yaw=-30)], cam([HX + 1.3, 3.8, -9.6], [HX + 2.0, 4.4, -1.6], push=0.15), vfx=HOME(door=("closed", None), coat=True))
cu = c(33, 5)
S("sorry", cu, "dom", [LENA(DX + 2.6, -8.4, "dotSmile", yaw=-90, clips=[("reachForward", c(33, 5))], talk=True)], cam([DX + 2.2, 3.0, -8.8], [DX - 1.4, 3.6, -5.2], push=0.08), vfx=HOME(door=("closed", None), coat=True))
cu = c(34); sfx(cu, "wiatr", 0, -10, dur=3.5)
S("window", cu, "zmrok", [], cam([-10.6, 8.4, LZ], [-1.6, 5.4, LZ + 5.0], push=0.0, to=[3.0, 6.4, LZ + 9.0]), vfx=[STREET(lena=("closed", None), olek=("closed", None), sas=("closed", None), bench=True, window=True)], crowds=TOWN(6, z0=-120, z1=-60, n=6))

# ================================================================ pętla końcowa: żywe twarze
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

story = {"audio": "audio/drzwi.wav", "width": 720, "height": 1280, "names": ["Lena", "Olek"], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
