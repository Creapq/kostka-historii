"""story.json dla „Zagadka narodzin: Newton”. Pomocnicze funkcje skopiowane z projektu echo.
usage: python projects/newton/make_story.py   (z folderu studio)"""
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

LN = [0, 18, 27, 37, 48, 57, 68, 76, 85, 94, 105, 114, 128, 137, 147, 155, 158, 169, 176]
W_ = lambda n, k=0: LN[n - 1] + k
def fn(a, b): return fr(b) - fr(a)

# ---------------------------------------------------------------- światło i miejsca
SNOW_G = {"dark": "#9aa6bc", "light": "#eef2fa", "straw": "#ffffff", "strawCount": 0, "repeat": 30}
GRASS_G = {"dark": "#3f7a32", "light": "#7cb84a", "straw": "#a8d060", "strawCount": 500, "repeat": 30}
FAR = {"z": -170, "count": 14, "spanX": 300, "wall": "#5a4a44", "roof": "#3a3a48", "window": "#ffd9a0", "windowGain": 2.2, "lit": 0.4, "seed": 5, "height": [7, 11]}
WINTER_NIGHT = {"sky": {"top": "#0c1430", "horizon": "#2e3c6a", "gradientHeight": 0.5, "haze": "#3a4a78", "hazeHeight": 0.05, "cloudLight": "#5a6a9a", "cloudDark": "#1a2244", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 7},
                "fog": {"color": "#2a3660", "density": 0.012},
                "lights": {"hemi": {"sky": "#8a9ad8", "ground": "#3a4060", "intensity": 1.5}, "key": {"color": "#c8d8ff", "intensity": 1.8, "from": [0.4, 0.7, 0.6], "shadow": True}},
                "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.55, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.4, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0.02], "gain": [0.95, 0.98, 1.08], "gamma": 1, "vignette": 0}}}
STORM = {**WINTER_NIGHT, "fog": {"color": "#4a5680", "density": 0.03}}
WAR = {**WINTER_NIGHT, "sky": {**WINTER_NIGHT["sky"], "horizon": "#8a3a2a", "haze": "#a04a30"}, "fog": {"color": "#3a2a40", "density": 0.008}}
DAWN = {"sky": {"top": "#6a88c8", "horizon": "#ffc8a0", "gradientHeight": 0.45, "haze": "#ffd8b8", "hazeHeight": 0.06, "cloudLight": "#ffe8d8", "cloudDark": "#b890a8", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#e8c8c0", "density": 0.006},
        "lights": {"hemi": {"sky": "#f0d8e0", "ground": "#8a90a8", "intensity": 1.6}, "key": {"color": "#ffd0a0", "intensity": 2.4, "from": [0.7, 0.3, 0.5], "shadow": True}}}
SUMMER = {"sky": {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5},
          "fog": {"color": "#cfe0f0", "density": 0.004},
          "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#5a7a3a", "intensity": 1.4}, "key": {"color": "#fff2d8", "intensity": 2.8, "from": [0.5, 0.8, 0.6], "shadow": True}}}
