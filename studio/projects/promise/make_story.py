"""story.json for "In my town, promises glow until you keep them" (issue #20, English film).
usage: python projects/promise/make_story.py   (from the studio folder)
Three places: the town square (sunnyStreet, near end: the PROMISE BREAKER board on posts, a fountain behind it),
our street further down the same set (the broken lamp, Mia's green door), and Grandma's kitchen (set kitchen, dressing "full").
A promise is a glowing right hand (actor field "glow", engine avatar/glow.ts); passers-by glow too (crowd "glow")."""
import json, os, math, re

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# sentence starts (word indices) from script.txt
_SENT, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"):
    _SENT.append(_i); _i += len(re.findall(r"[0-9A-Za-z'-]+", _l))
c = lambda n, k=0: _SENT[n - 1] + k

# ---------------------------------------------------------------- light
DAY = {"sky": {"top": "#3f8ae8", "horizon": "#cfe6fa", "gradientHeight": 0.5, "haze": "#e4eefa", "hazeHeight": 0.05, "cloudLight": "#ffffff", "cloudDark": "#b8c8e0", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 3},
       "fog": {"color": "#d8e6f6", "density": 0.004},
       "lights": {"hemi": {"sky": "#e2ecff", "ground": "#d8cfc4", "intensity": 1.05}, "key": {"color": "#ffe2b8", "intensity": 2.8, "from": [0.6, 0.45, 0.6], "shadow": True}},
       "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.34, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.97], "gamma": 1, "vignette": 0.12}}}
MORNING = json.loads(json.dumps(DAY)); MORNING["lights"]["key"].update(color="#ffd8a8", intensity=2.6, **{"from": [-0.55, 0.32, 0.6]}); MORNING["sky"]["horizon"] = "#f6dcc0"
DUSK = {"sky": {"top": "#3a5aa8", "horizon": "#ffae86", "gradientHeight": 0.5, "haze": "#f4c0a8", "hazeHeight": 0.06, "cloudLight": "#ffd8c8", "cloudDark": "#9a80a8", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#d8b8c0", "density": 0.0035},
        "lights": {"hemi": {"sky": "#b8c0f0", "ground": "#b0a0a8", "intensity": 1.0}, "key": {"color": "#ffb488", "intensity": 2.3, "from": [0.5, 0.28, 0.75], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.38, "radius": 0.75, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 0.99, 0.96], "gamma": 1, "vignette": 0.12}}}
NIGHT = {"sky": {"top": "#0e1844", "horizon": "#3e3a80", "gradientHeight": 0.55, "haze": "#4a4488", "hazeHeight": 0.06, "cloudLight": "#5a58a0", "cloudDark": "#22285a", "cloudCover": 0.2, "cloudScale": 1.3, "cloudSeed": 9},
         "fog": {"color": "#30306a", "density": 0.0035},
         "lights": {"hemi": {"sky": "#7888d0", "ground": "#40465e", "intensity": 1.3}, "key": {"color": "#b8c4ff", "intensity": 1.8, "from": [0.35, 0.5, 0.75], "shadow": True}},
         "post": {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.5, "radius": 0.85, "threshold": 0.85}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.2, "contrast": 1.03, "lift": [0, 0, 0.01], "gain": [0.99, 1.0, 1.05], "gamma": 1, "vignette": 0.14}}}
HOME_L = {"lights": {"hemi": {"sky": "#f0e0d0", "ground": "#8a7a6a", "intensity": 1.5}, "key": {"color": "#ffdcb0", "intensity": 2.3, "from": [-0.5, 0.6, 0.7], "shadow": True}},
          "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.32, "radius": 0.65, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.1, "contrast": 1.02, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.94], "gamma": 1, "vignette": 0.1}}}

DZ_, LAMP_Z = -66.0, -58.0          # Mia's green door (left facade, x -11) and the broken lamp (right, x 8.3)
TOWN_P = {"road": 7, "pavement": 4, "walls": ["#f3d27a", "#e9a98f", "#a9cbe0", "#b8d8b0", "#d9785c", "#f0c0a8", "#c8b0e0"],
          "clear": [[7.4, LAMP_Z - 1.6, 9.2, LAMP_Z + 1.6], [-10.8, DZ_ - 4.5, -6.4, DZ_ + 4.0]],
          "plain": [[-11.5, DZ_ - 2.6, -10.5, DZ_ + 2.6]]}   # no painted windows/door/shop around Mia's green door (Michał 21.12)
HOME_P = {"table": None, "chairs": [], "clear": [[4.6, 8.2]], "window": {"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.95, "sky": "#f6c8a0"}}
SCENES = {
    "day": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=DAY, shadow={"focus": [0, 0, -16], "extent": 40}),
    "morning": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=MORNING, shadow={"focus": [0, 0, -16], "extent": 40}),
    "dusk": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=DUSK, shadow={"focus": [0, 0, -58], "extent": 40}),
    "night": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=NIGHT, shadow={"focus": [0, 0, -40], "extent": 46}),
    "home": dict(set="kitchen", setParams=HOME_P, look="INTERIOR_NEUTRAL", lookOverrides=HOME_L, shadow={"focus": [0, 3, -5], "extent": 26}),
}

# ---------------------------------------------------------------- actors and camera
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), talk=False, **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": cl, "word": w} if isinstance(w, int) and w >= 0 else {"clip": cl, "at": -w - 1000}) for cl, w in clips]
    if talk: a["talk"] = True
    a.update(kw); return a
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "mouthSmall": "dotSmile"}

