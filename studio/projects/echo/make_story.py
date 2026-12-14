"""story.json dla „Echo Odpowiada Na Pytania”. Pomocnicze funkcje skopiowane z przykładu umiejętności.
usage: python projects/echo/make_story.py   (z folderu studio)"""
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
MANUAL_SFX = {}

TEST = os.environ.get("TEST")
SKALA_POS = [0, 0, -15]
def SK(faces=(("f", 0, "dotSmile"),), talk=(), hum=(), crack=None, shake=(), look=None, cue=None):
    c0 = fr(CUE[0] if cue is None else cue)
    L = lambda w: fr(w) - c0
    v = {"type": "skala", "pos": SKALA_POS, "size": 13,
         "faces": [{"f": (x if k == "f" else L(x)), "v": e} for k, x, e in faces],
         "talk": [[L(a), L(b)] for a, b in talk], "hum": [[a, b] for a, b in hum]}
    if crack is not None: v["crack"] = [{"f": (f if k == "f" else L(f)), "v": val} for k, f, val in crack] if isinstance(crack, (list, tuple)) else [{"f": 0, "v": crack}]
    if shake: v["shake"] = [[a, b] for a, b in shake]
    if look: v["look"] = [{"f": 0, "v": look}]
    return v

# ---------------------------------------------------------------- echo: sceny dodatkowe
SCENES["plazaW"] = dict(SCENES["plaza"], lookOverrides={**SCENES["plaza"]["lookOverrides"], "post": LATE_POST, "lights": LATE["lights"]})   # wspomnienie: ciepło
SCENES["plazaD"] = dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -4], "extent": 30})
DRESS.update({"plazaW": PLAZA_DRESS, "plazaD": PLAZA_DRESS})
RF = [0, 5.9, -10]                       # twarz Skały (cel kamery)
def rock(push=0.12, side=1.5, dist=14, h=6.2, **kw): return cam(RF, [side * 1.4, h, RF[2] + dist + 8], push=push, **kw)
def rockwide(**kw): return cam([0, 6.5, -12], [5, 7.5, 18], push=0.2, **kw)
def PCROWD(seed=1, mood="calm", cheer=0.0, n=22):
    return [crowd([-17, -11, -7.5, 1], n, "water", 25, cheer, seed, mood=mood), crowd([7.5, -11, 17, 1], n, "fire", -25, cheer, seed + 4, mood=mood)]
CRACK = [("w", 159, 0.0), ("w", 165, 0.55), ("w", 166, 0.8)]
def cr(cue):
    """stan rysy dla ujęcia: rośnie od słowa 159, zamyka się od 317"""
    if cue < 159: return None
    if cue < 166: return CRACK
    if cue < 317: return 0.85
    return {317: 0.6, 318: 0.42, 319: 0.25}.get(cue, 0.1 if cue < 326 else None)
def R(cue, face="dotSmile", faces=(), talk=(), hum=(), shake=(), look=None):
    c = cr(cue)
    return SK(faces=(("f", 0, face),) + tuple(("w", w, v) for w, v in faces), talk=talk, hum=hum, crack=c, shake=shake, look=look)
BEAMS = [dict(shape="box", pos=[-6 + k * 1.35, 4.2, -8.6], size=[0.45, 9.5, 0.45], color="#9a6a3a", rotX=-22, rotZ=(k - 4.5) * 3) for k in range(10)]
BROKEN = [dict(shape="box", pos=[-6 + k * 1.35, 0.25, -6 + (k % 3)], size=[0.45, 0.45, 3.6 + (k % 2)], color="#9a6a3a", rotY=(k * 37) % 180) for k in range(10)] + \
         [dict(shape="box", pos=[-5.5 + k * 1.35, 1.9, -8.9], size=[0.45, 3.4, 0.45], color="#8a5a2e", rotX=-10, rotZ=(k * 23) % 40 - 20) for k in range(0, 10, 2)]
