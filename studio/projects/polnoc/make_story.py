"""story.json dla „Zaśniesz przed północą? Powtarzasz cały rok” (zgłoszenie #59, sylwester 2026).
usage: python3 projects/polnoc/make_story.py (z folderu studio), potem npx tsx scripts/build-video.ts projects/polnoc, python3 projects/polnoc/dzwiek.py
Miejsce: nowy set `podworko` (ośnieżone podwórko kamienic nocą, wielka choinka, latarnie, ławki, sznury lampek, zegar na kamienicy).
Zasada w obrazie: kto zaśnie przed północą, tego fioletowy wir wyrywa w niebo; nad każdym świeci „2026”, a w świetle wiru widać
czerwony licznik powtórek („×3” u sąsiada, „×2” u Witka i Igi).
Efekty: rift, beam, aura, drain, shockwave, flare, flash, counter (vfx/tytan.ts); kubek i wskazówki zegara to proste bryły."""
import json, os, math, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from swiatlo import NOC, FIOLET, DZIEN, WSP, ZLOTO
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(_l.split())
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _S[n - 1] + k                              # indeks słowa k w zdaniu n
shots = []

# ---------------------------------------------------------------- miejsce i światło
SETP = {}
LOOKS = {"n": NOC, "f": FIOLET, "d": DZIEN, "w": WSP, "z": ZLOTO}

NX, NZ = 2.0, -12.5            # sąsiad (1.05) na początku
WX, WZ = -1.8, -4.0            # Witek (0.70)
IX, IZ = 1.5, -4.8             # Iga (0.84)
LX, LZ = -5.6, -8.4            # latarnia, o którą się opierają
LEAN = (-4.35, -7.7)           # miejsce przy latarni
BX, BZ = 5.8, -10.6            # ławka (siedzisko y 0.96)
TZ = -27.0                     # choinka (0, -27)
CLK = (0.0, 16.6, -41.7)       # środek tarczy zegara
HEAD = {"witek": 5.5, "iga": 6.4, "sasiad": 7.7}   # wysokość licznika nad głową

# ---------------------------------------------------------------- aktorzy i kamera
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "softSmile": "dotSmile", "brave": "coolSmirk", "coolSmirk": "brave"}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    """clips: (nazwa, klatka w ujęciu) albo (nazwa, "w", indeks słowa); faces: (indeks słowa, mina)"""
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": q[0], "word": q[2]} if len(q) == 3 else {"clip": q[0], "at": q[1]}) for q in clips]
    a.update(kw); return a
Wk = lambda x=WX, z=WZ, face="neutralTalk", **k: A("witek", x, z, k.pop("yaw", 10), face, **k)
Ig = lambda x=IX, z=IZ, face="dotSmile", **k: A("iga", x, z, k.pop("yaw", -10), face, **k)
Sa = lambda x=NX, z=NZ, face="neutralTalk", **k: A("sasiad", x, z, k.pop("yaw", 0), face, **k)
MUG = dict(prop="mug", propColor="#e2262e")
def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.6, tto=None):
    t = list(target); p0 = list(frm); near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": list(tto) if tto else t, "ease": "linear" if not tto else "easeInOutSine"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def wC(x=WX, z=WZ, side=1.0, dist=5.8, ty=2.45, h=2.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)      # Witek (0.70) z bliska
def iC(x=IX, z=IZ, side=-1.0, dist=6.4, ty=3.1, h=3.5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)      # Iga (0.84)
def sC(x=NX, z=NZ, side=-1.2, dist=8.6, ty=4.5, h=5.0, lift=0.0, **kw): return cam([x, ty + lift, z], [x + side, h + lift * 0.8, z + dist], **kw)   # sąsiad (1.05)
def med(x, z, side=2.0, dist=11.5, h=4.0, ty=3.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def clockC(dist=22.0, side=4.0, h=-7.0, **kw): return cam([CLK[0], CLK[1] - 0.4, CLK[2]], [CLK[0] + side, CLK[1] + h, CLK[2] + dist], fov=44, **kw)
SH = lambda f=0, a=0.8, n=12: [{"f0": f, "f1": f + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda a=0.2, n=240: [{"f0": 0, "f1": n, "ampDeg": [a, a], "mode": "random", "decay": 1}]

# ---------------------------------------------------------------- efekty
def V(type, **k): return {"type": type, **k}
def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def props(*items): return V("props", items=[dict(i) for i in items])
def aura(x, z, on=-999, r=1.9, h=6.2, gain=0.5, y=0, pal="violet", **k): return V("aura", pos=[x, y, z], r=r, h=h, pal=pal, on=on, gain=round(gain * 0.55, 3), front=0.08, **k)
def hit(p, f, size, pal="violet", flash="#e8d0ff", k=0.12):
    return [V("shockwave", pos=list(p), size=size, on=f, life=22, pal=pal, tilt=[0, 0, 0]), V("flash", on=f + 1, life=5, k=k, color=flash),
            V("flare", pos=list(p), size=size * 0.55, color={"violet": "#d0a8ff", "gold": "#ffc070", "red": "#ff7a5a", "blue": "#a8d8ff"}[pal], lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 0.6}, {"f": f + 12, "v": 0, "ease": "easeOutCubic"}])]
def ring(x, z, r=3.6, on=-999, off=None, k=0.5):
    """fioletowy krąg światła wiru na śniegu (płaski walec + płaska fala, gdy się zapala)"""
    it = cyl([x, 0.03, z], r, 0.03, "#9a4aff", glow=k)
    out = [props(it)]
    if on > -900: out.append(V("shockwave", pos=[x, 0.1, z], size=r * 1.3, on=on, life=18, pal="violet", dome=False, tilt=[0, 0, 0]))
    return out
def VORTEX(x, z, on=-30, top=34, r=0.5, gain=0.38, off=None, ground=True, rift=26, grow=6, beam=True, who=None, wy=0.0):
    """wir: dziura w chmurach, fioletowy słup do ziemi, iskry wciągane w górę, krąg na śniegu"""
    b = V("beam", **{"from": [x, top, z - 2], "to": [x, 0.3, z]}, r=r, pal="violet", on=on, grow=grow, gain=gain)
    d = V("drain", **{"from": [x, 0.5, z], "to": [x, top - 4, z - 2]}, n=110, pal="violet", size=0.16, area=3.2, swirl=2.6, speed=0.8, on=on)
    rf = V("rift", pos=[x, top + 6, z - 8], size=rift, pal="violet", on=on - 14, grow=14, tilt=1.35)
    if off is not None: b["off"] = off; d["off"] = off
    out = [rf, d] + ([b] if beam else [])
    if who is not None: out.append(aura(x, z, on=-999 if on < -20 else on, r=1.3, h=5.0, gain=0.22, y=wy))
    if ground: out += ring(x, z, on=on if on > -30 else -999)
    return out
def SKYRIFT(x, z, size=12, on=-999, grow=40, y=46): return V("rift", pos=[x, y, z - 18], size=size, pal="violet", on=on, grow=grow, tilt=1.35)
def NUM(who, x, z, keys=None, follow=None, k=1.0, extra=None, col="#ffffff", size=1.0):
    """„2026” nad głową (keys = [{f, t}]); extra = czerwony licznik obok: [{f, t}]"""
    y = HEAD[who]
    out = [V("counter", pos=[x - 0.35, y, z], size=size, keys=keys or [{"f": 0, "t": "2026"}], color=col, gain=round(1.4 * k, 2))]
    if extra: out.append(V("counter", pos=[x + 1.35 * size, y + 0.05, z], size=size * 0.95, keys=extra, color="#ff3a3a", gain=1.6))
    if follow is not None:
        for o in out: o["follow"] = follow
    return out
def FLICK(f0, f1, step=6, t="2026"): return [{"f": f, "t": (t if (i % 2 == 0) else "")} for i, f in enumerate(range(f0, f1, step))] + [{"f": f1, "t": t}]
def snow(cx=0, cz=-6, n=360, size=0.08): return V("snow", count=n, box=[34, 18, 30], centre=[cx, 9, cz], size=size, speed=0.06, wind=0.0)
def snow_up(cx=0, cz=-6, n=220): return V("embers", count=n, box=[18, 12, 18], centre=[cx, 6, cz], color="#ffffff", size=0.09, speed=0.08)
def FW(p, f, pal="red", size=9, n=140):
    col = {"red": "#ff4a3a", "gold": "#ffc23a", "green": "#3fdc6a", "blue": "#4ab0ff", "violet": "#c07aff"}[pal]
    return [V("shockwave", pos=list(p), size=size, on=f, life=26, pal={"green": "blue"}.get(pal, pal) if pal in ("red", "gold", "blue", "violet") else "gold", tilt=[0, 0, 0]),
            V("flare", pos=list(p), size=size * 0.7, color=col, lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 0.8}, {"f": f + 16, "v": 0, "ease": "easeOutCubic"}]),
            V("debris", pos=list(p), n=n, power=0.45, size=0.18, colors=[col, "#ffffff", col], on=f, spread=1, g=0.012, float=False)]
