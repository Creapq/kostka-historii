"""story.json dla „Coś zjada potwory w moim mieście” (druga część „zero”, 23.12.2026; Michał: potwór OGROMNY i straszny, walka jak u Marvela, dłużej).
usage: python projects/nikt/przerwy.py (pauzy na walkę), python projects/nikt/make_story.py, npx tsx scripts/build-video.ts projects/nikt, napisy.py, dzwiek.py
Miejsce: set arena. Potwory: „nikt” (pożeracz), „gora” (potwór Zera), „krol” (Rogaty Król), vfx/tytan.ts. Czas ujęć w klatkach filmu (cu)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from swiatlo import NIGHT, RED, BLUE, DAWN, VIO, DARK, GOLDN
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(l.split())
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _S[n - 1] + k                              # indeks słowa k w zdaniu n
at = lambda n, k=0: fr(c(n, k))                               # klatka filmu, w której pada
LOOK = {"noc": NIGHT, "czerw": RED, "bleki": BLUE, "swit": DAWN, "fiolet": VIO, "ciemno": DARK, "zloto": GOLDN}
# ---------------------------------------------------------------- klucze tytanów: liczba = stała, [(f, v[, ease])] = ruch
def K(**d):
    o = {}
    for n, v in d.items():
        n = re.sub(r"^([LR])_", r"\1.", n)
        o[n] = [{"f": 0, "v": v}] if isinstance(v, (int, float)) else [dict(zip(("f", "v", "ease"), (*q, "easeInOutSine")[:3])) for q in v]
    return o
def king(pos, scale=6, yaw=0, **k): return {"type": "titan", "kind": "krol", "pos": list(pos), "scale": scale, "yaw": yaw, "keys": K(**{**dict(L_elbow=35, R_elbow=35, L_grip=0.9, R_grip=0.9, L_arm=14, R_arm=14, jaw=8), **k})}
def mount(pos, scale=7, yaw=0, **k): return {"type": "titan", "kind": "gora", "pos": list(pos), "scale": scale, "yaw": yaw, "keys": K(**{**dict(L_elbow=20, R_elbow=20, L_grip=0.8, R_grip=0.8, L_arm=8, R_arm=8, jaw=0), **k})}
def nikt(pos=(0, -20, -190), scale=16, yaw=0, **k): return {"type": "titan", "kind": "nikt", "pos": list(pos), "scale": scale, "yaw": yaw, "glow2": "#3f9bff", "keys": K(**{**dict(L_elbow=35, R_elbow=35, L_grip=0.35, R_grip=0.35, L_arm=16, R_arm=16, L_roll=22, R_roll=22, jaw=12), **k})}
def aura(x, z, pal, on=-999, r=2.1, h=9.5, **k): return {"type": "aura", "pos": [x, 0, z], "r": r, "h": h, "pal": pal, "on": on, **k}
def V(type, **k): return {"type": type, **k}
def CRY(t="", lit=0.35, pal="blue", glitch=False, keys=None, crack=None, at=0):
    v = [V("crystal", pos=[0, 0, -9], h=6, pal=pal, lit=lit if isinstance(lit, list) else [{"f": 0, "v": lit}], **({"crack": crack} if crack is not None else {}))]
    if t or keys: v.append(V("counter", pos=[0, 9.2, -8], size=2.6, color={"blue": "#7fd0ff", "red": "#ff6a4a", "violet": "#b87aff"}[pal], keys=keys or [{"f": at, "t": t}], **({"glitch": True} if glitch else {})))
    return v

# ---------------------------------------------------------------- ludzie, kamera, ujęcie
def A(ch, x, z, yaw=0, face="cool", clips=("calm",), faces=(), **kw):
    return {"character": ch, "pos": [x, z], "yaw": yaw, "emote": False, "life": 0.45, **({"blink": False} if ch.startswith("zero") else {}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces],
            "clips": [({"clip": q, "at": 0} if isinstance(q, str) else {"clip": q[0], "at": q[1]}) for q in clips], **kw}
def cam(p0, t0, p1=None, t1=None, fov=47, shake=None, ease="easeOutCubic", **kw):
    p1 = p1 or [p0[i] + (t0[i] - p0[i]) * 0.07 for i in range(3)]
    return {"fov": fov, "keys": [{"u": 0, "pos": p0, "target": t0}, {"u": 1, "pos": p1, "target": t1 or t0, "ease": ease}], **({"shake": shake} if shake else {}), **kw}
def SH(f0=0, n=14, a=0.9): return [{"f0": f0, "f1": f0 + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.8}]
def RUMBLE(a=0.22, n=200): return [{"f0": 0, "f1": n, "ampDeg": [a, a], "mode": "random", "decay": 1}]
def crowd(area, n, mood="nervous", seed=1, facing=0, **kw): return {"palette": ["fire", "water"][seed % 2], "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "mood": mood, "walk": 0, **kw}
BACK = lambda n=16, mood="nervous", s=1: [crowd([-19, -25, 19, -14], n, mood, s)]
shots = []
def S(id, cu, look, actors, camera, vfx=(), crowds=(), sfx=(), params=None, focus=(0, 0, -10), extent=50, blur=(), **kw):
    shots.append({"id": f"{len(shots) + 1:02d}_{id}", "cueTime": cu / 30, "set": "arena", "setParams": {"hall": False, **(params or {})}, "look": "NIGHT_EMBER", "lookOverrides": LOOK[look] if isinstance(look, str) else look, "vivid": 0.3,
                  "motionBlur": [list(b) for b in blur] or "off", "shadow": {"focus": list(focus), "extent": extent}, "actors": list(actors), "camera": camera, "vfx": list(vfx), **({"crowds": list(crowds)} if crowds else {}),
                  "sfx": [{"type": q[0], "at": q[1], "gain": q[2]} for q in sfx], **kw})
L = lambda w, cue: fr(w) - fr(cue)
FIGHT = {"clear": [[-34, -112, 34, -44]]}                     # ulica dla olbrzymów
ROOFS = ["#2a2450", "#4a1f3a", "#1d2f4e", "#6a4a3a", "#3a2a56"]
GLASS = ["#bfe6ff", "#8fd0ff", "#ffffff", "#ffd98a"]
VRIFT = lambda **k: V("rift", pos=[0, 250, -330], size=420, pal="violet", **k)
BRIFT = lambda **k: V("rift", pos=[0, 240, -320], size=380, pal="blue", **k)
FIST = dict(R_grip=1, L_grip=1)
def step(P, n, a=26, b=-20, **k):                             # chód olbrzyma: okres P klatek
    q = lambda x, y: [(i * P // 2, x if i % 2 == 0 else y) for i in range(n)]
    return dict(L_hip=q(a, b), R_hip=q(b, a), L_arm=q(-10, 28), R_arm=q(28, -10), **k)
def hit(p, f, pal, size, n=8, **k): return [V("blast", pos=p, size=size, pal=pal, on=f, life=30, n=n), V("shockwave", pos=p, size=size * 2.6, on=f, life=22, pal=pal, tilt=[1.571, 0, 0]), V("invert", at=[f, f + 1]), V("flash", on=f + 2, life=5, k=0.55), V("flare", pos=p, size=size * 4, color={"blue": "#7fc4ff", "red": "#ff7a5a", "violet": "#c07aff", "gold": "#ffd98a"}[pal], lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 1.2}, {"f": f + 16, "v": 0, "ease": "easeOutCubic"}])]

# ================================================================ 1. coś zjada potwory
cu = 0
S("paszcza", cu, "fiolet", [], cam([-9, 122, -92], [0, 98, -180], [-6, 118, -104], [0, 94, -180], shake=RUMBLE(0.35)),
  [nikt(jaw=[(0, 48), (15, 54), (19, 20, "easeInCubic")], lean=10, headPitch=6), {**king([3, 78, -156], 2.3, 20, y=[(0, 10), (16, 2, "easeInCubic")], L_arm=[(0, 150), (5, 100), (10, 160), (15, 110)], R_arm=[(0, 100), (5, 160), (10, 110), (15, 150)], L_hip=[(0, 40), (6, -20), (12, 40)], R_hip=[(0, -20), (6, 40), (12, -20)], jaw=40, side=[(0, 14), (8, -14), (16, 14)]), "glow": "#38e08a"},
   V("drain", **{"from": [3, 96, -156], "to": [0, 88, -172]}, n=70, color="#38e08a", size=1.1, area=9, swirl=4), VRIFT()], (), [("ryk_nikt", 0, 1), ("dudnienie", 0, -4)])
cu = at(1, 3)
S("budzi", cu, "bleki", [A("maly", 0, -2, face="blank", clips=["fists"], faces=[(c(1, 5), "bigHappy")])], cam([-1.6, 3.4, 9.5], [0, 7.4, -10], [-1.0, 3.2, 8.6], [0, 9.4, -10]),
  [aura(0, -2, "gold", 1, r=2.2, h=10, gain=0.45), {**mount([0, -34, -34], 3.4, 0, y=[(3, 0), (20, 35, "easeOutCubic")], jaw=20, L_arm=40, R_arm=40, L_elbow=60, R_elbow=60), "glow": "#ffae2e"}], (), [("aura", 0, -3), ("ryk_nikt", 6, -6)])
cu = at(1, 8); n = at(2) - cu
S("zjada", cu, "ciemno", [A("maly", 0, 1, 180, "hollowShock", clips=[("armsUp", 14)])], cam([1.0, 2.4, 9], [0, 15, -40], [0.8, 2.3, 8], [0, 19, -40], shake=RUMBLE(0.3)),
  [{**mount([0, 1, -34], 3.4, 0, y=[(0, 0), (n, 16, "easeInCubic")], burst=[(0, 0), (10, 0.02), (n, 0.75, "linear")], L_arm=[(0, 40), (12, 150)], R_arm=[(0, 40), (12, 150)], jaw=40), "glow": "#ffae2e"}, V("drain", **{"from": [0, 26, -34], "to": [0, 84, -165]}, n=150, color="#ffae2e", size=0.9, area=12, swirl=8, on=4),
   nikt((0, -24, -190), 14, lean=26, jaw=[(0, 10), (24, 50)], glow=0.5)], (), [("ladowanie", 0, -2), ("ryk_nikt", 14, -4), ("wiatr", 0, -4)])
# 2. wielkości kota
cu = at(2); n = at(3) - cu; q = L(c(2, 4), c(2))
S("kotek", cu, "noc", [], cam([0.7, 1.0, 3.6], [0, 1.15, -1.4], [0.5, 1.05, 3.1]), [{**king([0, 0, -1.4], 0.2, 0, headYaw=[(0, -30), (12, 30), (20, 0)], headPitch=[(20, 0), (28, -34)], jaw=[(0, 8), (26, 8), (30, 45)], R_arm=[(0, 14), (q, 14), (q + 4, 165)], L_arm=[(0, 14), (q, 14), (q + 4, 165)], y=[(0, 0), (q + 3, 0), (q + 13, 9, "easeInCubic")], side=[(q + 3, 0), (q + 6, 20), (q + 9, -20)]), "lamp": 3},
  V("drain", **{"from": [0, 0.8, -1.4], "to": [0, 9, -5]}, n=50, pal="violet", size=0.09, area=0.9, swirl=0.4, on=q - 4)], (), [("miau", q, -2), ("swisz", q + 3, 0)])
# 3. dwa zera
cu = at(3)
S("plac", cu, "swit", [], cam([-2, 6.2, 14], [0, 4.6, -6], [2, 5.4, 11], [0, 4.6, -6]), CRY(lit=0.3, crack=-60), [crowd([-12, -8, 12, -1], 18, "scared", 3), crowd([-16, -26, 16, -14], 14, "scared", 4)], [("wiatr", 0, -5)])
cu = at(3, 6)
S("dwaZera", cu, "fiolet", [A("maly", -2.1, -3.2, 180, "worried"), A("burmistrz", 2.3, -3.6, 180, "worried")], cam([0.4, 3.2, 5.6], [0, 6.8, -9], [0.2, 3.3, 4.6]), CRY("00", 0.8, "violet", crack=-60, glitch=True, at=L(c(3, 7), c(3, 6))), (), [("krysztal", 0, -4), ("bim", L(c(3, 7), c(3, 6)), -4), ("puls", L(c(3, 7), c(3, 6)), 0)])
# 4-6. kto to zrobił? nikt
cu = at(4)
S("kto", cu, "noc", [A("zero", 0, 0, 0, "coolAngry", talk=[c(4), c(4, 2)], faces=[(c(4, 3), "cool")])], cam([1.1, 4.9, 8.2], [0, 4.7, 0]), (), BACK(12, "nervous", 5), [("puls", 0, -5)])
cu = at(5)
S("nikt", cu, "noc", [A("straznik", 0, 0, 0, "worried", talk=[c(5), c(5)], faces=[(c(5, 1), "hollowShock")])], cam([-0.9, 4.9, 7.0], [0, 4.75, 0], [-0.6, 4.9, 6.0], shake=RUMBLE(0.12)), (), BACK(8, "scared", 12), [("dudnienie", 0, -4), ("puls", 0, -2)])
cu = at(5, 2); n = at(6) - cu
S("zaBurmistrza", cu, "noc", [A("burmistrz", 0.7, 0, 0, "deadpan", faces=[(c(5, 5), "nervous")]), A("straznik", -4.6, -3.2, 60, "hollowShock", clips=["runLeaning"], path=[{"f": 0, "pos": [-5.2, -3.4]}, {"f": n - 16, "pos": [1.6, -3.4]}, {"f": 400, "pos": [1.7, -3.4]}])], cam([0.4, 4.2, 10.4], [0.3, 4.1, 0], [0.4, 4.3, 9.4]), (), BACK(8, "nervous", 6), [("kroki", 0, -4)])
cu = at(6)
S("zartuje", cu, "noc", [A("zero", 0, 0, 0, "cool", faces=[(c(6, 2), "coolSmirk")])], cam([0.8, 4.9, 7.2], [0, 4.75, 0], [0.7, 4.9, 6.6]), (), BACK(10, "nervous", 5), [])
# ================================================================ 7. Nikt wstaje
cu = at(7); n = at(7, 6) - cu
S("wstal", cu, "ciemno", [A("zero", 0, 0, 180, "cool")], cam([0.3, 3.6, 10], [0, 22, -40], [0.2, 2.6, 8.6], [0, 50, -90], ease="easeInOutSine", shake=RUMBLE(0.35)),
  [nikt((0, -160, -190), 16, y=[(0, 0), (12, 10), (n, 138, "easeInOutSine")], lean=[(0, 50), (n, 16)], glow=0.35, jaw=8, headPitch=[(0, 20), (n, -4)], eyes=[(0, 0), (n - 18, 0), (n - 10, 1)]), V("skystars", n=300), V("debris", pos=[0, 0, -120], n=70, power=1.6, size=4, on=8, area=100, colors=ROOFS)], [crowd([-18, -28, 18, -16], 14, "scared", 7)], [("dudnienie", 0, 2), ("gruz", 10, -1), ("dudnienie", 36, 2)])
cu = at(7, 6); n = at(8) - cu
S("gwiazdy", cu, "ciemno", [], cam([10, 22, 26], [0, 96, -170], [4, 20, 20], [0, 118, -180], fov=58, shake=RUMBLE(0.25)), [nikt((0, -20, -190), 17, lean=14, headPitch=[(0, 12), (n, -8)], glow=[(0, 0.35), (24, 0.3), (32, 1.5)], jaw=[(24, 6), (36, 40)], L_arm=[(0, 20), (36, 70)], R_arm=[(0, 20), (36, 70)], L_roll=50, R_roll=50, L_grip=0.1, R_grip=0.1), V("skystars", n=340, out=4, sweep=24)], (), [("gasnie", 4, 2), ("ryk_nikt", 28, 4), ("wiatr", 0, 0)], params={"lit": 0.15})
# 8. nigdy nie miał człowieka
cu = at(8); n = at(8, 8) - cu
S("dziura", cu, "fiolet", [], cam([44, 78, -30], [0, 74, -185], [14, 72, -72], [0, 68, -188], ease="easeInOutSine"), [nikt(L_arm=30, R_arm=30, headPitch=26, jaw=6, lean=4), V("drain", **{"from": [0, 62, -120], "to": [0, 62, -190]}, n=60, pal="violet", size=0.8, area=30, swirl=6)], (), [("dudnienie", 0, 0), ("wiatr", 0, -2)])
cu = at(8, 8); n = at(9) - cu
_dr = lambda x, z, col, sd: V("drain", **{"from": [x, 6, z], "to": [0, 90, -168]}, n=70, color=col, size=1.2, area=9, swirl=14 + sd)
S("pozera", cu, "fiolet", [], cam([0, 26, 24], [0, 66, -150], [0, 30, 10], [0, 74, -160], fov=54, shake=RUMBLE(0.35)), [nikt(jaw=[(0, 20), (8, 54)], lean=20, headPitch=-6, L_arm=74, R_arm=74, L_roll=60, R_roll=60, L_elbow=30, R_elbow=30, L_grip=0, R_grip=0, glow=[(0, 1), (n, 1.8)]), _dr(-34, -70, "#ff5a3a", 0), _dr(34, -74, "#ffc23a", 2), _dr(-14, -50, "#38e08a", 4), _dr(16, -52, "#4fb4ff", 6), _dr(-58, -80, "#ff6ad0", 1), VRIFT(on=0, grow=16)], (), [("ryk_nikt", 2, 4), ("ladowanie", 0, 2)])
# ================================================================ 9. góra rusza
cu = at(9); n = at(9, 4) - cu
S("mojPotwor", cu, "bleki", [A("zeroMoc", 0, 0, 0, "coolSmirk", clips=["fists"])], cam([1.8, 2.2, 9.6], [0, 10, -20], [0.6, 2.3, 8.6], [0, 17, -30], shake=SH(3, 16, 0.8)), [aura(0, 0, "blue", 1, h=9, gain=0.5), mount([0, 0, -70], 7.4, 0, y=[(0, -50), (22, 0, "easeOutCubic")], L_arm=30, R_arm=30, L_elbow=75, R_elbow=75, headPitch=14, jaw=[(14, 4), (24, 26)], **FIST), V("bolts", a=[-26, 100, -100], b=[-24, 10, -90], n=3, w=0.6, spread=14), BRIFT()], (), [("aura", 0, 2), ("ryk_gora", 14, 1), ("grzmot", 6, -2)])
cu = at(9, 4); n = at(9, 7) + 20 - cu
S("przodem", cu, "bleki", [A("zeroMoc", 0, 0, 180, "cool", clips=[("castForward", 2)])], cam([1.8, 3.0, 9.4], [0, 14, -30], [1.4, 2.6, 8.4], [0, 22, -50], shake=[*SH(8, 14, 1.1), *SH(26, 14, 0.8), *SH(44, 14, 0.6)]), [mount([0, 0, -40], 7.4, 180, z=[(0, 0), (n, -46, "linear")], lean=14, L_elbow=70, R_elbow=70, **FIST, **step(36, 6, 34, -26)), nikt((0, -20, -215), 16, glow=1.2), aura(0, 0, "blue", h=8, gain=0.35), V("debris", pos=[0, 1, -60], n=60, power=0.9, size=2, on=8, area=40, colors=ROOFS)], (), [("krok", 8, 5), ("krok", 26, 4), ("krok", 44, 3), ("gruz", 10, -3)], params=FIGHT)
# --- walka bez słów, część 1: rozbieg, skok, zwolnienie
T0, T1 = cu + n, at(10)
g = lambda k: T0 + round((T1 - T0) * k)
cu = T0
S("bieg", cu, "bleki", [], cam([-16, 8, -34], [0, 36, -96], [-10, 6, -10], [0, 40, -60], shake=[*SH(2, 10, 1.6), *SH(14, 10, 1.6), *SH(26, 10, 1.6)], fov=56), [mount([0, 0, -130], 7.4, 0, z=[(0, 0), (g(0.30) - cu, 62, "linear")], lean=26, headPitch=-16, jaw=30, L_elbow=95, R_elbow=95, glow=1.6, **FIST, **step(24, 6, 48, -36)), V("debris", pos=[0, 3, -84], n=110, power=1.3, size=3, on=2, area=60, colors=ROOFS), V("speedlines", at=[0.5, 0.6], k=0.28, color="#bfe0ff"), BRIFT()], (), [("ryk_gora", 0, 3), ("krok", 2, 6), ("krok", 14, 6), ("krok", 26, 6)], params=FIGHT, blur=[(2, 5), (14, 17)])
cu = g(0.30)
S("skok", cu, "fiolet", [], cam([14, 10, -8], [0, 50, -120], [8, 6, -2], [0, 96, -150], fov=60, shake=SH(4, 14, 1.4)), [mount([0, 0, -70], 7.4, 180, y=[(0, 0), (4, -4), (g(0.62) - cu, 58, "easeOutCubic")], z=[(0, 0), (g(0.62) - cu, -34, "easeOutCubic")], R_arm=[(4, 20), (20, -60)], R_elbow=[(4, 30), (20, 115)], L_arm=[(4, 20), (20, 95)], L_elbow=20, twist=[(4, 0), (20, 34)], L_hip=[(0, 50), (12, 40)], L_knee=[(0, 60), (12, 90)], R_hip=[(0, 50), (12, -20)], R_knee=[(0, 60), (12, 60)], glow=[(0, 1), (30, 2)], **FIST), nikt(headPitch=[(0, 14), (24, -14)], glow=1.2),
  V("shockwave", pos=[0, 1, -70], size=60, on=4, life=24, pal="blue"), V("debris", pos=[0, 1, -70], n=80, power=1.6, size=2.6, on=4, area=24, colors=ROOFS), VRIFT()], (), [("cios", 4, 2), ("whoosh_air", 8, 5), ("wiatr", 0, 0)], params=FIGHT)
cu = g(0.62)
S("zwolnienie", cu, "bleki", [], cam([-34, 78, -176], [6, 80, -100], [-22, 74, -170], [4, 82, -104], ease="linear", fov=56), [mount([0, 28, -96], 7.4, 180, y=[(0, 0), (60, 3, "linear")], z=[(0, 0), (60, -7, "linear")], R_arm=[(0, -58), (60, -66, "linear")], R_elbow=112, L_arm=100, L_elbow=16, twist=34, L_hip=40, L_knee=90, R_hip=-20, R_knee=60, jaw=[(0, 10), (40, 34)], glow=[(0, 1.4), (45, 2.4)], **FIST), V("flare", pos=[14, 70, -80], size=70, color="#8fd0ff", lit=[{"f": 0, "v": 0}, {"f": 34, "v": 1}]), V("bolts", a=[14, 72, -80], b=[-10, 100, -96], n=6, w=0.35, spread=26, on=10), V("debris", pos=[0, 66, -92], n=50, power=0.05, size=1.4, on=-60, area=70, areaY=60, float=True, colors=ROOFS), V("rift", pos=[0, 230, 200], size=380, pal="blue", tilt=1.9)], (), [("ladowanie", 0, 5), ("puls", 6, 2), ("puls", 24, 4)])
# ================================================================ 10. pierwszy cios
cu = at(10) - 3; h = 4
S("cios1", cu, "bleki", [], cam([118, 96, -64], [2, 78, -146], [108, 98, -72], [-2, 82, -148], fov=60, shake=SH(h, 30, 2.6)), [mount([0, 26, -116], 7.4, 180, z=[(0, 16), (h, 0, "easeInCubic"), (30, -4)], R_arm=[(0, -40), (h, 96, "easeInCubic")], R_elbow=[(0, 100), (h, 3, "easeInCubic")], twist=[(0, 34), (h, -28, "easeInCubic")], L_arm=-20, L_elbow=80, L_hip=30, L_knee=70, R_hip=-24, R_knee=40, glow=2, **FIST), nikt(headYaw=[(0, 0), (h, 0), (h + 4, 34, "easeOutCubic")], headRoll=[(h, 0), (h + 4, 22, "easeOutCubic")], lean=[(h, 4), (h + 6, -14, "easeOutCubic")], jaw=[(h, 8), (h + 4, 40)], x=[(h, 0), (h + 8, -5, "easeOutCubic")]), *hit([4, 88, -158], h, "blue", 12), V("slash", pos=[8, 78, -128], r=34, a0=-20, a1=150, rot=[0, 90, 0], on=0, sweep=5, life=14, pal="blue"), V("bolts", a=[4, 88, -156], b=[10, 130, -150], n=7, w=0.4, spread=70, on=h, off=h + 18), V("speedlines", at=[0.5, 0.5], k=0.4, color="#d8f0ff", on=h, off=h + 12)], (), [("cios", h, 9), ("grzmot", h + 1, 4), ("gruz", h + 4, 2)], blur=[(1, 5)])
cu = at(10, 2)
S("szyby", cu, "bleki", [], cam([6, 11, 14], [0, 13, -50], [4, 10, 18], [0, 12, -50], shake=SH(0, 40, 1.8)), [V("flash", on=0, life=6, k=0.4, color="#d8f0ff"), V("shockwave", pos=[0, 14, -80], size=120, on=-4, life=26, pal="blue"), V("debris", pos=[0, 15, -48], n=320, power=0.75, size=0.75, on=1, area=88, areaY=20, dir=[0, 0.1, 1.4], spread=0.5, colors=GLASS, emissive="#3a5a78"), V("debris", pos=[0, 18, -52], n=70, power=0.8, size=2, on=2, area=90, areaY=8, dir=[0, 0, 1], colors=ROOFS)], [crowd([-14, -18, 14, -6], 14, "scared", 9)], [("trzask", 0, 6), ("trzask", 5, 5), ("trzask", 11, 4), ("krysztal", 3, 0), ("gruz", 2, 1)], params={"lit": 0.8})
cu = at(10, 6) + 14; n = at(11) - cu
S("odwraca", cu, "fiolet", [], cam([-12, 118, -96], [-3, 106, -178], [-9, 117, -106], ease="linear"), [nikt(headYaw=[(0, 34), (14, 34), (n - 6, -3, "easeInOutSine")], headRoll=[(0, 22), (14, 22), (n - 6, 0)], lean=6, headPitch=4, jaw=[(0, 30), (n - 14, 4), (n, 22)]), V("steam", pos=[8, 100, -165], count=10, spread=20, rise=24, size=20, period=60, opacity=0.35, color="#6a6a98"), V("debris", pos=[8, 98, -162], n=30, power=0.3, size=1.3, on=-10, area=16)], (), [("zgrzyt", 12, -2), ("puls", n - 10, 1)])
# ================================================================ 11. urósł
cu = at(11); n = at(11, 3) + 20 - cu
S("urosl", cu, "fiolet", [A("zero", 0, 0, 180, "cool")], cam([0.6, 2.8, 9.6], [0, 34, -70], [0.4, 2.4, 9.0], [0, 48, -80], fov=52, shake=RUMBLE(0.5)), [nikt((0, -24, -190), 13, grow=[(0, 1), (L(c(11, 2), c(11)), 1.02), (n, 1.6, "easeOutCubic")], glow=[(0, 1), (n, 1.9)], lean=12, L_arm=[(0, 16), (n, 50)], R_arm=[(0, 16), (n, 50)], L_roll=[(0, 22), (n, 60)], R_roll=[(0, 22), (n, 60)], jaw=[(0, 10), (n, 44)]), VRIFT(), V("debris", pos=[0, 2, -110], n=80, power=1.5, size=3.4, on=22, area=110, colors=ROOFS)], [crowd([-18, -28, 18, -16], 14, "scared", 11)], [("dudnienie", 0, 3), ("ryk_nikt", 24, 5), ("gruz", 26, 0)])
# --- walka bez słów, część 2 (ok. 11 s)
T0, T1 = cu + n, at(12); D = T1 - T0
B = [0, 1.15, 2.2, 3.6, 4.6, 5.7, 6.7, 8.3, 9.5, 99]; k_ = D / 30 / 10.9; tb = [T0 + round(b * 30 * k_) for b in B[:-1]] + [T1]
BIG = lambda **k: nikt((0, -26, -196), 18, **{**dict(glow=1.3), **k})
cu = tb[0]
S("pazury", cu, "fiolet", [], cam([26, 70, -40], [-6, 104, -180], [20, 74, -52], [0, 106, -180], fov=56, shake=RUMBLE(0.5)), [BIG(R_arm=[(0, 60), (24, 158, "easeOutCubic")], R_roll=[(0, 30), (24, 46)], R_elbow=[(0, 20), (24, 60)], R_grip=[(0, 0.6), (20, 0.05)], twist=[(0, 0), (26, -26)], jaw=[(0, 20), (12, 56)], headPitch=-6), V("flare", pos=[-30, 160, -170], size=60, color="#c07aff", lit=[{"f": 16, "v": 0}, {"f": 26, "v": 1}]), VRIFT(), V("bolts", a=[-60, 230, -210], b=[-32, 160, -175], n=4, w=0.8, spread=24, color="#c890ff", on=8)], (), [("ryk_nikt", 0, 5), ("grzmot", 8, 0)])
cu = tb[1]; h = 9
S("zamach", cu, "fiolet", [], cam([-116, 72, -34], [2, 62, -144], [-106, 70, -40], [6, 58, -138], fov=62, shake=SH(h, 26, 2.6)), [BIG(R_arm=[(0, 150), (h, 60, "easeInCubic"), (h + 8, 30)], R_roll=[(0, 40), (h, -34, "easeInCubic")], R_elbow=20, R_grip=0.2, twist=[(0, -26), (h, 30, "easeInCubic")], lean=[(0, 10), (h, 38, "easeInCubic")], jaw=44), mount([4, 0, -112], 7.4, 180, L_arm=[(0, 60), (6, 110)], R_arm=[(0, 60), (6, 110)], L_elbow=90, R_elbow=90, lean=[(h, 0), (h + 5, -34, "easeOutCubic")], z=[(h, 0), (h + 22, 40, "easeOutCubic")], y=[(h, 0), (h + 22, 22, "easeOutCubic")], headPitch=[(h, 0), (h + 4, -30)], **FIST), *[V("slash", pos=[2, 62 + 7 * i, -128], r=40 - 3 * i, a0=165, a1=-15, rot=[78, 0, -14 + 5 * i], on=h - 4, sweep=5, life=14, pal="violet", w=0.22) for i in (-1, 0, 1)], *hit([4, 56, -118], h, "violet", 13)], (), [("whoosh_air", 2, 7), ("cios", h, 9), ("trzask", h + 1, 5), ("grzmot", h + 2, 0)], params=FIGHT, blur=[(h - 4, h + 1)])
cu = tb[2]; n = tb[3] - cu
S("nadMiastem", cu, "fiolet", [A("zeroMoc", 0, 2, 180, "cool", wind=3)], cam([1.2, 2.2, 9.5], [0, 20, -40], [0.9, 2.0, 8.4], [0, 42, -14], fov=62, ease="easeInOutSine", shake=RUMBLE(0.4)), [mount([-4, 10, -104], 7.4, 20, z=[(0, 0), (n, 118, "linear")], y=[(0, 0), (n // 2, 34, "easeOutCubic"), (n, 30, "easeInCubic")], tip=[(0, -40), (n, -118, "linear")], L_arm=[(0, 120), (n, 160)], R_arm=[(0, 150), (n, 100)], L_hip=[(0, 60), (n, 20)], R_hip=[(0, 20), (n, 70)], L_knee=40, R_knee=30, L_grip=0.2, R_grip=0.2), V("debris", pos=[-4, 34, -70], n=90, power=0.7, size=2.2, on=-4, area=40, areaY=24, dir=[0, 0.2, 2.2], colors=ROOFS), V("speedlines", at=[0.5, 0.7], k=0.25, color="#d0b0ff"), BIG(jaw=40, lean=20)], (), [("whoosh_air", 6, 6), ("wiatr", 0, 3), ("whoosh_air", 22, 6)], params=FIGHT)
cu = tb[3]; h = 5
S("ladowanie", cu, "bleki", [], cam([-26, 13, 26], [0, 24, -62], [-20, 9, 18], [0, 20, -70], fov=60, shake=SH(h, 30, 3.0)), [mount([0, 0, -58], 7.4, 0, y=[(0, 34), (h, -12, "easeInCubic")], z=[(h, 0), (h + 24, -22, "easeOutCubic")], tip=[(0, -30), (h, 0)], lean=[(0, 0), (h, 44, "easeInCubic")], headPitch=20, L_hip=80, L_knee=90, R_hip=0, R_knee=88, R_arm=[(0, 120), (h, 48)], R_elbow=6, L_arm=-30, L_elbow=40, R_grip=0.1, L_grip=1), V("blast", pos=[0, 1, -52], size=15, pal="blue", on=h, life=30), V("shockwave", pos=[0, 1, -58], size=80, on=h, life=26, pal="blue"), V("debris", pos=[0, 2, -58], n=170, power=1.5, size=3.0, on=h, area=36, colors=ROOFS), V("invert", at=[h]), V("steam", pos=[0, 3, -50], count=20, spread=70, rise=14, size=26, period=70, opacity=0.3, color="#5a648a")], (), [("cios", h, 9), ("gruz", h + 1, 4), ("zgrzyt", h + 6, 2)], params=FIGHT, blur=[(1, h)])
cu = tb[4]; n = tb[5] - cu
S("laduje", cu, "bleki", [], cam([-22, 22, 14], [0, 40, -84], [-12, 34, -8], [0, 46, -84], shake=RUMBLE(0.45)), [mount([0, 0, -84], 7.4, 0, lean=[(0, 30), (n - 6, -8)], y=[(0, -10), (n - 8, 0)], headPitch=[(0, 26), (n - 6, -2)], jaw=[(8, 4), (n, 40)], L_arm=[(0, 10), (n - 6, 30)], R_arm=[(0, 10), (n - 6, 30)], L_roll=[(0, 14), (n - 6, 50)], R_roll=[(0, 14), (n - 6, 50)], glow=[(0, 1), (n, 1.7)], **FIST), {**aura(0, -90, "blue", 2, r=26, h=100, gain=0.28), "lamp": 60, "front": 0}, V("flare", pos=[0, 14 * 7.4 * 0.42, -72], size=34, color="#8fd0ff", lit=[{"f": 4, "v": 0}, {"f": n, "v": 1}]), V("drain", **{"from": [0, 60, 10], "to": [0, 42, -74]}, n=110, pal="blue", size=0.9, area=60, swirl=16, speed=1.4), BRIFT()], (), [("ladowanie", 0, 7), ("aura", 0, 3)], params=FIGHT)
BL, VL = dict(pal="blue", r=2.2, lamp=160, gain=0.6), dict(pal="violet", r=2.8, lamp=160, gain=0.6)
cu = tb[5]
S("strzelaja", cu, "bleki", [], cam([84, 44, 6], [2, 62, -120], [76, 46, 0], [2, 68, -126], fov=62, shake=SH(3, 30, 1.6)), [mount([4, 0, -62], 7.4, 180, lean=-4, L_arm=-34, R_arm=-34, L_roll=44, R_roll=44, jaw=30, glow=2.4, stance=14, **FIST), BIG(jaw=[(0, 20), (10, 54)], lean=16, glow=2), V("beam", **{"from": [4, 46, -74], "to": [1, 104, -146]}, on=3, grow=5, **BL), V("flash", on=3, life=5, k=0.5, color="#c8e8ff"), V("flare", pos=[4, 46, -74], size=26, color="#8fd0ff"), VRIFT()], (), [("promien", 2, 8), ("ryk_nikt", 0, 3)], params=FIGHT)
cu = tb[6]; n = tb[7] - cu
_rb = [{"f": 0, "v": 0.3}, {"f": 14, "v": 0.62, "ease": "easeOutCubic"}, {"f": 26, "v": 0.45}, {"f": 38, "v": 0.58}, {"f": n, "v": 0.38}]
S("starcie", cu, "fiolet", [], cam([112, 70, 14], [2, 66, -122], [84, 58, 26], [2, 68, -118], fov=64, ease="linear", shake=[*SH(8, 30, 2.0), *RUMBLE(0.6)]), [mount([4, 0, -62], 7.4, 180, lean=8, L_arm=-34, R_arm=-34, L_roll=44, R_roll=44, jaw=30, glow=2.4, stance=14, z=[(0, 0), (n, 6)], **FIST), BIG(jaw=54, lean=16, glow=2, L_roll=60, R_roll=60),
  V("beam", **{"from": [4, 46, -74], "to": [1, 104, -146]}, on=-20, reach=_rb, **BL), V("beam", **{"from": [1, 104, -146], "to": [4, 46, -74]}, on=2, grow=7, reach=[{"f": q["f"], "v": round(1 - q["v"], 3), "ease": q.get("ease", "linear")} for q in _rb], **{**VL, "r": 3.4, "gain": 0.75}), V("bolts", a=[2, 75, -110], b=[2, 115, -110], n=7, w=0.45, spread=60, on=9, color="#e0d0ff"), V("shockwave", pos=[2, 75, -110], size=70, on=9, life=22, pal="gold"), V("shockwave", pos=[2, 75, -110], size=60, on=30, life=22, pal="violet"), V("flash", on=9, life=6, k=0.6), V("invert", at=[9, 10])], (), [("promien", 0, 7), ("cios", 9, 8), ("promien", 24, 7), ("grzmot", 12, 3)], params=FIGHT)
cu = tb[7]; n = tb[8] - cu
S("wichura", cu, "fiolet", [A("zeroMoc", 0, 0, 0, "grittedAngry", clips=["fists"], wind=5)], cam([-1.3, 3.8, 9], [0, 7.2, -10], [-0.9, 3.9, 7.6], [0, 6.6, -10], fov=52, shake=RUMBLE(0.7)), [aura(0, 0, "blue", h=11, gain=0.45), V("blast", pos=[0, 40, -96], size=11, pal="violet", on=-6, life=60), V("beam", **{"from": [-70, 36, -96], "to": [0, 40, -96]}, on=-20, **{**BL, "gain": 0.3, "r": 1.6}), V("beam", **{"from": [70, 44, -96], "to": [0, 40, -96]}, on=-20, **{**VL, "gain": 0.3, "r": 2.0}), V("debris", pos=[0, 8, -20], n=90, power=0.8, size=0.7, on=-6, area=40, areaY=16, dir=[0, 0.2, 2.0], g=0.012, colors=ROOFS)], (), [("wiatr", 0, 6), ("promien", 0, 5)], params=FIGHT)
cu = tb[8]; n = tb[9] - cu
S("polyka", cu, "fiolet", [], cam([-24, 116, -66], [0, 98, -176], [-15, 112, -88], [0, 96, -178], shake=RUMBLE(0.55)), [BIG(jaw=[(0, 40), (10, 60), (n - 12, 60), (n - 7, 0, "easeInCubic")], lean=16, headPitch=-4, glow=[(0, 1.4), (n - 8, 3.0), (n, 1.6)], grow=[(0, 1), (n - 8, 1), (n, 1.06)]), V("beam", **{"from": [20, 44, -60], "to": [0, 89, -164]}, on=-20, off=n - 10, **{**BL, "gain": 0.22, "r": 3.0, "lamp": 90}), V("drain", **{"from": [12, 66, -112], "to": [0, 90, -174]}, n=140, pal="blue", size=1.3, area=20, swirl=8, off=n - 14), V("flash", on=n - 8, life=5, k=0.4, color="#c8a0ff")], (), [("promien", 0, 4), ("ladowanie", 0, 3), ("lup", n - 8, 6), ("gasnie", n - 6, 2)])
# ================================================================ 12-13. ręka ugrzęzła, najada się
cu = at(12); h = L(c(12, 4), c(12)); n = at(13) - cu
S("ugrzezla", cu, "fiolet", [], cam([112, 88, -50], [2, 62, -146], [98, 82, -62], [2, 62, -148], fov=54, shake=[*SH(h, 24, 2.2), *RUMBLE(0.3)]), [mount([14, 6, -132], 7.4, 180, z=[(0, 30), (h, 0, "easeInCubic")], y=[(0, 0), (h // 2, 18), (h, 0, "easeInCubic")], R_arm=[(0, -40), (h, 92, "easeInCubic")], R_elbow=[(0, 100), (h, 2, "easeInCubic")], twist=[(0, 30), (h, -20, "easeInCubic"), (h + 14, -8), (h + 24, -22), (h + 34, -8)], L_arm=[(h, -20), (h + 12, 80)], L_elbow=60, lean=[(h, 6), (h + 14, -10), (h + 24, 4), (h + 34, -10)], jaw=[(h, 6), (h + 10, 34)], glow=[(h, 2), (n, 1)], **FIST), BIG(lean=[(0, 6), (h + 10, 12), (n, 24)], headPitch=[(h, 6), (n, 30)], jaw=[(h, 10), (n, 36)], glow=[(h, 1.2), (n, 2.2)]),
  V("shockwave", pos=[0, 62, -168], size=34, on=h, life=16, pal="violet", tilt=[1.571, 0, 0]), V("invert", at=[h]), V("drain", **{"from": [10, 50, -128], "to": [0, 62, -186]}, n=160, pal="blue", size=1.4, area=16, swirl=7, on=h + 6)], (), [("whoosh_air", h - 8, 5), ("lup", h, 9), ("ladowanie", h + 8, 4), ("ryk_nikt", h + 14, 0)], params=FIGHT, blur=[(h - 3, h)])
cu = at(13); n = at(14) - cu
S("najada", cu, "fiolet", [], cam([-34, 78, -28], [-2, 84, -166], [-27, 79, -38], [0, 82, -168], shake=RUMBLE(0.35)), [BIG(lean=30, headPitch=[(0, 26), (n, 16)], jaw=[(0, 20), (12, 40), (24, 20), (36, 44)], glow=[(0, 1.2), (12, 2.4), (24, 1.4), (36, 2.8)], grow=[(0, 1), (n, 1.1)]), V("drain", **{"from": [0, 40, -110], "to": [0, 64, -180]}, n=150, pal="blue", size=1.4, area=20, swirl=10), VRIFT()], (), [("puls", 0, 5), ("puls", 14, 5), ("puls", 28, 6), ("ryk_nikt", 20, -2)], params=FIGHT)
# ================================================================ 14. licznik spada
cu = at(14); ks = [L(c(14, j), c(14)) for j in (4, 5, 6)]; n = at(14, 5) - cu
S("licznik", cu, "bleki", [A("zero", -2.4, -3.0, 180, "cool")], cam([1.4, 3.6, 6.0], [0, 7.2, -9], [0.6, 4.2, 4.0], [0, 8.2, -9], ease="easeInOutSine", shake=RUMBLE(0.25)), CRY(lit=[{"f": 0, "v": 1.4}, {"f": n, "v": 0.9}], crack=-40, glitch=True, keys=[{"f": 0, "t": "99"}, {"f": ks[0] // 3, "t": "91"}, {"f": 2 * ks[0] // 3, "t": "82"}, {"f": ks[0], "t": "70"}]), (), [("click", ks[0] // 3, 0), ("click", 2 * ks[0] // 3, 0), ("puls", ks[0], 3)])
cu = at(14, 5); q1, q2 = L(c(14, 6), c(14, 5)), at(15) - cu
S("gasnie", cu, "bleki", [A("zeroMoc", 0, 0, 0, "coolAngry", clips=["fists"], faces=[(c(14, 6), "grittedAngry")])], cam([0.9, 4.6, 9.2], [0, 5.4, 0], [0.7, 4.7, 7.6], [0, 5.2, 0], shake=RUMBLE(0.3)), [aura(0, 0, "blue", gain=0.5, off=q1 + 6), V("counter", pos=[0, 7.7, -1], size=1.6, color="#7fd0ff", glitch=True, keys=[{"f": 0, "t": "40"}, {"f": q1 // 2, "t": "25"}, {"f": q1, "t": "10"}]), V("drain", **{"from": [0, 4, -1], "to": [8, 22, -30]}, n=110, pal="blue", size=0.28, area=4, swirl=2)], BACK(8, "scared", 13), [("puls", 0, 3), ("puls", q1, 5), ("gasnie", q1, 2)])
# ================================================================ 15. góra gaśnie
cu = at(15); h = L(c(15, 4), c(15)); n = at(15, 5) - cu
S("kolana", cu, "ciemno", [], cam([-36, 18, 22], [0, 40, -80], [-30, 12, 14], [0, 30, -80], shake=[*SH(h, 26, 2.4)], ease="easeInOutSine"), [mount([0, 0, -80], 7.4, 20, y=[(0, 0), (h, -12.5, "easeInCubic")], lean=[(0, 4), (h, 10), (h + 10, 34)], L_hip=[(0, 6), (h, 4)], R_hip=[(0, 6), (h, 4)], L_knee=[(0, 10), (h, 90, "easeInCubic")], R_knee=[(0, 10), (h, 90, "easeInCubic")], L_arm=10, R_arm=10, L_elbow=10, R_elbow=10, headPitch=[(0, 0), (h + 10, 30)], glow=[(0, 0.9), (h + 12, 0.25)], L_grip=0.2, R_grip=0.2), nikt((0, -26, -215), 18, lean=20, jaw=30), V("shockwave", pos=[0, 1, -72], size=66, on=h, life=26, pal="blue", dome=False), V("debris", pos=[0, 1, -70], n=110, power=1.0, size=2.6, on=h, area=50, colors=ROOFS), V("steam", pos=[0, 2, -56], count=16, spread=70, rise=10, size=26, period=80, opacity=0.35, color="#4a5070")], (), [("cios", h, 6), ("gruz", h + 2, 2)], params=FIGHT)
cu = at(15, 5); n = at(16) - cu
S("oczyGasna", cu, "ciemno", [], cam([-12, 40, -12], [4, 38, -66], [-10, 39, -18], [4, 37, -66]), [mount([0, -12.5, -80], 7.4, 12, lean=24, headPitch=14, eyes=[(0, 0.9), (n - 14, 0.35), (n - 6, 0)], glow=[(0, 0.5), (n - 4, 0)], L_knee=90, R_knee=90, L_hip=4, R_hip=4)], (), [("gasnie", 4, 3), ("puls", n - 8, 2)], params=FIGHT)
# ================================================================ 16. łapa
cu = at(16); n = at(16, 5) - 6 - cu
S("lapa", cu, "fiolet", [A("zero", 0, 2, 180, "cool")], cam([0.4, 2.6, 10.4], [0, 14, -20], [0.3, 2.2, 9.2], [0, 16, -20], fov=58, shake=RUMBLE(0.45)), [nikt((25, -62, -84), 12, R_arm=[(0, 122), (n, 92, "easeInOutSine")], R_elbow=[(0, 30), (n, 4)], R_roll=2, R_grip=[(0, 0.6), (14, 0.0), (n, 0.3)], lean=[(0, 0), (n, 6)], jaw=[(0, 14), (n, 44)], headPitch=-10, headYaw=-14), VRIFT()], (), [("dudnienie", 0, 4), ("zgrzyt", 6, 0), ("wiatr", 0, 2)], params=FIGHT)
# ================================================================ 17-19. Kasjan
HORN = lambda x, z, **k: V("horn", pos=[x, 2.2, z], h=3.6, r=0.42, lean=-10, **k)
# ---------------------------------------------------------------- pauza (Michał 23.12: w połowie prośba o lajka): świat staje i szarzeje, Zero mówi do widza
SZARY = {**VIO, "post": {**VIO["post"], "grade": {**VIO["post"]["grade"], "saturation": 0.1}}}
STOI = lambda **k: nikt((25, -62, -84), 12, R_arm=92, R_elbow=4, R_roll=2, R_grip=0.3, lean=6, jaw=44, headPitch=-10, headYaw=-14, **k)
cu = at(16, 5) - 6; n = at(16, 7) - cu
S("pauza", cu, SZARY, [A("zero", 0, 2, 180, "cool")], cam([0.3, 2.2, 9.2], [0, 16, -20], [0.3, 2.2, 9.2], [0, 16, -20], fov=58), [STOI(), V("counter", pos=[0, 9.6, 0], size=4.2, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 4, "t": "pauza"}])], (), [("click", 3, 6)], params=FIGHT)
cu = at(16, 7); n = at(16, 13) - cu; h = at(16, 11) - cu
S("lajk", cu, SZARY, [A("zero", 0, 2, 0, "cool", faces=[(c(16, 9), "coolSmirk")], talk=[c(16, 7) + q for q in range(6)], clips=["calm", ("holdUp", max(0, h - 4))])], cam([0.5, 4.9, 12.2], [0, 5.0, 0], [0.3, 4.9, 10.6], [0, 4.8, 0], ease="easeInOutSine"), [STOI(), V("counter", pos=[0, 8.3, 0], size=1.9, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "pauza"}, {"f": h, "t": "lajk"}])], (), [("dzyn", h, 2)], params=FIGHT)
cu = at(16, 13); n = at(17) - cu
S("graj", cu, SZARY, [A("zero", 0, 2, 180, "cool")], cam([0.3, 2.2, 9.2], [0, 16, -20], [0.3, 2.3, 8.6], [0, 16, -20], fov=58), [STOI(), V("counter", pos=[0, 9.6, 0], size=4.2, color="#ffffff", gain=0.82, solid=True, keys=[{"f": 0, "t": "graj"}])], (), [("click", 0, 6), ("whoosh_air", max(0, n - 10), 6)], params=FIGHT)
cu = at(17); n = at(17, 4) - cu
S("kasjanBiegnie", cu, "czerw", [A("kasjan", -3.6, -2.4, face="grittedAngry", clips=["runLeaning"], to=[2.2, 1.5], wind=4), A("zero", 4.6, -5, -60, "cool")], cam([1.4, 3.4, 11.5], [-1.0, 4.0, 0], [2.0, 3.6, 10.0], [1.4, 4.2, 0], shake=RUMBLE(0.35)), [V("horn", pos=[-2.0, 2.6, -1.0], h=3.6, r=0.42, lean=-10, follow=0)], BACK(6, "scared", 14), [("kroki", 0, 0), ("whoosh_air", 2, 0)])
cu = at(17, 4); n = at(18) - cu
S("rog", cu, "czerw", [A("kasjan", 0, 0, 0, "coolAngry", clips=[("holdUp", 0)], wind=3)], cam([-1.4, 3.6, 8.8], [-0.4, 5.0, 0], [-1.0, 3.8, 7.2], [-0.4, 5.2, 0]), [V("horn", pos=[-1.7, 4.0, 1.9], h=3.4, r=0.4, lean=-8), V("flare", pos=[-1.7, 4.6, 2.1], size=4.5, color="#ff5a3a", lit=[{"f": 0, "v": 0.3}, {"f": n, "v": 1}]), aura(0, 0, "red", 14, r=1.9, h=8, gain=0.25), {**king([0, 0, -80], 5.6, 0, headPitch=14), "glow": "#ff2a12", "keys": K(burst=0.32, glow=1.4, jaw=20, L_arm=20, R_arm=20)}], (), [("krysztal", 0, -4), ("puls", 6, 2), ("aura", 14, 1)], params=FIGHT)
cu = at(18); n = at(19) - cu
S("naKolana", cu, "czerw", [A("kasjanMoc", 0, 0, 0, "coolAngry", talk=[c(18), c(18, 2)], clips=["fists"], wind=5, faces=[(c(18, 3), "coolSmirk")])], cam([-1.2, 4.7, 8.0], [0, 5.0, 0], [-0.9, 4.8, 6.6]), [aura(0, 0, "red", 0, gain=0.35)], BACK(6, "scared", 14), [("aura", 0, 3)])
cu = at(19); n = at(19, 2) - cu
S("klekam", cu, "czerw", [A("zero", 0, 0, 0, "cool", clips=[("kneel", 4)])], cam([0.9, 4.0, 9.0], [0, 4.4, 0], [0.8, 3.5, 7.4], [0, 3.6, 0], ease="easeInOutSine"), (), BACK(8, "nervous", 15), [("lup", 9, -3)])
cu = at(19, 2)
S("spodnie", cu, "czerw", [A("zero", 0, 0, 0, "deadpan", clips=[("kneel", -20)], faces=[(c(19, 4), "cool")])], cam([0.7, 2.0, 6.2], [0, 1.6, 0], [0.6, 3.0, 6.2], [0, 3.4, 0], ease="easeInOutSine"), [V("steam", pos=[0, 0.2, 1.2], count=8, spread=4, rise=1.4, size=1.6, period=40, opacity=0.4, color="#8a7a98")], (), [("pac", 2, 0), ("dzyn", 14, -4)])
# ================================================================ 20. pięść Króla
cu = at(20); n = at(20, 6) - cu; h = L(c(20, 3), c(20))
S("nadGlowa", cu, "czerw", [A("zero", 0, 1, 180, "cool", clips=[("kneel", -20)])], cam([-0.6, 1.8, 8.6], [0, 9, -20], [-0.4, 1.6, 8.0], [0, 14, -40], fov=60, shake=SH(h, 26, 2.6)), [king([-13, -26, 27], 6, 180, z=[(0, 36), (h + 2, 0, "easeInCubic"), (n, -3)], R_arm=[(0, 60), (h, 88, "easeInCubic")], R_elbow=[(0, 90), (h, 2, "easeInCubic")], lean=[(0, 0), (h, 6)], L_arm=-20, L_elbow=80), nikt((0, -40, -150), 15, R_arm=80, R_elbow=20, R_grip=0.1, lean=26, jaw=[(h, 40), (h + 6, 10)], headPitch=-4), V("speedlines", at=[0.5, 0.55], k=0.45, color="#ffb0a0", on=h - 6), V("debris", pos=[0, 1, 0], n=50, power=0.5, size=0.6, on=h - 4, area=14, dir=[0, 0, -1.4])], (), [("whoosh_air", h - 6, 9), ("ryk_krol", h - 4, 3)], params=FIGHT, blur=[(h - 4, h + 2)])
cu = at(20, 6); h = 5; n = at(20, 7) + 22 - cu
RIFT = lambda **k: V("rift", pos=[0, 250, -330], size=420, pal="red", **k)
S("krolTrafia", cu, "czerw", [], cam([-104, 92, -62], [2, 84, -156], [-94, 94, -72], [0, 88, -158], fov=60, shake=SH(h, 30, 3.0)), [king([-8, 6, -122], 9, 180, z=[(0, 26), (h, 0, "easeInCubic")], y=[(0, -14), (h, 0)], R_arm=[(0, -30), (h, 104, "easeInCubic")], R_elbow=[(0, 100), (h, 3, "easeInCubic")], twist=[(0, 34), (h, -26, "easeInCubic")], L_arm=-20, L_elbow=80, jaw=44, L_hip=24, R_hip=-20, glow=2), BIG(headYaw=[(h, 0), (h + 4, -36, "easeOutCubic")], headPitch=[(h, 0), (h + 4, -24, "easeOutCubic")], lean=[(h, 12), (h + 8, -16, "easeOutCubic")], jaw=[(h, 20), (h + 3, 50)], x=[(h, 0), (h + 10, 6)]), *hit([-4, 92, -168], h, "red", 14, 10), V("slash", pos=[-10, 82, -140], r=38, a0=-20, a1=150, rot=[0, 90, 0], on=1, sweep=5, life=14, pal="red"), V("bolts", a=[-4, 92, -164], b=[-10, 140, -160], n=7, w=0.45, spread=70, on=h, off=h + 16, color="#ff8a5a"), RIFT()], (), [("cios", h, 10), ("grzmot", h + 1, 5), ("gruz", h + 5, 0)], params=FIGHT, blur=[(1, h + 1)])
T0, T1 = cu + n, at(21); tb = [T0 + round((T1 - T0) * k) for k in (0, 0.3, 0.62)]
cu = tb[0]
S("krolRyk", cu, "czerw", [], cam([-7, 56, -52], [0, 74, -112], [-4, 60, -66], [0, 75, -112], shake=RUMBLE(0.5)), [king([0, 0, -112], 8.8, 0, jaw=[(0, 8), (8, 48)], headPitch=[(0, 16), (8, -4)], L_arm=50, R_arm=50, L_elbow=85, R_elbow=85, L_roll=40, R_roll=40, glow=[(0, 1), (12, 2.2)]), {**aura(0, -118, "red", 2, r=28, h=110, gain=0.5), "front": 0}, V("bolts", a=[-50, 180, -170], b=[-34, 60, -140], n=4, w=0.9, spread=20, color="#ff6a4a"), RIFT()], (), [("ryk_krol", 2, 6), ("aura", 0, 3)], params=FIGHT)
cu = tb[1]; h = 16
S("podbrodkowy", cu, "czerw", [], cam([104, 52, -36], [0, 74, -152], [94, 42, -44], [0, 92, -156], fov=62, shake=[*SH(4, 8, 1.6), *SH(h, 26, 3.0)]), [king([2, 0, -128], 9, 180, L_arm=[(0, 40), (4, 90, "easeInCubic"), (9, 0)], L_elbow=[(0, 90), (4, 5, "easeInCubic"), (9, 80)], R_arm=[(6, -40), (h, 150, "easeInCubic")], R_elbow=[(6, 90), (h, 30, "easeInCubic")], twist=[(0, -20), (4, 20), (10, 34), (h, -20, "easeInCubic")], lean=[(6, 24), (h, -14, "easeInCubic")], y=[(8, -8), (h, 14, "easeInCubic")], jaw=40, glow=2), BIG(lean=[(4, 10), (6, 18), (h, 20), (h + 6, -6, "easeOutCubic")], headPitch=[(h, 10), (h + 4, -30, "easeOutCubic"), (n, -22)], jaw=[(h, 30), (h + 2, 0), (h + 8, 40)], y=[(h, 0), (h + 10, 8, "easeOutCubic")]), V("shockwave", pos=[0, 62, -162], size=36, on=4, life=14, pal="red", tilt=[1.571, 0, 0]), V("blast", pos=[0, 60, -166], size=9, pal="red", on=4, life=18, n=5), *hit([0, 90, -164], h, "gold", 13, 9), V("slash", pos=[2, 74, -146], r=36, a0=-80, a1=100, rot=[0, 90, 0], on=h - 5, sweep=6, life=14, pal="red")], (), [("cios", 4, 5), ("whoosh_air", 9, 4), ("cios", h, 10), ("grzmot", h, 4), ("trzask", h + 1, 3)], params=FIGHT, blur=[(2, 4), (h - 4, h + 1)])
cu = tb[2]; n = T1 - cu
S("lapieKrola", cu, "fiolet", [], cam([-92, 90, -34], [2, 78, -152], [-80, 92, -46], [2, 82, -154], fov=58, shake=[*SH(12, 20, 2.0), *RUMBLE(0.3)]), [king([0, 10, -138], 8, 180, R_arm=[(0, -30), (10, 92, "easeInCubic")], R_elbow=[(0, 100), (10, 4, "easeInCubic")], y=[(14, 0), (n, 16)], L_arm=[(14, 10), (20, 120), (28, 90), (36, 130)], L_hip=[(16, 0), (22, 40), (28, 0), (34, 40)], R_hip=[(16, 40), (22, 0), (28, 40), (34, 0)], jaw=40), BIG(L_arm=[(0, 40), (11, 78, "easeInCubic")], R_arm=[(0, 40), (11, 78, "easeInCubic")], L_roll=[(0, 60), (11, -8, "easeInCubic")], R_roll=[(0, 60), (11, -8, "easeInCubic")], L_elbow=40, R_elbow=40, L_grip=[(8, 0), (13, 0.7)], R_grip=[(8, 0), (13, 0.7)], lean=22, headPitch=[(0, -20), (14, 16)], jaw=[(14, 10), (n, 56)]), V("shockwave", pos=[0, 74, -148], size=40, on=11, life=16, pal="violet", tilt=[1.571, 0, 0]), V("invert", at=[11]), VRIFT()], (), [("whoosh_air", 2, 4), ("lup", 11, 9), ("ryk_nikt", 16, 4)], params=FIGHT, blur=[(8, 11)])
# ================================================================ 21-22. trzy sekundy
cu = at(21); n = at(22) - cu
S("zjadaKrola", cu, "fiolet", [], cam([-14, 122, -84], [0, 100, -176], [-10, 118, -98], [0, 98, -178], shake=[*RUMBLE(0.4), *SH(n - 16, 14, 1.6)]), [BIG(jaw=[(0, 58), (n - 20, 58), (n - 16, 0, "easeInCubic"), (n - 8, 0), (n - 4, 8)], headPitch=-6, lean=14, glow=[(0, 1.4), (n - 16, 2.8), (n, 1.4)]), king([0, 62, -156], 3.4, 180, y=[(0, 10), (n - 18, 0, "easeInCubic")], burst=[(0, 0.05), (n - 18, 0.95, "linear")], L_arm=150, R_arm=150, jaw=44), V("drain", **{"from": [0, 88, -146], "to": [0, 92, -178]}, n=170, pal="red", size=1.4, area=24, swirl=8, off=n - 24)], (), [("ryk_krol", 0, 2), ("ladowanie", 0, 3), ("lup", n - 16, 7), ("dzyn", n - 4, -6)])
cu = at(22)
S("wystarczyly", cu, "ciemno", [A("zero", 0, 0, 0, "cool", clips=["calm"], faces=[(c(22, 1), "coolSmirk")])], cam([0.7, 4.8, 8.0], [0, 4.75, 0], [0.5, 4.8, 6.2], [0, 4.8, 0], ease="easeInOutSine"), [V("embers", count=30, area=[-8, -10, 8, 3])], (), [("puls", L(c(22, 1), c(22)), 4)])
# ================================================================ 23. prawdziwe zero
cu = at(23); h = L(c(23, 4), c(23)); n = at(23, 5) - cu
S("gasi", cu, "bleki", [A("zeroMoc", 0, 0, 0, "cool", faces=[(c(23, 4), "blank"), (c(23, 5), "cool")])], cam([-0.8, 4.4, 9.4], [0, 5.2, 0], [-0.6, 4.6, 8.0], [0, 5.0, 0]), [aura(0, 0, "blue", gain=0.5, off=h + 4), V("shockwave", pos=[0, 0.1, 0], size=16, on=h, life=20, pal="blue", dome=False), V("counter", pos=[0, 7.7, -1], size=1.6, color="#7fd0ff", keys=[{"f": 0, "t": "10"}, {"f": h // 3, "t": "07"}, {"f": 2 * h // 3, "t": "03"}, {"f": h, "t": "00"}])], (), [("aura", 0, 0), ("click", h // 3, 0), ("click", 2 * h // 3, 0), ("gasnie", h, 5)])
cu = at(23, 5); n = at(24) - cu
S("prawdziwe", cu, "ciemno", [A("zero", 0, 0, 180, "cool")], cam([0.4, 3.4, 11], [0, 12, -20], [0.3, 3.0, 13], [0, 15, -24], fov=54, ease="easeInOutSine"), [nikt((0, -30, -150), 14, lean=30, headPitch=[(0, 14), (n, 24)], headRoll=[(0, 0), (n, 14)], jaw=20, glow=0.9), V("counter", pos=[0, 7.0, 0], size=1.5, color="#8a94b8", gain=0.9, keys=[{"f": 0, "t": "00"}])], (), [("wiatr", 0, 0), ("dudnienie", 0, 0)], params={"lit": 0.1})
# ================================================================ 24-25. pięść staje przed nosem
cu = at(24); n = at(24, 5) - cu
S("zaladunek", cu, "fiolet", [], cam([24, 48, -40], [-4, 96, -172], [18, 56, -56], [-2, 98, -172], fov=54, shake=RUMBLE(0.55)), [BIG(R_arm=[(0, 40), (n - 8, 165), (n, 120, "easeInCubic")], R_elbow=[(0, 40), (n - 8, 100), (n, 30, "easeInCubic")], R_grip=1, twist=[(0, 0), (n - 8, -34), (n, 10, "easeInCubic")], jaw=[(0, 10), (n, 56)], lean=[(0, 0), (n - 8, -10), (n, 24, "easeInCubic")], glow=[(0, 1), (n, 2.6)]), V("flare", pos=[-34, 150, -170], size=70, color="#c07aff", lit=[{"f": 8, "v": 0}, {"f": n - 4, "v": 1.1}]), V("bolts", a=[-60, 240, -210], b=[-34, 150, -175], n=5, w=0.9, spread=20, color="#c890ff"), VRIFT()], (), [("ryk_nikt", 0, 6), ("ladowanie", 0, 4), ("whoosh_air", n - 10, 8)])
def FIST_AT(x, y, z, s, **k): return nikt((x + 5.5 * s, y - 6.4 * s, z + 2.2 * s), s, -90, R_arm=90, R_elbow=0, R_roll=0, R_grip=1, lean=0, **k)
cu = at(24, 5); h = L(c(24, 7), c(24, 5)); n = at(25) - cu
S("przedNosem", cu, "fiolet", [A("zero", -1.7, 0, 90, "cool")], cam([1.4, 5.0, 17.5], [1.4, 5.1, 0], [0.8, 5.0, 14.5], [0.9, 5.2, 0], ease="easeInOutSine", shake=[*SH(h, 12, 1.6)]), [{**FIST_AT(-0.5, 4.1, 0, 4.8), "keys": {**FIST_AT(-0.5, 4.1, 0, 4.8)["keys"], **K(x=[(0, 46), (h, 0, "easeInCubic")])}}, V("shockwave", pos=[0.6, 5, 0], size=13, on=h, life=18, pal="violet", tilt=[0, 0, 1.571], dome=False), V("debris", pos=[-2, 0.5, 0], n=46, power=0.4, size=0.5, on=h, area=8, dir=[-1.2, 0.3, 0]), V("steam", pos=[-3, 1, 0], at=h, count=8, spread=9, rise=5, size=5, period=50, opacity=0.16, color="#6a5a98"), V("speedlines", at=[0.35, 0.5], k=0.4, color="#d0b0ff", off=h)], (), [("whoosh_air", 0, 9), ("wiatr", h, 4)], params=FIGHT, blur=[(1, h)])
cu = at(25); n = at(26) - cu
S("niemaCzego", cu, "ciemno", [], cam([-18, 112, -48], [0, 98, -170], [-14, 111, -62], [0, 98, -170]), [BIG(headRoll=[(0, 0), (n - 8, 26)], headPitch=12, jaw=[(0, 30), (n, 6)], eyes=[(0, 1), (12, 0.45), (16, 1), (24, 0.5), (28, 1)], glow=[(0, 1.2), (n, 0.5)], lean=20)], (), [("gasnie", 4, 0), ("zgrzyt", 8, -4)])
# ================================================================ 26. to masz Zero
cu = at(26); n = at(26, 4) - cu
S("nieMasz", cu, "ciemno", [A("zero", 0, 0, 0, "cool", talk=[c(26), c(26, 2)])], cam([0.9, 4.5, 8.4], [0, 5.3, -1], [0.7, 4.5, 7.6]), [nikt((0, -58, -58), 9.4, lean=34, headPitch=-6, headRoll=12, jaw=6, glow=0.5, L_arm=60, R_arm=60, L_roll=60, R_roll=60)], (), [("wiatr", 0, -3)], params=FIGHT)
cu = at(26, 4); n = at(27) - cu
S("toMaszZero", cu, "ciemno", [A("zero", 0, 1, 180, "coolSmirk", clips=[("holdUp", 0)])], cam([1.8, 3.4, 10.4], [0, 9, -16], [1.2, 3.2, 8.8], [0, 10, -16], fov=52), [nikt((0, -52, -60), 9.4, lean=36, headPitch=4, headRoll=[(0, 14), (n, 0)], jaw=6, glow=[(0, 0.4), (n, 1)], L_arm=60, R_arm=60, L_roll=60, R_roll=60)], (), [("krysztal", 4, -3)], params=FIGHT)
# ================================================================ 27. niebieskie oczy, wypluwa wszystko
cu = at(27); n = at(27, 5) - cu
S("niebieskie", cu, {**VIO, "lights": BLUE["lights"]}, [], cam([-9, 118, -96], [0, 106, -178], [-6, 114, -112], [0, 106, -180]), [BIG(turn=[(0, 0), (12, 0), (30, 1)], headPitch=4, jaw=[(0, 4), (n - 6, 4), (n, 26)], glow=[(12, 0.6), (30, 1.8)], eyes=[(0, 1), (8, 0.1), (12, 0.1), (18, 1)]), V("flare", pos=[0, 114, -160], size=60, color="#7fc4ff", lit=[{"f": 14, "v": 0}, {"f": 22, "v": 1}, {"f": n, "v": 0.3}])], (), [("krysztal", 14, 2), ("puls", 14, 3)])
cu = at(27, 5); n = at(28) - cu; m_ = n // 2
_sp = lambda x, z, col, sd: V("drain", **{"from": [0, 90, -166], "to": [x, 4, z]}, n=48, color=col, size=1.1, gain=1.0, area=16, swirl=22 + sd * 4, speed=1.2, on=sd)
S("wypluwa", cu, "bleki", [], cam([-10, 60, -40], [0, 84, -170], [-6, 40, 6], [0, 72, -150], fov=58, shake=[*SH(2, 20, 1.8), *RUMBLE(0.4)]), [BIG(turn=1, jaw=[(0, 20), (4, 60)], lean=[(0, -6), (5, 26, "easeOutCubic")], headPitch=-4, glow=2.2, L_roll=50, R_roll=50), _sp(-50, -60, "#ff5a3a", 0), _sp(48, -64, "#ffc23a", 1), _sp(-22, -40, "#38e08a", 2), _sp(22, -36, "#4fb4ff", 3), _sp(0, -30, "#ff6ad0", 4), V("flash", on=2, life=5, k=0.25, color="#d8f0ff"), BRIFT(on=0, grow=14)], (), [("ryk_nikt", 0, 6), ("promien", 2, 3)])
cu = cu + m_
S("wracaja", cu, "swit", [A("zero", 0, 2, 180, "cool")], cam([1.0, 3.0, 10.5], [0, 13, -24], [0.8, 2.8, 9.6], [0, 17, -28], fov=54), [{**mount([-15, -30, -50], 3.2, 14, y=[(2, 0), (18, 32, "easeOutCubic")], L_arm=[(8, 30), (20, 150)], R_arm=[(8, 30), (20, 150)], jaw=30), "glow": "#ffae2e"}, {**king([15, -30, -52], 3.0, -14, y=[(6, 0), (22, 32, "easeOutCubic")], L_arm=[(8, 30), (24, 150)], R_arm=[(8, 30), (24, 150)], jaw=36), "glow": "#38e08a"}, mount([0, -12, -92], 7.4, 0, y=[(0, 0), (n - m_, 12)], eyes=[(0, 0), (12, 0), (17, 1)], glow=[(10, 0), (24, 1.3)], jaw=[(16, 0), (26, 24)]), V("drain", **{"from": [0, 80, -120], "to": [0, 30, -60]}, n=110, color="#ffd98a", size=0.8, area=30, swirl=20, off=14)], [crowd([-16, -24, 16, -12], 12, "joy", 16, cheer=0.7)], [("aura", 2, 2), ("aura", 8, 0), ("ryk_gora", 16, 1), ("okrzyk_hej", 14, -5)], params=FIGHT)
# 28. najpierw ten wielkości kota
cu = at(28); q = L(c(28, 3), c(28)); n = at(29) - cu
S("kotekWraca", cu, "swit", [], cam([0.7, 1.1, 3.8], [0, 1.2, -1.4], [0.5, 1.05, 3.0]), [{**king([0, 0, -1.4], 0.2, 0, y=[(0, 9), (9, 0, "easeInCubic")], lean=[(8, 0), (10, 26), (16, 0)], headYaw=[(16, 0), (20, -26), (25, 26), (29, 0)], jaw=[(0, 40), (10, 8), (q, 8), (q + 4, 46), (n, 40)], R_arm=[(0, 160), (12, 14), (q, 14), (q + 4, 160)], L_arm=[(0, 160), (12, 14), (q, 14), (q + 4, 160)]), "lamp": 3}, V("shockwave", pos=[0, 0.02, -1.4], size=2.4, on=9, life=12, pal="gold", dome=False)], (), [("plum", 9, 0), ("miau", q, 0)])
# ================================================================ 29. dwa potwory
cu = at(29); n = at(29, 6) - cu
S("dwaPotwory", cu, "swit", [A("zero", 0, -2, 0, "cool", clips=["walk"], to=[0, 6])], cam([-1.2, 3.4, 17], [0, 13, -16], [-1.2, 3.2, 20], [0, 14, -14], fov=60), [mount([-13, 0, -80], 5.2, 6, z=[(0, 0), (90, 16, "linear")], headPitch=12, L_elbow=30, R_elbow=30, **step(36, 7)), nikt((19, -4, -116), 9.4, -6, turn=1, z=[(0, 0), (90, 16, "linear")], headPitch=14, jaw=4, lean=8, L_hip=[(0, -16), (18, 20), (36, -16), (54, 20), (72, -16), (90, 20)], R_hip=[(0, 20), (18, -16), (36, 20), (54, -16), (72, 20), (90, -16)])], (), [("krok", 0, 3), ("krok", 18, 3), ("krok", 36, 3)], params=FIGHT)
cu = at(29, 6); n = at(30) - cu
S("zDrogi", cu, "swit", [A("zero", 0, -6, 0, "coolSmirk", clips=["walk"], to=[0, 0]), A("kasjan", -4.4, 0.4, 50, "worried", clips=[("kneel", 10)]), A("burmistrz", 4.5, 0.2, -50, "nervous", clips=[("kneel", 14)])], cam([0.4, 3.6, 13], [0, 4.4, -2], [0.3, 3.8, 11.4]), [nikt((0, -34, -80), 7.4, 0, turn=1, lean=20, headPitch=10, jaw=6)], [crowd([-15, -14, -7.4, -2], 7, "scared", 17), crowd([7.4, -14, 15, -2], 7, "scared", 18)], [("kroki", 0, -2), ("krok", 6, 1), ("lup", 16, -5)], params=FIGHT)
# ================================================================ 30-31. kryształ odlicza
cu = at(30); n = at(30, 4) - cu
S("noc", cu, "ciemno", [], cam([4, 8, 14], [0, 6, -9], [2.6, 7, 9], [0, 6.2, -9]), [*CRY(lit=0.2, crack=-60), V("skystars", n=300)], (), [("wiatr", 0, 0)], params={"lit": 0.1})
cu = at(30, 4); n = at(31) - cu
S("sam", cu, "zloto", [], cam([1.2, 4.4, 5.4], [0, 6.0, -9], [0.5, 4.8, 2.4], [0, 6.4, -9], ease="easeInOutSine", shake=RUMBLE(0.12)), [V("crystal", pos=[0, 0, -9], h=6, pal="gold", crack=-60, lit=[{"f": 0, "v": 0.2}, {"f": 20, "v": 0.7}, {"f": n, "v": 0.9}])], (), [("krysztal", 6, 0), ("dudnienie", 10, 0)], params={"lit": 0.1})
for j, (t, x) in enumerate([("10", 0.5), ("09", -0.8), ("08", 0.3)]):
    cu = at(31, j)
    S("odlicza" + t, cu, "zloto", [], cam([x, 5.0, 3.4 - j * 1.5], [0, 7.6 + j * 0.5, -9], shake=[*SH(0, 10, 1.0 + 0.5 * j), *RUMBLE(0.15 + 0.12 * j)]), [V("crystal", pos=[0, 0, -9], h=6, pal="gold", crack=-60, lit=[{"f": 0, "v": 1.5}, {"f": 12, "v": 0.6}]), V("counter", pos=[0, 9.4, -8], size=2.6 + 0.35 * j, color="#ffb84a", keys=[{"f": 0, "t": t}])], (), [("cios", 0, 0 + 2 * j), ("clock_tick", 0, 2), ("dudnienie", 4, 0 + j)], params={"lit": 0.1})
# ================================================================ 32. oczy pod miastem
cu = at(32); n = at(32, 4) - cu
S("podMiastem", cu, "zloto", [A("zero", 0, 0, 0, "cool", faces=[(c(32, 3), "blank")], look=[0, 0.05])], cam([1.0, 5.6, 9.6], [0, 3.4, 0], [0.8, 6.2, 8.4], [0, 3.0, 0], shake=RUMBLE(0.45)), [V("groundeye", pos=[0, 0.06, -3], w=44, on=6, grow=400, gain=0.8, lamp=260), V("debris", pos=[0, 0.3, 0], n=60, power=0.12, size=0.45, on=2, area=20, float=True), V("embers", count=60, area=[-10, -12, 10, 4])], BACK(8, "scared", 19), [("dudnienie", 0, 4), ("gruz", 6, 0)], params={"lit": 0.1})
cu = at(32, 4)
FAR = {**GOLDN, "fog": {"color": "#2a1420", "density": 0.0006}}
S("oczyZiemi", cu, FAR, [], cam([0, 300, 120], [0, 0, 24], [0, 460, 158], [0, 0, 32], ease="easeOutCubic", shake=[*RUMBLE(0.18), *SH(10, 20, 0.9)]), [V("groundeye", pos=[-62, 0.3, 78], w=92, on=9, grow=9, side=-1, look=[{"f": 0, "v": 0}, {"f": 46, "v": 0}, {"f": 52, "v": -0.5}, {"f": 66, "v": -0.5}, {"f": 70, "v": 0}]), V("groundeye", pos=[62, 0.3, 78], w=92, on=9, grow=9, look=[{"f": 0, "v": 0}, {"f": 46, "v": 0}, {"f": 52, "v": -0.5}, {"f": 66, "v": -0.5}, {"f": 70, "v": 0}])], (), [("ryk_nikt", 10, 6), ("puls", 9, 6), ("dudnienie", 0, 5), ("puls", 46, 4)])

story = {"audio": "audio/nikt.wav", "width": 720, "height": 1280, "energy": False, "endHoldFrames": 72, "names": ["Kasjan", "Król", "Króla", "Rogatego", "Zero", "Nikt"], "shots": shots, "music": [{"cue": 0, "mood": "napiecie"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
tot = fr(len(W) - 1) + 90; st = [round(s["cueTime"] * 30) for s in shots] + [tot]
print(f"{len(shots)} ujęć, {tot / 30:.1f} s")
for s, a, b in zip(shots, st, st[1:]):
    if b - a < 18: print("KRÓTKIE", s["id"], b - a)