HEARTH = {"fog": {"color": "#3a2418", "density": 0.002},
          "lights": {"hemi": {"sky": "#d8a878", "ground": "#4a2a1a", "intensity": 1.3}, "key": {"color": "#ffb070", "intensity": 2.8, "from": [0.6, 0.45, 0.7], "shadow": True}},
          "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.5, "radius": 0.8, "threshold": 0.88}, "ao": {"radius": 1.2, "intensity": 1.2}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.08, 0.98, 0.88], "gamma": 1, "vignette": 0}}}
HEARTH_DAWN = {**HEARTH, "lights": {"hemi": {"sky": "#f0d8c8", "ground": "#6a4a3a", "intensity": 1.6}, "key": {"color": "#ffd8b0", "intensity": 2.6, "from": [-0.7, 0.5, 0.5], "shadow": True}}}
ROOM = {"width": 24, "depth": 18, "height": 10, "wall": "#9a8a78", "wallDark": "#7a6a58", "mortar": "#5a4a3c", "brickRows": 14, "brickRepeat": 4,
        "tile": "#6a4a30", "tileDark": "#4a3220", "tileBand": [7.6, 8.2], "stoneBand": [0, 1.6], "stone": "#6a6460", "stoneDark": "#4a4440",
        "floor": "#8a6a48", "floorDark": "#6a4e34", "ceiling": "#4a3626", "window": {"z": -3, "width": 4, "y0": 4.5, "y1": 8, "glow": 0.35, "sky": "#2a3a6a"}, "table": None, "chairs": []}
ROOM_DAWN = {**ROOM, "window": {**ROOM["window"], "glow": 0.9, "sky": "#ffd8b8"}}
SNOW_SET = {"ground": SNOW_G, "houses": FAR}
SCENES = {
    "zima":   dict(set="nightField", setParams=SNOW_SET, look="NIGHT_EMBER", lookOverrides=WINTER_NIGHT, shadow={"focus": [2, 0, -8], "extent": 34}),
    "burza":  dict(set="nightField", setParams=SNOW_SET, look="NIGHT_EMBER", lookOverrides=STORM, shadow={"focus": [2, 0, -8], "extent": 34}),
    "wojna":  dict(set="nightField", setParams={"ground": SNOW_G, "houses": {**FAR, "lit": 0.9, "window": "#ff8a40"}}, look="NIGHT_EMBER", lookOverrides=WAR, shadow={"focus": [0, 0, -20], "extent": 40}),
    "swit":   dict(set="nightField", setParams=SNOW_SET, look="DAY_COOL", lookOverrides=DAWN, shadow={"focus": [2, 0, -8], "extent": 34}),
    "lato":   dict(set="nightField", setParams={"ground": GRASS_G, "houses": {**FAR, "wall": "#d8c8a8", "roof": "#a8503a", "lit": 0}}, look="DAY_SUN", lookOverrides=SUMMER, shadow={"focus": [4, 0, -4], "extent": 30}),
    "izba":   dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=HEARTH, shadow={"focus": [0, 2, -3], "extent": 22}),
    "izbaS":  dict(set="kitchen", setParams=ROOM_DAWN, look="INTERIOR_NEUTRAL", lookOverrides=HEARTH_DAWN, shadow={"focus": [0, 2, -3], "extent": 22}),
}

# ---------------------------------------------------------------- rekwizyty
TX, TZ = 9.0, -5.0           # jabłoń
def HOUSE(x=-3, z=-16, lit=True, snow=True):
    win = "#ffc870" if lit else "#2a2a34"
    it = [dict(shape="box", pos=[x, 3.5, z], size=[14, 7, 9], color="#8a8480"), dict(shape="box", pos=[x, 0.4, z], size=[14.4, 0.8, 9.4], color="#5a5450"),
          dict(shape="box", pos=[x, 8.6, z - 2.4], size=[15.4, 0.7, 6.2], color="#5a4030", rotX=-38), dict(shape="box", pos=[x, 8.6, z + 2.4], size=[15.4, 0.7, 6.2], color="#5a4030", rotX=38),
          dict(shape="box", pos=[x + 4.5, 10.5, z - 1], size=[1.6, 4, 1.6], color="#6a6460"),
          dict(shape="box", pos=[x - 3.5, 3.8, z + 4.55], size=[2.4, 2.4, 0.2], color=win, glow=1.2 if lit else 0), dict(shape="box", pos=[x + 3.5, 3.8, z + 4.55], size=[2.4, 2.4, 0.2], color=win, glow=1.2 if lit else 0),
          dict(shape="box", pos=[x, 2.4, z + 4.55], size=[2.2, 4.8, 0.2], color="#4a3020")]
    if snow: it += [dict(shape="box", pos=[x, 8.95, z - 2.4], size=[15.6, 0.25, 6.2], color="#f2f6ff", rotX=-38), dict(shape="box", pos=[x, 8.95, z + 2.4], size=[15.6, 0.25, 6.2], color="#f2f6ff", rotX=38)]
    return it