def GOLD_DROPS(p, on=0, n=60): return V("embers", count=n, box=[1.4, 1.2, 1.4], centre=list(p), color="#ffd24a", size=0.07, speed=0.004, on=on)
def STEAM(p, at=0, gold=True): return V("steam", pos=list(p), count=8, spread=0.4, rise=1.2, size=0.7, period=40, opacity=0.6, color="#ffe8a0" if gold else "#ffffff", at=at)

# wskazówki zegara: minuty 45 -> 90°, 55 -> 30°, 59 -> 6°, 60 -> 0° (rotZ w stopniach, przeciwnie do ruchu wskazówek patrząc od przodu)
def HANDS(m0=90.0, m1=None, f0=0, f1=12, hour=7.5):
    piv = [CLK[0], CLK[1], CLK[2] + 0.2]
    mh = box([CLK[0], CLK[1] + 0.85, CLK[2] + 0.2], [0.16, 1.8, 0.08], "#20242c", pivot=list(piv), rotZ=m0)
    if m1 is not None: mh.update(rotZ1=m1, f0=f0, f1=f1)
    hh = box([CLK[0], CLK[1] + 0.55, CLK[2] + 0.26], [0.22, 1.15, 0.08], "#20242c", pivot=list(piv), rotZ=hour)
    return props(mh, hh, sph([CLK[0], CLK[1], CLK[2] + 0.32], 0.16, "#e8303c"))
def BENCHMUG(): return props(cyl([BX - 0.6, 1.45, BZ + 0.05], 0.36, 0.7, "#e2262e"), cyl([BX - 0.6, 1.81, BZ + 0.05], 0.33, 0.03, "#7a4a2a"))
def FALLMUG(p0, p1, f0, f1, spin=200): return props(cyl(list(p0), 0.36, 0.7, "#e2262e", to=list(p1), f0=f0, f1=f1, rotZ=0, rotZ1=spin))

def crowd(area, n, mood="calm", seed=1, facing=0, **kw): return {"palette": ["fire", "water"][seed % 2], "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "mood": mood, **kw}
def BACK(seed, mood="calm", n=9, z0=-21.5, z1=-15.5, walk=0.45, cheer=0.0, facing=0):
    return [crowd([-10, z0, 10, z1], n, mood, seed, walk=walk, walkDir=90, bothWays=True, cheer=cheer, facing=facing)]
def SIDES(seed, mood="calm", cheer=0.0, facing=0, n=4):
    return [crowd([-14, -14, -9.5, 2], n, mood, seed + 50, walk=0.0, facing=facing, cheer=cheer), crowd([9.5, -14, 14, 2], n, mood, seed + 51, walk=0.0, facing=facing, cheer=cheer)]

# ---------------------------------------------------------------- ujęcie
def S(id, cue, look, actors, camera, vfx=(), crowds=(), sfx=(), still=False, vivid=0.55, hands=None, snowfx=True, **over):
    if still: camera["punch"] = [{"f": 0, "z": 1}]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, "set": "podworko", "setParams": json.loads(json.dumps(SETP)), "look": "SUNNY_TOY", "lookOverrides": json.loads(json.dumps(LOOKS[look])),
         "vivid": vivid, "shadow": {"focus": [0, 0, -8], "extent": 32}, "actors": actors, "camera": camera}
    fx = [hands if hands is not None else HANDS(90)] + list(vfx)
    if snowfx: fx.append(snow())
    s["vfx"] = fx
    if crowds: s["crowds"] = list(crowds)
    ex = [({"type": q[0], "at": q[1], "gain": q[2]} if isinstance(q[1], int) else {"type": q[0], "word": q[1][1], "gain": q[2]}) for q in sfx]
    if any(k.get("f") == -1 for k in camera.get("keys", [])): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"; s.update(over); shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)
NXT = lambda cue: None
def dur(cue, nxt): return fr(nxt) - fr(cue)

# ================================================================ 1. zasada: wir już wyrywa sąsiada w niebo
cu = c(1); n1 = dur(cu, c(1, 9))
S("wir", cu, "f", [Sa(face="eyesClosedTalk", rise=[{"f": 0, "v": 1.1}, {"f": n1, "v": 2.6}], spin=7, clips=[("fly", 0)], emote=False, blink=False, life=0.4),
                   Wk(-3.6, -4.2, "scream", yaw=30, clips=[("handUpInL", 2)], faces=[(c(1, 4), "hollowShock")], emote=False, look=[0.03, -0.05])],
  cam([NX - 0.6, 5.0, NZ], [-1.0, 1.7, 1.6], push=0.05, fov=58, shake=SH(3, 1.0, 16) + RUMBLE(0.16, 90)),
  VORTEX(NX, NZ, on=-30, r=0.35, gain=0.3) + NUM("sasiad", NX, NZ, keys=[{"f": 3, "t": "2026"}], extra=[{"f": 4, "t": "×3"}], follow=0) + hit((NX, 9.0, NZ), 4, 5, k=0.08)
  + NUM("witek", -3.6, -4.2) + [snow_up(NX, NZ, 240)],
  [crowd([-12, -24, -5, -16], 4, "panic", 1, walk=0.0, facing=0), crowd([6, -24, 12, -16], 4, "panic", 2, walk=0.0, facing=0)], [("bum", 0, 0), ("aura", 0, -2), ("swisz", 2, -4), ("dzyn", 4, -4), ("chrapanie", 10, -8)], still=True)