def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.7):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": t, "ease": "linear"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def med(x, z, side=3.0, dist=11.5, h=4.2, ty=3.4, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def leoC(x, z, side=1.3, dist=6.6, ty=3.4, h=3.8, lift=0.0, **kw): return cam([x, ty + lift, z], [x + side, h + lift, z + dist], **kw)     # Leo / Otto (scale 0.76)
def miaC(x, z, side=1.1, dist=5.6, ty=2.6, h=3.0, lift=0.0, **kw): return cam([x, ty + lift, z], [x + side, h + lift, z + dist], **kw)    # Mia (scale 0.58)
def gmaC(x, z, side=1.6, dist=7.6, ty=4.2, h=4.6, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)                               # Grandma (0.95)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]

def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, **kw}
def steam(pos, n=10, spread=5, rise=50, size=22, color="#efe9f0", op=0.55, period=150): return {"type": "steam", "pos": list(pos), "count": n, "spread": spread, "rise": rise, "size": size, "color": color, "opacity": op, "period": period}

# ---------------------------------------------------------------- square: board on posts, fountain behind it, planters
BZ, FZ = -26.0, -40.0
def BOARD(leo=False, leo_at=None):
    it = [cyl([sx * 4.4, 6.6, BZ], 0.32, 13.2, "#3a3440") for sx in (-1, 1)]
    it += [dict(shape="plate", size=[8.0, 4.0, 0.3], color="#5a2a2a", pos=[0, 11.0, BZ], text="PROMISE|BREAKER", bg="#e03a3a", ink="#ffffff"),
           dict(shape="plate", size=[5.2, 2.2, 0.3], color="#6a5a48", pos=[0, 7.85, BZ], text="GRANDMA", bg="#e8dcc0", ink="#4a3a2a", dust=0.35)]
    if leo:
        p = dict(shape="plate", size=[5.2, 2.2, 0.3], color="#6a5a48", pos=[0, 5.45, BZ], text="LEO", bg="#fbf6e6", ink="#2a1a14")
        if leo_at is not None: p.update(pos=[0, 5.45, -600], to=[0, 5.45, BZ], f0=leo_at, f1=leo_at + 1)
        it.append(p)
    return it
def FOUNTAIN(night=False):
    wc = "#8ad8ff" if night else "#6ac0ea"
    return [cyl([0, 0.55, FZ], 3.4, 1.1, "#d8d0e4"), cyl([0, 1.16, FZ], 3.05, 0.1, wc, glow=0.7 if night else 0.15), cyl([0, 2.4, FZ], 0.5, 2.6, "#d8d0e4"),
            cyl([0, 3.85, FZ], 1.5, 0.45, "#d8d0e4"), sph([0, 4.45, FZ], 0.55, wc, glow=0.8 if night else 0.2)]
PLANTERS = []
for (px, pz) in ((-6.0, -20.0), (6.0, -20.0), (-5.6, -34.0), (5.6, -34.0)):
    PLANTERS += [cyl([px, 0.6, pz], 0.85, 1.2, "#d8703a"), sph([px, 1.55, pz], 0.6, "#4aa850"), sph([px - 0.4, 1.75, pz + 0.25], 0.32, "#f24a7a"), sph([px + 0.38, 1.7, pz - 0.2], 0.3, "#f2c230")]
def SQUARE(leo=False, leo_at=None, night=False, extra=()):
    out = [props(*BOARD(leo, leo_at), *FOUNTAIN(night), *PLANTERS, *extra), steam([0, 4.6, FZ], n=8, spread=1.2, rise=4, size=2.0, color="#e8f4ff", op=0.5, period=60)]
    if night: out.append({"type": "stars", "count": 420, "radius": 1500, "size": 3.2, "opacity": 0.9})
    return out
def SQ_CROWD(seed=1, glow=0.35, mood="calm", n=5, cheer=0.0):
    return [crowd([-6.4, -24, -4.9, -15], 3, "water", 70, seed, mood=mood, glow=glow, cheer=cheer), crowd([4.9, -24, 6.4, -15], 3, "fire", -70, seed + 3, mood=mood, glow=glow, cheer=cheer),
            crowd([-6, -78, 6, -46], n, "water", 0, seed + 5, mood="calm", walk=0.6, walkDir=0, bothWays=True, glow=glow)]

# ---------------------------------------------------------------- our street: broken lamp, Mia's green door
BASE = 0.35
def BROKEN():
    x, z = 8.3, LAMP_Z
    return [cyl([x, 0.65, z], 0.3, 0.6, "#1e2226"), cyl([x, 3.2, z], 0.12, 5.1, "#1e2226"), cyl([x, 6.1, z], 0.32, 0.7, "#4a4a56"), dict(shape="cone", pos=[x, 6.65, z], size=[0.42, 0.4], color="#1e2226"),
            box([x - 0.05, 6.0, z + 0.2], [0.05, 0.35, 0.06], "#2a2a30", mrotZ=30)]
