"""story.json dla „W moim mieście twoja lampka świeci, gdy ktoś mocno o tobie myśli” (zgłoszenie #54, 24.12.2026).
usage: python3 projects/lampka/efekty.py; python3 projects/lampka/make_story.py; npx tsx scripts/build-video.ts projects/lampka   (z folderu studio)
Dwa miejsca: kuchnia Oli wieczorem (set kitchen, dressing "full"; stół przy oknie z lampką i szachami, za oknem blok naprzeciwko)
i podwórko zimą wieczorem (sunnyStreet ze śniegiem) w finale. Lampka: bryły na stole + flare (błyski) + shockwave (krąg światła)."""
import json, os, math, re, copy

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []
_SENT, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"):
    _SENT.append(_i); _i += len(re.findall(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż'-]+", _l))
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _SENT[n - 1] + k
L = lambda w, cue: fr(w) - fr(cue)            # klatka lokalna słowa w ujęciu zaczynającym się na cue

# ---------------------------------------------------------------- światło
def home(hs, hg, hi, kc, ki, sat=1.1, gain=(1.05, 1.0, 0.94), bloom=0.3, vig=0.12):
    return {"lights": {"hemi": {"sky": hs, "ground": hg, "intensity": hi}, "key": {"color": kc, "intensity": ki, "from": [-0.5, 0.6, 0.7], "shadow": True}},
            "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": bloom, "radius": 0.65, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 1.0},
                     "grade": {"saturation": sat, "contrast": 1.04, "lift": [0, 0, 0], "gain": list(gain), "gamma": 1, "vignette": vig}}}
EVE = home("#e8d8f0", "#7a6a72", 1.35, "#ffcf98", 2.0, 1.12, (1.06, 0.99, 0.92), 0.3, 0.18)        # wieczór, ciepło
BLUE = home("#a8b4ec", "#4a4a6a", 1.15, "#b8c4ff", 1.5, 1.05, (0.96, 0.99, 1.06), 0.26, 0.24)        # lampka zgaszona: granatowo
DAY = home("#f0e0d0", "#8a7a6a", 1.5, "#ffdcb0", 2.3, 1.1, (1.05, 1.0, 0.94), 0.26, 0.1)            # wspomnienie: dzień
GREY = copy.deepcopy(EVE); GREY["post"]["grade"]["saturation"] = 0.1                                # pauza
YARD = {"sky": {"top": "#22306a", "horizon": "#d88a8a", "gradientHeight": 0.5, "haze": "#c8a0b0", "hazeHeight": 0.06, "cloudLight": "#e8c0c8", "cloudDark": "#5a5080", "cloudCover": 0.3, "cloudScale": 1.2, "cloudSeed": 8},
        "fog": {"color": "#a898b8", "density": 0.004},
        "lights": {"hemi": {"sky": "#b8c0f0", "ground": "#c8c0d0", "intensity": 1.1}, "key": {"color": "#ffc090", "intensity": 2.0, "from": [0.55, 0.32, 0.65], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.32, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.04, "lift": [0, 0, 0], "gain": [1.04, 0.99, 0.97], "gamma": 1, "vignette": 0.16}}}
TABLE = {"x": -4.0, "z": -3.0, "yaw": 0, "length": 5.4, "width": 3.0, "height": 3.0, "color": "#c89a5a"}
HOME_P = {"table": TABLE, "chairs": [], "window": {"z": -5.5, "width": 5, "y0": 4.4, "y1": 8.6, "glow": 0.5, "sky": "#2a3260"}}
STREET_P = {"road": 7, "pavement": 4, "walls": ["#f3d27a", "#e9a98f", "#a9cbe0", "#b8d8b0", "#d9785c", "#f0c0a8", "#c8b0e0"],
            "clear": [[-6, -20, 6, 2]], "plain": [[-11.5, -17, -10.5, -11], [10.5, -17, 11.5, -11]]}
SCENES = {
    "eve": dict(set="kitchen", setParams=HOME_P, look="INTERIOR_NEUTRAL", lookOverrides=EVE, vivid=0.7, shadow={"focus": [-5, 3, -4], "extent": 26}),
    "blue": dict(set="kitchen", setParams=HOME_P, look="INTERIOR_NEUTRAL", lookOverrides=BLUE, vivid=0.6, shadow={"focus": [-5, 3, -4], "extent": 26}),
    "day": dict(set="kitchen", setParams={**HOME_P, "window": {**HOME_P["window"], "glow": 0.95, "sky": "#cfe4fa"}}, look="INTERIOR_NEUTRAL", lookOverrides=DAY, vivid=0.9, shadow={"focus": [-5, 3, -4], "extent": 26}),
    "grey": dict(set="kitchen", setParams=HOME_P, look="INTERIOR_NEUTRAL", lookOverrides=GREY, vivid=0.0, shadow={"focus": [-5, 3, -4], "extent": 26}),
    "yard": dict(set="sunnyStreet", setParams=STREET_P, look="SUNNY_TOY", lookOverrides=YARD, vivid=0.6, shadow={"focus": [0, 0, -10], "extent": 40}),
}

# ---------------------------------------------------------------- aktorzy i kamera
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), talk=False, **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": cl, "word": w} if isinstance(w, int) and w >= 0 else {"clip": cl, "at": -w - 1000}) for cl, w in clips]
    if talk: a["talk"] = True
    a.update(kw); return a
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "mouthSmall": "dotSmile"}
OLA = lambda x, z, face="neutralTalk", ch="ola", **k: A(ch, x, z, k.pop("yaw", 0), face, **{"life": 0.6, **k})
def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.6):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": t, "ease": "linear"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def kid(x, z, side=1.2, dist=7.2, ty=3.05, h=3.5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)          # Ola (0.72): twarz
def kac(x, z, side=1.1, dist=6.0, ty=2.95, h=3.3, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)          # Kacper (0.64)
def adult(x, z, side=1.6, dist=8.0, ty=4.7, h=4.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)        # mama
def gran(x, z, side=1.6, dist=8.4, ty=5.1, h=5.3, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)         # dziadek (1.1)
IMPACT = lambda f=0, a=0.5: [{"f0": f, "f1": f + 10, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]

def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, r2=None, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h] + ([r2] if r2 else []), color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def V(type, **k): return {"type": type, **k}
FAR = lambda p: [p[0], p[1] - 60, p[2]]      # rzecz schowana pod podłogą (pojawia się przez to/f0/f1)
def appear(item, f):  # przedmiot pojawia się w klatce f
    it = dict(item); p = it["pos"]; it.update(pos=FAR(p), to=p, f0=f, f1=f + 1); return it
