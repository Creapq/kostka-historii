"""story.json dla „Pokazałem palcem gwiazdkę i spadła” (zgłoszenie #47, Wigilia 2026).
usage: python3 projects/gwiazdka/make_story.py (z folderu studio), potem npx tsx scripts/build-video.ts projects/gwiazdka, napisy.py, dzwiek.py
Miejsca: zimowy jarmark nocą (set winter, ok. 75 %), pole nocą w śniegu (set nightField z białą ziemią, płot z kilku brył).
Efekty: gwiazda, rysy na niebie i sznury lampek (vfx/gwiazda.ts), aura, promień, fala, błysk (vfx/tytan.ts)."""
import json, os, math, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from swiatlo import MARKET, GOLD, DARKM, FIELD, FIELDG, GREY
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(_l.split())
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _S[n - 1] + k                              # indeks słowa k w zdaniu n
shots = []

# ---------------------------------------------------------------- miejsca
TX, TZ = 0.0, -4.0            # Tymek na jarmarku (tyłem do choinki, z = -42)
IX, IZ = 0.0, -6.0            # Igor w polu
FIELD_P = {"ground": {"dark": "#9aaed6", "light": "#f2f7ff", "straw": "#ffffff", "strawCount": 260, "repeat": 30},
           "houses": {"z": -150, "count": 22, "spanX": 320, "wall": "#4a4a72", "roof": "#e8eeff", "window": "#ffd9a0", "windowGain": 2.4, "lit": 0.55, "seed": 5, "height": [9, 16]}}
SCENES = {
    "m": dict(set="winter", look="NIGHT_EMBER", lookOverrides=MARKET), "g": dict(set="winter", look="NIGHT_EMBER", lookOverrides=GOLD),
    "d": dict(set="winter", look="NIGHT_EMBER", lookOverrides=DARKM), "p": dict(set="winter", look="NIGHT_EMBER", lookOverrides=GREY),
    "f": dict(set="nightField", setParams=FIELD_P, look="NIGHT_EMBER", lookOverrides=FIELD), "fg": dict(set="nightField", setParams=FIELD_P, look="NIGHT_EMBER", lookOverrides=FIELDG),
}

# ---------------------------------------------------------------- aktorzy i kamera
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "mouthSmall": "dotSmile"}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    """clips: (nazwa, klatka w ujęciu) albo (nazwa, "w", indeks słowa); faces: (indeks słowa, mina)"""
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": q[0], "word": q[2]} if len(q) == 3 else {"clip": q[0], "at": q[1]}) for q in clips]
    a.update(kw); return a
T = lambda x=TX, z=TZ, face="neutralTalk", **k: A("tymek", x, z, k.pop("yaw", 0), face, **k)
I = lambda x=IX, z=IZ, face="neutralTalk", **k: A("igor", x, z, k.pop("yaw", 0), face, **k)
H = lambda x, z, face="angryTalk", **k: A("hania", x, z, k.pop("yaw", 0), face, **k)
def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.6, tto=None):
    t = list(target); p0 = list(frm); near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": list(tto) if tto else t, "ease": "linear" if not tto else "easeInOutSine"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def tC(x=TX, z=TZ, side=1.2, dist=6.6, ty=3.6, h=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)        # Tymek (0.8) z bliska
