"""story.json dla „Powiedz „jutro”, a jutro nie przyjdzie” (zgłoszenie #55, Sylwester 2026).
usage: python3 projects/jutro/make_story.py (z folderu studio), potem npx tsx scripts/build-video.ts projects/jutro, python3 projects/jutro/dzwiek.py
Miejsce: rynek z ratuszem w zimowe popołudnie (nowy set `rynek`, params/places.json), cały film w jednym miejscu.
Zasada w obrazie: kto odkłada na jutro, świeci na swój kolor i strzela promieniem w zegar ratusza, a kartka „30 XII” nie może przeskoczyć.
Efekty: aura, promień, fala, błysk (vfx/tytan.ts); kartka kalendarza i sznur lampionów to proste bryły (najwyżej ~12)."""
import json, os, math, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from swiatlo import RYNEK, ZMROK, FINAL, PAUZA
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(_l.split())
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _S[n - 1] + k                              # indeks słowa k w zdaniu n
shots = []

# ---------------------------------------------------------------- miejsce i światło
SETP = {"clear": [[-9.0, -14.6, -1.0, -12.4]]}                     # sznur lampionów Zosi
SCENES = {"r": dict(set="rynek", setParams=SETP, look="SUNNY_TOY", lookOverrides=RYNEK), "z": dict(set="rynek", setParams=SETP, look="SUNNY_TOY", lookOverrides=ZMROK),
          "f": dict(set="rynek", setParams=SETP, look="SUNNY_TOY", lookOverrides=FINAL), "p": dict(set="rynek", setParams=SETP, look="SUNNY_TOY", lookOverrides=PAUZA)}

KX, KZ = -2.4, -1.0            # Kuba (0.72)
BX, BZ = 3.6, -9.0             # piekarz (1.05) przy swojej tacy
ZX, ZZ = 0.4, -1.8             # Zosia (0.86), gdy przychodzi do Kuby
HX, HZ = -3.0, -12.2           # Zosia pod pustym haczykiem
CLK = (0.0, 17.9, -35.6)       # kartka kalendarza pod tarczą zegara ratusza
CAP = lambda x, z: (x, 4.75, z)  # czubek czapki Kuby

# ---------------------------------------------------------------- aktorzy i kamera
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "mouthSmall": "dotSmile"}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    """clips: (nazwa, klatka w ujęciu) albo (nazwa, "w", indeks słowa); faces: (indeks słowa, mina)"""
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": q[0], "word": q[2]} if len(q) == 3 else {"clip": q[0], "at": q[1]}) for q in clips]
    a.update(kw); return a
K = lambda x=KX, z=KZ, face="neutralTalk", **k: A("kuba", x, z, k.pop("yaw", 0), face, **k)
B = lambda x=BX, z=BZ, face="neutralTalk", **k: A("piekarz", x, z, k.pop("yaw", -15), face, **k)
Z = lambda x=ZX, z=ZZ, face="dotSmile", **k: A("zosia", x, z, k.pop("yaw", 0), face, **k)
def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.6, tto=None):
    t = list(target); p0 = list(frm); near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": list(tto) if tto else t, "ease": "linear" if not tto else "easeInOutSine"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def kC(x=KX, z=KZ, side=1.0, dist=6.0, ty=2.5, h=2.95, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)      # Kuba (0.72) z bliska