def vanish(item, f):
    it = dict(item); p = it["pos"]; it.update(to=FAR(p), f0=f, f1=f + 1); return it

# ---------------------------------------------------------------- kuchnia: stół, lampka, szachy, talerze, blok za oknem
TOP = 3.14
LX, LZ = -2.3, -2.6                           # lampka (prawy koniec stołu)
BX, BZ = -4.5, -2.7                           # szachownica
PX, PZ = -6.0, -2.3                          # wieża brudnych talerzy
BULB = [LX, 3.98, LZ]
def LAMP(state="on"):
    """state: on (spokojne miodowe światło) | off (zgaszona) | blink (sam klosz, błyski robią flary)"""
    lit = state == "on"
    return [cyl([LX, TOP + 0.12, LZ], 0.42, 0.2, "#7a4a2a"), cyl([LX, TOP + 0.62, LZ], 0.07, 0.8, "#c8a040"),
            sph(BULB, 0.27, "#ffe8a8" if lit else "#d8d0b8", **({"glow": 1.1} if lit else {})),
            cyl([LX, 4.5, LZ], 0.42, 0.75, "#f2903a", r2=0.85), cyl([LX, 4.9, LZ], 0.45, 0.06, "#c8602a")]
def CHESS(dust=False, card=True, pawn=True):
    it = [box([BX, TOP + 0.05, BZ], [1.8, 0.08, 1.8], "#f2e2c0"),
          box([BX - 0.45, TOP + 0.11, BZ - 0.45], [0.9, 0.02, 0.9], "#6a3e22"), box([BX + 0.45, TOP + 0.11, BZ + 0.45], [0.9, 0.02, 0.9], "#6a3e22"),
          cyl([BX - 0.5, TOP + 0.36, BZ + 0.4], 0.16, 0.46, "#fbf6ea"), cyl([BX + 0.5, TOP + 0.42, BZ + 0.0], 0.17, 0.58, "#2a2a30"),
          sph([BX + 0.5, TOP + 0.8, BZ + 0.0], 0.16, "#2a2a30")]
    if pawn: it.append(cyl([BX + 0.45, TOP + 0.36, BZ + 0.45], 0.16, 0.46, "#fbf6ea"))
    if card: it.append(dict(shape="plate", pos=[BX, TOP + 0.5, BZ - 1.02], size=[1.2, 0.7, 0.05], color="#f6f0e0", text="19:00", bg="#fff6d8", ink="#c83a2a", **({"dust": 0.8} if dust else {})))
    if dust: it.append(box([BX, TOP + 0.16, BZ], [1.6, 0.03, 1.6], "#cfc6b8"))
    return it
def PLATES(n=5, wob=True):
    it = []
    for k in range(n):
        it.append(cyl([PX + (0.08 if k % 2 else -0.06), TOP + 0.09 + k * 0.17, PZ], 0.62, 0.12, "#f8f6f0", **({"pivot": [PX, TOP, PZ], "wobble": {"axis": "z", "amp": 2 + k * 1.5, "period": 9}} if wob else {})))
    it.append(cyl([PX, TOP + 0.09 + n * 0.17 - 0.07, PZ], 0.4, 0.02, "#c8702a", **({"pivot": [PX, TOP, PZ], "wobble": {"axis": "z", "amp": 2 + n * 1.5, "period": 9}} if wob else {})))
    return it
# blok naprzeciwko w oknie (lewa ściana x = -15, okno z -5.5, y 6..9.8): ciemna fasada, okna w kolorach, okno dziadka ciemne
WIN = [(-7.0, 5.6), (-5.5, 5.6), (-4.0, 5.6), (-7.0, 7.4), (-5.5, 7.4), (-4.0, 7.4)]
WCOL = ["#ffd36a", "#ff9a6a", "#8ad0ff", "#a8f0a0", "#ffb0d8", "#ffe28a"]
GW = 1                                         # okno dziadka: (-5.5, 7.1)
def BLOCK(lit=(0, 2, 3, 4, 5), on_at=None, gran=False, gran_at=None):
    """lit = które okna świecą; on_at = {okno: klatka zapalenia}; gran = okno dziadka świeci (od klatki gran_at)"""
    it = [box([-15.43, 6.5, -5.5], [0.03, 4.3, 5.1], "#2e3460")]
    for i, (z, y) in enumerate(WIN):
        if i == GW:
            dark = box([-15.39, y, z], [0.03, 0.9, 1.0], "#14162a")
            if gran: it.append(appear(box([-15.37, y, z], [0.03, 0.9, 1.0], "#ffd36a", glow=1.2), gran_at or 0))
            it.append(dark)
            continue
        w = box([-15.38, y, z], [0.03, 0.9, 1.0], WCOL[i], glow=1.0)
        if on_at and i in on_at: it += [appear(w, on_at[i]), box([-15.39, y, z], [0.03, 0.9, 1.0], "#14162a")]
        elif i in lit: it.append(w)
        else: it.append(box([-15.39, y, z], [0.03, 0.9, 1.0], "#14162a"))
    return it
WSNOW = V("snow", count=60, box=[0.25, 4.0, 4.8], centre=[-15.32, 6.5, -5.5], speed=0.04, size=0.05, drift=0.3, wind=0.05, opacity=0.9)
def FLARE(pos, keys, size=3.2, color="#ffd36a"): return V("flare", pos=list(pos), size=size, color=color, lit=keys)
def blink_keys(frames, peak=1.0, rest=0.0, hold=3, fall=10):
    k = [{"f": 0, "v": rest}]
    for f in frames: k += [{"f": f - 1, "v": rest}, {"f": f + 1, "v": peak}, {"f": f + hold, "v": peak * 0.85}, {"f": f + hold + fall, "v": rest, "ease": "easeOutCubic"}]
    return k
