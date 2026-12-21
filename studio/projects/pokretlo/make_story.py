"""story.json dla „W moim mieście każdy ma przy pasku pokrętło prędkości” (zgłoszenie #24, film PL).
usage: python projects/pokretlo/make_story.py   (z folderu studio)
Trzy miejsca: ulica rano przed domem z zielonymi drzwiami (sunnyStreet, z ~ -16), kuchnia (set kitchen, dressing "full")
i plac z klombem i ławką dalej na tej samej ulicy (sunnyStreet, z ~ -64), po południu i o zachodzie.
Zasada świata: pokrętło prędkości przy pasku (actor "dial", tłum "dial", vfx "dial" do zbliżeń; silnik avatar/dial.ts).
Szybcy ludzie to smugi: szybka ścieżka + motionBlur (8 klatek pośrednich = smuga)."""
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
DAY = {"sky": {"top": "#3f8ae8", "horizon": "#cfe6fa", "gradientHeight": 0.5, "haze": "#e4eefa", "hazeHeight": 0.05, "cloudLight": "#ffffff", "cloudDark": "#b8c8e0", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 3},
       "fog": {"color": "#d8e6f6", "density": 0.004},
       "lights": {"hemi": {"sky": "#e2ecff", "ground": "#d8cfc4", "intensity": 1.05}, "key": {"color": "#ffe2b8", "intensity": 2.8, "from": [0.6, 0.45, 0.6], "shadow": True}},
       "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.97], "gamma": 1, "vignette": 0.12}}}
MORNING = json.loads(json.dumps(DAY)); MORNING["lights"]["key"].update(color="#ffd8a8", intensity=2.6, **{"from": [-0.55, 0.32, 0.6]}); MORNING["sky"]["horizon"] = "#f6dcc0"
AFTER = json.loads(json.dumps(DAY)); AFTER["lights"]["key"].update(color="#ffcf98", intensity=2.6, **{"from": [0.65, 0.3, 0.55]}); AFTER["sky"]["horizon"] = "#f8d8b0"; AFTER["post"]["grade"]["gain"] = [1.06, 1.0, 0.94]
DUSK = {"sky": {"top": "#3a5aa8", "horizon": "#ffae86", "gradientHeight": 0.5, "haze": "#f4c0a8", "hazeHeight": 0.06, "cloudLight": "#ffd8c8", "cloudDark": "#9a80a8", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#d8b8c0", "density": 0.0035},
        "lights": {"hemi": {"sky": "#b8c0f0", "ground": "#b0a0a8", "intensity": 1.05}, "key": {"color": "#ffb488", "intensity": 2.4, "from": [0.5, 0.28, 0.75], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.38, "radius": 0.75, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 0.99, 0.96], "gamma": 1, "vignette": 0.12}}}
HOME_L = {"lights": {"hemi": {"sky": "#f0e0d0", "ground": "#8a7a6a", "intensity": 1.5}, "key": {"color": "#ffdcb0", "intensity": 2.3, "from": [-0.5, 0.6, 0.7], "shadow": True}},
          "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.65, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.1, "contrast": 1.02, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.94], "gamma": 1, "vignette": 0.1}}}

DZ_ = -16.0           # zielone drzwi domu (lewa pierzeja, x -11)
KZ = -64.0            # klomb na środku placu
BX, BZ_ = 5.2, -57.0  # ławka placu (wzdłuż z, oparcie od strony +x)
TOWN_P = {"road": 7, "pavement": 4, "walls": ["#f3d27a", "#e9a98f", "#a9cbe0", "#b8d8b0", "#d9785c", "#f0c0a8", "#c8b0e0"],
          "clear": [[-10.8, DZ_ - 4.5, -6.4, DZ_ + 4.0], [3.6, BZ_ - 3.2, 7.4, BZ_ + 3.2]],
          "plain": [[-11.5, DZ_ - 2.6, -10.5, DZ_ + 2.6]]}
HOME_P = {"table": None, "chairs": [], "window": {"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.95, "sky": "#f6dcc0"}}
SCENES = {
    "morning": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=MORNING, shadow={"focus": [0, 0, -16], "extent": 40}),
    "day": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=DAY, shadow={"focus": [0, 0, -16], "extent": 40}),
    "after": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=AFTER, shadow={"focus": [0, 0, KZ + 4], "extent": 40}),
    "dusk": dict(set="sunnyStreet", setParams=TOWN_P, look="SUNNY_TOY", lookOverrides=DUSK, shadow={"focus": [0, 0, KZ + 4], "extent": 44}),
    "home": dict(set="kitchen", setParams=HOME_P, look="INTERIOR_NEUTRAL", lookOverrides=HOME_L, shadow={"focus": [-4, 3, -6], "extent": 26}),
}

# ---------------------------------------------------------------- aktorzy i kamera
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), talk=False, **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": cl, "word": w} if isinstance(w, int) and w >= 0 else {"clip": cl, "at": -w - 1000}) for cl, w in clips]
    if talk: a["talk"] = True
    a.update(kw); return a
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "mouthSmall": "dotSmile", "disgust": "nervous"}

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
def track(t0, p0, t1, p1, fov=47):
    """kamera jadąca razem z biegnącymi (cel i pozycja przesuwają się liniowo)"""
    return {"fov": fov, "keys": [{"u": 0, "pos": list(p0), "target": list(t0)}, {"u": 1, "pos": list(p1), "target": list(t1), "ease": "linear"}]}
def med(x, z, side=3.0, dist=11.5, h=4.2, ty=3.4, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def kubaC(x, z, side=1.3, dist=6.4, ty=3.3, h=3.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)          # Kuba (0.76): twarz
def kubaD(x, z, side=1.0, dist=6.4, ty=3.0, h=3.2, **kw): return cam([x - 0.2, ty, z], [x + side, h, z + dist], **kw)    # Kuba: twarz + pokrętło
def zosC(x, z, side=1.1, dist=5.4, ty=2.5, h=2.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)           # Zosia (0.58): twarz
def zosD(x, z, side=0.9, dist=5.2, ty=2.3, h=2.5, **kw): return cam([x - 0.15, ty, z], [x + side, h, z + dist], **kw)   # Zosia: twarz + pokrętło
def taC(x, z, side=1.6, dist=7.6, ty=4.3, h=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)            # tata / Wiesio (1.0)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.6, 0.6], "mode": "alt", "decay": 0.75}]

def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "dial": 0.9, **kw}
def DIALP(pos, v, r=1.0, yaw=0, rust=False, changes=()): return {"type": "dial", "pos": list(pos), "r": r, "v": v, "yaw": yaw, **({"rust": True} if rust else {}), **({"changes": [dict(x) for x in changes]} if changes else {})}

def circle(cx, cz, r, f0, f1, a0=0.0, turns=1.0, step=2):
    """ścieżka w kółko wokół (cx, cz): klatki f0..f1, kąt startowy a0 (rad), liczba okrążeń"""
    out = []
    for f in range(f0, f1 + 1, step):
        a = a0 + 2 * math.pi * turns * (f - f0) / max(1, f1 - f0)
        out.append({"f": f, "pos": [round(cx + r * math.sin(a), 3), round(cz + r * math.cos(a), 3)]})
    if out[-1]["f"] != f1:
        a = a0 + 2 * math.pi * turns
        out.append({"f": f1, "pos": [round(cx + r * math.sin(a), 3), round(cz + r * math.cos(a), 3)]})
    return out