def zC(x=ZX, z=ZZ, side=-1.0, dist=6.6, ty=3.3, h=3.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)      # Zosia (0.86)
def bC(x=BX, z=BZ, side=-1.2, dist=9.2, ty=4.4, h=5.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)      # piekarz (1.05)
def med(x, z, side=2.0, dist=11.5, h=4.2, ty=3.2, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def clockC(dist=24.0, side=3.0, h=-8.0, **kw): return cam([CLK[0], CLK[1] + 0.6, CLK[2]], [CLK[0] + side, CLK[1] + h, CLK[2] + dist], fov=44, **kw)   # tarcza i kartka z bliska
SH = lambda f=0, a=0.8, n=12: [{"f0": f, "f1": f + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda a=0.2, n=240: [{"f0": 0, "f1": n, "ampDeg": [a, a], "mode": "random", "decay": 1}]

# ---------------------------------------------------------------- efekty
def V(type, **k): return {"type": type, **k}
def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def props(*items): return V("props", items=[dict(i) for i in items])
def aura(x, z, on=-999, r=1.9, h=6.2, gain=0.5, y=0, pal="gold", **k): return V("aura", pos=[x, y, z], r=r, h=h, pal=pal, on=on, gain=round(gain * 0.55, 3), front=0.08, **k)
def hit(p, f, size, pal="blue", inv=False, flash="#d8ecff"):
    out = [V("shockwave", pos=list(p), size=size, on=f, life=22, pal=pal, tilt=[0, 0, 0]), V("flash", on=f + 1, life=5, k=0.12, color=flash),
           V("flare", pos=list(p), size=size * 0.6, color="#a8d8ff" if pal == "blue" else "#ffc070", lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 0.6}, {"f": f + 12, "v": 0, "ease": "easeOutCubic"}])]
    if inv: out.append(V("invert", at=[f, f + 1]))
    return out
def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def kbeam(x=KX, z=KZ, hidden=True, on=-30, r=0.4, off=None, grow=5):
    """niebieski promień Kuby do zegara; przed odkryciem zaczyna się wysoko nad placem (źródła nie widać)"""
    a = CAP(x, z); src = lerp(a, CLK, 0.5) if hidden else a
    b = V("beam", **{"from": list(src), "to": [CLK[0] - 3.4, CLK[1] - 0.6, CLK[2] + 0.8]}, r=r, pal="blue", on=on, grow=grow, gain=1.35)
    if off is not None: b["off"] = off
    return b
def bbeam(on=-30, off=None, grow=6, r=0.24):
    b = V("beam", **{"from": [BX + 0.2, 6.6, BZ], "to": [CLK[0] + 3.4, CLK[1] - 0.6, CLK[2] + 0.8]}, r=r, pal="gold", on=on, grow=grow, gain=1.1)
    if off is not None: b["off"] = off
    return b
def baura(on=-999, off=None, gain=0.45, r=2.2, h=7.0):
    a = aura(BX, BZ, on=on, r=r, h=h, gain=gain)
    if off is not None: a["off"] = off
    return a
def snow_up(cx=0, cz=-6, n=220): return V("embers", count=n, box=[22, 14, 22], centre=[cx, 6, cz], color="#ffffff", size=0.09, speed=0.08)
def snow(cx=0, cz=-6, n=420, wind=0.0, size=0.08): return V("snow", count=n, box=[34, 18, 30], centre=[cx, 9, cz], size=size, speed=0.06, wind=wind)

# kartka kalendarza: „30 XII” z przodu (obraca się do góry na zawiasie), „31 XII” tuż za nią
CARD_PIV = [CLK[0], CLK[1] + 1.35, CLK[2] + 0.45]
def CARD(flip=None, wob=None, gone=False):
    """flip = (f0, f1): kartka 30 odskakuje do góry i odsłania 31; wob = amplituda drgania (stopnie); gone = od początku widać 31"""
    back = dict(shape="plate", pos=[CLK[0], CLK[1], CLK[2] - 0.02], size=[6.0, 2.7, 0.18], color="#c8202c", text="31 XII", textSize=158, bg="#a8141f", ink="#ffe9a0")
    front = dict(shape="plate", pos=[CLK[0], CLK[1], CLK[2] + 0.45], size=[6.0, 2.7, 0.18], color="#1a2050", text="30 XII", textSize=158, bg="#141a44", ink="#ffe27a", pivot=list(CARD_PIV))
    if gone: front = None
    elif flip: front.update(rotX=0, rotX1=-100, f0=flip[0], f1=flip[1])
    elif wob: front.update(wobble={"axis": "x", "amp": min(wob, 6), "period": 7})
    if gone and wob: back.update(pivot=list(CARD_PIV), wobble={"axis": "x", "amp": wob, "period": 6})
    return props(back, *([front] if front else []), box([CLK[0], CLK[1] + 1.45, CLK[2] + 0.05], [6.3, 0.24, 0.3], "#20242c"))
# taca z pączkami przy piekarzu (9 brył)
TRAY = [cyl([BX + 2.6, 1.1, BZ + 0.2], 0.22, 2.2, "#8a5a34"), cyl([BX + 2.6, 2.25, BZ + 0.2], 1.15, 0.14, "#d8dce4")]
for _k, (_dx, _dz) in enumerate([(-0.45, -0.3), (0.45, -0.3), (0.0, 0.4)]):
    TRAY += [cyl([BX + 2.6 + _dx, 2.47, BZ + 0.2 + _dz], 0.34, 0.3, "#d8924a"), cyl([BX + 2.6 + _dx, 2.64, BZ + 0.2 + _dz], 0.3, 0.06, ["#ff8ac0", "#fff2f6", "#ff8ac0"][_k])]
# sznur z lampionami Zosi i pusty haczyk (11 brył + lampion Kuby w finale)
ROPE_Y, ROPE_Z = 5.9, -13.5
HOOK = (-2.4, ROPE_Y - 0.45, ROPE_Z)
LANT = [(-7.2, "#e8303c"), (-6.0, "#ffc928"), (-4.8, "#3fcf7a"), (-3.6, "#2fa8ff")]
def ROPE(lit=1.0, hung=False):
    it = [cyl([-8.4, ROPE_Y / 2, ROPE_Z], 0.14, ROPE_Y, "#8a5a34"), cyl([-1.4, ROPE_Y / 2, ROPE_Z], 0.14, ROPE_Y, "#8a5a34"), box([-4.9, ROPE_Y - 0.1, ROPE_Z], [7.0, 0.08, 0.08], "#3a3a44"),
          cyl([HOOK[0], HOOK[1] + 0.2, ROPE_Z], 0.05, 0.5, "#3a3a44"), box([HOOK[0] + 0.1, HOOK[1] - 0.06, ROPE_Z], [0.26, 0.07, 0.07], "#3a3a44")]
    for x, col in LANT: it += [cyl([x, ROPE_Y - 0.4, ROPE_Z], 0.03, 0.5, "#3a3a44"), sph([x, ROPE_Y - 1.0, ROPE_Z], 0.5, col, glow=round(0.6 * lit, 2))]
    if hung: it += [cyl([HOOK[0], HOOK[1] - 0.55, ROPE_Z], 0.62, 0.22, "#ffc23a", glow=0.9, mrotX=90)]
    return props(*it)
def LANT_ON(f0, step=8, hook_off=None):
    """lampiony zapalają się po kolei; światło dochodzi do pustego haczyka i tam gaśnie"""
    out = [V("flare", pos=[x, ROPE_Y - 1.0, ROPE_Z + 0.3], size=2.0, color=col, lit=[{"f": f0 + i * step - 1, "v": 0}, {"f": f0 + i * step + 2, "v": 0.55}]) for i, (x, col) in enumerate(LANT)]
    if hook_off is not None: out.append(V("flare", pos=[HOOK[0], HOOK[1] - 0.4, ROPE_Z + 0.3], size=1.4, color="#fff0b0", lit=[{"f": hook_off - 3, "v": 0}, {"f": hook_off, "v": 0.5}, {"f": hook_off + 8, "v": 0, "ease": "easeOutCubic"}]))
    return out
def LANT_GLOW(k=0.45): return [V("flare", pos=[x, ROPE_Y - 1.0, ROPE_Z + 0.3], size=1.8, color=col, lit=[{"f": 0, "v": k}]) for x, col in LANT]

def crowd(area, n, mood="calm", seed=1, facing=0, **kw): return {"palette": ["fire", "water"][seed % 2], "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "mood": mood, **kw}
def BACK(seed, mood="calm", n=12, z1=-17, walk=0.5, cheer=0.0, facing=0): return [crowd([-8, -34, 8, z1], n, mood, seed, walk=walk, walkDir=90, bothWays=True, cheer=cheer, facing=facing)]

# ---------------------------------------------------------------- ujęcie
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sfx=(), still=False, vivid=0.6, card=None, **over):
    if still: camera["punch"] = [{"f": 0, "z": 1}]
    sc = json.loads(json.dumps(SCENES[scene])); f0 = fr(cue)
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **sc, "vivid": vivid, "shadow": {"focus": [0, 0, -6], "extent": 30}, "actors": actors, "camera": camera}
    fx = [card if card is not None else CARD(wob=0.6), ROPE(hung=scene == "f" and f0 >= fr(c(19, 4)))] + list(vfx)
    s["vfx"] = fx
    if crowds: s["crowds"] = list(crowds)
    ex = [({"type": q[0], "at": q[1], "gain": q[2]} if isinstance(q[1], int) else {"type": q[0], "word": q[1][1], "gain": q[2]}) for q in sfx]
    if any(k.get("f") == -1 for k in camera.get("keys", [])): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"; s.update(over); shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)