def iC(x=IX, z=IZ, side=1.4, dist=7.6, ty=4.8, h=5.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)        # Igor (1.05)
def hC(x, z, side=1.0, dist=5.4, ty=2.8, h=3.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)               # Hania (0.6)
def med(x, z, side=2.0, dist=11.5, h=4.2, ty=3.2, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
SH = lambda f=0, a=0.8, n=12: [{"f0": f, "f1": f + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda a=0.2, n=240: [{"f0": 0, "f1": n, "ampDeg": [a, a], "mode": "random", "decay": 1}]

# ---------------------------------------------------------------- efekty
def V(type, **k): return {"type": type, **k}
def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def cone(pos, r, h, color, **kw): return dict(shape="cone", pos=list(pos), size=[r, h], color=color, **kw)
def props(*items): return V("props", items=[dict(i) for i in items])
def aura(x, z, on=-999, r=1.7, h=5.4, gain=0.5, y=0, **k): return V("aura", pos=[x, y, z], r=r, h=h, pal="gold", on=on, gain=round(gain * 0.55, 3), front=0.08, **k)
def hit(p, f, size, pal="gold", inv=True):
    out = [V("shockwave", pos=list(p), size=size, on=f, life=22, pal=pal, tilt=[1.571, 0, 0]), V("flash", on=f + 1, life=5, k=0.25, color="#fff2c8"),
           V("flare", pos=list(p), size=size * 0.7, color="#ffd98a", lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 0.6}, {"f": f + 12, "v": 0, "ease": "easeOutCubic"}]),
           V("steam", pos=[p[0], 0.6, p[2]], count=12, spread=2.4, rise=2.4, size=2.6, period=30, opacity=0.8, color="#f4f8ff", at=f)]
    if inv: out.append(V("invert", at=[f, f + 1]))
    return out
def star(path, f0=0, size=0.5, **k): return V("gwiazda", path=[{"f": f - f0, "pos": list(p)} for f, p in path], size=size, **k)
def gold_dust(cx, cz, on=0): return V("embers", count=160, box=[6, 6, 6], centre=[cx, 3, cz], color="#ffd24a", size=0.08, speed=0.06)
def snow(cx=0, cz=-6, n=500, wind=0.0, size=0.08): return V("snow", count=n, box=[34, 18, 30], centre=[cx, 9, cz], size=size, speed=0.06, wind=wind)

# sznury lampek nad jarmarkiem: gasną w zdaniach 4, 12 i 13, zapalają się w 18 (klatki filmu, przeliczane na klatki ujęcia)
OUT1, OUT2, OUT3, OUT4 = fr(c(4, 2)), fr(c(12, 3)), fr(c(12, 8)), fr(c(13, 1))
BACK = fr(c(18, 7))
STRINGS = [([-8.8, 7.2, -9.0], [8.8, 7.2, -9.0], OUT1, 0), ([-8.8, 7.6, -17.0], [8.8, 7.6, -17.0], OUT2, 10), ([-8.8, 7.4, -25.0], [8.8, 7.4, -25.0], OUT3, 8),
           ([-2.6, 16.5, -39.4], [2.6, 16.5, -39.4], OUT4, 4)]
def LAMPS(f0): return [V("lampki", **{"from": a, "to": b}, n=5 if a[1] > 10 else 16, sag=0.5 if a[1] > 10 else 1.0, out=o - f0, sweep=24, back=BACK - 14 - f0 + d // 2, backSweep=10) for a, b, o, d in STRINGS]
# rysy na niebie: pierwsza przed 4. s, trzask w zdaniu 2, dłuższe po „łup”, sklejają się w 18
CRACK = [(0, 0), (70, 0), (112, 0.22), (fr(c(2, 3)), 0.3), (fr(c(2, 3)) + 30, 0.6), (fr(c(11)), 0.6), (fr(c(11)) + 12, 0.75), (BACK, 0.75), (BACK + 30, 0)]
def RYSY(f0): return V("rysy", pos=[0, 120, -180], size=300, gain=0.75, k=[{"f": f - f0, "v": v} for f, v in CRACK], color="#8fdcff")
def MARKET_FX(f0, cracks=True): return LAMPS(f0) + ([RYSY(f0)] if cracks else [])
def crowd(area, n, mood="calm", seed=1, facing=0, **kw): return {"palette": ["fire", "water"][seed % 2], "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "mood": mood, **kw}
def BACKCROWD(seed, mood="stunned", n=12, z1=-11, cheer=0.0, walk=0.0): return [crowd([-8, -26, 8, z1], n, mood, seed, cheer=cheer, walk=walk, walkDir=90, bothWays=True), crowd([-8.5, -9, -6.5, 1], 2, mood, seed + 5, facing=90)]
# płot i zaspy w polu (najwyżej ~12 brył)
FENCE = [box([x, 1.3, -10.0], [0.45, 2.6, 0.45], "#8a5a34") for x in (-9, -6, -3, 0, 3, 6, 9)] + [box([0, 1.9, -9.6], [19, 0.35, 0.22], "#a06a40"), box([0, 0.9, -9.6], [19, 0.35, 0.22], "#a06a40")]
DRIFTS = [sph([-8.0, -1.4, -3.0], 2.4, "#f2f7ff"), sph([8.6, -1.6, -5.0], 2.8, "#eef4ff"), cone([-11, 1.5, -12], 1.6, 3.0, "#24603a"), cone([11.5, 1.4, -13], 1.5, 2.8, "#2a6a40")]
RONDO = [cyl([0, 0.04, -4.0], 3.9, 0.04, "#8fa4cc"), cyl([0, 0.05, -4.0], 3.3, 0.08, "#f2f7ff")]
def FIELDFX(*extra, wind=0.4): return [props(*FENCE, *DRIFTS, *[e for e in extra if "shape" in e]), snow(0, -6, 600, wind)] + [e for e in extra if "type" in e]

# ---------------------------------------------------------------- ujęcie
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sfx=(), still=False, vivid=0.3, **over):
    if still: camera["punch"] = [{"f": 0, "z": 1}]
    sc = json.loads(json.dumps(SCENES[scene])); f0 = fr(cue)
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **sc, "vivid": vivid, "shadow": {"focus": [0, 0, -6], "extent": 30}, "actors": actors, "camera": camera}
    fx = list(vfx)
    if sc["set"] == "winter": fx = MARKET_FX(f0, scene != "p") + fx
    if fx: s["vfx"] = fx
    if crowds: s["crowds"] = list(crowds)
    ex = [({"type": q[0], "at": q[1], "gain": q[2]} if isinstance(q[1], int) else {"type": q[0], "word": q[1][1], "gain": q[2]}) for q in sfx]
    if any(k.get("f") == -1 for k in camera.get("keys", [])): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if shots and shots[-1]["set"] != s["set"]: ex.append({"type": "transition", "at": 0, "gain": -5})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"; s.update(over); shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)
WD = lambda i: ("w", i)

# ================================================================ 1. zasada: gwiazda już wbija się w śnieg pod palcem
SG = (-0.9, 0.45, -2.3)                                              # gwiazda w śniegu przed Tymkiem (po jego prawej)
cu = c(1)
S("upadek", cu, "g", [T(face="scream", clips=[("pointDown", -3)], faces=[(c(1, 3), "hollowShock")], look=[0.0, 0.05], emote=False)],
  cam([-0.4, 2.3, -3.0], [1.8, 2.6, 2.6], push=0.05, shake=SH(0, 1.1, 16) + RUMBLE(0.25, 60)),
  [star([(0, (SG[0], 1.6, SG[2])), (2, SG)], size=0.6, light=2.5, halo=3)] + hit(SG, 1, 16) + [V("beam", **{"from": list(SG), "to": [SG[0], 160, -60]}, r=0.22, pal="gold", on=1, grow=6, off=44), V("debris", pos=list(SG), n=26, power=0.35, size=0.22, colors=["#ffffff", "#e8f0ff"], on=1, spread=0.7)],
  BACKCROWD(1, "panic"), [("cios", 0, 2), ("trzask", 1, -2), ("dzyn", 2, -1), ("promien", 3, -3), ("bum", 0, -2)])
cu = c(1, 3)
S("promien", cu, "g", [T(face="hollowShock", clips=[("pointDown", -3)])],
  cam([0, 12, -30], [2.5, 3.6, 10.5], to=[2.0, 3.4, 9.0], tto=[0, 24, -40]),
  [star([(0, SG)], size=0.55, light=2.5), V("beam", **{"from": list(SG), "to": [SG[0], 160, -60]}, r=0.22, pal="gold", on=-30, off=fr(c(1, 8)) - fr(cu)), V("shockwave", pos=[SG[0], 0.1, SG[2]], size=26, on=0, life=26, pal="gold", tilt=[1.571, 0, 0])],
  BACKCROWD(2, "panic"), [("krysztal", 0, -4), ("dudnienie", 0, -3)])
cu = c(1, 9)
S("podNogi", cu, "g", [T(face="hollowShock", clips=[("pointDown", -3)], faces=[(c(1, 12), "scream")], look=[0.0, 0.05])],
  tC(side=-1.0, dist=6.2, ty=3.0, h=3.4, push=0.06), [star([(0, SG)], size=0.55, light=2.5), gold_dust(SG[0], SG[2])], BACKCROWD(3, "panic", z1=-12), [("puls", 0, -6)])
# ================================================================ 2. zapomniałem się, trzask, po niebie
cu = c(2)
S("winny", cu, "g", [T(face="nervous", clips=[("pointDown", -3), ("hideHand", "w", c(2, 1))], faces=[(c(2, 2), "worried")], look=[0.03, 0.0])],
  tC(side=1.4, whip=2), [star([(0, SG)], size=0.55, light=2.5)], BACKCROWD(4, "stunned"), [("whoosh_quick", WD(c(2, 1)), -6)])
cu = c(2, 3)
S("niebo", cu, "d", [T(face="worried", yaw=0, clips=[("hideHand", 0)])],
  cam([0, 14, -40], [0, 5.0, 9.0], to=[0, 6.5, 7.0], tto=[0, 40, -80]),
  [star([(0, SG)], size=0.55, light=2.5), V("embers", count=260, box=[40, 30, 40], centre=[0, 30, -40], color="#8fdcff", size=0.12, speed=-0.05)],
  BACKCROWD(5, "stunned"), [("trzask", 0, 3), ("zgrzyt", 4, -6), ("krysztal", 10, -4)])
# ================================================================ 3. cały jarmark z łokciami w górze
cu = c(3)
S("lokcie", cu, "m", [H(0.6, -7.5, "angryFrown", clips=[("elbowUp", 0)], look=[-0.03, 0.0])],
  cam([0.6, 2.4, -7.5], [1.4, 2.6, -1.6], push=0.06), [], [crowd([-8, -24, 8, -11], 16, "angry", 6, cheer=0.9)], [("pop_b", 2, -8)])
cu = c(3, 7)
S("ryk", cu, "m", [H(0.0, -6.5, "angryTalk", clips=[("elbowUp", 0), ("stomp", 2)], talk=[[0, L(c(3, 10), cu) + 12]])],
  hC(0.0, -6.5, side=-0.8, ty=2.4, h=2.7, whip=-2, shake=SH(4, 0.9, 20)), [], [crowd([-8, -24, 8, -11], 16, "angry", 7, cheer=0.8)], [("okrzyk_hej", 2, 2), ("bum", 4, -2), ("pac", 6, -6)])
cu = c(3, 10)
S("zazenowany", cu, "m", [T(face="nervous", clips=[("hideHand", 0)], faces=[(c(4), "worried")], look=[-0.02, 0.0])],
  tC(side=-1.4, dist=6.0, push=0.05), [V("steam", pos=[0, 7.4, -1.5], count=8, spread=6, rise=-3, size=1.6, period=30, opacity=0.6, color="#ffffff")], BACKCROWD(8, "angry"))
# ================================================================ 4. pstryk: gaśnie rząd lampek
cu = c(4)
S("lampki", cu, "m", [T(0.0, -6.0, "worried", look=[0.0, -0.05], clips=[("hideHand", 0)], faces=[(c(4, 3), "hollowShock")])],
  cam([0, 4.6, -8.0], [0.9, 2.6, 0.6], push=0.05), [], BACKCROWD(9, "worried"), still=True)
cu = c(4, 3); n_ = fr(c(5)) - fr(cu)
S("cien", cu, "d", [T(-3.0, -4.0, "worried", yaw=90, clips=[("runLeaning", 0)], path=[{"f": 0, "pos": [-3.0, -4.0]}, {"f": n_ - 8, "pos": [2.2, -4.0]}, {"f": n_, "pos": [2.4, -4.0]}], faces=[(c(4, 6), "nervous")])],
  cam([-3.0, 3.0, -4.0], [-1.6, 3.8, 6.0], to=[2.6, 3.8, 5.6], tto=[2.4, 3.0, -4.0]), [], BACKCROWD(10, "worried"), [("kroki", 0, -10), ("gasnie", 0, -4)])
# ================================================================ 5. Igor wraca przez pole, prosto na gwiazdkę
cu = c(5); n_ = fr(c(5, 8)) - fr(cu)
S("pole", cu, "fg", [I(IX, -9.0 + 0.6, "bigHappy", clips=[("walk", 0)], path=[{"f": 0, "pos": [IX, -8.4]}, {"f": n_, "pos": [IX, -6.6]}], look=[0.0, -0.05])],
  cam([0, 5.0, -7.0], [2.4, 5.6, 4.2], push=0.08),
  FIELDFX(V("beam", **{"from": [-80, 50, -6], "to": [1.5, 0.3, -3.6]}, r=0.22, pal="gold", on=-30)), [], [("kroki", 0, -8), ("wiatr", 0, -8)])
cu = c(5, 8)
S("promyk", cu, "fg", [I(IX, IZ, "bigHappy", faces=[(c(5, 10), "hollowShock")], look=[0.0, -0.05])], iC(side=-1.2),
  FIELDFX(V("beam", **{"from": [-80, 50, -6], "to": [1.5, 0.3, -3.6]}, r=0.22, pal="gold", on=-30, off=L(c(5, 10), cu))), [], [("gasnie", WD(c(5, 10)), -2)])
# ================================================================ 6. chodzi w kółko przy płocie
cu = c(6); n_ = fr(c(6, 8)) - fr(cu)
CIRC = [{"f": round(n_ * k / 8), "pos": [round(3.2 * math.sin(k * math.pi / 4), 2), round(-4.0 - 3.2 * math.cos(k * math.pi / 4), 2)]} for k in range(9)]
S("kolko", cu, "f", [I(CIRC[0]["pos"][0], CIRC[0]["pos"][1], "worried", yaw=None, clips=[("walk", 0)], path=CIRC)],
  cam([0, 1.5, -5.0], [0.5, 15.0, 9.0], push=0.04), FIELDFX(*RONDO, wind=1.2), [], [("wiatr", 0, -3), ("kroki", 0, -9)], still=True)
cu = c(6, 8)
S("plot", cu, "f", [I(IX, -7.2, "blank", yaw=20, clips=[("scratchHead", 4)], faces=[(c(6, 11), "worried")], look=[0.04, 0.0])], iC(IX, -7.2, side=-1.6, push=0.06),
  FIELDFX(wind=1.4), [], [("wiatr", 0, -5)])
# ================================================================ 7. złapałem gwiazdę i cały świeciłem
SH_ = (0.0, 2.05, -3.05)                                             # gwiazda przy brzuchu Tymka
cu = c(7); ga = L(c(7, 4), cu)
S("lapie", cu, "g", [T(face="dotSmile", clips=[("starHold", 6)], faces=[(c(7, 4), "hollowShock")])],
  cam([0, 3.0, -4.0], [1.8, 3.4, 3.4], push=0.06, shake=SH(ga, 0.9, 16)),
  [star([(0, SG), (10, SH_)], size=0.5, light=2.5), aura(TX, TZ, on=ga, gain=0.55), V("embers", count=200, box=[5, 4, 5], centre=[0, 1.5, -4], color="#ffd24a", size=0.07, speed=0.05)] + hit((0, 0.2, -4), ga, 12, inv=False),
  BACKCROWD(11, "stunned", z1=-13), [("blask", 4, -4), ("aura", ga, 0), ("bum", ga, -4)])
cu = c(7, 6)
S("oczami", cu, "g", [T(face="smug", clips=[("starHold", -6)], faces=[(c(7, 9), "coolSmirk")])], tC(side=1.0, dist=6.4, push=0.07),
  [star([(0, SH_)], size=0.5, light=2.5), aura(TX, TZ, gain=0.5)], BACKCROWD(12, "stunned", z1=-13), [("puls", 0, -8)])
# ================================================================ 8. genialny plan: odrzucić ją, zanim Igor wydepcze rondo
cu = c(8); n_ = fr(c(8, 8)) - fr(cu); sp = L(c(8, 3), cu)
SPIN = [(f, (round(-1.3 - 1.1 * math.sin(f * 2 * math.pi / 9), 2), round(3.6 + 1.6 * math.cos(f * 2 * math.pi / 9), 2), -4.0 + 0.4)) for f in range(sp, n_ + 9, 3)]
S("plan", cu, "g", [T(face="worried", yaw=-15, look=[-0.05, 0.0], clips=[("starHold", -6), ("windUp", sp)], faces=[(c(8, 2), "grittedAngry")])],
  med(TX, TZ, side=1.6, dist=10.0, ty=3.0, h=3.6, push=0.1),
  [star([(0, SH_), (sp, SPIN[0][1])] + SPIN, size=0.5, light=2.5, trail=5, trailLag=1.0), aura(TX, TZ, gain=0.5), V("embers", count=200, box=[6, 6, 6], centre=[-1.3, 3.6, -3.6], color="#ffd24a", size=0.07, speed=0.08)],
  [crowd([-8, -26, 8, -13], 12, "worried", 13, walk=0.6, walkDir=180)], [("swisz", sp, -4), ("swisz", sp + 9, -5), ("swisz", sp + 18, -4), ("riser", sp, -8)])
cu = c(8, 8)
S("rondo", cu, "f", [I(3.2, -4.0, "nervous", yaw=None, clips=[("walk", 0)], path=[{"f": 0, "pos": [3.2, -4.0]}, {"f": 30, "pos": [0.0, -0.8]}, {"f": 60, "pos": [-3.2, -4.0]}])],
  cam([0, 0.5, -4.5], [0, 18.0, 6.0], push=0.05), FIELDFX(*RONDO, wind=1.0), [], [("kroki", 0, -9)], still=True)
# ================================================================ 9. leciała pięknie, pokazałem palcem
cu = c(9); n_ = fr(c(9, 3)) - fr(cu)
UP = [(0, (-1.0, 4.2, -3.6)), (n_, (0.0, 22.0, -36.0))]
S("rzut", cu, "g", [T(face="grittedAngry", clips=[("throwUp", 0)], faces=[(c(9, 1), "bigHappy")], look=[0.0, -0.05])],
  cam([0, 9.0, -14], [1.6, 2.0, 5.6], to=[1.2, 2.2, 4.6], tto=[0, 18, -30]), [star(UP, size=0.55, light=4, trail=6, trailLag=1.2), aura(TX, TZ, gain=0.4)], BACKCROWD(14, "stunned", z1=-12), [("swisz", 6, -2), ("whoosh_air", 6, -4)])
cu = c(9, 3); SKY = (0.0, 26.0, -40.0)
S("palcem", cu, "g", [T(face="bigHappy", clips=[("pointSky", "w", c(9, 5))], faces=[(c(9, 5), "happyArcs")], look=[0.0, 0.05])],
  tC(side=-1.2, dist=6.8, ty=3.8, h=3.3), [aura(TX, TZ, gain=0.4)], BACKCROWD(15, "stunned", z1=-12))
cu = c(9, 7); rd = L(c(9, 8), cu)
S("czerwona", cu, "g", [], cam([0, 24.5, -40], [0, 18.0, -18.0], push=0.12, shake=SH(rd, 0.7, 14)),
  [star([(0, SKY), (rd + 4, (0, 26.6, -40)), (rd + 14, (0, 25.0, -38.5))], size=1.3, light=0, red=[{"f": rd, "v": 0}, {"f": rd + 4, "v": 1}]), V("flash", on=rd, life=6, k=0.4, color="#ff6a4a")],
  [], [("zgrzyt", rd, 0), ("riser_fear", rd + 2, -8)], still=True)
cu = c(9, 9)
S("zrezygnowany", cu, "g", [T(face="hollowShock", clips=[("pointSky", -10)], faces=[], look=[0.03, -0.04])], tC(side=1.3, dist=6.2, ty=3.9, h=3.8, push=0.05),
  [aura(TX, TZ, gain=0.4), V("flare", pos=[0, 10, -16], size=12, color="#ff6a4a", lit=[{"f": 0, "v": 0.2}, {"f": 30, "v": 0.9}])], BACKCROWD(16, "panic", z1=-12))
# ================================================================ 10. PAUZA z prośbą o lajka: świat staje i szarzeje
STOI = lambda: star([(0, (1.3, 6.8, -3.4))], size=0.6, light=0, red=[{"f": 0, "v": 1}], spin=0)
cu = c(10)
S("pauza", cu, "p", [T(face="worried", yaw=0, life=0)], cam([0, 2.6, -4], [0.4, 3.0, 6.5], to=[0.4, 3.0, 6.5], fov=52),
  [STOI(), V("counter", pos=[-1.6, 6.4, -4.0], size=1.8, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 3, "t": "pauza"}])], [crowd([-8, -24, 8, -11], 14, "panic", 17)],
  [("click", 2, 4)], still=True, energy=False)