def DOOR(open_=False, window=False):
    x0, z = -11.0, DZ_
    it = [box([x0 + 0.05, BASE + 2.7, z], [0.06, 5.4, 3.2], "#ffc070", glow=0.6),
          box([x0 + 0.28, BASE + 2.9, z - 1.85], [0.5, 5.8, 0.5], "#f4efe6"), box([x0 + 0.28, BASE + 2.9, z + 1.85], [0.5, 5.8, 0.5], "#f4efe6"),
          box([x0 + 0.31, BASE + 6.05, z], [0.58, 0.5, 4.4], "#f4efe6"), box([x0 + 0.6, BASE + 0.1, z], [1.2, 0.16, 4.0], "#b8b0a4"),
          box([x0 + 0.42, BASE + 7.0, z], [0.6, 0.6, 0.6], "#ffe8a0", glow=0.9)]
    rot = 80 if open_ else 0
    it += [dict(shape="box", pos=[x0 + 0.42, BASE + 2.75, z], size=[0.24, 5.3, 3.1], color="#2f8a4a", pivot=[x0 + 0.42, BASE + 2.75, z - 1.55], rotY=rot),
           dict(shape="sphere", pos=[x0 + 0.62, BASE + 2.6, z + 1.0], size=[0.2], color="#e0b040", pivot=[x0 + 0.42, BASE + 2.75, z - 1.55], rotY=rot)]
    for dz in (-3.0, 3.0):
        it += [cyl([x0 + 1.2, BASE + 0.5, z + dz], 0.5, 1.0, "#d8603a"), sph([x0 + 1.2, BASE + 1.3, z + dz], 0.5, "#4aa850"), sph([x0 + 1.0, BASE + 1.55, z + dz + 0.2], 0.25, "#f24a7a")]
    if window:   # Grandma in the lit window above the door, her glowing hand up
        it += [box([x0 + 0.05, 10.0, z], [0.06, 2.6, 2.6], "#ffcf80", glow=0.55), box([x0 + 0.1, 9.55, z + 0.3], [0.04, 1.6, 1.1], "#5a3a5a"), box([x0 + 0.1, 10.65, z + 0.3], [0.04, 0.75, 0.7], "#5a3a5a"),
               sph([x0 + 0.35, 10.6, z - 0.55], 0.32, "#ffd23a", glow=1.4), box([x0 + 0.16, 8.62, z], [0.3, 0.2, 3.0], "#f4efe6")]
    return it
def BUNNY():
    x = 10.92
    return [cyl([x, 4.6, -55.0], 1.7, 0.04, "#ffe9a0", glow=0.7, mrotZ=90), box([x - 0.06, 4.25, -55.0], [0.03, 0.8, 1.0], "#3a3048"), box([x - 0.06, 3.85, -54.4], [0.03, 0.35, 0.5], "#3a3048"),
            box([x - 0.06, 5.05, -55.25], [0.03, 1.0, 0.24], "#3a3048", mrotX=-12), box([x - 0.06, 5.05, -54.8], [0.03, 1.0, 0.24], "#3a3048", mrotX=14)]
def STREET(open_=False, window=False, bunny=False, night=False):
    out = [props(*BROKEN(), *DOOR(open_, window), *(BUNNY() if bunny else []))]
    if night: out.append({"type": "stars", "count": 420, "radius": 1500, "size": 3.2, "opacity": 0.9})
    return out
def ST_CROWD(seed=1, glow=0.3, n=5):
    return [crowd([-5, -110, 5, -76], n, "water", 0, seed, mood="calm", walk=0.7, walkDir=0, bothWays=True, glow=glow),
            crowd([7.6, -52, 9.8, -44], 2, "fire", -90, seed + 2, mood="calm", glow=glow, walk=0.4, walkDir=0, bothWays=True)]

# ---------------------------------------------------------------- kitchen: cookie jar on the worktop, key rack on the free wall
JAR = [cyl([-9.6, 3.92, -9.4], 0.62, 1.2, "#f4e4c8"), cyl([-9.6, 4.6, -9.4], 0.66, 0.16, "#e8803a"), sph([-9.6, 4.8, -9.4], 0.16, "#e8803a"),
       dict(shape="plate", size=[1.0, 0.5, 0.04], color="#f4e4c8", pos=[-9.6, 3.95, -8.75], text="COOKIES", bg="#fbf2de", ink="#c8502a")]
KEYS = [box([6.4, 6.3, -10.6], [2.2, 0.9, 0.12], "#a8703e"), cyl([5.8, 5.75, -10.45], 0.06, 0.4, "#2a2a30"), cyl([7.0, 5.75, -10.45], 0.06, 0.4, "#2a2a30"),
        box([5.8, 5.2, -10.42], [0.18, 0.7, 0.06], "#d8b03a"), box([5.95, 5.1, -10.38], [0.18, 0.6, 0.06], "#b8bcc4", mrotZ=15), box([7.0, 5.2, -10.42], [0.18, 0.7, 0.06], "#d8b03a"),
        box([5.8, 4.8, -10.42], [0.34, 0.18, 0.06], "#d8b03a"), box([7.0, 4.8, -10.42], [0.34, 0.18, 0.06], "#d8b03a")]
def HOME(): return [props(*JAR, *KEYS)]

# ---------------------------------------------------------------- shot
MANUAL_SFX = {}
def sfx(cue, kind, at_=0, gain=-4, **kw): MANUAL_SFX.setdefault(cue, []).append({"type": kind, "at": at_, "gain": gain, **kw})
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), **over):
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if scene == "home": vfx = HOME() + list(vfx)
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    s.update(over)
    ex = list(MANUAL_SFX.get(cue, []))
    keys = camera.get("keys", [])
    if any(k.get("f") == -1 for k in keys): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if shots and (shots[-1]["set"] != s["set"] or shots[-1]["lookOverrides"] != s["lookOverrides"]): ex.append({"type": "transition", "at": 0, "gain": -5})
    pops = ["pop_soft", "pop_c", "pop_soft_in", "pop_b"]
    for a in actors:
        for fc in a["faces"][1:2]:
            if "word" in fc: ex.append({"type": pops[(len(shots) + fc["word"]) % 4], "word": fc["word"], "gain": -9})
        g = a.get("glow") or {}
        if "on" in g: ex.append({"type": "blask", "at": g["on"], "gain": -6})
        if "off" in g: ex.append({"type": "gasnie", "at": g["off"], "gain": -5})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"
    shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)     # local frame of word w in a shot starting at cue
GLOW = lambda **k: {"hand": "R", **k}
LEO = lambda x, z, face="neutralTalk", **k: A("leo", x, z, k.pop("yaw", 0), face, **k)
MIA = lambda x, z, face="neutralTalk", **k: A("mia", x, z, k.pop("yaw", 0), face, **k)
GMA = lambda x, z, face="neutralTalk", **k: A("grandma", x, z, k.pop("yaw", 0), face, **k)
OTTO = lambda x, z, face="neutralTalk", **k: A("otto", x, z, k.pop("yaw", 0), face, **k)