def RING(f, size=9.0, pal="gold", y=TOP + 0.3, pos=None): return V("shockwave", pos=pos or [LX, y, LZ], size=size, on=f, life=20, pal=pal, dome=False)
def BLINKS(frames, big=(), steady=False, size=3.0):
    """trzy (albo więcej) błysków lampki: flara, krąg światła na stole; big = indeksy mocniejszych (z błyskiem ekranu)"""
    v = [FLARE(BULB, blink_keys(frames, rest=0.35 if steady else 0.0), size=size)]
    for i, f in enumerate(frames):
        v.append(RING(f, 7 + 2.5 * i if big else 8))
        if i in big: v.append(V("flash", on=f + 1, life=6, k=0.22 + 0.06 * i, color="#ffd890"))
    return v
def NAPS(f0, n=10, seed=1, up=True, spread=3.2, base=None, dur=14, y1=8.0):
    """serwetki: lecą w górę od lampki (up) albo opadają jak śnieg"""
    it = []; b = base or [LX, TOP + 0.3, LZ]
    for k in range(n):
        a = (k * 2.39996 + seed) % (2 * math.pi); r = spread * (0.5 + 0.5 * ((k * 0.618 + seed * 0.3) % 1))
        hi = [b[0] + math.cos(a) * r, y1 - (k % 4) * 0.7, b[2] + math.sin(a) * r * 0.6]
        lo = [b[0] + math.cos(a) * r * 0.7, TOP + 0.2 if abs(math.sin(a) * r * 0.6) < 1.4 and abs(math.cos(a) * r * 0.7) < 2.6 else 0.05, b[2] + math.sin(a) * r * 0.42]
        p0, p1 = (b, hi) if up else (hi, lo)
        it.append(dict(shape="box", pos=list(p0), to=p1, f0=f0 + k % 3, f1=f0 + dur + k % 5, size=[0.55, 0.03, 0.55], color="#fbfbff", rotY=(k * 47) % 90, rotX=(k * 31) % 60, rotX1=(k * 31) % 60 + 140, rotZ=(k * 17) % 40))
    return it
def KITCHEN(lamp="on", chess=None, plates=0, block=None, extra=(), snow=True):
    it = LAMP(lamp) + (chess if chess is not None else CHESS()) + (PLATES(plates) if plates else []) + (block if block is not None else BLOCK()) + list(extra)
    v = [props(*it)]
    if snow: v.append(WSNOW)
    return v

# ---------------------------------------------------------------- podwórko (sunnyStreet nocą, śnieg): okno Oli po lewej, okno dziadka po prawej
OZ_ = -14.0
GROUND = [box([0, 0.02, -60], [14, 0.04, 160], "#eef2fa"), box([-9, 0.37, -60], [3.9, 0.04, 160], "#f6f8fc"), box([9, 0.37, -60], [3.9, 0.04, 160], "#f6f8fc")]
for k in range(8): GROUND.append(box([-4 + (k * 5.3) % 9, 0.05, -2 - k * 6.1], [1.6 + (k % 3) * 0.6, 0.06, 1.1], "#ffffff", rotY=(k * 37) % 90))
def WINDOWS(gran_on=None, ola_on=True, both_blink=None):
    """okno Oli (x -11) i okno dziadka (x 11) na 2. piętrze, z = OZ_"""
    it = []
    for side, on in ((-1, ola_on), (1, gran_on is not None)):
        x = side * 10.96
        it += [box([x, 10.4, OZ_], [0.06, 2.6, 3.0], "#14162a"), box([x - side * 0.1, 10.4, OZ_], [0.06, 2.9, 0.22], "#f4efe6"), box([x - side * 0.1, 9.0, OZ_], [0.12, 0.18, 3.4], "#f4efe6")]
        if on:
            w = box([x - side * 0.05, 10.4, OZ_], [0.05, 2.6, 3.0], "#ffd36a", glow=1.0)
            it.append(appear(w, gran_on) if side == 1 and gran_on else w)
    return it
def YARDV(gran_on=None, extra=(), snow=True):
    v = [props(*GROUND, *WINDOWS(gran_on), *extra)]
    if snow: v.append(V("snow", count=900, box=[46, 26, 40], centre=[0, 12, -12], speed=0.05, size=0.08, drift=0.8, wind=0.15, opacity=0.85))
    return v
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, **kw}
TOWN = lambda seed=1: [crowd([-5, -90, 6, -40], 10, "water", 0, seed, mood="calm", walk=0.5, walkDir=0, bothWays=True), crowd([-5, -90, 6, -40], 6, "fire", 0, seed + 7, mood="calm", walk=0.5, walkDir=0, bothWays=True)]

# ---------------------------------------------------------------- ujęcie
MANUAL_SFX = {}
def sfx(cue, kind, at_=0, gain=-4, **kw): MANUAL_SFX.setdefault(cue, []).append({"type": kind, "at": at_, "gain": gain, **kw})
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), **over):
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    s.update(over)
    ex = list(MANUAL_SFX.get(cue, []))
    if any(k.get("f") == -1 for k in camera.get("keys", [])): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -6})
    if shots and shots[-1]["set"] != s["set"]: ex.append({"type": "transition", "at": 0, "gain": -5})
    if scene == "yard": ex.append({"type": "wiatr", "at": 0, "dur": "shot", "gain": -14})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"
    if s.pop("still", False): s["camera"]["punch"] = [{"f": 0, "z": 1}]
    shots.append(s)

O1 = (0.6, -0.8)                             # Ola przy stole
K1 = (4.6, -2.6)                              # Kacper na środku kuchni
M1 = (-9.0, -0.6)                            # mama przy talerzach

# ================================================================ 1. zasada świata: lampka wybucha światłem
cu = c(1); sfx(cu, "trzask", 0, 2); sfx(cu, "blask", 0, -2); sfx(cu, "brzdek", 4, -6); sfx(cu, "whoosh_quick", 2, -4)
S("wybuch", cu, "eve", [OLA(O1[0], O1[1], "hollowShock", yaw=-25, path=[{"f": 0, "pos": list(O1)}, {"f": 10, "pos": [O1[0] + 0.6, O1[1] + 0.5]}], look=[-0.04, -0.02]),
                        A("mama", M1[0], M1[1] - 3.0, 35, "worried", life=0.4)],
  cam([-0.6, 3.3, -1.6], [3.0, 3.8, 6.0], push=0.12, shake=IMPACT(0, 0.8)),
  vfx=KITCHEN("blink", plates=5, extra=NAPS(0, 12, 1, up=True, dur=20)) + [FLARE(BULB, [{"f": 0, "v": 1.1}, {"f": 14, "v": 0.6, "ease": "easeOutCubic"}, {"f": 28, "v": 0.3}], size=2.6), RING(0, 14), V("flash", on=0, life=6, k=0.12, color="#ffd890")])