cu = c(10, 3); h_ = L(c(10, 8), cu)
S("lajk", cu, "p", [T(face="dotSmile", yaw=0, clips=[("holdUp", max(0, h_ - 4))], faces=[(c(10, 7), "happyArcs")], talk=[[0, L(c(10, 9), cu)]])],
  tC(side=0.6, dist=6.4, ty=3.1, h=3.4, push=0.04), [STOI(), V("counter", pos=[-1.4, 5.6, -4.0], size=1.2, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "pauza"}, {"f": h_, "t": "lajk"}])],
  [crowd([-8, -24, 8, -12], 14, "panic", 18)], [("dzyn", h_, 2)], energy=False)
cu = c(10, 9)
S("graj", cu, "p", [T(face="dotSmile", yaw=0, faces=[(c(10, 10), "worried")], look=[0.02, -0.06])], cam([0.4, 2.6, -4], [0.6, 3.0, 6.4], push=0.05, fov=52),
  [STOI(), V("counter", pos=[-1.6, 6.4, -4.0], size=1.8, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "graj"}])], [crowd([-8, -24, 8, -11], 14, "panic", 19)],
  [("click", 0, 4), ("whoosh_air", L(c(10, 10), cu), 2)], still=True, energy=False)
# ================================================================ 11. łup, wróciła jak bumerang
cu = c(11); SL = (-0.8, 0.45, -1.8)
S("lup", cu, "g", [T(face="scream", clips=[("reachBoth", 4)], look=[0.0, 0.05])],
  cam([0, 2.6, -3.0], [2.2, 3.4, 6.0], push=0.08, shake=SH(1, 1.3, 18)),
  [star([(-4, (0.4, 9.0, -2.5)), (0, SL), (5, (-0.5, 1.8, -2.4)), (10, SH_)], size=0.55, light=2.5, red=[{"f": 0, "v": 1}, {"f": 10, "v": 0}]), aura(TX, TZ, gain=0.5)] + hit(SL, 0, 22),
  [crowd([-8, -26, 8, -11], 14, "panic", 20, cheer=0.6)], [("lup", 0, 4), ("bum", 0, 0), ("dzyn", 1, -2), ("trzask", 3, -5), ("gasnie", 6, -6)])