# ---------------------------------------------------------------- dom z zielonymi drzwiami (ulica rano)
BASE = 0.35
def DOOR(open_=False):
    x0, z = -11.0, DZ_
    it = [box([x0 + 0.05, BASE + 2.7, z], [0.06, 5.4, 3.2], "#ffc070", glow=0.5),
          box([x0 + 0.28, BASE + 2.9, z - 1.85], [0.5, 5.8, 0.5], "#f4efe6"), box([x0 + 0.28, BASE + 2.9, z + 1.85], [0.5, 5.8, 0.5], "#f4efe6"),
          box([x0 + 0.31, BASE + 6.05, z], [0.58, 0.5, 4.4], "#f4efe6"), box([x0 + 0.6, BASE + 0.1, z], [1.2, 0.16, 4.0], "#b8b0a4")]
    rot = 80 if open_ else 0
    it += [dict(shape="box", pos=[x0 + 0.42, BASE + 2.75, z], size=[0.24, 5.3, 3.1], color="#2f8a4a", pivot=[x0 + 0.42, BASE + 2.75, z - 1.55], rotY=rot),
           dict(shape="sphere", pos=[x0 + 0.62, BASE + 2.6, z + 1.0], size=[0.2], color="#e0b040", pivot=[x0 + 0.42, BASE + 2.75, z - 1.55], rotY=rot)]
    for dz in (-3.0, 3.0):   # donice z kwiatami przy drzwiach
        it += [cyl([x0 + 1.2, BASE + 0.5, z + dz], 0.5, 1.0, "#d8603a"), sph([x0 + 1.2, BASE + 1.3, z + dz], 0.5, "#4aa850"), sph([x0 + 1.0, BASE + 1.55, z + dz + 0.2], 0.25, "#f24a7a"), sph([x0 + 1.4, BASE + 1.5, z + dz - 0.2], 0.22, "#f2c230")]
    return it
def STREET(open_=False, extra=()): return [props(*DOOR(open_), *extra)]
def ST_CROWD(seed=1, n=6, walk=0.6, mood="calm"):
    return [crowd([-5, -60, 5, -26], n, "water", 0, seed, mood=mood, walk=walk, walkDir=0, bothWays=True),
            crowd([6.4, -40, 8.6, -6], 3, "fire", -90, seed + 2, mood=mood, walk=0.5, walkDir=0, bothWays=True)]
def RUSH(seed=1, area=(-5, -60, 5, -24), n=5):   # ludzie na wysokich pokrętłach: biegną bardzo szybko (bez rozmycia w tle)
    return crowd(area, n, "fire", 0, seed, mood="calm", walk=1.0, walkDir=0, bothWays=True, run=True, speed=0.9)

# ---------------------------------------------------------------- plac: klomb z bratkami, ławka
def KLOMB():
    it = [cyl([0, 0.35, KZ], 3.0, 0.7, "#d8d0c4"), cyl([0, 0.72, KZ], 2.72, 0.06, "#6a4a32")]
    cols = ["#8a4ac8", "#f2c230", "#e8508a", "#f4f4f8", "#6a6ae0"]
    for k in range(14):
        a = k * 2 * math.pi / 14; r = 2.0 if k % 2 else 1.25
        it += [sph([round(r * math.sin(a), 2), 0.98, round(KZ + r * math.cos(a), 2)], 0.3, cols[k % 5]), sph([round(r * math.sin(a), 2), 0.92, round(KZ + r * math.cos(a) + 0.25, 2)], 0.18, "#3d8a36")]
    it += [sph([0, 1.25, KZ], 0.55, "#4aa850"), sph([0, 1.75, KZ], 0.3, "#f24a7a")]
    return it
def BENCH():
    x, z = BX, BZ_
    it = [box([x, 1.3, z], [1.3, 0.24, 4.2], "#c8824a"), box([x + 0.66, 2.25, z], [0.22, 1.2, 4.2], "#c8824a"), box([x + 0.66, 2.95, z], [0.3, 0.16, 4.4], "#a8683a")]
    for dz in (-1.7, 1.7): it += [box([x - 0.4, 0.6, z + dz], [0.2, 1.2, 0.2], "#2a2a30"), box([x + 0.4, 0.6, z + dz], [0.2, 1.2, 0.2], "#2a2a30")]
    return it
def PLAC(extra=()): return [props(*KLOMB(), *BENCH(), *extra)]
def PL_CROWD(seed=1, mood="calm", n=4, walk=0.5):
    return [crowd([-6.4, KZ - 30, 6.4, KZ - 9], n, "water", 0, seed, mood=mood, walk=walk, walkDir=0, bothWays=True),
            crowd([-8.8, KZ - 6, -6.8, KZ + 10], 3, "fire", 90, seed + 3, mood=mood, walk=0.3, walkDir=0, bothWays=True)]
def WATCHERS(seed=1, mood="panic"):   # gapie na chodnikach patrzą na klomb
    return [crowd([-9.0, KZ - 8, -6.8, KZ + 8], 4, "water", 90, seed, mood=mood), crowd([7.4, KZ - 14, 9.0, KZ - 4], 3, "fire", -90, seed + 4, mood=mood)]

# ---------------------------------------------------------------- ujęcie
MANUAL_SFX = {}
def sfx(cue, kind, at_=0, gain=-4, **kw): MANUAL_SFX.setdefault(cue, []).append({"type": kind, "at": at_, "gain": gain, **kw})
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), blur=None, **over):
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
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
            if "word" in fc: ex.append({"type": pops[(len(shots) + fc["word"]) % 4], "word": fc["word"], "gain": -10})
        for ch in (a.get("dial") or {}).get("changes", []):
            ex.append({"type": "click", "at": ch["f"], "gain": -5})
    for v in s.get("vfx", []):
        for ch in v.get("changes", []) if v.get("type") == "dial" else []:
            ex.append({"type": "click", "at": ch["f"], "gain": -4})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"   # rozmycie (8 próbek) jest za wolne w renderze; smugi robi "trail"
    shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)     # lokalna klatka słowa w w ujęciu od cue
D = lambda v, *ch, **k: {"v": v, **({"changes": [{"f": f, "v": x} for f, x in ch]} if ch else {}), **k}
KUBA = lambda x, z, face="neutralTalk", **k: A("kuba", x, z, k.pop("yaw", 0), face, dial=k.pop("dial", D(1)), **k)
ZOS = lambda x, z, face="neutralTalk", **k: A(k.pop("ch", "zosia"), x, z, k.pop("yaw", 0), face, dial=k.pop("dial", D(8)), **k)
TATA = lambda x, z, face="neutralTalk", **k: A("tata", x, z, k.pop("yaw", 0), face, dial=k.pop("dial", D(10)), **k)
WIES = lambda x, z, face="neutralTalk", **k: A(k.pop("ch", "wiesio"), x, z, k.pop("yaw", 0), face, dial=k.pop("dial", D(10)), **k)
def nfr(n, k=0):   # długość ujęcia od c(n,k) do następnego cue liczymy później; tu tylko pomocnik
    return fr(c(n, k))