CHEST = [dict(shape="box", pos=[1.7, 0.6, -2.2], size=[1.8, 1.2, 1.2], color="#8a5a2e"), dict(shape="box", pos=[1.7, 1.3, -2.2], size=[1.9, 0.35, 1.3], color="#e2b84a", glow=0.3)]
def STONES(start=0, n=12): return {"type": "kamienie", "area": [-8, -9, 8, -2], "top": 15, "start": start, "count": n, "every": 3, "size": 0.8}
DUST = lambda: STEAM((0, 1.5, -8), 16, 8, "#b8b0a8", 0.35)
MANUAL_SFX = {
    0: [{"type": "transition", "at": 0}], 64: [{"type": "loading_soft", "at": 0, "dur": "shot", "gain": -6}],
    88: [{"type": "pop_soft", "at": 4}], 102: [{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -6}],
    150: [{"type": "riser_fear", "at": 0, "gain": -6}], 159: [{"type": "riser", "at": 0, "gain": -4}],
    166: [{"type": "riser_burst", "at": 0, "lead": 2.0}], 167: [{"type": "crowd_panic", "at": 0, "dur": "shot", "gain": -4}],
    171: [{"type": "crowd_panic", "at": 0, "dur": "shot", "gain": -2}], 192: [{"type": "riser_burst", "at": 0, "lead": 2.0}],
    197: [{"type": "crowd_panic", "at": 0, "dur": "shot", "gain": -3}], 217: [{"type": "camera_shutter", "at": 0}],
    259: [{"type": "loading_soft", "at": 0, "dur": "shot", "gain": -6}], 269: [{"type": "click", "at": 6}],
    311: [{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -6}], 317: [{"type": "whoosh_quick", "at": 0}], 318: [{"type": "whoosh_quick", "at": 0}], 319: [{"type": "whoosh_quick", "at": 0}],
    326: [{"type": "loading_soft", "at": 0, "dur": "shot", "gain": -6}], 348: [{"type": "bell_pop", "at": 8}],
}

# ================================================================ A. świat (0-58)
S("world", at(0), "plaza", [A("tomek", -4, -3, 10, "happyArcs", talk=False), A("hela", 4, -2, -15, "dotSmile", talk=False)], wide(0, -10, side=8, dist=32, h=10, whip=-9, push=0.25), vfx=[R(0)], crowds=PCROWD(1), sound="whoosh")
S("rockintro", at(8), "plaza", [], rock(side=2.5), vfx=[R(8, "happyArcs", faces=((11, "dotSmile"),))], crowds=PCROWD(1))
S("truth", at(13), "plaza", [], rock(side=-2, dist=12), vfx=[R(13, "smug")], crowds=PCROWD(1))
S("tomek", at(16), "plaza", [A("tomek", -1.5, -3, 165, "worried", talk=False, clips=[("handUpQuick", 19)])], cam([-1.5, 5.2, -6], [-5.5, 4.8, 4.5], push=0.2), vfx=[R(16, "blank")], crowds=PCROWD(2))
S("bed", at(24), "plaza", [], rock(side=3), vfx=[R(24, "bigHappy", talk=((24, 26),))], crowds=PCROWD(2))
S("baker", at(26), "plaza", [A("piekarz", 1.5, -3, 195, "neutralTalk", talk=False, clips=[("handUpQuick", 27)])], cam([1.5, 5.2, -6], [5.5, 4.8, 4.5], push=0.2), vfx=[R(26, "blank")], crowds=PCROWD(3))
S("salt", at(32), "plaza", [], rock(side=-2.5), vfx=[R(32, "deadpan", talk=((32, 34),))], crowds=PCROWD(3))
S("hela", at(34), "plaza", [A("hela", 0, -3, 0, "worried", look=[0, -0.04], talk=False, clips=[("pointUp", 38)])], med(0, -3, push=0.22), vfx=[R(34)], crowds=PCROWD(4))
S("sunny", at(43), "plaza", [A("hela", 0, -3, 0, "bigHappy", talk=False, clips=[("cheerLoop", 43)])], close(0, -3, push=0.2), vfx=[R(43, "happyArcs")], crowds=PCROWD(4, "cheer", 0.5))
S("rule", at(45), "plaza", [], rock(side=0.5, dist=16, push=0.25), vfx=[R(45, "angryTalk", talk=((45, 50),))], crowds=PCROWD(5), sound="hit")
S("one", at(50), "plaza", [A("burmistrz", 0, -3, 0, "angryTalk", talk=False, clips=[("pointUp", 50)])], med(0, -3, push=0.22), vfx=[R(50)], crowds=PCROWD(5, "worried"))
S("second", at(55), "plaza", [A("kolega", -1, -2.5, 170, "angryTalk", talk=False, clips=[("handUpQuick", 55), ("handUpQuick", 57)])], cam([-1, 5.5, -8], [-4.5, 4.4, 4], push=0.2), vfx=[R(55, "deadpan", look=[0.05, 0])], crowds=PCROWD(6))

