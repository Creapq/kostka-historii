"""story.json dla „W moim mieście dziadek usypia wulkan” (zgłoszenie #16).
usage: python projects/wulkan/make_story.py   (z folderu studio)
Trzy miejsca: plac (sunnyStreet o zmierzchu, z tablicą nad ulicą), dom Hani (set kitchen, wystrój "full") i zbocze wulkanu
(set volcano z łąką, drzewami i ścieżką; zachód słońca, potem noc z gwiazdami)."""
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
DUSK = {"sky": {"top": "#4a6ab8", "horizon": "#ffb48a", "gradientHeight": 0.5, "haze": "#f4c0a8", "hazeHeight": 0.06, "cloudLight": "#ffd8c8", "cloudDark": "#a888b0", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#e8c0b8", "density": 0.0032},
        "lights": {"hemi": {"sky": "#c0c8f0", "ground": "#b0a0a8", "intensity": 1.0}, "key": {"color": "#ffb888", "intensity": 2.5, "from": [0.5, 0.3, 0.75], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.7, "threshold": 0.92}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 0.99, 0.96], "gamma": 1, "vignette": 0.12}}}
HOME_L = {"lights": {"hemi": {"sky": "#e8ddd2", "ground": "#8a7a6a", "intensity": 1.5}, "key": {"color": "#ffe2bc", "intensity": 2.4, "from": [-0.5, 0.6, 0.7], "shadow": True}},
          "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.26, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.1, "contrast": 1.02, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.94], "gamma": 1, "vignette": 0.1}}}
SUNSET = {"sky": {"top": "#7a5ac0", "horizon": "#ffa070", "gradientHeight": 0.55, "haze": "#ffb090", "hazeHeight": 0.08, "cloudLight": "#ffd0c0", "cloudDark": "#a070b0", "cloudCover": 0.4, "cloudScale": 1.3, "cloudSeed": 9},
          "fog": {"color": "#f0b0a0", "density": 0.0022},
          "lights": {"hemi": {"sky": "#d0b0e8", "ground": "#8a7a6a", "intensity": 1.1}, "key": {"color": "#ffb070", "intensity": 2.4, "from": [0.45, 0.22, 0.75], "shadow": True}},
          "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.4, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.15, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.05, 0.98, 0.95], "gamma": 1, "vignette": 0.12}}}
NIGHT = {"sky": {"top": "#101846", "horizon": "#4a3e86", "gradientHeight": 0.55, "haze": "#5a4a90", "hazeHeight": 0.06, "cloudLight": "#6a60a8", "cloudDark": "#2a2860", "cloudCover": 0.2, "cloudScale": 1.3, "cloudSeed": 9},
         "fog": {"color": "#38306a", "density": 0.0016},
         "lights": {"hemi": {"sky": "#7080c8", "ground": "#3a4258", "intensity": 1.25}, "key": {"color": "#b8c4ff", "intensity": 1.9, "from": [0.35, 0.5, 0.75], "shadow": True}},
         "post": {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.45, "radius": 0.85, "threshold": 0.88}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.2, "contrast": 1.03, "lift": [0, 0, 0.01], "gain": [0.98, 1.0, 1.06], "gamma": 1, "vignette": 0.14}}}

PLAC_P = {"road": 7, "pavement": 4, "walls": ["#f3d27a", "#e9a98f", "#a9cbe0", "#b8d8b0", "#d9785c", "#f0c0a8"]}
DOM_P = {"table": None, "chairs": [], "window": {"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.95, "sky": "#f6c8a0"}}
GORA_P = {"distance": 120, "radius": 62, "height": 70, "ground": "#6ab04c", "groundDark": "#4a8a3a", "rock": "#9a6454", "rockDark": "#5a3a3a", "lavaGlow": 0.9, "cracks": 46,
          "houses": None, "smoke": False,
          "meadow": {"flowers": 520, "trees": 18, "zFrom": 34, "zTo": -24, "path": 3.2}}
SCENES = {
    "plac": dict(set="sunnyStreet", setParams=PLAC_P, look="SUNNY_TOY", lookOverrides=DUSK, shadow={"focus": [0, 0, -10], "extent": 40}),
    "dom": dict(set="kitchen", setParams=DOM_P, look="INTERIOR_NEUTRAL", lookOverrides=HOME_L, shadow={"focus": [0, 3, -4], "extent": 26}),
    "zachod": dict(set="volcano", setParams=GORA_P, look="SUNNY_TOY", lookOverrides=SUNSET, shadow={"focus": [0, 0, -10], "extent": 40}),
    "noc": dict(set="volcano", setParams={**GORA_P}, look="SUNNY_TOY", lookOverrides=NIGHT, shadow={"focus": [0, 0, -10], "extent": 40}),
}

# ---------------------------------------------------------------- aktorzy i kamera
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), talk=False, **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": cl, "word": w} if isinstance(w, int) and w >= 0 else {"clip": cl, "at": -w - 1000}) for cl, w in clips]
    if talk: a["talk"] = True
    a.update(kw); return a
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "yawn": "eyesClosedTalk"}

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
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.2, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def kid(x, z, side=1.2, dist=6.4, lift=0.0, ty=2.5, h=3.0, **kw): return cam([x, ty + lift, z], [x + side, h + lift, z + dist], **kw)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=60: [{"f0": f, "f1": f + n, "ampDeg": [0.25, 0.25], "mode": "random", "decay": 0.9}]