cu = c(1, 8); f2 = L(c(1, 10), cu); sfx(cu, "riser", f2, -6, lead=0.8); sfx(cu, "blask", f2, 0); sfx(cu, "whoosh_air", f2 + 2, -4)
S("mocno", cu, "eve", [OLA(O1[0] + 0.8, O1[1] + 0.8, "hollowShock", life=0.2, yaw=-10, look=[-0.04, -0.03], faces=[(c(1, 12), "hollowShock")])],
  cam([-1.6, 4.0, -2.6], [7.2, 6.2, 7.6], push=0.1, shake=IMPACT(f2, 0.7)),
  vfx=KITCHEN("blink", plates=5, extra=NAPS(0, 6, 3, up=False, y1=7.0, dur=10) + NAPS(f2, 12, 5, up=True, spread=4.2, dur=22)) + [FLARE(BULB, [{"f": 0, "v": 0.3}, {"f": f2 - 1, "v": 0.3}, {"f": f2 + 1, "v": 2.0}, {"f": f2 + 20, "v": 0.6, "ease": "easeOutCubic"}], size=5.5), RING(f2, 18), RING(f2 + 6, 26), V("flash", on=f2 + 1, life=8, k=0.35, color="#ffd890")])

# ================================================================ 2-3. mama i brudne talerze
cu = c(2); sfx(cu, "brzdek", 2, -4); sfx(cu, "bzyk", 0, -8)
S("talerze", cu, "eve", [A("mama", M1[0], M1[1], 45, "angryFrown", clips=[("pointFwd", c(2, 3)), ("stomp", c(2, 5))], faces=[(c(2, 5), "angryTalk")])],
  adult(M1[0], M1[1], side=-2.4, dist=7.8, whip=4),
  vfx=KITCHEN("blink", plates=6) + [FLARE(BULB, [{"f": 0, "v": 0.4}, {"f": 30, "v": 0.9}, {"f": 60, "v": 1.3}], size=3.4, color="#ffb050")])
cu = c(2, 4); fz = L(c(2, 7), cu); sfx(cu, "brzdek", fz, -3); sfx(cu, "stuk", fz, -8)
S("tupie", cu, "eve", [A("mama", M1[0], M1[1], 50, "angryTalk", clips=[("stomp", c(2, 6))], faces=[(c(2, 7), "grittedAngry")])],
  cam([PX + 0.2, 4.2, PZ], [M1[0] + 7.6, 4.8, M1[1] + 5.4], push=0.08, shake=IMPACT(fz, 0.4)),
  vfx=KITCHEN("blink", plates=6) + [FLARE(BULB, [{"f": 0, "v": 0.9}, {"f": fz, "v": 1.5}, {"f": fz + 6, "v": 1.1}], size=3.6, color="#ff9a40")], still=True)
cu = c(3); sfx(cu, "brzdek", 3, -5)
S("pozmywac", cu, "eve", [A("mama", M1[0], M1[1], 45, "scream", clips=[("stomp", c(3, 1))], talk=True)], adult(M1[0], M1[1], side=-2.0, dist=7.6, whip=-3),
  vfx=KITCHEN("blink", plates=6) + [FLARE(BULB, [{"f": 0, "v": 1.2}, {"f": 20, "v": 1.6}], size=3.6, color="#ff9a40")])
cu = c(3, 3); ft = 0; sfx(cu, "trzask", 0, 2); sfx(cu, "blask", 0, -3); sfx(cu, "pac", L(c(3, 5), cu) + 4, -4)
S("trzask", cu, "eve", [OLA(O1[0], O1[1], "hollowShock", yaw=-15, faces=[(c(3, 5), "nervous")], look=[0.0, -0.05])],
  kid(O1[0], O1[1], side=1.4, dist=6.6, shake=IMPACT(0, 0.9)),
  vfx=KITCHEN("blink", plates=6, extra=NAPS(0, 8, 7, up=False, y1=7.5, dur=26, base=[O1[0], TOP, O1[1]], spread=2.6) +
              [dict(shape="box", pos=[O1[0] + 0.3, 6.5, O1[1] + 0.9], to=[O1[0] + 0.06, 3.42, O1[1] + 0.66], f0=L(c(3, 5), cu) - 8, f1=L(c(3, 5), cu) + 4, size=[0.36, 0.02, 0.3], color="#fbfbff", rotX=10, rotX1=80)])
  + [FLARE(BULB, [{"f": 0, "v": 2.0}, {"f": 16, "v": 0.5, "ease": "easeOutCubic"}], size=5.0, color="#ff9a40"), RING(0, 16, "gold"), V("flash", on=0, life=7, k=0.3, color="#ffb070")])

# ================================================================ 4. czekam na Kacpra: lampka gaśnie
cu = c(4); sfx(cu, "click", L(c(4, 2), cu), -2); sfx(cu, "clock_tick", 0, -10, dur=2.5); sfx(cu, "gasnie", L(c(4, 2), cu), -8)
S("czekam", cu, "blue", [OLA(2.8, 0.8, "worried", yaw=None, clips=[("walk", -1000)], path=[{"f": 0, "pos": [3.4, 1.0]}, {"f": L(c(4, 5), cu), "pos": [0.4, -0.6]}], look=[-0.03, 0])],
  cam([0.4, 3.4, -1.4], [5.0, 4.4, 7.2], push=0.12),
  vfx=KITCHEN("off", block=BLOCK()) + [FLARE(BULB, [{"f": 0, "v": 0.6}, {"f": L(c(4, 2), cu), "v": 0.6}, {"f": L(c(4, 2), cu) + 3, "v": 0}], size=3.0)])
cu = c(4, 7); sfx(cu, "stuk", 6, -10)
S("kumpel", cu, "blue", [OLA(0.4, -0.8, "worried", yaw=-40, clips=[("reachForward", cu)], faces=[(c(4, 9), "nervous")], look=[-0.04, -0.03])], kid(0.4, -0.8, side=1.6, dist=7.0),
  vfx=KITCHEN("off"))