APPLE_Y = 9.0
def TREE(x=TX, z=TZ, summer=False, apple=True, wob=None, fall=None):
    """jabłoń: pień zwężający się ku górze, korzenie, konary z gałązkami; zimą gołe gałęzie z czapami śniegu"""
    BARK, BARK2, SNOWC = "#5a3e28", "#4a321f", "#f2f6ff"
    it = [dict(shape="box", pos=[x, 1.4, z], size=[1.5, 2.8, 1.5], color=BARK2), dict(shape="box", pos=[x + 0.05, 4.0, z], size=[1.2, 2.6, 1.2], color=BARK),
          dict(shape="box", pos=[x + 0.15, 6.2, z], size=[0.95, 2.0, 0.95], color=BARK2)]
    it += [dict(shape="box", pos=[x + dx, 0.35, z + dz], size=[w, 0.7, d], color=BARK2, rotY=ry) for dx, dz, w, d, ry in ((1.1, 0.2, 1.4, 0.6, 15), (-1.0, -0.3, 1.3, 0.6, -20), (0.1, 1.0, 0.6, 1.3, 10), (-0.2, -1.0, 0.6, 1.2, 0))]
    def limb(x0, y0, z0, L, ang, th=0.5, rotY=0, c=BARK):   # konar wychodzący z punktu pod kątem ang (stopnie od pionu, + = w prawo)
        r = math.radians(ang); cx, cy = x0 + math.sin(r) * L / 2, y0 + math.cos(r) * L / 2
        out = [dict(shape="box", pos=[cx, cy, z0], size=[th, L, th], color=c, rotZ=-ang, rotY=rotY)]
        if not summer: out.append(dict(shape="box", pos=[cx, cy + th * 0.55 / max(0.3, math.sin(abs(r)) + 0.3), z0], size=[th * 1.15, L * 0.8, th * 0.6], color=SNOWC, rotZ=-ang, rotY=rotY) if abs(ang) > 35 else dict(shape="box", pos=[x0 + math.sin(r) * L, y0 + math.cos(r) * L + th * 0.4, z0], size=[th * 1.4, 0.25, th * 1.4], color=SNOWC))
        return out, (x0 + math.sin(r) * L, y0 + math.cos(r) * L)
    tips = []
    for x0, y0, L, ang, th in ((x + 0.3, 6.6, 4.4, 52, 0.55), (x - 0.2, 6.2, 4.0, -55, 0.55), (x + 0.15, 7.0, 3.6, 8, 0.6), (x + 0.4, 5.2, 3.0, 70, 0.45), (x - 0.4, 5.6, 2.8, -72, 0.45)):
        o, tip = limb(x0, y0, z, L, ang, th); it += o; tips.append((tip, ang, th))
    for (tx, ty), ang, th in tips:              # gałązki na końcach konarów (w rozwidlenie)
        for d in (-30, 28):
            o, _ = limb(tx, ty, z + (0.3 if d > 0 else -0.3), 1.8, ang + d, th * 0.55, c=BARK2); it += o
    if summer: it += [dict(shape="box", pos=[x, 10.6, z], size=[8, 4.4, 6], color="#3f8a3a"), dict(shape="box", pos=[x + 1, 12.6, z - 0.5], size=[5, 2.4, 4], color="#4a9a40"), dict(shape="box", pos=[x - 2.5, 9.6, z + 1.5], size=[3.5, 2.4, 3], color="#367a30"),
                      dict(shape="box", pos=[x + 3.2, 9.4, z], size=[3, 2.2, 3.4], color="#3f8a3a")]
    else: it += [dict(shape="box", pos=[x, 0.25, z], size=[4.5, 0.5, 4], color="#e8eef8")]
    if summer: it += [dict(shape="box", pos=[x + dx, y, z + 3.05], size=[0.5, 0.5, 0.5], color="#d82a2a") for dx, y in ((-2, 10), (1.5, 11.5), (2.8, 9.4), (-0.5, 12.4))]
    if apple:
        ax = x + 2.6; stem = dict(shape="box", pos=[ax, APPLE_Y + 0.55, z], size=[0.12, 1.2, 0.12], color="#4a3020", pivot=[ax, APPLE_Y + 1.15, z])
        ap = dict(shape="box", pos=[ax, APPLE_Y - 0.3, z], size=[0.75, 0.75, 0.75], color="#d82a2a", pivot=[ax, APPLE_Y + 1.15, z])
        if wob: stem["wobble"] = ap["wobble"] = {"axis": "z", "amp": wob, "period": 34}
        if fall is not None: ap.update(to=[ax, 6.3, z + 0.3], f0=fall, f1=fall + 9); ap.pop("pivot")
        it += [stem, ap]
    return it
def FENCE(z=1.5, x0=-14, x1=16):
    it = [dict(shape="box", pos=[(x0 + x1) / 2, 1.6, z], size=[x1 - x0, 0.35, 0.3], color="#6a4a30"), dict(shape="box", pos=[(x0 + x1) / 2, 2.8, z], size=[x1 - x0, 0.35, 0.3], color="#6a4a30")]
    it += [dict(shape="box", pos=[x, 1.7, z], size=[0.45, 3.4, 0.45], color="#5a3e28") for x in range(int(x0), int(x1) + 1, 3)]
    it += [dict(shape="box", pos=[(x0 + x1) / 2, 3.05, z], size=[x1 - x0, 0.18, 0.4], color="#f2f6ff")]
    return it
