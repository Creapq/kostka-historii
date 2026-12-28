"""story.json dla „Kac puka przed sylwestrem. Mój zasłonił słońce” (zgłoszenie #61, tuż przed sylwestrem 2026).
usage: python3 projects/kac/make_story.py (z folderu studio), potem npx tsx scripts/build-video.ts projects/kac, python3 projects/kac/dzwiek.py
Miejsce: nowy set `zimowaUlica` (słoneczny zimowy poranek, ulica kolorowych domków w śniegu, drzwi od frontu, latarnie, girlandy).
Zasada w obrazie: każdy ma swojego Kaca w szlafroku w kratę, a jego wzrost pokazuje, ile kto wypił: Kac Zbyszka jak kot,
Kac Heńka wystaje ponad dachy, Kac Marka jest jeszcze większy. Efekty: zielone fale (shockwave), aury, promienie, błyski."""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(_l.split())
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _S[n - 1] + k
shots = []

# ---------------------------------------------------------------- miejsca na ulicy
M = (-8.6, -5.0)        # Marek (1.0), przed swoimi drzwiami (dom z = -4, front x = -12.6)
MD = (-11.0, -4.0)      # Marek w progu
Z = (-10.2, -12.0)      # Zbyszek (0.86) przy swoich drzwiach (dom z = -14)
KZ = (-7.6, -12.9)      # Kac Zbyszka (0.3)
H = (0.5, -13.0)        # Heniek (1.12) na środku ulicy
H2 = (4.6, -7.0)        # Heniek później, z boku
KH = (7.0, -30.0)       # Kac Heńka (3.2)
KM0 = (-3.0, -24.0)     # Kac Marka (4.2) na początku
KM = (-1.5, -16.0)      # Kac Marka po kroku
KL = (-6.4, -7.8)       # drugi Kac (0.5) po wyskoku z kieszeni
KZ2 = (-3.6, -8.6)      # Kac Zbyszka obok drugiego Kaca
FACE = {"marek": 4.6, "marekB": 4.6, "zbyszek": 3.95, "heniek": 5.15, "kacMarka": 19.3, "kacHenka": 14.7, "kacMaly": 2.3, "kacZbyszka": 1.38}
SC = {"marek": 1, "marekB": 1, "zbyszek": 0.86, "heniek": 1.12, "kacMarka": 4.2, "kacHenka": 3.2, "kacMaly": 0.5, "kacZbyszka": 0.3}
POCKET = (KM[0] - 2.6, 10.2, KM[1] + 2.3)    # kieszeń szlafroka olbrzyma
DOORZ = -14.0           # drzwi Zbyszka (zawias przy z = -15)

# ---------------------------------------------------------------- aktorzy i kamera
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "softSmile": "dotSmile",
        "brave": "coolSmirk", "coolSmirk": "brave", "sad": "worried", "grittedAngry": "scream", "disgust": "grittedAngry", "awe": "bigHappy"}
def A(ch, p, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": list(p), "yaw": yaw, "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": q[0], "word": q[2]} if len(q) == 3 else {"clip": q[0], "at": q[1]}) for q in clips]
    a.update(kw); return a
Mk = lambda p=M, face="neutralTalk", cuke=True, **k: A("marek" if cuke else "marekB", p, k.pop("yaw", 25), face, **k)
Zb = lambda p=Z, face="softSmile", **k: A("zbyszek", p, k.pop("yaw", 60), face, **k)
He = lambda p=H, face="eyesClosedTalk", **k: A("heniek", p, k.pop("yaw", -10), face, **k)
Km = lambda p=KM, face="deadpan", **k: A("kacMarka", p, k.pop("yaw", 10), face, **k)
Kh = lambda p=KH, face="blank", **k: A("kacHenka", p, k.pop("yaw", -15), face, **k)
Kl = lambda p=KL, face="angryFrown", **k: A("kacMaly", p, k.pop("yaw", 20), face, **k)
Kz = lambda p=KZ, face="dotSmile", **k: A("kacZbyszka", p, k.pop("yaw", 40), face, **k)

def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.6, tto=None):
    t = list(target); p0 = list(frm); near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": list(tto) if tto else t, "ease": "linear" if not tto else "easeInOutSine"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def close(who, p, side=1.2, dist=None, up=0.3, ty=None, **kw):
    """zbliżenie twarzy: odległość i wysokość rosną ze skalą postaci; side w bok (x), kamera przed postacią (+z)"""
    s = SC[who]; f = FACE[who] if ty is None else ty
    d = (8.0 * s if s >= 0.8 else 6.0 * s + 2.2) if dist is None else dist
    return cam([p[0], f - 0.15 * s, p[1]], [p[0] + side * max(s, 0.6), f + up * s, p[1] + d], push=kw.pop("push", 0.07), **kw)
SH = lambda f=0, a=0.8, n=12: [{"f0": f, "f1": f + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda a=0.2, n=240: [{"f0": 0, "f1": n, "ampDeg": [a, a], "mode": "random", "decay": 1}]

# ---------------------------------------------------------------- efekty
def V(type, **k): return {"type": type, **k}
def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def props(*items): return V("props", items=[dict(i) for i in items])
GCOL = {"green": "#9aff6a", "gold": "#ffc070", "pink": "#ff9ad8", "blue": "#a8d8ff", "red": "#ff7a5a"}
def aura(p, on=-999, r=2.0, h=7.0, gain=0.9, pal="green", y=0, **k): return V("aura", pos=[p[0], y, p[1]], r=r, h=h, pal=pal, on=on, gain=round(gain * 0.55, 3), front=0.08, **k)
def wave(p, f, size, pal="green", y=0.2, life=22):
    """płaska zielona fala po ulicy"""
    return V("shockwave", pos=[p[0], y, p[1]], size=size, on=f, life=life, pal=pal, dome=False, tilt=[0, 0, 0])
def hit(p3, f, size, pal="green", k=0.12, flash=True):
    out = [V("shockwave", pos=list(p3), size=size, on=f, life=22, pal=pal, tilt=[0, 0, 0]),
           V("flare", pos=list(p3), size=size * 0.45, color=GCOL[pal], lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 0.6}, {"f": f + 12, "v": 0, "ease": "easeOutCubic"}])]
    if flash: out.append(V("flash", on=f + 1, life=5, k=k, color={"green": "#e0ffd0", "gold": "#fff0c0", "pink": "#ffe0f0"}.get(pal, "#ffffff")))
    return out