cu = c(1, 9)
S("strach", cu, "f", [Wk(-3.6, -4.2, "scream", yaw=20, clips=[("handUpInL", -4)], faces=[(c(1, 10), "hollowShock")], look=[0.04, -0.06])],
  wC(-3.6, -4.2, side=-1.2, dist=5.6, push=0.07, shake=SH(0, 0.5, 10)),
  VORTEX(NX, NZ, on=-30, ground=False, r=0.35, gain=0.3) + NUM("witek", -3.6, -4.2) + [V("flare", pos=[-1.5, 3.5, -7], size=3.2, color="#c08aff", lit=[{"f": 0, "v": 0.45}])],
  BACK(2, "panic"), [("dudnienie", 0, -6)])
# ================================================================ 2. sąsiad chrapie w locie i bum, już leci
cu = c(2); n2 = dur(cu, c(2, 6))
S("chrap", cu, "f", [Sa(face="eyesClosedTalk", faces=[(c(2, 3), "dotSmile")], rise=[{"f": 0, "v": 2.6}, {"f": n2, "v": 3.2}], clips=[("fly", 0)], blink=False, life=0.3, emote=False)],
  cam([NX, 6.8, NZ], [NX - 1.6, 4.4, NZ + 9.8], push=0.05, fov=50), VORTEX(NX, NZ, on=-30, ground=False, beam=False) + NUM("sasiad", NX, NZ, extra=[{"f": 0, "t": "×3"}], follow=0),
  SIDES(3, "stunned", facing=0), [("chrapanie", 2, -2), ("chrapanie", 30, -4)])
cu = c(2, 6); bm = L(c(2, 7), cu); n3 = dur(cu, c(3))
S("leci", cu, "f", [Sa(face="dotSmile", rise=[{"f": 0, "v": 3.4}, {"f": bm, "v": 4.0}, {"f": bm + 18, "v": 34}], spin=12, clips=[("fly", 0)], blink=False, life=0.3, emote=False),
                    Wk(-3.8, -6.0, "scream", yaw=40, clips=[("flail", 0)], path=[[-3.8, -6.0], [-2.6, -8.2]], look=[0.0, -0.06])],
  cam([NX - 1, 9, NZ], [-2.5, 1.4, 6.5], to=[-2.2, 1.2, 5.2], tto=[NX, 22, NZ - 3], fov=58, shake=SH(bm, 1.1, 18)),
  VORTEX(NX, NZ, on=-30, off=bm + 20, r=0.4, gain=0.32) + NUM("sasiad", NX, NZ, extra=[{"f": 0, "t": "×3"}], follow=0) + hit((NX, 30, NZ - 2), bm + 18, 14) + [snow_up(0, -8, 300)],
  BACK(4, "panic", walk=0.2), [("bum", bm, 0), ("swisz", bm + 2, -2), ("pac", bm + 20, -6), ("gasnie", bm + 22, -6)], still=True)
# ================================================================ 3. styczeń: ląduje, „Znowu?!”, zapomina
cu = c(3); n4 = dur(cu, c(3, 4)); ld = min(14, n4 - 10)
S("styczen", cu, "d", [Sa(1.2, -9.5, "hollowShock", rise=[{"f": 0, "v": 14}, {"f": ld, "v": 0}], clips=[("armsUp", 0)], look=[0, -0.06], emote=False)],
  cam([1.2, 4.0, -9.5], [-1.5, 3.2, 3.5], push=0.08, fov=52, shake=SH(ld, 1.0, 12)),
  NUM("sasiad", 1.2, -9.5, extra=[{"f": 0, "t": "×3"}, {"f": ld + 3, "t": "×4"}], follow=0) + [V("embers", count=160, box=[3, 1.2, 3], centre=[1.2, 0.6, -9.5], color="#ffffff", size=0.12, speed=0.05, on=ld),
   V("flash", on=0, life=6, k=0.35, color="#e8d0ff"), V("shockwave", pos=[1.2, 0.2, -9.5], size=4, on=ld, life=16, pal="blue", dome=False, tilt=[0, 0, 0])],
  BACK(5, "calm", n=6, walk=0.5), [("transition", 0, -4), ("swisz", 0, -4), ("lup", ld, 0), ("dzyn", ld + 3, -4)], vivid=0.8)
cu = c(3, 4)
S("znowu", cu, "d", [Sa(1.2, -9.5, "worried", faces=[(c(3, 5), "scream")], talk=[[L(c(3, 5), cu), L(c(3, 6), cu)]], clips=[("scratchHead", 0)], look=[0.0, -0.08])],
  sC(1.2, -9.5, side=-1.4, dist=8.2, push=0.06), NUM("sasiad", 1.2, -9.5, extra=[{"f": 0, "t": "×4"}], follow=0),
  BACK(6, "calm", n=6), [("pop_b", L(c(3, 5), cu), -6)], vivid=0.8)
cu = c(3, 6); ps = L(c(3, 9), cu)
S("zapomni", cu, "d", [Sa(1.2, -9.5, "sad", faces=[(c(3, 9), "blank"), (c(3, 10), "bigHappy")], clips=[("shrugOut", ps)], look=[0.02, 0.0])],
  sC(1.2, -9.5, side=1.3, dist=8.0, push=0.06),
  NUM("sasiad", 1.2, -9.5, keys=[{"f": 0, "t": "2026"}, {"f": ps, "t": ""}], extra=[{"f": 0, "t": "×4"}, {"f": ps, "t": ""}], follow=0) + [V("flash", on=ps, life=5, k=0.2, color="#e8d0ff")],
  BACK(7, "calm", n=6), [("gasnie", ps, -2), ("pop_c", ps + 6, -6)], vivid=0.8)
# ================================================================ 4. czwarty raz ten sam rok, kłania się choince
cu = c(4)
S("marsz", cu, "d", [Sa(-3.0, -10.0, "smug", yaw=60, path=[[-3.0, -10.0], [1.5, -10.8]], clips=[("walk", 0), ("bow", 52)], look=[0.0, 0.0])],
  cam([-0.6, 4.6, -10.4], [-4.5, 4.4, 2.5], to=[-2.5, 4.2, 2.0], push=0.1, fov=50),
  NUM("sasiad", -3.0, -10.0, extra=[{"f": 0, "t": "×4"}], follow=0), BACK(8, "calm", n=6, walk=0.5), [("kroki", 0, -8), ("whoosh_quick", 52, -8)], vivid=0.8)
cu = c(4, 6); fw = L(c(4, 10), cu)
S("nowy", cu, "d", [Sa(1.5, -10.8, "bigHappy", faces=[(c(4, 11), "laugh")], clips=[("armsUp", fw)], look=[-0.02, -0.06])],
  sC(1.5, -10.8, side=-1.4, dist=8.6, push=0.06, shake=SH(fw, 0.5, 10)),
  NUM("sasiad", 1.5, -10.8, extra=[{"f": 0, "t": "×4"}], follow=0) + FW((-6, 26, -48), fw, "green", 8) + [V("flash", on=fw + 1, life=5, k=0.15, color="#c8ffd8")],
  BACK(9, "cheer", n=6, cheer=0.4), [("bum", fw, -4), ("okrzyk_hej", fw + 4, -10), ("pop_b", fw + 18, -6)], vivid=0.8)