def DRIFTS(): return [dict(shape="box", pos=[x, 0.3, z], size=[w, 0.6, d], color="#e8eef8") for x, z, w, d in ((-12, -4, 6, 4), (14, -10, 7, 5), (4, 4, 5, 3), (-6, 6, 4, 3), (18, 2, 6, 4))]
CANDLE = lambda x, y, z, out=None: [dict(shape="cyl", pos=[x, y + 0.06, z], size=[0.38, 0.12], color="#b08a3a"), dict(shape="cyl", pos=[x, y + 0.18, z], size=[0.14, 0.2], color="#b08a3a"), dict(shape="cyl", pos=[x, y + 0.68, z], size=[0.16, 0.8], color="#f4ecd8"),
                                    dict(shape="box", pos=[x, y + 1.23, z], size=[0.14, 0.3, 0.14], color="#ffc860", glow=2.0, **({"to": [x, y + 0.78, z], "f0": out, "f1": out + 4} if out is not None else {}))]
def FIREPLACE(x=4, z=-8.4):
    return [dict(shape="box", pos=[x, 2.4, z], size=[6, 4.8, 1.6], color="#6a6460"), dict(shape="box", pos=[x, 1.6, z + 0.5], size=[3.6, 2.6, 0.9], color="#1a1210"),
            dict(shape="box", pos=[x, 0.8, z + 0.6], size=[2.6, 0.9, 0.7], color="#ff8a30", glow=1.6), dict(shape="box", pos=[x, 4.9, z + 0.3], size=[6.6, 0.4, 2.0], color="#4a3220"),
            dict(shape="box", pos=[x, 7.5, z], size=[3, 5, 1.2], color="#6a6460")]
def BED(x=-7.5, z=-5.5): return [dict(shape="box", pos=[x, 1.0, z], size=[4.4, 2.0, 7], color="#5a3e28"), dict(shape="box", pos=[x, 2.2, z + 0.6], size=[4.2, 0.6, 5.6], color="#e8e2d4"), dict(shape="box", pos=[x, 2.4, z - 2.8], size=[3.2, 0.8, 1.2], color="#f6f2ea"), dict(shape="box", pos=[x, 2.4, z - 4.0], size=[4.4, 3.4, 0.4], color="#4a3020")]
def CHAIR(x=-2, z=-7, hat=True):
    it = [dict(shape="box", pos=[x, 1.6, z], size=[2.2, 0.3, 2.2], color="#6a4a30"), dict(shape="box", pos=[x, 3.4, z - 1], size=[2.2, 3.6, 0.3], color="#6a4a30")] + \
         [dict(shape="box", pos=[x + dx, 0.8, z + dz], size=[0.3, 1.6, 0.3], color="#5a3e28") for dx in (-0.9, 0.9) for dz in (-0.9, 0.9)]
    if hat: it += [dict(shape="cyl", pos=[x, 1.85, z + 0.2], size=[1.0, 0.15], color="#2a2420"), dict(shape="cyl", pos=[x, 2.3, z + 0.2], size=[0.6, 0.8, 0.65], color="#2a2420")]
    return it
def TABLE(x=5, z=-2, cloth=True):
    W_, D_, H_ = 5.4, 3.2, 2.6
    it = [dict(shape="box", pos=[x, H_ - 0.2, z], size=[W_, 0.4, D_], color="#7a5432"), dict(shape="box", pos=[x, H_ - 0.55, z], size=[W_ - 0.6, 0.35, D_ - 0.6], color="#5e3f24")]
    it += [dict(shape="box", pos=[x + dx, (H_ - 0.4) / 2, z + dz], size=[0.45, H_ - 0.4, 0.45], color="#5e3f24") for dx in (-W_ / 2 + 0.45, W_ / 2 - 0.45) for dz in (-D_ / 2 + 0.45, D_ / 2 - 0.45)]
    it += [dict(shape="box", pos=[x, 0.55, z], size=[W_ - 1.0, 0.25, 0.3], color="#5e3f24")]
    if cloth: it += [dict(shape="box", pos=[x, H_ + 0.03, z], size=[W_ * 0.55, 0.06, D_ + 0.3], color="#efe6d2"), dict(shape="box", pos=[x, H_ - 0.35, z + D_ / 2 + 0.16], size=[W_ * 0.55, 0.75, 0.05], color="#efe6d2"),
                     dict(shape="box", pos=[x, H_ - 0.35, z - D_ / 2 - 0.16], size=[W_ * 0.55, 0.75, 0.05], color="#efe6d2")]
    it += [dict(shape="cyl", pos=[x - 1.6, H_ + 0.1, z + 0.6], size=[0.7, 0.12], color="#c8c0b0"), dict(shape="box", pos=[x - 1.6, H_ + 0.35, z + 0.6], size=[0.9, 0.4, 0.6], color="#b8803a"),
           dict(shape="cyl", pos=[x + 1.9, H_ + 0.35, z + 0.7], size=[0.3, 0.6, 0.26], color="#8a6a50")]
    return it