# ================================================================ B. dziwna rzecz i narrator (59-128)
S("weird", at(59), "plaza", [A("ja", 0, -2, 0, "smug", talk=False)], close(0, -2, push=0.2), vfx=[R(59)], crowds=PCROWD(7))
S("hum", at(64, True), "plazaN", [], rockwide(), vfx=[R(64, "happyArcs", hum=((0, 400),)), EMBERS((0, 10, -10), 120, 0.1)])
S("nobody", at(71, True), "plazaN", [A("tomek", -2.5, -2, 15, "worried", talk=False, clips=[("shrugOut", 72)]), A("piekarz", 2.5, -2, -15, "blank", talk=False, clips=[("shrugOut", 73)])], med(0, -2, dist=13, push=0.22), vfx=[R(71, "happyArcs", hum=((0, 400),))])
S("me", at(75), "plaza", [A("ja", 0, -2, 0, "blank", talk=False)], close(0, -2, push=0.15, whip=8), vfx=[R(75)], crowds=PCROWD(8))
S("wasted", at(77), "plaza", [A("ja", 0, -2, 0, "deadpan", faces=[(82, "nervous")], talk=False)], med(0, -2, push=0.22), vfx=[R(77)], crowds=PCROWD(8))
S("hello", at(85), "plazaW", [A("ja", 0, -4, 180, "bigHappy", talk=False, clips=[("wave", 88)])], cam([0, 5, -9], [3, 3.2, 6], push=0.18), vfx=[R(85, "blank")], crowds=PCROWD(9))
S("asked", at(90), "plazaW", [A("ja", 0, -4, 0, "bigHappy", talk=(90, 93))], close(0, -4, push=0.12), vfx=[R(90, "blank")], crowds=PCROWD(9))
S("silence", at(94), "plazaW", [], rock(side=1, push=0.3), vfx=[R(94, "blank", faces=((96, "worried"),), look=[0, 0.03])], crowds=PCROWD(9, "stunned"))
S("thanks", at(98), "plazaW", [], rock(side=-1.5, dist=12), vfx=[R(98, "dotSmile", talk=((98, 101),))], crowds=PCROWD(9, "stunned"))
S("fine", at(101), "plazaW", [], rock(side=2, dist=11, push=0.08), vfx=[R(101, "happyArcs", talk=((101, 102),))], crowds=PCROWD(9, "stunned"))
S("laugh", at(102), "plazaW", [A("bartek", -3, -3, 15, "laugh", talk=False, clips=[HELD("cheerLoop")]), A("piekarz", 3, -3, -15, "laugh", talk=False), A("ja", 0, -1.5, 0, "deadpan", talk=False)], med(0, -2.5, dist=14, push=0.22), vfx=[R(102, "blank")], crowds=PCROWD(10, "cheer", 0.4))
S("bartek", at(107), "plaza", [A("bartek", -1, -3, 15, "smug", faces=[(116, "laugh")], talk=False, clips=[("reachForward", 116)])], med(-1, -3, push=0.22), vfx=[R(107), props(*CHEST)], crowds=PCROWD(11))
S("everyone", at(120), "street", [A("ja", 2, -40, None, "deadpan", faces=[(124, "nervous")], clips=[("walk", -1000)], to=[2, -30.5], talk=False)], track([2, 4.9, -40], [5.2, 4.2, -27], [0, 0, 9.5]), crowds=[crowd([-8, -80, -2.5, -4], 22, "water", 60, 0.4, 3, mood="cheer"), crowd([6.5, -80, 13, -4], 22, "fire", -60, 0.4, 7, mood="cheer")])
S("teacher", at(127), "street", [A("nauczycielka", 0, -6, 10, "laugh", talk=False, clips=[("pointUp", 127)])], close(0, -6, push=0.2), crowds=TOWN(4))