def snowpuff(p3, f, n=80, size=0.14): return V("debris", pos=list(p3), n=n, power=0.35, size=size, colors=["#ffffff", "#f0f6ff", "#ffffff"], on=f, spread=1, g=0.012, float=False)
def roofsnow(x, z, f, n=120): return V("debris", pos=[x, 13.5, z], n=n, power=0.2, size=0.16, colors=["#ffffff", "#eef4ff"], on=f, spread=1, g=0.016, float=False)
def beam(p, top=60, on=0, r=0.6, gain=2.2, pal="green", y0=0.3): return V("beam", **{"from": [p[0], top, p[1] - 2], "to": [p[0], y0, p[1]]}, r=r, pal=pal, on=on, grow=8, gain=gain)
def snow(cx=-3, cz=-10, n=260, size=0.08): return V("snow", count=n, box=[34, 18, 30], centre=[cx, 9, cz], size=size, speed=0.05, wind=0.0)
def glowcloud(p3, f, size=3.0): return V("steam", pos=list(p3), count=10, spread=0.9, rise=1.6, size=size, period=30, opacity=0.65, color="#a8ff7a", at=f)
def pocketfx(f0=0, step=14, n=6, k=0.6):
    """puk, puk z kieszeni: zielone światło i małe płaskie fale co `step` klatek"""
    out = [V("flare", pos=[POCKET[0], POCKET[1], POCKET[2] + 0.6], size=1.6, color="#9aff6a", lit=[{"f": f0, "v": 0.2}] + [x for i in range(n) for x in ({"f": f0 + i * step, "v": k}, {"f": f0 + i * step + 6, "v": 0.2})])]
    out += [V("shockwave", pos=[POCKET[0], POCKET[1], POCKET[2] + 0.5], size=1.6, on=f0 + i * step, life=10, pal="green", tilt=[math.pi / 2, 0, 0]) for i in range(n)]
    return out
# drzwi Zbyszka: skrzydło na zawiasie (z = -15), złote światło w otworze, napis SYLWESTER nad drzwiami
def DOOR(open0=85.0, open1=None, f0=0, f1=12, light=1.0):
    leaf = box([-12.28, 1.95, DOORZ], [0.18, 3.7, 1.9], "#2f8a5a", pivot=[-12.28, 1.95, DOORZ - 0.95], rotY=open0)
    knob = sph([-12.1, 1.9, DOORZ + 0.65], 0.13, "#ffd24a", pivot=[-12.28, 1.95, DOORZ - 0.95], rotY=open0)
    if open1 is not None:
        for q in (leaf, knob): q.update(rotY1=open1, f0=f0, f1=f1)
    its = [leaf, knob]
    if light > 0: its.append(box([-12.42, 1.95, DOORZ], [0.04, 3.6, 1.8], "#ffd890", glow=light))
    return props(*its)
def DOORLIGHT(k=0.8, keys=None):
    return V("flare", pos=[-11.6, 2.0, DOORZ + 0.3], size=2.6, color="#ffcf70", lit=keys or [{"f": 0, "v": k}])
SIGN = lambda: [V("counter", pos=[-12.2, 4.75, DOORZ + 0.2], size=0.42, keys=[{"f": 0, "t": "SYLWESTER"}], color="#ffd24a", gain=1.3)]
def CONFETTI(on=0, n=70): return V("embers", count=n, box=[1.8, 3.2, 2.2], centre=[-11.4, 2.2, DOORZ + 0.4], color="#ff7ac8", size=0.09, speed=0.03, on=on)