def JUG(x, y, z): return [dict(shape="cyl", pos=[x, y + 1.1, z], size=[0.75, 2.2, 0.9], color="#c8a070"), dict(shape="cyl", pos=[x, y + 2.3, z], size=[0.55, 0.3, 0.7], color="#b08a5a"), dict(shape="box", pos=[x + 0.95, y + 1.3, z], size=[0.25, 1.3, 0.3], color="#b08a5a")]
def BUCKET(x, y, z, to=None, f1=None):
    mv = (lambda dy: {"to": [to[0], to[1] + dy, to[2]], "f0": 0, "f1": f1}) if to else (lambda dy: {})
    return [dict(shape="cyl", pos=[x, y, z], size=[0.6, 1.0, 0.45], color="#8a8a92", **mv(0)), dict(shape="box", pos=[x, y + 0.85, z], size=[0.35, 0.3, 0.35], color="#f0f0f0", **mv(0.85))]
def CRADLE(x=-1.5, z=-1.5): return [dict(shape="box", pos=[x, 1.2, z], size=[2.4, 1.2, 1.5], color="#7a5632"), dict(shape="box", pos=[x, 1.85, z], size=[2.1, 0.2, 1.2], color="#f6f2ea")]
COLLAR = lambda x, y, z: [dict(shape="cyl", pos=[x, y, z], size=[0.55, 0.35], color="#e8dcc0", mrotX=90)]
LANTERN = lambda x, y, z: [dict(shape="box", pos=[x, y, z], size=[0.6, 0.8, 0.6], color="#ffd070", glow=1.4)]
SIGN = lambda: [dict(shape="cyl", pos=[TX - 4.2, 1.6, TZ + 2.2], size=[0.18, 3.2], color="#5a3e28"), dict(shape="plate", pos=[TX - 4.2, 3.7, TZ + 2.25], size=[3.8, 1.2, 0.25], color="#6a4a30", text="ISAAC NEWTON", bg="#f2e6c8", ink="#5a2a1a")]

DRESS = {"zima": HOUSE() + DRIFTS() + FENCE(), "burza": HOUSE() + DRIFTS() + FENCE(), "swit": HOUSE() + DRIFTS() + FENCE(),
         "lato": HOUSE(lit=False, snow=False) + FENCE(z=1.5) [:3],
         "izba": FIREPLACE() + BED() + TABLE() + CANDLE(4, 2.66, -1.6) + CANDLE(5.6, 2.66, -2.4) + CANDLE(2.2, 5.1, -8),
         "izbaS": FIREPLACE() + BED() + TABLE() + CANDLE(4, 2.66, -1.6) + CRADLE(-1.5, 2)}
DRESS["lato"] = HOUSE(lit=False, snow=False)
SNOW = lambda n=900, c=(0, 12, -4), **kw: {"type": "snow", "count": n, "centre": list(c), "box": [60, 26, 46], **kw}
FIRE = lambda x, z: {"type": "flame", "pos": [x, 0.4, z + 0.6], "size": 1.4, "light": 6}
HFIRE = FIRE(4, -8.4)
MANUAL_SFX = {
    0: [{"type": "transition", "at": 0}, {"type": "whoosh_air", "at": 0, "gain": -4}],
    48: [{"type": "whoosh_air", "at": 0, "gain": -3}], 57: [{"type": "riser_fear", "at": 0, "gain": -5}], 65: [{"type": "hit", "at": 0, "gain": -4}],
    80: [{"type": "clock_tick", "at": 0, "dur": "shot", "gain": -3}], 85: [{"type": "pop_b", "at": 6, "gain": -5}],
    114: [{"type": "loading_soft", "at": 0, "dur": "shot", "gain": -8}], 133: [{"type": "clock_tick", "at": 0, "dur": "shot", "gain": -4}],
    151: [{"type": "riser", "at": 0, "gain": -6}], 155: [{"type": "bell_pop", "at": 2, "gain": -3}], 156: [{"type": "riser_burst", "at": 0, "gain": -6}],
    176: [{"type": "riser", "at": 0, "gain": -5}], 181: [{"type": "bell_pop", "at": 0, "gain": -2}],
}
M, AK, S1, S2, BB, IS = "matka", "akuszerka", "sasiadka", "sasiadka2", "maluch", "isaac"
BABY = lambda x, z, yaw=90, face="eyesClosedTalk", lift=3.9, pitch=90, **kw: A(BB, x, z, yaw, face, talk=False, blink=False, scale=0.34, lift=lift, pitch=pitch, contactShadow=0, **kw)
HOLD = lambda cue_word=None: [("presentPlate", -1000)]
def held(mx, mz, myaw=0):
    """dziecko w ramionach postaci stojącej w (mx, mz) zwróconej o myaw"""
    r = math.radians(myaw); f, rt = (math.sin(r), math.cos(r)), (math.cos(r), -math.sin(r))
    return mx + f[0] * 1.7 + rt[0] * 0.95, mz + f[1] * 1.7 + rt[1] * 0.95