# ================================================================ 5. Iga ziewa, jej „2026” mruga
cu = c(5); n5 = dur(cu, c(5, 6)); zw = L(c(5, 4), cu)
S("ziewa", cu, "n", [Wk(face="neutralTalk", yaw=20, faces=[(c(5, 5), "worried")], look=[0.05, 0.0]), Ig(face="dotSmile", faces=[(c(5, 4), "yawn")], **MUG)],
  cam([0.0, 3.2, -4.5], [-0.8, 3.6, 7.2], push=0.12, fov=46),
  NUM("witek", WX, WZ) + NUM("iga", IX, IZ, keys=FLICK(zw, n5 + 20)) + [SKYRIFT(IX, IZ, 10, on=zw, grow=30)],
  BACK(10, "calm") + SIDES(10, "calm"), [("transition", 0, -6), ("ziew", zw, 0), ("bzyk", zw + 6, -8)], still=True)
cu = c(5, 6)
S("siostra", cu, "n", [Wk(face="worried", yaw=0, faces=[(c(5, 7), "hollowShock")], look=[0.06, 0.0], clips=[("doze", 0)], life=0.5)],
  wC(side=1.3, dist=5.6, push=0.06), NUM("witek", WX, WZ) + [SKYRIFT(IX, IZ, 12)], BACK(11, "calm"), [("puls", 0, -8)])
# ================================================================ 6. bez siostry, a kubek mamy jeden
cu = c(6)
S("odleci", cu, "f", [Ig(face="yawn", faces=[(c(6, 2), "softSmile")], **MUG, life=0.5)],
  iC(side=-1.2, dist=6.2, push=0.06), NUM("iga", IX, IZ, keys=FLICK(0, 50)) + [SKYRIFT(IX, IZ, 16, on=0, grow=60)],
  BACK(12, "calm"), [("dudnienie", 0, -8), ("riser_fear", 0, -12)])
cu = c(6, 8); jd = L(c(6, 11), cu)
S("kubek", cu, "n", [Wk(face="worried", yaw=25, faces=[(c(6, 11), "sad")], look=[0.06, 0.02], emote=False), Ig(face="softSmile", yaw=-12, clips=[("offer", 0)], emote=False, **MUG)],
  cam([-0.1, 3.0, -4.4], [0.5, 3.4, 7.8], push=0.08, fov=48),
  NUM("witek", WX, WZ) + NUM("iga", IX, IZ) + [STEAM((IX - 0.75, 3.2, IZ + 0.6), 0), SKYRIFT(IX, IZ, 16), ],
  BACK(13, "calm"), [("plum", 6, -6), ("dudnienie", jd, -6)], still=True)
# ================================================================ 7. ogłaszam: pilnuję i nie mrugnę
cu = c(7); tp = 6
S("oglaszam", cu, "n", [Wk(face="brave", yaw=10, clips=[("stomp", 2)], look=[0.0, 0.0])],
  cam([WX, 3.0, WZ], [WX + 2.5, 2.2, WZ + 7.5], push=0.1, fov=50, shake=SH(tp, 0.6, 10)),
  NUM("witek", WX, WZ) + [V("shockwave", pos=[WX, 0.15, WZ], size=5.5, on=tp, life=16, pal="blue", dome=False, tilt=[0, 0, 0])],
  BACK(14, "calm", cheer=0.2), [("stuk", tp, 0), ("bum", tp, -8)])
cu = c(7, 2); mr = L(c(7, 8), cu)
S("niemrugne", cu, "n", [Wk(face="brave", faces=[(c(7, 4), "hollowShock")], blink=False, look=[0.0, 0.0], life=0.4)],
  wC(side=-0.9, dist=5.4, push=0.07),
  NUM("witek", WX, WZ) + [V("flare", pos=[x * 0.5, 2 + i * 2.6, TZ + 4], size=1.6, color=["#ff7a7a", "#ffd24a", "#7ad8ff", "#9aff9a"][i % 4], lit=[{"f": 4 + i * 5, "v": 0}, {"f": 6 + i * 5, "v": 0.5}]) for i, x in enumerate([-3, 3, -2, 2, 0, 0])],
  BACK(15, "calm", cheer=0.3) + SIDES(15, "cheer", cheer=0.2), [("dzyn", 4, -8), ("pop_soft", 9, -8), ("pop_soft_in", 14, -8), ("pop_c", 19, -8), ("bum", mr, -10)])
# ================================================================ 8. Iga przy latarni: „tylko na minutkę”
cu = c(8)
S("latarnia", cu, "n", [Ig(LEAN[0] + 2.4, LEAN[1] + 1.4, "yawn", yaw=-40, path=[[LEAN[0] + 2.4, LEAN[1] + 1.4], list(LEAN)], clips=[("walk", 0), ("doze", 40)], faces=[(c(8, 4), "eyesClosedTalk")], talk=[[L(c(8, 3), cu), 200]], **MUG)],
  cam([LEAN[0] + 0.4, 3.2, LEAN[1]], [LEAN[0] + 4.0, 3.4, LEAN[1] + 8.5], push=0.08, fov=48),
  NUM("iga", LEAN[0] + 2.4, LEAN[1] + 1.4, keys=FLICK(10, 80, 7), follow=0), BACK(16, "calm"), [("kroki", 0, -10), ("ziew", 30, -4)])
cu = c(8, 7); bt = 4
S("minutke", cu, "f", [Ig(*LEAN, "eyesClosedTalk", yaw=-15, clips=[("doze", 0)], talk=[[0, L(c(8, 9), cu) + 12]], blink=False, life=0.3, **MUG)],
  iC(*LEAN, side=1.6, dist=7.2, ty=3.6, h=3.9, push=0.06),
  NUM("iga", *LEAN, keys=FLICK(0, 60, 7), k=0.5) + [V("beam", **{"from": [LEAN[0] + 2.4, 34, LEAN[1] - 6], "to": [LEAN[0] + 2.4, 0.3, LEAN[1] - 3.6]}, r=0.28, pal="violet", on=bt, grow=10, gain=0.35)]
  + ring(LEAN[0] + 2.4, LEAN[1] - 3.6, r=1.4, on=bt + 10) + [SKYRIFT(LEAN[0], LEAN[1], 16)],
  BACK(17, "worried"), [("psss", bt + 10, -2), ("promien", bt, -6)])
# ================================================================ 9. żadnych minutek, marsz dookoła choinki
cu = c(9)
S("klask", cu, "n", [Wk(LEAN[0] + 3.0, LEAN[1] + 2.0, "angryTalk", yaw=-35, clips=[("clap", 3)], faces=[(c(9, 1), "brave")], look=[-0.05, 0.0])],
  wC(LEAN[0] + 3.0, LEAN[1] + 2.0, side=1.2, dist=5.4, push=0.07, shake=SH(5, 0.6, 8)),
  NUM("witek", LEAN[0] + 3.0, LEAN[1] + 2.0) + [V("beam", **{"from": [LEAN[0] + 2.4, 34, LEAN[1] - 6], "to": [LEAN[0] + 2.4, 0.3, LEAN[1] - 3.6]}, r=0.28, pal="violet", on=-30, off=6, gain=0.35), V("flash", on=5, life=4, k=0.12, color="#ffffff")],
  BACK(18, "stunned"), [("plask", 4, 0), ("swisz", 7, -4)])