def crowd(area, n, mood="calm", seed=1, facing=0, **kw): return {"palette": ["fire", "water"][seed % 2], "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "mood": mood, **kw}
def WALKERS(seed, mood="calm", n=6, walk=0.5):
    return [crowd([6.5, -46, 10.8, -4], n, mood, seed, walk=walk, walkDir=0, bothWays=True), crowd([-6, -52, 6, -40], 4, mood, seed + 7, walk=walk, walkDir=90, bothWays=True)]
def WATCH(seed, mood="stunned", n=5, facing=-40):
    return [crowd([6.8, -24, 10.8, -4], n, mood, seed, walk=0.0, facing=facing), crowd([-6, -52, 6, -42], 4, mood, seed + 7, walk=0.0, facing=0)]

CIEN = {"lights": {"hemi": {"sky": "#8a9ac8", "ground": "#6a6a80", "intensity": 0.55}, "key": {"color": "#a8b8e0", "intensity": 0.45, "from": [-0.55, 0.55, 0.7], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 0.95, "bloom": {"strength": 0.25, "radius": 0.75, "threshold": 0.9}, "ao": {"radius": 1.4, "intensity": 0.9},
                 "grade": {"saturation": 0.95, "contrast": 1.05, "lift": [0, 0, 0], "gain": [0.92, 0.96, 1.08], "gamma": 1, "vignette": 0.45}}}
GIANTS_AT = lambda *g: g

# ---------------------------------------------------------------- ujęcie
def S(id, cue, actors, camera, vfx=(), crowds=(), sfx=(), still=False, vivid=1.0, shade=False, door=True, snowfx=True, **over):
    if still: camera["punch"] = [{"f": 0, "z": 1}]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, "set": "zimowaUlica", "setParams": {}, "look": "SUNNY_TOY", "vivid": vivid,
         "shadow": {"focus": [-3, 0, -12], "extent": 34}, "actors": actors, "camera": camera}
    if shade: s["lookOverrides"] = json.loads(json.dumps(CIEN))
    fx = ([door] if isinstance(door, dict) else [DOOR(85)] if door else []) + list(vfx)
    if snowfx: fx.append(snow())
    s["vfx"] = fx
    if crowds: s["crowds"] = list(crowds)
    ex = [({"type": q[0], "at": q[1], "gain": q[2]} if isinstance(q[1], int) else {"type": q[0], "word": q[1][1], "gain": q[2]}) for q in sfx]
    if any(k.get("f") == -1 for k in camera.get("keys", [])): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"; s.update(over); shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)
def dur(cue, nxt): return fr(nxt) - fr(cue)

# ================================================================ 1. kac puka do ciebie osobiście: kapeć olbrzyma wali przed progiem
cu = c(1); st = 3
S("lup", cu, [Mk((-9.4, -4.4), "scream", yaw=35, clips=[("earsCover", 2)], faces=[(c(1, 5), "grittedAngry")], emote=False, look=[0.04, -0.06]),
              Km(KM, "angryFrown", yaw=20, clips=[("stomp", 0)], emote=False)],
  cam([-6.0, 8.0, -14.0], [-8.6, 2.9, 2.6], push=0.05, fov=62, shake=SH(st, 1.1, 16) + RUMBLE(0.14, 90)),
  [wave(KM, st, 22), snowpuff((KM[0] + 2, 0.5, KM[1] + 3), st, 120), roofsnow(-12, -4, st + 2), roofsnow(-12, -14, st + 4), V("flash", on=st + 1, life=5, k=0.1, color="#e0ffd0")]
  + pocketfx(10, 16, 3, 0.4),
  WATCH(1, "panic"), [("lup", 0, 0), ("bum", st, -3), ("aura", 0, -4), ("plask", st + 6, -8), ("stuk", 18, -10), ("stuk", 26, -10)], still=True)
cu = c(1, 8); gr = L(c(1, 13), cu)
S("rosnie", cu, [Km(KM0, "grittedAngry", yaw=15, clips=[("armsUp", gr - 4)], emote=False), Mk(MD, "grittedAngry", yaw=60, clips=[("earsCover", 0)], emote=False)],
  cam([-4.0, 9.0, -20.0], [-6.2, 2.0, 6.2], tto=[-3.0, 20.0, -24.0], to=[-6.0, 1.6, 5.6], fov=62, shake=SH(gr, 0.9, 14)),
  [aura(KM0, on=gr - 6, r=7, h=30, gain=1.2), beam(KM0, on=gr - 2, r=1.4, gain=2.4), V("shockwave", pos=[KM0[0], 40, KM0[1] - 6], size=26, on=gr, life=26, pal="green", tilt=[0, 0, 0])]
  + hit((KM0[0], 22, KM0[1]), gr, 10, k=0.14) + [roofsnow(-12, -24, gr, 100)],
  WATCH(2, "panic"), [("dudnienie", 0, -4), ("riser", gr, -4), ("promien", gr - 2, -4), ("bum", gr, -2)], still=True)
# ================================================================ 2. Zbyszek: „Tylko jedno” i Kac jak kot
cu = c(2)
S("zbyszek", cu, [Zb(face="softSmile", clips=[("shrugOut", 6)], talk=[[L(c(2, 2), cu), L(c(2, 4), cu) + 6]], faces=[(c(2, 2), "dotSmile")], look=[0.04, 0.0]), Kz(face="dotSmile", yaw=60)],
  close("zbyszek", Z, side=1.4, dist=7.6, ty=3.5, push=0.08),
  SIGN() + [DOORLIGHT(0.6), CONFETTI(0, 40)], WALKERS(3), [("transition", 0, -6), ("pop_b", 6, -8)])
cu = c(2, 4); kn = 4
S("puka", cu, [Zb(face="dotSmile", yaw=40, look=[0.0, 0.06]), Kz(face="smug", yaw=70, clips=[("handUpQuick", kn), ("handUpQuick", kn + 14)], faces=[(c(2, 9), "happyArcs")])],
  cam([KZ[0] - 0.6, 1.3, KZ[1]], [KZ[0] + 2.4, 1.6, KZ[1] + 5.0], push=0.06, fov=50),
  [wave((KZ[0] - 1.0, KZ[1]), kn + 4, 1.2), wave((KZ[0] - 1.0, KZ[1]), kn + 18, 1.2), V("flare", pos=[KZ[0] - 1.1, 0.6, KZ[1] + 0.3], size=0.5, color="#9aff6a", lit=[{"f": kn + 3, "v": 0.6}, {"f": kn + 10, "v": 0}])] + SIGN(),
  WALKERS(4), [("stuk", kn + 4, -6), ("stuk", kn + 18, -6), ("dzyn", kn + 26, -10)], still=True)
cu = c(2, 9)
S("kot", cu, [Kz(face="happyArcs", yaw=30, clips=[("wave", 2)], look=[0.0, -0.04])],
  close("kacZbyszka", KZ, side=0.5, dist=3.2, up=1.0, push=0.05),
  [V("flare", pos=[KZ[0], 2.4, KZ[1] - 0.4], size=0.6, color="#9aff6a", lit=[{"f": 0, "v": 0.4}])], WALKERS(5), [("pop_soft_in", 2, -6), ("miau", 10, -12)])
# ================================================================ 3. Łup! Kac Heńka nad dachem
cu = c(3); st = 2
S("lup2", cu, [Kh(face="hollowShock", clips=[("stomp", 0)], emote=False), He(face="eyesClosedTalk", yaw=-20, life=1.2)],
  cam([KH[0] - 1, 3.0, KH[1] + 4], [-1.5, 2.0, 2.0], whip=-6, push=0.04, fov=58, shake=SH(st, 1.2, 14)),
  [wave(KH, st, 20), snowpuff((KH[0], 0.5, KH[1] + 4), st, 140), roofsnow(17, -24, st), roofsnow(-12, -34, st + 3)] + hit((KH[0], 3, KH[1] + 3), st, 6, flash=False),
  WATCH(6, "panic"), [("lup", st, 0), ("trzask", st + 3, -6), ("bum", st, -4)], still=True)
cu = c(3, 1)
S("henka", cu, [Kh(face="blank", faces=[(c(3, 4), "yawn")], look=[0.0, 0.05], emote=False), He(face="eyesClosedTalk", life=1.2)],
  cam([KH[0], 5.0, KH[1]], [0.5, 3.0, 4.0], to=[0.8, 3.2, 3.4], tto=[KH[0], FACE["kacHenka"], KH[1]], fov=56),
  [aura(KH, r=5, h=22, gain=0.7)], WATCH(7, "stunned"), [("dudnienie", 0, -6), ("ziew", 18, -6)], still=True)
cu = c(3, 5)
S("wesele", cu, [He(face="eyesClosedTalk", yaw=-5, faces=[(c(3, 8), "dotSmile")], clips=[("doze", 0)], life=1.3)],
  close("heniek", H, side=-1.3, push=0.07),
  [aura(KH, r=5, h=22, gain=0.6)], WALKERS(8), [("boing", 8, -6), ("brzuch", 24, -10)])
# ================================================================ 4. to było wesele czy wojna?
cu = c(4)
S("wojna", cu, [Mk(face="hollowShock", yaw=10, look=[0.03, -0.09], faces=[(c(4, 1), "awe")], emote=False)],
  close("marek", M, side=1.2, up=-0.4, push=0.07), [], WATCH(9, "stunned"), [("pop_c", 3, -8)])
cu = c(4, 2); hp = L(c(4, 6), cu)
S("czka", cu, [He(H, "dotSmile", yaw=10, clips=[("capDown", 4)], life=1.2), Kh(face="nervous", clips=[("armsUp", hp - 2)], emote=False)],
  cam([3.5, 7.0, -21.0], [-3.2, 3.2, -1.0], push=0.06, fov=56),
  [glowcloud((KH[0], FACE["kacHenka"] - 0.5, KH[1] + 3.5), hp, 4.5), roofsnow(17, -34, hp + 2, 150), roofsnow(17, -24, hp + 4, 120)] + hit((KH[0], FACE["kacHenka"], KH[1] + 3), hp, 6, flash=False),
  WATCH(10, "stunned"), [("bek", hp, 0), ("psss", hp + 4, -6)], still=True)
# ================================================================ 5. A mój jest taki, że Heńkowy sięga mu do pachy
cu = c(5); bm = L(c(5, 3), cu)
S("moj", cu, [Km(KM0, "deadpan", yaw=15, path=[[-5.0, -25.0], list(KM0)], clips=[("walk", 0)], emote=False), Kh((KH[0] + 1.5, KH[1] - 1), "worried", yaw=-40, path=[list(KH), [KH[0] + 1.5, KH[1] - 1]], clips=[("walk", 0)], emote=False)],
  cam([1.0, 14.0, -26.0], [-0.5, 3.0, 12.0], push=0.06, fov=62, shake=SH(bm, 0.7, 12)),
  [aura(KM0, on=bm - 4, r=7, h=32, gain=1.3), beam(KM0, on=bm, r=1.6, gain=2.6), V("shockwave", pos=[KM0[0], 46, KM0[1] - 8], size=30, on=bm + 2, life=30, pal="green", tilt=[0, 0, 0])] + hit((KM0[0], 20, KM0[1]), bm, 10),
  WATCH(11, "panic"), [("riser_burst", bm, -4), ("bum", bm, 0), ("kroki", 0, -6)], still=True)
cu = c(5, 4)
S("pacha", cu, [Km(KM0, "deadpan", yaw=-20, look=[0.05, 0.08], emote=False), Kh((KH[0] + 1.5, KH[1] - 1), "worried", yaw=-50, look=[-0.05, -0.06], emote=False)],
  cam([2.0, 14.0, -27.0], [6.0, 5.0, 20.0], push=0.05, fov=56, tto=[1.0, 16.5, -26.0]),
  [aura(KM0, r=7, h=32, gain=1.0)], WATCH(12, "stunned"), [("dudnienie", 0, -8), ("pop_b", 20, -8)], still=True)
# ================================================================ 6. obiecałem Zbyszkowi skończyć na jednym
cu = c(6)
S("obiecalem", cu, [Zb(face="deadpan", yaw=70, clips=[("pointUp", 6)], faces=[(c(6, 5), "angryFrown")], look=[0.05, 0.0])],
  cam([-10.6, 3.6, -12.4], [-6.0, 3.9, -4.6], push=0.07, fov=50),
  SIGN() + [DOORLIGHT(0.9), CONFETTI(0, 90)], WALKERS(13), [("stuk", 8, -6), ("stuk", 14, -6), ("whoosh_quick", 4, -10)], still=True)
cu = c(6, 7)
S("sylwester", cu, [Mk(face="nervous", yaw=-30, faces=[(c(6, 10), "worried")], look=[-0.05, 0.02], life=0.6)],
  close("marek", M, side=-1.3, push=0.06),
  [V("flare", pos=[M[0] - 1.8, 3.6, M[1] + 1.2], size=2.4, color="#ffcf70", lit=[{"f": 0, "v": 0.45}])], WALKERS(14), [("puls", 0, -10)])
# ================================================================ 7. przysięgam: „Jedno piwo, słowo honoru!”
cu = c(7)
S("przysiegam", cu, [Mk((-8.4, -6.8), "brave", yaw=-170, clips=[("heart", 6)]), Zb(face="deadpan", yaw=20, look=[0.04, 0.0])],
  cam([-8.6, 4.3, -6.8], [-6.0, 4.6, -16.8], push=0.06, fov=50),
  SIGN() + [DOORLIGHT(0.7)], WALKERS(15), [("whoosh_quick", 6, -8)], still=True)
cu = c(7, 6); fp = L(c(7, 7), cu)
S("honoru", cu, [Mk(face="brave", yaw=15, clips=[("heart", 0), ("fingerUp", 4)], faces=[(c(7, 8), "smug")], talk=[[0, 200]]), Km(KM0, "deadpan", yaw=10, faces=[(c(7, 8), "disgust")], emote=False)],
  cam([-6.8, 7.0, -12.0], [-9.2, 3.0, 3.6], push=0.05, fov=58, tto=[-6.0, 9.5, -14.0]),
  [aura(KM0, r=7, h=30, gain=0.7, on=fp)], WATCH(16, "stunned"), [("dzyn", 4, -6), ("bim", fp, -6), ("zgrzyt", fp + 26, -10)], still=True)
# ================================================================ 8. mój Kac robi krok i zasłania słońce
cu = c(8); ld = max(10, dur(cu, c(8, 6)) - 6)
S("krok", cu, [Km(KM, "angryFrown", yaw=10, path=[list(KM0), list(KM)], clips=[("walk", 0), ("stomp", ld - 4)], emote=False), Mk(face="scream", yaw=40, look=[0.04, -0.08], emote=False)],
  cam([-3.0, 12.0, -18.0], [-9.6, 2.2, 3.4], push=0.04, fov=62, shake=SH(ld, 1.1, 14)),
  [wave(KM, ld, 24), snowpuff((KM[0], 0.5, KM[1] + 4), ld, 140), roofsnow(-12, -14, ld + 2), V("flash", on=ld + 1, life=4, k=0.08, color="#e0ffd0")],
  WATCH(17, "panic"), [("krok", 6, -4), ("lup", ld, 0), ("dudnienie", ld, -6)], still=True)
cu = c(8, 6)
S("cien", cu, [Km(KM, "deadpan", yaw=10, emote=False), Mk(face="worried", yaw=20, emote=False), Zb(face="hollowShock", yaw=50, look=[0.04, -0.06]), He(H2, "hollowShock", yaw=-30, look=[-0.04, -0.06])],
  cam([-3.0, 9.0, -14.0], [6.0, 5.5, 14.0], push=0.05, fov=60),
  [aura(KM, r=7, h=32, gain=1.1), V("rift", pos=[-1.5, 70, -60], size=30, pal="green", on=-10, grow=20, tilt=1.35)] + SIGN(),
  WATCH(18, "stunned"), [("riser_fear", 0, -8), ("click", 10, -6), ("click", 18, -6), ("click", 26, -6)], shade=True, vivid=1.2, still=True)
# ================================================================ 9. Zbyszek przymyka drzwi
cu = c(9); n9 = dur(cu, c(9, 3))
S("przymyka", cu, [Zb(face="deadpan", yaw=60, look=[-0.04, -0.06], faces=[(c(9, 2), "angryFrown")], clips=[("capDown", 2)])],
  cam([-11.0, 3.4, -12.6], [-5.6, 3.8, -6.4], push=0.06, fov=50),
  SIGN() + [DOORLIGHT(keys=[{"f": 0, "v": 0.9}, {"f": n9, "v": 0.35}])], WATCH(19, "stunned"), [("zgrzyt", 2, -6)], shade=True, door=DOOR(85, 35, 0, n9 + 6, 0.7))
cu = c(9, 3)
S("bydlak", cu, [Zb(face="angryTalk", yaw=40, talk=[[0, 200]], faces=[(c(9, 7), "angryFrown")], clips=[("pointUp", 8)]), Kz(face="deadpan", yaw=50, clips=[("countFingers", 6)])],
  close("zbyszek", Z, side=1.6, dist=7.4, ty=3.4, push=0.06),
  SIGN() + [DOORLIGHT(0.3)], WATCH(20, "stunned"), [("pop_b", 8, -8)], shade=True, door=DOOR(35, light=0.35))
cu = c(9, 8)
S("wpusci", cu, [Mk(face="scream", yaw=-20, look=[-0.05, -0.02], faces=[(c(9, 10), "hollowShock")])],
  close("marek", M, side=-1.1, push=0.07, shake=SH(4, 0.5, 8)), [], WATCH(21, "stunned"), [("gasnie", 4, -6)], shade=True, door=DOOR(35, light=0.3))
# ================================================================ 10. pozbyć się go: ogórek!
cu = c(10)
S("pozbyc", cu, [Mk(face="nervous", yaw=10, clips=[("pockets", 4)], faces=[(c(10, 3), "brave")], look=[0.0, 0.0])],
  close("marek", M, side=1.4, push=0.07), [], WATCH(22, "stunned"), [("whoosh_quick", 4, -8)], shade=True, door=DOOR(35, light=0.3))
cu = c(10, 6); og = L(c(10, 11), cu)
S("ogorek", cu, [Mk(face="brave", cuke=False, yaw=10, clips=[("holdUp", og - 6)], faces=[(c(10, 11), "awe")], prop="cucumber")],
  cam([M[0] + 0.4, 5.4, M[1]], [M[0] + 1.2, 4.2, M[1] + 7.8], push=0.06, fov=50),
  [V("flare", pos=[M[0] - 0.9, 7.2, M[1] + 0.9], size=2.2, color="#ffe08a", lit=[{"f": og - 2, "v": 0}, {"f": og + 2, "v": 0.8}, {"f": og + 30, "v": 0.5}]),
   V("shockwave", pos=[M[0] - 0.9, 7.2, M[1] + 0.9], size=6, on=og, life=20, pal="gold", tilt=[math.pi / 2, 0, 0])],
  WATCH(23, "stunned"), [("blask", og, -2), ("krysztal", og + 2, -6), ("whoosh_air", og - 6, -8)], shade=True, door=DOOR(35, light=0.3))
# ================================================================ 11. daję mu ogórka i szepczę, żeby poszedł (lajk)
cu = c(11)
S("daje", cu, [Mk((-6.6, -8.4), "softSmile", cuke=False, yaw=160, clips=[("holdUp", 0)], prop="cucumber"), Km(KM, "awe", yaw=-10, look=[-0.03, 0.09], emote=False)],
  cam([-4.4, 11.0, -14.0], [2.6, 3.0, 0.5], push=0.05, fov=60, tto=[-4.5, 14.0, -15.0]),
  [V("flare", pos=[-6.0, 7.2, -9.4], size=1.8, color="#ffe08a", lit=[{"f": 0, "v": 0.6}])], WATCH(24, "stunned"), [("loading_soft", 2, -8)], still=True)
cu = c(11, 3); lk = 6
S("szepcze", cu, [Mk(face="softSmile", cuke=False, yaw=-15, clips=[("wave", 4)], faces=[(c(11, 6), "smug")], talk=[[0, 200]], look=[-0.06, -0.06])],
  close("marek", M, side=-1.2, push=0.06),
  [V("counter", pos=[M[0] + 1.75, 6.1, M[1] + 0.8], size=0.6, keys=[{"f": lk, "t": "lajk"}, {"f": lk + 54, "t": ""}], color="#ffffff", solid=True),
   V("counter", pos=[M[0] + 1.75, 5.55, M[1] + 0.8], size=0.3, keys=[{"f": lk, "t": "ZOSTAW LAJKA"}, {"f": lk + 54, "t": ""}], color="#ffffff", solid=True)],
  WALKERS(25), [("dzyn", lk, -12), ("pop_soft", 30, -10)], door=DOOR(35, light=0.3))
# ================================================================ 12. a ten bierze i zostaje na śniadanie
cu = c(12)
S("zostaje", cu, [Km(KM, "softSmile", yaw=-60, spin=4, clips=[("holdUp", 0)], prop="cucumberTiny", faces=[(c(12, 3), "smug")], emote=False)],
  close("kacMarka", KM, side=1.6, dist=30.0, up=-0.6, push=0.05), [aura(KM, r=7, h=30, gain=0.6)], WALKERS(26), [("krok", 10, -6), ("boing", 30, -8)], door=DOOR(35, light=0.3))
cu = c(12, 4); sn = L(c(12, 6), cu)
S("sniadanie", cu, [Mk(face="deadpan", cuke=False, yaw=20, clips=[("shrugOut", 4)], faces=[(c(12, 6), "sad")], look=[0.04, -0.08]), Km(KM, "happyArcs", yaw=10, prop="cucumberTiny", emote=False)],
  cam([-6.4, 7.0, -12.0], [-10.6, 3.2, 4.2], push=0.05, fov=60, tto=[-5.5, 8.0, -13.0]),
  [aura(KM, on=sn, r=10, h=34, gain=1.4), wave(KM, sn, 26), snowpuff((-11.4, 1.0, -29.0), sn, 60)], WATCH(27, "stunned"), [("lup", 2, -6), ("lup", 12, -6), ("zgrzyt", sn, -4)], still=True)
# ================================================================ 13. Chrup! a mnie łeb pęka
cu = c(13); ch = 2
S("chrup", cu, [Km(KM, "grittedAngry", yaw=10, clips=[("munch", 0)], prop="cucumberTinyBit", emote=False)],
  close("kacMarka", KM, side=-1.2, dist=28.0, up=-0.4, push=0.05, shake=SH(ch, 1.3, 14)),
  hit((KM[0], FACE["kacMarka"] - 1.2, KM[1] + 3.5), ch, 14, k=0.12) + [roofsnow(-12, -24, ch + 2, 160)], WALKERS(28, "panic"), [("trzask", ch, 0), ("cios", ch, -2), ("gruz", ch + 8, -8)])
cu = c(13, 1); ch2 = L(c(13, 4), cu)
S("leb", cu, [Mk(face="grittedAngry", cuke=False, yaw=10, clips=[("earsCover", 0)], faces=[(c(13, 5), "scream")], emote=True)],
  close("marek", M, side=1.2, push=0.06, shake=SH(ch2, 1.0, 12) + RUMBLE(0.2, 60)),
  [wave(M, ch2, 7), V("flare", pos=[M[0] + 1.2, 6.2, M[1] - 0.8], size=1.6, color="#9aff6a", lit=[{"f": ch2, "v": 0.6}, {"f": ch2 + 10, "v": 0}])], WATCH(29, "panic"), [("cios", ch2, -2), ("pisk", ch2 + 4, -10)])
# ================================================================ 14. błagam, żeby gryzł ciszej; w kieszeni coś puka
cu = c(14)
S("blagam", cu, [Mk(face="worried", cuke=False, yaw=40, clips=[("kneelBoth", 2)], look=[0.05, -0.1], life=0.5)],
  cam([M[0], 2.8, M[1]], [M[0] + 3.6, 2.4, M[1] + 6.4], push=0.07, fov=52, tto=[M[0] + 1.0, 4.0, M[1] - 4]),
  [V("flare", pos=[M[0] + 0.8, 1.0, M[1] - 0.6], size=1.0, color="#9aff6a", lit=[{"f": 0, "v": 0.3}])], WATCH(30, "stunned"), [("whoosh_quick", 2, -8)])
cu = c(14, 4)
S("kieszen", cu, [Km(KM, "grittedAngry", yaw=10, prop="cucumberTinyBit", clips=[("munch", 6)], emote=False)],
  cam([KM[0] - 1.2, 13.5, KM[1]], [POCKET[0] + 4.0, 11.5, POCKET[2] + 22.0], push=0.05, fov=54),
  pocketfx(4, 10, 6, 0.7) + [aura(KM, r=7, h=30, gain=0.6)], WATCH(31, "stunned"), [("stuk", 4, -4), ("stuk", 14, -4), ("stuk", 24, -4), ("stuk", 34, -4), ("trzask", 6, -8)])
# ================================================================ 15. Kac łapie się za głowę, tak jak ja
cu = c(15)
S("krzywi", cu, [Km(KM, "grittedAngry", yaw=10, clips=[("earsCover", 6)], faces=[(c(15, 4), "scream")], emote=False)],
  close("kacMarka", KM, side=1.4, dist=28.0, up=-0.4, push=0.05),
  [aura(KM, r=7, h=30, gain=0.9, flicker=0.6)] + pocketfx(0, 12, 4, 0.5), WATCH(32, "stunned"), [("stuk", 0, -6), ("stuk", 12, -6), ("puls", 10, -8)])
cu = c(15, 7)
S("takjakja", cu, [Mk(face="grittedAngry", cuke=False, yaw=20, clips=[("earsCover", 0)], look=[0.04, -0.08]), Km(KM, "grittedAngry", yaw=10, clips=[("earsCover", 0)], emote=False)],
  cam([-5.0, 9.0, -13.0], [-10.6, 2.6, 3.2], push=0.05, fov=60, tto=[-4.0, 12.0, -14.0]),
  [aura(KM, r=7, h=30, gain=0.8)] + pocketfx(4, 12, 3, 0.5), WATCH(33, "stunned"), [("stuk", 4, -6), ("stuk", 16, -6)], still=True)
# ================================================================ 16. Zaraz, po co Kacowi ogórek na kaca?
cu = c(16)
S("zaraz", cu, [Mk(face="deadpan", cuke=False, yaw=15, clips=[("pointUp", 8)], faces=[(c(16, 3), "smug")], look=[0.05, -0.08])],
  close("marek", M, side=1.3, push=0.06), [V("flare", pos=[M[0] + 1.6, 5.0, M[1] - 0.6], size=1.4, color="#9aff6a", lit=[{"f": 0, "v": 0.35}])],
  WATCH(34, "stunned"), [("click", 8, -6)], door=DOOR(35, light=0.3))
cu = c(16, 5)
S("nakaca", cu, [Km(KM, "nervous", yaw=10, clips=[("hideHand", 0)], prop="cucumberTinyBit", look=[0.05, 0.06], emote=False)],
  cam([KM[0] - 1.0, 13.5, KM[1]], [KM[0] - 4.0, 12.0, KM[1] + 22.0], push=0.05, fov=54),
  pocketfx(0, 7, 6, 0.9) + [aura(KM, r=7, h=30, gain=0.6)], WATCH(35, "stunned"), [("stuk", 0, -4), ("stuk", 7, -4), ("stuk", 14, -3), ("stuk", 21, -2), ("lup", 28, -2)])
# ================================================================ 17. z kieszeni wyskakuje drugi Kac: „Ciszej, kurwa!”
cu = c(17); n17 = dur(cu, c(17, 6)); ln = min(16, n17 - 4)
S("wyskok", cu, [Km(KM, "hollowShock", yaw=10, emote=False, prop="cucumberTinyBit"),
                 A("kacMaly", (POCKET[0] + 0.5, KL[1]), 20, "angryFrown", path=[[-4.6, -7.2], [-5.6, -7.5], list(KL)], rise=[{"f": 0, "v": 9.4}, {"f": 6, "v": 10.6}, {"f": ln, "v": 0}], spin=10, emote=False),
                 Mk(face="hollowShock", cuke=False, yaw=40, look=[0.05, -0.08], emote=False)],
  cam([-5.4, 6.0, -11.0], [-1.0, 3.6, 6.0], push=0.05, fov=58, shake=SH(ln, 1.0, 12)),
  [wave(KL, ln, 8), snowpuff((KL[0], 0.4, KL[1]), ln, 90)] + hit((POCKET[0], POCKET[1], POCKET[2] + 0.8), 0, 4, k=0.08), WATCH(36, "panic"),
  [("pop_b", 0, -2), ("whoosh_air", 2, -6), ("lup", ln, -2)], still=True)
cu = c(17, 6)
S("wiekszy", cu, [Kl(KL, "angryFrown", yaw=10, look=[0.0, -0.05]), Kz(KZ2, "hollowShock", yaw=-20, look=[-0.05, -0.08]), Mk(face="hollowShock", cuke=False, yaw=50, look=[0.05, 0.08])],
  cam([-5.2, 1.8, -7.8], [-2.8, 2.6, 0.8], push=0.06, fov=56), [], WATCH(37, "stunned"), [("pop_soft_in", 4, -6), ("pop_c", 16, -8)], still=True)
cu = c(17, 9); wr = L(c(17, 11), cu)
S("ciszej", cu, [Kl(KL, "angryTalk", yaw=15, clips=[("stomp", wr - 3)], faces=[(c(17, 11), "scream")], talk=[[wr - 2, 200]])],
  close("kacMaly", KL, side=0.6, dist=4.6, up=0.8, push=0.05, shake=SH(wr, 1.6, 20) + RUMBLE(0.25, 70)),
  [wave(KL, wr, 40, life=30), V("shockwave", pos=[KL[0], 2.4, KL[1]], size=14, on=wr, life=24, pal="green", tilt=[0, 0, 0]), V("flash", on=wr + 1, life=5, k=0.14, color="#e0ffd0"),
   roofsnow(-12, -4, wr + 2, 160), roofsnow(-12, -14, wr + 4, 160), roofsnow(17, -4, wr + 3, 140), V("rift", pos=[-4, 60, -50], size=30, pal="green", on=wr, grow=12, tilt=1.35)],
  WATCH(38, "panic"), [("riser", wr, -6), ("bum", wr, 0), ("grzmot", wr + 2, -4), ("pisk", wr, -8)])
# ================================================================ 18. Czyli mój Kac też ma kaca!
cu = c(18); kk = L(c(18, 5), cu)
S("teznma", cu, [Mk(face="awe", cuke=False, yaw=10, clips=[("pointUp", 4)], faces=[(c(18, 5), "bigHappy")], look=[0.04, -0.08])],
  close("marek", M, side=-1.3, push=0.07),
  [V("beam", **{"from": [KM[0], FACE["kacMarka"] - 2, KM[1]], "to": [KL[0], 2.0, KL[1]]}, r=0.25, pal="green", on=kk - 4, grow=8, gain=2.4),
   V("beam", **{"from": [KM[0], FACE["kacMarka"] - 2, KM[1]], "to": [M[0], 4.2, M[1]]}, r=0.2, pal="green", on=kk, grow=8, gain=2.0)] + hit((M[0] + 2, 6, M[1] - 3), kk, 5, k=0.08),
  WATCH(39, "cheer"), [("grzmot", kk, -4), ("dzyn", kk + 2, -6), ("smiech_tlum", kk + 6, -12)])
# ================================================================ 19. „Miałem tylko jedno.”
cu = c(19)
S("mamrocze", cu, [Km(KM, "sad", yaw=10, clips=[("heart", 4)], look=[0.04, 0.08], emote=False, prop="cucumberTinyBit")],
  close("kacMarka", KM, side=-1.4, dist=28.0, up=-0.4, push=0.05), [aura(KM, r=7, h=30, gain=0.6)], WALKERS(40), [("krok", 4, -10)])
cu = c(19, 5); jd = L(c(19, 7), cu)
S("jedno", cu, [Km(KM, "sad", yaw=10, clips=[("heart", 0), ("fingerUp", 4)], faces=[(c(19, 7), "nervous")], talk=[[0, 200]], emote=False)],
  close("kacMarka", KM, side=1.2, dist=26.0, up=-0.3, push=0.05),
  [aura(KM, r=7, h=30, gain=1.1, pal="pink", on=jd), V("flare", pos=[KM[0] + 4, FACE["kacMarka"] + 2, KM[1] - 3], size=4, color="#ff9ad8", lit=[{"f": jd, "v": 0}, {"f": jd + 4, "v": 0.5}])],
  WALKERS(41), [("bim", 4, -6), ("zgrzyt", jd + 4, -10)])
# ================================================================ 20. No zajebiście, kłamie tak jak ja.
cu = c(20)
S("zajebiscie", cu, [Mk(face="coolSmirk", cuke=False, yaw=20, clips=[("handUpInR", 4)], faces=[(c(20, 2), "smug")], look=[0.05, -0.06])],
  close("marek", M, side=1.3, push=0.07), [], WALKERS(42), [("pop_b", 4, -8)], door=DOOR(35, light=0.3))
cu = c(20, 3); ja = L(c(20, 6), cu); n20 = round(W[-1]["end"] * 30) + 45 - fr(cu)
S("jakja", cu, [Mk((-9.4, -5.0), "hollowShock", cuke=False, yaw=20, clips=[("earsCover", ja + 4)], faces=[(c(20, 6), "grittedAngry")], look=[0.0, -0.06]),
                Kl(KL, "grittedAngry", yaw=20, clips=[("earsCover", ja + 2)]), Km(KM, "grittedAngry", yaw=10, clips=[("earsCover", ja)], emote=False),
                Zb(face="deadpan", yaw=60, look=[-0.04, 0.0])],
  cam([-6.6, 5.4, -9.0], [-6.2, 4.4, 5.6], push=0.05, fov=62, shake=SH(ja + 2, 1.0, 12)),
  SIGN() + [DOORLIGHT(keys=[{"f": 0, "v": 0.3}, {"f": ja, "v": 0}]), wave((-11.5, DOORZ), ja, 28),
            V("debris", pos=[-7.8, 9.0, -6.2], n=160, power=0.08, size=0.2, colors=["#ffffff", "#eef4ff"], on=ja + 6, spread=0.5, g=0.02, float=False), roofsnow(-12, -4, ja + 2, 120)],
  WATCH(43, "cheer"), [("trzask", ja, 0), ("plask", ja + 14, -2), ("smiech_tlum", ja + 18, -10)], door=DOOR(35, 0, 0, max(1, ja), 0.2), still=True)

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

story = {"audio": "audio/kac.wav", "width": 720, "height": 1280, "names": ["Zbyszek", "Zbyszkowi", "Heńka,", "Heniek", "Heńkowy", "Kac", "Kac,", "Kacowi"], "sfx": ["ŁUP", "CHRUP"], "endHoldFrames": 45, "shots": shots,
         "music": [{"cue": 0, "mood": "zwawa"}, {"cue": c(8, 6), "mood": "napiecie"}, {"cue": c(10, 6), "mood": "zwawa"}, {"cue": c(17), "mood": "napiecie"}, {"cue": c(18), "mood": "zwawa"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć -> story.json; średnio {W[-1]['end'] / len(shots):.2f} s, {len(shots) / W[-1]['end'] * 60:.0f} cięć/min")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 45
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