# ================================================================ 5. wspomnienie: kanapka
cu = c(5); sfx(cu, "transition", 0, -6); sfx(cu, "chrup" if False else "pac", 6, -6)
S("kanapka", cu, "day", [A("kacper", K1[0], K1[1], 15, "bigHappy", prop="cookie", propColor="#e8c070", clips=[("handUpQuick", cu)], faces=[(c(5, 2), "laugh")], talk=True)], kac(K1[0], K1[1], side=1.4, dist=6.2, whip=3),
  vfx=KITCHEN("off", snow=False))
cu = c(5, 3); sfx(cu, "whoosh_quick", 2, -6)
S("zaPozno", cu, "day", [OLA(1.2, -0.2, "angryTalk", yaw=50, faces=[(c(5, 7), "grittedAngry")], talk=True), A("kacper", K1[0] + 0.6, K1[1] - 0.6, -30, "smug", life=0.6)],
  kid(1.2, -0.2, side=-3.0, dist=6.8), vfx=KITCHEN("off", snow=False))

# ================================================================ 6. pionek o szachownicę
cu = c(6); fs = L(c(6, 2), cu); sfx(cu, "stuk", fs, 4); sfx(cu, "whoosh_quick", fs - 6, -6)
pawn_drop = dict(shape="cyl", pos=[BX + 0.45, TOP + 2.6, BZ + 0.45], to=[BX + 0.45, TOP + 0.36, BZ + 0.45], f0=fs - 6, f1=fs, size=[0.16, 0.46], color="#fbf6ea")
jump = lambda it, f: {**it, "to": [it["pos"][0], it["pos"][1] + 0.25, it["pos"][2]], "f0": f, "f1": f + 3}
ch = CHESS(pawn=False)
ch = ch[:3] + [jump(ch[3], fs), jump(ch[4], fs), jump(ch[5], fs)] + ch[6:]
S("pionek", cu, "eve", [], cam([BX + 0.2, TOP + 0.4, BZ], [BX + 1.6, TOP + 2.0, BZ + 3.6], push=0.08, shake=IMPACT(fs, 0.6)),
  vfx=KITCHEN("off", chess=ch + [pawn_drop]) + [RING(fs, 5, "blue", pos=[BX, TOP + 0.2, BZ])], still=True)
cu = c(6, 4); sfx(cu, "swisz", L(c(6, 8), cu), -8)
S("twojRuch", cu, "eve", [OLA(-11.0, 0.6, "angryFrown", yaw=40, prop="pawn", clips=[("showHand", cu)], faces=[(c(6, 8), "smug")], talk=True, look=[-0.04, 0])],
  kid(-11.0, 0.6, side=3.6, dist=5.6, rise=0.2), vfx=KITCHEN("off"))

# ================================================================ 7. dziewiętnasta: stuk, stuk, stuk
cu = c(7); sfx(cu, "clock_tick", 0, -6, dur=1.6); sfx(cu, "bim", L(c(7, 2), cu), -8)
S("zegar", cu, "eve", [OLA(1.4, -6.2, "worried", yaw=15, look=[0, -0.06], faces=[(c(7, 2), "hollowShock")])], cam([0, 8.6, -10.6], [1.2, 7.4, -4.6], push=0.0, to=[1.6, 5.4, -2.4]), vfx=KITCHEN("off"))
cu = c(7, 3); K7 = [L(c(7, 4 + i), cu) for i in range(3)]
for f in K7: sfx(cu, "stuk", f, 2)
S("mruga", cu, "eve", [OLA(-4.0, -6.8, "hollowShock", yaw=30, look=[0.03, -0.02], faces=[(c(7, 6), "bigHappy")])], cam([LX, 4.2, LZ], [LX + 2.6, 4.6, LZ + 5.0], push=0.06), vfx=KITCHEN("blink") + BLINKS(K7), still=True)
cu = c(8)
S("ha", cu, "eve", [OLA(O1[0], O1[1], "bigHappy", yaw=-10, clips=[("castUpBoth", cu)], faces=[(c(8, 5), "laugh")], talk=True)], kid(O1[0], O1[1], side=1.2, dist=6.8, whip=4),
  vfx=KITCHEN("blink") + [V("embers", centre=[O1[0], 3.5, O1[1]], box=[4.8, 3.6, 4.8], count=40, rise=1.5, size=0.12, hot="#fff3b4", cool="#ffd36a", gain=1.6)])
cu = c(8, 5); sfx(cu, "dzyn", 4, -8)
S("obrot", cu, "eve", [OLA(2.4, -6.4, "laugh", yaw=10, clips=[("clap", cu)], look=[0, -0.03])],
  cam([2.4, 3.0, -6.6], [4.6, 3.6, 1.0], push=0.1), vfx=KITCHEN("blink") + [V("embers", centre=[2.4, 3.5, -6.6], box=[6.0, 4.5, 6.0], count=50, rise=2.0, size=0.12, hot="#fff3b4", cool="#ffd36a", gain=1.6)])

# ================================================================ 9. co wieczór
cu = c(9); K9 = [4, 10, 16]
for f in K9: sfx(cu, "stuk", f, -2)
S("kubek", cu, "eve", [OLA(0.4, -0.8, "smug", yaw=-30, prop="jar", propColor="#e84a3a")], kid(0.4, -0.8, side=1.6, dist=7.0), vfx=KITCHEN("blink") + BLINKS(K9))
cu = c(9, 3); sfx(cu, "stuk", 2, -4); sfx(cu, "stuk", 8, -4); sfx(cu, "stuk", 14, -4)
S("pizama", cu, "eve", [OLA(0.4, -0.8, "worried", ch="olaPiz", yaw=-20)], kid(0.4, -0.8, side=-1.2, dist=7.0),
  vfx=KITCHEN("blink", chess=CHESS(dust=True)) + BLINKS([2, 8, 14]))
cu = c(9, 4); sfx(cu, "clock_tick", 0, -10, dur=2.0)
S("aniSlowa", cu, "eve", [OLA(0.4, -0.8, "nervous", ch="olaPiz", yaw=-20, faces=[(c(9, 7), "worried")], look=[0.03, -0.04])], kid(0.4, -0.8, side=0.8, dist=6.4),
  vfx=KITCHEN("off", chess=CHESS(dust=True)))