WD = lambda i: ("w", i)
DONUT = dict(prop="donut", propColor="#ff8ac0")

# ================================================================ 1. zasada: promień już wali w zegar, kartka nie może przeskoczyć
cu = c(1)
S("zasada", cu, "r", [K(face="scream", clips=[("handUpInL", 0)], faces=[(c(1, 6), "hollowShock")], look=[0.02, 0.08], emote=False)],
  cam([KX + 0.2, 6.0, -9.0], [KX + 0.9, 2.0, 4.6], push=0.04, fov=58, shake=SH(0, 1.0, 16) + RUMBLE(0.18, 70)),
  [kbeam(on=-30, r=0.55)] + hit(CLK, 4, 14) + [snow_up(-1, -4, 260)],
  BACK(1, "panic", walk=0.3), [("bum", 0, 0), ("promien", 0, -2), ("cios", 1, -2), ("swisz", 3, -6), ("pac", 8, -8), ("pac", 14, -8)], card=CARD(wob=7))
cu = c(1, 6)
S("zegar", cu, "r", [], clockC(dist=21.0, side=13.0, h=-8.0, push=0.1, shake=SH(L(c(1, 9), cu), 0.7, 12)),
  [kbeam(on=-30, r=0.32)] + hit(CLK, L(c(1, 9), cu), 12) + [snow_up(0, -30, 300)], BACK(2, "panic"),
  [("zgrzyt", 2, -4), ("promien", L(c(1, 9), cu), -2), ("bum", L(c(1, 9), cu), -4), ("clock_tick", 0, -8)], card=CARD(wob=9), still=True)
cu = c(1, 10)
S("rozpacz", cu, "r", [K(face="worried", clips=[("handUpInL", -4)], faces=[(c(1, 12), "scream")], look=[0.03, 0.08])],
  kC(side=-1.0, dist=5.6, push=0.07), [kbeam(on=-30), snow_up(-2, -4, 200)], BACK(3, "worried"), [("dudnienie", 0, -6)])
# ================================================================ 2. piekarz: „Od jutra dieta!”, psss, mandarynka
cu = c(2)
S("piekarz", cu, "r", [B(face="smug", clips=[("fingerUp", "w", c(2, 3))], faces=[(c(2, 3), "bigHappy")], talk=[[L(c(2, 3), cu), L(c(2, 6), cu)]], **DONUT)],
  bC(side=-1.4, dist=8.4, whip=-2), [props(*TRAY), kbeam(on=-30)], BACK(4, "calm", z1=-16), [("pop_b", L(c(2, 3), cu), -6)])
cu = c(2, 6); ps = L(c(2, 7), cu)
S("psss", cu, "z", [B(face="bigHappy", clips=[("fingerUp", -4)], faces=[(c(2, 8), "hollowShock"), (c(2, 10), "smug")], **DONUT)],
  bC(side=1.2, dist=8.8, ty=4.4, push=0.06, shake=SH(ps, 0.9, 14)),
  [props(*TRAY), baura(on=ps, gain=0.38), bbeam(on=ps + 2), V("steam", pos=[BX, 0.5, BZ], count=14, spread=2.6, rise=2.2, size=2.4, period=30, opacity=0.8, color="#ffffff", at=ps), kbeam(on=-30)]
  + hit((BX, 3.2, BZ), ps, 9, pal="gold", flash="#ffd8a0"), BACK(5, "stunned", z1=-16), [("psss", ps, 2), ("aura", ps, -2), ("bum", ps + 2, -4), ("pop_c", L(c(2, 10), cu), -6)])
# ================================================================ 3. cały plac w 30 grudnia, czterdziesty pączek
cu = c(3)
S("plac", cu, "z", [B(face="smug", clips=[("munch", 0)], **DONUT)],
  cam([0, 9, -22], [-5.0, 7.5, 9.0], to=[4.0, 8.5, 8.0], tto=[0, 12, -28]),
  [props(*TRAY), baura(gain=0.45), bbeam(), kbeam()] + hit(CLK, 20, 10, pal="gold") + hit(CLK, 44, 10), BACK(6, "calm", n=16, walk=0.6),
  [("promien", 20, -6), ("promien", 44, -6), ("kroki", 0, -10)])