# ================================================================ A. the rule (1-3)
cu = c(1)
S("rule", cu, "day", [LEO(-1.0, -10.0, "mouthSmall", yaw=25, faces=[(c(1, 5), "bigHappy")], look=[0.05, 0.0]),
                      A("lady", 1.9, -11.4, -30, "dotSmile", clips=[("showHand", -1000)], glow=GLOW(size=1.2))],
  cam([0.2, 3.4, -10.8], [-1.0, 3.7, -4.2], push=0.08, whip=3), vfx=SQUARE(), crowds=SQ_CROWD(1, 0.5))
cu = c(1, 6); sfx(cu, "kroki", 0, -14, dur=2.2)
S("everyone", cu, "day", [], cam([0, 2.4, -18], [2.4, 9.0, 4.0], push=0.12),
  vfx=SQUARE(), crowds=SQ_CROWD(2, 0.55, n=6) + [crowd([-5, -20, 5, -11], 5, "fire", 0, 7, walk=0.8, walkDir=90, bothWays=True, glow=0.7)])
cu = c(2)
S("sister", cu, "day", [LEO(-1.3, -10.0, "dotSmile", yaw=35, talk=True), MIA(1.3, -10.2, "bigHappy", yaw=-35, look=[-0.04, 0])],
  med(0, -10.1, side=0.8, dist=9.5, h=3.6, ty=2.9), vfx=SQUARE(), crowds=SQ_CROWD(3))
cu = c(2, 7)
S("palm", cu, "day", [LEO(-0.6, -10.0, "happyArcs", yaw=15, clips=[("showHand", c(2, 8))], glow=GLOW(on=L(c(2, 9), cu), size=1.2), faces=[(c(2, 9), "bigHappy")])],
  leoC(-0.6, -10.0, side=1.0, dist=6.4), vfx=SQUARE(), crowds=SQ_CROWD(4))
cu = c(3)
S("give", cu, "day", [LEO(-1.3, -10.0, "dotSmile", yaw=40, prop="cookie", clips=[("reachForward", c(3, 1))], glow=GLOW()), MIA(1.3, -10.0, "bigHappy", yaw=-40, look=[-0.04, 0.02])],
  med(0, -10.0, side=-0.8, dist=9.0, h=3.4, ty=2.8), vfx=SQUARE(), crowds=SQ_CROWD(5))
cu = c(3, 5)
S("popOut", cu, "day", [MIA(1.0, -10.0, "laugh", yaw=-20, prop="cookie", faces=[(c(3, 6), "bigHappy")]),
                        LEO(-1.6, -10.4, "happyArcs", yaw=40, clips=[("showHand", -1000)], glow=GLOW(off=L(c(3, 5), cu) + 2, size=1.2))],
  cam([-0.4, 3.0, -10.2], [0.6, 3.4, -3.6], push=0.08), vfx=SQUARE(), crowds=SQ_CROWD(6))

# ================================================================ B. the board (4-7)
cu = c(4); sfx(cu, "dudnienie", 0, -18)
S("board", cu, "day", [LEO(-3.0, -15.0, "worried", yaw=10, look=[0.0, -0.05])], cam([0, 9.0, BZ], [1.6, 3.0, -5.0], push=0.12),
  vfx=SQUARE(), crowds=SQ_CROWD(7, mood="worried"))
cu = c(4, 7)
S("townBoard", cu, "day", [], cam([0, 9.4, BZ], [-1.2, 4.0, -11.0], push=0.14, whip=-3), vfx=SQUARE(), crowds=SQ_CROWD(8))
cu = c(5); sfx(cu, "riser", 0, -8, lead=1.8)
S("breaker", cu, "day", [], cam([0, 11.0, BZ], [0.6, 10.2, -15.5], push=0.12, shake=IMPACT(L(c(5, 3), cu))), vfx=SQUARE(), crowds=SQ_CROWD(9))
cu = c(5, 5); sfx(cu, "pac", 6, -8)
S("noPressure", cu, "day", [LEO(0.4, -12.0, "nervous", yaw=0, faces=[(c(5, 6), "worried")], look=[0.0, -0.04])], leoC(0.4, -12.0, side=-1.2, dist=6.2), vfx=SQUARE(), crowds=SQ_CROWD(10))
cu = c(6)
S("otto", cu, "day", [OTTO(0.2, -11.0, "deadpan", yaw=-10, prop="ball", glow=GLOW(size=1.1), faces=[(c(6, 3), "nervous")])], leoC(0.2, -11.0, side=1.4, dist=6.4),
  vfx=SQUARE(), crowds=SQ_CROWD(11))
cu = c(6, 6)
S("ball", cu, "day", [OTTO(1.4, -10.4, "nervous", yaw=-45, prop="ball", clips=[("reachForward", c(6, 7))], glow=GLOW(off=L(c(6, 11), cu), size=1.1), faces=[(c(6, 11), "bigHappy")]),
                      LEO(-1.4, -10.0, "deadpan", yaw=45, faces=[(c(6, 11), "dotSmile")])],
  med(0, -10.2, side=0.6, dist=9.0, h=3.6, ty=3.0), vfx=SQUARE(), crowds=SQ_CROWD(12))
cu = c(7)
S("grandmaName", cu, "day", [], cam([0, 7.85, BZ], [-0.5, 7.4, -18.2], push=0.1), vfx=SQUARE(), crowds=SQ_CROWD(13))
cu = c(7, 6)
S("beforeBorn", cu, "day", [LEO(1.2, -15.0, "blank", yaw=-5, faces=[(c(7, 8), "worried")], look=[0.0, -0.03])], cam([0.9, 5.4, -16], [2.0, 3.6, -8.6], push=0.06),
  vfx=SQUARE(), crowds=SQ_CROWD(14))