# ================================================================ A. zasada (1-3), ulica rano
cu = c(1)
S("rule", cu, "morning", [KUBA(0.0, -12.0, "mouthSmall", yaw=8, faces=[(c(1, 7), "bigHappy")], look=[0.03, 0.0]),
                          A("pani", 3.4, -15.5, -25, "dotSmile", clips=[("dialTwist", c(1, 4))], dial=D(3, (L(c(1, 6), cu), 7)))],
  cam([0.6, 3.0, -13.0], [-0.6, 3.1, -6.6], push=0.08, whip=3), vfx=STREET(), crowds=ST_CROWD(1) + [RUSH(2, (-5, -70, 5, -30), 4)])
cu = c(1, 7)
S("dialRule", cu, "morning", [A("pani", 0.6, -14.0, -10, "happyArcs", clips=[("dialTwist", -1000)], dial=D(7, (6, 9)))],
  cam([0.2, 3.3, -14.0], [1.0, 3.7, -7.6], push=0.05), vfx=STREET(), crowds=ST_CROWD(3))
# ================================================================ jedynka (2)
cu = c(2)
S("stuck", cu, "morning", [KUBA(0.2, -12.0, "blank", yaw=-5, clips=[("dialTwist", 4)], faces=[(c(2, 5), "worried")], look=[0.0, 0.05])],
  kubaD(0.2, -12.0, side=-0.6), vfx=STREET(), crowds=ST_CROWD(4))
sfx(c(2), "click", 10, -8); sfx(c(2), "click", 22, -10)
cu = c(2, 6)
S("slowest", cu, "morning", [KUBA(-1.0, -12.0, "deadpan", yaw=12, faces=[(c(2, 8), "blank")])],
  cam([-0.6, 3.0, -14.0], [2.2, 4.0, -3.6], push=0.06), vfx=STREET(), crowds=[RUSH(5, (-5, -60, 5, -16), 6)] + ST_CROWD(6, n=3))
# ================================================================ klik i już ich nie ma (3)
cu = c(3)
S("twist", cu, "morning", [A("pani", 1.4, -14.0, -25, "dotSmile", prop="bags", clips=[("dialTwist", 2)], dial=D(4, (L(c(3, 3), cu), 9)), faces=[(c(3, 3), "smug")]),
                           KUBA(-1.8, -12.4, "neutralTalk", yaw=35, look=[0.04, 0.0])],
  med(0, -13.2, side=0.8, dist=8.6, h=3.6, ty=3.0), vfx=STREET(), crowds=ST_CROWD(7))
cu = c(3, 4); n_ = fr(c(4)) - fr(cu)
S("gone", cu, "morning", [A("pani", 1.4, -14.0, None, "smug", prop="bags", clips=[("runLeaning", -1000)], dial=D(9), trail=6, trailLag=0.18, path=[{"f": 0, "pos": [1.4, -14.0]}, {"f": 3, "pos": [1.6, -16.0]}, {"f": 14, "pos": [2.6, -60.0]}]),
                          KUBA(-1.8, -12.4, "worried", yaw=20, faces=[(c(3, 7), "nervous")], look=[0.05, -0.02])],
  med(-0.4, -13.6, side=-1.0, dist=8.4, h=3.6, ty=3.0, push=0.05), vfx=STREET(), crowds=ST_CROWD(8, n=3), blur=[[0, 16]])
sfx(cu, "whoosh_air", 1, -4)
# ================================================================ Zosia przed domem (4-5)
cu = c(4)
S("zosia", cu, "morning", [ZOS(-7.4, DZ_ + 1.2, "nervous", yaw=60, faces=[(c(4, 4), "angryFrown")], look=[0.03, 0.0], dial=D(8))],
  zosC(-7.4, DZ_ + 1.2, side=2.6, dist=4.8, ty=2.5, h=2.7), vfx=STREET(), crowds=ST_CROWD(9, n=4))
cu = c(4, 5)
S("waits", cu, "morning", [ZOS(-6.4, DZ_ + 2.6, "angryFrown", yaw=60, faces=[(c(4, 8), "dotSmile")]),
                           KUBA(-8.8, DZ_ - 0.6, "blank", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [-9.4, DZ_ - 0.8]}, {"f": 60, "pos": [-7.4, DZ_ - 1.6]}], look=[0.0, 0.02])],
  cam([-7.4, 3.0, DZ_ + 1.0], [-1.0, 4.2, DZ_ + 9.6], push=0.08), vfx=STREET(open_=True), crowds=ST_CROWD(10, n=4))
cu = c(5)
S("snail", cu, "morning", [ZOS(-6.6, DZ_ + 2.6, "dotSmile", yaw=40, talk=True, faces=[(c(5, 1), "happyArcs")], look=[-0.03, 0.0])],
  zosC(-6.6, DZ_ + 2.6, side=1.6, dist=5.0), vfx=STREET(), crowds=ST_CROWD(11, n=4))
cu = c(5, 2); f8 = L(c(5, 6), cu)
S("toOne", cu, "morning", [ZOS(-6.6, DZ_ + 2.6, "happyArcs", yaw=25, clips=[("dialTwist", 0)], dial=D(8, (f8 - 6, 5), (f8, 1)), faces=[(c(5, 8), "dotSmile")])],
  zosD(-6.6, DZ_ + 2.6, side=1.2), vfx=STREET(), crowds=ST_CROWD(12, n=3))
cu = c(5, 8) if fr(c(6)) - fr(c(5, 8)) >= 18 else None
if cu:
    S("kubaSmile", cu, "morning", [KUBA(-3.4, DZ_ + 2.0, "dotSmile", yaw=-30, faces=[], look=[-0.04, 0.0])], kubaC(-3.4, DZ_ + 2.0, side=0.6, dist=6.0), vfx=STREET(), crowds=ST_CROWD(13, n=3))
# ================================================================ koleżanki na dziewiątkach (6)
cu = c(6); sfx(cu, "whoosh_air", 2, -4); sfx(cu, "whoosh_short", 8, -5)
S("friends", cu, "morning", [A("kola", -1.4, -26.0, None, "laugh", clips=[("runLeaning", -1000)], dial=D(9), trail=5, trailLag=0.25, path=[{"f": 0, "pos": [-1.6, -6.0]}, {"f": 16, "pos": [-1.2, -46.0]}]),
                             A("kolb", 1.6, -26.0, None, "bigHappy", clips=[("runLeaning", -1000)], dial=D(9), trail=5, trailLag=0.25, path=[{"f": 3, "pos": [1.4, -6.0]}, {"f": 19, "pos": [1.8, -46.0]}]),
                             ZOS(-1.6, -21.0, "dotSmile", yaw=10, look=[0.0, -0.02]), KUBA(1.6, -21.4, "blank", yaw=-10)],
  cam([0, 2.4, -21.0], [0.4, 2.6, -12.4], push=0.04), vfx=STREET(), crowds=ST_CROWD(14, n=3), blur=[[0, 22]])