cu = c(11, 1)
S("bumerang", cu, "g", [T(face="worried", clips=[("starHold", -6)], faces=[(c(11, 5), "nervous")])], tC(side=-1.3, dist=6.2, push=0.07),
  [star([(0, SH_)], size=0.5, light=2.5), aura(TX, TZ, gain=0.5)], BACKCROWD(21, "panic", z1=-12))
# ================================================================ 12. trzy rzuty, każdy niższy; Hania liczy na palcach
HX, HZ = -2.6, -1.6
def throw(cu, top, n=24, x=-0.9):
    return star([(0, SH_), (4, (x, 4.2, -3.6)), (4 + n // 2, (x - 0.4, top, -6.5)), (4 + n, (x * 0.5, 0.45, -2.8)), (4 + n + 4, SH_)], size=0.5, light=2.5, trail=5, trailLag=1.2)
cu = c(12)
S("rzut1", cu, "g", [T(face="grittedAngry", clips=[("hideHand", -6), ("throwUp", 0)], faces=[(c(12, 1), "worried")])],
  cam([0, 9.0, -6.0], [2.6, 3.0, 9.0], push=0.06), [throw(cu, 16, 24), aura(TX, TZ, gain=0.45)], BACKCROWD(22, "worried", z1=-12), [("swisz", 4, -3), ("bum", 28, -4), ("gasnie", 28, -6)])
cu = c(12, 2)
S("rzut2", cu, "g", [T(face="grittedAngry", clips=[("throwUp", 0)]), H(HX, HZ, "laugh", yaw=20, clips=[("countFingers", 0)], look=[0.04, 0.0])],
  cam([-1.2, 3.0, -3.0], [-3.2, 3.4, 6.2], push=0.06), [throw(cu, 8, 18), aura(TX, TZ, gain=0.45)], BACKCROWD(23, "worried", z1=-12), [("swisz", 4, -4), ("bum", 22, -4)])
cu = c(12, 5)
S("wata", cu, "g", [T(face="worried", clips=[("throwUp", 0), ("jelly", 18)], faces=[(c(12, 8), "blank")]), H(HX, HZ, "bigHappy", yaw=20, clips=[("countFingers", 0)], faces=[(c(12, 9), "laugh")])],
  cam([-1.2, 3.0, -3.0], [-2.8, 3.3, 5.8], push=0.06), [throw(cu, 5.6, 14), aura(TX, TZ, gain=0.4)], BACKCROWD(24, "worried", z1=-12), [("swisz", 4, -6), ("pac", 18, -4), ("smiech_tlum", 14, -12)])
# ================================================================ 13. zgasła ostatnia lampka, świecę tylko ja
cu = c(13)
S("ostatnia", cu, "d", [], cam([0, 16.5, -40.0], [1.5, 12.5, -24.0], push=0.1), [], [], [("gasnie", L(c(13, 1), cu) + 6, 0)], still=True)
cu = c(13, 3)
S("tylkoJa", cu, "d", [T(face="worried", clips=[("starHold", -6)], faces=[(c(13, 7), "hollowShock")], yaw=None, path=[{"f": 0, "pos": [TX, TZ]}, {"f": 60, "pos": [TX, TZ]}])],
  cam([0, 3.6, -6.0], [6.5, 5.0, 6.0], to=[-6.0, 5.0, 6.0], tto=[0, 3.6, -6.0]), [star([(0, SH_)], size=0.5, light=3.5), aura(TX, TZ, gain=0.6)],
  [crowd([-8, -22, 8, -11], 14, "worried", 25)], [("puls", 0, -6), ("dudnienie", 0, -8)])
# ================================================================ 14. daleko w polu ktoś stanął
FAR = (24.0, 3.0, 130.0)
cu = c(14); n_ = fr(c(14, 7)) - fr(cu)
S("staje", cu, "f", [I(1.0, -6.0, "blank", yaw=None, clips=[("walk", 0)], path=[{"f": 0, "pos": [1.4, -8.2]}, {"f": n_, "pos": [1.0, -6.0]}, {"f": n_ + 4, "pos": [1.0, -6.0]}], faces=[(c(14, 7), "hollowShock")])],
  cam([24, 2.0, 130], [-1.0, 6.6, -19.5], push=0.03), FIELDFX(star([(0, FAR)], size=0.9, light=0, halo=9, lit=[{"f": 0, "v": 0}, {"f": 18, "v": 1.4}]), wind=0.6), [], [("dzyn", 18, -4), ("krok", n_, -6)])
cu = c(14, 7)
S("nadzieja", cu, "fg", [I(1.0, -6.0, "hollowShock", yaw=10, faces=[(c(15), "bigHappy")], look=[0.03, 0.0])], iC(1.0, -6.0, side=-1.6, push=0.06),
  FIELDFX(V("beam", **{"from": list(FAR), "to": [1.0, 0.3, -4.6]}, r=0.18, pal="gold", on=0, grow=12)), [], [("blask", 2, -6)])
# ================================================================ 15. Igor pokazuje palcem: „Jest gwiazdka!”
cu = c(15); pf = L(c(15, 5), cu)
S("rozsadny", cu, "fg", [I(IX, IZ, "smug", yaw=10, clips=[("pointFwd", pf)], faces=[(c(15, 5), "bigHappy")])], iC(side=1.8, dist=8.0, push=0.07), FIELDFX(star([(0, FAR)], size=0.9, light=0, halo=9)))
cu = c(15, 8)
S("jestGwiazdka", cu, "fg", [I(IX, IZ, "laugh", yaw=10, clips=[("pointFwd", -6)], talk=[[0, L(c(15, 10), cu) + 14]])],
  cam([1.2, 4.6, -4.6], [-9.5, 5.0, -1.2], push=0.05),
  FIELDFX(star([(0, FAR)], size=0.9, light=0, halo=9), V("beam", **{"from": [-0.6, 4.4, -4.3], "to": list(FAR)}, r=0.08, pal="gold", on=L(c(15, 9), cu), grow=14),
          V("drain", **{"from": [-0.6, 4.4, -4.3], "to": list(FAR)}, n=60, color="#ffd24a", size=0.18, area=0.6, swirl=1.2, on=L(c(15, 9), cu))),
  [], [("dzyn", WD(c(15, 9)), 0), ("riser", WD(c(15, 9)), -6), ("okrzyk_hej", WD(c(15, 9)), -12)])
# ================================================================ 16. zaraz… tą gwiazdką byłem ja
cu = c(16); n_ = fr(c(17)) - fr(cu)
THREAD = V("beam", **{"from": [70, 4, -60], "to": [0.0, 2.2, -3.4]}, r=0.1, pal="gold", on=-20)
S("nitka", cu, "g", [T(face="hollowShock", yaw=-25, clips=[("starHold", -6)], look=[0.0, 0.05], path=[{"f": 0, "pos": [TX, TZ]}, {"f": n_, "pos": [TX + 0.6, TZ]}])],
  cam([0.2, 2.6, -4.0], [-2.4, 3.6, 4.4], push=0.06), [star([(0, SH_)], size=0.5, light=0), aura(TX, TZ, gain=0.25), THREAD, V("embers", count=160, box=[4, 2, 4], centre=[0, 0.8, -4], color="#ffffff", size=0.07, speed=0.06)],
  BACKCROWD(26, "stunned", z1=-13), [("puls", 0, -2), ("dudnienie", 0, -4)])
cu = c(16, 2)
S("olsnienie", cu, "g", [T(face="blank", yaw=-10, clips=[("starHold", -6)], faces=[(c(16, 5), "bigHappy")], look=[0.0, 0.0])], tC(side=0.8, dist=5.4, ty=3.8, h=3.9, push=0.05),
  [star([(0, SH_)], size=0.5, light=2.5), aura(TX, TZ, gain=0.4), THREAD], BACKCROWD(27, "stunned", z1=-13), [("puls", 0, -2), ("bim", WD(c(16, 5)), -2), ("riser_burst", 0, -6)])
# ================================================================ 17. lot łukiem: NAJWIĘKSZY EFEKT
cu = c(17)
S("wybuch", cu, "g", [T(face="scream", clips=[("armsUp", 2)], look=[0.0, 0.0])],
  cam([0, 3.4, -4.0], [1.6, 3.2, 6.4], push=0.04, shake=SH(0, 1.6, 24) + RUMBLE(0.3, 140)),
  [star([(0, SH_), (6, (0, 2.6, -3.0))], size=0.5, light=3), aura(TX, TZ, on=0, r=2.4, h=8, gain=0.6), V("beam", **{"from": [9, 0, -22], "to": [9, 200, -90]}, r=0.35, pal="gold", on=1, grow=8),
   V("blast", pos=[0, 1.2, -6.5], size=2.6, pal="gold", on=1, life=26, n=8), V("debris", pos=[0, 0.3, -4], n=40, power=0.5, size=0.25, colors=["#ffffff", "#e8f0ff"], on=1, spread=0.9),
   V("speedlines", at=[0.5, 0.45], color="#ffe8a8", k=0.45, on=2)] + hit((0, 0.2, -4), 1, 40),
  [crowd([-8, -26, 8, -12], 14, "panic", 28)], [("riser", 0, -8), ("cios", 1, 6), ("bum", 1, 0), ("promien", 2, -2), ("aura", 2, 0), ("wiatr", 4, -4)])
cu = c(17, 4); n_ = fr(c(17, 9)) - fr(cu)
FLY = lambda f, x: (x, 11.6 + 0.0, -4.0)
S("lot", cu, "g", [T(-4.0, -4.0, "scream", yaw=90, lift=10.0, clips=[("fly", 0)], faces=[(c(17, 6), "laugh")], path=[{"f": 0, "pos": [-4.0, -4.0]}, {"f": n_, "pos": [6.0, -4.0]}], trail=3, trailLag=1.0)],
  cam([-4.0, 13.4, -4.0], [1.6, 14.4, 2.4], to=[11.0, 14.4, 2.4], tto=[6.0, 13.4, -4.0]),
  [star([(0, (-3.4, 11.6, -3.0)), (n_, (6.6, 11.6, -3.0))], size=0.45, light=2.5), V("embers", count=300, box=[30, 14, 20], centre=[0, 12, -4], color="#ffd24a", size=0.09, speed=0.1),
   snow(0, -4, 700, 2.4), V("speedlines", at=[0.5, 0.45], color="#ffe8a8", k=0.35, on=0)],
  [crowd([-8, -26, 8, -10], 16, "stunned", 29)], [("whoosh_air", 0, 0), ("wiatr", 0, -2)])
cu = c(17, 9); n_ = fr(c(18)) - fr(cu)
S("powiat", cu, "g", [], cam([0, 10.0, -30], [0, 2.8, 8.0], push=0.05),
  [star([(0, (-8, 14, -14)), (n_, (14, 34, -46))], size=0.7, light=0, halo=7, trail=8, trailLag=1.8)],
  [crowd([-8, -28, 8, -12], 20, "stunned", 30, facing=180), crowd([-8.5, -9, -6.5, 1], 2, "stunned", 31, facing=90)], [("oklaski", 0, -14)])
# ================================================================ 18. na szczycie puściłem ją, ręce w kieszenie, została
cu = c(18); pk = L(c(18, 4), cu); ze = L(c(18, 7), cu)
TOP = (2.0, 20.0, -6.0)
S("szczyt", cu, "g", [T(TOP[0], TOP[2], "grittedAngry", lift=TOP[1] - 3.0, clips=[("fly", 0), ("pockets", pk)], faces=[(c(18, 4), "nervous"), (c(18, 7), "dotSmile")])],
  cam([TOP[0], TOP[1] + 0.8, TOP[2]], [TOP[0] + 1.4, TOP[1] + 1.0, TOP[2] + 6.6], push=0.05),
  [star([(0, (TOP[0] - 0.9, TOP[1] - 0.3, TOP[2] + 0.9)), (pk - 2, (TOP[0] - 0.9, TOP[1] + 1.4, TOP[2] + 0.4)), (pk + 30, (TOP[0], TOP[1] + 12, TOP[2] - 20))], size=0.55, light=2.5),
   aura(TOP[0], TOP[2], gain=0.5, y=TOP[1] - 3.0), snow(TOP[0], TOP[2], 400, 0.4)],
  [], [("whoosh_quick", pk, -2), ("click", pk + 2, -2), ("riser", 0, -8)])
cu = c(18, 7)
S("zostala", cu, "m", [], cam([0, 22, -44], [0.8, 4.0, 6.0], to=[0.6, 3.6, 4.6], tto=[0, 26, -46]),
  [star([(0, (0, 34, -60))], size=2.2, light=0, halo=6), V("shockwave", pos=[0, 34, -60], size=60, on=0, life=30, pal="gold", tilt=[0, 0, 0]), V("flash", on=0, life=8, k=0.35, color="#fff2c8")],
  [crowd([-8, -28, 8, -8], 22, "cheer", 32, cheer=0.9)], [("bim", 0, 0), ("krysztal", 4, -2), ("click", 8, -4), ("oklaski", 10, -8)])
# ================================================================ 19. a ja spadłem bratu pod nogi
TL = (1.8, -3.0); LAND = L(c(19, 3), c(19)) - 2
cu = c(19)
S("spadlem", cu, "fg", [I(IX, IZ, "hollowShock", yaw=0, clips=[("pointFwd", -6), ("hideHand", "w", c(19, 6))], faces=[(c(19, 3), "blank"), (c(19, 6), "laugh")], look=[0.02, 0.05]),
                       T(TL[0], TL[1], "scream", yaw=10, clips=[("armsUp", 0), ("rest", LAND + 2)], faces=[(c(19, 4), "bigHappy")], path=[{"f": 0, "pos": [TL[0], 80]}, {"f": LAND - 1, "pos": [TL[0], 80]}, {"f": LAND, "pos": list(TL)}])],
  cam([0.3, 3.4, -4.6], [2.6, 4.2, 6.4], push=0.05, shake=SH(LAND, 1.0, 14)),
  FIELDFX(sph([-1.6, -1.2, -2.2], 1.7, "#f6faff"), sph([2.7, -1.3, -2.0], 1.8, "#f2f7ff"), V("steam", pos=[TL[0], 0.8, TL[1]], count=16, spread=2.6, rise=2.6, size=3.2, period=34, opacity=0.95, color="#ffffff", at=LAND - 2),
          V("shockwave", pos=[TL[0], 0.1, TL[1]], size=20, on=LAND, life=26, pal="gold", tilt=[1.571, 0, 0]), V("debris", pos=[TL[0], 0.3, TL[1]], n=30, power=0.35, size=0.22, colors=["#ffffff"], on=LAND, spread=0.8), wind=0.2),
  [], [("whoosh_air", max(0, LAND - 12), -2), ("pac", LAND, 4), ("bum", LAND, -2), ("bim", LAND + 6, -4)])
cu = c(19, 4)
S("podNogiBrata", cu, "fg", [T(TL[0], TL[1], "laugh", yaw=0, faces=[(c(19, 6), "bigHappy")], look=[0.0, -0.05]), I(IX, IZ, "laugh", yaw=0, clips=[("hideHand", -6)], look=[0.0, 0.06])],
  cam([0.6, 4.4, -4.6], [-1.4, 3.4, 4.4], push=0.06),
  FIELDFX(sph([-1.6, -1.2, -2.2], 1.7, "#f6faff"), sph([2.7, -1.3, -2.0], 1.8, "#f2f7ff"), V("lampki", **{"from": [-12, 5.5, -40], "to": [12, 5.5, -40]}, n=18, sag=1.0), wind=0.1), [], [("dzyn", 6, -8)])

# ================================================================ żywe twarze: druga mina w dłuższych ujęciach
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
for s in shots:
    for a in s["actors"]:
        if a.get("yaw") is None: a.pop("yaw", None)

story = {"audio": "audio/gwiazdka.wav", "width": 720, "height": 1280, "names": ["Igor", "Igor,", "Wigilię"], "sfx": ["TRZASK", "PSTRYK", "ŁUP"], "endHoldFrames": 60, "shots": shots,
         "music": [{"cue": 0, "mood": "napiecie"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć -> story.json; średnio {W[-1]['end'] / len(shots):.2f} s, {len(shots) / W[-1]['end'] * 60:.0f} cięć/min")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 60
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