# ================================================================ 1-4 zima, wojna, wdowa
S("noc", at(0), "zima", [], wide(-3, -14, side=-6, dist=34, h=9, ty=5, push=0.25), vfx=[SNOW(), props(*TREE())])
S("okno", at(W_(1, 10)), "zima", [], cam([-5, 4.5, -11.5], [1, 5.5, 7], push=0.2), vfx=[SNOW(500, (-4, 8, -6)), props(*TREE())])
S("fotel", at(18), "izba", [A(M, 1.2, -4.5, -35, "worried", talk=False, clips=[("rest", 0)])], cam([-0.4, 3.6, -5.6], [5, 5.0, 6], push=0.2), vfx=[HFIRE, props(*CHAIR(-2, -6.5))])
S("pusty", at(W_(2, 5)), "izba", [], cam([-2, 2.4, -6.5], [-0.6, 4.0, -1.0], push=0.1), vfx=[HFIRE, props(*CHAIR(-2, -6.5), *CANDLE(0.2, 0, -5.4))], dress=True)
S("wojna", at(27), "wojna", [], wide(0, -60, side=3, dist=60, h=8, ty=6, push=0.2), vfx=[{"type": "embers", "count": 260, "box": [120, 30, 80], "centre": [0, 10, -110], "size": 0.3}] + [FIRE(x, -120) for x in (-30, -8, 15, 40)] + [SNOW(500)])
S("burza", at(W_(3, 4)), "burza", [], wide(-3, -14, side=8, dist=26, h=7, ty=5, push=0.2, shake=RUMBLE(0, 60)), vfx=[SNOW(2600, speed=0.35, wind=0.9, size=0.16), props(*TREE(wob=2))])
S("sad", at(37), "zima", [A(M, -4, -9, 20, "worried", talk=False)], cam([2, 5, -10], [-2, 5.5, 12], push=0.2), vfx=[SNOW(700), props(*TREE())])
S("jablon", at(W_(4, 7)), "zima", [], cam([TX, 8, TZ], [TX - 5, 6, TZ + 14], push=0.25), vfx=[SNOW(700), props(*TREE(wob=3))])

# ================================================================ 5-8 noc porodu
S("swiece", at(48), "izba", [], cam([4.8, 3.2, -2], [6.5, 4.2, 3.5], push=0.08), vfx=[HFIRE, props(*TABLE(5, -2), *CANDLE(4.2, 2.66, -2.6, out=fn(48, W_(5, 5))), *CANDLE(5.4, 2.66, -1.6, out=fn(48, W_(5, 7)) + 3))], dress=False, lookOverrides={"lights": {**HEARTH["lights"], "key": {**HEARTH["lights"]["key"], "intensity": 1.6}}})
S("wiatr", at(W_(5, 4)), "burza", [], cam([-3, 4, -11.5], [3, 5, 2], push=0.25, shake=RUMBLE(0, 40)), vfx=[SNOW(2400, speed=0.35, wind=1.2, size=0.16), props(*TREE(wob=4))])
S("wczesnie", at(57), "izba", [A(M, 0, -4, 0, "hollowShock", talk=False, clips=[("armsUp", W_(6, 3))])], close(0, -4, push=0.1), vfx=[HFIRE])
S("duzo", at(W_(6, 8)), "izba", [A(M, 0, -4, 0, "scream", talk=False, clips=[HELD("armsUp")]), A(AK, -3.2, -3.0, 30, "hollowShock", talk=False)], med(-1, -4, dist=13, push=0.25, whip=-5, shake=IMPACT(0)), vfx=[HFIRE])
S("woda", at(68), "izba", [A(S1, -10, 2, 90, "worried", talk=False, clips=[("runLeaning", -1000)], to=[3, 2]), A(S2, 10, 4, -90, "nervous", talk=False, clips=[("runLeaning", -1000)], to=[-4, 4])],
  med(0, 1, dist=16, h=5, push=0.1), vfx=[HFIRE, props(*BUCKET(-9.3, 2.6, 3, to=(3.7, 2.6, 3), f1=fn(68, 76)), *BUCKET(9.3, 2.6, 5, to=(-3.3, 2.6, 5), f1=fn(68, 76)))])