cu = c(6, 5); sfx(cu, "kroki", 0, -14, dur=2.2)
S("last", cu, "morning", [ZOS(-1.4, -21.0, "dotSmile", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [-1.4, -20.0]}, {"f": 70, "pos": [-1.4, -25.0]}]),
                          KUBA(1.4, -21.0, "worried", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [1.4, -20.0]}, {"f": 70, "pos": [1.4, -25.0]}])],
  cam([0, 2.8, -24.0], [1.2, 3.4, -34.0], push=0.05), vfx=STREET(), crowds=[RUSH(15, (-6, -70, 6, -36), 5)])
cu = c(6, 9)
S("lastFace", cu, "morning", [KUBA(0.4, -22.0, "worried", yaw=-5, faces=[(c(6, 11), "nervous")], look=[0.0, 0.04])], kubaC(0.4, -22.0, side=-1.0, dist=6.0), vfx=STREET(), crowds=ST_CROWD(16, n=4))
# ================================================================ plusy (7-10)
cu = c(7)
S("plusy", cu, "morning", [KUBA(0.2, -14.0, "smug", yaw=5, clips=[("pointUp", c(7, 2))], faces=[(c(7, 2), "happyArcs")])], kubaD(0.2, -14.0, side=1.2, dist=5.6, ty=2.9, h=3.2, whip=3),
  vfx=STREET(), crowds=[RUSH(17, (-6, -60, 6, -24), 5)])
cu = c(8); sfx(cu, "whoosh_air", 0, -5)
S("fast", cu, "morning", [A("keczup", 1.0, -20.0, None, "neutralTalk", clips=[("runLeaning", -1000)], dial=D(10), trail=5, trailLag=0.3, path=[{"f": 0, "pos": [1.6, -40.0]}, {"f": 26, "pos": [1.6, -4.0]}]),
                          KUBA(-1.8, -16.0, "deadpan", yaw=30, look=[0.04, 0.0])],
  cam([-0.4, 3.0, -18.0], [-0.6, 3.4, -8.4], push=0.04), vfx=STREET(), crowds=[RUSH(18, (-6, -70, 6, -26), 6)], blur=[[0, 40]])
cu = c(8, 3); n_ = fr(c(9)) - fr(cu); sfx(cu, "riser", 0, -12, lead=0.4)
S("slowmo", cu, "morning", [A("pani", 1.6, -19.0, 180, "dotSmile", prop="bags", clips=[("runLeaning", -1000)], dial=D(9), path=[{"f": 0, "pos": [1.6, -18.6]}, {"f": n_, "pos": [1.6, -19.4]}]),
                            A("keczup", 3.6, -23.0, 180, "happyArcs", clips=[("runLeaning", -1000)], dial=D(10), path=[{"f": 0, "pos": [3.6, -22.6]}, {"f": n_, "pos": [3.6, -23.4]}]),
                            KUBA(-2.2, -14.6, "happyArcs", yaw=175, faces=[(c(8, 6), "smug")])],
  cam([-0.8, 3.2, -17.0], [1.8, 3.9, -33.0], push=0.05), vfx=STREET(), crowds=[crowd([0.8, -26, 6, -19], 3, "water", 180, 19, mood="calm", walk=1.0, walkDir=180, run=True, speed=0.02)])
cu = c(9); sfx(cu, "whoosh_short", 2, -5)
S("passBy", cu, "morning", [A("keczup", 2.2, -14.0, None, "neutralTalk", clips=[("runLeaning", -1000)], dial=D(10), trail=5, trailLag=0.2, path=[{"f": 0, "pos": [2.2, -2.0]}, {"f": 18, "pos": [2.2, -46.0]}]),
                            KUBA(-1.0, -14.0, "smug", yaw=10)],
  kubaC(-1.0, -14.0, side=-1.6, dist=7.0), vfx=STREET(), crowds=ST_CROWD(20, n=3), blur=[[0, 20]])
cu = c(9, 3); n_ = fr(c(9, 8)) - fr(cu)
S("seeIt", cu, "morning", [A("keczup", 0.4, -16.0, 160, "happyArcs", clips=[("runLeaning", -1000)], dial=D(10), path=[{"f": 0, "pos": [0.4, -15.8]}, {"f": n_, "pos": [0.3, -16.2]}])],
  cam([0.3, 4.1, -16.2], [1.6, 4.5, -22.8], push=0.06), vfx=STREET(), crowds=[crowd([-5, -40, 5, -24], 4, "fire", 180, 21, walk=1.0, walkDir=180, run=True, speed=0.02)])
cu = c(9, 8); sfx(cu, "pop_b", L(c(9, 10), cu), -6)
S("ketchup", cu, "morning", [KUBA(-1.0, -14.0, "laugh", yaw=-10, clips=[("pointUp", 2)], faces=[(c(9, 10), "bigHappy")]),
                             A("keczup", 2.6, -17.0, 200, "neutralTalk", clips=[("runLeaning", -1000)], dial=D(10), path=[{"f": 0, "pos": [2.6, -16.8]}, {"f": 60, "pos": [2.6, -17.4]}])],
  kubaC(-0.2, -15.0, side=-1.4, dist=7.4, ty=3.4), vfx=STREET(), crowds=ST_CROWD(22, n=3))
cu = c(10); sfx(cu, "zgrzyt", 6, -12)
S("pull", cu, "morning", [KUBA(0.2, -14.0, "grittedAngry", yaw=0, clips=[("dialPull", 0)], faces=[(c(10, 3), "angryTalk")])], kubaD(0.2, -14.0, side=1.0, dist=4.8, ty=2.7, h=2.6),
  vfx=STREET(), crowds=ST_CROWD(23, n=4))
cu = c(10, 7); sfx(cu, "bell_pop", 6, -8)
S("steel", cu, "morning", [KUBA(0.2, -14.0, "smug", yaw=-10, clips=[("armsUp", 2)], faces=[(c(10, 9), "bigHappy")])], kubaC(0.2, -14.0, side=-1.2, dist=7.6, ty=3.6, h=3.4),
  vfx=STREET(), crowds=ST_CROWD(24, n=4))

# ================================================================ B. kuchnia: słoik (11-12)
TX, TZ = -9.0, -6.6
cu = c(11)
S("kitchen", cu, "home", [TATA(TX, TZ, "grittedAngry", yaw=30, prop="jar", trail=3, trailLag=0.5, clips=[("jarShake", -1000)], faces=[(c(11, 5), "angryTalk")]),
                          KUBA(-4.4, -5.2, "blank", yaw=-40, look=[-0.04, 0.0]), ZOS(-1.6, -4.6, "nervous", yaw=-50, look=[-0.04, -0.02])],
  cam([-5.8, 3.6, -6.0], [-1.0, 4.4, 5.0], push=0.06), blur="auto")
cu = c(11, 8); sfx(cu, "zgrzyt", 0, -10)
S("blurHands", cu, "home", [TATA(TX, TZ, "angryTalk", yaw=20, prop="jar", trail=3, trailLag=0.5, clips=[("jarShake", -1000)], faces=[(c(11, 12), "grittedAngry")])],
  taC(TX, TZ, side=1.4, dist=7.2, ty=4.0, h=4.4), blur=[[0, 400]])