cu = c(3, 6); n_ = fr(c(4)) - fr(cu)
FL = list(range(6, n_, 16))
S("mlask", cu, "z", [B(face="laugh", clips=[("munch", 0)], faces=[(c(3, 10), "bigHappy")], **DONUT)],
  bC(side=-0.8, dist=7.2, ty=4.9, h=5.0, push=0.05),
  [props(*TRAY), baura(gain=0.5), bbeam()] + [V("flash", on=f, life=4, k=0.25, color="#ffe2b0") for f in FL] + [V("flare", pos=[BX + 2.6, 2.7, BZ + 0.6], size=1.6, color="#ffd8a0", lit=[{"f": f, "v": 0.6}, {"f": f + 6, "v": 0}]) for f in FL],
  BACK(7, "calm", z1=-17, walk=0.7), [(("plask" if i % 2 else "pac"), f - 2, -6) for i, f in enumerate(FL)] + [("brzdek", f + 3, -8) for f in FL])
cu = c(3, 10)
S("smiech", cu, "z", [K(face="laugh", clips=[("pointFwd", 2)], yaw=25, look=[0.06, 0.0])],
  kC(side=-1.3, dist=5.8, push=0.06), [kbeam()], BACK(8, "calm"), [("smiech_tlum", 4, -14)])
# ================================================================ 4. Zosia co rano prosi o lampion
cu = c(4)
S("bawi", cu, "r", [K(face="laugh", faces=[(c(4, 3), "dotSmile")])], kC(side=1.2, dist=5.8, push=0.06), [kbeam()], BACK(9, "calm"))
cu = c(4, 3); zw = L(c(4, 4), cu)
S("cien", cu, "r", [K(face="dotSmile", yaw=20, faces=[(c(4, 8), "worried")], look=[0.08, 0.0]),
                    Z(ZX + 3.0, ZZ, "dotSmile", yaw=-30, clips=[("walk", 0), ("showHand", zw + 14)], path=[{"f": 0, "pos": [ZX + 3.0, ZZ - 2.0]}, {"f": zw + 12, "pos": [ZX + 0.6, ZZ]}])],
  med(-0.6, -1.4, side=0.6, dist=11.5, h=3.4, ty=2.6, push=0.08), [kbeam()], BACK(10, "calm"), [("krok", 6, -8), ("krok", 16, -8), ("krok", 26, -8)])
cu = c(4, 9)
S("prosi", cu, "r", [Z(ZX + 0.6, ZZ, "dotSmile", yaw=-20, clips=[("showHand", -10)], faces=[(c(4, 12), "happyArcs")], talk=[[0, 20]])],
  zC(ZX + 0.6, ZZ, side=-1.2, push=0.06), [kbeam(), V("embers", count=80, box=[3, 4, 3], centre=[ZX + 0.6, 4.6, ZZ], color="#ffe8a0", size=0.06, speed=0.04)], BACK(11, "calm"))
# ================================================================ 5. lampiony na Sylwestra, pusty haczyk
cu = c(5); n_ = fr(c(5, 6)) - fr(cu)
S("lampiony", cu, "r", [Z(-5.2, ROPE_Z + 2.4, "bigHappy", yaw=-10, clips=[("handUpQuick", 4)], path=[{"f": 0, "pos": [-6.4, ROPE_Z + 2.4]}, {"f": n_, "pos": [-4.2, ROPE_Z + 2.4]}])],
  cam([-5.0, 4.4, ROPE_Z + 1], [-2.0, 3.6, ROPE_Z + 10.5], push=0.08), [ROPE(lit=0.2)] + LANT_ON(8, 9), BACK(12, "calm", z1=-18), [("dzyn", 8, -4), ("dzyn", 17, -4), ("dzyn", 26, -4), ("dzyn", 35, -4)])
cu = c(5, 6); tk = L(c(5, 10), cu)
S("haczyk", cu, "r", [Z(HX, HZ, "dotSmile", yaw=-15, clips=[("pointUp", tk - 4)], faces=[(c(5, 10), "worried")], look=[0.0, 0.1])],
  cam([HX + 0.4, 2.4, HZ], [HX + 2.2, 2.6, HZ + 8.6], push=0.06), [ROPE(lit=0.8)] + LANT_GLOW() + LANT_ON(-20, 0, hook_off=tk),
  BACK(13, "calm", z1=-18), [("dzyn", 4, -6), ("stuk", tk, 0)], card=CARD(wob=0.6))
# ================================================================ 6. płaski lampion za plecami, „oddam jutro”
cu = c(6)
S("zaPlecami", cu, "r", [K(KX, KZ, "nervous", yaw=180, clips=[("hideHand", 0)], prop="lantern", propColor="#ffc23a"), Z(KX + 0.4, KZ - 3.0, "dotSmile", yaw=0, look=[0.0, 0.0])],
  cam([KX + 0.3, 1.8, KZ - 2.0], [KX + 2.0, 2.6, KZ + 6.4], push=0.05), [kbeam(KX, KZ)], BACK(14, "calm"), [("plask", 6, -6)], still=True)
cu = c(6, 5); ju = L(c(6, 12), cu)
S("szept", cu, "r", [K(face="dotSmile", yaw=10, clips=[("hideHand", -6)], faces=[(c(6, 9), "nervous"), (c(6, 12), "dotSmile")], prop="lantern", propColor="#ffc23a")],
  kC(side=0.9, dist=5.4, ty=2.9, push=0.05),
  [kbeam(), V("flare", pos=[KX + 0.5, 0.15, KZ - 1.2], size=3.0, color="#6ab8ff", lit=[{"f": ju - 2, "v": 0}, {"f": ju + 1, "v": 0.7}, {"f": ju + 16, "v": 0, "ease": "easeOutCubic"}])],
  BACK(15, "calm"), [("dudnienie", ju, -6), ("bzyk", ju, -8)])
# ================================================================ 7. „szeptem się chyba nie liczy”, kartka za nim drży
cu = c(7)
S("doWidza", cu, "z", [K(face="smug", clips=[("shrugOut", 4)], faces=[(c(7, 5), "nervous")], look=[0.0, 0.0])],
  cam([KX, 3.0, KZ], [KX + 0.6, 1.4, KZ + 6.6], push=0.05, fov=56),
  [kbeam(), V("flare", pos=list(CLK), size=6, color="#6ab8ff", lit=[{"f": 10, "v": 0}, {"f": 13, "v": 0.7}, {"f": 24, "v": 0}])],
  BACK(16, "calm"), [("clock_tick", 0, -4)], card=CARD(wob=5), still=True)