# ================================================================ 10. ciemne okno naprzeciwko
cu = c(10); on = {0: 6, 2: 12, 3: 18, 4: 24, 5: 30}
for f in on.values(): sfx(cu, "pop_soft", f, -8)
sfx(cu, "dudnienie", L(c(10, 4), cu), -10)
S("okno", cu, "blue", [], cam([-15.2, 6.5, -5.5], [-9.4, 5.2, -2.4], push=0.08), vfx=KITCHEN("off", block=BLOCK(on_at=on)), still=True)
cu = c(10, 7); sfx(cu, "whoosh_quick", 4, -8)
S("wazniejsze", cu, "blue", [OLA(-12.2, -3.6, "deadpan", yaw=60, clips=[("shrugOut", c(10, 8))], faces=[(c(10, 9), "smug")], talk=True)],
  kid(-12.2, -3.6, side=5.0, dist=3.8, ty=3.1, h=3.4), vfx=KITCHEN("off"))

# ================================================================ 11. Kacper przychodzi
cu = c(11); sfx(cu, "kroki", 0, -8, dur=2.0); sfx(cu, "bzyk", L(c(11, 3), cu), -6); sfx(cu, "bell_pop", L(c(11, 3), cu), -8)
S("przylazl", cu, "eve", [A("kacper", 4.6, 1.4, None, "worried", clips=[("walk", -1000)], path=[{"f": 0, "pos": [6.0, 2.0]}, {"f": L(c(11, 6), cu), "pos": [K1[0], K1[1]]}], pitch=0, look=[0, 0.06]),
                         OLA(0.4, -0.8, "deadpan", yaw=30)],
  cam([2.4, 3.4, -1.6], [6.6, 5.6, 9.6], push=0.12), vfx=KITCHEN("on") + [V("snow", count=24, box=[1.2, 1.2, 1.2], centre=[K1[0], 3.6, K1[1]], speed=0.03, size=0.06, drift=0.2, wind=0.0, opacity=0.9)], still=True)
cu = c(11, 7)
S("przeprosiny", cu, "eve", [A("kacper", K1[0], K1[1], -10, "nervous", talk=True, look=[0, 0.06], faces=[(c(11, 9), "worried")])], kac(K1[0], K1[1], side=-1.2, dist=6.0), vfx=KITCHEN("on"))
cu = c(11, 9)
S("satysfakcja", cu, "eve", [OLA(0.4, -0.8, "smug", yaw=30, faces=[(c(11, 9) + 1, "happyArcs")])], kid(0.4, -0.8, side=-1.0, dist=6.8), vfx=KITCHEN("on"))

# ================================================================ 12. znowu dziewiętnasta
cu = c(12); sfx(cu, "bim", 2, -8)
S("wybila", cu, "eve", [OLA(0.6, -0.8, "worried", yaw=20, look=[0, -0.06], clips=[("pointFwd", c(12, 3))], faces=[(c(12, 3), "bigHappy")])], kid(0.6, -0.8, side=1.4, dist=7.0),
  vfx=KITCHEN("on"))
cu = c(12, 4); K12 = [L(c(12, 5 + i), cu) for i in range(3)]
for i, f in enumerate(K12): sfx(cu, "stuk", f, 2 + 2 * i)
sfx(cu, "riser", K12[2], -6, lead=1.0)
S("stukx3", cu, "eve", [OLA(1.0, -0.2, "bigHappy", yaw=-30, look=[-0.04, -0.03]), A("kacper", K1[0] + 0.6, K1[1] - 0.8, -40, "hollowShock")],
  cam([0.8, 3.8, -2.4], [5.8, 5.2, 7.4], push=0.08, shake=IMPACT(K12[2], 0.6)),
  vfx=KITCHEN("on", extra=NAPS(K12[2], 10, 9, up=True, dur=18)) + BLINKS(K12, big=(0, 1, 2), steady=True, size=3.8), still=True)

# ================================================================ 13. PAUZA z prośbą o lajka: świat staje i szarzeje
cu = c(13); sfx(cu, "click", 2, 4)
STOI = lambda: props(*[dict(shape="box", pos=p, size=[0.55, 0.03, 0.55], color="#fbfbff", rotY=r, rotX=40) for p, r in (([-0.2, 6.8, -3.4], 20), ([2.0, 7.6, -2.0], 60), ([-2.0, 6.2, -1.2], 35), ([3.0, 5.8, -4.4], 75), ([-1.0, 8.4, -5.0], 10))])
S("pauza", cu, "grey", [OLA(O1[0], O1[1], "hollowShock", yaw=0, life=0, emote=False), A("kacper", K1[0] + 0.6, K1[1] - 0.8, -40, "hollowShock", life=0, emote=False, blink=False)],
  cam([O1[0] + 1.2, 3.2, O1[1]], [O1[0] + 1.6, 3.8, 8.6], push=0.0, to=[O1[0] + 1.6, 3.8, 8.6]),
  vfx=KITCHEN("on", snow=False) + [STOI(), V("counter", pos=[O1[0], 5.4, O1[1]], size=1.6, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 3, "t": "pauza"}])], energy=False)
cu = c(13, 3); hl = L(c(13, 8), cu); sfx(cu, "dzyn", hl, 0)
S("lajk", cu, "grey", [OLA(O1[0], O1[1], "dotSmile", yaw=0, clips=[("holdUp", max(0, hl - 4) * -1 - 1000)], faces=[(c(13, 7), "happyArcs")], talk=True, emote=False)],
  kid(O1[0], O1[1], side=0.2, dist=7.0, push=0.04),
  vfx=KITCHEN("on", snow=False) + [STOI(), V("counter", pos=[O1[0] + 1.3, 4.3, O1[1]], size=1.1, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "pauza"}, {"f": hl, "t": "lajk"}])], energy=False)
cu = c(13, 9); sfx(cu, "click", 0, 4); sfx(cu, "whoosh_air", L(c(14), cu) - 8, 0)
S("graj", cu, "grey", [OLA(O1[0], O1[1], "smug", yaw=20, talk=True, emote=False, clips=[("pointFwd", cu)]), A("kacper", K1[0] + 0.6, K1[1] - 0.8, -40, "hollowShock", life=0, emote=False)],
  cam([2.6, 3.2, -1.8], [2.8, 3.8, 8.6], push=0.04),
  vfx=KITCHEN("on", snow=False) + [STOI(), V("counter", pos=[2.6, 5.2, -1.8], size=1.6, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "graj"}])], energy=False)

