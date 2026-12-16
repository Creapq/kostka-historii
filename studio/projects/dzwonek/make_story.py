"""story.json dla „Dzwonek liczy uczniów”. usage: python projects/dzwonek/make_story.py   (z folderu studio)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []
SCENES = {}
DRESS = {}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan"}
HELD = lambda clip: (clip, -990)          # pose already held when the shot starts (at = -10)

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5                      # a close-up: barely push, or the head leaves the frame
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)   # drift sideways, alternating
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out:
        keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.0, shake=None):
    """the camera travels with a walker: position and target both move by delta (x, y, z)"""
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50: [{"f0": f, "f1": f + n, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2}]

CUE = [0]; NIGHT = [False]
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, **over):
    dress = over.pop('dress', True)
    if sound and sound not in ('hit', 'whoosh'): MANUAL_SFX.setdefault(cue, []).append({'type': sound, 'at': 0}); sound = None
    vfx = list(vfx) + ([props(*DRESS[scene])] if scene in DRESS and dress else [])
    for i, a in enumerate(actors):
        if a.get('talk') is False: del a['talk']
        elif 'talk' not in a and i == 0 and a['faces'][0]['v'] in TALKERS: a['talk'] = True   # the first actor mouths the narrator's words
    NIGHT[0] = False
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    # ---- sounds that follow from what is on screen (recordings in sfx/, see scripts/sfx_fetch.py)
    sfx, layers = list(MANUAL_SFX.get(cue, [])), {}
    def layer(kind, gain, at_=0): layers[kind] = max(layers.get(kind, (-99, 0))[0], gain), min(layers.get(kind, (0, at_))[1], at_)
    for v in vfx:
        if v["type"] == "thought":
            if v.get("appear", -1) >= 0: sfx.append({"type": "pop", "at": v["appear"]})
        if v["type"] == "cloud":
            big = v.get("size", 3) >= 10
            if "appear" in v: sfx.append({"type": "pop", "at": max(0, v["appear"])})
            if "pour" in v:
                if big: layer("rain_heavy", 4, max(0, v["pour"]))
                else: sfx.append({"type": "splash", "at": max(0, v["pour"])})
            elif v.get("rain", 0.5) > 0 and "vanish" not in v:
                layer("rain_light", (0 if big else -9) + (4 if v.get("rain", 0.5) > 0.9 else 0))
        elif v["type"] == "rain": layer("rain_heavy" if v.get("count", 3000) >= 1000 else "rain_light", 0)
        elif v["type"] == "flame": layer("fire", 0 if sum(1 for q in vfx if q["type"] == "flame") >= 3 else -5)
        elif v["type"] == "steam" and v.get("color", "#e6e2de") in ("#e6e2de", "#f2efe9") and not any(x["type"] == "hiss" for x in sfx): sfx.append({"type": "hiss", "at": 0, "gain": -4})
    sfx += [{"type": k, "at": at_, "dur": "shot", "gain": g} for k, (g, at_) in layers.items()]
    sfx = [x for x in sfx if os.path.exists(os.path.join(HERE, "..", "..", "sfx", x["type"] + ".wav"))]
    if sfx: s["sfx"] = sfx
    s["motionBlur"] = "off"
    # więcej punktacji montażu (paczka Michała): whoosh na szybkich ruchach kamery, pop na zmianie miny, transition przy zmianie miejsca
    extra = []
    keys = s["camera"].get("keys", [])
    if any(k.get("f") == -1 for k in keys): extra.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -4})
    if shots and shots[-1]["set"] != s["set"]: extra.append({"type": "transition", "at": 0, "gain": -5})
    pops = ["pop_soft", "pop_c", "pop_soft_in", "pop_b"]
    for a in actors:
        for fc in a["faces"][1:2]:
            if "word" in fc: extra.append({"type": pops[(len(shots) + fc["word"]) % 4], "word": fc["word"], "gain": -6})
    for v in vfx:
        if v.get("type") == "skala" and len(v.get("faces", [])) > 1:
            extra.append({"type": pops[len(shots) % 4], "at": max(0, v["faces"][1]["f"]), "gain": -6})
        if v.get("type") == "kamienie":
            extra.append({"type": "riser_burst", "at": 0, "gain": -8})
    if extra: s["sfx"] = s.get("sfx", []) + extra   # rozmycie ruchu przy 720x1280 rysuje powielone kafle (sprawdzone na storyboardzie)
    shots.append(s)
def at(cue, night=False): CUE[0] = cue; NIGHT[0] = night; return cue
MANUAL_SFX = {}

# ================================================================ sceny
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
LATE_SKY = {"top": "#5686cc", "horizon": "#f6d2aa", "gradientHeight": 0.55, "haze": "#f4dcc0", "hazeHeight": 0.07, "cloudLight": "#fff0dc", "cloudDark": "#c8a4a0", "cloudCover": 0.4, "cloudScale": 1.3, "cloudSeed": 6}
LATE = {"sky": LATE_SKY, "fog": {"color": "#f0dcc4", "density": 0.0026},
        "lights": {"hemi": {"sky": "#f6e6d4", "ground": "#9a8878", "intensity": 1.0}, "key": {"color": "#ffd2a0", "intensity": 3.1, "from": [0.55, 0.5, 0.62], "shadow": True}}}
DUSKY = {"sky": {"top": "#4a5a9a", "horizon": "#f0a888", "gradientHeight": 0.55, "haze": "#f2b496", "hazeHeight": 0.07, "cloudLight": "#f6c0a8", "cloudDark": "#7a6a98", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 4},
         "fog": {"color": "#e8b8a0", "density": 0.003},
         "lights": {"hemi": {"sky": "#d8a8b8", "ground": "#6a4a50", "intensity": 0.95}, "key": {"color": "#ffb888", "intensity": 2.6, "from": [0.6, 0.35, 0.6], "shadow": True}}}
FLASH = {"post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.35, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 1.0},
                  "grade": {"saturation": 0.72, "contrast": 1.0, "lift": [0.01, 0.005, 0], "gain": [1.06, 1.0, 0.9], "gamma": 1, "vignette": 0.25}}}
STREETP = {"road": 10, "pavement": 6}
SHADOW = {"focus": [0, 0, -8], "extent": 44}
SCENES.update({
    "ulica": dict(set="sunnyStreet", setParams=STREETP, look="SUNNY_TOY", lookOverrides=LATE, shadow=SHADOW),
    "bus": dict(set="sunnyStreet", setParams=STREETP, look="SUNNY_TOY", lookOverrides=LATE, shadow=SHADOW),
    "poludnie": dict(set="sunnyStreet", setParams=STREETP, look="SUNNY_TOY", lookOverrides=FLASH, shadow=SHADOW),
    "zmrok": dict(set="sunnyStreet", setParams=STREETP, look="SUNNY_TOY", lookOverrides=DUSKY, shadow=SHADOW),
})
HALL = {"wall": "#9cc8bc", "wallDark": "#80b0a4", "mortar": "#88b0a4", "tile": "#e8d8a8", "tileDark": "#d0be88", "stoneBand": None, "floor": "#d8c49a", "floorDark": "#bfa97c", "table": None, "chairs": [],
        "window": {"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.98, "sky": "#f4e4c8"}}
KIT = {"table": None, "chairs": []}
CLASS = {**HALL, "wall": "#c8d8a8", "wallDark": "#b0c490", "mortar": "#b4c498", "floor": "#c8a878", "floorDark": "#b09060"}
IN_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.6}, "key": {"color": "#ffe0b8", "intensity": 2.4, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
FLASH_IN = {**IN_L, **FLASH}
SCENES.update({
    "korytarz": dict(set="kitchen", setParams=HALL, look="INTERIOR_NEUTRAL", lookOverrides=IN_L, shadow={"focus": [0, 3, -4], "extent": 26}),
    "kuchnia": dict(set="kitchen", setParams=KIT, look="INTERIOR_NEUTRAL", lookOverrides=IN_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "klasa": dict(set="kitchen", setParams=CLASS, look="INTERIOR_NEUTRAL", lookOverrides=FLASH_IN, shadow={"focus": [0, 3, -4], "extent": 26}),
    "wspKor": dict(set="kitchen", setParams=HALL, look="INTERIOR_NEUTRAL", lookOverrides=FLASH_IN, shadow={"focus": [0, 3, -4], "extent": 26}),
})

# ================================================================ dekoracje
box = lambda pos, size, color, **k: dict(shape="box", pos=list(pos), size=list(size), color=color, **k)
cyl = lambda pos, size, color, **k: dict(shape="cyl", pos=list(pos), size=list(size), color=color, **k)
sph = lambda pos, r, color, **k: dict(shape="sphere", pos=list(pos), size=[r], color=color, **k)

def PLATE(x, y, z, w, h, text, bg="#f6efd8", ink="#2a3a8a", **k): return dict(shape="plate", pos=[x, y, z], size=[w, h, 0.4], color="#3a3a42", text=text, bg=bg, ink=ink, **k)
def BOARD(n, x=-9.2, z=-13):
    """tablica „W SZKOLE: n” na dwóch słupach"""
    return [cyl([x - 3.6, 3.6, z], [0.28, 7.2], "#3a3a42"), cyl([x + 3.6, 3.6, z], [0.28, 7.2], "#3a3a42"), box([x, 8.2, z - 0.1], [8.6, 4.2, 0.3], "#c8281e"),
            PLATE(x, 8.2, z + 0.12, 8.0, 3.7, f"W SZKOLE:|{n}", bg="#fff6dc", ink="#c8281e")]
BELLX, BELLZ = -15.5, -9
def TOWER(ring=True, amp=16, period=15):
    """wieżyczka z dzwonkiem; dzwon kołysze się wokół zawiesia"""
    it = [box([BELLX, 6, BELLZ], [5, 12, 5], "#e8b84a"), box([BELLX, 12.3, BELLZ], [5.6, 0.7, 5.6], "#b8602e")]
    for dx, dz in ((-2.2, -2.2), (2.2, -2.2), (-2.2, 2.2), (2.2, 2.2)): it.append(box([BELLX + dx, 15.1, BELLZ + dz], [0.6, 5, 0.6], "#e8b84a"))
    it += [dict(shape="cone", pos=[BELLX, 19.6, BELLZ], size=[4.4, 4.2], color="#b8402e"), box([BELLX, 17.8, BELLZ], [5.4, 0.6, 5.4], "#b8602e")]
    w = {"axis": "z", "amp": amp, "period": period} if ring else None
    piv = [BELLX, 17.2, BELLZ]
    for shape, pos, size in (("cone", [BELLX, 14.6, BELLZ], [1.7, 3.2]), ("sphere", [BELLX, 12.9, BELLZ], [0.55]), ("cyl", [BELLX, 17.0, BELLZ], [0.22, 0.8])):
        d = dict(shape=shape, pos=pos, size=size, color="#e2b038" if shape != "sphere" else "#8a6a1e", pivot=piv)
        if w: d["wobble"] = w
        it.append(d)
    return it
SCHOOL = [box([-17.5, 7, -34], [4, 14, 36], "#f3dfa0"), box([-17.5, 14.4, -34], [4.6, 0.8, 36.6], "#b8562e"), box([-15.35, 4.2, -20], [0.3, 4.2, 3], "#8a4a2e"), box([-15.3, 4.6, -26], [0.3, 4.4, 0.3], "#fff")]
for zz in range(-18, -52, -5):
    for yy in (4.5, 10):
        SCHOOL.append(box([-15.4, yy, zz], [0.2, 2.6, 2.6], "#9ec4e0")); SCHOOL.append(box([-15.32, yy, zz], [0.08, 2.9, 0.18], "#fff"))
FENCE = [box([-9.6, 1.0, zz], [0.25, 2.0, 0.25], "#d8d0c0") for zz in range(-3, -44, -4)] + [box([-9.6, 1.7, -23], [0.2, 0.2, 42], "#d8d0c0"), box([-9.6, 0.8, -23], [0.2, 0.2, 42], "#d8d0c0")]
def BUS(bx, bz, yaw=0, to=None, f0=0, f1=40):
    """autobus z zewnątrz (żółty, czerwony pas, okna). pivot = środek, więc cały obracany o yaw; to = [dx, dz] odjazd"""
    r = dict(rotY=yaw, pivot=[bx, 0, bz])
    def it(pos, size, color, shape="box", **k):
        d = dict(shape=shape, pos=[bx + pos[0], pos[1], bz + pos[2]], size=size, color=color, **r, **k)
        if to: d.update(to=[bx + pos[0] + to[0], pos[1], bz + pos[2] + to[1]], f0=f0, f1=f1)
        return d
    out = [it([0, 3.0, 0], [4.6, 4.2, 13], "#f2b822"), it([0, 1.6, 0], [4.7, 0.7, 13.1], "#c8281e"), it([0, 5.2, 0], [4.7, 0.3, 13.1], "#d8981a"),
           it([2.32, 3.9, 0.3], [0.08, 1.7, 10.8], "#40607a"), it([-2.32, 3.9, 0.3], [0.08, 1.7, 10.8], "#40607a"), it([0, 3.9, -6.52], [3.9, 1.9, 0.08], "#40607a"), it([0, 3.9, 6.52], [3.9, 1.7, 0.08], "#40607a"),
           it([0, 5.6, -6.55], [3.2, 0.7, 0.1], "#f6f2e0"), it([1.1, 2.2, -6.55], [0.7, 0.4, 0.1], "#fff6c0", glow=0.8), it([-1.1, 2.2, -6.55], [0.7, 0.4, 0.1], "#fff6c0", glow=0.8),
           it([0, 1.2, -6.8], [4.2, 0.5, 0.5], "#4a4a52")]
    for sx in (-1, 1):
        for sz in (-4, 4): out += [it([sx * 2.35, 1.1, sz], [1.15, 0.7], "#26242a", shape="cyl", mrotZ=90), it([sx * 2.72, 1.1, sz], [0.62, 0.12], "#d8dce4", shape="cyl", mrotZ=90)]
    out.append(it([2.34, 2.8, -4.2], [0.1, 3.0, 1.5], "#3a5a78"))
    return out
BUSF = lambda **k: BUS(2.2, -7, 32, **k)

def SEAT(x, z, col="#2f6fd0", back=True):
    return [box([x, 0.8, z + 0.1], [1.9, 1.0, 2.0], col), box([x, 1.15, z + 1.0], [1.9, 2.3, 0.45], col), box([x, 2.32, z + 1.0], [1.95, 0.12, 0.5], "#e8e0d0")]
SX = (-3.6, -1.6, 1.6, 3.6)
def BUS_IN(fog=True, fogwipe=None, rows=(-1, -5, -9)):
    it = [box([0, 0.15, -1], [10.6, 0.3, 28], "#7a7a84"), box([0, 0.32, -1], [1.3, 0.06, 28], "#c8281e")]
    for sx in (-1, 1):
        x = sx * 5.3
        it += [box([x, 1.7, -1], [0.3, 3.4, 28], "#f2b822"), box([x, 8.7, -1], [0.3, 0.7, 28], "#f2b822"), box([x, 3.5, -1], [0.34, 0.25, 28], "#c8281e")]
        for zz in range(-12, 12, 4): it.append(box([x, 6.0, zz], [0.36, 5.4, 0.4], "#e8a418"))
    it += [box([0, 0.0 + 1.9, -12.4], [10.6, 3.6, 0.4], "#f2b822"), box([0, 8.7, -12.4], [10.6, 0.7, 0.4], "#f2b822"), box([-5.3, 5.5, -12.4], [0.5, 6, 0.4], "#e8a418"), box([5.3, 5.5, -12.4], [0.5, 6, 0.4], "#e8a418"), box([0, 5.5, -12.4], [0.3, 6, 0.3], "#e8a418")]   # przód z szybą (otwarta w tle)
    it += [box([0, 4.0, 13.6], [10.6, 9.4, 0.4], "#f2b822"), box([0, 6.6, 13.3], [7, 2.0, 0.1], "#9ec4e0"), box([0, 4.4, 13.0], [10.4, 0.3, 0.3], "#c8281e")]   # tył autobusu
    it += [cyl([2.8, 3.1, -11.3], [0.7, 0.14], "#2a2a30", rotX=60), cyl([2.8, 2.2, -11.2], [0.12, 2.0], "#3a3a42"), box([2.8, 0.9, -9.6], [2.0, 1.0, 1.8], "#3a3a42"), box([2.8, 2.0, -10.4], [2.0, 2.4, 0.4], "#3a3a42"), box([0.5, 3.4, -11.6], [9.6, 2.4, 1.0], "#3a3a42")]
    for r_ in rows:
        for sx_, col in zip(SX, ("#2f6fd0", "#e8643a", "#e8643a", "#2f6fd0")): it += SEAT(sx_, r_, col)
    if fog:
        d = box([-5.12, 6.0, -1], [0.06, 5.2, 24], "#cfe2ee")
        if fogwipe: d.update(to=[-5.12, -9, -1], f0=fogwipe[0], f1=fogwipe[1])
        it.append(d)
    return it

def SNOW(x, z, back=False, s=1.0, scarf=True, parts=("belly", "head"), to=None, f0=0, f1=40, y0=0.0, face=True, pv=None, ry=0, flutter=False):
    """bałwan z trzech kul, marchewka, węgielki, szalik w granatowo-białe paski. back = odwrócony tyłem; s = skala; to = [dx, dz]"""
    k = -1 if back else 1
    out = []
    def add(d):
        d = dict(d); d["pos"] = [x + d["pos"][0] * s, y0 + d["pos"][1] * s, z + d["pos"][2] * s * 1.0]
        d["size"] = [v * s for v in d["size"]]
        if "pivot" in d: d.pop("pivot")
        if pv: d.update(pivot=[pv[0], 0, pv[1]], rotY=ry)
        if flutter and d.get("flut"): d["wobble"] = {"axis": "z", "amp": 16, "period": 7}
        d.pop("flut", None)
        if to: d.update(to=[d["pos"][0] + to[0], d["pos"][1], d["pos"][2] + to[1]], f0=f0, f1=f1)
        out.append(d)
    if "base" in parts: add(sph([0, 2.2, 0], 2.2, "#f4f8fc"))
    if "belly" in parts: add(sph([0, 5.0, 0], 1.65, "#f6f9fd"))
    if "head" in parts:
        add(sph([0, 7.45, 0], 1.2, "#f8fbff"))
        if face:
            add(dict(shape="cone", pos=[0, 7.35, k * 1.5], size=[0.22, 1.0], color="#f08a24", mrotX=90 * k))
            for sx in (-0.42, 0.42): add(sph([sx, 7.85, k * 1.05], 0.14, "#1a1a20"))
            for i in range(5):
                a = (i - 2) * 0.32; add(sph([math.sin(a) * 0.62, 6.95 - 0.12 * (2 - abs(i - 2)) * 0, k * 1.0], 0.07, "#1a1a20"))
    if scarf and "head" in parts:
        add(cyl([0, 6.35, 0], [1.38, 0.36], "#1c2f78")); add(cyl([0, 6.7, 0], [1.34, 0.3], "#f4f1ea")); add(cyl([0, 6.1, 0], [1.42, 0.3], "#f4f1ea"))
        for j in range(6): add(box([0.8 - j * 0.02, 6.0 - j * 0.42, k * 1.3], [0.55, 0.42, 0.2], "#1c2f78" if j % 2 == 0 else "#f4f1ea", rotZ=4, flut=True))
    if "belly" in parts:
        for yy in (5.6, 5.0, 4.4): add(sph([0, yy, k * 1.6], 0.11, "#1a1a20"))
        add(dict(shape="cyl", pos=[-2.0, 5.5, 0], size=[0.09, 2.6], color="#5a3a22", rotZ=60)); add(dict(shape="cyl", pos=[2.0, 5.5, 0], size=[0.09, 2.6], color="#5a3a22", rotZ=-60))
    return out
SNOW_YARD = lambda **k: SNOW(-11.2, -6.5, **k)

def LOCKERS(z=-10.2):
    it = []
    cols = ["#e8643a", "#2f8ab8", "#f2c230", "#4ab868", "#a05ad8"]
    for i, x in enumerate(range(-13, 14, 2.6 if False else 3)):
        c_ = cols[i % 5]
        it += [box([x, 3.6, z], [2.6, 7.2, 1.5], c_), box([x, 3.6, z + 0.78], [2.3, 6.9, 0.1], c_, wobble={"axis": "z", "amp": 0.0, "period": 18}), box([x, 6.0, z + 0.86], [1.2, 0.18, 0.06], "#2a2a30"), box([x + 0.8, 3.6, z + 0.86], [0.18, 0.5, 0.08], "#c8ccd4")]
    return it
def LOCKER_BOUNCE(zs=-10.2, amp=2.2):
    it = []
    for i, x in enumerate(range(-13, 14, 3)):
        it.append(box([x, 3.6, zs + 0.84], [2.3, 6.9, 0.1], ["#f6f2ea", "#ffe9a8"][i % 2], pivot=[x, 0.2, zs + 0.84], wobble={"axis": "x", "amp": amp, "period": 11, "phase": i * 0.9}))
    return it
SEKR = [box([7.5, 4.4, -10.5], [3.6, 8.8, 0.6], "#7a4a2a"), PLATE(7.5, 7.6, -10.1, 3.0, 1.0, "SEKRETARIAT", bg="#f6efd8", ink="#3a2a1a"), cyl([6.4, 4.0, -10.0], [0.16, 0.5], "#d8b03a", rotX=90)]
POTS = [box([-6, 1.4, -10.2], [8, 2.8, 2.6], "#8a8a92"), box([-6, 2.9, -10.2], [8.2, 0.2, 2.8], "#c8ccd4"), box([2, 6.0, -10.6], [9, 0.3, 1.2], "#7a4a2a")]
for i, (xx, cc) in enumerate(zip((-8.5, -6.2, -3.9), ("#c8503a", "#4a7a9a", "#d8b03a"))):
    POTS += [cyl([xx, 3.6, -10.1], [0.9, 1.0], cc), cyl([xx, 4.18, -10.1], [0.94, 0.16], "#c8ccd4", wobble={"axis": "z", "amp": 5, "period": 9, "phase": i}), sph([xx, 4.4, -10.1], 0.15, "#2a2a30")]
for i, xx in enumerate((-1.0, 1.2, 3.4, 5.6)):
    POTS += [cyl([xx, 7.4, -10.6], [0.7, 0.9], "#b8bcc4"), cyl([xx, 7.0, -10.6], [0.58, 0.5], "#d0d4dc"), cyl([xx + 0.8, 5.4, -10.4], [0.07, 1.8], "#6a4a2a", pivot=[xx + 0.8, 6.2, -10.4], wobble={"axis": "z", "amp": 4, "period": 10, "phase": i})]
POTS += [cyl([x_, 6.5, -10.6], [0.8, 1.2], c_) for x_, c_ in ((-12, "#c8503a"), (-10.6, "#d8b03a"), (-9.2, "#5a8a4a"))] + [cyl([x_, 4.8 + 0 , -10.8], [0.8, 1.0], "#e8e0d0") for x_ in (-12, -10.6)]
DESKS = [box([x, 2.4, z], [4.2, 0.3, 2.4], "#b08850") for x, z in ((-7, -2), (7, -2), (-7, -8), (7, -8))] + [box([x + dx, 1.2, z + dz], [0.3, 2.4, 0.3], "#6a4a2a") for x, z in ((-7, -2), (7, -2), (-7, -8), (7, -8)) for dx in (-1.8, 1.8) for dz in (-0.9, 0.9)]
BLACKBOARD = [box([0, 6.5, -10.6], [13, 5.6, 0.4], "#2e4a3a"), box([0, 3.6, -10.5], [13.4, 0.3, 0.6], "#8a5a32"), PLATE(-3, 6.8, -10.3, 5.5, 1.8, "2 + 2 = ?", bg="#2e4a3a", ink="#f4f1ea"), box([4, 3.85, -10.2], [1.4, 0.2, 0.3], "#f4f1ea")]
DYSK = lambda extra=[]: [box([0, 2.3, -3.5], [7, 0.3, 3], "#b08850"), box([-3, 1.1, -2.3], [0.3, 2.2, 0.3], "#6a4a2a"), box([3, 1.1, -2.3], [0.3, 2.2, 0.3], "#6a4a2a"), box([-3, 1.1, -4.7], [0.3, 2.2, 0.3], "#6a4a2a"), box([3, 1.1, -4.7], [0.3, 2.2, 0.3], "#6a4a2a")] + extra
LAMP = lambda x, z: [cyl([x, 4.5, z], [0.22, 9], "#3a3a42"), box([x, 9.3, z], [0.9, 0.9, 0.9], "#f8e8a8", glow=0.8), box([x, 9.9, z], [1.3, 0.2, 1.3], "#3a3a42")]
def COMMON(sign=1, ring=True, snow=True, back=True):
    d = SCHOOL + FENCE + TOWER(ring) + BOARD(sign) + LAMP(8.6, -4) + LAMP(8.6, -30)
    if snow: d += SNOW_YARD(back=back)
    return d
DRESS.update({"ulica": COMMON(), "bus": COMMON(), "poludnie": SCHOOL + FENCE + TOWER(False) + BOARD(1), "zmrok": COMMON(0, False, False),
              "korytarz": LOCKERS() + SEKR, "wspKor": LOCKERS(), "kuchnia": POTS, "klasa": BLACKBOARD + DESKS})

# ================================================================ pomocnicze
def starts():
    out, i = [], 0
    for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): out.append(i); i += len(l.split())
    return out
ST = starts()
c = lambda n, k=0: ST[n - 1] + k                 # zdanie n (od 1), słowo k
L = lambda w: fr(w) - fr(CUE[0])
P = lambda *a, **k: A(*a, **{"talk": False, **k})
def sfx(cue, type_, word=None, at_=0, gain=0, **kw):
    d = {"type": type_, "gain": gain, **kw}
    if word is not None: d["word"] = word
    else: d["at"] = at_
    MANUAL_SFX.setdefault(cue, []).append(d)
def bim(w, gain=-2): sfx(w, "bim", at_=0, gain=gain)
STEAMB = lambda pos, n=8: {"type": "steam", "pos": list(pos), "count": n, "spread": 2, "rise": 5, "size": 3, "color": "#f2f4f8", "opacity": 0.5}
EXH = lambda: {"type": "steam", "pos": [2.2 + 0.0, 1.0, -0.8], "count": 12, "spread": 2.5, "rise": 6, "size": 3.5, "color": "#8a8a90", "opacity": 0.4}
BREATH = lambda x, y, z: {"type": "steam", "pos": [x, y, z], "count": 6, "spread": 1.2, "rise": 3, "size": 1.4, "color": "#f6f8fc", "opacity": 0.55}
KUBA_SEAT = (-3.6, -5.0)

V = lambda *lists: props(*[i for l in lists for i in l])
def BUSD(fog=True, wipe=None, sign=1, snow=True, back=True, extra=(), ring=True):
    return V(COMMON(sign, ring, snow, back), BUS_IN(fog, wipe), extra)
def OUTD(sign=1, ring=True, snow=True, back=True, bus=True, busto=None, extra=()):
    return V(COMMON(sign, ring, snow, back), BUSF(to=busto, f0=0, f1=60) if busto else (BUSF() if bus else []), extra)
FOLK = lambda seed=1, n=7: [crowd([5.0, -75, 13, -26], n, "water", 0, 0, seed, mood="calm", walk=0.4, walkDir=0, bothWays=True), crowd([-8.5, -75, -3, -30], max(3, n - 3), "fire", 60, 0, seed + 5, mood="calm", walk=0.3, walkDir=0, bothWays=True)]
KX, KZ = KUBA_SEAT
def KUBA(face="smug", x=KX, z=KZ, yaw=0, **kw): return P("kuba", x, z, yaw, face, **{"lift": 0.4, **kw})
def KID(ch, x, z, face="neutralTalk", **kw): return P(ch, x, z, kw.pop("yaw", 0), face, **{"lift": 0.4, **kw})
SEATB = lambda x, z, col="#e8643a": [box([x, 1.45, z + 1.0], [1.9, 2.3, 0.45], col)]
CLASSMATES = [KID("uczen1", -1.6, -5, "dotSmile"), KID("uczen2", 1.6, -9, "neutralTalk"), KID("zapominalski", -1.6, -9, "worried"), KID("spioch", 3.6, -1, "blank")]
BUSLINE = lambda: None

# ================================================================ A. zasada (zdania 1-3)
WINB = lambda x, z: [box([x, 1.2, z], [9.6, 2.4, 0.4], "#f2b822"), box([x, 2.45, z + 0.05], [9.8, 0.3, 0.5], "#c8281e"), box([x - 4.4, 4.5, z], [0.8, 4.2, 0.4], "#f2b822"), box([x + 4.4, 4.5, z], [0.8, 4.2, 0.4], "#f2b822"), box([x, 1.2, z - 0.9], [2.6, 2.4, 1.2], "#2f6fd0")]
S("rule", at(c(1, 0)), "ulica", [P("kuba", -1.0, -3.0, 0, "worried", lift=0.7, faces=[(c(1, 3), "nervous")])], cam([-1.0, 4.0, -3.0], [3.4, 5.4, 5.6], push=0.08, whip=-5), vfx=[OUTD(1, bus=False, extra=WINB(-1.0, -2.0))], sound="whoosh")
bim(c(1, 0), -3)
S("bell", at(c(1, 4)), "ulica", [], cam([BELLX, 14.8, BELLZ], [-7.5, 13.6, 2], push=0.08, shake=RUMBLE(0, 20)), vfx=[OUTD(1, bus=False)])
bim(c(1, 4), -3)
S("busStill", at(c(2, 0)), "ulica", [], cam([2.0, 3.4, -7], [-12, 5.0, 17], push=0.2), vfx=[OUTD(1), EXH()], crowds=FOLK(1))
bim(c(2, 0), -4)
S("driverWait", at(c(2, 3)), "bus", [P("kierowca", 2.8, -9.2, 0, "deadpan", lift=0.4)], med(2.8, -9.2, side=-2.0, dist=10.5, h=4.6, ty=4.2, push=0.2), vfx=[BUSD()])
S("emptyYard", at(c(3, 0)), "ulica", [], wide(-5, -12, side=11, dist=26, h=9, ty=4, push=0.2), vfx=[OUTD(1)])
S("ringOne", at(c(3, 4)), "ulica", [], cam([-9.2, 8.2, -13], [-2.5, 7.0, 6], push=0.15), vfx=[OUTD(1)], crowds=FOLK(2))
bim(c(3, 7), -2)

# ================================================================ B. ja przy oknie (zdania 4-5)
S("window", at(c(4, 0)), "bus", [KUBA("smug")], med(KX, KZ, side=3.5, dist=10.5, h=4.2, ty=3.8, push=0.2), vfx=[BUSD()], crowds=[])
S("glass", at(c(4, 3)), "bus", [KUBA("bigHappy", faces=[(c(4, 6), "smug")])], close(KX, KZ, side=1.8, dist=7.8, h=4.5, ty=3.7, push=0.05), vfx=[BUSD()])
sfx(c(4, 3), "pisk", at_=2, gain=-3)
S("cold", at(c(5, 0)), "bus", [KUBA("nervous", faces=[(c(5, 2), "worried")])], cam([KX, 3.2, KZ], [KX + 0.6, 3.5, KZ + 7.4], push=0.05, shake=[{"f0": 0, "f1": 70, "ampDeg": [0.1, 0.2], "mode": "random"}]), vfx=[BUSD(), BREATH(KX, 3.3, KZ + 0.9)])
S("ink", at(c(5, 3)), "bus", [KUBA("blank", clips=[("handUpQuick", c(5, 3))])], cam([KX - 0.9, 2.7, KZ], [KX + 1.2, 3.2, KZ + 5.8], push=0.05), vfx=[BUSD()])
S("hide", at(c(5, 7)), "bus", [KUBA("nervous", clips=[("shrugOut", c(5, 7))])], med(KX, KZ, side=2.5, dist=9.5, h=4.2, ty=3.8, push=0.1), vfx=[BUSD()])

# ================================================================ C. wspomnienia (zdania 6-7)
S("flashA", at(c(6, 0)), "wspKor", [P("uczen1", -1.5, -3, 20, "worried"), P("uczen2", 1.7, -3, -15, "neutralTalk")], med(0, -3, side=0.5, dist=14, h=4.0, ty=3.3, push=0.2), vfx=[V(LOCKERS())])
bim(c(6, 0), -3)
JK = [box([0, 0.5, -3], [5.5, 1.0, 3.2], "#e8643a"), box([-1.2, 1.1, -3.3], [2.4, 0.5, 2], "#2f6fd0"), box([1.4, 1.1, -2.6], [2, 0.5, 1.8], "#4ab868")]
S("sleeper", at(c(6, 4)), "wspKor", [P("spioch", -0.2, -3.2, 0, "eyesClosedTalk", lift=1.3, pitch=90)], cam([0, 2.4, -3], [2.5, 4.8, 6.5], push=0.15), vfx=[V(LOCKERS(), JK)])
sfx(c(6, 4), "chrapanie", at_=3, gain=-6)
S("lost", at(c(6, 8)), "wspKor", [P("zapominalski", 0, -3, 0, "worried", faces=[(c(6, 9), "nervous")])], close(0, -3, side=1.0, dist=8, h=3.8, ty=3.3, push=0.05), vfx=[V(LOCKERS())])
S("director", at(c(7, 0)), "wspKor", [P("dyrektor", 0, -3, 0, "smug")], med(0, -3, side=2.0, dist=11, h=4.4, ty=4.1, push=0.2), vfx=[V(LOCKERS())])
bim(c(7, 0), -3)
S("book", at(c(7, 4)), "wspKor", [P("dyrektor", 0, -3, -35, "dotSmile", prop="notebook", propColor="#7a2a2a", faces=[(c(7, 8), "happyArcs")])], cam([0, 4.2, -3], [3.2, 4.6, 7.5], push=0.08), vfx=[V(LOCKERS())])
LOG = lambda txt: [box([0, 3.6, -5], [8.6, 5.6, 0.4], "#2a4a8a"), PLATE(0, 3.7, -4.7, 7.8, 4.8, txt, bg="#fffbe8", ink="#1a2a8a")]
S("registry", at(c(7, 10)), "wspKor", [], cam([0, 3.7, -5], [0.6, 4.0, 11], push=0.15), vfx=[V(LOCKERS(), LOG("DYREKTOR|obecny"))], dress=False)
bim(c(7, 10), -3)

# ================================================================ D. oskarżenie (zdania 8-12)
S("point", at(c(8, 0)), "bus", [KUBA("angryTalk", talk=True, clips=[("pointUp", c(8, 0))]), *CLASSMATES[:2]], med(KX, KZ, side=3.0, dist=10, h=4.4, ty=3.8, push=0.2), vfx=[BUSD()])
sfx(c(8, 4), "pisk", at_=0, gain=-4)
S("heads", at(c(8, 4)), "bus", [KID("uczen1", -1.6, -5, "hollowShock"), KID("uczen2", 1.6, -5, "worried"), KID("zapominalski", 3.6, -5, "nervous"), KID("spioch", -1.6, -1, "disgust"), P("antek", 3.6, 4, 180, "neutralTalk", lift=0.3)], cam([0, 3.6, -3], [0.5, 5.2, 10.5], push=0.12, fov=52), vfx=[BUSD(extra=SEATB(3.6, 4))])
S("shoes", at(c(9, 0)), "bus", [P("antek", 3.6, 4, 180, "neutralTalk", lift=0.3)], cam([3.5, 0.6, 3.0], [2.0, 1.1, 0.5], push=0.1), vfx=[BUSD(extra=SEATB(3.6, 4))])
S("late", at(c(9, 5)), "bus", [P("antek", 3.6, 4, 180, "dotSmile", lift=0.3, faces=[(c(9, 7), "nervous")])], cam([3.6, 3.6, 4], [1.0, 3.8, -3.5], push=0.15), vfx=[BUSD(extra=SEATB(3.6, 4))])
S("tying", at(c(10, 0)), "bus", [P("antek", 3.6, 4, 180, "dotSmile", lift=0.3), P("uczen2", 1.6, 4, 180, "neutralTalk")], wide(2, 2, side=-3, dist=-11, h=4.6, ty=3.6, push=0.15), vfx=[BUSD(extra=SEATB(3.6, 4) + SEATB(1.6, 4))])
S("tongue", at(c(10, 6)), "bus", [P("antek", 3.6, 4, 180, "mouthSmall", lift=0.3, faces=[(c(10, 8), "eyesClosedTalk")])], cam([3.6, 3.6, 4], [1.4, 3.0, -2.6], push=0.06), vfx=[BUSD(extra=SEATB(3.6, 4))])
S("suspect", at(c(11, 0)), "bus", [KUBA("angryFrown", faces=[(c(11, 3), "deadpan")])], close(KX, KZ, side=1.8, dist=7.6, h=4.7, ty=3.8, push=0.06), vfx=[BUSD()])
S("innocent", at(c(11, 4)), "bus", [P("antek", 3.6, 4, 180, "dotSmile", lift=0.3, faces=[(c(11, 7), "happyArcs")])], cam([3.6, 3.7, 4], [0.9, 4.2, -2.8], push=0.1), vfx=[BUSD(extra=SEATB(3.6, 4))])
S("guard", at(c(12, 0)), "bus", [KUBA("smug", faces=[(c(12, 3), "happyArcs")])], med(KX, KZ, side=3.2, dist=10, h=4.2, ty=3.8, push=0.2, out=-3), vfx=[BUSD()])
S("palm", at(c(12, 4)), "bus", [KUBA("smug", clips=[("handUpQuick", c(12, 4))])], cam([KX, 3.5, KZ], [KX + 2.0, 3.6, KZ + 6.5], push=0.05), vfx=[BUSD()])
bim(c(12, 0), -4)

# ================================================================ E. kierowca (13-14)
DRV = (2.8, -9.2)
S("mustache", at(c(13, 0)), "bus", [P("kierowca", *DRV, 0, "smug", lift=0.4, clips=[("handUpQuick", c(13, 1))])], close(DRV[0], DRV[1], side=-1.4, dist=7.5, h=4.9, ty=4.6, push=0.05), vfx=[BUSD()])
S("watch", at(c(13, 3)), "bus", [P("kierowca", *DRV, 0, "angryTalk", lift=0.4, talk=True, clips=[("pointUp", c(13, 3))])], med(DRV[0], DRV[1], side=-3, dist=10, h=4.8, ty=4.4, push=0.15), vfx=[BUSD()])
sfx(c(13, 3), "clock_tick", at_=0, dur=1.6, gain=-8)
S("overnight", at(c(14, 0)), "bus", [P("kierowca", *DRV, 0, "deadpan", lift=0.4, talk=True, faces=[(c(14, 4), "eyesClosedTalk")]), KID("uczen1", -1.6, -5, "disgust")], wide(0.6, -6, side=0.5, dist=17, h=5, ty=3.8, push=0.12), vfx=[BUSD()])
S("snore", at(c(14, 4)), "bus", [P("kierowca", *DRV, 0, "eyesClosedTalk", lift=0.4, talk=True)], close(DRV[0], DRV[1], side=-1.0, dist=7.5, h=4.9, ty=4.6, push=0.05), vfx=[BUSD()])
sfx(c(14, 4), "chrapanie", at_=0, gain=-3)

# ================================================================ F. klucze, garnki, silnik (15-19)
def HALLD(extra=(), bounce=False): return V(LOCKERS(), SEKR, LOCKER_BOUNCE() if bounce else [], extra)
S("secretary", at(c(15, 0)), "korytarz", [P("wozny", 3.4, -8.6, -30, "worried", prop="keys")], cam([7.5, 4.6, -10.4], [1.5, 4.8, 8], push=0.18), vfx=[], dress=True)
S("keys", at(c(15, 6)), "korytarz", [P("wozny", 0, -3, 0, "smug", prop="keys", faces=[(c(15, 8), "worried")])], med(0, -3, side=2.0, dist=10.5, h=4.8, ty=4.6, push=0.15))
sfx(c(15, 6), "klucze", at_=0, gain=-2)
S("noKey", at(c(15, 10)), "korytarz", [P("wozny", 6.0, -8.2, 0, "angryTalk", prop="keys", clips=[("reachForward", c(15, 10))], faces=[(c(15, 12), "angryFrown")])], cam([6.5, 4.4, -8.5], [2.5, 4.4, 4], push=0.15))
sfx(c(15, 10), "klucze", at_=3, gain=-3)
S("lockers", at(c(16, 0)), "korytarz", [P("wozny", -3, -8.0, 0, "angryFrown", clips=[("reachForward", c(16, 1))], prop="keys")], cam([-3, 4.2, -8.5], [-0.5, 4.8, 6], push=0.15))
sfx(c(16, 2), "zgrzyt", at_=0, gain=-4)
S("offended", at(c(16, 4)), "korytarz", [P("wozny", 0, -3, 0, "angryFrown", faces=[(c(16, 6), "angryTalk")], prop="keys")], close(0, -3, side=1.5, dist=8, h=4.8, ty=4.6, push=0.06))
S("bounce", at(c(17, 0)), "korytarz", [P("wozny", 0, -6.5, 0, "scream", prop="keys")], cam([0, 4.4, -8], [0.5, 5.2, 9], push=0.2, shake=IMPACT(0)), vfx=[HALLD(bounce=True)], dress=False)
bim(c(17, 0), -2); sfx(c(17, 0), "lup", at_=3, gain=-4)
S("jump", at(c(17, 5)), "korytarz", [P("wozny", 0, -3, 0, "hollowShock", clips=[("armsUp", c(17, 5))], prop="keys")], med(0, -3, side=1.5, dist=11, h=3.6, ty=4.2, push=0.1, shake=IMPACT(0)), vfx=[HALLD(bounce=True)], dress=False)
sfx(c(17, 5), "lup", at_=0, gain=-4); bim(c(17, 5), -3)
S("kitchenA", at(c(18, 0)), "kuchnia", [P("basia", -1, -5, 0, "worried", clips=[("reachForward", c(18, 2))], prop="notebook", propColor="#f6efd8")], med(-1, -5, side=2.5, dist=11, h=4.6, ty=4.0, push=0.18))
bim(c(18, 0), -3)
S("pots", at(c(18, 4)), "kuchnia", [P("basia", -6, -7.5, 0, "nervous", clips=[("reachForward", c(18, 4))])], cam([-5, 4.2, -9], [-1.5, 4.6, 3], push=0.12, shake=IMPACT(0)))
sfx(c(18, 4), "zgrzyt", at_=2, gain=-5)
S("engine", at(c(19, 0)), "bus", [P("kierowca", *DRV, 0, "grittedAngry", lift=0.4, clips=[("reachForward", c(19, 1))])], med(DRV[0], DRV[1], side=-2.5, dist=10, h=4.8, ty=4.4, push=0.15, shake=RUMBLE(0, 60)), vfx=[BUSD()])
sfx(c(19, 0), "silnik", at_=3, gain=-2)
S("shake", at(c(19, 3)), "ulica", [], cam([2.0, 3.4, -7], [-12, 5.0, 17], push=0.15, shake=RUMBLE(0, 60)), vfx=[OUTD(1), EXH(), {"type": "steam", "pos": [0.5, 0.8, -1.5], "count": 14, "spread": 3, "rise": 7, "size": 4, "color": "#6a6a72", "opacity": 0.5}], crowds=FOLK(3))
sfx(c(19, 3), "silnik", at_=0, gain=-4)

# ================================================================ G. bałwan (20-25)
S("wipe", at(c(20, 0)), "bus", [KUBA("worried", clips=[("reachForward", c(20, 0))])], med(KX, KZ, side=3.0, dist=9.5, h=4.2, ty=3.8, push=0.15), vfx=[BUSD(wipe=(10, 50), snow=False)])
S("squint", at(c(20, 4)), "bus", [KUBA("worried", faces=[(c(20, 5), "nervous")])], close(KX, KZ, side=1.6, dist=7.6, h=4.6, ty=3.8, push=0.05), vfx=[BUSD(fog=False)])
S("through", at(c(21, 0)), "bus", [], cam([-11.2, 5.8, -6.5], [-0.8, 4.7, -6.4], push=0.2), vfx=[BUSD(fog=False)], dress=False)
bim(c(21, 0), -3)
S("neck", at(c(21, 4)), "bus", [], cam([-11.2, 6.6, -6.5], [-5.6, 5.8, -3.6], push=0.2), vfx=[BUSD(fog=False)], dress=False)
S("scarf", at(c(21, 7)), "ulica", [], cam([-11.2, 6.4, -6.5], [-7.0, 6.6, -0.5], push=0.3), vfx=[OUTD(1, back=False, bus=False)], crowds=FOLK(9))
bim(c(21, 7), -3)
S("mine", at(c(22)), "bus", [KUBA("hollowShock", clips=[("handUpQuick", c(22))])], close(KX, KZ, side=1.2, dist=7.4, h=4.6, ty=3.7, push=0.1, whip=-6), vfx=[BUSD(fog=False)])
sfx(c(22), "riser", at_=0, gain=-8, lead=1.2)
YARD_NOON = lambda extra=(): V(SCHOOL, FENCE, TOWER(False), BOARD(1), extra)
S("rolling", at(c(23, 0)), "poludnie", [P("kuba", -6.4, -1.5, 90, "bigHappy", clips=[("walk", -1000)], to=[-9.4, -3.5])], cam([-9, 3.8, -4], [-1, 5, 7], push=0.12), vfx=[YARD_NOON(SNOW(-11.2, -6.5, parts=("base",), scarf=False, face=False) + [sph([-9.2, 1.2, -3.3], 1.2, "#f6f9fd")])], dress=False)
S("wrap", at(c(23, 5)), "poludnie", [P("kuba", -9.3, -3.4, -50, "bigHappy", clips=[("reachForward", c(23, 5))])], med(-10, -5, side=3, dist=9.5, h=4.6, ty=4.8, push=0.15), vfx=[YARD_NOON(SNOW(-11.2, -6.5, back=False))], dress=False)
sfx(c(23, 5), "pop_soft", at_=0, gain=-4)
S("name", at(c(23, 9)), "poludnie", [P("kuba", -8.4, -4.8, -20, "laugh")], cam([-10.2, 5.0, -6], [-5.5, 4.6, 5], push=0.12), vfx=[YARD_NOON(SNOW(-11.2, -6.5, back=False))], dress=False)
sfx(c(23, 9), "pop_b", at_=0, gain=-5)
DESK = lambda extra=[]: [box([0, 1.9, -4.8], [7, 0.3, 2.6], "#b08850")] + [box([sx, 0.95, -4.8 + sz], [0.3, 1.9, 0.3], "#6a4a2a") for sx in (-3.2, 3.2) for sz in (-1.0, 1.0)] + extra
JOURNAL = lambda: [PLATE(0, 2.3, -4.7, 4.6, 1.9, "DZIENNIK|Bolek Bałwan", bg="#d9cfb0", ink="#1a2a8a", rotX=-62)]
S("desk", at(c(24, 0)), "klasa", [P("kuba", 0, -7.4, 0, "smug", faces=[(c(24, 2), "laugh")])], cam([0, 3.0, -6.0], [2.2, 6.2, 5.0], push=0.12), vfx=[V(BLACKBOARD, DESK(JOURNAL()))], dress=False)
S("drop", at(c(24, 4)), "klasa", [P("kuba", 0, -7.4, 0, "dotSmile", clips=[("reachForward", c(24, 4))])], cam([0.3, 2.9, -5.0], [1.2, 6.2, 3.2], push=0.1), vfx=[V(BLACKBOARD, DESK(JOURNAL() + [sph([1.3, 5.4, -4.6], 0.2, "#1a2a8a", to=[1.3, 2.7, -4.6], f0=6, f1=22)]))], dress=False)
sfx(c(24, 4), "pop_soft_in", at_=22, gain=-4)
S("giggle", at(c(24, 7)), "klasa", [P("kuba", 0, -7.4, 0, "laugh")], close(0, -7.4, side=1.2, dist=8, h=3.9, ty=3.3, push=0.05), vfx=[V(BLACKBOARD, DESK(JOURNAL()))], dress=False)
S("present", at(c(25)), "ulica", [], cam([-11.2, 5.2, -6.5], [-4, 4.6, 5], push=0.25), vfx=[OUTD(1, back=False, bus=False)], crowds=FOLK(4))
bim(c(25), -1)

# ================================================================ H. „ja” (26-30)
S("standUp", at(c(26, 0)), "bus", [KUBA("neutralTalk", talk=True, clips=[("pointUp", c(26, 3))], lift=0.4), CLASSMATES[0], CLASSMATES[1]], med(KX, KZ, side=3.2, dist=10.0, h=4.2, ty=4.0, push=0.2), vfx=[BUSD(fog=False)])
S("frozen", at(c(26, 4)), "bus", [KUBA("neutralTalk", talk=True, clips=[HELD("pointUp")], lift=0.4)], close(KX, KZ, side=1.4, dist=7.4, h=4.6, ty=4.0, push=0.05, whip=-5), vfx=[BUSD(fog=False)])
sfx(c(26, 4), "clock_tick", at_=0, dur=1.5, gain=-8)
S("lookAntek", at(c(27, 0)), "bus", [P("antek", 3.6, 4, 180, "worried", lift=0.3)], cam([3.6, 3.6, 4], [0.6, 4.0, -3.5], push=0.12), vfx=[BUSD(fog=False, extra=SEATB(3.6, 4))])
S("allStare", at(c(27, 3)), "bus", [KID("uczen1", -1.6, -5, "blank"), KID("uczen2", 1.6, -5, "blank"), KID("zapominalski", 3.6, -5, "worried"), KID("spioch", -3.6, -1, "blank"), KID("uczen1", 3.6, -1, "worried")], cam([0, 3.6, -3], [0.0, 5.2, 10.5], push=0.14, fov=52), vfx=[BUSD(fog=False)])
S("me", at(c(28)), "bus", [KUBA("nervous", talk=True, clips=[("pointUp", c(28))], faces=[(c(28), "nervous")])], close(KX, KZ, side=1.4, dist=7.4, h=4.6, ty=3.9, push=0.06), vfx=[BUSD(fog=False)])
S("lace", at(c(29)), "bus", [P("antek", 3.6, 4, 180, "hollowShock", lift=0.3, faces=[(c(29, 2), "scream")])], cam([3.6, 1.8, 4], [1.2, 2.6, -2.2], push=0.12, shake=IMPACT(0)), vfx=[BUSD(fog=False, extra=SEATB(3.6, 4))])
sfx(c(29, 3), "pac", at_=0, gain=-3)
BAS = (-0.2, -1.6)
S("sigh", at(c(30, 0)), "bus", [P("basia", BAS[0], BAS[1], 0, "deadpan", prop="notebook", propColor="#f6efd8", faces=[(c(30, 2), "worried")])], med(BAS[0], BAS[1], side=2.6, dist=10, h=4.8, ty=4.5, push=0.15), vfx=[BUSD(fog=False)])
S("inkRule", at(c(30, 3)), "bus", [P("basia", BAS[0], BAS[1], 0, "angryTalk", talk=True, clips=[("pointUp", c(30, 4))], prop="notebook", propColor="#f6efd8")], close(BAS[0], BAS[1], side=1.2, dist=7.6, h=5.2, ty=4.9, push=0.05), vfx=[BUSD(fog=False)])
S("rides", at(c(30, 9)), "bus", [P("basia", BAS[0], BAS[1], 0, "dotSmile", talk=True, clips=[("castForward", c(30, 9))], prop="notebook", propColor="#f6efd8")], med(BAS[0], BAS[1], side=-2.4, dist=10, h=4.6, ty=4.5, push=0.18), vfx=[BUSD(fog=False)])

# ================================================================ I. finał (31-38)
BELLY = lambda x, z, **k: SNOW(x, z, parts=("belly",), scarf=False, **k)
NF = lambda a, b: fr(b) - fr(a)
S("runBelly", at(c(31, 0)), "ulica", [P("kuba", -4.0, 2.0, None, "scream", clips=[("walk", -1000)], to=[-7.5, -2])], cam([-6, 3.6, 0], [2.0, 4.6, 12], push=0.0, to=[-1, 4.4, 10]), vfx=[OUTD(1, back=False, bus=False, snow=False, extra=SNOW(-11.2, -6.5, parts=("base",), scarf=False, face=False) + [sph([-4.0, 2.9, 3.4], 1.5, "#f6f9fd", to=[-7.5, 2.9, -0.6], f0=0, f1=NF(c(31, 0), c(31, 4)))])], dress=False)
S("head", at(c(31, 4)), "ulica", [P("wozny", -7.5, -2.0, None, "worried", clips=[("walk", -1000)], to=[-4.0, 2.0])], cam([-6, 4.0, 0], [1.0, 4.6, 11], push=0.0, to=[-3, 4.0, 10]), vfx=[OUTD(1, back=False, bus=False, snow=False, extra=SNOW(-11.2, -6.5, parts=("base",), scarf=False, face=False) + SNOW(-7.5, -0.4, parts=("head",), scarf=True, to=[3.5, 4.0], f0=0, f1=NF(c(31, 4), c(32, 0)), y0=-1.7, s=0.7))], dress=False)
S("door", at(c(32, 0)), "ulica", [], cam([2.2, 3.2, -4], [-6.0, 3.4, 6], push=0.15), vfx=[OUTD(1, back=False, extra=SNOW(-1.8, 1.5, s=0.45, to=[1.6, -1.2], f0=0, f1=60, y0=0.0))], crowds=FOLK(5))
sfx(c(32, 0), "pisk", at_=6, gain=-6)
S("zero", at(c(32, 5)), "ulica", [], cam([-9.2, 8.2, -13], [-3.5, 6.8, 5], push=0.15, whip=-6), vfx=[OUTD(0, bus=False, snow=False)], crowds=FOLK(6))
sfx(c(32, 5), "pop_b", at_=0, gain=-3); sfx(c(32, 5), "transition", at_=0, gain=-5)
S("silent", at(c(33, 0)), "ulica", [], cam([BELLX, 14, BELLZ], [-8, 6, 6], push=0.1), vfx=[OUTD(0, ring=False, bus=False, snow=False)])
S("leaves", at(c(33, 3)), "ulica", [], cam([-1.0, 3.6, -9], [-8, 4, 8], push=0.0, to=[-6, 4, 2]), vfx=[OUTD(0, ring=False, busto=[-12, -22], snow=False), EXH()], crowds=FOLK(7))
sfx(c(33, 3), "klakson", at_=2, gain=-3); sfx(c(33, 3), "silnik", at_=0, gain=-8)
BOLEK_SEAT = [*SNOW(-3.6, -5.4, s=0.62, y0=1.25, back=False)]
S("seatBolek", at(c(34, 0)), "bus", [P("basia", -1.0, -3.0, -40, "dotSmile", clips=[("castForward", c(34, 1))], prop="notebook", propColor="#f6efd8")], med(-2, -4, side=3, dist=9.5, h=4.6, ty=4.4, push=0.18), vfx=[BUSD(fog=False, extra=BOLEK_SEAT)])
sfx(c(34, 0), "gwizdek", at_=2, gain=-3)
S("openWin", at(c(34, 4)), "bus", [P("basia", -2.4, -2.8, -75, "dotSmile", clips=[("reachForward", c(34, 4))], prop="notebook", propColor="#f6efd8")], cam([-3.6, 5.0, -5.4], [-0.5, 4.8, 2.8], push=0.15), vfx=[BUSD(fog=False, extra=BOLEK_SEAT)], dress=False)
S("melt", at(c(34, 7)), "bus", [KUBA("angryFrown", x=-1.6, z=-5.0)], cam([-3.6, 5.4, -5.4], [-1.4, 5.2, 0.5], push=0.1), vfx=[BUSD(fog=False, extra=SNOW(-3.6, -5.4, s=0.62, y0=1.25, back=False, flutter=True))], dress=False)
S("mySeat", at(c(35)), "bus", [KUBA("angryFrown", x=-1.6, z=-5.0, faces=[(c(35, 2), "deadpan")])], cam([-2.6, 4.3, -5], [0.2, 4.6, 4.4], push=0.12), vfx=[BUSD(fog=False, extra=BOLEK_SEAT)])
S("reach", at(c(36, 0)), "bus", [KUBA("nervous", x=-1.6, z=-5.0, clips=[("reachForward", c(36, 0))])], cam([-2.6, 4.3, -5], [0.6, 4.7, 4.8], push=0.1), vfx=[BUSD(fog=False, extra=BOLEK_SEAT)])
S("headShake", at(c(36, 4)), "bus", [P("basia", BAS[0], BAS[1], 0, "deadpan", talk=True, prop="notebook", propColor="#f6efd8", faces=[(c(36, 6), "angryFrown")])], close(BAS[0], BAS[1], side=-1.2, dist=7.6, h=5.2, ty=4.9, push=0.05), vfx=[BUSD(fog=False)])
S("wag", at(c(36, 8)), "bus", [P("basia", BAS[0], BAS[1], 0, "angryTalk", talk=True, clips=[("pointUp", c(36, 8))], prop="notebook", propColor="#f6efd8")], med(BAS[0], BAS[1], side=2.0, dist=10, h=4.7, ty=4.5, push=0.15), vfx=[BUSD(fog=False)])
S("cold2", at(c(37, 0)), "bus", [KUBA("nervous", x=-1.6, z=-5.0, faces=[(c(37, 3), "worried")])], cam([-1.6, 3.3, -5], [-0.6, 3.6, 2.4], push=0.06), vfx=[BUSD(fog=False, extra=BOLEK_SEAT), BREATH(-1.6, 3.4, -4.1)])
S("chatter", at(c(37, 5)), "bus", [KUBA("nervous", x=-1.6, z=-5.0, faces=[(c(37, 6), "angryFrown")])], close(-1.6, -5, side=1.2, dist=7.2, h=4.4, ty=3.8, push=0.04, shake=[{"f0": 0, "f1": 70, "ampDeg": [0.12, 0.4], "mode": "alt"}]), vfx=[BUSD(fog=False, extra=BOLEK_SEAT), BREATH(-1.6, 3.4, -4.1)])
sfx(c(37, 5), "szczek", at_=0, gain=-4)
WINWALL = lambda x, z, ry=0: [box([x, 1.6, z], [9, 3.2, 0.4], "#f2b822"), box([x, 3.2, z + 0.05], [9.2, 0.3, 0.5], "#c8281e"), box([x, 6.6, z], [9, 3.2, 0.4], "#f2b822"), box([x - 3.2, 4.1, z], [2.6, 1.8, 0.4], "#f2b822"), box([x + 3.2, 4.1, z], [2.6, 1.8, 0.4], "#f2b822"), box([x, 4.1, z - 1.4], [9, 3.6, 0.3], "#4a3040")]
S("driveBy", at(c(38, 0)), "zmrok", [], cam([-6, 4.0, -4], [4, 4.6, 12], push=0.0, to=[-6, 4.6, 10]), vfx=[V(COMMON(0, False, False), BUS(2, -4.5, 90, to=[-26, 0], f0=0, f1=NF(c(38, 0), c(38, 4)) + 8), SNOW(2, -1.7, parts=("head",), s=0.62, y0=-0.75, flutter=True, to=[-26, 0], f0=0, f1=NF(c(38, 0), c(38, 4)) + 8))], dress=False, crowds=FOLK(8))
S("endClose", at(c(38, 4)), "zmrok", [], cam([0, 4.4, 0], [3.0, 4.6, 8.5], push=0.12), vfx=[V(COMMON(0, False, False), WINWALL(0, -1.4), SNOW(0, -0.5, parts=("head",), s=0.78, y0=-1.5, flutter=True))], dress=False)

# ================================================================ pętla końcowa: twarze, pary
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/dzwonek.wav", "width": 720, "height": 1280, "names": ["Kuba", "Antek", "Bolek", "Basia"], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