# ================================================================ 8. winny: pomarańczowy, z lukrem na wąsach
cu = c(8)
S("detektyw", cu, "z", [K(face="angryFrown", yaw=143, clips=[("pointFwd", 4)], look=[0.0, 0.02])], cam([KX, 2.5, KZ], [KX + 3.6, 2.9, KZ - 4.6], whip=-2, push=0.05), [kbeam()], BACK(17, "calm"), [("riser", 0, -8)])
cu = c(8, 3); n_ = fr(c(9)) - fr(cu)
S("winny", cu, "z", [B(face="hollowShock", faces=[(c(8, 7), "blank")], **DONUT)],
  cam([BX, 5.0, BZ], [KX + 0.6, 3.6, KZ + 1.0], to=[BX - 2.2, 4.8, BZ + 6.8]), [props(*TRAY), baura(on=10, gain=0.6, r=2.6, h=8.0), bbeam(), kbeam()] + hit((BX, 3.0, BZ), 10, 10, pal="gold", flash="#ffd8a0"),
  BACK(18, "stunned", z1=-16), [("whoosh_air", 0, 0), ("aura", 10, 0), ("bum", 10, -4), ("psss", 12, -6)])
# ================================================================ 9. bąkał o czapce; kazałem mu zacząć dziś
cu = c(9)
S("bakal", cu, "z", [B(face="worried", clips=[("pointFwd", 4)], talk=[[0, 30]], **DONUT)], bC(side=-1.6, dist=7.4, push=0.06),
  [props(*TRAY), baura(gain=0.45), bbeam(), kbeam(), V("flare", pos=[BX - 0.5, 5.3, BZ + 0.8], size=0.9, color="#6ab8ff", lit=[{"f": 0, "v": 0.5}, {"f": 12, "v": 0.2}, {"f": 24, "v": 0.5}])],
  BACK(19, "calm", z1=-16), [("brzuch", 2, -6)])
cu = c(9, 5); tu = L(c(9, 13), cu)
S("dzisiaj", cu, "z", [K(face="smug", yaw=30, clips=[("fingerUp", L(c(9, 6), cu)), ("stomp", tu - 3)], faces=[(c(9, 6), "angryTalk"), (c(9, 13), "scream")])],
  kC(side=-1.2, dist=5.8, push=0.06, shake=SH(tu, 1.0, 12)),
  [kbeam(), V("shockwave", pos=[KX, 0.1, KZ], size=10, on=tu, life=18, pal="blue", tilt=[1.571, 0, 0]), V("debris", pos=[KX, 0.3, KZ], n=20, power=0.3, size=0.2, colors=["#ffffff"], on=tu, spread=0.7)],
  BACK(20, "stunned"), [("stuk", tu, 2), ("bum", tu, -6)])
# ================================================================ 10. odłożył, popłakał się i zgasł; kartka drgnęła
cu = c(10); zg = L(c(10, 5), cu)
S("zgasl", cu, "z", [B(face="worried", clips=[("wave", 6)], faces=[(c(10, 3), "nervous"), (c(10, 5), "blank")])],
  bC(side=1.0, dist=7.2, push=0.06), [props(*TRAY), baura(gain=0.5, off=zg), bbeam(off=zg), kbeam(), V("steam", pos=[BX, 6.6, BZ], count=10, spread=1.6, rise=2.4, size=1.6, period=24, opacity=0.6, color="#ffd8a0", at=zg)],
  BACK(21, "calm", z1=-16), [("pisk", L(c(10, 3), cu), -8), ("gasnie", zg, 0)])
cu = c(10, 6); dr = L(c(10, 10), cu)
S("drgnela", cu, "r", [], clockC(dist=32.0, side=-3.0, h=-12.0, push=0.08), [kbeam(r=0.18)], [], [("clock_tick", 0, -4), ("click", dr, 0)],
  card=CARD(wob=6), still=True)
# ================================================================ 11. ukłony, a tu łup
cu = c(11)
S("uklon", cu, "f", [K(face="bigHappy", clips=[("bow", 0)], faces=[(c(11, 3), "happyArcs")])], kC(side=1.4, dist=6.4, ty=2.4, h=1.7, push=0.05),
  [kbeam(r=0.12)], [crowd([-8, -16, 8, -9], 14, "cheer", 22, cheer=0.8, facing=0)], [("oklaski", 0, -6)], card=CARD(wob=1.5))
cu = c(11, 7)
S("lup", cu, "r", [], clockC(dist=24.0, side=15.0, h=-10.0, push=0.05, shake=SH(0, 1.4, 18) + RUMBLE(0.2, 40)),
  [kbeam(r=0.5, on=-3, grow=3), V("debris", pos=list(CLK), n=30, power=0.5, size=0.25, colors=["#ffffff", "#d8ecff"], on=2, spread=0.9), snow_up(0, -30, 320)] + hit(CLK, 0, 20, inv=True),
  BACK(23, "panic", walk=0.2), [("lup", 0, 4), ("promien", 0, 0), ("trzask", 2, -4), ("bum", 0, -2)], card=CARD(wob=14))
cu = c(11, 10)
S("szok", cu, "r", [K(face="hollowShock", clips=[("flail", 0)], look=[0.0, 0.1])], kC(side=-1.0, dist=5.6, push=0.05, shake=SH(0, 0.8, 10)),
  [kbeam(r=0.5)], BACK(24, "panic"), [("riser", 0, -10)])
# ================================================================ 12. PAUZA z prośbą o lajka
cu = c(12)
S("pauza", cu, "p", [K(face="worried", yaw=0, life=0)], cam([KX, 3.4, KZ], [KX + 0.4, 3.4, KZ + 7.4], to=[KX + 0.4, 3.4, KZ + 7.4], fov=52),
  [kbeam(r=0.5), V("counter", pos=[KX, 5.35, KZ], size=1.5, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 3, "t": "pauza"}])], [crowd([-8, -26, 8, -14], 14, "panic", 25)],
  [("click", 2, 4)], still=True, energy=False)