# ================================================================ C. Grandma's pocket (8)
cu = c(8)
S("pocket", cu, "home", [GMA(1.8, -6.6, "dotSmile", yaw=-20, glow={"hand": "pocket"}), LEO(-2.0, -5.8, "deadpan", yaw=30, look=[0.04, 0])],
  med(0, -6.2, side=1.4, dist=10.5, h=4.4, ty=3.6))
cu = c(8, 7)
S("embarrassing", cu, "home", [LEO(-2.0, -5.8, "deadpan", yaw=20, faces=[(c(8, 9), "nervous")], look=[0.05, 0.0])], leoC(-2.0, -5.8, side=-1.6, dist=6.4))

# ================================================================ D. Mia and the dark (9-10)
cu = c(9)
S("andMia", cu, "dusk", [MIA(0.4, -52.0, "worried", yaw=-10, look=[0.03, 0.0])], miaC(0.4, -52.0, side=-1.0, dist=5.6, whip=3), vfx=STREET(), crowds=ST_CROWD(1))
cu = c(9, 5)
S("scared", cu, "dusk", [MIA(0.4, -52.0, "nervous", yaw=-30, look=[-0.04, -0.01], faces=[(c(9, 8), "worried")])], miaC(0.4, -52.0, side=1.6, dist=5.0), vfx=STREET(), crowds=ST_CROWD(2))
cu = c(10); sfx(cu, "riser_fear", 0, -12)
S("lamp", cu, "dusk", [MIA(-2.6, -49.0, "worried", yaw=-10, path=[{"f": 0, "pos": [-2.6, -50.0]}, {"f": 30, "pos": [-2.6, -48.8]}], faces=[(c(10, 5), "hollowShock")])],
  cam([2.4, 3.8, -60], [-4.4, 4.6, -40.0], push=0.1), vfx=STREET(), crowds=ST_CROWD(3, n=4))
cu = c(10, 6); sfx(cu, "wiatr", 0, -14, dur=2.4)
S("brokenLamp", cu, "dusk", [], cam([8.3, 6.0, LAMP_Z], [4.6, 2.6, LAMP_Z + 6.4], push=0.12), vfx=STREET(), crowds=ST_CROWD(4, n=4))

# ================================================================ E. the promise (11-14)
cu = c(11)
S("chest", cu, "dusk", [LEO(-0.6, -52.0, "smug", yaw=10, clips=[("heart", c(11, 2))], faces=[(c(11, 3), "happyArcs")])],
  leoC(-0.6, -52.0, side=1.0, dist=5.8, ty=3.4, h=2.6), vfx=STREET(), crowds=ST_CROWD(5))
cu = c(11, 6)
S("always", cu, "dusk", [LEO(-1.3, -52.0, "dotSmile", yaw=35, clips=[("heart", -1000)], talk=True), MIA(1.3, -52.2, "mouthSmall", yaw=-35, look=[-0.04, -0.03], faces=[(c(11, 9), "dotSmile")])],
  med(0, -52.1, side=-0.8, dist=9.2, h=3.4, ty=2.8), vfx=STREET(), crowds=ST_CROWD(6))
cu = c(12); sfx(cu, "riser_burst", 0, -9, lead=0.4)
S("litUp", cu, "dusk", [LEO(-0.4, -52.0, "hollowShock", yaw=10, clips=[("showHand", 0)], glow=GLOW(on=3, size=1.7, light=1.6), faces=[(c(12, 2), "bigHappy")])],
  leoC(-0.4, -52.0, side=2.2, dist=6.4, ty=3.3, h=3.6), vfx=STREET(), crowds=ST_CROWD(7))
cu = c(12, 5)
S("squint", cu, "dusk", [MIA(0.6, -52.0, "laugh", yaw=-25, clips=[("handUpQuick", c(12, 7))], faces=[(c(12, 8), "eyesClosedTalk")]), ], miaC(0.6, -52.0, side=-1.2, dist=5.4), vfx=STREET(), crowds=ST_CROWD(8))
cu = c(13)
S("easy", cu, "dusk", [LEO(0.2, -52.0, "smug", yaw=-10, clips=[("wave", c(13, 1))], glow=GLOW(size=1.0))], leoC(0.2, -52.0, side=-1.2, dist=6.6, whip=-3), vfx=STREET(), crowds=ST_CROWD(9))
cu = c(13, 3); sfx(cu, "kroki", 0, -10, dur=2.4)
S("walkOnce", cu, "dusk", [LEO(-1.0, -50, "happyArcs", yaw=None, clips=[("walk", -1000)], glow=GLOW(), path=[{"f": 0, "pos": [-1.2, -48]}, {"f": 75, "pos": [-3.2, -58]}]),
                           MIA(1.6, -50, "dotSmile", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [1.4, -48.4]}, {"f": 75, "pos": [-0.6, -58.4]}])],
  cam([-0.6, 3.0, -52], [0.6, 3.7, -65.0], push=0.06), vfx=STREET(), crowds=ST_CROWD(10))
cu = c(14); sfx(cu, "trzask", L(c(14, 3), cu), -12)
S("walkedHome", cu, "night", [MIA(-8.8, DZ_ - 0.4, "bigHappy", yaw=60, lift=BASE, clips=[("wave", 2)]), LEO(-4.4, DZ_ + 3.4, "dotSmile", yaw=25, clips=[("showHand", 0)], glow=GLOW(size=1.2))],
  cam([-6.2, 3.2, DZ_ + 1.4], [0.8, 4.0, DZ_ + 10.5], push=0.1), vfx=STREET(open_=True, night=True))
cu = c(14, 4)
S("stillGlowing", cu, "night", [LEO(-4.4, DZ_ + 3.4, "blank", yaw=20, clips=[("showHand", 0)], glow=GLOW(size=1.2), faces=[(c(14, 5), "hollowShock")], look=[-0.04, 0.03])],
  leoC(-4.4, DZ_ + 3.4, side=2.2, dist=6.2, ty=3.3), vfx=STREET(night=True))