cu = c(12)
S("giveJar", cu, "home", [TATA(-6.2, -6.6, "deadpan", yaw=-35, prop="jar", clips=[("showHand", 0)], faces=[(c(12, 2), "nervous")]),
                          KUBA(-10.2, -5.4, "smug", yaw=45, look=[0.04, 0.0])],
  med(-8.2, -6.0, side=0.6, dist=12.4, h=4.6, ty=3.6))
cu = c(12, 4); fp = L(c(12, 6), cu)
S("pyk", cu, "home", [KUBA(-5.0, -5.6, "smug", yaw=-15, prop="jarOpen", clips=[("showHand", 0)], faces=[(c(12, 6), "bigHappy")])],
  kubaC(-5.0, -5.6, side=1.6, dist=6.6, ty=3.6, h=3.9),
  vfx=[props(dict(shape="cyl", pos=[-6.5, 3.3, -4.6], size=[0.56, 0.24], color="#d8302a", to=[-7.2, 6.6, -4.3], f0=fp, f1=fp + 8, rotZ1=200, pivot=[-6.5, 3.3, -4.6]))])
sfx(cu, "lup", L(c(12, 6), cu), -4)
cu = c(12, 7); sfx(cu, "oklaski", 0, -14, dur=2.0)
S("bravo", cu, "home", [ZOS(-3.0, -5.0, "laugh", yaw=-20, clips=[("clap", 0)], faces=[(c(12, 9), "bigHappy")]), TATA(-7.4, -6.4, "bigHappy", yaw=15, clips=[("clap", 3)])],
  med(-5.2, -5.8, side=0.8, dist=12.6, h=3.8, ty=3.0))

# ================================================================ C. plac: „leć z tatą” (13-15)
cu = c(13)
S("plac", cu, "after", [KUBA(-1.6, KZ + 8.0, "worried", yaw=30), ZOS(1.0, KZ + 8.2, "dotSmile", yaw=-30, dial=D(1)),
                        TATA(-4.6, KZ - 3.0, "smug", yaw=20, clips=[("dialTwist", 0)])],
  cam([-0.6, 3.4, KZ + 4.0], [3.0, 6.6, KZ + 18.0], push=0.1), vfx=PLAC(), crowds=PL_CROWD(1))
cu = c(13, 5)
S("goWithDad", cu, "after", [KUBA(-1.0, KZ + 8.0, "worried", yaw=20, talk=True, faces=[(c(13, 9), "deadpan")])], kubaC(-1.0, KZ + 8.0, side=1.2, dist=6.2), vfx=PLAC(), crowds=PL_CROWD(2))
cu = c(14)
S("weird", cu, "after", [ZOS(1.0, KZ + 8.2, "blank", yaw=-25, faces=[(c(14, 1), "worried")], look=[-0.03, 0.0], dial=D(1))], zosC(1.0, KZ + 8.2, side=-1.0, dist=5.0), vfx=PLAC(), crowds=PL_CROWD(3))
cu = c(14, 2); f10 = L(c(14, 5), cu)
S("toTen", cu, "after", [ZOS(1.0, KZ + 8.2, "worried", yaw=-15, clips=[("dialTwist", 0)], dial={"v": 1, "changes": [{"f": f10 - 10, "v": 4}, {"f": f10 - 5, "v": 7}, {"f": f10, "v": 10, "rust": True}]}, faces=[(c(14, 5), "nervous")])],
  zosD(1.0, KZ + 8.2, side=-1.0), vfx=PLAC(), crowds=PL_CROWD(4))
cu = c(14, 6)
S("years", cu, "after", [ZOS(1.0, KZ + 8.2, "nervous", yaw=-10, dial=D(10, rust=True), look=[0.0, 0.05])], zosC(1.0, KZ + 8.2, side=1.0, dist=5.2), vfx=PLAC(), crowds=PL_CROWD(5))
cu = c(15); sfx(cu, "zgrzyt", 2, -6)
SPARK = [sph([0.1, 1.5, KZ + 9.3], 0.05, "#ffd23a", glow=2.0, to=[dx, 1.5 + dy, KZ + 9.6], f0=2, f1=9) for dx, dy in ((-0.9, 0.5), (0.9, 0.7), (-0.5, -0.6), (0.7, -0.4), (0.0, 0.9))]
S("rusty", cu, "after", [], cam([0.0, 1.6, KZ + 8.6], [0.6, 2.0, KZ + 13.6], push=0.04, shake=IMPACT(2)),
  vfx=PLAC([box([0, 1.4, KZ + 8.4], [2.6, 2.0, 1.0], "#f6c628")]) + [DIALP([0, 1.5, KZ + 9.0], 10, r=0.95, rust=True)], crowds=PL_CROWD(6))
cu = c(15, 3)
S("stuck10", cu, "after", [ZOS(1.0, KZ + 8.2, "hollowShock", yaw=-5, dial=D(10, rust=True), faces=[(c(15, 4), "scream")])], zosD(1.0, KZ + 8.2, side=0.8, dist=4.4, shake=IMPACT(0)), vfx=PLAC(), crowds=PL_CROWD(7))

# ================================================================ D. smuga w kółko (16-20)
RZ = 5.2   # promień biegu wokół klombu
cu = c(16); n_ = fr(c(16, 7)) - fr(cu); sfx(cu, "whoosh_air", 0, -4); sfx(cu, "riser_fear", 0, -12)
S("circling", cu, "after", [ZOS(0, KZ + RZ, "scream", yaw=None, dial=D(10, rust=True), trail=6, trailLag=0.9, clips=[("runLeaning", -1000)], path=circle(0, KZ, RZ, 0, n_ + 2, 0.0, n_ / 34)),
                            KUBA(-1.8, KZ + 9.6, "hollowShock", yaw=-160)],
  cam([0, 1.8, KZ], [3.0, 9.0, KZ + 17.0], push=0.06), vfx=PLAC(), crowds=WATCHERS(8), blur=[[0, 400]])
cu = c(16, 7); n_ = fr(c(17)) - fr(cu)
S("kubaPanic", cu, "after", [KUBA(-0.4, KZ + 9.0, "scream", yaw=0, faces=[(c(16, 9), "hollowShock")]),
                             ZOS(0, KZ + RZ, "scream", yaw=None, dial=D(10, rust=True), trail=6, trailLag=0.9, clips=[("runLeaning", -1000)], path=circle(0, KZ, RZ, 0, n_ + 2, 1.6, n_ / 34))],
  kubaC(-0.4, KZ + 9.0, side=1.0, dist=6.2, ty=3.4, h=3.6), vfx=PLAC(), crowds=WATCHERS(9), blur=[[0, 400]])
cu = c(17); n_ = fr(c(17, 6)) - fr(cu)
S("cantStop", cu, "after", [ZOS(-2.0, KZ + 10.0, "scream", yaw=None, talk=True, dial=D(10, rust=True), clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-2.0, KZ + 9.0]}, {"f": n_, "pos": [-2.0, KZ - 3.0]}], look=[0.0, -0.03])],
  track([-2.0, 2.8, KZ + 9.0], [-0.2, 3.2, KZ + 3.4], [-2.0, 2.8, KZ - 3.0], [-0.2, 3.2, KZ - 8.6]), vfx=PLAC(), crowds=WATCHERS(10))