# ================================================================ 14. to nie ja
cu = c(14); sfx(cu, "pop_b", L(c(14, 3), cu), -4)
naps_fall = NAPS(0, 10, 9, up=False, y1=7.0, dur=8)
S("wielkieOczy", cu, "eve", [A("kacper", K1[0], K1[1], -10, "blank", faces=[(c(14, 3), "hollowShock")], look=[0, -0.02])], kac(K1[0], K1[1], side=1.0, dist=5.6, whip=-3),
  vfx=KITCHEN("on", extra=naps_fall) + [FLARE(BULB, [{"f": 0, "v": 1.2}, {"f": 10, "v": 0.3, "ease": "easeOutCubic"}], size=3.6)])
cu = c(14, 5); fb = L(c(14, 10), cu); sfx(cu, "brzuch", fb, 2)
S("kanapce", cu, "eve", [A("kacper", K1[0], K1[1], -15, "mouthSmall", clips=[("shrugOut", c(14, 6))], faces=[(c(14, 11), "dotSmile")], talk=True, look=[0.04, 0])], kac(K1[0], K1[1], side=-1.0, dist=5.8),
  vfx=KITCHEN("on"))

# ================================================================ 15. to kto?
cu = c(15); sfx(cu, "clock_tick", 0, -10, dur=2.0); sfx(cu, "bzyk", 0, -8)
S("ktoStukal", cu, "eve", [OLA(-1.0, 0.6, "worried", yaw=-20, clips=[("scratchHead", cu)], look=[-0.04, -0.05], faces=[(c(15, 4), "nervous")], talk=True), A("kacper", -4.0, -6.4, 20, "blank", look=[0.04, 0])],
  cam([-2.2, 3.4, -2.6], [3.0, 4.4, 6.8], push=0.12), vfx=KITCHEN("on", chess=CHESS(dust=True)) + [V("embers", centre=[LX, 4.6, LZ], box=[2.4, 1.7999999999999998, 2.4], count=26, rise=0.8, size=0.08, hot="#fff3b4", cool="#ffd36a", gain=1.6)], still=True)

# ================================================================ 16. szachy i kartka 19:00
cu = c(16); sfx(cu, "whoosh_quick", 6, -6)
dust_off = box([BX, TOP + 0.16, BZ], [1.6, 0.03, 1.6], "#cfc6b8"); dust_off.update(to=[BX - 1.0, TOP + 1.4, BZ + 0.6], f0=8, f1=20)
S("zdmuchuje", cu, "eve", [OLA(-4.4, -6.2, "blank", yaw=10, look=[0, 0.06], faces=[(c(16, 3), "worried")])], cam([BX, TOP + 0.6, BZ - 0.4], [BX + 2.2, TOP + 2.6, BZ + 4.4], push=0.08),
  vfx=KITCHEN("on", chess=CHESS() + [dust_off]) + [V("steam", pos=[BX + 0.4, TOP + 0.4, BZ + 0.6], count=8, spread=1.0, rise=1.2, size=0.8, color="#e8e0d0", opacity=0.5, period=30)], still=True)
cu = c(16, 5); sfx(cu, "stuk", 3, -4); sfx(cu, "camera_shutter", 0, -8)
S("kartka", cu, "eve", [], cam([BX, TOP + 0.5, BZ - 1.0], [BX - 0.3, TOP + 2.3, BZ + 1.0], push=0.06), vfx=KITCHEN("on"), still=True)
cu = c(16, 6)
S("dziadek", cu, "eve", [OLA(0.4, -0.8, "worried", yaw=-30, faces=[(c(16, 9), "hollowShock")], look=[-0.03, 0])], kid(0.4, -0.8, side=1.0, dist=6.6, whip=3), vfx=KITCHEN("on"))

# ================================================================ 17. stuk stuk stuk przez podwórko
cu = c(17)
S("poganial", cu, "eve", [OLA(-12.2, -3.6, "hollowShock", yaw=60, faces=[(c(17, 3), "worried")])], kid(-12.2, -3.6, side=5.0, dist=3.8, ty=3.1, h=3.4), vfx=KITCHEN("on"))
cu = c(17, 4); K17 = [L(c(17, 4 + i), cu) for i in range(3)]
for f in K17: sfx(cu, "stuk", f, -6)
gz, gy = WIN[GW]
sil = [appear(box([-15.36, gy - 0.1, gz + 0.1], [0.02, 0.6, 0.34], "#3a2a2a"), K17[0]), appear(box([-15.36, gy + 0.32, gz + 0.1], [0.02, 0.3, 0.3], "#3a2a2a"), K17[0])]
S("iskierki", cu, "blue", [], cam([-15.2, gy + 0.3, -5.4], [-11.4, gy, -3.6], push=0.06), vfx=KITCHEN("on", block=BLOCK() + sil) + [FLARE([-15.3, gy, gz], blink_keys(K17, peak=0.9, hold=2, fall=6), size=1.2)], still=True)
cu = c(17, 7)
S("rzednie", cu, "blue", [OLA(-12.2, -3.6, "nervous", yaw=65, faces=[(c(17, 11), "worried")], look=[0.02, 0.04])], kid(-12.2, -3.6, side=4.6, dist=3.6, ty=3.1, h=3.4), vfx=KITCHEN("on"))

# ================================================================ 18. ani razu
cu = c(18); sfx(cu, "dudnienie", 0, -12)
S("myslal", cu, "blue", [OLA(-12.2, -3.6, "worried", yaw=65, look=[0.02, 0.06])], kid(-12.2, -3.6, side=4.4, dist=3.4, ty=3.15, h=3.35), vfx=KITCHEN("on"))
cu = c(18, 5); sfx(cu, "riser_fear", L(c(19), cu), -10, lead=1.2)
S("aniRazu", cu, "blue", [OLA(-12.2, -3.6, "nervous", yaw=65, faces=[(c(18, 10), "grittedAngry")], look=[0, 0.05])], kid(-12.2, -3.6, side=4.0, dist=3.0, ty=3.25, h=3.4, push=0.05),
  vfx=KITCHEN("on") + [FLARE([-15.3, gy, gz], [{"f": 0, "v": 0}, {"f": 30, "v": 0.6}], size=1.0)])

