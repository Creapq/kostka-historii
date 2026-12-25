"""Wspólne klocki filmów z aurami (części 4 i 5): tytani, księżyc, ludzie, kamera, ujęcie, zapis story.json.
Użycie w projects/<p>/make_story.py:  import aury; aury.start(HERE); from aury import *"""
import json, os, re, sys
ST = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(ST, "projects", "pierwszy"))
from swiatlo import NIGHT, RED, BLUE, DAWN, VIO, DARK, GOLDN, KOSMOS, KREW, MGLA, L as SWIATLO
W, _S, shots, HERE_ = [], [], [], ""
def start(here):
    global HERE_
    HERE_ = here; W[:] = json.load(open(os.path.join(here, "words.json"), encoding="utf-8"))["words"]; i = 0
    for l in open(os.path.join(here, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(i); i += len(l.split())
    assert i == len(W), (i, len(W))
fr = lambda i: round(W[i]["t"] * 30)
c = lambda n, k=0: _S[n - 1] + k                              # indeks słowa k w zdaniu n
at = lambda n, k=0: fr(c(n, k))                               # klatka filmu, w której pada
koniec = lambda n, k: round(W[c(n, k)]["end"] * 30)           # klatka, w której słowo się kończy
# czerwona noc pod okiem księżyca: twarze dalej jasne; siwa pustka po przegranej; wschód słońca na koniec
OKO = SWIATLO("#12061c", "#6a1c34", "#a83a44", "#8a3a50", "#1a0818", 0.45, "#3c1830", 0.0030, "#b890c0", "#4a2038", 1.35, "#ffd0c4", 2.0, (-0.4, 0.8, 0.65), gain=(1.03, 1, 1.02))
KAMIEN = SWIATLO("#0c0f1c", "#39415c", "#5a6480", "#565f7c", "#141826", 0.65, "#2c3246", 0.0034, "#94a0c4", "#343044", 1.25, "#dbe4ff", 1.8, (-0.5, 0.8, 0.6), sat=0.92, bloom=0.6)
SWIT = SWIATLO("#3f74c8", "#ffb488", "#ffd9a6", "#ffe2c4", "#c08aa8", 0.42, "#e8b49a", 0.0011, "#cfd8ff", "#8a6a5a", 1.35, "#ffe0b0", 2.5, (-0.6, 0.45, 0.65), bloom=0.32, gain=(1.03, 1, 0.98))
SWIT_TYL = {**SWIT, "lights": {**SWIT["lights"], "key": {**SWIT["lights"]["key"], "from": [-0.6, 0.5, -0.65]}}}
LUNA = {**KOSMOS, "lights": {"hemi": {"sky": "#8fa4e0", "ground": "#4a4a66", "intensity": 0.75}, "key": {"color": "#fff6e4", "intensity": 2.7, "from": [-0.55, 0.6, 0.55], "shadow": True}}}
LOOK = {"noc": NIGHT, "czerw": RED, "bleki": BLUE, "swit": DAWN, "fiolet": VIO, "ciemno": DARK, "zloto": GOLDN, "kosmos": KOSMOS, "krew": KREW, "mgla": MGLA, "oko": OKO, "kamien": KAMIEN, "rano": SWIT, "ranoTyl": SWIT_TYL, "luna": LUNA}
def D_(look, d=0.0007, **k): b = LOOK[look] if isinstance(look, str) else look; return {**b, "fog": {**b["fog"], "density": d}, **k}
def K(**d):
    o = {}
    for n, v in d.items():
        n = re.sub(r"^([LR])_", r"\1.", n).replace("obrot", "yaw")
        o[n] = [{"f": 0, "v": v}] if isinstance(v, (int, float)) else [dict(zip(("f", "v", "ease"), (*q, "easeInOutSine")[:3])) for q in v]
    return o
kl = lambda *q: [dict(zip(("f", "v", "ease"), (*x, "easeInOutSine")[:3])) for x in q]     # klucze jednej wartości: kl((0, 0), (10, 1))
EXTRA = ("stoneColor", "stoneEdge", "stoneDown", "stoneTop", "skin", "gain", "cracks", "look", "bare", "domy", "glow2", "breath", "lamp")
def tytan(kind, pos, scale, yaw, base, k):
    ex = {q: k.pop(q) for q in EXTRA if q in k and not (q == "look" and kind == "ostatni")}
    return {"type": "titan", "kind": kind, "pos": list(pos), "scale": scale, "yaw": yaw, **ex, "keys": K(**{**base, **k})}
def king(pos, scale=6, yaw=0, **k): return tytan("krol", pos, scale, yaw, dict(L_elbow=35, R_elbow=35, L_grip=0.9, R_grip=0.9, L_arm=14, R_arm=14, jaw=8), k)
def mount(pos, scale=7, yaw=0, **k): return tytan("gora", pos, scale, yaw, dict(L_elbow=20, R_elbow=20, L_grip=0.8, R_grip=0.8, L_arm=8, R_arm=8, jaw=0), k)
def nikt(pos=(0, -20, -190), scale=16, yaw=0, **k): return tytan("nikt", pos, scale, yaw, dict(turn=1, L_elbow=35, R_elbow=35, L_grip=0.35, R_grip=0.35, L_arm=16, R_arm=16, L_roll=22, R_roll=22, jaw=12), {"glow2": "#3f9bff", **k})
def first(pos=(0, -60, -900), scale=120, yaw=0, **k): return tytan("pierwszy", pos, scale, yaw, dict(L_elbow=25, R_elbow=25, L_arm=12, R_arm=12, jaw=4), {"lamp": scale * 170, "breath": 0.4, "gain": 1.15, **k})
def last(pos=(0, -200, -900), scale=100, yaw=0, **k): return tytan("ostatni", pos, scale, yaw, dict(L_elbow=22, R_elbow=22, L_arm=10, R_arm=10, L_roll=20, R_roll=20, L_grip=0.3, R_grip=0.3, eyes=1), {"lamp": scale * 90, "breath": 0.4, "gain": 1.3, **k})
FIST = dict(R_grip=1, L_grip=1)
KULKA = dict(lean=95, headPitch=40, L_hip=118, R_hip=118, L_knee=128, R_knee=128, L_arm=70, R_arm=70, L_elbow=95, R_elbow=95, L_roll=4, R_roll=4)   # zwinięty w kulkę: kamyk wielkości kota
GORA_SPI = dict(L_arm=4, R_arm=4)                              # tak stoi czarna góra za miastem (jak w części pierwszej)
def step(P, n, a=26, b=-20, f0=0, **k): q = lambda x, y: [(f0 + i * P // 2, x if i % 2 == 0 else y) for i in range(n)]; return {**dict(L_hip=q(a, b), R_hip=q(b, a), L_arm=q(-10, 28), R_arm=q(28, -10)), **k}
def aura(x, z, pal, on=-999, r=2.1, h=9.5, **k): return {"type": "aura", "pos": [x, 0, z], "r": r, "h": h, "pal": pal, "on": on, **k}
def V(type, **k): return {"type": type, **k}
def moon(pos=(120, 900, -1100), size=230, open=None, **k): return V("ksiezyc", pos=list(pos), size=size, **({"open": open} if open else {}), **k)
def beam(a, b, pal="red", r=2, **k): return V("beam", **{"from": list(a), "to": list(b)}, pal=pal, r=r, **k)
def STREAM(a, b, col, n=110, **k): return V("drain", **{"from": list(a), "to": list(b), "n": n, "color": col, **k})
def bolts(a, b, n=5, w=1, **k): return V("bolts", a=list(a), b=list(b), n=n, w=w, **k)
def CRY(t="", lit=0.35, pal="blue", keys=None, crack=None, blow=None, at=0, size=2.6, y=9.2):
    v = [V("crystal", pos=[0, 0, -9], h=6, pal=pal, lit=lit if isinstance(lit, list) else [{"f": 0, "v": lit}], **({"crack": crack} if crack is not None else {}), **({"blow": blow} if blow is not None else {}))]
    if t or keys: v.append(V("counter", pos=[0, y, -8], size=size, color={"blue": "#7fd0ff", "red": "#ff6a4a", "violet": "#b87aff", "gold": "#ffb84a"}[pal], keys=keys or [{"f": at, "t": t}]))
    return v
def A(ch, x, z, yaw=0, face="cool", clips=("calm",), faces=(), talk=None, **kw):
    """talk = (pierwsze, ostatnie słowo)"""
    kw["wind"] = min(5, kw.get("wind", 0))
    return {"character": ch, "pos": [x, z], "yaw": yaw, "emote": False, "life": 0.5, "faces": [{"f": 0, "v": face}] + [({"f": w, "v": v} if f else {"word": w, "v": v}) for w, v, *f in faces],
            "clips": [({"clip": q, "at": 0} if isinstance(q, str) else {"clip": q[0], "at": q[1]}) for q in clips], **({"talk": list(talk)} if talk else {}), **kw}
def cam(p0, t0, p1=None, t1=None, fov=47, shake=None, ease="easeOutCubic", mid=None, **kw):
    p1 = p1 or [p0[i] + (t0[i] - p0[i]) * 0.07 for i in range(3)]
    m = [{"u": u, "pos": p, "target": t, "ease": e} for u, p, t, e in (mid or [])]
    return {"fov": fov, "keys": [{"u": 0, "pos": p0, "target": t0}, *m, {"u": 1, "pos": p1, "target": t1 or t0, "ease": ease}], **({"shake": shake} if shake else {}), **kw}
def SH(f0=0, n=14, a=0.9): return [{"f0": f0, "f1": f0 + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.8}]
def RUMBLE(a=0.22, n=200): return [{"f0": 0, "f1": n, "ampDeg": [a, a], "mode": "random", "decay": 1}]
def crowd(area, n, mood="worried", seed=1, facing=0, **kw): return {"palette": ["fire", "water"][seed % 2], "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "mood": mood, "walk": 0, **kw}
def BACK(n=12, mood="worried", s=1, **k): return [crowd([-19, -25, 19, -14], n, mood, s, **k)]
def S(id, cu, look, actors, camera, vfx=(), crowds=(), sfx=(), params=None, focus=(0, 0, -10), extent=50, blur=(), **kw):
    shots.append({"id": f"{len(shots) + 1:02d}_{id}", "cueTime": cu / 30, "set": "arena", "setParams": {"hall": False, **(params or {})}, "look": "NIGHT_EMBER", "lookOverrides": LOOK[look] if isinstance(look, str) else look, "vivid": 0.3,
                  "motionBlur": [list(b) for b in blur] or "off", "shadow": {"focus": list(focus), "extent": extent}, "actors": list(actors), "camera": camera, "vfx": list(vfx), **({"crowds": list(crowds)} if crowds else {}),
                  "sfx": [{"type": q[0], "at": max(0, q[1]), "gain": q[2]} for q in sfx], **kw})
FL = {"blue": "#7fc4ff", "red": "#ff7a5a", "violet": "#c07aff", "gold": "#ffd98a"}
def hit(p, f, pal, size, n=10, biel=0.42): return [V("blast", pos=list(p), size=size, pal=pal, on=f, life=30, n=n), V("shockwave", pos=list(p), size=size * 2.6, on=f, life=22, pal=pal, tilt=[1.571, 0, 0]), V("invert", at=[f]), V("flash", on=f + 1, life=5, k=biel), V("flare", pos=list(p), size=size * 3.4, color=FL[pal], lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 1.0}, {"f": f + 14, "v": 0, "ease": "easeOutCubic"}])]
def CLOUDS(y, z, n=22, w=1500, s=230, op=0.4, col="#5a5a90", x=0): return V("steam", pos=[x, y, z], count=n, spread=w, rise=60, size=s, period=900, opacity=op, color=col)
def DUST(z, n=20, w=160, s=40, op=0.32, x=0, y=6, col="#6a6478", **k): return V("steam", pos=[x, y, z], count=n, spread=w, rise=26, size=s, period=70, opacity=op, color=col, **k)
def EMB(n=60, area=(-9, -10, 9, 4), **k): return V("embers", count=n, area=list(area), **k)
ROOFS = ["#3a3266", "#5c2a4c", "#2a4068", "#6a4a3a", "#4a3670"]; SKALY = ["#5c4a3c", "#4a3a34", "#6f5a3e"]; KSIEZ = ["#8f93a6", "#b9bccb", "#6c7082"]
def ulica(x=34, z0=-150, z1=-44): return {"clear": [[-x, z0, x, z1]]}     # przecinka w mieście dla olbrzymów
CZYSTO = {"empty": True}      # bez miasta (kosmos, kraina)
def zapis(nazwa, hold=72, names=()):
    story = {"audio": f"audio/{nazwa}.wav", "width": 720, "height": 1280, "energy": False, "endHoldFrames": hold, "names": list(names), "shots": shots, "music": [{"cue": 0, "mood": "napiecie"}]}
    json.dump(story, open(os.path.join(HERE_, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    tot = fr(len(W) - 1) + 20 + hold; st = [round(s["cueTime"] * 30) for s in shots] + [tot]; print(f"{len(shots)} ujęć, {tot / 30:.1f} s")
    for s, a, b in zip(shots, st, st[1:]):
        if b - a < 18: print("KRÓTKIE", s["id"], b - a)