# ================================================================ C. dziadek (129-149)
S("grandpa", at(129), "kitchen", [A("dziadek", -4, -6, 12, "dotSmile", talk=False), A("ja", 1.2, -3.2, -70, "blank", talk=False)], cam([-1.6, 4.3, -5], [0.5, 5.0, 6.5], push=0.15), vfx=[props(*CASSEROLE(-1.5, 2.9, -3.2)), STEAM((-1.5, 3.8, -3.2), 5, 1.2, "#ffffff", 0.3)])
S("quote", at(133), "kitchen", [A("dziadek", -4, -6, 12, "dotSmile", talk=(133, 142), clips=[("pointUp", 134)])], cam([-4, 4.7, -6], [-2.6, 4.8, 2.2], push=0.05))
S("dunno", at(143), "kitchen", [A("ja", -0.2, -2.5, 20, "deadpan", faces=[(146, "worried")], talk=False)], cam([-0.2, 4.7, -2.5], [1.5, 4.8, 5.5], push=0.05))

# ================================================================ D. rysa (150-216)
S("autumn", at(150), "plazaD", [], rockwide(whip=8), vfx=[R(150, "dotSmile", hum=((0, 20),)), EMBERS((0, 10, -8), 140, 0.14)], crowds=PCROWD(12))
S("stopped", at(154, True), "plazaN", [], rock(side=2, push=0.25), vfx=[R(154, "worried", look=[0, 0.04])])
S("crack", at(159), "plaza", [A("tomek", -3, -1, 170, "hollowShock", talk=False), A("hela", 3, -1, 190, "worried", talk=False)], rockwide(), vfx=[R(159, "hollowShock")], crowds=PCROWD(13, "worried"))
S("trzask", at(166), "plaza", [], rock(side=1, push=0.1, shake=IMPACT(0)), vfx=[R(166, "scream", shake=((0, 20),)), DUST()], sound="hit")
S("stones", at(167), "plaza", [A("ja", 0, -1, 0, "scream", talk=False, clips=[("armsUp", 167)])], med(0, -1, dist=14, push=0.2, shake=IMPACT(0)), vfx=[R(167, "hollowShock"), STONES(0), DUST()], crowds=PCROWD(14, "panic"))
S("halftown", at(171), "plaza", [], wide(0, -6, side=10, dist=36, h=16, push=0.2), vfx=[R(171, "hollowShock"), STONES(-20, 16), DUST()], crowds=[crowd([-16, -9, 16, 2], 50, "water", 0, 0, 15, mood="panic", walk=0.6, run=True, walkDir=90, bothWays=True), crowd([-16, -9, 16, 2], 30, "fire", 0, 0, 16, mood="panic", walk=0.6, run=True, walkDir=90, bothWays=True)])
S("mayor", at(176), "plaza", [A("burmistrz", 0, -3, 170, "angryTalk", talk=False, clips=[("handUpQuick", 177)])], cam([0, 5.5, -9], [-3.5, 4.4, 4.5], push=0.2), vfx=[R(176, "worried")], crowds=PCROWD(17, "worried"))
S("nieda", at(181), "plaza", [], rock(side=-2, dist=13, push=0.15), vfx=[R(181, "worried", talk=((184, 187),))], crowds=PCROWD(17, "worried"))
S("beams", at(187), "plaza", [A("budowlaniec", -2, -3.5, 175, "angryTalk", talk=False, clips=[HELD("presentPlate")]), A("budowlaniec", 2.5, -3.2, 185, "angryTalk", talk=False, clips=[HELD("castUpBoth")])], rockwide(), vfx=[R(187, "worried"), props(*BEAMS)], crowds=PCROWD(18, "worried"))
S("trzask2", at(192), "plaza", [], rock(side=3, dist=17, push=0.1, shake=IMPACT(0)), vfx=[R(192, "scream", shake=((0, 18),)), props(*BROKEN), DUST()], sound="hit")
S("matches", at(193), "plaza", [A("budowlaniec", 0, -2, 0, "hollowShock", talk=False)], close(0, -2, push=0.15), vfx=[R(193, "worried"), props(*BROKEN)], crowds=PCROWD(18, "stunned"))
S("class", at(197), "plaza", [A("bartek", 0, -3, 180, "angryTalk", talk=False, clips=[("castUpBoth", 199)]), A("kolega", -3, -2.5, 170, "scream", talk=False, clips=[HELD("armsUp")]), A("ja", 3, -2.5, 190, "worried", talk=False)], cam([0, 5.5, -10], [-2, 6.5, 8], push=0.22), vfx=[R(197, "worried"), props(*BROKEN)], crowds=[crowd([-14, -8, 14, -1.5], 40, "water", 180, 0.3, 19, mood="panic"), crowd([-14, -8, 14, -1.5], 26, "fire", 180, 0.3, 20, mood="panic")])
S("deaf", at(206), "plaza", [], rock(side=-1.5, push=0.2), vfx=[R(206, "deadpan"), props(*BROKEN)], crowds=PCROWD(21, "panic"))
S("spent", at(210), "plaza", [A("bartek", -2.5, -2, 10, "worried", talk=False), A("ja", 2, -1.5, -10, "worried", talk=False, look=[-0.05, 0])], med(0, -2, dist=13, push=0.22), vfx=[R(210, "worried"), props(*BROKEN)], crowds=PCROWD(21, "stunned"))