def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, **kw}
def cat(x, z, yaw=0, pose="sit", size=1.3, to=None, f0=0, f1=40, **kw):
    d = {"type": "cat", "pos": [x, z], "yaw": yaw, "pose": pose, "size": size, "color": "#4c4854", "belly": "#726e7c", "stripe": "#34303c", **kw}
    if to: d.update(to=list(to), f0=f0, f1=f1)
    return d
def steam(pos, n=10, spread=5, rise=50, size=22, color="#efe9f0", op=0.55, period=150): return {"type": "steam", "pos": list(pos), "count": n, "spread": spread, "rise": rise, "size": size, "color": color, "opacity": op, "period": period}

# ---------------------------------------------------------------- plac: tablica nad ulicą, ławka, wulkan na horyzoncie
SZ_, SY_ = -22.0, 12.4          # tablica: z i wysokość środka
FAR = [0, 0, -400]
def SIGNP(mode="ok", at=None):
    """tablica 'WULKAN ŚPI' (zielona) -> 'WULKAN SIĘ BUDZI' (czerwona, drży). mode: ok | red | change (zmiana na klatce at)"""
    def plate(red, **mv):
        it = dict(shape="plate", size=[8.6, 4.3, 0.3], color="#4a3a30", pos=[0, SY_, SZ_], text="WULKAN SIĘ|BUDZI" if red else "WULKAN|ŚPI", bg="#e03030" if red else "#3ad07a", ink="#ffffff" if red else "#0e3a1e")
        if red: it["wobble"] = {"axis": "z", "amp": 1.6, "period": 9}
        it.update(mv); return it
    def glow(red, **mv):
        it = dict(shape="box", size=[9.0, 4.7, 0.06], color="#ff4020" if red else "#40ff90", glow=0.8, pos=[0, SY_, SZ_ - 0.22]); it.update(mv); return it
    if mode == "ok": return [plate(False), glow(False)]
    if mode == "red": return [plate(True), glow(True)]
    far = lambda it: {**it, "pos": [0, it["pos"][1], -500]}
    out = [plate(False, to=[0, SY_, -500], f0=at, f1=at + 1), glow(False, to=[0, SY_, -500], f0=at, f1=at + 1)]
    out += [{**far(plate(True)), "to": [0, SY_, SZ_], "f0": at, "f1": at + 1}, {**far(glow(True)), "to": [0, SY_, SZ_ - 0.22], "f0": at, "f1": at + 1}]
    return out
GATE = [dict(shape="cyl", pos=[sx * 5.6, 6.0, SZ_], size=[0.32, 12.0], color="#4a3a30") for sx in (-1, 1)]
BENCH_X, BENCH_Z = 3.6, -9.2
BENCH = [box([BENCH_X, 1.7, BENCH_Z], [3.4, 0.25, 1.2], "#d88a2a"), box([BENCH_X, 2.5, BENCH_Z - 0.5], [3.4, 1.1, 0.2], "#a85a22"),
         box([BENCH_X - 1.3, 0.8, BENCH_Z], [0.3, 1.6, 1.0], "#4a3a30"), box([BENCH_X + 1.3, 0.8, BENCH_Z], [0.3, 1.6, 1.0], "#4a3a30")]
BENCH_TOP = 1.83
def PLAC(sign="ok", at=None, smoke=1.0, bench=True):
    """wyposażenie placu: tablica na słupach, ławka, wulkan na horyzoncie z dymem"""
    it = list(GATE) + SIGNP(sign, at)
    if bench: it += BENCH
    it += [dict(shape="cone", pos=[0, 52, -250], size=[75, 105], color="#a8644e")]
    big = smoke > 1
    return [props(*it), steam([0, 104, -250], n=16 if big else 8, spread=14 if big else 5, rise=70 if big else 45, size=34 if big else 18, color="#6a5a66" if big else "#f0eaf2", op=0.7 if big else 0.5)]
def AUD(seed=1, mood="calm", cheer=0.0, n=9):
    """publiczność z obu stron środka placu, zwrócona do środka + spacerowicze w tle"""
    return [crowd([-6.2, -22.5, -3.8, -15], n, "water", 90, seed, mood=mood, cheer=cheer), crowd([3.8, -22.5, 6.2, -15], n, "fire", -90, seed + 3, mood=mood, cheer=cheer),
            crowd([-5, -80, 6, -34], 12, "water", 0, seed + 5, mood="calm", walk=0.5, walkDir=0, bothWays=True)]