cu = c(12, 2); h_ = L(c(12, 7), cu)
S("lajk", cu, "p", [K(face="dotSmile", yaw=0, clips=[("holdUp", max(0, h_ - 4))], faces=[(c(12, 6), "happyArcs")], talk=[[0, L(c(12, 8), cu)]])],
  kC(side=0.6, dist=7.2, ty=3.3, h=3.3, push=0.04), [kbeam(r=0.5), V("counter", pos=[KX, 4.95, KZ], size=1.3, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "pauza"}, {"f": h_, "t": "lajk"}])],
  [crowd([-8, -26, 8, -14], 14, "panic", 26)], [("dzyn", h_, 2)], energy=False)
cu = c(12, 8)
S("graj", cu, "p", [K(face="dotSmile", yaw=0, faces=[(c(12, 9), "bigHappy")])], cam([KX, 3.4, KZ], [KX + 0.6, 3.4, KZ + 7.2], push=0.05, fov=52),
  [kbeam(r=0.5), V("counter", pos=[KX, 5.35, KZ], size=1.5, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "graj"}])], [crowd([-8, -26, 8, -14], 14, "panic", 27)],
  [("click", 0, 4), ("whoosh_air", L(c(12, 9), cu), 2)], still=True, energy=False)
# ================================================================ 13. piekarz zgasł, to kto świeci na niebiesko?
cu = c(13)
S("pusteRece", cu, "z", [B(face="worried", clips=[("shrugOut", 3)], faces=[(c(13, 2), "nervous")])], bC(side=-1.0, dist=8.0, push=0.07, whip=2),
  [props(*TRAY), kbeam(r=0.4)], BACK(28, "worried", z1=-16), [("puls", 0, -4)])
cu = c(13, 3); n_ = fr(c(14)) - fr(cu)
S("ktoSwieci", cu, "z", [K(face="angryFrown", yaw=-20, clips=[("pointSky", 6)], faces=[(c(13, 7), "worried")], look=[-0.04, 0.1])],
  kC(side=1.4, dist=6.6, ty=3.2, h=3.0, push=0.06),
  [kbeam(r=0.4), V("drain", **{"from": [KX + 6, 0.2, KZ - 14], "to": [KX + 0.3, 0.2, KZ + 0.3]}, n=60, color="#6ab8ff", size=0.16, area=0.8, swirl=0.6, on=0),
   V("flare", pos=[KX + 0.6, 0.2, KZ + 0.4], size=2.4, color="#6ab8ff", lit=[{"f": 0, "v": 0}, {"f": n_, "v": 0.7}])],
  BACK(29, "worried"), [("dudnienie", 0, -4), ("riser_fear", 0, -10)])
# ================================================================ 14. zadarłem głowę: promień z mojej czapki
cu = c(14)
S("glowa", cu, "z", [K(face="worried", look=[0.0, 0.25], faces=[(c(14, 3), "hollowShock")])], cam([KX, 3.3, KZ], [KX + 0.8, 1.2, KZ + 4.8], push=0.05, fov=55),
  [kbeam(r=0.4)], BACK(30, "worried"), [("puls", 0, -4)])
cu = c(14, 5)
S("czapka", cu, "z", [K(face="hollowShock", look=[0.0, 0.25], faces=[(c(14, 8), "scream")]), B(BX - 1.5, BZ + 1.0, "bigHappy", yaw=-30, clips=[("pointFwd", 0)])],
  cam([KX + 0.2, 5.0, KZ - 4.0], [KX + 2.5, 2.4, KZ + 5.5], push=0.06, fov=55),
  [kbeam(hidden=False, r=0.42), aura(KX, KZ, gain=0.4, r=1.2, h=1.6, y=4.1, pal="blue"), V("embers", count=120, box=[2, 3, 2], centre=[KX, 5.6, KZ], color="#9fd4ff", size=0.07, speed=0.08)]
  + hit(CAP(KX, KZ), 4, 5),
  BACK(31, "stunned", facing=0), [("promien", 4, 0), ("bzyk", 0, -4), ("pisk", 8, -6), ("riser_burst", 0, -8)])
cu = c(14, 8)
S("luk", cu, "z", [K(face="scream", look=[0.0, 0.2])], cam([-1.6, 5.2, -4.0], [3.4, 4.0, 11.0], push=0.06),
  [kbeam(hidden=False, r=0.42), aura(KX, KZ, gain=0.35, r=1.2, h=1.6, y=4.1, pal="blue")], BACK(32, "stunned"), [("dudnienie", 0, -4)], still=True)
# ================================================================ 15. czyli szeptem też się liczy
cu = c(15); py = 8
S("liczy", cu, "z", [K(face="deadpan", clips=[("capDown", 2)], faces=[(c(15, 3), "nervous")]), B(BX - 1.5, BZ + 1.0, "smug", yaw=-30)],
  kC(side=1.2, dist=7.2, ty=3.6, h=3.6, push=0.05),
  [kbeam(hidden=False, r=0.22, off=py), kbeam(hidden=False, r=0.6, on=py + 4, grow=2)] + hit(CAP(KX, KZ), py + 4, 6),
  BACK(33, "stunned"), [("click", py, 0), ("promien", py + 4, 2)])
# ================================================================ 16. poszedłem do Zosi, promień się wlókł
cu = c(16); n_ = fr(c(16, 3)) - fr(cu)
WALK = [{"f": 0, "pos": [KX, KZ]}, {"f": n_ + 60, "pos": [-3.6, -7.6]}]
S("ide", cu, "z", [K(face="nervous", yaw=None, clips=[("walk", 0)], path=WALK)],
  cam([-3.0, 3.4, -3.6], [-4.2, 3.4, -12.0], push=0.04, fov=50),
  [kbeam(hidden=False, r=0.4)], [crowd([-9, -32, 9, -18], 12, "worried", 34, walk=0.4, walkDir=90, bothWays=True)], [("krok", 4, -6), ("krok", 16, -6), ("krok", 28, -6)], still=True)