# ================================================================ E. zrozumienie (217-278)
S("understood", at(217), "plaza", [A("ja", 0, -2, 0, "hollowShock", faces=[(218, "blank")], talk=False)], close(0, -2, push=0.25), vfx=[R(217, "worried"), props(*BROKEN)], crowds=PCROWD(22, "stunned"))
S("quote2", at(219), "kitchen", [A("dziadek", -4, -6, 12, "dotSmile", talk=False, clips=[("pointUp", 220)])], cam([-4, 4.7, -6], [-2.6, 4.8, 2.2], push=0.05), lookOverrides=LATE_IN)
S("300", at(229), "plazaW", [A("tomek", -3, -2, 170, "neutralTalk", talk=False, clips=[("handUpQuick", 231)]), A("piekarz", 0, -2.5, 180, "neutralTalk", talk=False, clips=[("handUpQuick", 233)]), A("bartek", 3, -2, 190, "neutralTalk", talk=False, clips=[("handUpQuick", 235)])], cam([0, 5.5, -10], [0, 6, 9], push=0.25), vfx=[R(229, "blank")], crowds=PCROWD(23))
S("cats", at(237), "plazaW", [A("tomek", 0, -3, 10, "bigHappy", talk=False)], close(0, -3, push=0.1, whip=6), vfx=[R(237)], crowds=PCROWD(23))
S("bread", at(239), "plazaW", [A("piekarz", 0, -3, -10, "bigHappy", talk=False)], close(0, -3, push=0.1, whip=-6), vfx=[R(239)], crowds=PCROWD(24))
S("gold", at(241), "plazaW", [A("bartek", 0, -3, 10, "smug", talk=False)], close(0, -3, push=0.1, whip=6), vfx=[R(241), props(*CHEST)], crowds=PCROWD(24))
S("onekid", at(243), "plazaW", [A("ja", 0, -4, 180, "bigHappy", talk=False, clips=[("wave", 245)])], cam([0, 5, -9], [3, 3.2, 6], push=0.18), vfx=[R(243, "dotSmile")], crowds=PCROWD(25))
S("notold", at(251), "plaza", [], rock(side=2, push=0.2), vfx=[R(251, "worried"), props(*BROKEN)], crowds=PCROWD(26, "stunned"))
S("lonely", at(256), "plaza", [], rock(side=0, dist=10, push=0.08), vfx=[R(256, "worried", look=[0, 0.05]), props(*BROKEN)])
S("hum5", at(259, True), "plazaN", [], rockwide(), vfx=[R(259, "happyArcs", hum=((0, 400),))])
S("noq", at(265), "plaza", [A("ja", 0, -2, 0, "worried", talk=False)], med(0, -2, push=0.22), vfx=[R(265, "worried"), props(*BROKEN)], crowds=PCROWD(27, "stunned"))
S("idea", at(269), "plaza", [A("ja", 0, -2, 0, "blank", faces=[(272, "smug")], talk=False)], close(0, -2, push=0.2), vfx=[R(269, "worried"), props(*BROKEN)], crowds=PCROWD(27, "stunned"))