# ---------------------------------------------------------------- dom: okno z wulkanem (płaska sylwetka tuż przed szybą)
def WINVOLC():
    x = -15.28
    return [box([x, 6.45, -5.5], [0.1, 0.9, 4.6], "#8a5848"), box([x - 0.02, 7.3, -5.5], [0.1, 0.8, 3.4], "#7a4a3c"), box([x - 0.04, 8.05, -5.5], [0.1, 0.7, 2.2], "#6a3e34"),
            box([x - 0.06, 8.6, -5.5], [0.1, 0.4, 1.0], "#5a342e"), box([x - 0.08, 8.9, -5.5], [0.1, 0.2, 0.7], "#ff7a2a", glow=0.9)]
def HOME(extra=()): return [props(*WINVOLC(), *extra), steam([-15.1, 9.0, -5.5], n=5, spread=0.6, rise=4, size=2.2, color="#ffffff", op=0.55, period=90)]

# ---------------------------------------------------------------- wulkan: domek Hani, chmura-szlafmyca
def VILL(night=False):
    """miasteczko u stóp wulkanu: żółty domek Hani (okiennice) i kilka kolorowych domków; wieczorem świecą okna"""
    wincol, g = ("#ffd070", 1.0) if night else ("#9ac8e8", 0.0)
    it = list(HOUSE)
    if night: it += [box([7, 3.2, -28.95], [1.0, 1.1, 0.04], "#ffd070", glow=1.0)]
    for (x, z, col, roof) in ((-17, -36, "#e86a5a", "#8a3a3a"), (-26, -46, "#58b0e0", "#3a5a9a"), (21, -44, "#f0a0c8", "#a8506a"), (31, -32, "#8ed880", "#3a8a4a"), (-9, -52, "#f2b0502"[:7], "#b04a2a")):
        it += [box([x, 2.3, z], [6, 4.6, 5], col), dict(shape="cone", pos=[x, 6.0, z], size=[4.6, 2.8], color=roof), box([x, 2.6, z + 2.53], [1.0, 1.2, 0.04], wincol, glow=g), box([x + 1.7, 1.4, z + 2.53], [0.9, 2.2, 0.04], "#5a3a22")]
    return it
HOUSE = [box([7, 2.4, -32], [7, 4.8, 6], "#f6d030"), dict(shape="cone", pos=[7, 6.4, -32], size=[5.6, 3.2], color="#d4483a"), box([7, 1.6, -28.97], [1.4, 3.2, 0.06], "#5a3a22"),
         box([4.9, 2.9, -28.97], [1.0, 1.4, 0.06], "#3a6ad8"), box([9.1, 2.9, -28.97], [1.0, 1.4, 0.06], "#3a6ad8")]
CRATER = [0, 66, -120]
def CAP(at):
    """chmura na czubku wulkanu jak szlafmyca: pojawia się na klatce at"""
    far = lambda p: [p[0], p[1], -900]
    its = []
    for (x, y, z, r) in ((0, 70.5, -120, 7.5), (-6.5, 68.5, -120, 5.2), (6.5, 68.5, -120, 5.2), (0, 76.5, -120, 5.0), (10, 74, -118, 3.2)):
        its.append(dict(shape="sphere", pos=far([x, y, z]), to=[x, y, z], f0=at, f1=at + 6, size=[r], color="#f6f2fa"))
    return its

# ---------------------------------------------------------------- ujęcie
MANUAL_SFX = {}
def sfx(cue, kind, at_=0, gain=-4, **kw): MANUAL_SFX.setdefault(cue, []).append({"type": kind, "at": at_, "gain": gain, **kw})
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), **over):
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if scene in ("zachod", "noc"): vfx = [props(*VILL(scene == "noc"))] + list(vfx)
    if scene == "noc": vfx = list(vfx) + [{"type": "stars", "count": 520, "radius": 1500, "size": 3.6, "opacity": 0.95}]
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    s.update(over)
    ex = list(MANUAL_SFX.get(cue, []))
    keys = camera.get("keys", [])
    if any(k.get("f") == -1 for k in keys): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if shots and shots[-1]["set"] != s["set"]: ex.append({"type": "transition", "at": 0, "gain": -5})
    pops = ["pop_soft", "pop_c", "pop_soft_in", "pop_b"]
    for a in actors:
        for fc in a["faces"][1:2]:
            if "word" in fc: ex.append({"type": pops[(len(shots) + fc["word"]) % 4], "word": fc["word"], "gain": -8})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"
    shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)     # klatka lokalna słowa w ujęciu zaczynającym się na cue
HANIA = lambda x, z, face="neutralTalk", **k: A("hania", x, z, k.pop("yaw", 0), face, **k)
DZ = lambda x, z, face="neutralTalk", ch="dziadek", **k: A(ch, x, z, k.pop("yaw", 0), face, **k)
BAK = lambda x, z, face="neutralTalk", **k: A("burmistrz", x, z, k.pop("yaw", 0), face, **k)
HY = 2.85   # wysokość głowy Hani
SY = 6.7    # środek głowy burmistrza na ławce (4.85 + ławka)