cu = c(16, 3); n2 = fr(c(17)) - fr(cu); p0 = [-3.4, -6.4]
S("wlokl", cu, "z", [K(p0[0], p0[1], "worried", yaw=None, clips=[("walk", 0)], path=[{"f": 0, "pos": p0}, {"f": n2, "pos": [HX, HZ + 3.2]}]), Z(HX, HZ, "blank", yaw=10, look=[0.0, 0.1])],
  cam([-2.0, 4.0, -8.0], [8.0, 12.0, 8.0], push=0.05),
  [ROPE(lit=0.3), kbeam(p0[0], p0[1], hidden=False, r=0.4)] + LANT_GLOW(0.2), [crowd([-1, -32, 9, -16], 10, "worried", 35, walk=0.3, walkDir=90, bothWays=True)],
  [("krok", 6, -8), ("krok", 20, -8), ("dudnienie", 0, -6)], still=True)
# ================================================================ 17. „Zosia, zepsułem go. Usiadłem na nim.”
KH = (HX, HZ + 3.2)
cu = c(17)
S("wyciaga", cu, "z", [K(KH[0], KH[1], "nervous", yaw=180, clips=[("offer", 4)], prop="lantern", propColor="#ffc23a"), Z(HX, HZ, "blank", yaw=0, faces=[(c(17, 3), "dotSmile")])],
  cam([HX + 0.4, 3.2, HZ + 0.4], [HX + 4.0, 3.4, HZ + 7.6], push=0.05), [ROPE(lit=0.3), kbeam(KH[0], KH[1], hidden=False, r=0.4)] + LANT_GLOW(0.2), BACK(36, "worried", z1=-18), [("plask", 6, -4)], still=True)
cu = c(17, 4)
S("wyznanie", cu, "z", [K(KH[0], KH[1], "nervous", yaw=0, clips=[("offer", -8)], faces=[(c(17, 5), "eyesClosedTalk"), (c(17, 7), "worried")], talk=[[0, L(c(17, 9), cu) + 10]], prop="lantern", propColor="#ffc23a")],
  kC(KH[0], KH[1], side=0.8, dist=5.6, push=0.05), [kbeam(KH[0], KH[1], hidden=False, r=0.4)], BACK(37, "worried", z1=-16), [("puls", 0, -6)])
cu = c(17, 7); tk = L(c(17, 8), cu)
S("bierze", cu, "z", [Z(HX, HZ, "dotSmile", yaw=0, clips=[("presentPlate", 0)], prop="lantern", propColor="#ffc23a", faces=[(c(17, 9), "happyArcs")])],
  zC(HX, HZ, side=1.0, dist=6.8, push=0.05),
  [ROPE(lit=0.3), kbeam(KH[0], KH[1], hidden=False, r=0.4, off=tk), V("flare", pos=[0, 14, -14], size=6, color="#6ab8ff", lit=[{"f": tk, "v": 0}, {"f": tk + 6, "v": 0.8}]),
   V("embers", count=160, box=[6, 6, 6], centre=[0, 14, -14], color="#9fd4ff", size=0.1, speed=0.1)] + LANT_GLOW(0.2),
  BACK(38, "stunned", z1=-18), [("plask", 2, -6), ("bzyk", tk, -4)])
# ================================================================ 18. I jak nie huknie: 31 grudnia, mamy jutro!
cu = c(18); bm = L(c(18, 3), cu)
S("huk", cu, "f", [K(KH[0], KH[1], "hollowShock", yaw=0, clips=[("flail", bm)], faces=[(c(18, 3), "scream")]), Z(HX, HZ, "bigHappy", yaw=10)],
  cam([-1.6, 7.0, -13.0], [1.2, 4.4, 6.0], push=0.08, shake=SH(bm, 1.6, 24) + RUMBLE(0.25, 70)),
  [ROPE(lit=1.0), V("flare", pos=[0, 14, -14], size=6, color="#6ab8ff", lit=[{"f": 0, "v": 0.8}, {"f": bm, "v": 0}]), V("blast", pos=[0, 17, -24], size=3.2, pal="blue", on=bm, life=24, n=6),
   V("debris", pos=[0, 14, -14], n=60, power=0.7, size=0.3, colors=["#ffffff", "#d8ecff"], on=bm, spread=1.0), V("speedlines", at=[0.5, 0.45], color="#cfe6ff", k=0.4, on=bm + 1, off=bm + 20)]
  + [V("shockwave", pos=[0, 14, -20], size=26, on=bm, life=24, pal="blue", tilt=[0, 0, 0]), V("flash", on=bm + 1, life=4, k=0.14, color="#d8ecff")] + LANT_GLOW(0.6), [crowd([-9, -34, 9, -17], 18, "panic", 39, cheer=0.6)],
  [("riser", 0, -6), ("grzmot", bm, 2), ("bum", bm, 0), ("cios", bm, -2), ("wiatr", bm + 2, -4)])
cu = c(18, 4); fl = 4
S("trzydziesty", cu, "f", [], clockC(dist=30.0, side=-2.5, h=-11.0, push=0.1, shake=SH(fl, 0.8, 12)),
  [V("shockwave", pos=list(CLK), size=16, on=fl + 4, life=24, pal="gold", tilt=[0, 0, 0]), V("flare", pos=[CLK[0], CLK[1] + 5.0, CLK[2] + 0.5], size=7, color="#ffd890", lit=[{"f": fl + 3, "v": 0}, {"f": fl + 6, "v": 0.6}, {"f": fl + 22, "v": 0.15}]),
   V("embers", count=200, box=[10, 8, 4], centre=[CLK[0], CLK[1], CLK[2] + 1.5], color="#ffd24a", size=0.1, speed=0.12)],
  [], [("bim", fl + 4, 0), ("bim", fl + 14, -3), ("bim", fl + 22, -5), ("krysztal", fl + 4, -4), ("click", fl, 0)], card=CARD(flip=(fl, fl + 5)), still=True)