cu = c(17, 6); n_ = fr(c(17, 9)) - fr(cu); sfx(cu, "whoosh_short", 2, -4)
S("left", cu, "after", [KUBA(0.6, KZ + 8.0, "scream", yaw=-15, look=[-0.05, 0.0]),
                        ZOS(-2.6, KZ + 7.2, "scream", yaw=None, dial=D(10, rust=True), trail=5, trailLag=0.3, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-2.6, KZ + 16.0]}, {"f": 10, "pos": [-2.6, KZ - 6.0]}])],
  kubaC(0.6, KZ + 8.0, side=0.0, dist=6.4), vfx=PLAC(), crowds=WATCHERS(11), blur=[[0, 14]])
cu = c(17, 9); n_ = fr(c(18)) - fr(cu); sfx(cu, "whoosh_air", 2, -4)
S("right", cu, "after", [KUBA(0.6, KZ + 8.0, "hollowShock", yaw=15, look=[0.05, 0.0]),
                         ZOS(3.4, KZ + 7.0, "scream", yaw=None, dial=D(10, rust=True), trail=5, trailLag=0.3, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [3.4, KZ - 6.0]}, {"f": 10, "pos": [3.4, KZ + 16.0]}])],
  kubaC(0.6, KZ + 8.0, side=0.6, dist=6.4), vfx=PLAC(), crowds=WATCHERS(12), blur=[[0, 14]])
cu = c(18)
S("dad", cu, "after", [TATA(-3.0, KZ + 9.0, "angryFrown", yaw=20, clips=[("dialTwist", 2)], faces=[(c(18, 3), "grittedAngry")])], taC(-3.0, KZ + 9.0, side=-0.4, dist=6.8, ty=3.6, h=4.0),
  vfx=PLAC(), crowds=WATCHERS(13))
cu = c(18, 5); n_ = fr(c(19)) - fr(cu); sfx(cu, "whoosh_air", 0, -4)
S("chase", cu, "after", [ZOS(0, KZ + RZ, "scream", yaw=None, dial=D(10, rust=True), trail=6, trailLag=0.9, clips=[("runLeaning", -1000)], path=circle(0, KZ, RZ, 0, n_ + 2, 0.6, n_ / 34)),
                         TATA(0, KZ + RZ + 3.0, "grittedAngry", yaw=None, trail=5, trailLag=0.9, clips=[("runLeaning", -1000)], path=circle(0, KZ, RZ + 2.2, 0, n_ + 2, -0.5, n_ / 40))],
  cam([0, 2.2, KZ], [-3.0, 10.0, KZ + 18.0], push=0.06), vfx=PLAC(), crowds=WATCHERS(14), blur=[[0, 400]])
cu = c(19); n_ = fr(c(19, 3)) - fr(cu)
S("caught", cu, "after", [ZOS(-1.4, KZ + 12, "scream", yaw=None, dial=D(10, rust=True), clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-1.4, KZ + 12.0]}, {"f": n_, "pos": [-1.4, KZ + 2.0]}]),
                          TATA(1.6, KZ + 12, "angryTalk", yaw=None, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [1.6, KZ + 12.6]}, {"f": n_, "pos": [1.6, KZ + 2.6]}])],
  track([0, 3.0, KZ + 11.0], [3.0, 4.0, KZ + 3.6], [0, 3.0, KZ + 1.0], [3.0, 4.0, KZ - 6.4]), vfx=PLAC(), crowds=WATCHERS(15))
cu = c(19, 3); n_ = fr(c(20)) - fr(cu); sfx(cu, "zgrzyt", 0, -10)
S("dadBlur", cu, "after", [TATA(1.6, KZ + 10, "nervous", yaw=None, trail=3, trailLag=0.5, clips=[("runLeaning", -1000), ("jarShake", -1000)], faces=[(c(19, 7), "grittedAngry")], path=[{"f": 0, "pos": [1.6, KZ + 10.6]}, {"f": n_, "pos": [1.6, KZ + 2.6]}])],
  track([1.6, 4.3, KZ + 10.0], [3.2, 4.9, KZ + 2.0], [1.6, 4.3, KZ + 2.0], [3.2, 4.9, KZ - 6.0]), vfx=PLAC(), crowds=WATCHERS(16), blur=[[0, 400]])
cu = c(20); n_ = fr(c(20, 2)) - fr(cu); sfx(cu, "whoosh_short", 3, -5)
S("air1", cu, "after", [TATA(-0.6, KZ + 9.0, "angryTalk", yaw=-20, clips=[("reachBoth", 0)], faces=[(c(20, 1), "hollowShock")]),
                        ZOS(-4.0, KZ + 7.0, "scream", yaw=None, dial=D(10, rust=True), trail=5, trailLag=0.3, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-4.0, KZ + 16.0]}, {"f": 10, "pos": [-4.0, KZ - 4.0]}])],
  taC(-0.6, KZ + 9.0, side=1.0, dist=8.6, ty=3.8, h=4.2), vfx=PLAC(), crowds=WATCHERS(17), blur=[[0, 14]])
cu = c(20, 2); sfx(cu, "pac", 4, -8)
S("bench", cu, "after", [TATA(BX - 2.4, BZ_ + 0.4, "grittedAngry", yaw=70, clips=[("reachBoth", 0)], faces=[(c(20, 3), "angryFrown")])],
  cam([BX - 1.6, 3.6, BZ_ + 0.2], [BX + 0.6, 4.6, BZ_ + 8.6], push=0.05), vfx=PLAC(), crowds=WATCHERS(18))
cu = c(20, 4); sfx(cu, "whoosh_air", 4, -5)
S("air2", cu, "after", [TATA(0.4, KZ + 9.0, "angryFrown", yaw=15, clips=[("reachBoth", 2)], faces=[(c(20, 6), "disgust")]),
                        ZOS(3.6, KZ + 7.0, "scream", yaw=None, dial=D(10, rust=True), trail=5, trailLag=0.3, clips=[("runLeaning", -1000)], path=[{"f": 2, "pos": [3.6, KZ - 4.0]}, {"f": 12, "pos": [3.6, KZ + 16.0]}])],
  taC(0.4, KZ + 9.0, side=-1.0, dist=8.6, ty=3.8, h=4.2), vfx=PLAC(), crowds=WATCHERS(19), blur=[[0, 16]])

# ================================================================ E. pan Wiesio (21-22)
WX, WZ = -3.4, KZ + 9.6
cu = c(21)
S("wiesio", cu, "after", [WIES(WX, WZ, "smug", yaw=20, clips=[("dialTwist", 0)], dial=D(3, (L(c(21, 6), cu), 10)), faces=[(c(21, 6), "angryFrown")])],
  taC(WX, WZ, side=1.4, dist=7.2), vfx=PLAC(), crowds=WATCHERS(20))