# ================================================================ 19. z całej siły: promień z okna dziadka
cu = c(19); fm = L(c(19, 7), cu); sfx(cu, "riser_burst", fm, -2, lead=2.0); sfx(cu, "ladowanie", 0, -8)
S("mysle", cu, "eve", [OLA(-12.2, -3.6, "grittedAngry", yaw=65, clips=[("fists", cu)], faces=[(c(19, 4), "scream")], talk=True)], kid(-12.2, -3.6, side=4.4, dist=3.4, ty=3.15, h=3.35, shake=IMPACT(fm, 0.5)),
  vfx=KITCHEN("on") + [V("embers", centre=[-12.2, 3.4, -3.6], box=[2.8, 2.0999999999999996, 2.8], count=40, rise=1.2, size=0.1, hot="#fff3b4", cool="#ffd36a", gain=1.6), FLARE([-15.3, gy, gz], [{"f": 0, "v": 0.4}, {"f": fm, "v": 2.0}], size=1.6)])
cu = c(19, 7); fb2 = 4; sfx(cu, "promien", fb2, 2); sfx(cu, "bum", fb2 + 2, 2); sfx(cu, "brzdek", fb2 + 6, -2); sfx(cu, "transition", 0, -8)
S("promien", cu, "yard", [OLA(-6.4, -6.0, "hollowShock", yaw=60, lift=0.04, faces=[(c(19, 10), "bigHappy")])],
  cam([4.0, 18.0, OZ_], [-5.0, 2.6, 2.0], push=0.06, shake=IMPACT(fb2, 0.9)),
  vfx=YARDV(gran_on=fb2) + [V("beam", **{"from": [10.6, 10.4, OZ_], "to": [6.0, 90.0, OZ_ - 30]}, r=0.6, pal="gold", on=fb2, grow=8),
                             V("shockwave", pos=[10.0, 0.4, OZ_], size=40, on=fb2 + 4, life=26, pal="gold", dome=False), V("flash", on=fb2 + 1, life=8, k=0.35, color="#ffd890"),
                             V("flare", pos=[10.6, 10.4, OZ_], size=9, color="#ffd98a", lit=[{"f": fb2, "v": 0}, {"f": fb2 + 2, "v": 1.2}, {"f": fb2 + 22, "v": 0.4, "ease": "easeOutCubic"}]),
                             V("embers", centre=[2.0, 8.0, OZ_], box=[24.0, 18.0, 24.0], count=80, rise=2.0, size=0.14, hot="#fff3b4", cool="#ffd36a", gain=1.6)], crowds=TOWN(2))

# ================================================================ 20. dziadek w kapciach
cu = c(20); fsl = L(c(20, 5), cu); sfx(cu, "kroki", 0, -4, dur=2.2); sfx(cu, "plask", fsl, 0)
slipper = dict(shape="box", pos=[5.0, 0.2, -8.6], size=[0.5, 0.25, 1.0], color="#c8506a")
S("kapcie", cu, "yard", [A("dziadek", 9.0, OZ_ + 2.0, None, "bigHappy", prop="pawn", clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [9.0, OZ_ + 2.0]}, {"f": L(c(20, 9), cu), "pos": [3.4, -8.0]}], lift=0.04),
                        OLA(-6.0, -6.4, "happyArcs", ch="olaSzal", yaw=None, clips=[("runLeaning", -1000)], path=[{"f": 0, "pos": [-7.0, -6.6]}, {"f": L(c(20, 9), cu), "pos": [-1.0, -7.4]}], lift=0.04)],
  {"fov": 50, "keys": [{"u": 0, "pos": [7.0, 5.0, -1.0], "target": [8.6, 4.4, -11.6]}, {"u": 1, "pos": [3.0, 5.0, 1.6], "target": [3.4, 4.2, -8.0], "ease": "linear"}]}, vfx=YARDV(gran_on=1, extra=[appear(slipper, fsl)]), crowds=TOWN(3), still=True)
cu = c(20, 6)
S("zPionkiem", cu, "yard", [A("dziadek", 3.4, -8.0, -40, "laugh", prop="pawn", clips=[("holdUp", cu)], lift=0.04, faces=[(c(20, 8), "bigHappy")])], gran(3.4, -8.0, side=-1.8, dist=8.0),
  vfx=YARDV(gran_on=1, extra=[slipper]), crowds=TOWN(4))

# ================================================================ 21. Twój ruch, Ola
cu = c(21); ks = [6, 14, 22]
for f in ks: sfx(cu, "stuk", f, 0)
S("stuka", cu, "yard", [A("dziadek", 2.6, -8.2, -40, "dotSmile", prop="pawn", clips=[("holdUp", cu)], lift=0.04, talk=True), OLA(-0.8, -7.6, "laugh", ch="olaSzal", yaw=40, lift=0.04, life=0.3)],
  cam([0.9, 3.8, -8.0], [1.0, 4.6, 6.0], push=0.06), vfx=YARDV(gran_on=1, extra=[slipper]) + [V("flare", pos=[x * 10.9, 10.4, OZ_], size=4, color="#ffd98a", lit=blink_keys(ks, peak=1.0, rest=0.3, hold=2, fall=5)) for x in (-1, 1)], crowds=TOWN(5), still=True)
cu = c(21, 5)
S("twojRuchOla", cu, "yard", [OLA(-0.8, -7.6, "bigHappy", ch="olaSzal", yaw=20, life=0.3, lift=0.04, faces=[(c(21, 7), "laugh")], look=[0.04, 0])], kid(-0.8, -7.6, side=1.2, dist=7.4, ty=2.95, h=3.4, push=0.06),
  vfx=YARDV(gran_on=1, extra=[slipper]) + [V("embers", centre=[0.6, 6.0, -10.0], box=[12.0, 9.0, 12.0], count=60, rise=-0.6, size=0.1, hot="#fff3b4", cool="#ffd36a", gain=1.6)], crowds=TOWN(6))

# ================================================================ żywe twarze: druga mina w dłuższych ujęciach
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2 or s["id"][3:] in ("pauza", "lajk", "graj"): continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

music = [{"cue": c(1), "mood": "napiecie"}, {"cue": c(5), "mood": "zwawa"}, {"cue": c(14), "mood": "napiecie"}, {"cue": c(19, 7), "mood": "ciepla"}]
story = {"audio": "audio/lampka.wav", "width": 720, "height": 1280, "names": ["Ola", "Kacper", "Kacpra"], "sfx": [], "endHoldFrames": 45, "shots": shots, "music": music}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć -> story.json; średnio {W[-1]['end'] / len(shots):.2f} s")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 40
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