# ================================================================ A. zasada (1-2)
cu = c(1); sfx(cu, "nucenie", 0, -10, dur=1.8)
S("rule", cu, "plac", [DZ(0.4, -10, "happyArcs", yaw=8, clips=[("heart", 0)], look=[0.0, 0.0])], cam([0.2, 4.2, -10], [2.2, 4.7, -2.4], push=0.12, whip=3), vfx=PLAC("ok"), crowds=AUD(1))
cu = c(1, 5)
S("volcanoSleeps", cu, "plac", [DZ(0.4, -10, "happyArcs", yaw=0, clips=[("heart", 0)])], cam([0, 26, -94], [0.4, 3.2, 5.5], push=0, to=[0.4, 3.4, 0.5]), vfx=PLAC("ok"), crowds=AUD(2))
cu = c(2); sfx(cu, "oklaski", 0, -14, dur=2.2)
S("thanks", cu, "plac", [], cam([0, 4.2, -14], [0.4, 3.8, -2.5], push=0.14), vfx=PLAC("ok"), crowds=AUD(3, "cheer", 0.7, 10))
cu = c(2, 9)
S("front", cu, "plac", [HANIA(-3.2, -9.2, "bigHappy", yaw=40, faces=[(c(2, 11), "dotSmile")], talk=True), DZ(0.8, -11, "happyArcs", yaw=-10, clips=[("heart", 0)])], kid(-3.2, -9.2, side=3.4, dist=5.6, whip=-5), vfx=PLAC("ok"), crowds=AUD(4, "cheer", 0.7, 10))

# ================================================================ B. w kuchni (3-9)
cu = c(3); sfx(cu, "nucenie", 0, -9, dur=2.2)
S("kitchen", cu, "dom", [DZ(-7.2, -4.2, "happyArcs", yaw=0, clips=[("heart", 0)]), HANIA(4.8, -4.0, "blank", yaw=-25)], cam([-9.0, 4.4, -5.0], [-1.0, 4.6, 5.6], push=0.1), vfx=HOME())
cu = c(3, 7)
S("boring", cu, "dom", [HANIA(2.6, -6.2, "deadpan", yaw=10, faces=[(c(3, 9), "blank")], look=[0.04, 0.02])], kid(2.6, -6.2, side=-1.2, dist=6.0), vfx=HOME())
cu = c(4); sfx(cu, "ziew", L(c(4, 4), cu), -4)
S("grandYawn", cu, "dom", [DZ(-1.5, -6.6, "happyArcs", yaw=-10, faces=[(c(4, 4), "yawn")], clips=[("heart", 0)])], close(-1.5, -6.6, side=2.0, dist=8.2), vfx=HOME())
cu = c(4, 5); sfx(cu, "ziew", L(c(4, 7), cu), -5)
S("catYawn", cu, "dom", [DZ(-4.4, -6.6, "yawn", yaw=40)], cam([-2.4, 3.2, -5.8], [2.2, 3.9, 3.0], push=0.1),
  vfx=HOME() + [cat(-0.9, -5.4, 20, "yawn", 1.3, yawnAt=L(c(4, 7), cu))])
cu = c(5)
S("snort", cu, "dom", [HANIA(10.4, -6.6, "laugh", yaw=-20, faces=[(c(5, 4), "bigHappy")], talk=True)], kid(10.4, -6.6, side=-2.2, dist=6.0), vfx=HOME())
cu = c(6)
S("secondVerse", cu, "dom", [DZ(-9.6, -7.4, "smug", yaw=25, clips=[("pointUp", c(6, 1))], talk=True, look=[0.04, 0])], close(-9.6, -7.4, side=-2.0, dist=8.4), vfx=HOME())
cu = c(7)
S("envy", cu, "dom", [HANIA(-1.6, -7.2, "worried", yaw=15, look=[-0.05, 0.0], talk=True)], kid(-1.6, -7.2, side=1.6, dist=6.0), vfx=HOME())
cu = c(7, 6)
S("proud", cu, "dom", [DZ(-8.8, -5.4, "dotSmile", yaw=-70, clips=[("heart", 0)]), HANIA(-5.8, -3.8, "worried", yaw=-50, look=[-0.05, 0])], med(-7.2, -4.8, side=1.0, dist=12.0, h=4.4, ty=3.8), vfx=HOME())
cu = c(8)
S("shySing", cu, "dom", [HANIA(0.6, -6.4, "worried", yaw=-15, talk=[c(8), c(8, 4)])], kid(0.6, -6.4, side=1.4, dist=6.2, whip=-4), vfx=HOME())
cu = c(8, 5)
S("catLeaves", cu, "dom", [HANIA(1.0, -6.6, "nervous", yaw=30)], cam([3.0, 2.8, -5.8], [3.0, 3.4, 4.0], push=0.0, to=[3.8, 3.4, 3.6]), vfx=HOME() + [cat(2.8, -5.6, 90, "walk", 1.3, to=(7.6, -5.6), f0=0, f1=L(c(8, 5), cu) + 50)])
cu = c(9)
S("paper", cu, "dom", [DZ(-4.0, -6.4, "dotSmile", yaw=80, prop="paper", clips=[("reachForward", c(9, 1))], talk=True), HANIA(-1.0, -5.6, "worried", yaw=-80, look=[-0.05, 0.0])], med(-2.2, -6.0, side=0.6, dist=12.5, h=4.4, ty=3.5), vfx=HOME())
cu = c(9, 6)
S("hide", cu, "dom", [HANIA(2.2, -6.4, "nervous", yaw=15, prop="paper", look=[0.05, 0.03])], kid(2.2, -6.4, side=-1.4, dist=6.0), vfx=HOME())
cu = c(9, 10)
S("pocket", cu, "dom", [HANIA(2.2, -6.4, "worried", yaw=20, look=[-0.05, 0.03])], kid(2.2, -6.4, side=1.4, dist=5.6), vfx=HOME())