cu = c(21, 7); n_ = fr(c(22)) - fr(cu); sfx(cu, "whoosh_air", 0, -4); sfx(cu, "pac", 12, -4); sfx(cu, "lup", 13, -6)
S("klomb", cu, "after", [WIES(-4.0, KZ + 4.0, "hollowShock", yaw=None, trail=5, trailLag=0.25, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-9.0, KZ + 9.0]}, {"f": 11, "pos": [-0.6, KZ + 0.6]}, {"f": 13, "pos": [0.0, KZ + 0.4]}]),
                         ],
  cam([-1.0, 2.6, KZ + 1.0], [3.4, 6.0, KZ + 13.4], push=0.06, shake=IMPACT(12)), vfx=PLAC(), crowds=WATCHERS(21, "stunned"), blur=[[0, 12]])
cu = c(22)
S("howCatch", cu, "after", [WIES(0.0, KZ + 0.4, "disgust", ch="wiesioKwiat", yaw=10, lift=0.7, talk=True, clips=[("shrugOut", 4)], faces=[(c(22, 4), "nervous")])],
  cam([0.0, 4.9, KZ + 0.4], [1.2, 5.2, KZ + 7.8], push=0.05), vfx=PLAC(), crowds=WATCHERS(22, "stunned"))
cu = c(22, 8)
S("pansy", cu, "after", [WIES(0.0, KZ + 0.4, "blank", ch="wiesioKwiat", yaw=-10, lift=0.7, faces=[(c(22, 10), "worried")], look=[0.0, -0.05])],
  cam([0.0, 5.3, KZ + 0.4], [-1.4, 5.8, KZ + 6.6], push=0.05), vfx=PLAC(), crowds=WATCHERS(23, "stunned"))

# ================================================================ F. widzę ją wyraźnie (23-25)
cu = c(23); sfx(cu, "bell_pop", 6, -8)
S("idea", cu, "after", [KUBA(1.4, KZ + 9.0, "hollowShock", yaw=-10, clips=[("pointUp", 3)], faces=[(c(23, 4), "bigHappy")])], kubaC(1.4, KZ + 9.0, side=1.2, dist=6.0, whip=-3),
  vfx=PLAC(), crowds=WATCHERS(24))
cu = c(23, 5); n_ = fr(c(24)) - fr(cu); sfx(cu, "camera_shutter", 2, -6)
S("ketchupAgain", cu, "morning", [A("keczup", 0.4, -16.0, 160, "happyArcs", clips=[("runLeaning", -1000)], dial=D(10), path=[{"f": 0, "pos": [0.4, -15.8]}, {"f": n_, "pos": [0.3, -16.2]}])],
  cam([0.3, 3.9, -16.2], [1.6, 4.3, -22.4], push=0.06), vfx=STREET(), crowds=[crowd([-5, -40, 5, -24], 4, "fire", 180, 25, walk=1.0, walkDir=180, run=True, speed=0.02)])
cu = c(24); n_ = fr(c(24, 6)) - fr(cu); sfx(cu, "riser", 0, -12, lead=0.3)
S("slowZosia", cu, "after", [ZOS(-1.0, KZ + RZ, "scream", yaw=None, dial=D(10, rust=True), clips=[("runLeaning", -1000)], path=circle(0, KZ, RZ, 0, n_, -0.35, 0.02))],
  cam([-1.0, 2.3, KZ + 5.0], [2.6, 2.8, KZ + 8.8], push=0.05), vfx=PLAC(), crowds=WATCHERS(26))
cu = c(24, 6); n_ = fr(c(25)) - fr(cu)
S("focus", cu, "after", [KUBA(-1.0, KZ + 11.0, "deadpan", yaw=10, faces=[(c(24, 8), "smug")]),
                         ZOS(0.0, KZ + RZ, "scream", yaw=None, dial=D(10, rust=True), clips=[("runLeaning", -1000)], path=circle(0, KZ, RZ, 0, n_, 0.0, 0.02))],
  cam([-0.6, 3.0, KZ + 9.6], [1.0, 3.5, KZ + 17.8], push=0.05), vfx=PLAC(), crowds=WATCHERS(27))
cu = c(25)
S("seeDial", cu, "after", [], cam([0.05, 1.6, KZ + 8.8], [0.8, 2.0, KZ + 13.8], push=0.05),
  vfx=PLAC([box([0, 1.4, KZ + 8.4], [2.6, 2.0, 1.0], "#f6c628")]) + [DIALP([0, 1.5, KZ + 9.0], 10, r=0.95, rust=True)], crowds=WATCHERS(28))

# ================================================================ G. łapię pokrętło (26-28)
cu = c(26); n_ = fr(c(26, 4)) - fr(cu)
S("wait", cu, "after", [KUBA(-0.6, KZ + 9.4, "deadpan", yaw=60, faces=[(c(26, 2), "angryFrown")], look=[0.05, 0.0]),
                        ZOS(2.8, KZ + 8.0, "scream", yaw=None, dial=D(10, rust=True), clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [3.2, KZ + 3.0]}, {"f": n_, "pos": [2.8, KZ + 8.8]}])],
  cam([0.8, 2.8, KZ + 8.8], [1.6, 3.8, KZ + 19.6], push=0.05), vfx=PLAC(), crowds=WATCHERS(29))
HANDS = lambda d=0.0: [box([-1.05 - d, 1.35, KZ + 9.55], [0.55, 0.55, 0.5], "#f0c8a4"), box([1.05 + d, 1.35, KZ + 9.55], [0.55, 0.55, 0.5], "#f0c8a4"),
                       box([-2.0 - d, 1.25, KZ + 9.95], [1.5, 0.7, 0.7], "#f2852a"), box([2.0 + d, 1.25, KZ + 9.95], [1.5, 0.7, 0.7], "#f2852a")]
cu = c(26, 4); sfx(cu, "pac", 4, -4)
S("grab", cu, "after", [], cam([0.0, 1.6, KZ + 9.0], [0.9, 2.3, KZ + 14.6], push=0.04, shake=IMPACT(4)),
  vfx=PLAC([box([0, 1.4, KZ + 8.4], [2.6, 2.0, 1.0], "#f6c628"), *HANDS()]) + [DIALP([0, 1.5, KZ + 9.0], 10, r=0.95, rust=True)], crowds=WATCHERS(30))
cu = c(27); sfx(cu, "zgrzyt", 4, -8)
S("tight", cu, "after", [KUBA(0.0, KZ + 9.0, "grittedAngry", yaw=0, clips=[("dialPull", 0)], faces=[(c(27, 4), "angryTalk")])], kubaC(0.0, KZ + 9.0, side=1.0, dist=5.6, ty=3.1, h=3.3),
  vfx=PLAC(), crowds=WATCHERS(31))
cu = c(27, 5)
S("dadShy", cu, "after", [TATA(-3.0, KZ + 10.0, "nervous", yaw=25, faces=[(c(27, 8), "worried")], look=[0.04, 0.03])], taC(-3.0, KZ + 10.0, side=1.6, dist=7.2), vfx=PLAC(), crowds=WATCHERS(32, "stunned"))
cu = c(28); f9, f8_ = L(c(28, 1), cu), L(c(28, 3), cu)
S("click98", cu, "after", [], cam([0.0, 1.6, KZ + 8.8], [-0.7, 2.1, KZ + 14.2], push=0.05),
  vfx=PLAC([box([0, 1.4, KZ + 8.4], [2.6, 2.0, 1.0], "#f6c628"), *HANDS()]) + [DIALP([0, 1.5, KZ + 9.0], 10, r=0.95, rust=True, changes=[{"f": f9 - 3, "v": 9, "rust": False}, {"f": f8_ - 3, "v": 8}])], crowds=WATCHERS(33))
