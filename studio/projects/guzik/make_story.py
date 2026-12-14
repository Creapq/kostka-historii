"""story.json dla „Guzik, którego nikt nie rozumie”. Pomocnicze funkcje skopiowane z projektu echo.
usage: python projects/guzik/make_story.py   (z folderu studio)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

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
def cloud(x, z, kind="pillow", cue=None, appear=None, pour=None, vanish=None, **kw):
    base = {"pillow": dict(pos=[x, 7.3, z], size=3.0, dark=0.3), "barn": dict(pos=[x, 11.5, z - 1], size=15, dark=0.5, rain=0.6), "mid": dict(pos=[x, 9.5, z], size=7, dark=0.45)}[kind]
    v = {"type": "cloud", **base, **kw}
    if NIGHT[0]: v.setdefault("glow", 0.22)
    for k, w in (("appear", appear), ("pour", pour), ("vanish", vanish)):
        if w is not None: v[k] = fr(w) - fr(CUE[0])
    return v
SMOKE = "#2e2624"
def flames(spots, size=5.0, light=0):
    sz = min(size, 5.0) * 0.8
    return [{"type": "flame", "pos": list(s), "size": sz, "light": light} for s in spots] + \
           [{"type": "steam", "pos": [s[0], s[1] + sz * 1.6, s[2]], "count": 7, "spread": 3, "rise": 14, "size": 6, "color": SMOKE, "opacity": 0.42} for s in list(spots)[:4]]
EMBERS = lambda c=(0, 12, -14), n=320, size=0.16: {"type": "embers", "count": n, "box": [60, 30, 60], "centre": list(c), "size": size}
RAIN = lambda c=(0, 13, -4), n=2600: {"type": "rain", "count": n, "box": [44, 30, 34], "centre": list(c)}
STEAM = lambda pos, n=14, size=7, color="#e6e2de", op=0.35: {"type": "steam", "pos": list(pos), "count": n, "spread": 8, "rise": 9, "size": size, "color": color, "opacity": op}
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, cheer=0.0, z0=-70, z1=-14, mood="calm", walk=0.4, run=False):
    """the town behind the subject: a busy band where people walk both ways, a far band, a few bystanders at the side"""
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, 12, z1], 34, "water", 0, cheer, seed, **w), crowd([-8, z0, 12, z1], 26, "fire", 0, cheer, seed + 7, **w),
            crowd([-8, z0 - 70, 14, z0 - 4], 26, "water", 0, cheer, seed + 3, **w), crowd([7, z1 + 1, 13, z1 + 9], 5, "fire", -40, cheer, seed + 5, mood=mood)]
def SIDES(seed=1, mood="calm", walk=0.5, run=False, z0=-80, z1=-4):
    """people on both sides of a clear lane down the middle (x 0 to 4), for shots where someone travels along the street"""
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, -2.5, z1], 22, "water", 60, 0, seed, **w), crowd([6.5, z0, 13, z1], 22, "fire", -60, 0, seed + 4, **w)]

def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, **over):
    dress = over.pop('dress', True)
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

LN = [0, 15, 24, 33, 42, 48, 57, 65, 74, 84, 90, 96, 103, 110, 118, 126, 133, 140, 147, 154, 161, 169, 180, 189, 197, 203, 210, 217, 223, 231, 239, 245, 253, 260, 265, 270, 277, 282, 290, 298]

# ---------------------------------------------------------------- sceny (Guzik)
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#c99aa6", "density": 0.004},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.15}, "key": {"color": "#ffc4a4", "intensity": 2.5, "from": [0.45, 0.45, 0.8], "shadow": True}}}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "fog": {"color": "#4a3040", "density": 0.004},
           "lights": {"hemi": {"sky": "#9a7a90", "ground": "#3a2018", "intensity": 1.6}, "key": {"color": "#ffd8c8", "intensity": 2.9, "from": [0.35, 0.6, 0.8], "shadow": True}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.9, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.08, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.04, 0.99, 0.93], "gamma": 1, "vignette": 0}}
WARM_N = {"post": LATE_POST, "fog": {"color": "#8a5a50", "density": 0.003}, "lights": {"hemi": {"sky": "#e0b8a0", "ground": "#5a3a30", "intensity": 1.5}, "key": {"color": "#ffd8a8", "intensity": 2.8, "from": [0.4, 0.5, 0.8], "shadow": True}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.6}, "key": {"color": "#ffe0b0", "intensity": 2.6, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}
PLAZA_SHADOW = {"focus": [0, 0, -4], "extent": 30}
STREET_SHADOW = {"focus": [0, 0, -8], "extent": 44}
SCENES = {
    "plaza":  dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow=PLAZA_SHADOW),
    "plazaN": dict(set="tabletPlaza", setParams=SIGN_AWAY, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow=PLAZA_SHADOW),
    "plazaW": dict(set="tabletPlaza", setParams=SIGN_AWAY, look="NIGHT_EMBER", lookOverrides=WARM_N, shadow=PLAZA_SHADOW),
    "street": dict(set="fireStreet", setParams={"houses": {"lit": 0.5}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow=STREET_SHADOW),
    "streetN": dict(set="fireStreet", setParams={"houses": {"lit": 0.8}, "flames": False}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow=STREET_SHADOW),
    "kitchen": dict(set="kitchen", setParams={"chairs": []}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
}

BX, BZ = 0, -3          # guzik
def LAMP(x, z, h=7.5): return [dict(shape="cyl", pos=[x, h / 2, z], size=[0.18, h], color="#2e2a34"), dict(shape="box", pos=[x, h + 0.5, z], size=[0.9, 1.0, 0.9], color="#ffd890", glow=0.8), dict(shape="box", pos=[x, h + 1.15, z], size=[1.3, 0.25, 1.3], color="#2e2a34")]
def BARREL(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
def BENCH(x, z, rot=0): return [dict(shape="box", pos=[x, 1.1, z], size=[3.6, 0.25, 1.1], color="#7a5632", rotY=rot), dict(shape="box", pos=[x, 1.9, z - 0.5], size=[3.6, 0.9, 0.2], color="#7a5632", rotY=rot)]
def BAKERY(x=-13.5, z=-15, yaw=18):
    r = dict(rotY=yaw); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    P = lambda dx, dy, dz: [x + dx * c + dz * s, dy, z - dx * s + dz * c]
    return [dict(shape="box", pos=P(0, 3.5, 0), size=[10, 7, 6], color="#e8d2a8", **r), dict(shape="box", pos=P(0, 7.4, 0), size=[10.6, 0.8, 6.6], color="#a8503a", **r),
            dict(shape="box", pos=P(0, 5.6, 3.4), size=[10.2, 0.4, 3.2], color="#f08fb4", rotX=-12, **r), dict(shape="box", pos=P(-2.2, 2.4, 3.01), size=[2.6, 4.2, 0.2], color="#5a3a26", **r),
            dict(shape="box", pos=P(2.6, 3.2, 3.01), size=[3.2, 2.2, 0.2], color="#ffdca0", glow=0.9, **r), dict(shape="plate", pos=P(0, 6.5, 3.1), size=[6.4, 1.3, 0.3], color="#8a5a3a", text="PIEKARNIA", bg="#f6e8c8", ink="#8a3a2a", **r),
            dict(shape="box", pos=P(2.6, 2.0, 3.4), size=[3.4, 0.4, 1.0], color="#7a5632", **r), dict(shape="box", pos=P(1.8, 2.45, 3.4), size=[1.0, 0.5, 0.6], color="#d8a050", **r), dict(shape="box", pos=P(3.4, 2.45, 3.4), size=[1.0, 0.5, 0.6], color="#c88a3a", **r)]
def PAVE(): return [dict(shape="cyl", pos=[BX, 0.03, BZ], size=[7.5, 0.06], color="#8a8392"), dict(shape="cyl", pos=[BX, 0.05, BZ], size=[5.6, 0.06], color="#a39cad"), dict(shape="cyl", pos=[BX, 0.07, BZ], size=[3.6, 0.06], color="#8f8898")]
def TOWER(x=-11.5, z=-26, k=1.0, amp=0.0, period=40, phase=0, hour8=True, tilt=0):
    """wieża zegarowa; amp > 0 = kołysze się wokół podstawy"""
    pv = dict(pivot=[x, 0, z]); w = dict(wobble={"axis": "z", "amp": amp, "period": period, "phase": phase}) if amp else {}
    kw = {**pv, **w, "rotZ": tilt}
    def it(shape, pos, size, color, **o): return dict(shape=shape, pos=[x + (pos[0]) * k, pos[1] * k, z + pos[2] * k], size=[v * k for v in size], color=color, **{**kw, **o})
    items = [it("box", [0, 10, 0], [5, 20, 5], "#b8a58c"), it("box", [0, 20.3, 0], [5.8, 0.7, 5.8], "#7a6a58"), it("box", [0, 7, 0], [5.4, 0.5, 5.4], "#8a7a66"),
             it("cyl", [0, 24, 0], [0.1, 6.4, 4.3], "#a03a2a"), it("box", [0, 22.6, 0], [4.2, 3.6, 4.2], "#c8b498"),
             it("cyl", [0, 15.5, 2.55], [2.2, 0.35], "#f4f0e0", mrotX=90), it("box", [0, 16.4, 2.8], [0.26, 1.7, 0.12], "#22201c"),
             it("box", [-0.5, 15.2, 2.85], [0.3, 1.4, 0.12], "#22201c", mrotZ=60 if hour8 else 0), it("box", [0, 12.2, 2.55], [1.2, 2.4, 0.2], "#4a3a2e"), it("box", [0, 22.8, 2.2], [1.2, 1.8, 0.2], "#4a3a2e")]
    return items
CRACK_PATHS = [[(0.2, -3), (-1.5, -7), (-3.6, -10), (-4.2, -15), (-8, -19)], [(0.4, -3), (2, -6), (5, -8), (7, -13), (6.5, -20)], [(0, -2.6), (1.4, 1), (0.6, 4.5), (2.2, 8)]]
def CRACK(level):
    """czarna szczelina w bruku od guzika; level 1 cienka, 2 szersza, 3 szeroka z żarem"""
    if level <= 0: return []
    n = {1: 2, 2: 3, 3: 4}[level]; wd = {1: 0.35, 2: 0.7, 3: 1.2}[level]; out = []
    for pi, path in enumerate(CRACK_PATHS):
        for k in range(min(n, len(path) - 1) + (1 if pi == 0 else 0)):
            if k >= len(path) - 1: break
            (x0, z0), (x1, z1) = path[k], path[k + 1]; L = math.hypot(x1 - x0, z1 - z0)
            out.append(dict(shape="box", pos=[(x0 + x1) / 2, 0.1, (z0 + z1) / 2], size=[wd, 0.08, L + 0.3], color="#0a0810", rotY=math.degrees(math.atan2(x1 - x0, z1 - z0))))
            if level >= 3: out.append(dict(shape="box", pos=[(x0 + x1) / 2, 0.13, (z0 + z1) / 2], size=[wd * 0.4, 0.05, L + 0.3], color="#ff9040", glow=0.9, rotY=math.degrees(math.atan2(x1 - x0, z1 - z0))))
    return out
def BUTTON(press=None, glow=0.0):
    red = dict(shape="cyl", pos=[BX, 0.42, BZ], size=[1.15, 0.5], color="#d02a2a", glow=glow)
    if press: red.update(to=[BX, 0.26, BZ], f0=press, f1=press + 3)
    return [dict(shape="cyl", pos=[BX, 0.15, BZ], size=[1.75, 0.3], color="#4a4650"), red]
PX_, PZ_ = 3.3, -0.4
def PLATE(text="PROSZĘ", dust=0.6, x=PX_, z=PZ_, y=0.8):
    return [dict(shape="cyl", pos=[x, y / 2, z - 0.2], size=[0.16, y], color="#3a3640"), dict(shape="plate", pos=[x, y + 0.5, z], size=[2.8, 1.4, 0.22], color="#5a5048", text=text, dust=dust, rotX=-38, rotY=-22)]
def TRAP(open_f=None, x=3.6, z=-6.5, opened=False):
    lid = dict(shape="box", pos=[x, 0.2, z], size=[3.4, 0.3, 3.4], color="#6a4a30", pivot=[x, 0.3, z - 1.7])
    if opened: lid.update(rotX=-105)
    elif open_f is not None: lid.update(rotX1=-105, f0=open_f, f1=open_f + 40)
    return [dict(shape="box", pos=[x, 0.04, z], size=[3.6, 0.08, 3.6], color="#3a2a1c"), dict(shape="box", pos=[x, 0.1, z], size=[3.0, 0.05, 3.0], color="#ffd070", glow=1.6 if (opened or open_f is not None) else 0.0), lid]
def SUIT(x, z, col, rot=0, bread=False):
    it = [dict(shape="box", pos=[x, 1.2, z], size=[1.6, 2.2, 0.9], color=col, rotY=rot), dict(shape="box", pos=[x, 2.5, z], size=[0.7, 0.35, 0.12], color="#2a2a2e", rotY=rot), dict(shape="box", pos=[x, 0.15, z], size=[1.2, 0.3, 0.7], color="#222", rotY=rot)]
    if bread: it += [dict(shape="box", pos=[x - 0.35, 2.55, z], size=[0.9, 0.4, 0.5], color="#d8a050", rotY=rot), dict(shape="box", pos=[x + 0.4, 2.5, z + 0.1], size=[0.9, 0.35, 0.5], color="#c88a3a", rotY=rot)]
    return it
def BUSSTOP(x, z): return [dict(shape="cyl", pos=[x, 3.5, z], size=[0.15, 7], color="#4a4a52"), dict(shape="plate", pos=[x, 6.6, z + 0.2], size=[2.6, 1.3, 0.2], color="#2a4a8a", text="AUTOBUS", bg="#2a56b0", ink="#ffffff"), dict(shape="box", pos=[x + 2.2, 0.9, z], size=[3.2, 0.2, 1.1], color="#7a5632")]
BRIEFCASE = lambda x, y, z, rot=0: [dict(shape="box", pos=[x, y, z], size=[1.5, 1.1, 0.4], color="#7a4a26", rotY=rot), dict(shape="box", pos=[x, y + 0.65, z], size=[0.6, 0.15, 0.2], color="#2a1a10", rotY=rot)]
def SCARF(x, y, z, yaw=0): return [dict(shape="box", pos=[x, y, z + 0.75], size=[1.7, 0.5, 0.5], color="#f2c230", rotY=yaw), dict(shape="box", pos=[x + 0.5, y - 1.4, z + 0.95], size=[0.5, 2.8, 0.15], color="#f2c230", rotY=yaw)]
CAT = lambda x, z, yaw=0, **kw: {"type": "cat", "pos": [x, z], "yaw": yaw, **kw}
def MEDAL(x, y, z): return [dict(shape="cyl", pos=[x, y, z], size=[0.9, 0.16], color="#f2c230", mrotX=90), dict(shape="cyl", pos=[x, y, z + 0.1], size=[0.55, 0.16], color="#e8a020", mrotX=90), dict(shape="box", pos=[x - 0.35, y + 1.1, z], size=[0.4, 1.5, 0.08], color="#d83a34", rotZ=18), dict(shape="box", pos=[x + 0.35, y + 1.1, z], size=[0.4, 1.5, 0.08], color="#3a64d8", rotZ=-18)]
def CRATE(x, z, rot=0): return [dict(shape="box", pos=[x, 0.8, z], size=[2.4, 1.6, 1.6], color="#8a6a48", rotY=rot), dict(shape="box", pos=[x, 1.65, z], size=[2.6, 0.12, 1.8], color="#6a4a30", rotY=rot)]
PLAZA_DRESS = BAKERY() + LAMP(-10.5, -6) + LAMP(9.5, -9) + LAMP(-13, 2) + BARREL(8.5, -13) + BARREL(9.8, -13.6) + BENCH(10, -6, -18) + PAVE() + CRATE(6.5, 0.5, 20) + \
    [dict(shape="box", pos=[12, 3.5, -22], size=[8, 7, 6], color="#d8bca0", rotY=-12), dict(shape="box", pos=[12, 7.4, -22], size=[8.6, 0.8, 6.6], color="#7a4038", rotY=-12), dict(shape="box", pos=[16.5, 4.5, -14], size=[6, 9, 5], color="#c8a88a", rotY=14), dict(shape="box", pos=[16.5, 9.3, -14], size=[6.5, 1.0, 5.5], color="#6a3a34", rotY=14)]
STREET_DRESS = LAMP(-7.5, -6) + LAMP(8.5, -20) + LAMP(-7.5, -34) + BARREL(-8.2, -3) + BARREL(9, -12) + CRATE(9.6, -5.5, 10) + BENCH(-8.5, -16, 80)
SC = [dict(shape="box", pos=[-14.6, 8, -2.4], size=[0.25, 4.6, 1.3], color="#c0443a"), dict(shape="box", pos=[-14.6, 8, -8.6], size=[0.25, 4.6, 1.3], color="#c0443a"), dict(shape="box", pos=[-14.6, 10.3, -5.5], size=[0.3, 0.35, 7.6], color="#6a4a30"),
      dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"), dict(shape="cyl", pos=[-2, 10.6, -5], size=[0.05, 2.6], color="#2a2420"), dict(shape="cyl", pos=[-2, 9.1, -5], size=[0.35, 0.7, 1.0], color="#e8b83a", glow=0.6)]
def KDISHES():
    it = []
    for k in range(9):
        z = -9.2 + k * 1.7
        for dx in (-0.8, 0.8): it += [dict(shape="cyl", pos=[-6.4 + dx, 3.2, z], size=[0.5, 0.08], color="#f6f2ea"), dict(shape="box", pos=[-6.4 + dx * 1.5, 3.2, z], size=[0.08, 0.05, 0.7], color="#b8bcc4")]
        if k % 2 == 0: it += [dict(shape="cyl", pos=[-6.4, 3.4, z + 0.8], size=[0.12, 0.7], color="#f4ecd8"), dict(shape="cyl", pos=[-6.4, 3.84, z + 0.8], size=[0.07, 0.16], color="#ffd060", glow=1.6)]
    it += [dict(shape="cyl", pos=[-6.4, 3.75, -3.2], size=[1.05, 1.2, 0.9], color="#b8bcc4"), dict(shape="cyl", pos=[-6.4, 4.4, -3.2], size=[1.1, 0.12], color="#d8b060"), dict(shape="cyl", pos=[-6.4, 3.4, 2.4], size=[0.7, 0.8], color="#4a7a9a"), dict(shape="box", pos=[-6.4, 3.4, -7], size=[1.4, 0.7, 0.9], color="#d8a050")]
    return it
DRESS = {"plaza": PLAZA_DRESS, "plazaN": PLAZA_DRESS, "plazaW": PLAZA_DRESS, "street": STREET_DRESS, "streetN": STREET_DRESS, "kitchen": SC + KDISHES()}

def PCROWD(seed=1, mood="calm", cheer=0.0, n=22, walk=0.0):
    kw = dict(mood=mood, walk=walk, walkDir=90, bothWays=True) if walk else dict(mood=mood)
    return [crowd([-17, -11, -7.5, 1], n, "water", 25, cheer, seed, **kw), crowd([7.5, -11, 17, 1], n, "fire", -25, cheer, seed + 4, **kw)]
def PARADE(seed=1, mood="calm", walk=0.5, run=False, z0=-60, z1=-6):
    """ludzie idą po całej ulicy, w obie strony"""
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, 12, z1], 30, "water", 0, 0, seed, **w), crowd([-8, z0 - 40, 12, z1 - 20], 26, "fire", 0, 0, seed + 3, **w)]
W_ = lambda n, k=0: LN[n - 1] + k          # n-te zdanie skryptu (1-40), k-te słowo w nim

# ---------------------------------------------------------------- dźwięk i wspólne elementy
def PLC(tower=None, crack=0, press=None, plate=("PROSZĘ", 0.6), trap=None, extra=(), glow=0.0, hour8=True):
    """guzik, tabliczka, wieża i szczelina: wspólne rekwizyty placu"""
    it = BUTTON(press, glow) + (PLATE(*plate) if plate else []) + CRACK(crack) + list(extra)
    t = tower or {}
    it += TOWER(hour8=hour8, **t)
    if trap == "open": it += TRAP(opened=True)
    elif trap is not None: it += TRAP(open_f=trap)
    return props(*it)
F, B, PK, ST = "franek", "burmistrz", "piekarka", "staruszek"
FX, PX = -1.8, 1.8
def fn(word_start, word_end): return fr(word_end) - fr(word_start)
MANUAL_SFX = {
    0: [{"type": "transition", "at": 0}, {"type": "whoosh_air", "at": 0, "gain": -4}], 9: [{"type": "pop_soft_in", "at": 0, "gain": -5}],
    15: [{"type": "clock_tick", "at": 0, "dur": "shot", "gain": -4}], 19: [{"type": "pop_soft", "at": 6, "gain": -6}],
    24: [{"type": "whoosh_quick", "at": 6}], 29: [{"type": "pop_b", "at": 0, "gain": -6}],
    33: [{"type": "click", "word": 36}], 42: [{"type": "pop_soft_in", "at": 4, "gain": -6}], 57: [{"type": "loading_soft", "at": 0, "dur": "shot", "gain": -8}],
    65: [{"type": "click", "word": 67, "gain": -2}], 70: [{"type": "pop_c", "at": 3, "gain": -6}], 74: [{"type": "pop_soft", "at": 3, "gain": -6}],
    84: [{"type": "loading_soft", "at": 0, "dur": "shot", "gain": -9}], 90: [{"type": "bell_pop", "at": 4, "gain": -4}, {"type": "riser", "at": 4, "lead": 1.84, "gain": -6}],
    103: [{"type": "bell_pop", "at": 6, "gain": -4}, {"type": "bell_pop", "at": 18, "gain": -8}], 110: [{"type": "hit", "at": 4}],
    115: [{"type": "camera_shutter", "at": 0, "gain": -2}], 118: [{"type": "riser_fear", "at": 0, "gain": -4}, {"type": "hit", "word": 121}],
    123: [{"type": "riser_burst", "at": 0, "gain": -6}], 126: [{"type": "hit", "word": 129}, {"type": "hit", "word": 130}],
    133: [{"type": "whoosh_short", "at": 0, "gain": -4}], 140: [{"type": "click", "word": 142}, {"type": "click", "word": 146}],
    147: [{"type": "hit", "at": 0}, {"type": "riser_burst", "at": 0, "gain": -8}], 154: [{"type": "whoosh_air", "at": 0, "gain": -4}],
    161: [{"type": "transition", "at": 0, "gain": -5}], 169: [{"type": "pop_b", "at": 6, "gain": -6}], 175: [{"type": "loading_soft", "at": 0, "dur": "shot", "gain": -8}],
    180: [{"type": "riser_fear", "at": 0, "gain": -6}], 189: [{"type": "whoosh_air", "at": 0, "gain": -4}], 197: [{"type": "click", "at": 4}, {"type": "pop_soft", "at": 6, "gain": -6}],
    203: [{"type": "hit", "word": 203}, {"type": "hit", "word": 204}], 210: [{"type": "whoosh_quick", "at": 6}, {"type": "pop_c", "at": 14, "gain": -6}],
    217: [{"type": "bell_pop", "at": 0, "gain": -3}], 223: [{"type": "pop_soft", "word": 227, "gain": -6}, {"type": "pop_soft_in", "word": 229, "gain": -6}],
    231: [{"type": "whoosh_quick", "at": 4}], 236: [{"type": "click", "at": 4}], 239: [{"type": "riser_burst", "at": 0, "lead": 2.3, "gain": -4}],
    245: [{"type": "transition", "at": 0, "gain": -5}], 253: [{"type": "riser", "at": 0, "gain": -4}], 260: [{"type": "pop_b", "at": 8, "gain": -6}],
    265: [{"type": "hit", "word": 268, "gain": -4}], 270: [{"type": "bell_pop", "word": 275, "gain": -4}], 277: [{"type": "whoosh_air", "word": 280}],
    282: [{"type": "transition", "at": 0, "gain": -5}, {"type": "loading_anim", "at": 0, "dur": "shot", "gain": -6}], 290: [{"type": "bell_pop", "word": 295}],
    298: [{"type": "pop_c", "at": 6, "gain": -6}, {"type": "pop_b", "at": 22, "gain": -6}], 303: [{"type": "bell_pop", "at": 4, "gain": -4}],
}

# ================================================================ A. guzik i przepis (1-8)
S("plac", at(0), "plaza", [A(F, FX, -3, 25, "deadpan", talk=False, blink=False)], cam([-1, 3.6, -7], [6, 7, 20], push=0.18, whip=-8), vfx=[PLC()], crowds=PCROWD(1))
S("chrapie", at(9), "plaza", [A(F, FX, -3, 20, "deadpan", faces=[(W_(1, 13), "scream")], talk=False, blink=False)], cam([FX, 4.8, -3], [FX + 3.2, 4.4, 9.5], push=0.15), vfx=[PLC(), STEAM((FX, 6.3, -3), 4, 1.3, "#ffffff", 0.5)], crowds=PCROWD(1))
S("zegar", at(15), "plaza", [], cam([-11.5, 13, -26], [13, 6, 11], push=0.3), vfx=[PLC(tower={"x": -11.5, "z": -26})], crowds=PCROWD(2))
S("kolejka", at(19), "plaza", [A(PK, 1.6, -3, -20, "bigHappy", talk=False, clips=[("shrugOut", 22)]), A(F, -1.8, -3, 25, "blank", talk=False, clips=[("shrugOut", 21)])], med(0, -3, dist=14.5, push=0.2), vfx=[PLC()], crowds=PCROWD(2, "stunned"))
S("kurz", at(24), "plaza", [], cam([PX_, 1.6, PZ_], [PX_ + 1.2, 4.6, PZ_ + 6.2], push=0.1), vfx=[PLC(plate=("", 1.0)), STEAM((0, 2.4, -0.5), 6, 2.4, "#c8b890", 0.45)], crowds=PCROWD(3))
S("proszę", at(29), "plaza", [], cam([PX_, 1.5, PZ_], [PX_ + 0.5, 3.2, PZ_ + 5.2], push=0.12), vfx=[PLC(plate=("PROSZĘ", 0.45))], crowds=PCROWD(3), dress=False)
S("piekarka", at(33), "plaza", [A(PK, 1.6, -2.6, -25, "dotSmile", talk=False, clips=[("shrugOut", W_(4, 2))])], med(1.6, -2.6, dist=13, push=0.2, whip=5), vfx=[PLC(press=fn(33, 36)), props(dict(shape="box", pos=[0.9, 3.3, -1.7], size=[1.6, 0.55, 0.75], color="#d8a050", rotY=20, rotZ=-8), dict(shape="box", pos=[0.9, 3.6, -1.7], size=[1.2, 0.3, 0.6], color="#e8b868", rotY=20, rotZ=-8))], crowds=PCROWD(3))
S("pytam", at(42), "plaza", [A(F, FX, -3, 40, "neutralTalk", talk=False, clips=[("handUpQuick", W_(5, 3))]), A(PK, PX, -3, -30, "dotSmile", talk=False)], med(0, -3, dist=14.5, push=0.2), vfx=[PLC()], crowds=PCROWD(4))
S("zawsze", at(48), "plaza", [A(PK, 0.4, -2.6, -5, "happyArcs", talk=False, clips=[("pointUp", W_(6, 2))])], close(0.4, -2.6, push=0.1), vfx=[PLC()], crowds=PCROWD(4))
S("kolejka2", at(57), "plaza", [A(F, FX + 1.0, -2, 15, "blank", talk=False, clips=[("shrugOut", W_(7, 3))])], cam([-3, 5, -10], [4, 5.5, 13], push=0.25), vfx=[PLC()], crowds=[crowd([-9, -15, -3, -6], 14, "water", 40, 0, 31, mood="stunned"), crowd([-12, -14, -9, -4], 10, "fire", 60, 0, 32, mood="calm"), crowd([7.5, -11, 17, 1], 16, "fire", -25, 0, 33, mood="stunned")])
S("kot", at(65), "plaza", [], cam([0, 2.0, -3], [3.2, 3.6, 12.5], push=0.06), vfx=[PLC(press=fn(65, 67) + 4), CAT(-5.5, -3, 90, pose="walk", to=[5.5, -3], f0=0, f1=fn(65, 74))], crowds=PCROWD(5))
S("kotziewa", at(70), "plaza", [], cam([1.2, 1.9, -3], [3.0, 3.2, 8.2], push=0.04), vfx=[PLC(), CAT(1.5, -3, 20, pose="yawn", yawnAt=fn(70, 72))], crowds=PCROWD(5))
S("burmistrz", at(74), "plaza", [A(B, 0.2, -3, 0, "angryTalk", talk=False, clips=[("shrugOut", W_(9, 5))])], med(0.2, -3, dist=12.5, push=0.2), vfx=[PLC(extra=SCARF(0.2, 4.3, -3)), props(dict(shape="box", pos=[0.2, 0.5, -2.9], size=[2.6, 1.0, 1.6], color="#8a6a48"))], crowds=PCROWD(6, "worried"))
S("buty", at(84), "plaza", [], wide(0, -6, side=4, dist=22, h=11, ty=3, push=0.2), vfx=[PLC()], crowds=[crowd([-9, -9, 9, 1], 40, "water", 0, 0, 41, mood="stunned"), crowd([-9, -10, 9, -3], 26, "fire", 0, 0, 42, mood="worried")])

# ================================================================ B. zasnął (9-14)
S("dumny", at(90), "plaza", [A(F, 0, -3.5, 0, "bigHappy", talk=False, clips=[("cheerLoop", W_(11, 2))])], close(0, -3.5, push=0.1), vfx=[PLC(extra=[])], crowds=PCROWD(7, "cheer", 0.3), sound="whoosh")
S("zasypia", at(96), "plazaN", [A(F, 0, -3.5, 0, "blank", faces=[(W_(12, 4), "deadpan")], talk=False, blink=False)], close(0, -3.5, push=0.05), vfx=[PLC()], crowds=PCROWD(8, "calm"))
S("sen", at(103), "plazaN", [A(F, 0, -3.5, 0, "deadpan", talk=False, blink=False)], cam([0, 5.4, -3.5], [2.4, 4.0, 9.5], push=0.12), vfx=[PLC(), {"type": "cloud", "pos": [-0.2, 9.4, -3.5], "size": 3.0, "dark": 0.1, "rain": 0}, props(*MEDAL(-0.2, 8.6, -1.0))], crowds=PCROWD(8, "calm"))
S("gong", at(110), "plazaN", [], cam([-11.5, 13, -26], [13, 6, 11], push=0.3), vfx=[PLC(tower={"x": -11.5, "z": -26, "amp": 0.4, "period": 60})])
S("budzi", at(115), "plazaN", [A(F, 0.5, -3.5, 0, "hollowShock", talk=False, clips=[("armsUp", W_(14, 6))])], close(0.5, -3.5, push=0.1), vfx=[PLC()], crowds=PCROWD(9, "calm"))

# ================================================================ C. trzęsienie (15-20)
S("drzy", at(118), "plazaN", [A(F, 0, -3.5, 0, "scream", talk=False)], wide(0, -8, side=7, dist=30, h=7, push=0.15, shake=RUMBLE(0, 90)), vfx=[PLC(crack=1, tower={"x": -11.5, "z": -26, "amp": 1.5, "period": 14}), STEAM((0, 1, -10), 8, 8, "#b8b0a8", 0.35)], crowds=PCROWD(10, "worried"))
S("wieza", at(123), "plazaN", [], cam([-11.5, 11, -26], [14, 4, 11], push=0.2, shake=RUMBLE(0, 80)), vfx=[PLC(crack=1, tower={"x": -11.5, "z": -26, "amp": 5, "period": 22})])
S("lup", at(126), "plazaN", [A(F, 0, -3.5, 0, "hollowShock", faces=[(W_(16, 4), "worried")], talk=False)], close(0, -3.5, push=0.1, shake=RUMBLE(0, 95)), vfx=[PLC(crack=2, tower={"x": -11.5, "z": -26, "amp": 3, "period": 15}), STEAM((0, 1, -4), 6, 3, "#b8b0a8", 0.3)])
S("burmistrz_bieg", at(133), "plazaN", [A(B, -9, -2, 70, "scream", talk=False, clips=[("runLeaning", -1000)], to=[-0.5, -2])], cam([-1.5, 4.2, -2], [4, 4.5, 11], push=0.1, shake=RUMBLE(0, 90)), vfx=[PLC(crack=2, tower={"x": -11.5, "z": -26, "amp": 3, "period": 15}, extra=SCARF(-1.5, 4.3, -2, 70)), STEAM((0, 1, -4), 5, 3, "#b8b0a8", 0.3)], crowds=PCROWD(11, "panic"))
S("teczka", at(140), "plazaN", [A(B, -1.4, -2.6, 25, "angryTalk", talk=False, clips=[("reachForward", W_(18, 1)), ("reachForward", W_(18, 4))])], med(-0.5, -3, dist=11.5, push=0.2, shake=IMPACT(0)), vfx=[PLC(crack=2, press=fn(140, 142), tower={"x": -11.5, "z": -26, "amp": 3, "period": 15}), props(*BRIEFCASE(0.2, 3.1, -1.8, 25))], crowds=PCROWD(11, "panic"))
S("szerzej", at(147), "plazaN", [A(B, -1.8, -2.6, 25, "scream", talk=False, clips=[HELD("armsUp")])], wide(0, -8, side=6, dist=26, h=12, push=0.2, shake=IMPACT(0)), vfx=[PLC(crack=3, tower={"x": -11.5, "z": -26, "amp": 6, "period": 18}, glow=0.3), STEAM((0, 1.5, -8), 14, 8, "#b8b0a8", 0.4)], crowds=PCROWD(12, "panic", walk=0.6), sound="hit")
S("krzyczy", at(154), "plazaN", [A(B, -0.4, -2.6, 10, "scream", talk=False, clips=[("pointUp", W_(20, 3))])], close(-0.4, -2.6, push=0.1, shake=RUMBLE(0, 70)), vfx=[PLC(crack=3, tower={"x": -11.5, "z": -26, "amp": 5, "period": 17}), STEAM((0, 1.5, -6), 8, 5, "#b8b0a8", 0.35)])

# ================================================================ D. miasto ucieka (21-23)
S("walizki", at(161), "street", [], cam([2, 5, -36], [6, 6, -16], push=0.2, shake=RUMBLE(0, 130)), vfx=[props(*(TOWER(x=2, z=-120, k=2.4, amp=3, period=18) + SUIT(-4, -14, "#c8382c", 20) + SUIT(5, -22, "#2f8f83", -10) + SUIT(-2, -30, "#e8b83a", 5) + SUIT(7, -10, "#6a4a9a", 30)))], crowds=PARADE(1, "panic", 0.5), sound="whoosh")
S("autobus", at(169), "street", [A(PK, 1.5, -6, -15, "dotSmile", talk=False)], med(1.5, -6, dist=13, push=0.2, shake=RUMBLE(0, 80)), vfx=[props(*(BUSSTOP(-3.5, -5) + SUIT(0.2, -6.4, "#c8382c", 15, True) + SUIT(3.4, -6.4, "#e8b83a", -10, True) + TOWER(x=2, z=-120, k=2.4, amp=3, period=18)))], crowds=PARADE(2, "panic", 0.5, z0=-70, z1=-18))
S("czeka", at(175), "street", [A(PK, 0, -6, 0, "happyArcs", talk=False, clips=[("shrugOut", W_(22, 8))])], close(0, -6, push=0.1, shake=RUMBLE(0, 70)), vfx=[props(*(BUSSTOP(-3.5, -5) + SUIT(2.3, -5.4, "#c8382c", 15, True) + SUIT(-2.2, -5.4, "#e8b83a", -10, True)))], crowds=PARADE(2, "panic", 0.5, z0=-70, z1=-18))
S("dachy", at(180), "streetN", [], cam([0, 6, -40], [6, 30, 8], push=0.15, shake=RUMBLE(0, 130)), vfx=[props(*TOWER(x=3, z=-100, k=2.0, amp=4, period=16))], crowds=PARADE(3, "panic", 0.4, z0=-80, z1=-10))

# ================================================================ E. Franek wraca (24-31)
S("wraca", at(189), "streetN", [A(F, 2.5, -40, None, "scream", clips=[("runLeaning", -1000)], to=[2.5, -18], talk=False)], track([2.5, 4.7, -40], [-1.5, 4.4, -27], [0, 0, 22], push=0.0, shake=RUMBLE(0, 100)), crowds=[crowd([-8, -80, -2.5, -4], 22, "water", 0, 0, 51, mood="panic", walk=0.6, walkDir=180, run=True), crowd([6.5, -80, 13, -4], 22, "fire", 0, 0, 52, mood="panic", walk=0.6, walkDir=180, run=True)])
S("kladzie", at(197), "plazaN", [A(F, 0, -3.1, 0, "angryTalk", talk=False, clips=[("castUpBoth", W_(25, 1))])], cam([0, 1.8, -3], [0, 3.0, 9.5], push=0.1, shake=RUMBLE(0, 70)), vfx=[PLC(crack=3, tower={"x": -11.5, "z": -26, "amp": 3, "period": 17})])
S("brzuch", at(203), "plazaN", [A(F, 0, -3.1, 0, "nervous", faces=[(W_(26, 5), "scream")], talk=False, clips=[HELD("castUpBoth")])], close(0, -3.1, push=0.05, shake=IMPACT(0)), vfx=[PLC(crack=3, tower={"x": -11.5, "z": -26, "amp": 3, "period": 17})])
S("ociera", at(210), "plazaN", [A(F, 1.9, -0.5, 35, "disgust", talk=False, clips=[("reachForward", W_(27, 1))])], cam([2.6, 3.2, -0.5], [4.4, 3.8, 7.8], push=0.1), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.9)), STEAM((0, 2.0, -0.6), 8, 2.6, "#c8b890", 0.5)])
S("napis", at(217), "plazaN", [], cam([PX_, 1.6, PZ_], [PX_ + 0.6, 3.0, PZ_ + 5.6], push=0.1), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0))], dress=False)
S("kroki", at(223), "plazaN", [A(F, 0, -2.5, 20, "dotSmile", faces=[(W_(29, 5), "happyArcs")], talk=False)], close(0, -2.5, push=0.06), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), crack=3, tower={"x": -11.5, "z": -26, "amp": 1, "period": 30})])
S("palec", at(231), "plazaN", [A(B, -2.0, -2.6, 25, "angryTalk", talk=False, clips=[("pointUp", W_(30, 1))]), A(F, 1.0, -3.0, -10, "worried", talk=False)], med(0, -3, dist=14.5, push=0.2), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), crack=3, tower={"x": -11.5, "z": -26, "amp": 2, "period": 17}), props(*SCARF(-2.0, 4.3, -2.6, 25))])
S("zaslania", at(236), "plazaN", [A(F, 0.4, -2.4, 0, "worried", talk=False, clips=[("castUpBoth", W_(30, 7))]), A(B, -2.3, -4.2, 35, "angryTalk", talk=False)], med(0, -3, dist=14, push=0.2, shake=RUMBLE(0, 40)), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), crack=3, tower={"x": -11.5, "z": -26, "amp": 2, "period": 17})])
S("krzyk", at(239), "plazaN", [A(F, 0, -3.1, 0, "scream", talk=True, clips=[("castUpBoth", W_(31, 2))])], cam([0, 4.8, -3], [0, 1.9, 9.5], push=0.15), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), crack=3, tower={"x": -11.5, "z": -26, "amp": 2, "period": 17})])

# ================================================================ F. staruszek (32-37)
S("cisza", at(245), "streetN", [], cam([2, 5, -36], [6, 6, -16], push=0.12), vfx=[props(*(TOWER(x=2, z=-120, k=2.4, amp=2, period=22) + SUIT(-4, -14, "#c8382c", 20) + SUIT(5, -22, "#2f8f83", -10) + SUIT(-2, -30, "#e8b83a", 5)))], crowds=[crowd([-8, -50, 12, -6], 40, "water", 0, 0, 61, mood="stunned", walk=0), crowd([-8, -80, 12, -30], 30, "fire", 0, 0, 62, mood="stunned", walk=0)])
S("klapa", at(253), "plazaW", [], cam([3.6, 1.2, -6.5], [6.8, 4.0, 5.6], push=0.1), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), trap=fn(253, 253) + 20, glow=0.0), STEAM((3.6, 0.5, -6.5), 10, 3, "#ffe6b0", 0.45)])
S("wychodzi", at(260), "plazaW", [A(ST, 3.6, -6.5, 0, "worried", talk=False, clips=[("shrugOut", W_(34, 3))])], med(3.0, -5.5, dist=12, push=0.2), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), trap="open", glow=0.0), STEAM((3.6, 0.5, -6.5), 10, 3, "#ffe6b0", 0.45)])
S("sto_lat", at(265), "plazaW", [A(ST, 2.6, -5, -10, "angryTalk", talk=False, clips=[("handUpQuick", W_(35, 1))])], close(2.6, -5, push=0.1), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), trap="open")])
S("dzwonicie", at(270), "plazaW", [A(ST, 2.2, -4, -25, "angryTalk", talk=False, clips=[("pointUp", W_(36, 3))]), A(B, -1.8, -3.5, 30, "nervous", talk=False)], med(0, -4, dist=14, push=0.2), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), trap="open")])
S("nizej", at(277), "plazaW", [A(ST, 2.4, -4.5, -5, "worried", talk=False, clips=[("presentPlate", W_(37, 3))])], med(2.4, -4.5, dist=12, push=0.2, whip=-6), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), trap="open")])

# ================================================================ G. kolacja (38-40)
S("stol", at(282), "kitchen", [], cam([-6.4, 4.2, -3], [-1.5, 8.5, 12], push=0.25, to=[-3.5, 6.0, 7.5]), vfx=[STEAM((-6.4, 4.4, -3.2), 8, 1.6, "#ffffff", 0.4)], crowds=[])
S("dzwonek", at(290), "plazaW", [A(F, 0.4, -2.2, 0, "laugh", talk=False, clips=[("cheerLoop", W_(39, 5))])], cam([0.4, 3.6, -2.2], [2.6, 4.4, 8.6], push=0.15), vfx=[PLC(plate=("DZWONEK|PROSZĘ CZEKAĆ", 0.0), trap="open", press=fn(290, 295))])
S("kolacja", at(298), "kitchen", [A(ST, -2.6, -5.5, 25, "happyArcs", talk=False, clips=[("presentPlate", W_(40, 2))]), A(PK, -2.8, -1.0, 15, "bigHappy", talk=False, clips=[("cheerLoop", W_(40, 3))])], cam([-4.5, 4.3, -3], [1.5, 6.0, 10.5], push=0.15), crowds=[crowd([-5.5, -9, -1, 4], 14, "water", 90, 0.3, 71, mood="cheer"), crowd([-9, -9, -7.5, 4], 8, "fire", 90, 0.3, 72, mood="cheer")])
S("final", at(303), "kitchen", [A(F, -3.2, -3, 15, "laugh", talk=False, clips=[("cheerLoop", W_(40, 5))])], cam([-3.2, 4.7, -3], [-0.8, 5.0, 5.6], push=0.1), crowds=[crowd([-9, -9, -7.5, 4], 8, "fire", 90, 0.3, 72, mood="cheer")])

for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/guzik.wav", "width": 720, "height": 1280, "names": ["Franek", "Franka", "Franku", "PROSZĘ", "DZWONEK"], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