# ================================================================ F. next morning (15-17)
cu = c(15)
S("morning", cu, "morning", [LEO(1.4, -15.5, "neutralTalk", yaw=-8, glow=GLOW(), faces=[(c(15, 3), "blank")])], cam([1.0, 4.6, -17], [2.4, 3.8, -6.4], push=0.08),
  vfx=SQUARE(leo=True), crowds=SQ_CROWD(15))
cu = c(15, 5); sfx(cu, "camera_shutter", 2, -6)
S("leoName", cu, "morning", [], cam([0, 6.6, BZ], [0.8, 6.4, -17.0], push=0.12, whip=-3), vfx=SQUARE(leo=True), crowds=SQ_CROWD(16))
cu = c(15, 8)
S("underGrandma", cu, "morning", [LEO(0.4, -15.0, "scream", yaw=0, faces=[(c(15, 9), "hollowShock")], glow=GLOW())], leoC(0.4, -15.0, side=1.2, dist=6.0, shake=IMPACT(2)),
  vfx=SQUARE(leo=True), crowds=SQ_CROWD(17, mood="stunned"))
cu = c(16)
S("ottoPoints", cu, "morning", [OTTO(0.8, -12.0, "laugh", yaw=-25, clips=[("pointUp", c(16, 1))], talk=[0, 30])], leoC(0.8, -12.0, side=-1.6, dist=6.6, whip=3),
  vfx=SQUARE(leo=True), crowds=SQ_CROWD(18, mood="cheer"))
cu = c(16, 4); sfx(cu, "oklaski", 0, -16, dur=2.0)
S("laughing", cu, "morning", [OTTO(-1.2, -12.0, "laugh", yaw=-160, clips=[("pointUp", 0)], talk=True)], cam([0, 6.0, BZ], [1.8, 3.6, -4.6], push=0.1),
  vfx=SQUARE(leo=True), crowds=SQ_CROWD(19, mood="cheer", cheer=0.35))
cu = c(17)
S("shoes", cu, "morning", [MIA(0.4, -11.0, "worried", yaw=-8, look=[0.0, 0.06], faces=[(c(17, 4), "nervous")])], miaC(0.4, -11.0, side=1.0, dist=5.0, ty=2.4, h=3.6),
  vfx=SQUARE(leo=True), crowds=SQ_CROWD(20, mood="worried"))
cu = c(17, 6)
S("herFault", cu, "morning", [LEO(-1.3, -11.0, "worried", yaw=40, glow=GLOW(), look=[0.04, 0.03]), MIA(1.3, -11.0, "nervous", yaw=-30, look=[0.0, 0.06])],
  med(0, -11.0, side=-0.6, dist=9.0, h=3.4, ty=2.8), vfx=SQUARE(leo=True), crowds=SQ_CROWD(21))

# ================================================================ G. ten more times (18-22)
cu = c(18); sfx(cu, "kroki", 0, -9, dur=2.6); sfx(cu, "clock_tick", 0, -10)
S("tenTimes", cu, "day", [LEO(-1.0, -50, "angryFrown", yaw=None, clips=[("walk", -1000)], glow=GLOW(), path=[{"f": 0, "pos": [-1.0, -46]}, {"f": 70, "pos": [-3.0, -58]}]),
                          MIA(1.6, -50, "worried", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [1.6, -46.4]}, {"f": 70, "pos": [-0.4, -58.4]}])],
  cam([0.4, 3.0, -52], [2.8, 3.8, -65.0], push=0.06), vfx=STREET(), crowds=ST_CROWD(11))
cu = c(18, 4); sfx(cu, "kroki", 0, -9, dur=2.0)
S("again", cu, "dusk", [LEO(-1.0, -50, "angryTalk", yaw=None, clips=[("walk", -1000)], glow=GLOW(), path=[{"f": 0, "pos": [-1.2, -60]}, {"f": 60, "pos": [-1.2, -48]}]),
                        MIA(1.6, -50, "nervous", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [1.4, -60.4]}, {"f": 60, "pos": [1.4, -48.4]}])],
  cam([0, 3.2, -52], [2.4, 3.8, -40.0], push=0.12, whip=4), vfx=STREET(), crowds=ST_CROWD(12))
cu = c(19)
S("jelly", cu, "dusk", [LEO(0.2, -52.0, "nervous", yaw=0, clips=[("jelly", 0)], glow=GLOW(), faces=[(c(19, 2), "worried")])], leoC(0.2, -52.0, side=1.4, dist=7.2, ty=3.0, h=3.4),
  vfx=STREET(), crowds=ST_CROWD(13))
cu = c(19, 4)
S("stillGlowing2", cu, "dusk", [LEO(0.2, -52.0, "deadpan", yaw=5, clips=[("jelly", 0), ("showHand", 1)], glow=GLOW(size=1.2), look=[-0.04, 0.03])], leoC(0.2, -52.0, side=2.0, dist=6.2, ty=3.2),
  vfx=STREET(), crowds=ST_CROWD(14))
cu = c(20); sfx(cu, "whoosh_quick", L(c(20, 2), cu), -6)
S("hide", cu, "dusk", [LEO(-0.4, -54.0, "angryFrown", yaw=15, glow={"hand": "pocket", "size": 1.0}, faces=[(c(20, 4), "grittedAngry")])],
  leoC(-0.4, -54.0, side=1.2, dist=6.4, ty=3.0, h=3.4), vfx=STREET(), crowds=ST_CROWD(15))