cu = c(28, 4); n_ = fr(c(29)) - fr(cu)
ch = [{"f": 3 + 5 * k, "v": 7 - k} for k in range(7)]
S("toOneAgain", cu, "after", [ZOS(1.4, KZ + 8.4, "nervous", yaw=None, dial={"v": 8, "changes": ch}, clips=[("runLeaning", -1000)], faces=[(c(28, 9), "dotSmile")],
                                  path=[{"f": 0, "pos": [3.0, KZ + 4.6]}, {"f": 14, "pos": [2.0, KZ + 7.4]}, {"f": 30, "pos": [1.4, KZ + 8.4]}, {"f": 60, "pos": [1.4, KZ + 8.6]}]),
                              KUBA(-1.4, KZ + 9.2, "grittedAngry", yaw=30, faces=[(c(28, 8), "smug")])],
  med(0, KZ + 8.8, side=0.6, dist=10.4, h=3.4, ty=2.6), vfx=PLAC(), crowds=WATCHERS(34, "stunned"))

# ================================================================ H. finał (29-31)
cu = c(29)
S("stopped", cu, "after", [ZOS(1.3, KZ + 9.0, "nervous", ch="zosiaWild", yaw=-25, dial=D(1), faces=[(c(29, 4), "laugh")]), KUBA(-1.3, KZ + 9.2, "laugh", yaw=25),
                           TATA(-4.2, KZ + 3.0, "bigHappy", yaw=20), WIES(3.6, KZ + 1.6, "blank", ch="wiesioKwiat", yaw=-20)],
  med(0, KZ + 8.4, side=-0.6, dist=10.0, h=3.6, ty=2.8), vfx=PLAC(), crowds=WATCHERS(35, "cheer"))
cu = c(29, 4)
S("messyHair", cu, "after", [ZOS(1.2, KZ + 9.0, "laugh", ch="zosiaWild", yaw=-15, dial=D(1), faces=[(c(29, 8), "bigHappy")])], zosC(1.2, KZ + 9.0, side=1.2, dist=5.4, ty=2.7, h=3.0),
  vfx=PLAC(), crowds=WATCHERS(36, "cheer"))
cu = c(30)
S("cover", cu, "dusk", [ZOS(1.2, KZ + 9.0, "dotSmile", ch="zosiaWild", yaw=-10, dial=D(1), clips=[("dialTwist", 2)], faces=[(c(30, 2), "smug")])], zosD(1.2, KZ + 9.0, side=-0.6),
  vfx=PLAC(), crowds=PL_CROWD(37))
cu = c(30, 4)
S("chodz", cu, "dusk", [ZOS(1.2, KZ + 9.0, "happyArcs", ch="zosiaWild", yaw=-25, dial=D(1), talk=True, clips=[("dialTwist", -1000)], faces=[(c(30, 6), "bigHappy")])],
  zosC(1.2, KZ + 9.0, side=-1.4, dist=5.0), vfx=PLAC(), crowds=PL_CROWD(38))
cu = c(30, 6) if fr(c(31)) - fr(c(30, 6)) >= 20 else None
if cu:
    S("moved", cu, "dusk", [KUBA(-1.3, KZ + 9.2, "dotSmile", yaw=25, clips=[("heart", 2)], faces=[])], kubaC(-1.3, KZ + 9.2, side=1.2, dist=6.0), vfx=PLAC(), crowds=PL_CROWD(39))
cu = c(31); n_ = fr(c(31, 4)) - fr(cu); sfx(cu, "kroki", 0, -12, dur=4.0)
S("walkSlow", cu, "dusk", [KUBA(-1.3, KZ - 8, "happyArcs", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [-1.3, KZ - 8.0]}, {"f": 140, "pos": [-1.3, KZ - 14.0]}]),
                           ZOS(1.3, KZ - 8, "bigHappy", ch="zosiaWild", yaw=None, dial=D(1), clips=[("walk", -1000)], path=[{"f": 0, "pos": [1.3, KZ - 8.2]}, {"f": 140, "pos": [1.3, KZ - 14.2]}])],
  cam([0, 2.6, KZ - 11.0], [0.6, 3.2, KZ - 20.0], push=0.04), vfx=PLAC(), crowds=[crowd([-7, KZ - 60, -3.6, KZ - 16], 3, "water", 0, 40, walk=1.0, walkDir=0, bothWays=True, run=True, speed=0.9),
                                                                                   crowd([3.6, KZ - 60, 7, KZ - 16], 3, "fire", 0, 41, walk=1.0, walkDir=0, bothWays=True, run=True, speed=0.9)])
cu = c(31, 4)
S("chose", cu, "dusk", [KUBA(-1.4, KZ - 13.0, "happyArcs", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [-1.4, KZ - 13.0]}, {"f": 120, "pos": [-1.4, KZ - 19.0]}]),
                        ZOS(1.4, KZ - 13.0, "dotSmile", ch="zosiaWild", yaw=None, dial=D(1), clips=[("walk", -1000)], faces=[(c(31, 7), "bigHappy")], path=[{"f": 0, "pos": [1.4, KZ - 13.2]}, {"f": 120, "pos": [1.4, KZ - 19.2]}])],
  cam([0, 2.0, KZ - 16.0], [0.4, 2.2, KZ - 21.6], push=0.0, to=[0.4, 4.6, KZ - 30.0]), vfx=PLAC(), crowds=[crowd([-7, KZ - 70, -3.6, KZ - 20], 3, "water", 0, 42, walk=1.0, walkDir=0, bothWays=True, run=True, speed=0.9)])

# ================================================================ dodatkowe dźwięki
EXTRA = {"rule": [("click", 6, -8)], "gone": [], "zosia": [("pop_soft", 4, -10)], "waits": [("trzask", 2, -14)], "plusy": [("pop_b", 6, -7)], "steel": [],
         "kitchen": [("zgrzyt", 0, -12)], "giveJar": [("whoosh_quick", 2, -8)], "plac": [("loading_soft", 0, -16)],
         "wiesio": [], "pansy": [("pop_c", 4, -8)], "focus": [("clock_tick", 0, -12)], "toOneAgain": [("money", 40, -14)], "stopped": [("oklaski", 6, -18)], "chose": [("transition", 0, -12)]}
for s_ in shots:
    for kind, at_, gain in EXTRA.get(s_["id"].split("_", 1)[1], []):
        s_.setdefault("sfx", []).append({"type": kind, "at": at_, "gain": gain})

# ================================================================ żywe twarze: druga mina w dłuższych ujęciach
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

story = {"audio": "audio/pokretlo.wav", "width": 720, "height": 1280, "names": ["Zosia", "Kuba", "Wiesio"], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć -> story.json; średnio {W[-1]['end'] / len(shots):.2f} s")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 40
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