# ================================================================ C. piątek na placu (10-13)
cu = c(10)
S("hoarse", cu, "plac", [DZ(0.2, -10, "worried", ch="dziadekSzalik", yaw=0, look=[0.04, 0.0])], close(0.2, -10, side=1.8, dist=8.0, h=4.6, ty=4.8), vfx=PLAC("ok"), crowds=AUD(5, "calm"))
cu = c(10, 5)
S("scarf", cu, "plac", [DZ(0.4, -9.6, "nervous", ch="dziadekSzalik", yaw=0), HANIA(-3.4, -9.0, "worried", yaw=30, look=[0.04, 0])], med(-1.4, -9.4, side=2.0, dist=11.5, h=4.4, ty=4.0), vfx=PLAC("ok"), crowds=AUD(6, "calm"))
cu = c(11); sfx(cu, "riser", L(c(11, 3), cu), -5, lead=1.8); sfx(cu, "dudnienie", L(c(11, 3), cu), -7)
S("signBlink", cu, "plac", [], cam([0, 9.8, -22], [0.6, 3.4, 2.0], push=0, to=[0.4, 3.4, -1.0]), vfx=PLAC("change", at=L(c(11, 3), cu), smoke=1.0), crowds=AUD(7, "calm"))
cu = c(11, 4); sfx(cu, "riser_burst", 0, -6, lead=2.0)
S("awake", cu, "plac", [HANIA(-2.4, -8.0, "hollowShock", yaw=10)], cam([0, 9.6, -22], [-0.6, 3.0, -4.0], push=0, to=[-0.2, 3.0, -6.0], shake=RUMBLE(0, 90)), vfx=PLAC("red", smoke=2), crowds=AUD(8, "panic", 0.0, 10))
cu = c(12); sfx(cu, "whoosh_quick", 0, -4)
S("mayorBench", cu, "plac", [BAK(BENCH_X, BENCH_Z + 0.3, "angryTalk", yaw=-50, lift=BENCH_TOP, clips=[("pointUp", c(12, 3))]), DZ(0.2, -10.4, "worried", ch="dziadekSzalik", yaw=20)], cam([2.0, 5.6, -9.6], [-1.0, 4.6, -1.4], push=0.12, whip=-4), vfx=PLAC("red", smoke=2), crowds=AUD(9, "worried"))
cu = c(12, 5)
S("mayorShout", cu, "plac", [BAK(BENCH_X, BENCH_Z + 0.3, "scream", yaw=-60, lift=BENCH_TOP, clips=[("pointUp", c(12, 5))], talk=True)], cam([BENCH_X, SY - 0.3, BENCH_Z + 0.3], [BENCH_X - 2.6, SY + 0.1, BENCH_Z + 8.4], push=0.0, fov=44), vfx=PLAC("red", smoke=2), crowds=AUD(10, "panic"))
cu = c(13)
S("grandRed", cu, "plac", [DZ(0.2, -10, "nervous", ch="dziadekCzerwony", yaw=-10, faces=[(c(13, 1), "worried")])], close(0.2, -10, side=-1.6, dist=8.0, h=4.6, ty=4.8), vfx=PLAC("red", smoke=2), crowds=AUD(11, "worried"))
cu = c(13, 3)
S("lookHome", cu, "plac", [HANIA(-1.6, -8.4, "worried", yaw=-25, look=[0.05, -0.04], talk=True)], kid(-1.6, -8.4, side=-1.6, dist=5.6, whip=4), vfx=PLAC("red", smoke=2), crowds=AUD(12, "worried"))
cu = c(13, 6)
S("ourHouse", cu, "zachod", [], cam([6, 3.6, -32], [-2.0, 3.2, -9.0], push=0.12), vfx=[steam([0, 66, -120], n=14, spread=10, rise=55, size=30, color="#8a7480", op=0.65, period=140)])