cu = c(20, 7)
S("takeBack", cu, "dusk", [LEO(-1.4, -54.0, "scream", yaw=45, glow={"hand": "pocket"}, talk=True), MIA(1.4, -54.6, "hollowShock", yaw=-40, look=[-0.04, -0.02])],
  med(0, -54.3, side=0.8, dist=9.0, h=3.4, ty=2.8, shake=IMPACT(4)), vfx=STREET(), crowds=ST_CROWD(16))
cu = c(21); sfx(cu, "trzask", L(c(21, 3), cu) + 4, -6)
S("runsInside", cu, "dusk", [MIA(-3.0, DZ_ + 6, "scream", yaw=None, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-2.0, DZ_ + 7.0]}, {"f": 34, "pos": [-6.6, DZ_ + 0.6]}]),
                             LEO(2.6, DZ_ + 9.0, "worried", yaw=-50, glow={"hand": "pocket"})],
  cam([-5.0, 3.0, DZ_ + 2.0], [3.0, 4.2, DZ_ + 11.5], push=0.08), vfx=STREET(open_=True))
cu = c(22)
S("didntGoOut", cu, "dusk", [LEO(0.4, -56.0, "worried", yaw=-15, glow={"hand": "pocket", "size": 1.0}, faces=[(c(22, 4), "nervous")], look=[0.0, 0.05])],
  leoC(0.4, -56.0, side=-1.0, dist=5.6, ty=2.9, h=3.3), vfx=STREET(), crowds=ST_CROWD(17))

# ================================================================ H. Grandma's kitchen (23-28)
cu = c(23)
S("askGrandma", cu, "home", [LEO(-1.6, -6.2, "worried", yaw=40, clips=[("showHand", c(23, 4))], glow=GLOW(), talk=True), GMA(1.7, -6.6, "dotSmile", yaw=-40, glow={"hand": "pocket"})],
  med(0, -6.4, side=-1.0, dist=10.5, h=4.2, ty=3.5))
cu = c(23, 6)
S("switchOff", cu, "home", [LEO(-1.6, -6.2, "nervous", yaw=20, clips=[("showHand", 0)], glow=GLOW(), talk=True)], leoC(-1.6, -6.2, side=2.0, dist=6.4, ty=3.3))
cu = c(24)
S("pullOut", cu, "home", [GMA(1.7, -6.6, "dotSmile", yaw=-25, glow={"hand": "pocket", "off": L(c(24, 3), cu)})], gmaC(1.7, -6.6, side=-1.2, dist=7.6, ty=3.6, h=4.2))
cu = c(24, 4)
S("herHand", cu, "home", [GMA(1.7, -6.6, "happyArcs", yaw=-25, clips=[("showHand", 0)], glow=GLOW(on=1, size=1.2))], gmaC(1.7, -6.6, side=1.6, dist=8.2, ty=3.9))
cu = c(24, 8)
S("likeMine", cu, "home", [LEO(-1.6, -6.2, "hollowShock", yaw=15, clips=[("showHand", 0)], glow=GLOW(size=1.1), faces=[(c(24, 11), "blank")])], leoC(-1.6, -6.2, side=2.2, dist=6.4, ty=3.3, whip=-3))
cu = c(25)
S("promisedMom", cu, "home", [GMA(-7.6, -6.6, "happyArcs", yaw=30, clips=[("showHand", 0)], glow=GLOW(size=1.1), talk=True)],
  cam([-8.4, 4.1, -7.6], [-4.4, 4.7, -0.6], push=0.06))
cu = c(25, 8); sfx(cu, "click", 4, -8)
S("stillBaking", cu, "home", [GMA(-7.6, -6.6, "smug", yaw=20, glow=GLOW(), talk=True, faces=[(c(25, 9), "laugh")])], gmaC(-7.6, -6.6, side=1.4, dist=7.4))
cu = c(26); sfx(cu, "click", 6, -5); sfx(cu, "bell_pop", 8, -9)
S("clicked", cu, "home", [LEO(0.6, -6.0, "hollowShock", yaw=-10, clips=[("pointUp", c(26, 1))], faces=[(c(26, 2), "bigHappy")], glow=GLOW())], leoC(0.6, -6.0, side=1.2, dist=6.2, ty=3.7, whip=4))
cu = c(26, 3)
S("noLastDay", cu, "home", [LEO(0.6, -6.0, "bigHappy", yaw=10, talk=True, glow=GLOW())], leoC(0.6, -6.0, side=-1.4, dist=6.4))
cu = c(26, 8); sfx(cu, "clock_tick", 0, -9)
S("neverOut", cu, "home", [LEO(0.4, -6.4, "happyArcs", yaw=0, glow=GLOW(size=1.1), clips=[("showHand", 2)], talk=True)], cam([0.3, 5.2, -7.2], [1.6, 3.4, 1.4], push=0.06))
cu = c(27)
S("twoHands", cu, "home", [LEO(-1.9, -6.2, "dotSmile", yaw=10, clips=[("handUpInL", 2)], glow={"hand": "L", "size": 0.9}),
                           GMA(1.9, -6.4, "happyArcs", yaw=-10, clips=[("handUpInR", 2)], glow=GLOW(size=0.9))],
  med(0, -6.3, side=0.4, dist=12.4, h=4.2, ty=3.7))
cu = c(27, 5)
S("nextToMine", cu, "home", [LEO(-1.9, -6.2, "happyArcs", yaw=12, clips=[("handUpInL", -1000)], glow={"hand": "L", "size": 0.9}),
                             GMA(1.9, -6.4, "dotSmile", yaw=-12, clips=[("handUpInR", -1000)], glow=GLOW(size=0.9))],
  cam([-0.1, 3.6, -6.0], [0.3, 4.0, 3.2], push=0.06))