# ================================================================ F. opowiadanie (279-331)
S("sat", at(279), "plaza", [A("ja", 4, 2, None, "dotSmile", clips=[("walk", -1000)], to=[0.5, -5.5], talk=False)], cam([2, 4.5, -2], [8, 5, 10], push=0.1), vfx=[R(279, "worried"), props(*BROKEN)], crowds=PCROWD(28, "stunned"))
S("pancakes", at(282), "plaza", [A("ja", 0.5, -5.5, 175, "bigHappy", talk=True, clips=[("shrugOut", 285)])], cam([0.5, 5.5, -10], [-3.5, 4.6, 2.5], push=0.15), vfx=[R(282, "blank"), props(*BROKEN)])
S("nic", at(288), "plaza", [], rock(side=-1, dist=11, push=0.05), vfx=[R(288, "deadpan"), props(*BROKEN)])
S("geese", at(289), "plaza", [A("ja", 0.5, -5.5, 0, "laugh", talk=True, clips=[("handUpQuick", 292)])], close(0.5, -5.5, push=0.15), vfx=[R(289, "blank"), props(*BROKEN)])
S("trembled", at(295), "plaza", [], rock(side=2, push=0.1, shake=IMPACT(0)), vfx=[R(295, "laugh", shake=((0, 40),)), props(*BROKEN)], sound="whoosh")
S("bartsat", at(297), "plaza", [A("bartek", -5, 0, None, "bigHappy", clips=[("walk", -1000)], to=[-2.2, -5.2], talk=False), A("ja", 0.5, -5.5, 0, "laugh", talk=False)], cam([-1, 4.5, -5], [-1, 5.2, 8], push=0.15), vfx=[R(297, "laugh"), props(*BROKEN)])
S("helajoins", at(306), "plaza", [A("hela", 0, -3, 180, "bigHappy", talk=False, clips=[("wave", 307)])], med(0, -3, push=0.2, whip=7), vfx=[R(306, "laugh"), props(*BROKEN)], crowds=PCROWD(29, "cheer", 0.3))
S("bakerjoins", at(309), "plaza", [A("piekarz", 0, -3, 180, "laugh", talk=False, clips=[("presentPlate", 309)])], med(0, -3, push=0.2, whip=-7), vfx=[R(309, "laugh"), props(*BROKEN)], crowds=PCROWD(29, "cheer", 0.3))
S("town", at(311), "plaza", [A("ja", 0.5, -5.5, 180, "laugh", talk=False), A("bartek", -2.2, -5.2, 180, "laugh", talk=False)], wide(0, -6, side=6, dist=30, h=12, push=0.2), vfx=[R(311, "laugh"), props(*BROKEN)], crowds=[crowd([-16, -9, 16, -1], 60, "water", 180, 0.5, 30, mood="cheer"), crowd([-16, -9, 16, -1], 40, "fire", 180, 0.5, 31, mood="cheer")])
S("dusk", at(314), "plazaD", [A("ja", 0.5, -5.5, 180, "dotSmile", talk=False)], rockwide(), vfx=[R(314, "happyArcs"), props(*BROKEN)], crowds=[crowd([-16, -9, 16, -1], 50, "water", 180, 0.2, 32, mood="cheer"), crowd([-16, -9, 16, -1], 30, "fire", 180, 0.2, 33, mood="cheer")])
S("szur1", at(317), "plazaD", [], rock(side=2, dist=13, push=0.06), vfx=[R(317, "happyArcs")])
S("szur2", at(318), "plazaD", [], rock(side=-2, dist=12, push=0.06), vfx=[R(318, "happyArcs")])
S("szur3", at(319), "plazaD", [], rock(side=0.5, dist=11, push=0.06), vfx=[R(319, "happyArcs")])
S("closing", at(320), "plazaD", [A("ja", 0.5, -5.5, 180, "bigHappy", talk=False)], rockwide(), vfx=[SK(faces=(("f", 0, "bigHappy"),), crack=[("f", 0, 0.25), ("w", 325, 0.0)])], crowds=[crowd([-16, -9, 16, -1], 50, "water", 180, 0.6, 34, mood="cheer"), crowd([-16, -9, 16, -1], 30, "fire", 180, 0.6, 35, mood="cheer")])
S("humagain", at(326, True), "plazaN", [], rockwide(), vfx=[R(326, "happyArcs", hum=((0, 400),)), EMBERS((0, 10, -10), 120, 0.1)])