S("glowy", at(W_(7, 5)), "izba", [A(S1, -1.4, -2, 20, "worried", faces=[(W_(7, 6), "nervous")], talk=False, clips=[("shrugOut", W_(7, 5))]), A(S2, 1.6, -2.4, -20, "nervous", faces=[(W_(7, 7), "worried")], talk=False, clips=[("shrugOut", W_(7, 6))])], med(0, -2, dist=12.5, push=0.2), vfx=[HFIRE])

# ================================================================ 8-10 maluch
hx, hz = held(-1, -3, 10)
S("urodzil", at(76), "izba", [A(AK, -1, -3, 10, "worried", talk=False, clips=HOLD()), BABY(hx, hz, 100)], close(-0.6, -2.6, push=0.08, ty=4.2), vfx=[HFIRE])
S("cisza", at(W_(8, 4)), "izba", [A(AK, -1, -3, 10, "blank", talk=False, clips=HOLD()), BABY(hx, hz, 100), A(M, -7.5, -2.6, 0, "worried", talk=False, lift=3.0, pitch=90), A(S1, 3.5, -2, -40, "blank", talk=False), A(S2, 5.5, -4.5, -50, "blank", talk=False)],
  cam([-1, 4, -4], [3, 6.5, 13], push=0.2), vfx=[HFIRE])
S("dzbanek", at(85), "izba", [BABY(5.0, -1.6, 90, "blank", lift=3.05)], cam([4.6, 3.4, -1.8], [7.5, 5.6, 4.5], push=0.06), vfx=[HFIRE, props(*TABLE(5, -2, cloth=False), *JUG(6.0, 2.66, -2.4))], dress=False, setParams={**ROOM}, lookOverrides=HEARTH)
S("glowka", at(94), "izba", [BABY(-0.55, -1.5, 90, "blank", lift=2.15)], cam([-1.5, 2.3, -1.5], [0.8, 4.6, 3.0], push=0.05), vfx=[HFIRE, props(*CRADLE(-1.5, -1.5))])
S("szyje", at(W_(10, 5)), "izba", [A(AK, 0.8, -1.5, -60, "dotSmile", talk=False, clips=[("reachForward", W_(10, 6))]), BABY(-0.55, -1.5, 90, "dotSmile", lift=2.15)],
  cam([-0.4, 3.0, -1.5], [1.5, 5.0, 6.5], push=0.15), vfx=[HFIRE, props(*CRADLE(-1.5, -1.5), dict(shape="box", pos=[-2.15, 2.05, -1.5], size=[0.7, 0.35, 1.0], color="#e8dcc0"))])

# ================================================================ 11-12 sąsiadki na płocie
S("droga", at(105), "zima", [A(S1, -12, 4.5, 90, "worried", talk=False, clips=[("walk", -1000)], to=[-3, 4.5]), A(S2, -14, 6, 90, "nervous", talk=False, clips=[("walk", -1000)], to=[-5, 6])],
  cam([-6, 4, 5], [2, 5.5, 20], push=0.1), vfx=[SNOW(1200), props(*LANTERN(-11.2, 3.3, 5.1))])
S("plot", at(114), "zima", [A(S1, -2, 3.4, 20, "smug", talk=False, lift=1.3), A(S2, 1.4, 3.4, -20, "deadpan", talk=False, lift=1.3)], med(-0.3, 3.4, dist=12, h=5.4, ty=5.0, push=0.2), vfx=[SNOW(900)])
S("pocosie", at(W_(12, 3)), "zima", [A(S1, -2, 3.4, 20, "smug", talk=True, lift=1.3, clips=[("shrugOut", W_(12, 4))])], close(-2, 3.4, push=0.08, ty=6.0, h=6.0), vfx=[SNOW(700)])
S("nie_dozyje", at(W_(12, 7)), "zima", [A(S2, 1.4, 3.4, -20, "deadpan", talk=True, lift=1.3, clips=[("handUpQuick", W_(12, 8))])], close(1.4, 3.4, push=0.08, ty=6.0, h=6.0), vfx=[SNOW(700)])