cu = c(28); sfx(cu, "klucze", 6, -7)
S("keys", cu, "home", [GMA(8.8, -7.8, "smug", yaw=-30, clips=[("showHand", 0)], glow=GLOW(size=1.0, light=1.4), talk=True)], cam([8.0, 4.4, -8.2], [6.6, 4.7, -0.8], push=0.06))
cu = c(28, 5)
S("leoLaughs", cu, "home", [LEO(-1.0, -6.0, "laugh", yaw=20, glow=GLOW(), faces=[(c(28, 7), "bigHappy")])], leoC(-1.0, -6.0, side=1.6, dist=6.2))

# ================================================================ I. the finale (29-32)
cu = c(29); sfx(cu, "fontanna", 0, -12, dur=4.0)
S("fountain", cu, "night", [LEO(-0.8, FZ + 6.8, "dotSmile", yaw=15, clips=[("handUpQuick", 0)], glow=GLOW(size=1.4, light=1.6))],
  cam([-0.4, 3.4, FZ + 3.0], [2.6, 4.0, FZ + 15.0], push=0.12), vfx=SQUARE(leo=True, night=True))
cu = c(29, 7)
S("flashlight", cu, "night", [LEO(-1.6, FZ + 6.5, "happyArcs", yaw=40, clips=[("handUpQuick", -1000)], glow=GLOW(size=1.3, light=1.6)),
                              MIA(3.0, FZ + 8.0, "bigHappy", yaw=None, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [5.5, FZ + 11.0]}, {"f": 30, "pos": [1.0, FZ + 7.2]}])],
  cam([-0.4, 2.8, FZ + 6.8], [-0.4, 3.4, FZ + 15.5], push=0.08), vfx=SQUARE(leo=True, night=True))
cu = c(30)
S("ottoNight", cu, "night", [OTTO(1.8, -15.5, "blank", yaw=-15, clips=[("pointUp", 2)], faces=[(c(30, 3), "worried")])], cam([1.6, 4.4, -17], [0.4, 3.4, -7.0], push=0.08),
  vfx=SQUARE(leo=True, night=True))
cu = c(30, 6)
S("wave", cu, "night", [LEO(-1.2, -13.0, "happyArcs", yaw=-30, clips=[("wave", 0)], glow=GLOW(size=1.4)), OTTO(2.2, -14.0, "blank", yaw=-60)],
  leoC(-1.2, -13.0, side=-1.6, dist=7.0), vfx=SQUARE(leo=True, night=True))
cu = c(31); sfx(cu, "kroki", 0, -12, dur=2.0)
S("pastLamp", cu, "night", [LEO(2.4, LAMP_Z + 2, "dotSmile", yaw=None, clips=[("walk", -1000)], glow=GLOW(size=1.4, light=1.6), path=[{"f": 0, "pos": [3.2, LAMP_Z + 4]}, {"f": 60, "pos": [3.2, LAMP_Z - 2]}]),
                           MIA(5.8, LAMP_Z + 2, "happyArcs", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [5.8, LAMP_Z + 3.6]}, {"f": 60, "pos": [5.8, LAMP_Z - 2.4]}])],
  cam([4.4, 3.2, LAMP_Z + 1], [2.0, 3.8, LAMP_Z - 9.5], push=0.06), vfx=STREET(night=True))
cu = c(31, 4); sfx(cu, "pop_soft_in", 6, -6)
S("bunnies", cu, "night", [MIA(5.8, -54.0, "laugh", yaw=-35, clips=[("handUpQuick", 0)]), LEO(3.0, -56.0, "happyArcs", yaw=30, clips=[("handUpQuick", 0)], glow=GLOW(size=1.3, light=1.8))],
  cam([8.2, 4.0, -55.2], [1.4, 3.8, -48.4], push=0.08), vfx=STREET(bunny=True, night=True))
cu = c(32)
S("toCamera", cu, "night", [LEO(-4.6, DZ_ + 3.0, "dotSmile", yaw=10, clips=[("showHand", 2)], glow=GLOW(size=1.2), faces=[(c(32, 1), "happyArcs")])],
  leoC(-4.6, DZ_ + 3.0, side=2.0, dist=6.0, ty=3.4), vfx=STREET(open_=True, window=True, night=True))
cu = c(32, 2); sfx(cu, "blask", 4, -10)
S("finale", cu, "night", [LEO(-3.2, DZ_ + 4.4, "happyArcs", yaw=40, clips=[("showHand", -1000)], glow=GLOW(size=1.2)), MIA(-8.8, DZ_ - 0.4, "bigHappy", yaw=60, lift=BASE, clips=[("wave", 2)])],
  cam([-7.0, 5.4, DZ_ + 0.4], [0.4, 4.4, DZ_ + 9.0], push=0.0, to=[2.6, 5.4, DZ_ + 14.0]), vfx=STREET(open_=True, window=True, night=True))

# ================================================================ extra sounds (every action has one)
EXTRA = {"rule": [("blask", 2, -9)], "palm": [], "give": [("pop_soft_in", 6, -6)], "otto": [("pop_b", 4, -8)], "grandmaName": [("click", 4, -8)],
         "pocket": [("loading_soft", 0, -14)], "brokenLamp": [("click", 10, -7), ("click", 18, -9)], "chest": [("pop_b", 6, -6)], "jelly": [("pisk", 6, -12)],
         "takeBack": [("whoosh_air", 0, -8)], "twoHands": [("blask", 3, -9)], "fountain": [("bell_pop", 2, -9)], "bunnies": [("pop_c", 16, -8)], "finale": [("transition", 0, -10)]}
for s_ in shots:
    for kind, at_, gain in EXTRA.get(s_["id"].split("_", 1)[1], []):
        s_.setdefault("sfx", []).append({"type": kind, "at": at_, "gain": gain})

# ================================================================ last pass: living faces
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

story = {"audio": "audio/promise.wav", "width": 720, "height": 1280, "names": ["Mia", "Otto", "Grandma", "Leo", "I", "PROMISE", "BREAKER"], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