# ================================================================ G. teraz (332-355)
S("now", at(332), "plaza", [A("tomek", -3, -4, 175, "laugh", talk=False, clips=[HELD("shrugOut")]), A("hela", 3, -4, 185, "bigHappy", talk=False, clips=[("wave", 334)])], rockwide(whip=8), vfx=[R(332, "laugh")], crowds=PCROWD(36, "cheer", 0.3))
S("tell", at(340), "plaza", [A("kolega", -1.5, -4, 175, "bigHappy", talk=False, clips=[("handUpQuick", 340)])], cam([-1.5, 5.5, -9], [-4.5, 4.4, 4.5], push=0.2), vfx=[R(340, "bigHappy")], crowds=PCROWD(37, "cheer"))
S("still", at(342), "plaza", [A("ja", 0, -2, 0, "deadpan", talk=False), A("bartek", -3.5, -3.5, 25, "laugh", talk=False)], close(0, -2, side=2.2, push=0.15), vfx=[R(342)], crowds=PCROWD(38))
S("asksfirst", at(348), "plaza", [A("ja", 0, -4, 180, "bigHappy", faces=[(354, "laugh")], talk=False)], cam([0, 5.8, -10], [2.5, 4.4, 5], push=0.15), vfx=[R(348, "dotSmile", talk=((351, 355),))], crowds=PCROWD(39))

for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/echo.wav", "width": 720, "height": 1280, "names": ["Skała", "Skałą", "Skały", "Skałę", "Bartek", "Tomek", "Hela", "Panem", "Pan"], "sfx": ["Trzask!", "Szur."], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