cu = c(9, 2); n9 = dur(cu, c(10)); R = 7.6
def circ(a0, a1, r=R, n=7): return [[round(math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1))) * r, 2), round(TZ + math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))) * r, 2)] for i in range(n)]
S("choinka", cu, "n", [Wk(face="brave", path=circ(-5, 35), clips=[("walk", 0)]), Ig(face="deadpan", path=circ(-28, 12), clips=[("walk", 0)], **MUG)],
  cam([0, 5.5, TZ + 2], [-3, 9.5, TZ + 21], to=[3, 9.0, TZ + 20], fov=50),
  [], SIDES(19, "cheer", cheer=0.3, facing=180), [("kroki", 0, -6), ("kroki", 30, -8)], still=True)
# ================================================================ 10. leci kubek, łapię bez patrzenia
cu = c(10); fl = L(c(10, 3), cu); n10 = dur(cu, c(10, 6))
PW, PI_ = circ(32, 40, n=2), circ(8, 16, n=2)
S("leciKubek", cu, "n", [Wk(*PW[0], "brave", yaw=50, clips=[("reachForward", fl - 6)], look=[0.0, 0.0]), Ig(*PI_[0], "eyesClosedTalk", yaw=50, clips=[("doze", 0)], blink=False)],
  cam([(PW[0][0] + PI_[0][0]) / 2, 2.8, (PW[0][1] + PI_[0][1]) / 2], [(PW[0][0] + PI_[0][0]) / 2 + 2.0, 3.4, (PW[0][1] + PI_[0][1]) / 2 + 13.0], push=0.04, fov=48),
  [FALLMUG((PI_[0][0] - 0.2, 3.0, PI_[0][1] + 0.5), (PW[0][0] - 1.1, 2.3, PW[0][1] + 0.6), fl, fl + 10)] + [GOLD_DROPS((PI_[0][0] - 0.4, 2.8, PI_[0][1] + 0.5), fl + 2)],
  SIDES(20, "stunned"), [("whoosh_air", fl, -4), ("pac", fl + 10, 0)], still=True)
cu = c(10, 6); lp = L(c(10, 8), cu)
S("lapie", cu, "n", [Wk(*PW[0], "smug", yaw=10, faces=[(c(10, 10), "bigHappy")], clips=[("nod", L(c(10, 10), cu))], look=[0.0, 0.0], **MUG)],
  wC(*PW[0], side=1.4, dist=6.0, push=0.06),
  NUM("witek", *PW[0]) + [GOLD_DROPS((PW[0][0] + 0.8, 2.4, PW[0][1] + 0.4), 0, 40)] + [V("flare", pos=[PW[0][0] + dx, 3.6, PW[0][1] - 2.0], size=1.6, color="#ffe0a0", lit=[{"f": lp + 6 + i * 2, "v": 0}, {"f": lp + 10 + i * 2, "v": 0.35}]) for i, dx in enumerate([-2.4, 2.4, 0])],
  SIDES(21, "cheer", cheer=0.4), [("dzyn", lp, -4), ("oklaski", lp + 8, -10)])
# ================================================================ 11. zatykam uszy, fajerwerk sekundę później
cu = c(11)
S("uszy", cu, "n", [Wk(BX - 2.6, BZ + 2.2, "brave", yaw=-20, clips=[("earsCover", 8)], look=[0.0, -0.04]), Ig(BX - 6.0, BZ + 3.2, "blank", yaw=30, faces=[(c(11, 1), "deadpan")], look=[0.06, -0.06], **MUG)],
  cam([BX - 4.2, 3.0, BZ + 2.6], [BX - 3.6, 3.6, BZ + 14.0], push=0.08, fov=48),
  [BENCHMUG()] + NUM("witek", BX - 2.6, BZ + 2.2) + NUM("iga", BX - 6.0, BZ + 3.2), BACK(22, "calm", z0=-24, z1=-19), [("stuk", 4, -6)], still=True)
cu = c(11, 2); fw = L(c(11, 6), cu)
S("fajerwerk", cu, "n", [Ig(BX - 6.0, BZ + 3.2, "deadpan", yaw=10, faces=[(c(11, 6), "scream")], clips=[("handUpQuick", fw + 2)], look=[0.0, -0.06], **MUG)],
  cam([BX - 6.0, 6.0, BZ - 10], [BX - 5.0, 2.6, BZ + 12.5], push=0.06, fov=56, shake=SH(fw, 1.1, 16)),
  NUM("iga", BX - 6.0, BZ + 3.2) + FW((4, 30, -55), fw, "red", 13, 180) + [V("flash", on=fw + 1, life=7, k=0.3, color="#ff5a4a")],
  SIDES(23, "panic") + BACK(23, "panic", z0=-24, z1=-19), [("bum", fw, 0), ("trzask", fw + 3, -6)], hands=HANDS(30))
# ================================================================ 12. drugi raz trafiam, Iga patrzy podejrzliwie
cu = c(12); fw2 = L(c(12, 4), cu)
S("drugiRaz", cu, "n", [Wk(BX - 2.6, BZ + 2.2, "smug", yaw=-10, clips=[("earsCover", 2)], faces=[(c(12, 5), "bigHappy")], look=[0.0, -0.04], life=0.2)],
  wC(BX - 2.6, BZ + 2.2, side=1.2, dist=5.6, push=0.07),
  [BENCHMUG()] + NUM("witek", BX - 2.6, BZ + 2.2) + FW((-14, 24, -60), fw2, "blue", 5, 80), BACK(24, "calm", z0=-24, z1=-19), [("bum", fw2, -10)], hands=HANDS(30))
cu = c(12, 6); lk = 8
S("patrzy", cu, "n", [Ig(BX - 6.0, BZ + 3.2, "deadpan", yaw=30, faces=[(c(12, 9), "nervous")], look=[0.06, 0.0], **MUG)],
  iC(BX - 6.0, BZ + 3.2, side=1.4, dist=7.6, ty=3.4, h=3.7, push=0.05),
  NUM("iga", BX - 6.0, BZ + 3.2) + [V("flare", pos=[BX - 0.6, 1.6, BZ + 0.4], size=1.4, color="#ffd890", lit=[{"f": 0, "v": 0.35}]),
   V("counter", pos=[BX - 4.9, 5.1, BZ + 3.0], size=0.6, keys=[{"f": lk, "t": "lajk"}, {"f": lk + 54, "t": ""}], color="#ffffff", solid=True),
   V("counter", pos=[BX - 4.9, 4.55, BZ + 3.0], size=0.3, keys=[{"f": lk, "t": "ZOSTAW LAJKA"}, {"f": lk + 54, "t": ""}], color="#ffffff", solid=True)],
  BACK(25, "calm", z0=-24, z1=-19), [("dzyn", lk, -12)], hands=HANDS(30))
# ================================================================ 13. mam talent, została minuta
cu = c(13)
S("talent", cu, "n", [Wk(BX - 2.6, BZ + 2.2, "smug", yaw=-20, clips=[("shrugOut", 2)], faces=[(c(13, 3), "coolSmirk")], look=[-0.04, 0.0], **MUG)],
  wC(BX - 2.6, BZ + 2.2, side=-1.0, dist=5.4, push=0.06), NUM("witek", BX - 2.6, BZ + 2.2), BACK(26, "calm", z0=-24, z1=-19), [("pop_b", 4, -8)], hands=HANDS(30))