# ================================================================ D. śpiew na placu (14-16)
cu = c(14)
S("pullPaper", cu, "plac", [HANIA(-0.6, -8.6, "angryFrown", yaw=0, prop="paper", clips=[("handUpQuick", c(14, 1))], look=[0.0, 0.0])], kid(-0.6, -8.6, side=1.0, dist=5.6), vfx=PLAC("red", smoke=2), crowds=AUD(13, "worried"))
cu = c(15)
S("singSoft", cu, "plac", [HANIA(0.0, -8.6, "worried", yaw=0, prop="paper", talk=[c(15), c(15, 3)], look=[0.0, 0.03]), DZ(-3.8, -11, "worried", ch="dziadekCzerwony", yaw=40)], cam([0.0, 3.2, -8.6], [-1.0, 3.2, -0.6], push=0.1), vfx=PLAC("red", smoke=2), crowds=AUD(14, "worried"))
cu = c(15, 4); sfx(cu, "pisk", 0, -8)
S("offKey", cu, "plac", [BAK(BENCH_X, BENCH_Z + 0.3, "disgust", yaw=-50, lift=BENCH_TOP)], close(BENCH_X, BENCH_Z + 0.3, side=-1.6, dist=8.0, h=SY + 0.3, ty=SY - 0.4), vfx=PLAC("red", smoke=2), crowds=AUD(15, "stunned"))
cu = c(16); sfx(cu, "oklaski", 0, -10, dur=2.0)
S("giggle", cu, "plac", [BAK(BENCH_X, BENCH_Z + 0.3, "laugh", yaw=-40, lift=BENCH_TOP)], close(BENCH_X, BENCH_Z + 0.3, side=-1.9, dist=8.0, h=SY + 0.3, ty=SY - 0.4), vfx=PLAC("red", smoke=2), crowds=AUD(16, "cheer", 0.5))
cu = c(16, 3)
S("laughedAt", cu, "plac", [HANIA(-0.4, -8.6, "worried", yaw=0, prop="paper", faces=[(c(16, 4), "nervous")], look=[0.0, 0.05])], kid(-0.4, -8.6, side=1.0, dist=5.4), vfx=PLAC("red", smoke=2), crowds=AUD(17, "cheer", 0.6))

# ================================================================ E. wulkan (17-23, zachód -> noc)
cu = c(17)
S("walkUp", cu, "zachod", [HANIA(0, -22, "angryFrown", yaw=None, prop="paper", clips=[("walk", -1000)], path=[{"f": 0, "pos": [-1.0, -24]}, {"f": L(c(17, 6), cu), "pos": [1.2, -9]}], look=[0.0, 0.0])],
  cam([0, 3.4, -14], [3.4, 3.4, 3.0], push=0.08), vfx=[steam([0, 66, -120], n=10, spread=6, rise=50, size=24, color="#f0e8ee", op=0.55, period=150), cat(-2.0, -27, 0, "walk", 1.3, to=(-1.6, -11), f0=0, f1=L(c(17, 6), cu))])
cu = c(17, 7)
S("nobodyLaughs", cu, "zachod", [HANIA(1.2, -9, "angryFrown", yaw=-10, prop="paper", faces=[(c(17, 10), "dotSmile")], talk=True)], kid(1.2, -9, side=-1.4, dist=6.0, whip=4), vfx=[steam([0, 66, -120], n=10, spread=6, rise=50, size=24, color="#f0e8ee", op=0.55, period=150)])
cu = c(18)
S("noAudience", cu, "zachod", [HANIA(0.4, -10, "nervous", yaw=0, prop="paper", look=[0.04, 0.0])], cam([0, 18, -68], [0.6, 3.4, 2.0], push=0, to=[0.6, 3.4, -0.5]), vfx=[steam([0, 66, -120], n=10, spread=6, rise=50, size=24, color="#f0e8ee", op=0.55, period=150), cat(2.6, -9.6, -30, "sit", 1.3)])
cu = c(18, 4); sfx(cu, "nucenie", 0, -6, dur=1.6)
S("scream", cu, "zachod", [HANIA(0.4, -10, "scream", yaw=0, prop="paper", clips=[("castUpBoth", c(18, 4))], talk=True)], cam([0.2, 4.0, -10], [-0.4, 1.6, -3.4], push=0, to=[-0.2, 1.7, -4.6], fov=50), vfx=[steam([0, 66, -120], n=10, spread=6, rise=50, size=24, color="#f0e8ee", op=0.55, period=150), cat(3.0, -9.0, -30, "sit", 1.3)])
cu = c(19); sfx(cu, "dudnienie", 0, -5)
S("twiceSmoke", cu, "zachod", [HANIA(-0.4, -9.6, "hollowShock", yaw=10)], cam([0, 15, -80], [0.8, 3.6, 2.0], push=0, to=[0.8, 3.6, 0.0], shake=RUMBLE(0, 90)), vfx=[steam([0, 66, -120], n=18, spread=14, rise=75, size=36, color="#5a4a58", op=0.8, period=110)])
cu = c(19, 4)
S("ofCourse", cu, "zachod", [HANIA(0.4, -9.6, "deadpan", yaw=-5, faces=[(c(19, 5), "blank")], look=[0, 0])], kid(0.4, -9.6, side=1.0, dist=5.6), vfx=[steam([0, 66, -120], n=18, spread=14, rise=75, size=36, color="#5a4a58", op=0.8, period=110)])
cu = c(20); sfx(cu, "ziew", L(c(20, 2), cu), -4)
S("catYawnBig", cu, "noc", [], cam([0.2, 2.5, -8.4], [0.8, 3.2, 0.4], push=0.08), vfx=[steam([0, 66, -120], n=12, spread=8, rise=60, size=28, color="#6a5a68", op=0.6, period=140), cat(0.2, -8.4, 0, "yawn", 1.4, yawnAt=L(c(20, 2), cu))])
cu = c(20, 6)
S("teeth", cu, "noc", [HANIA(-2.0, -8.2, "hollowShock", yaw=60, faces=[(c(20, 8), "bigHappy")])], cam([-0.6, 2.8, -7.8], [-0.6, 3.2, 1.6], push=0.06), vfx=[steam([0, 66, -120], n=12, spread=8, rise=60, size=28, color="#6a5a68", op=0.6, period=140), cat(0.7, -8.4, -10, "yawn", 1.3, yawnAt=0)])
cu = c(21); sfx(cu, "ziew", 4, -4)
S("meYawn", cu, "noc", [HANIA(0.4, -9.0, "yawn", yaw=0, faces=[(c(21, 4), "dotSmile")])], kid(0.4, -9.0, side=1.0, dist=5.6), vfx=[steam([0, 66, -120], n=12, spread=8, rise=60, size=28, color="#6a5a68", op=0.5, period=140)])
cu = c(22)
S("craterAir", cu, "noc", [HANIA(-1.6, -6.0, "blank", yaw=20)], cam([0, 34, -100], [0.6, 3.6, 2.0], push=0, to=[0.6, 3.6, 0.0]), vfx=[steam([0, 66, -120], n=8, spread=6, rise=40, size=20, color="#6a5a68", op=0.4, period=160)])
cu = c(22, 5); sfx(cu, "bell_pop", 0, -6)
S("smokeUaa", cu, "noc", [HANIA(-1.6, -6.0, "mouthSmall", yaw=20)], cam([0, 40, -100], [0.6, 3.6, 2.0], push=0, to=[0.6, 3.6, 0.0]), vfx=[steam([0, 66, -120], n=6, spread=5, rise=30, size=16, color="#6a5a68", op=0.3, period=170),
  {"type": "smokering", "pos": [0, 72, -112], "size": 9, "f0": 0, "f1": 70, "rise": 22, "color": "#f2eef8", "tilt": 25, "fade": False}])
