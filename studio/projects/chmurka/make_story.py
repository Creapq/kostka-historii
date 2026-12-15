"""story.json dla „Nad moją głową nie było żadnej chmurki”. usage: python projects/chmurka/make_story.py   (z folderu studio)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- scenes
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0026},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.8, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}
LATE = {"lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.75}, "key": {"color": "#ffe2c0", "intensity": 2.3, "from": [0.5, 0.42, 0.7], "shadow": True}}, "post": LATE_POST}
LATE_IN = {"lights": {"hemi": {"sky": "#e6cfb8", "ground": "#8a6a54", "intensity": 1.45}, "key": {"color": "#ffe2c4", "intensity": 1.7, "from": [0.5, 0.6, 0.7], "shadow": True}}, "post": LATE_POST}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#9a6a60", "ground": "#3a2018", "intensity": 1.5}, "key": {"color": "#ffe8dc", "intensity": 2.8, "from": [0.35, 0.6, 0.8], "shadow": True}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}   # warm light from the window side
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}
SCENES = {
    "street":  dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "dusk":    dict(set="fireStreet", setParams={"houses": {"lit": 0.5}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -8], "extent": 44}),
    "night":   dict(set="fireStreet", setParams={"houses": {"lit": 0.75}, "flames": False}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plaza":   dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides={"sky": BLUE_SKY, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}, shadow={"focus": [0, 0, -4], "extent": 30}),
    "plazaN":  dict(set="tabletPlaza", setParams=SIGN_AWAY, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -4], "extent": 30}),
    "kitchen": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "_river":   dict(set="waterStreet", setParams={"ground": {"stone": "#cdb98e", "stoneDark": "#a8946c", "gap": "#8a7858"}}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [6, 0, -14], "extent": 50}),
}

# ---------------------------------------------------------------- helpers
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
ROOFS = [(-15, 15, -6), (-15, 16, -30), (-14, 15, -52), (-15, 17, -78), (-14, 16, -104)]
WELL = lambda x, z: [dict(shape="cyl", pos=[x, 0.9, z], size=[1.9, 1.8], color="#8c8a92"), dict(shape="cyl", pos=[x, 1.82, z], size=[1.55, 0.06], color="#15131a"),
                     dict(shape="box", pos=[x - 1.8, 2.6, z], size=[0.3, 5.2, 0.3], color="#6a4a32"), dict(shape="box", pos=[x + 1.8, 2.6, z], size=[0.3, 5.2, 0.3], color="#6a4a32"),
                     dict(shape="box", pos=[x, 5.2, z], size=[4.4, 0.35, 0.5], color="#6a4a32"), dict(shape="box", pos=[x, 5.7, z], size=[5, 0.3, 2.4], color="#9a4a40", rotZ=0)]
OLD_BOAT = lambda x, z, y=0.9, tilt=14: [dict(shape="box", pos=[x, y, z], size=[3.4, 1.6, 9], color="#7a4a2e", rotZ=tilt, rotY=20), dict(shape="box", pos=[x, y + 0.9, z], size=[3.8, 0.3, 9.4], color="#c8a070", rotZ=tilt, rotY=20),
                                    dict(shape="cyl", pos=[x + 0.6, y + 4.2, z], size=[0.16, 7], color="#5a3a26", rotZ=tilt), dict(shape="box", pos=[x + 1.2, y + 5.2, z], size=[0.1, 3.4, 2.6], color="#f0ece0", rotZ=tilt, rotY=20)]
def BOAT(x, z, y=0.8, tilt=18, yaw=25):
    """a small sailing boat: hull with a pointed bow, pale deck, keel, mast and a slack sail. tilt = lying on its side"""
    r = dict(rotZ=tilt, rotY=yaw); s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    f = lambda d: [x + s * d, y, z + c * d]
    return [dict(shape="box", pos=f(0), size=[3.2, 1.5, 7], color="#7a4a2e", **r), dict(shape="box", pos=f(3.6), size=[2.26, 1.5, 2.26], color="#7a4a2e", rotZ=tilt, rotY=yaw + 45),
            dict(shape="box", pos=[x + s * -3.3, y + 0.2, z + c * -3.3], size=[3.0, 1.9, 0.5], color="#5e3822", **r), dict(shape="box", pos=[x, y + 0.78, z], size=[2.8, 0.14, 6.6], color="#d8b888", **r),
            dict(shape="box", pos=[x, y - 0.85, z], size=[0.4, 0.4, 7.4], color="#3a2418", **r), dict(shape="cyl", pos=[x + math.sin(math.radians(tilt)) * -3.2, y + 3.6, z], size=[0.17, 5.6], color="#4a3222", rotZ=tilt),
            dict(shape="box", pos=[x + math.sin(math.radians(tilt)) * -3.6 + 0.9, y + 4.4, z + 0.4], size=[0.08, 3.0, 2.2], color="#efe8d8", rotZ=tilt + 6, rotY=yaw + 8),
            dict(shape="box", pos=[x + 0.4, y + 0.95, z - 1.2], size=[1.2, 0.5, 1.0], color="#9a6a40", **r)]
def RIVERBED(water=False):
    """what makes the street read as a river bed: stone banks, a bridge, mooring posts, and cracked mud (or water)"""
    it = [dict(shape="box", pos=[-9.0, 1.3, -180], size=[1.4, 2.6, 400], color="#8a8c96"), dict(shape="box", pos=[20.5, 1.6, -180], size=[2.0, 3.2, 400], color="#8a8c96"), dict(shape="box", pos=[24.5, 1.5, -180], size=[6, 3.0, 400], color="#b8a888"),
          dict(shape="box", pos=[5.7, 8.2, -64], size=[31, 1.3, 5.5], color="#9a9ca6"), dict(shape="box", pos=[5.7, 9.4, -61.4], size=[31, 1.1, 0.5], color="#7c7e88"), dict(shape="box", pos=[5.7, 9.4, -66.6], size=[31, 1.1, 0.5], color="#7c7e88"),
          dict(shape="box", pos=[-2.5, 3.8, -64], size=[2.4, 7.6, 5], color="#8a8c96"), dict(shape="box", pos=[13.5, 3.8, -64], size=[2.4, 7.6, 5], color="#8a8c96")]
    for k, z in enumerate((-6, -20, -36)): it += [dict(shape="cyl", pos=[-7.6, 1.6, z], size=[0.3, 3.2], color="#5a4030"), dict(shape="cyl", pos=[-7.6, 2.7, z], size=[0.38, 0.3], color="#c8b48a")]
    if not water:
        for k in range(16): it.append(dict(shape="box", pos=[-5 + (k * 7.3) % 23, 0.03, -4 - k * 5.1], size=[0.22, 0.05, 3.2 + (k % 3)], color="#7a6a4c", rotY=(k * 53) % 180))
        it += [dict(shape="cyl", pos=[2.5, 0.35, -9], size=[0.9, 0.7, 0.7], color="#6a4a30", rotZ=90), dict(shape="box", pos=[14, 0.3, -18], size=[2.2, 0.6, 1.4], color="#8a6a48", rotY=30)]
    return it
WAGON = lambda x, z: [dict(shape="box", pos=[x, 2.0, z], size=[7, 2.4, 3.4], color="#b02a22"), dict(shape="cyl", pos=[x - 1.2, 4.2, z], size=[1.1, 2.2], color="#d8b03a"),
                      dict(shape="cyl", pos=[x - 2.4, 0.9, z + 1.8], size=[0.9, 0.4], color="#2a2422", rotX=90), dict(shape="cyl", pos=[x + 2.4, 0.9, z + 1.8], size=[0.9, 0.4], color="#2a2422", rotX=90),
                      dict(shape="cyl", pos=[x + 3.2, 3.6, z + 0.6], size=[0.22, 3.2], color="#d8b03a", rotZ=-60)]

def stall(x, z, col, rot=0):
    return [dict(shape="box", pos=[x, 1.3, z], size=[4.2, 2.6, 2.2], color="#7a5a3c", rotY=rot), dict(shape="box", pos=[x, 2.75, z], size=[4.4, 0.3, 2.4], color="#c9a878", rotY=rot),
            dict(shape="box", pos=[x - 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"), dict(shape="box", pos=[x + 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"),
            dict(shape="box", pos=[x, 7.3, z - 0.2], size=[5.2, 0.35, 3.4], color=col, rotX=14, rotY=rot), dict(shape="box", pos=[x - 1, 3.2, z], size=[0.9, 0.7, 0.9], color="#d84a3a"), dict(shape="box", pos=[x + 0.6, 3.2, z], size=[1.1, 0.6, 0.9], color="#e8b83a")]
def barrel(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
def banner(x, z, col): return [dict(shape="cyl", pos=[x, 5, z], size=[0.14, 10], color="#4a3a30"), dict(shape="box", pos=[x + 0.9, 8.2, z], size=[1.7, 3.2, 0.08], color=col)]
STREET_DRESS = stall(-6.6, -24, "#c8382c", 8) + stall(7.5, -32, "#2f8f83", -10) + stall(-6.2, -52, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9, -15) + banner(-8.8, -12, "#c8382c") + banner(-8.8, -40, "#2f8f83") + banner(11, -24, "#e8b83a") + \
               [dict(shape="box", pos=[-7.8, 0.7, -9], size=[1.4, 1.4, 1.4], color="#8a6a48", rotY=20), dict(shape="box", pos=[-7.6, 1.9, -9.1], size=[1.0, 1.0, 1.0], color="#9a7a54", rotY=-15)]
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24) + banner(-13.5, -24, "#e8b83a") + banner(13.5, -24, "#c8382c") + \
              [dict(shape="box", pos=[13, 0.8, -10], size=[1.6, 1.6, 1.6], color="#8a6a48", rotY=25), dict(shape="box", pos=[13.2, 2.2, -10.2], size=[1.1, 1.1, 1.1], color="#9a7a54")]
KITCHEN_DRESS = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[-10.5, 4.3, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"), dict(shape="box", pos=[-10.5, 2.1, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
                 dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"), dict(shape="cyl", pos=[2.4, 3.55, -9.8], size=[0.6, 0.7], color="#b0b4ba"), dict(shape="cyl", pos=[3.8, 3.45, -9.8], size=[0.45, 0.5], color="#c8502a"),
                 dict(shape="box", pos=[-3, 7.2, -10.8], size=[2.6, 2, 0.15], color="#e8d8a8"), dict(shape="box", pos=[-3, 7.2, -10.72], size=[2.0, 1.4, 0.1], color="#5a8ab0"),
                 dict(shape="cyl", pos=[8, 0.9, -9.6], size=[0.8, 1.8, 0.7], color="#6a4a30"), dict(shape="box", pos=[10.5, 1.0, -9.6], size=[2, 2, 2], color="#9a7a54", rotY=12)]
def DINNER(x, z, dish=True):
    it = [dict(shape="box", pos=[x, 2.75, z], size=[9, 0.3, 3], color="#a87a48"), dict(shape="box", pos=[x, 2.92, z], size=[8.4, 0.05, 2.4], color="#e8e0d0")]
    for sx in (-4, 4):
        for sz in (-1.2, 1.2): it.append(dict(shape="box", pos=[x + sx, 1.3, z + sz], size=[0.35, 2.6, 0.35], color="#7a5632"))
    for sx in (-2.4, 2.4): it += [dict(shape="cyl", pos=[x + sx, 3.0, z + 0.3], size=[0.75, 0.08], color="#f6f2ea"), dict(shape="box", pos=[x + sx + 1.1, 3.0, z + 0.3], size=[0.1, 0.05, 0.9], color="#b8bcc4")]
    it += [dict(shape="cyl", pos=[x, 3.35, z - 0.5], size=[0.12, 0.8], color="#f4ecd8"), dict(shape="cyl", pos=[x, 3.82, z - 0.5], size=[0.07, 0.16], color="#ffd060", glow=1.6)]
    if dish: it += CASSEROLE(x, 3.02, z + 0.4)
    return it
def CASSEROLE(x, y, z): return [dict(shape="box", pos=[x, y + 0.3, z], size=[1.9, 0.6, 1.3], color="#b0401e"), dict(shape="box", pos=[x, y + 0.64, z], size=[1.7, 0.12, 1.1], color="#e8b040"),
                                dict(shape="box", pos=[x - 1.1, y + 0.42, z], size=[0.35, 0.14, 0.5], color="#8a2e16"), dict(shape="box", pos=[x + 1.1, y + 0.42, z], size=[0.35, 0.14, 0.5], color="#8a2e16")]
KITCHEN_DRESS += [dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34"), dict(shape="box", pos=[-2, 0.045, -4], size=[9.6, 0.06, 5.6], color="#c8a46a"),
                  dict(shape="box", pos=[-14.6, 8, -2.4], size=[0.25, 4.6, 1.3], color="#c0443a"), dict(shape="box", pos=[-14.6, 8, -8.6], size=[0.25, 4.6, 1.3], color="#c0443a"), dict(shape="box", pos=[-14.6, 10.3, -5.5], size=[0.3, 0.35, 7.6], color="#6a4a30"),
                  dict(shape="cyl", pos=[-2, 10.6, -5], size=[0.05, 2.6], color="#2a2420"), dict(shape="cyl", pos=[-2, 9.1, -5], size=[0.35, 0.7, 1.0], color="#e8b83a", glow=0.5),
                  dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"), dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"), dict(shape="cyl", pos=[8.6, 5.0, -10.6], size=[0.35, 0.6], color="#d8d0c0"), dict(shape="cyl", pos=[9.7, 5.15, -10.6], size=[0.3, 0.9], color="#5a8a4a")]
DRESS = {"street": STREET_DRESS, "dusk": STREET_DRESS, "night": STREET_DRESS, "plaza": PLAZA_DRESS, "plazaN": PLAZA_DRESS, "kitchen": KITCHEN_DRESS}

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

# ================================================================ chmurka: dane
CUES = json.load(open(os.path.join(HERE, "cues.json")))
c = lambda n, k=0: CUES[n - 1] + k
L = lambda w: fr(w) - fr(CUE[0])
P = lambda *a, **k: A(*a, **{"talk": False, **k})

STORM_SKY = {"top": "#6c7488", "horizon": "#a3a9b8", "gradientHeight": 0.5, "haze": "#a9aebb", "hazeHeight": 0.08, "cloudLight": "#c8ccd6", "cloudDark": "#6c7080", "cloudCover": 0.7, "cloudScale": 1.2, "cloudSeed": 3}
STORM = {"sky": STORM_SKY, "fog": {"color": "#9ea4b2", "density": 0.0058},
         "lights": {"hemi": {"sky": "#c0c6d6", "ground": "#6a6a72", "intensity": 0.95}, "key": {"color": "#e6e8f2", "intensity": 1.5, "from": [0.4, 0.6, 0.6], "shadow": True}},
         "post": {"toneMapping": "none", "exposure": 0.95, "bloom": {"strength": 0.3, "radius": 0.7, "threshold": 0.92}, "grade": {"saturation": 0.92, "contrast": 1.02, "lift": [0, 0, 0], "gain": [0.98, 1.0, 1.04], "gamma": 1, "vignette": 0}}}
DARKSTORM = {"sky": {**STORM_SKY, "top": "#2e3342", "horizon": "#585e72", "cloudLight": "#7a8094", "cloudDark": "#3a3e4e"}, "fog": {"color": "#4e5468", "density": 0.0075},
             "lights": {"hemi": {"sky": "#8a92aa", "ground": "#3a3a46", "intensity": 0.9}, "key": {"color": "#c8d0f0", "intensity": 1.2, "from": [0.4, 0.6, 0.6], "shadow": True}},
             "post": {"toneMapping": "none", "exposure": 0.95, "bloom": {"strength": 0.38, "radius": 0.8, "threshold": 0.9}, "grade": {"saturation": 0.95, "contrast": 1.04, "lift": [0, 0, 0.01], "gain": [0.96, 0.99, 1.06], "gamma": 1, "vignette": 0}}}
CLEARING = {"sky": {**BLUE_SKY, "top": "#6fa0e0", "cloudCover": 0.3}, "fog": {"color": "#d8e2f4", "density": 0.003},
            "lights": {"hemi": {"sky": "#e4eaff", "ground": "#a09a8c", "intensity": 1.1}, "key": {"color": "#fff0d0", "intensity": 3.0, "from": [0.5, 0.55, 0.6], "shadow": True}}}
SCENES["plac"] = dict(SCENES["plaza"])
SCENES["rynek"] = dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides=STORM, shadow={"focus": [0, 0, -6], "extent": 34})
SCENES["rynekD"] = dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides=DARKSTORM, shadow={"focus": [0, 0, -6], "extent": 34})
SCENES["ulica"] = dict(SCENES["street"])
SCENES["ulicaR"] = dict(set="waterStreet", setParams={}, look="DAY_SUN", lookOverrides=STORM, shadow={"focus": [0, 0, -8], "extent": 44})
SCENES["dziedz"] = dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides=DARKSTORM, shadow={"focus": [0, 0, -6], "extent": 30})
FIELD = {"ground": {"dark": "#3c5a38", "light": "#6a8a52", "straw": "#8aa060", "strawCount": 400, "repeat": 60},
         "houses": {"z": -70, "count": 20, "spanX": 150, "wall": "#d8c8b0", "roof": "#b8503a", "window": "#ffd9a0", "windowGain": 1.2, "lit": 0.7, "seed": 5, "height": [7, 13]}}
SCENES["wzgorze"] = dict(set="nightField", setParams=FIELD, look="DAY_COOL", lookOverrides=STORM, shadow={"focus": [0, 0, -4], "extent": 30})
SCENES["wzgorzeJ"] = dict(SCENES["wzgorze"], lookOverrides=CLEARING)
SCENES["festyn"] = dict(SCENES["plaza"])
SCENES["festynJ"] = dict(SCENES["plaza"], lookOverrides={**SCENES["plaza"]["lookOverrides"], **CLEARING})
SCENES["rano"] = dict(SCENES["plaza"], lookOverrides={**SCENES["plaza"]["lookOverrides"], **CLEARING})

# ---- STYL KANAŁU (studio/lab/lessons.md): wszystkie miejsca w mieście = sunnyStreet; dzień pogodny = look SUNNY_TOY, burza/zmierzch/noc zostają
SUNNY_SCENES = {"street", "ulica", "plaza", "plac", "festyn", "festynJ", "rano"}
for _k, _v in SCENES.items():
    if _v["set"] in ("fireStreet", "waterStreet", "tabletPlaza"):
        _v["set"] = "sunnyStreet"; _v["setParams"] = {"road": 10, "pavement": 6}
        if _k in SUNNY_SCENES: _v["look"] = "SUNNY_TOY"; _v.pop("lookOverrides", None)

# ---- dekoracje
def BENCH(x, z, rot=0):
    r = dict(rotY=rot)
    return [dict(shape="box", pos=[x, 1.45, z], size=[4.6, 0.3, 1.5], color="#8a5a32", **r), dict(shape="box", pos=[x, 2.5, z - 0.7], size=[4.6, 1.6, 0.25], color="#7a4a28", **r)] + \
           [dict(shape="box", pos=[x + sx * 2.0, 0.7, z + sz * 0.5], size=[0.3, 1.4, 0.3], color="#3a3a42", **r) for sx in (-1, 1) for sz in (-1, 1)]
def UMBRELLA(x, z, y=2.0):
    return [dict(shape="cyl", pos=[x, y, z], size=[0.08, 4.4], color="#4a3a30", rotZ=90), dict(shape="cyl", pos=[x - 0.4, y, z], size=[0.04, 3.0, 0.55], color="#f2c230", rotZ=90)]
FOUNTAIN = lambda x, z: [dict(shape="cyl", pos=[x, 0.6, z], size=[3.6, 1.2, 3.6], color="#9a98a4"), dict(shape="cyl", pos=[x, 1.1, z], size=[3.1, 0.1], color="#5aa8d8"),
                         dict(shape="cyl", pos=[x, 2.2, z], size=[0.5, 2.4], color="#9a98a4"), dict(shape="cyl", pos=[x, 3.5, z], size=[1.4, 0.4, 0.8], color="#9a98a4"), dict(shape="cyl", pos=[x, 3.8, z], size=[1.15, 0.05], color="#7ac0e8")]
BX, BZ = 5.5, -5.2
PLAC_DRESS = BENCH(BX, BZ) + FOUNTAIN(-9, -13) + barrel(-13, -4) + banner(-14.5, -20, "#2f8f83") + banner(14.5, -20, "#e8b83a")
UMB_BENCH = UMBRELLA(BX, BZ + 0.05)
STAGE = [dict(shape="box", pos=[0, 0.7, -21], size=[13, 1.4, 6.5], color="#9a6a3c"), dict(shape="box", pos=[0, 5.0, -24.2], size=[13, 7.2, 0.4], color="#c8503a"),
         dict(shape="plate", pos=[0, 7.6, -23.9], size=[9, 2.2, 0.3], color="#e8d8b0", text="FESTYN", bg="#f2e2b8", ink="#b8342a")]
def BUNT(z=-13, y=8.6):
    it = [dict(shape="cyl", pos=[-14, y / 2, z], size=[0.15, y], color="#5a4030"), dict(shape="cyl", pos=[14, y / 2, z], size=[0.15, y], color="#5a4030"), dict(shape="box", pos=[0, y - 0.1, z], size=[28, 0.06, 0.06], color="#4a3a30")]
    cols = ["#e84a3a", "#f2c230", "#3a8ae8", "#4ab868", "#f08a24"]
    for k in range(15): it.append(dict(shape="box", pos=[-13 + k * 1.85, y - 0.7, z], size=[0.9, 1.1, 0.05], color=cols[k % 5], rotZ=(k % 2) * 6 - 3))
    return it
FEST = stall(-10.5, -15, "#c8382c", 20) + stall(11, -16, "#2f8f83", -20) + stall(-11.5, -6, "#e8b83a", 12) + stall(11.5, -6.5, "#c8382c", -12) + STAGE + BUNT() + barrel(-6.5, -9) + barrel(7, -10)
def FLOAT(x, z, col, rot=0, ph=0):
    out = []
    for it in stall(x, z, col, rot):
        it = dict(it); it["pos"] = [it["pos"][0], it["pos"][1] + 0.55, it["pos"][2]]; it["pivot"] = [x, 0.5, z]; it["wobble"] = {"axis": "z", "amp": 4, "period": 55, "phase": ph}; out.append(it)
    return out
FLOATING = FLOAT(-9, -9, "#c8382c", 20, 0) + FLOAT(8, -11, "#2f8f83", -20, 2) + FLOAT(-3, -17, "#e8b83a", 5, 4) + FLOAT(13, -4, "#c8382c", -12, 1) + STAGE + BUNT()
KIOSK = [dict(shape="box", pos=[-6, 3.2, -13.8], size=[5.4, 6.4, 0.4], color="#8a6aa8"), dict(shape="box", pos=[-8.5, 3.2, -11.8], size=[0.4, 6.4, 4.4], color="#8a6aa8"), dict(shape="box", pos=[-3.5, 3.2, -11.8], size=[0.4, 6.4, 4.4], color="#8a6aa8"),
         dict(shape="box", pos=[-6, 6.55, -11.8], size=[6.2, 0.5, 5.0], color="#d8503a"), dict(shape="box", pos=[-6, 1.1, -10.1], size=[5.4, 2.2, 1.0], color="#a87a48"),
         dict(shape="plate", pos=[-6, 7.5, -9.4], size=[4.4, 1.0, 0.2], color="#e8d8b0", text="KIOSK", bg="#f2e2b8", ink="#3a5a9a"),
         dict(shape="box", pos=[-7.4, 2.5, -10.1], size=[1.4, 0.6, 0.9], color="#e8e0d0"), dict(shape="box", pos=[-7.4, 2.9, -10.1], size=[1.3, 0.3, 0.8], color="#d8484a"), dict(shape="box", pos=[-4.6, 2.5, -10.1], size=[1.3, 0.6, 0.9], color="#f0e8c8"), dict(shape="box", pos=[-4.6, 2.9, -10.1], size=[1.2, 0.3, 0.8], color="#5a88c8")]
LAMP = lambda x, z: [dict(shape="cyl", pos=[x, 4.5, z], size=[0.22, 9], color="#3a3a42"), dict(shape="box", pos=[x, 9.3, z], size=[0.9, 0.9, 0.9], color="#f8e8a8", glow=0.8), dict(shape="box", pos=[x, 9.9, z], size=[1.3, 0.2, 1.3], color="#3a3a42")]
STREET2 = KIOSK + LAMP(-8.6, -2) + LAMP(9, -22) + LAMP(-8.6, -34)
CRATES = [dict(shape="box", pos=[x, 1.2 + y, z], size=[2.4, 2.4, 2.4], color=c_, rotY=r) for x, y, z, c_, r in
          [(-7, 0, -10, "#8a6a42", 10), (-4.3, 0, -10.6, "#7a5a36", -8), (-5.6, 2.4, -10.2, "#9a7a4e", 20), (7, 0, -9, "#8a6a42", -12), (9.6, 0, -8.4, "#7a5a36", 6), (8.2, 2.4, -8.8, "#9a7a4e", 30), (-10, 0, -6, "#7a5a36", 0), (11, 0, -3, "#8a6a42", 15)]]
PUDDLES = [dict(shape="cyl", pos=[x, 0.04, z], size=[r_, 0.05], color="#5f7896") for x, z, r_ in [(-2, -1, 2.2), (3, -5, 1.8), (0, -7, 2.6), (-6, -4, 1.5), (6, -1, 1.6), (-1.5, 2, 1.4)]]
KIOSKBACK = [dict(shape="box", pos=[-12, 4, -8], size=[0.6, 8, 12], color="#8a6aa8"), dict(shape="box", pos=[-11.6, 4.6, -6.2], size=[0.2, 2.4, 3.2], color="#2a2430"), dict(shape="box", pos=[-11.4, 3.2, -6.2], size=[0.8, 0.3, 3.6], color="#a87a48")]
HILL = [dict(shape="cyl", pos=[0, 1.5, 0], size=[10, 3, 14], color="#6f8f56"), dict(shape="cyl", pos=[0, 3.1, 0], size=[6, 0.3, 8], color="#7a9a60"), dict(shape="cyl", pos=[0, 0.8, 18], size=[8, 1.6, 13], color="#6a8a52")]
DRESS.update({"plac": PLAC_DRESS, "rano": PLAC_DRESS, "festyn": FEST, "festynJ": FEST + PUDDLES, "rynek": FEST, "rynekD": FEST, "ulica": STREET2, "ulicaR": STREET2, "dziedz": CRATES + PUDDLES + KIOSKBACK, "wzgorze": [], "wzgorzeJ": []})

def TH(x, z, icon, size=3.4, y=7.6, kid=False, app=None, **kw):
    if kid: size, y = 2.3, 4.9
    v = {"type": "thought", "pos": [x, y, z], "size": size, "icon": icon, **kw}
    if app is not None: v["appear"] = L(app)
    return v
def BIG(x, y, z, size=40, **kw): return {"type": "thought", "pos": [x, y, z], "size": size, "iconSize": 0.5, "glow": 0.3, "tail": False, **kw}
def MC(seed=1, mood="calm", th=0.9, walk=0.25, n=14, cheer=0.0, face=0, gap=4, back=True, run=False):
    out = [crowd([-17, -13, -gap, -1], n, "water", face, cheer, seed, mood=mood, walk=walk, walkDir=0, bothWays=True, run=run, thoughts=th),
           crowd([gap, -13, 17, -1], n, "fire", face, cheer, seed + 5, mood=mood, walk=walk, walkDir=0, bothWays=True, run=run, thoughts=th)]
    if back: out.append(crowd([-18, -27, 18, -15], n * 2, "water", face, cheer, seed + 9, mood=mood, walk=walk, walkDir=0, bothWays=True, run=run, thoughts=th))
    return out
def SC(seed=1, mood="calm", th=0.9, walk=0.3, n=14, z1=-9):
    return [crowd([-8, -60, -2.5, z1], n, "water", 60, 0, seed, mood=mood, walk=walk, walkDir=0, bothWays=True, thoughts=th), crowd([6.5, -60, 13, z1], n, "fire", -60, 0, seed + 4, mood=mood, walk=walk, walkDir=0, bothWays=True, thoughts=th)]
RAINX = lambda: {"type": "rain", "count": 1300, "box": [44, 30, 34], "centre": [0, 13, -6], "length": 2.2, "width": 0.016, "opacity": 0.32}
def BOLT(w, x=3, z=-9, dx=3): return {"type": "bolt", "x": x, "z": z, "y0": 28, "dx": dx, "f0": L(w)}
UMB = dict(prop="umbrella")
WATER = {"type": "water", "pos": [0, 0.55, -12], "size": [90, 100], "deep": "#5c6c80", "light": "#7d8da2", "line": "#c9d5e2", "lineAmount": 0.45, "foam": "#e2eaf2", "foamAmount": 0.08}

MANUAL_SFX.update({
    c(6): [{"type": "transition", "at": 0, "gain": -5}], c(12): [{"type": "transition", "at": 0, "gain": -5}], c(16): [{"type": "clock_tick", "at": 0, "dur": 1.6, "gain": -8}],
    c(22): [{"type": "transition", "at": 0, "gain": -5}], c(25): [{"type": "riser", "at": 0, "gain": -5}], c(37): [{"type": "whoosh_air", "at": 0, "gain": -5}],
    c(41, 2): [{"type": "riser_burst", "at": 0, "lead": 2.0, "gain": -4}], c(49): [{"type": "transition", "at": 0, "gain": -5}], c(14): [{"type": "pop_b", "at": 6, "gain": -6}],
    c(27): [{"type": "click", "at": 4, "gain": -4}], c(48, 6): [{"type": "pop_c", "at": 0, "gain": -6}], c(53): [{"type": "pop_soft", "at": 12, "gain": -7}],
})
# ================================================================ A. zasada (wiersze 1-5)
S("rule", at(c(1)), "plac", [P("tola", 0, -3.5, 0, "blank")], wide(0, -9, side=3, dist=30, h=9, push=0.3, whip=-8),
  vfx=[TH(-9, -8, "cookie", app=c(1, 1)), TH(-5.5, -7, "ball", app=c(1, 2)), TH(7, -7.5, "heart", app=c(1, 3)), TH(10, -4, "fish", app=c(1, 3)), TH(-12, -3, "note", app=c(1, 2)), TH(4, -10, "star", app=c(1, 1))], crowds=MC(1, th=1.0, n=16), sound="whoosh")
S("thoughts", at(c(1, 4)), "plac", [P("kioskarka", -2.5, -3, 15, "dotSmile"), P("rysiek", 3, -2.5, -12, "neutralTalk")], med(0, -3, dist=12, push=0.2),
  vfx=[TH(-2.5, -3, "cookie"), TH(3, -2.5, "ball")], crowds=MC(2, th=1.0, n=10))
S("nothing", at(c(2)), "plac", [P("tola", 0.5, -3, 0, "blank")], cam([0.5, 6.8, -3], [2, 1.8, 7.5], push=0.12), crowds=MC(3, th=1.0, n=10))
S("stare", at(c(2, 4)), "plac", [P("tola", 0, -2.5, 0, "blank"), P("rysiek", 4.2, -2.5, -30, "angryFrown", look=[-0.04, 0.0])], med(1.8, -2.5, dist=13, push=0.22),
  vfx=[TH(4.2, -2.5, "ball")], crowds=MC(4, th=1.0, n=10), sound="bell_pop")
S("noSecrets", at(c(3)), "plac", [P("kioskarka", -3.5, -3, 20, "dotSmile", clips=[("handUpQuick", c(3, 2))]), P("rysiek", 2.8, -3, -20, "bigHappy")], med(-0.5, -3, dist=12, push=0.2),
  vfx=[TH(-3.5, -3, "cookie"), TH(2.8, -3, "ball")], crowds=MC(5, th=1.0, n=10))
S("hide", at(c(3, 4)), "plac", [P("tola", 0, -2, 0, "worried", look=[0.04, 0.02])], close(0, -2, push=0.15), crowds=MC(6, th=1.0, n=10))
S("umbrella", at(c(4)), "plac", [P("tola", 0, -3, 15, "worried", **UMB)], med(0, -3, push=0.22), crowds=MC(7, th=1.0, n=10))
S("toBench", at(c(5)), "plac", [P("tola", -2.5, -3.2, None, "blank", clips=[("walk", -1000)], to=[3.4, -4.2], **UMB)], cam([1.2, 4.0, -4], [2.5, 3.4, 7], push=0.0, to=[5, 3.4, 7.5]), crowds=MC(8, th=1.0, n=10, gap=10))
S("benchUmb", at(c(5, 4)), "plac", [P("tola", 3.4, -4.2, None, "blank", clips=[("walk", -1000)], to=[-2.5, -4.0])], cam([BX, 2.4, BZ], [BX - 2.3, 3.7, BZ + 8.5], push=0.15), vfx=[props(*UMB_BENCH)], crowds=MC(9, th=1.0, n=8, gap=10))

# ================================================================ B. ulica (6-11)
S("kiosk", at(c(6)), "ulica", [P("kioskarka", -6, -11.6, 0, "dotSmile")], cam([-6, 5.6, -11.6], [-1.0, 5.0, 2.0], push=0.2), vfx=[TH(-6, -11.6, "cookie", app=c(6, 4), y=8.6)], crowds=SC(1, th=0.9, z1=-15))
S("cookie", at(c(6, 4)), "ulica", [P("kioskarka", -6, -11.6, 0, "happyArcs")], cam([-6, 6.4, -11.6], [-2.5, 5.2, 0.5], push=0.1), vfx=[TH(-6, -11.6, "cookie", app=c(6, 4), y=8.6, size=3.6)], crowds=SC(2, th=0.9, z1=-15))
S("ball", at(c(7)), "ulica", [P("rysiek", 1.5, -5, 0, "bigHappy", clips=[("castForward", c(7, 3))])], med(1.5, -5, dist=12, push=0.2), vfx=[TH(1.5, -5, "ball", app=c(7, 2))], crowds=SC(3, th=0.9), sound="pop_c")
S("pancakes", at(c(8)), "ulica", [P("burmistrz", 0, -5, 0, "angryTalk", **dict(prop="notebook"))], med(0, -5, dist=12.5, push=0.2),
  vfx=[TH(0, -5, "pancakes", app=c(8, 3), y=8.0, size=3.8)], crowds=SC(4, th=0.9))
S("zero", at(c(8, 6)), "ulica", [P("burmistrz", 0, -5, 0, "neutralTalk", **dict(prop="notebook"))], close(0, -5, push=0.08),
  vfx=[TH(0, -5, "zero", icons=[{"f": 0, "icon": "pancakes"}, {"f": L(c(8, 7)), "icon": "zero"}], y=8.0, size=3.8)], crowds=SC(5, th=0.9))
S("kid", at(c(9)), "ulica", [P("dziecko", 1, -4, 0, "bigHappy", prop="blocks")], cam([1, 3.6, -4], [2.5, 3.4, 5.5], push=0.15),
  vfx=[TH(1, -4, "blocks", kid=True, app=c(9, 3), iconGain=1.2, pulse=True, glow=0.5)], crowds=SC(6, th=0.9), sound="pop_b")
S("announce", at(c(9, 5)), "ulica", [P("dziecko", 0.5, -3, 0, "scream", clips=[("armsUp", c(9, 5))], talk=True), P("kioskarka", -3.5, -11.6, 0, "worried", look=[0.04, 0]), P("rysiek", 4.5, -8, -15, "blank")], med(0, -5, side=2, dist=17, h=5, ty=4.2, push=0.2),
  vfx=[TH(0.5, -3, "blocks", kid=True, iconGain=1.2, pulse=True, glow=0.5)], crowds=SC(7, th=0.9, mood="stunned"))
S("quote1", at(c(10)), "ulica", [P("burmistrz", 0, -4, 0, "angryTalk", clips=[("pointUp", c(10, 2))], talk=True)], med(0, -4, push=0.22), crowds=SC(8, th=0.9))
S("reactT", at(c(10, 6)), "ulica", [P("tola", 0, -3, 0, "worried", look=[0.04, 0.02])], close(0, -3, push=0.15), crowds=SC(9, th=0.9, mood="worried"))
S("luck", at(c(11)), "ulica", [P("burmistrz", 0, -4, 20, "nervous", clips=[("shrugOut", c(11, 1))])], med(0, -4, push=0.22),
  vfx=[TH(0, -4, "cat", app=c(11, 4), y=8.0)], crowds=SC(10, th=0.9, mood="worried"))

# ================================================================ C. festyn (12-15)
S("fest", at(c(12)), "festyn", [P("tola", 0, -4, 0, "blank")], wide(0, -9, side=-5, dist=28, h=8, push=0.25), crowds=MC(11, th=1.0, n=16))
S("fest2", at(c(12, 2)), "festyn", [P("tola", 0, -4, 0, "neutralTalk", talk=True, **{})], close(0, -4, push=0.12), crowds=MC(12, th=1.0, n=10))
S("silence", at(c(13)), "festyn", [P("tola", 0, -3, 0, "worried", look=[0.03, 0.04])], med(0, -3, dist=11, push=0.25), crowds=MC(13, th=1.0, n=12))
S("pocket", at(c(13, 3)), "festyn", [P("tola", 0, -2.5, 0, "nervous")], close(0, -2.5, push=0.12), crowds=MC(14, th=1.0, n=12))
S("point", at(c(14)), "festyn", [P("rysiek", -2.8, -3, 25, "laugh", clips=[("pointUp", c(14, 1))]), P("tola", 1.8, -3, -5, "worried", look=[-0.04, 0.04])], med(-0.5, -3, dist=13, push=0.2), vfx=[TH(-2.8, -3, "ball")], crowds=MC(15, th=1.0, n=12))
S("laugh", at(c(15)), "festyn", [P("tola", 0, -3, 0, "worried", look=[0, 0.05])], cam([0, 4.8, -3], [3.5, 5.0, 11], push=0.15), crowds=MC(16, mood="cheer", cheer=0.5, th=1.0, n=22, gap=3), sound="crowd_cheer")

# ================================================================ D. burza (16-21)
S("bigcloud", at(c(16)), "wzgorze", [], cam([0, 24, -90], [-3, 6, 18], push=0.1),
  vfx=[BIG(0, 36, -95, size=50, appear=0, keys=[{"f": 0, "dark": 0.1}, {"f": 60, "dark": 0.8}], glow=0.2), props(*HILL)], sound="riser_fear")
S("rain", at(c(17)), "rynek", [P("tola", 0, -3, 0, "worried", look=[0.03, 0.03])], wide(0, -8, side=4, dist=28, h=8, push=0.25), vfx=[RAINX()], crowds=MC(17, mood="panic", walk=0.9, run=True, th=0.0, n=16, cheer=0.0))
S("boats", at(c(18)), "rynek", [], cam([-4, 3.0, -10], [3, 3.6, 9], push=0.2), vfx=[RAINX(), WATER, props(*FLOATING)], sound="splash", dress=False)
S("boats2", at(c(18, 2)), "rynek", [P("rysiek", 0, -2, 0, "scream", clips=[("armsUp", c(18, 2))])], cam([0, 3.2, -9], [-6, 2.8, 4], push=0.2), vfx=[RAINX(), WATER, props(*FLOATING)], dress=False)
S("unlucky", at(c(19)), "rynek", [P("burmistrz", -3.5, -3, 20, "scream", clips=[("pointUp", c(19, 0))], talk=True, prop="notebook"), P("tola", 2.8, -3, -15, "worried")], med(0, -3, dist=13, push=0.22), vfx=[RAINX(), BOLT(c(19, 1), x=-4, z=-16)], crowds=MC(18, mood="worried", walk=0.0, th=0.0, n=10), sound="hit")
S("ring", at(c(20)), "rynek", [P("tola", 0, -3, 0, "worried", look=[0, 0.04])], wide(0, -4, side=2, dist=22, h=14, ty=3, push=0.2), vfx=[RAINX()],
  crowds=[crowd([-14, -9, -4, 3], 16, "water", 80, 0, 19, mood="worried", walk=0.0, thoughts=0), crowd([4, -9, 14, 3], 16, "fire", -80, 0, 20, mood="worried", walk=0.0, thoughts=0), crowd([-14, -16, 14, -10], 16, "water", 0, 0, 21, mood="worried", walk=0.0)])
S("slip", at(c(21)), "ulicaR", [P("tola", 3, -3, None, "worried", clips=[("walk", -1000)], to=[-3, -9])], cam([0, 4.4, -6], [4.5, 4.2, 5], push=0.0, to=[-1.5, 4.4, 3]), vfx=[RAINX()], crowds=[])

# ================================================================ E. dziedziniec (22-26)
S("runaway", at(c(22)), "dziedz", [P("tola", 8, 2, None, "scream", clips=[("runLeaning", -1000)], to=[-6, -8])], cam([0, 4.0, -4], [3, 4.8, 11], push=0.0, to=[-1, 4, 3]), vfx=[RAINX()], sound="transition")
S("bolt", at(c(23)), "dziedz", [P("tola", 0, -4, 0, "hollowShock", clips=[("armsUp", c(23, 2))])], med(0, -4, dist=11, push=0.12, shake=IMPACT(0)), vfx=[RAINX(), BOLT(c(23, 1), x=2.5, z=-4.5, dx=2)], sound="hit")
S("smile", at(c(24)), "dziedz", [P("tola", 0, -3, 0, "nervous", faces=[(c(24, 2), "bigHappy")])], close(0, -3, push=0.1), vfx=[RAINX()])
S("darker", at(c(25)), "dziedz", [P("tola", 0, -3, 0, "worried")], cam([0, 18, -30], [0, 2.4, 12], push=0.1, rise=2), vfx=[RAINX(), BIG(0, 34, -40, size=40, appear=-1000, keys=[{"f": 0, "dark": 0.5}, {"f": 80, "dark": 1.0}])], sound="riser")
S("crowdQuote", at(c(26)), "dziedz", [P("tola", 0, -2, 0, "worried")], cam([0, 5.0, -8], [2.5, 4.6, 6], push=0.2), vfx=[RAINX()],
  crowds=[crowd([-12, -13, 12, -8], 20, "water", 0, 0, 22, mood="worried", walk=0, thoughts=0.6), crowd([-12, -14, 12, -10], 14, "fire", 0, 0, 23, mood="worried", walk=0, thoughts=0.6)], sound="crowd_panic")
S("notebook", at(c(27)), "dziedz", [P("burmistrz", 0, -7, 0, "angryTalk", lift=2.4, clips=[("castUpBoth", c(27, 2))], prop="notebook")], cam([0, 6.5, -7], [-2.5, 3.8, 5], push=0.18), vfx=[RAINX(), props(dict(shape="box", pos=[0, 1.2, -7], size=[2.6, 2.4, 2.6], color="#8a6a42"))])
S("verdict", at(c(28)), "dziedz", [P("burmistrz", 0, -7, 0, "angryTalk", lift=2.4, talk=True, clips=[("pointUp", c(28, 0))], prop="notebook"), P("tola", 0.5, -2.5, 180, "worried")], med(0, -6, dist=13, push=0.15), vfx=[RAINX(), props(dict(shape="box", pos=[0, 1.2, -7], size=[2.6, 2.4, 2.6], color="#8a6a42"))], sound="riser_burst")

# ================================================================ F. ciastko (29-36)
S("kind", at(c(29)), "dziedz", [P("kioskarka", -7.5, -6.5, 60, "dotSmile")], cam([-7.5, 4.8, -6.5], [-2.5, 4.4, 3], push=0.22), vfx=[RAINX()])
S("giveCookie", at(c(30)), "dziedz", [P("kioskarka", -2.5, -3.5, 80, "dotSmile", clips=[("reachForward", c(30, 3))], prop="cookie"), P("tola", 1.8, -3.5, -80, "worried")], med(-0.4, -3.5, dist=11, push=0.2), vfx=[RAINX()], sound="click")
S("bite", at(c(31)), "dziedz", [P("tola", 0, -3, 0, "blank", faces=[(c(31, 1), "mouthSmall"), (c(31, 4), "happyArcs")], clips=[("handUpQuick", c(31, 0))], prop="cookie")], close(0, -3, push=0.1), vfx=[RAINX()])
S("memory", at(c(32)), "dziedz", [P("tola", 0, -3, 0, "nervous", faces=[(c(32, 3), "worried")])], close(0, -3, side=1, dist=12, ty=6.0, h=5.2, push=0.1),
  vfx=[RAINX(), TH(0, -3, "lips", icons=[{"f": 0, "icon": "lips"}, {"f": L(c(32, 3)), "icon": "fists"}, {"f": L(c(32, 5)), "icon": "lips"}], size=3.8, y=8.2, app=c(32, 0), dark=0.65)])
S("clench", at(c(33)), "dziedz", [P("tola", 0, -3, 0, "grittedAngry")], close(0, -3, push=0.1, shake=IMPACT(L(c(33, 5)))), vfx=[RAINX(), BOLT(c(33, 5), x=1, z=-6)], sound="hit")
S("flash", at(c(34)), "dziedz", [P("tola", 0, -3, 0, "angryFrown")], cam([0, 7.0, -3], [2, 3.0, 9], push=0.15), vfx=[RAINX(), BIG(0, 24, -12, size=20, keys=[{"f": 0, "dark": 0.9}], appear=-1000), BOLT(c(34, 3), x=-3, z=-9)], sound="riser_burst")
S("notStranger", at(c(35)), "dziedz", [P("tola", 0, -3, 0, "hollowShock")], cam([0, 16, -8], [1.5, 2.2, 8], push=0.1), vfx=[RAINX(), BIG(0, 28, -14, size=20, keys=[{"f": 0, "dark": 0.85}], appear=-1000)])
S("mine", at(c(36)), "wzgorze", [P("tola", 0, 2, 180, "blank", lift=3.3)], cam([0, 18, -60], [2, 9.5, 14], push=0.15), vfx=[RAINX(), BIG(0, 40, -75, size=40, appear=-1000, dark=0.75, tail=True, tailDir=[0, -0.8]), props(*HILL)], sound="camera_shutter")

# ================================================================ G. wzgórze (37-44)
S("walkhill", at(c(37)), "rynekD", [P("tola", -9, -2, None, "angryFrown", clips=[("walk", -1000)], to=[3, -6])], track([-9, 4.0, -2], [-2, 3.4, 11], [12, 0, -4], push=0.0), vfx=[RAINX()])
S("climb", at(c(38)), "wzgorze", [P("tola", -4, 14, None, "nervous", clips=[("walk", -1000)], to=[0, 3.5], lift=0)], cam([0, 3.6, 8], [4.5, 5.5, 22], push=0.0, to=[3, 5.5, 18]), vfx=[RAINX(), props(*HILL)])
S("box", at(c(39)), "wzgorze", [P("tola", 0, 2, 180, "dotSmile", lift=3.3)], cam([0, 10, -30], [3, 8.5, 16], push=0.3), vfx=[RAINX(), props(*HILL)])
S("breath", at(c(40)), "wzgorze", [P("tola", 0, 2, 0, "eyesClosedTalk", lift=3.3)], close(0, 2, ty=7.8, h=7.9, push=0.15), vfx=[props(*HILL)])
S("shout", at(c(41)), "wzgorze", [P("tola", 0, 2, 0, "scream", lift=3.3, clips=[("armsUp", c(41, 2))])], cam([0, 7.7, 2], [3, 8.2, 9.5], push=0.3, shake=RUMBLE(0, 40)), vfx=[props(*HILL)], sound="riser_burst")
S("lantern", at(c(42)), "wzgorze", [P("tola", 0, 2, 180, "bigHappy", lift=3.3)], cam([0, 26, -90], [3, 8, 16], push=0.12),
  vfx=[BIG(0, 36, -95, size=50, appear=-1000, keys=[{"f": 0, "dark": 0.8, "glow": 0.2}, {"f": 40, "dark": 0.0, "glow": 0.3}]), props(*HILL)], sound="bell_pop")
S("picture", at(c(43)), "wzgorzeJ", [], cam([0, 26, -90], [-3, 8, 16], push=0.12),
  vfx=[BIG(0, 36, -95, size=50, appear=-1000, dark=0.06, glow=0.22, icons=[{"f": L(c(43, 3)), "icon": "ducks"}], iconSize=0.62), props(*HILL)], sound="pop_b")
S("allLook", at(c(44)), "festynJ", [], cam([0, 24, -90], [0, 3.0, 14], push=0.1),
  vfx=[BIG(0, 38, -95, size=50, appear=-1000, dark=0.06, glow=0.22, icons=[{"f": 0, "icon": "ducks"}], iconSize=0.62)],
  crowds=[crowd([-14, -8, 14, -2], 30, "water", 180, 0, 24, mood="stunned", walk=0), crowd([-14, -14, 14, -8], 26, "fire", 180, 0, 25, mood="stunned", walk=0)])
S("mouths", at(c(44, 3)), "festynJ", [P("rysiek", -2.2, -3, 10, "hollowShock", look=[0, -0.05]), P("kioskarka", 2.2, -3, -10, "mouthSmall", look=[0, -0.05])], med(0, -3, dist=11, push=0.15),
  vfx=[BIG(0, 34, -95, size=50, appear=-1000, dark=0.06, glow=0.22, icons=[{"f": 0, "icon": "ducks"}], iconSize=0.62)])

# ================================================================ H. kaczuszki (45-48)
S("ducks", at(c(45)), "festynJ", [], cam([0, 36, -95], [0, 34, -60], push=0.2), vfx=[BIG(0, 38, -95, size=24, appear=-1000, dark=0.06, glow=0.22, icons=[{"f": 0, "icon": "ducks"}], iconSize=0.75)], sound="loading_soft")
S("snort", at(c(46)), "festynJ", [P("burmistrz", 0, -3, 0, "laugh", talk=False, prop="notebook")], close(0, -3, push=0.1), vfx=[], sound="click")
S("town", at(c(47)), "festynJ", [P("rysiek", 0, -2.5, 0, "laugh", clips=[("cheerLoop", -1000)])], wide(0, -6, side=3, dist=24, h=7, push=0.2), crowds=MC(26, mood="cheer", cheer=0.5, th=0.0, n=20), sound="crowd_cheer")
S("quote3", at(c(48)), "festynJ", [P("burmistrz", 0, -3, 0, "laugh", clips=[("handUpQuick", c(48, 6))], talk=True, prop="notebook")], med(0, -3, push=0.2), vfx=[TH(0, -3, "smile", app=c(48, 0))], crowds=MC(27, mood="cheer", cheer=0.3, th=0.9, n=10))

# ================================================================ I. rano (49-53)
S("morning", at(c(49)), "rano", [P("tola", -4, -2, None, "dotSmile", clips=[("walk", -1000)], to=[1, -4])], track([-4, 4.6, -2], [-1, 3.6, 9], [5, 0, -2], push=0.0), crowds=MC(28, th=1.0, n=14))
S("empty", at(c(50)), "rano", [P("tola", 0, -3, 0, "dotSmile", faces=[(c(50, 2), "happyArcs")])], cam([0, 7, -3], [1, 1.6, 7], push=0.12), crowds=MC(29, th=1.0, n=10))
S("wave", at(c(51)), "rano", [P("rysiek", -3, -3, 20, "bigHappy", clips=[("wave", c(51, 3))]), P("tola", 2.6, -3, -20, "dotSmile", clips=[("wave", c(51, 3))])], med(0, -3, dist=12, push=0.2), vfx=[TH(-3, -3, "ball")], crowds=MC(30, th=1.0, n=10, gap=9))
S("skysmile", at(c(52)), "rano", [], cam([0, 28, -100], [0, 3.0, 16], push=0.1), vfx=[BIG(0, 40, -100, size=56, appear=-1000, dark=0.06, glow=0.22, icon="smile", iconSize=0.7)], crowds=MC(31, mood="cheer", th=1.0, n=14, cheer=0.2))
S("umbrellaEnd", at(c(53)), "rano", [], cam([BX, 2.0, BZ], [BX + 1.5, 4.0, BZ + 9], push=0.0, to=[BX + 3.5, 6.0, BZ + 16]), vfx=[props(*UMB_BENCH)], crowds=MC(32, mood="cheer", th=1.0, n=8, gap=10))

# ================================================================ pętla końcowa: twarze, pary
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/chmurka.wav", "width": 720, "height": 1280, "names": ["Tola", "Rysiek"], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