cu = c(18, 7)
S("mamyJutro", cu, "f", [K(KH[0], KH[1], "laugh", yaw=0, clips=[("armsUp", 2)], faces=[(c(18, 9), "bigHappy")])], kC(KH[0], KH[1], side=-1.0, dist=6.2, ty=3.0, push=0.07),
  [V("embers", count=200, box=[12, 8, 10], centre=[KH[0], 6, KH[1] - 4], color="#ffd24a", size=0.08, speed=0.1)], [crowd([-9, -34, 9, -16], 18, "cheer", 40, cheer=0.9)],
  [("okrzyk_hej", 0, -4), ("oklaski", 2, -6), ("smiech_tlum", 6, -12)], card=CARD(gone=True))
# ================================================================ 19. „Wiem od początku. Czekałam, aż sam powiesz.”
cu = c(19)
S("wiem", cu, "f", [Z(HX, HZ, "happyArcs", yaw=-10, clips=[("pointFwd", 4)], faces=[(c(19, 4), "dotSmile")], talk=[[L(c(19, 4), cu), 60]])],
  zC(HX, HZ, side=-1.0, dist=6.4, push=0.06), [ROPE(lit=1.0)] + LANT_GLOW(0.5), BACK(41, "cheer", z1=-18, walk=0.4), [("pop_soft", 6, -6)], card=CARD(gone=True))
cu = c(19, 4); hg = 14
S("wiesza", cu, "f", [Z(HX - 0.2, HZ, "dotSmile", yaw=0, clips=[("handUpQuick", 4)], talk=[[0, L(c(19, 7), cu)]]),
                      K(HX + 3.0, HZ + 1.0, "nervous", yaw=-30, clips=[("heart", 6)], faces=[(c(19, 8), "dotSmile")])],
  cam([HX + 1.4, 3.6, HZ + 0.4], [HX + 0.6, 3.6, HZ + 9.6], push=0.06),
  [ROPE(lit=1.0, hung=True), V("flare", pos=[HOOK[0], HOOK[1] - 0.55, ROPE_Z + 0.4], size=3.2, color="#ffd890", lit=[{"f": hg - 2, "v": 0}, {"f": hg + 3, "v": 0.8}]),
   V("embers", count=160, box=[2, 3, 2], centre=[HOOK[0], HOOK[1] - 1.6, ROPE_Z + 0.4], color="#ffd24a", size=0.07, speed=-0.06, on=hg)] + LANT_GLOW(0.5),
  BACK(42, "cheer", z1=-18, walk=0.4), [("dzyn", hg, 0), ("blask", hg + 2, -4)], card=CARD(gone=True))
cu = c(19, 7)
S("burak", cu, "f", [K(HX + 3.0, HZ + 1.0, "dotSmile", yaw=-15, clips=[("heart", -6)], faces=[(c(19, 9), "happyArcs")], look=[-0.06, 0.04])],
  kC(HX + 3.0, HZ + 1.0, side=1.0, dist=5.6, push=0.05), [V("flare", pos=[HOOK[0], HOOK[1] - 0.55, ROPE_Z + 0.4], size=3.0, color="#ffd890", lit=[{"f": 0, "v": 0.6}])],
  BACK(43, "cheer", walk=0.4), [("puls", 0, -10)], card=CARD(gone=True))
# ================================================================ 20. piekarz: „To ja od jutra…”
cu = c(20)
S("siega", cu, "f", [B(face="dotSmile", yaw=20, clips=[("reachForward", 4)], look=[0.06, -0.04])], bC(side=1.4, dist=8.0, push=0.06),
  [props(*TRAY)], BACK(44, "cheer", z1=-16, walk=0.4), [("whoosh_quick", 4, -8)], card=CARD(gone=True))
cu = c(20, 4); ju = L(c(20, 6), cu)
S("odJutra", cu, "f", [B(face="dotSmile", faces=[(c(20, 6), "happyArcs")], clips=[("munch", 0)], talk=[[0, L(c(20, 7), cu) + 14]], **DONUT)],
  bC(side=-1.0, dist=7.0, ty=4.9, push=0.06), [props(*TRAY), aura(BX, BZ, on=ju, gain=0.35), V("flash", on=ju, life=5, k=0.2, color="#ffd8a0")],
  [crowd([-8, -26, 8, -14], 16, "stunned", 45, facing=0, walk=0.0)], [("psss", ju, 0), ("clock_tick", ju + 4, -4)], card=CARD(gone=True), energy=False)
cu = c(20, 7)
S("koniec", cu, "f", [], clockC(dist=34.0, side=3.0, h=-12.0, push=0.08, shake=SH(6, 0.5, 30)),
  [bbeam(on=4, grow=6, r=0.2), V("flare", pos=list(CLK), size=5, color="#ffc070", lit=[{"f": 8, "v": 0}, {"f": 12, "v": 0.5}])], [],
  [("promien", 4, -4), ("clock_tick", 0, -2), ("zgrzyt", 10, -6)], card=CARD(gone=True, wob=10), still=True)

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

story = {"audio": "audio/jutro.wav", "width": 720, "height": 1280, "names": ["Zosia", "Zosia,", "Zosi,", "Sylwestra"], "sfx": ["ŁUP", "PSSS"], "endHoldFrames": 60, "shots": shots,
         "music": [{"cue": 0, "mood": "napiecie"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć -> story.json; średnio {W[-1]['end'] / len(shots):.2f} s, {len(shots) / W[-1]['end'] * 60:.0f} cięć/min")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 60
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