cu = c(13, 4); n13 = dur(cu, c(14))
S("minuta", cu, "n", [], clockC(dist=19.0, side=9.5, h=-6.5, push=0.08),
  [V("flare", pos=list(CLK), size=5, color="#ffd070", lit=[{"f": 0, "v": 0.35}] + [{"f": f, "v": 0.7 if i % 2 == 0 else 0.3} for i, f in enumerate(range(6, n13, 15))])]
  + [V("shockwave", pos=[CLK[0], CLK[1], CLK[2] + 0.4], size=4.2, on=f, life=14, pal="gold", dome=False, tilt=[math.pi / 2, 0, 0]) for f in range(6, n13, 30)],
  [crowd([-10, -40, 10, -31], 12, "calm", 27, walk=0.4, walkDir=270, facing=180)], [("clock_tick", 0, -2), ("clock_tick", 45, -2)], hands=HANDS(6.0, 6.0), still=True)
# ================================================================ 14. sam też zamknę oczy, tylko na min…
cu = c(14)
S("wygralem", cu, "n", [Wk(LEAN[0] + 2.6, LEAN[1] + 1.6, "dotSmile", yaw=-40, path=[[LEAN[0] + 2.6, LEAN[1] + 1.6], list(LEAN)], clips=[("walk", 0), ("doze", 50)], faces=[(c(14, 5), "yawn")], **MUG)],
  cam([LEAN[0] + 0.6, 2.8, LEAN[1]], [LEAN[0] + 3.8, 3.0, LEAN[1] + 8.0], push=0.08, fov=48),
  NUM("witek", LEAN[0] + 2.6, LEAN[1] + 1.6, follow=0), BACK(28, "calm"), [("kroki", 0, -10), ("ziew", L(c(14, 5), cu), -2)], hands=HANDS(6.0))
cu = c(14, 7)
S("namin", cu, "f", [Wk(*LEAN, "yawn", yaw=-10, faces=[(c(14, 9), "eyesClosedTalk")], clips=[("doze", 0)], blink=False, life=0.3, **MUG)],
  wC(*LEAN, side=1.2, dist=5.4, push=0.06), NUM("witek", *LEAN, keys=FLICK(6, 60, 7), k=0.6) + [SKYRIFT(LEAN[0], LEAN[1], 20, on=0, grow=40),
   V("flare", pos=[LX, 6.4, LZ], size=2.4, color="#fff0c0", lit=[{"f": 0, "v": 0.5}, {"f": 30, "v": 0.1}])],
  BACK(29, "calm"), [("riser_fear", 0, -8), ("gasnie", 20, -8)], hands=HANDS(6.0))
# ================================================================ 15. kubek wypada, dłoń Igi już czeka
IP = (LEAN[0] + 2.8, LEAN[1] - 0.6)
cu = c(15); fk = L(c(15, 1), cu)
S("wypada", cu, "w", [Wk(*LEAN, "eyesClosedTalk", yaw=30, clips=[("doze", 0)], blink=False, life=0.2), Ig(*IP, "blank", yaw=-60, clips=[("reachForward", fk - 8)], look=[0.0, -0.04])],
  cam([LEAN[0] + 1.6, 2.8, LEAN[1] - 0.2], [LEAN[0] + 2.0, 3.4, LEAN[1] + 11.2], push=0.04, fov=50),
  [FALLMUG((LEAN[0] + 0.9, 2.5, LEAN[1] + 0.6), (IP[0] - 0.4, 2.3, IP[1] + 0.8), fk, fk + 12), GOLD_DROPS((LEAN[0] + 1.6, 2.4, LEAN[1] + 0.6), fk + 2)] + [SKYRIFT(LEAN[0], LEAN[1], 20)],
  BACK(30, "calm"), [("whoosh_air", fk, -4), ("pac", fk + 12, 0)], hands=HANDS(6.0), vivid=0.45, still=True)
cu = c(15, 5)
S("czeka", cu, "n", [Ig(*IP, "blank", yaw=-35, faces=[(c(15, 8), "dotSmile")], look=[0.06, -0.04], **MUG)],
  iC(*IP, side=-1.8, dist=6.4, push=0.06), NUM("iga", *IP) + [GOLD_DROPS((IP[0] - 0.6, 2.8, IP[1] + 0.6), 0, 40), SKYRIFT(LEAN[0], LEAN[1], 20)],
  BACK(31, "calm"), [("puls", 0, -8)], hands=HANDS(6.0))
# ================================================================ 16. drugie oko się zamyka i bum, już lecę
cu = c(16)
S("oko", cu, "f", [Wk(*LEAN, "yawn", yaw=0, faces=[(c(16, 3), "eyesClosedTalk")], clips=[("doze", 0)], blink=False, life=0.2)],
  wC(*LEAN, side=0.6, dist=4.6, ty=2.6, h=2.8, push=0.05), NUM("witek", *LEAN, keys=FLICK(0, 40, 6), k=0.5) + [SKYRIFT(LEAN[0], LEAN[1], 24, on=0, grow=20)],
  [], [("riser", 0, -6)], hands=HANDS(6.0), vivid=0.45)
cu = c(16, 4); bm = L(c(16, 5), cu)
S("lece", cu, "f", [Wk(*LEAN, "eyesClosedTalk", yaw=10, rise=[{"f": 0, "v": 0}, {"f": bm, "v": 0}, {"f": bm + 14, "v": 2.2}], spin=8, clips=[("fly", bm)], blink=False, life=0.2, emote=False),
                   Ig(LEAN[0] + 4.6, LEAN[1] + 0.4, "scream", yaw=-60, path=[[LEAN[0] + 3.2, LEAN[1] - 0.4], [LEAN[0] + 4.8, LEAN[1] + 0.6]], clips=[("handUpQuick", bm + 2)], **MUG)],
  cam([LEAN[0] + 1.6, 4.0, LEAN[1]], [LEAN[0] + 2.4, 1.6, LEAN[1] + 9.0], push=0.05, fov=56, shake=SH(bm, 1.2, 18) + RUMBLE(0.2, 90)),
  VORTEX(*LEAN, on=bm, r=0.4, gain=0.3, rift=32, who=0) + NUM("witek", *LEAN, follow=0) + hit((LEAN[0], 9.0, LEAN[1] - 2), bm, 6, k=0.1)
  + [V("embers", count=120, box=[14, 2, 2], centre=[0, 10.4, -4.5], color="#ffe08a", size=0.1, speed=-0.05, on=bm + 2), snow_up(LEAN[0], LEAN[1], 260)],
  BACK(32, "panic", walk=0.2), [("grzmot", bm, 0), ("bum", bm, -2), ("swisz", bm + 3, -4), ("chrapanie", bm + 16, -6)], hands=HANDS(6.0), still=True)
# ================================================================ 17. „Nie śpij! Jeszcze dziesięć sekund!”
IQ = (LEAN[0] + 2.5, LEAN[1] + 0.6)
cu = c(17); t1, t2 = L(c(17, 2), cu), L(c(17, 3), cu)
S("niespij", cu, "f", [Ig(*IQ, "scream", yaw=-30, clips=[("stomp", t1 - 2), ("stomp", t2 - 2)], talk=[[t1, 200]], look=[-0.06, -0.06], life=0.3, **MUG)],
  iC(*IQ, side=-1.2, dist=6.4, push=0.06, shake=SH(t1, 0.6, 8) + SH(t2, 0.6, 8)),
  VORTEX(*LEAN, on=-30, ground=True, rift=32, beam=False, who=None) + [aura(LEAN[0], LEAN[1], r=1.3, h=5.0, gain=0.22, y=2.2)] + NUM("iga", *IQ) + [V("shockwave", pos=[IQ[0], 0.15, IQ[1]], size=4.5, on=f, life=14, pal="blue", dome=False, tilt=[0, 0, 0]) for f in (t1, t2)]
  + [V("flare", pos=[IQ[0] + 0.6, 6.2, IQ[1] - 0.6], size=1.0, color="#ff4a4a", lit=[{"f": 0, "v": 0.35}])],
  [], [("stuk", t1, 0), ("stuk", t2, 0), ("wiatr", 0, -6)], hands=HANDS(3.0, 1.0, 0, 60))