cu = c(23)
S("understand", cu, "noc", [HANIA(0.4, -9.0, "hollowShock", yaw=0, faces=[(c(23, 2), "bigHappy")], clips=[("pointUp", c(23, 2))])], kid(0.4, -9.0, side=1.2, dist=5.4, whip=4), vfx=[steam([0, 66, -120], n=6, spread=5, rise=30, size=16, color="#6a5a68", op=0.3, period=170)])
cu = c(23, 3)
S("yawnNotSong", cu, "noc", [HANIA(0.4, -9.0, "bigHappy", yaw=0, clips=[("pointUp", 0)], talk=True), ], kid(0.4, -9.0, side=-1.0, dist=5.0), vfx=[cat(3.2, -8.6, -40, "sit", 1.3)])

# ================================================================ F. finał (24-31)
cu = c(24); sfx(cu, "whoosh_air", 0, -6)
S("runIn", cu, "noc", [DZ(-1.8, -24, "worried", ch="dziadekChrypa", yaw=None, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-1.6, -24]}, {"f": L(c(24, 3), cu), "pos": [-1.6, -9.5]}]),
  BAK(1.6, -26, "worried", yaw=None, prop="suitcase", propColor="#c8502a", clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [1.8, -26]}, {"f": L(c(24, 3), cu), "pos": [1.8, -10.5]}])],
  cam([0, 3.4, -14], [2.4, 3.6, -1.0], push=0.0, to=[1.8, 3.6, 0.6]))
cu = c(24, 3)
S("halfTown", cu, "noc", [], cam([0, 3.4, -14], [-3.4, 3.4, 1.0], push=0.1),
  crowds=[crowd([-3.4, -34, 3.4, -16], 14, "water", 0, 21, mood="worried", walk=1.0, walkDir=0, speed=0.26, run=True), crowd([-3.4, -40, 3.4, -22], 12, "fire", 0, 22, mood="worried", walk=1.0, walkDir=0, speed=0.26, run=True)])
cu = c(25)
S("singBoring", cu, "noc", [HANIA(0.2, -9.0, "deadpan", yaw=0, prop="paper", talk=[c(25), c(25, 3)], look=[0, 0])], cam([0.2, 2.9, -9.0], [1.4, 3.2, -3.0], push=0.1), vfx=[])
cu = c(25, 4); sfx(cu, "nucenie", 0, -7, dur=2.4)
S("oneNote", cu, "noc", [HANIA(0.2, -9.0, "eyesClosedTalk", yaw=0, prop="paper", talk=True), DZ(-3.6, -12.6, "nervous", ch="dziadekChrypa", yaw=20), BAK(3.8, -13.4, "worried", yaw=-20)],
  med(0.0, -10.6, side=0.8, dist=12.5, h=3.8, ty=3.6), vfx=[])