# ================================================================ 13-14 matka czuwa, jabłko
mx_, mz_ = held(0, -3.5, 0)
S("przytula", at(128), "izba", [A(M, 0, -3.5, 0, "dotSmile", talk=False, clips=HOLD()), BABY(mx_, mz_, 90)], close(0.2, -3.2, push=0.06, ty=4.3), vfx=[HFIRE])
S("czuwa", at(W_(13, 5)), "izba", [A(M, 0, -3.5, 10, "deadpan", talk=False, blink=False, clips=HOLD()), BABY(*held(0, -3.5, 10), 100)], cam([0, 4, -3.5], [-4, 5.5, 9], push=0.15), vfx=[HFIRE, props(*CANDLE(-3, 0, -1.5))])
S("galaz", at(137), "zima", [], cam([TX + 1, 8, TZ], [TX - 4, 7, TZ + 13], push=0.2), vfx=[SNOW(800), props(*TREE(wob=5))])
S("jablko", at(W_(14, 5)), "zima", [], cam([TX + 2.6, APPLE_Y - 0.2, TZ], [TX + 1.6, APPLE_Y + 0.6, TZ + 5.2], push=0.04), vfx=[SNOW(400, (TX, 9, TZ), box=[16, 14, 12]), props(*TREE(wob=7))], dress=False)

# ================================================================ 15-16 świt
S("swit", at(147), "swit", [], wide(-3, -14, side=-8, dist=30, h=8, ty=5, push=0.25), vfx=[SNOW(250, speed=0.03), props(*TREE())])
S("oczy", at(W_(15, 2)), "izbaS", [A(M, 0, -3.5, 0, "worried", faces=[(W_(15, 6), "bigHappy")], talk=False, clips=HOLD()), BABY(mx_, mz_, 90, "eyesClosedTalk", faces=[(W_(15, 3), "blank"), (W_(15, 6), "scream")])],
  cam([mx_ - 0.9, 4.0, mz_], [mx_ + 0.4, 5.6, mz_ + 4.2], push=0.04), vfx=[HFIRE])
S("przezyl", at(155), "izbaS", [A(M, 0, -3.5, 0, "laugh", talk=False, clips=HOLD()), BABY(mx_, mz_, 90, "scream"), A(AK, -3.4, -2.5, 30, "bigHappy", talk=False, clips=[("cheerLoop", 0)])], med(-1.2, -3.2, dist=13, push=0.25, whip=4), vfx=[HFIRE])

# ================================================================ 17-19 jabłko spada, odkrycie
S("lata", at(158), "lato", [A(IS, TX - 1.5, TZ + 2.2, 15, "dotSmile", talk=False)], wide(TX - 2, TZ, side=-6, dist=24, h=7, ty=5, push=0.25), vfx=[props(*TREE(summer=True, apple=False))])
S("spada", at(W_(17, 7)), "lato", [A(IS, TX + 2.6, TZ + 0.3, 0, "dotSmile", faces=[(W_(17, 9), "hollowShock")], talk=False, clips=[("armsUp", W_(17, 9))])],
  cam([TX + 2.6, 6.6, TZ + 0.3], [TX + 4.6, 6.0, TZ + 10], push=0.08), vfx=[props(*TREE(summer=True, apple=True, fall=fn(W_(17, 7), W_(17, 8))))], sound=None)
S("zapytal", at(169), "lato", [A(IS, TX + 1.5, TZ + 2.5, -10, "worried", talk=True, clips=[("pointUp", W_(18, 3))])], close(TX + 1.5, TZ + 2.5, push=0.08), vfx=[props(*TREE(summer=True, apple=False), dict(shape="box", pos=[TX + 2.4, 0.4, TZ + 3.6], size=[0.75, 0.75, 0.75], color="#d82a2a"))])
S("historia", at(176), "lato", [A(IS, TX - 1.5, TZ + 2.2, 15, "smug", talk=False, clips=[("shrugOut", W_(19, 2))])], cam([TX - 2, 5, TZ + 1], [TX - 6, 6, TZ + 22], push=0.3), vfx=[props(*TREE(summer=True, apple=False), *SIGN())])
S("newton", at(W_(19, 5)), "lato", [A(IS, TX - 1.5, TZ + 2.2, 15, "bigHappy", talk=False, clips=[("cheerLoop", W_(19, 5))])], cam([TX - 3.3, 4.2, TZ + 2.4], [TX - 2.6, 4.8, TZ + 15], push=0.06), vfx=[props(*TREE(summer=True, apple=False), *SIGN())])

for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if a["character"] == BB: continue
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

story = {"audio": "audio/newton.wav", "width": 720, "height": 1280, "names": ["Isaaca", "Newtona"], "sfx": [], "endHoldFrames": 45, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