cu = c(17, 4)
S("dziesiec", cu, "f", [Ig(*IQ, "scream", yaw=-30, faces=[(c(17, 6), "angryTalk")], talk=[[0, 200]], clips=[("flail", 0)], look=[-0.04, -0.08], **MUG)],
  iC(*IQ, side=-1.0, dist=5.6, ty=3.3, push=0.06), VORTEX(*LEAN, on=-30, ground=False, rift=32, beam=False) + NUM("iga", *IQ),
  [], [("clock_tick", 0, -2)], hands=HANDS(1.0))
# ================================================================ 18. otwieram oczy: 2026 ×2
cu = c(18); n18 = dur(cu, c(18, 2))
S("otwieram", cu, "f", [Wk(*LEAN, "eyesClosedTalk", yaw=0, rise=[{"f": 0, "v": 2.2}, {"f": n18, "v": 0}], faces=[(c(18, 1), "hollowShock")], blink=False, life=0.3)],
  wC(*LEAN, side=0.8, dist=7.0, ty=3.6, h=3.7, push=0.04), VORTEX(*LEAN, on=-30, ground=True, rift=32, beam=False, who=0, wy=1.0) + NUM("witek", *LEAN, follow=0),
  [], [("lup", n18 - 2, -6)], hands=HANDS(1.0))
cu = c(18, 2); dz = L(c(18, 10), cu)
S("razyDwa", cu, "f", [Wk(*LEAN, "hollowShock", yaw=0, look=[0.0, -0.07], faces=[(c(18, 10), "awe")], life=0.3)],
  cam([LEAN[0] + 0.1, 3.0, LEAN[1]], [LEAN[0] + 0.6, 2.4, LEAN[1] + 6.4], push=0.04, fov=52),
  VORTEX(*LEAN, on=-30, ground=True, rift=32, beam=False) + NUM("witek", *LEAN, extra=[{"f": dz, "t": "×2"}], size=1.1) + [V("flash", on=dz, life=4, k=0.12, color="#ff9a9a")],
  [], [("dzyn", dz, 0), ("puls", dz + 4, -2)], hands=HANDS(1.0), energy=False)
# ================================================================ 19. to nie talent: już raz tu zasnąłem
cu = c(19); n19 = dur(cu, c(19, 4))
S("wspomnienie", cu, "w", [Wk(-2.4, TZ + 9.0, "blank", yaw=30, look=[0.04, 0.04]), Ig(1.2, TZ + 8.2, "eyesClosedTalk", yaw=-20, clips=[("doze", 0)], blink=False)],
  cam([-0.6, 2.6, TZ + 8.6], [-0.2, 3.2, TZ + 17.5], push=0.06, fov=50),
  [FALLMUG((0.6, 3.0, TZ + 8.8), (0.4, 0.4, TZ + 9.6), 4, 14), V("flash", on=0, life=6, k=0.3, color="#d8b0ff"), V("embers", count=60, box=[1, 0.4, 1], centre=[0.4, 0.3, TZ + 9.6], color="#7a4a2a", size=0.08, speed=0.02, on=14)],
  [], [("transition", 0, -4), ("plask", 14, -2)], hands=HANDS(6.0), still=True)
cu = c(19, 4)
S("zasnalem", cu, "f", [Wk(*LEAN, "hollowShock", yaw=10, clips=[("shrugOut", 2)], faces=[(c(19, 7), "scream")], look=[0.0, -0.02])],
  wC(*LEAN, side=-1.0, dist=5.6, push=0.07, shake=SH(4, 0.6, 10)),
  VORTEX(*LEAN, on=-30, ground=True, rift=32, beam=False) + NUM("witek", *LEAN, extra=[{"f": 0, "t": "×2"}])
  + [V("debris", pos=[LEAN[0], 5.5, LEAN[1] + 1], n=50, power=0.25, size=0.2, colors=["#c07aff", "#e8c8ff"], on=4, spread=1, g=0.01), V("flash", on=4, life=5, k=0.15, color="#e0c0ff")],
  [], [("trzask", 4, -2), ("plask", 0, -6)], hands=HANDS(1.0))
# ================================================================ 20. trzy, dwa, jeden, północ
cu = c(20); n20 = dur(cu, c(20, 3))
S("odliczanie", cu, "n", [], clockC(dist=18.0, side=-10.0, h=-6.0, push=0.08),
  [V("flare", pos=list(CLK), size=5, color="#ffd070", lit=[{"f": 0, "v": 0.3}, {"f": n20 - 2, "v": 0.3}, {"f": n20 + 2, "v": 0.9}])],
  [crowd([-10, -40, 10, -31], 14, "stunned", 33, walk=0.0, facing=180)], [("clock_tick", 0, 0), ("bim", n20, 0)], hands=HANDS(1.0, 0.0, 0, n20), still=True)
cu = c(20, 3); pn = 0
S("polnoc", cu, "z", [Wk(WX, WZ, "bigHappy", yaw=10, clips=[("armsUp", 0), ("stomp", 18)], faces=[(c(20, 6), "laugh")], look=[0.0, -0.04]), Ig(IX, IZ, "softSmile", yaw=-15, faces=[(c(20, 6), "happyArcs")], **MUG)],
  cam([0.4, 3.6, -4.6], [0.2, 3.6, 10.4], push=0.05, drift=0, fov=50, shake=SH(2, 0.6, 12)),
  NUM("witek", WX, WZ) + NUM("iga", IX, IZ) + FW((-10, 28, -52), 2, "gold", 9) + FW((9, 32, -56), 10, "blue", 8) + FW((0, 36, -60), 22, "red", 9)
  + [V("flare", pos=[WX + 0.4, 0.4, WZ + 0.6], size=0.8, color="#c07aff", lit=[{"f": 0, "v": 0.55}])],
  BACK(34, "cheer", cheer=1.0) + SIDES(34, "cheer", cheer=1.0), [("bim", 0, -2), ("bum", 2, -4), ("bum", 10, -6), ("bum", 22, -6), ("okrzyk_hej", 6, -8), ("oklaski", 12, -10)], hands=HANDS(0.0), still=True)
# ================================================================ 21. a czemu dłoń Igi czekała?
cu = c(21)
S("zaraz", cu, "z", [Wk(WX, WZ, "hollowShock", yaw=30, clips=[("armsUp", -20)], faces=[(c(21, 2), "deadpan")], look=[0.06, 0.02], life=0.3)],
  wC(side=1.2, dist=6.6, ty=2.7, h=3.0, push=0.06), NUM("witek", WX, WZ) + [V("flare", pos=[WX + 0.6, 0.4, WZ + 0.6], size=0.8, color="#c07aff", lit=[{"f": 0, "v": 0.55}])],
  BACK(35, "cheer", cheer=0.6), [("bim", 10, -8)], hands=HANDS(0.0))