cu = c(26); sfx(cu, "ziew", 4, -3)
S("bigYawn", cu, "noc", [HANIA(0.2, -9.0, "yawn", yaw=0, prop="paper", clips=[("reachForward", 0)])], kid(0.2, -9.0, side=1.2, dist=5.4), vfx=[])
cu = c(27); sfx(cu, "ziew", 2, -5)
S("grandYawn2", cu, "noc", [DZ(-1.4, -11, "yawn", ch="dziadekChrypa", yaw=15)], close(-1.4, -11, side=2.0, dist=8.0, h=4.8, ty=4.8), vfx=[])
cu = c(27, 2); sfx(cu, "ziew", 2, -5)
S("mayorYawn", cu, "noc", [BAK(1.8, -11.4, "yawn", yaw=-15, prop="suitcase", propColor="#c8502a")], close(1.8, -11.4, side=-2.0, dist=8.0, h=4.9, ty=4.4), vfx=[])
cu = c(27, 4); sfx(cu, "ziew", 3, -4)
S("cityYawn", cu, "noc", [], cam([0, 3.6, -16], [1.6, 4.0, -3.0], push=0.12),
  crowds=[crowd([-5, -26, -1.5, -15], 10, "water", 0, 31, mood="yawn"), crowd([1.5, -28, 5, -16], 10, "fire", 0, 32, mood="yawn"), crowd([-4, -38, 4, -28], 10, "water", 0, 33, mood="yawn")])
cu = c(28); sfx(cu, "bell_pop", 0, -6)
S("ring", cu, "noc", [], cam([0, 66, -120], [-3.0, 22, -40], push=0.1), vfx=[steam([0, 66, -120], n=5, spread=5, rise=26, size=14, color="#6a5a68", op=0.25, period=170),
  {"type": "smokering", "pos": [0, 72, -112], "size": 10, "f0": 0, "f1": 70, "rise": 22, "color": "#f2eef8", "tilt": 25, "fade": False}])
cu = c(28, 7); sfx(cu, "pop_b", 0, -5)
S("capOn", cu, "noc", [], cam([0, 64, -120], [0.6, 22, -26], push=0.12, whip=-3), vfx=[props(*CAP(L(c(28, 8), cu)))])
cu = c(29)
S("sorry", cu, "noc", [BAK(1.4, -9.8, "yawn", yaw=-15, faces=[(c(29, 2), "worried")], clips=[("heart", c(29, 2))], talk=[c(29, 2), c(29, 6)]), ], close(1.4, -9.8, side=-1.8, dist=8.0, h=4.9, ty=4.4, whip=3), vfx=[])
cu = c(30)
S("hoarseSays", cu, "noc", [DZ(-1.2, -9.8, "neutralTalk", ch="dziadekChrypa", yaw=10, talk=True)], close(-1.2, -9.8, side=1.8, dist=8.0, h=4.8, ty=4.8), vfx=[])
cu = c(30, 3)
S("secondBetter", cu, "noc", [DZ(-1.2, -9.8, "happyArcs", ch="dziadekChrypa", yaw=-20, clips=[("pointUp", c(30, 3))], talk=True)], close(-1.2, -9.8, side=-1.6, dist=7.6, h=4.8, ty=4.8), vfx=[])
cu = c(31)
S("finale", cu, "noc", [HANIA(0.9, -7.0, "happyArcs", yaw=0), DZ(-1.8, -7.6, "dotSmile", yaw=0)], med(-0.5, -7.3, side=0.8, dist=11.0, h=3.4, ty=3.0, push=0.1), vfx=[cat(2.8, -6.2, -30, "sit", 1.1)])
cu = c(31, 4)
S("finaleWide", cu, "noc", [HANIA(0.9, -7.0, "happyArcs", yaw=0), DZ(-1.8, -7.6, "dotSmile", yaw=0)], cam([0, 15, -60], [0.0, 4.2, 8.5], push=0.0, to=[0.0, 4.6, 10.5]),
  vfx=[props(*CAP(0)), cat(2.8, -6.2, -30, "sit", 1.1)])

# ================================================================ dodatkowe dźwięki (każda akcja ma efekt)
EXTRA = {"rule": [("whoosh_air", 0, -8)], "front": [("pop_soft_in", 4, -6)], "walkUp": [("dudnienie", 0, -16)], "noAudience": [("dudnienie", 0, -14), ("click", 6, -8)],
         "craterAir": [("dudnienie", 0, -16)], "ring": [("dudnienie", 0, -18)], "capOn": [("transition", 0, -8)], "pullPaper": [("pop_b", 8, -5)], "paper": [("pop_soft_in", 10, -6)],
         "hide": [("whoosh_quick", 8, -5)], "twiceSmoke": [("riser_fear", 0, -9)], "understand": [("click", 4, -6)], "runIn": [("whoosh_quick", 2, -6)],
         "laughedAt": [("pop_c", 2, -7)], "mayorBench": [("pop_b", 6, -6)], "finale": [("bell_pop", 0, -7)], "secondBetter": [("pop_soft", 3, -7)], "sorry": [("pop_soft", 20, -7)]}
for s_ in shots:
    for kind, at_, gain in EXTRA.get(s_["id"].split("_", 1)[1], []):
        s_.setdefault("sfx", []).append({"type": kind, "at": at_, "gain": gain})

# ================================================================ pętla końcowa: żywe twarze
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

story = {"audio": "audio/wulkan.wav", "width": 720, "height": 1280, "names": ["Hania", "Sadza", "Bąk"], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