cu = c(21, 8)
S("powtorka", cu, "w", [Wk(*LEAN, "eyesClosedTalk", yaw=30, clips=[("doze", 0)], blink=False, life=0.2), Ig(*IP, "blank", yaw=-60, clips=[("reachForward", 0)], look=[0.0, -0.04])],
  cam([LEAN[0] + 1.6, 2.8, LEAN[1] - 0.2], [LEAN[0] + 2.0, 3.4, LEAN[1] + 11.2], push=0.04, fov=50),
  [FALLMUG((LEAN[0] + 0.9, 2.5, LEAN[1] + 0.6), (IP[0] - 0.4, 2.3, IP[1] + 0.8), 8, 20), V("flash", on=0, life=6, k=0.3, color="#d8b0ff"),
   V("drain", **{"from": [LEAN[0] + 0.6, 0.6, LEAN[1] + 0.6], "to": [IP[0], 2.6, IP[1] + 0.6]}, n=40, pal="violet", size=0.14, area=0.3, swirl=0.4, speed=0.6, on=0)],
  [], [("transition", 0, -4), ("whoosh_air", 8, -6), ("pac", 20, -2)], hands=HANDS(6.0), energy=False, still=True)
# ================================================================ 22. ona też powtarzała ten rok
cu = c(22)
S("onaTez", cu, "z", [Ig(IX, IZ, "blank", yaw=-10, faces=[(c(22, 1), "awe")], look=[0.0, -0.06], **MUG)],
  cam([IX, 3.4, IZ], [IX - 0.8, 3.2, IZ + 6.6], to=[IX - 0.6, 4.0, IZ + 6.4], tto=[IX, 4.2, IZ], fov=48),
  NUM("iga", IX, IZ) + [V("gwiazda", path=[[WX, 0.6, WZ], [IX + 0.8, 7.4, IZ]], size=0.5, on=0, life=24) if False else V("drain", **{"from": [WX, 0.6, WZ + 0.4], "to": [IX + 1.2, 6.6, IZ]}, n=50, pal="violet", size=0.16, area=0.4, swirl=0.6, speed=0.7, on=0)],
  BACK(36, "stunned", walk=0.2), [("riser", 0, -6)], hands=HANDS(0.0), energy=False)
cu = c(22, 2); bb = L(c(22, 3), cu)
S("tenRok", cu, "z", [Ig(IX, IZ, "awe", yaw=-15, faces=[(c(22, 4), "hollowShock")], look=[0.0, -0.08], clips=[("handUpQuick", bb + 4)], **MUG), Wk(WX, WZ, "hollowShock", yaw=40, faces=[(c(22, 4), "awe")], look=[0.06, -0.04])],
  cam([0.0, 4.6, -4.6], [0.6, 2.2, 6.8], push=0.08, fov=54, shake=SH(bb, 1.2, 20)),
  NUM("iga", IX, IZ, keys=[{"f": 0, "t": "2026"}, {"f": bb + 8, "t": "2027"}], extra=[{"f": 0, "t": "×2"}, {"f": bb + 8, "t": ""}], size=1.1, col="#ffffff")
  + NUM("witek", WX, WZ, keys=[{"f": 0, "t": "2026"}, {"f": bb + 8, "t": "2027"}], col="#ffe08a")
  + [aura(IX, IZ, on=0, r=1.6, h=5.6, gain=0.35, off=bb + 6), V("flare", pos=[IX + 0.5, 6.6, IZ], size=2.2, color="#c07aff", lit=[{"f": 0, "v": 0.5}, {"f": bb, "v": 0.8}, {"f": bb + 6, "v": 0}])]
  + hit((IX, 6.4, IZ), bb + 6, 22, pal="gold", flash="#ffe0a0", k=0.22) + [V("debris", pos=[IX, 6.4, IZ], n=70, power=0.35, size=0.22, colors=["#ffd24a", "#ffffff", "#ffb020"], on=bb + 6, spread=1, g=0.012)]
  + FW((-8, 30, -52), bb + 10, "gold", 10) + FW((8, 34, -56), bb + 14, "gold", 10),
  BACK(37, "cheer", cheer=0.8) + SIDES(37, "cheer", cheer=0.8), [("dzyn", 2, -4), ("riser_burst", bb + 6, -4), ("bum", bb + 6, 0), ("grzmot", bb + 7, -4), ("bim", bb + 8, 0), ("oklaski", bb + 14, -10)], hands=HANDS(0.0), still=True)
# ================================================================ 23. „Pewnie zasnęłam specjalnie, przecież kubek mamy jeden.”
cu = c(23)
S("specjalnie", cu, "z", [Ig(IX, IZ, "softSmile", yaw=-10, clips=[("nod", L(c(23, 3), cu))], faces=[(c(23, 4), "happyArcs")], talk=[[L(c(23, 2), cu), 200]], look=[-0.05, 0.0], life=0.4, **MUG)],
  iC(side=1.2, dist=6.4, push=0.06), NUM("iga", IX, IZ, keys=[{"f": 0, "t": "2027"}], col="#ffe08a") + [STEAM((IX - 0.75, 3.2, IZ + 0.6), 0)],
  BACK(38, "cheer", cheer=0.3), [("pop_b", 4, -8)], hands=HANDS(0.0))
cu = c(23, 5); n23 = len(W) - 1
S("jeden", cu, "z", [Wk(WX, WZ, "softSmile", yaw=25, clips=[("heart", 4)], faces=[(c(23, 8), "happyArcs")], look=[0.05, 0.0], emote=False), Ig(IX, IZ, "happyArcs", yaw=-20, talk=[[0, L(c(23, 8), cu) + 12]], emote=False, **MUG)],
  cam([0.45, 3.2, -4.4], [0.3, 3.4, 8.6], push=0.08, drift=0.3, fov=48),
  NUM("witek", WX, WZ, keys=[{"f": 0, "t": "2027"}], col="#ffe08a") + NUM("iga", IX, IZ, keys=[{"f": 0, "t": "2027"}], col="#ffe08a") + [STEAM((IX - 0.75, 3.2, IZ + 0.6), 0)]
  + FW((-2, 32, -60), L(c(23, 8), cu) + 6, "gold", 10),
  BACK(39, "cheer", cheer=0.4) + SIDES(39, "cheer", cheer=0.3), [("bum", L(c(23, 8), cu) + 6, -8), ("plum", 4, -10)], hands=HANDS(0.0), still=True)

# ================================================================ ścieżki: punkty rozłożone równo na całe ujęcie
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 45
    d = nxt - fr(s["cue"])
    for a in s["actors"]:
        pth = a.get("path")
        if pth and not isinstance(pth[0], dict):
            n = len(pth); a["path"] = [{"f": round((d - 2) * k / (n - 1)), "pos": list(q)} for k, q in enumerate(pth)]
            a["pos"] = list(pth[0])
# ================================================================ żywe twarze: druga mina w dłuższych ujęciach
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

story = {"audio": "audio/polnoc.wav", "width": 720, "height": 1280, "names": ["Iga", "Iga,", "Igi", "Igi,"], "sfx": ["BUM"], "endHoldFrames": 45, "shots": shots,
         "music": [{"cue": 0, "mood": "napiecie"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć -> story.json; średnio {W[-1]['end'] / len(shots):.2f} s, {len(shots) / W[-1]['end'] * 60:.0f} cięć/min")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 45
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
