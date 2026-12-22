"""story.json dla „Twoja aura budzi potwora” (film PL, 22.12.2026, styl: walka tytanów i aury).
usage: python projects/zero/make_story.py   (z folderu studio), potem npx tsx scripts/build-video.ts projects/zero
       python projects/zero/napisy.py  (duże litery, 1-2 słowa, kolory słów kluczowych), python projects/zero/dzwiek.py
Miejsce: set arena (nocny plac prób). Czarna góra za miastem to tytan „gora”, Rogaty Król to tytan „krol” (vfx/tytan.ts)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from swiatlo import NIGHT, RED, BLUE, DAWN
W = json.load(open(os.environ.get("WORDS") or os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"):
    _S.append(_i); _i += len(re.findall(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż'-]+", l))
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _S[n - 1] + k
LOOK = {"noc": NIGHT, "czerw": RED, "bleki": BLUE, "swit": DAWN}

# ---------------------------------------------------------------- klucze tytanów: liczba = stała, [(f, v[, ease])] = ruch
def K(**d):
    o = {}
    for n, v in d.items():
        n = re.sub(r"^([LR])_", r"\1.", n)
        o[n] = [{"f": 0, "v": v}] if isinstance(v, (int, float)) else [dict(zip(("f", "v", "ease"), (*q, "easeInOutSine")[:3])) for q in v]
    return o
def king(pos, scale=6, yaw=0, **k): return {"type": "titan", "kind": "krol", "pos": list(pos), "scale": scale, "yaw": yaw, "keys": K(**{**dict(L_elbow=35, R_elbow=35, L_grip=0.9, R_grip=0.9, L_arm=14, R_arm=14, jaw=8), **k})}
def mount(pos, scale=7, yaw=0, **k): return {"type": "titan", "kind": "gora", "pos": list(pos), "scale": scale, "yaw": yaw, "keys": K(**{**dict(L_elbow=20, R_elbow=20, L_grip=0.8, R_grip=0.8, L_arm=8, R_arm=8, jaw=0), **k})}
SLEEP = {"type": "titan", "kind": "gora", "pos": [0, -62, -190], "scale": 16, "keys": K(eyes=0, glow=0, L_arm=4, R_arm=4)}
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
def S(id, cue, look, actors, camera, vfx=(), crowds=(), sfx=(), params=None, focus=(0, 0, -10), extent=50, **kw):
    shots.append({"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, "set": "arena", **({"setParams": params} if params else {}), "look": "NIGHT_EMBER", "lookOverrides": LOOK[look], "vivid": 0.3, "motionBlur": "off",
                  "shadow": {"focus": list(focus), "extent": extent}, "actors": list(actors), "camera": camera, "vfx": list(vfx), **({"crowds": list(crowds)} if crowds else {}),
                  "sfx": [{"type": q[0], "at": q[1], "gain": q[2]} for q in sfx], **kw})
L = lambda w, cue: fr(w) - fr(cue)
OPEN = {"houses": 96}                                       # ujęcia walki: bez hali, mniej domów
ROOFS = ["#2a2450", "#4a1f3a", "#1d2f4e", "#6a4a3a", "#3a2a56"]

# 1. zasada: aura budzi potwora -------------------------------------------------
cu = c(1)
S("piesc", cu, "czerw", [A("zero", 0, 2, face="cool")], cam([0.9, 2.8, 10.4], [0, 11.4, -12], [0.5, 2.9, 9.6], [0, 10.4, -12], shake=RUMBLE(0.3)),
  [king([1, 0, -60], 5, 0, jaw=[(0, 20), (12, 38)], lean=[(0, 6), (20, 26)], R_arm=[(0, 172), (6, 165), (22, 74, "easeInCubic")], R_elbow=[(0, 40), (22, 8)], R_grip=1, L_arm=30, L_elbow=70), V("rift", pos=[0, 170, -260], size=330, pal="red"), aura(0, 2, "blue", 14, r=1.9, h=8, gain=0.4)],
  BACK(12), [("ryk_krol", 0, -1), ("dudnienie", 0, -8)])
cu = c(1, 3)
S("budzi", cu, "bleki", [A("maly", 0, -2, face="blank", clips=["fists"], faces=[(c(1, 5), "hollowShock")])], cam([-1.6, 3.4, 9.5], [0, 7.4, -10], [-1.0, 3.2, 8.6], [0, 9.4, -10]),
  [aura(0, -2, "violet", 1, r=2.2, h=10), {**mount([0, -34, -34], 3.4, 0, y=[(4, 0), (22, 35, "easeOutCubic")], jaw=20, L_arm=40, R_arm=40, L_elbow=60, R_elbow=60), "glow": "#a44bff"}], (), [("aura", 0, -3), ("ryk_gora", 8, -5)])
cu = c(1, 8)
S("chodzi", cu, "noc", [A("maly", 0, -6, face="worried", clips=["walk"], to=[0, 2])], cam([1.6, 3.2, 12.5], [0, 6.4, -6], [1.6, 3.2, 14], [0, 6.4, -2]),
  [{**mount([0, 0, -22], 1.7, 0, z=[(0, 0), (60, 13, "linear")], L_hip=[(0, 24), (12, -20), (24, 24), (36, -20), (48, 24), (60, -20)], R_hip=[(0, -20), (12, 24), (24, -20), (36, 24), (48, -20), (60, 24)], L_arm=[(0, -10), (12, 25), (24, -10), (36, 25), (48, -10), (60, 25)], R_arm=[(0, 25), (12, -10), (24, 25), (36, -10), (48, 25), (60, -10)]), "glow": "#a44bff"}], (), [("krok", 0, -4), ("krok", 12, -4), ("krok", 24, -4), ("krok", 36, -4)])
# 2. wielkość kota
cu = c(2)
S("kot", cu, "noc", [A("maly", -1.5, -2, 25, "bigHappy", faces=[(c(2, 5), "deadpan")], look=[0.04, 0.04])], cam([0.2, 3.4, 8.2], [0, 2.7, -2]), [{**king([1.5, 0, -1.4], 0.2, -12, jaw=[(0, 5), (18, 5), (22, 40), (34, 40), (38, 6)], R_arm=[(0, 14), (20, 14), (24, 150), (34, 150), (40, 14)]), "lamp": 3}], BACK(8, "happy", 2), [("aura", 0, -10)])
cu = c(2, 4)
S("kotek", cu, "noc", [], cam([0.7, 1.0, 3.4], [0, 1.15, -1.4], [0.5, 1.05, 2.9]), [{**king([0, 0, -1.4], 0.2, 0, jaw=[(0, 8), (6, 45), (22, 45), (26, 10)], R_arm=[(0, 14), (6, 150), (22, 150), (28, 20)], L_arm=[(0, 14), (6, 150), (22, 150), (28, 20)], R_elbow=20, L_elbow=20), "lamp": 3}], (), [("miau", 4, -4)])
# 3. zero = wylot z miasta
cu = c(3)
S("zeroTwarz", cu, "noc", [A("zero", 0, 0, 0, "blank", faces=[(c(3, 3), "cool")])], cam([1.1, 4.9, 8.2], [0, 4.7, 0]), (), BACK(10, "nervous", 3), [("puls", L(c(3, 3), cu), -2)])
cu = c(3, 4)
S("wylot", cu, "swit", [A("maly", 0, 6, 0, "worried", clips=["walk"], prop="suitcase", propColor="#7a4a2a", to=[0, 13])], cam([2.2, 3.4, 22], [0, 5.6, 4], [2.2, 3.4, 24.5], [0, 5.6, 10]), (), [crowd([-14, -12, 14, -4], 10, "angry", 4)], [("wiatr", 0, -6)])
# 4. dwa zera
cu = c(4)
S("dotyk", cu, "noc", [A("zero", -3.4, -7.4, 66, "cool", clips=[("reachForward", 2)])], cam([-1.2, 4.2, 5.6], [-1.3, 4.6, -8], [-1.2, 4.3, 4.6]), CRY(lit=[{"f": 0, "v": 0.2}, {"f": 8, "v": 0.3}, {"f": 14, "v": 1.2}]), BACK(12, "nervous", 5), [("krysztal", 6, -5)])
cu = c(4, 3)
S("dwaZera", cu, "noc", [A("zero", -1.9, -3.4, 180, "cool")], cam([0.6, 3.4, 5.4], [0, 6.8, -9], [0.4, 3.5, 4.6]), CRY("00", 1.0, at=L(c(4, 5), cu)), BACK(12, "nervous", 5), [("bim", L(c(4, 5), cu), -5)])
# 5. śmiech
cu = c(5)
S("smiech", cu, "noc", [A("kasjan", -1.7, -3, 10, "laugh", clips=["cheerLoop"]), A("burmistrz", 2.4, -4.4, -10, "laugh")], cam([-0.4, 4.6, 7], [0.2, 4.5, -4], [-0.2, 4.6, 6.2]), (), [crowd([-16, -22, 16, -8], 22, "laugh", 6, cheer=0.6)], [("smiech_tlum", 0, -1)])
# 6. góra się nie śmiała
cu = c(6)
S("gora", cu, "noc", [A("zero", 0, 2, 180, "cool")], cam([0, 6, 15], [0, 22, -40], [0, 8, 7], [0, 30, -60], ease="easeInOutSine"), [SLEEP], [crowd([-19, -25, 19, -14], 14, "laugh", 6, cheer=0.4)], [("dudnienie", 0, -4), ("puls", L(c(6, 4), cu), -2)])
# 7. Kasjan, 97
cu = c(7)
S("kasjan", cu, "noc", [A("kasjan", 0, -10, 0, "coolSmirk", clips=["walk"], to=[0, -3.5], wind=1.8)], cam([-1.4, 3.6, 7.5], [0, 4.5, -8], [-1.4, 4.0, 5.4], [0, 4.7, -3.5]), (), BACK(12, "happy", 7), [("kroki", 0, -6), ("whoosh_air", 0, -8)])
cu = c(7, 5)
S("97", cu, "czerw", [A("kasjan", 1.9, -3.4, 180, "coolSmirk", clips=[("reachForward", 0)], wind=2)], cam([-0.6, 3.4, 5.6], [0, 6.8, -9], [-0.4, 3.5, 4.6]), CRY(pal="red", lit=[{"f": 0, "v": 0.6}, {"f": 10, "v": 1.6}], keys=[{"f": 0, "t": "31"}, {"f": 3, "t": "58"}, {"f": 6, "t": "74"}, {"f": 9, "t": "89"}, {"f": 13, "t": "97"}]), BACK(12, "shock", 7), [("krysztal", 0, -4), ("cios", 13, -6)])
# 8. aura rozdziera niebo, Król
cu = c(8)
S("aura", cu, "czerw", [A("kasjanMoc", 0, -2, 0, "coolSmirk", clips=["fists"], wind=3)], cam([-1.8, 2.4, 8.6], [0, 5.4, -2], [-1.0, 2.6, 7.2], [0, 6.2, -2], shake=SH(2)), [aura(0, -2, "red", 1), V("shockwave", pos=[0, 0, -2], size=16, on=1, life=16, pal="red", dome=False)], BACK(8, "shock", 8), [("aura", 0, 0), ("grzmot", 4, -4)])
cu = c(8, 2)
S("niebo", cu, "czerw", [A("kasjanMoc", 0, -4, 180, "coolSmirk", clips=["fists"], wind=3)], cam([0.8, 2.6, 6.5], [0, 20, -40], [0.8, 2.6, 5.4], [0, 26, -40]), [aura(0, -4, "red", h=16), V("rift", pos=[0, 170, -240], size=360, pal="red", on=0, grow=10), V("bolts", a=[-14, 130, -160], b=[-20, 30, -120], n=3, w=0.9, spread=16, color="#ff6a4a"), V("flash", on=0, life=5, k=0.5, color="#ffd0c0")], BACK(8, "shock", 8), [("grzmot", 0, 0)])
cu = c(8, 5)
S("wstaje", cu, "czerw", [], cam([-6, 8, 4], [-22, 40, -86], [-8, 14, -8], [-24, 54, -100], shake=RUMBLE(0.3)), [king([-24, -62, -118], 8.4, 12, y=[(0, 0), (30, 62, "easeOutCubic")], jaw=[(20, 5), (34, 30)], L_arm=40, R_arm=30), V("rift", pos=[0, 190, -280], size=360, pal="red"), V("debris", pos=[-24, 6, -104], n=50, power=1.6, size=3, on=4, area=40)], [crowd([-16, -26, 16, -16], 10, "scared", 9)], [("dudnienie", 0, -2), ("gruz", 2, -4)])
cu = c(8, 8)
S("krolTwarz", cu, "czerw", [], cam([-5, 40, -62], [0, 62, -120], [-3, 44, -72], shake=SH(4, 30, 0.6)), [king([0, 0, -120], 7.5, 0, jaw=[(0, 6), (5, 42), (60, 40)], headPitch=[(0, 14), (6, -4)], L_arm=50, R_arm=50, L_elbow=80, R_elbow=80), V("rift", pos=[0, 200, -290], size=360, pal="red"), V("bolts", a=[-50, 150, -170], b=[-40, 40, -150], n=2, w=0.9, spread=10, color="#ff6a4a")], (), [("ryk_krol", 2, 1)], params={"hall": False})
# 9. na kolana
cu = c(9)
S("naKolana", cu, "czerw", [A("kasjanMoc", 0, 0, 0, "coolSmirk", talk=[cu, c(9, 2)], clips=["fists"], wind=3, faces=[(c(9, 3), "coolSmirk")])], cam([-1.3, 4.6, 8.0], [0, 5.0, 0]), [aura(0, 0, "red"), king([4, 0, -70], 5.5, 0)], (), [("aura", 0, -8)])
# 10. uklękli
cu = c(10)
KN = [(-5.2, -6), (-2.4, -8.5), (5.0, -6.5), (2.6, -9.5), (-6.6, -11), (6.8, -11.5)]
S("ukleki", cu, "czerw", [A(["maly", "straznik", "burmistrz", "maly", "burmistrz", "maly"][i], x, z, 180, "worried", clips=[("kneel", 2 + i)]) for i, (x, z) in enumerate(KN)] , cam([0, 7.4, 11], [0, 9.4, -24], [0, 7.6, 9.5]), [king([0, 0, -82], 5, 0, headPitch=16), V("rift", pos=[0, 170, -260], size=330, pal="red")], (), [("lup", 4, -4)], params={"hall": False})
cu = c(10, 2)
S("burmistrz", cu, "czerw", [A("burmistrz", 0, 0, 0, "nervous", clips=[("kneel", 3)])], cam([1.4, 3.9, 8.0], [0, 4.0, 0], [1.2, 3.6, 7.4], [0, 3.3, 0]), (), (), [("lup", 5, -5)])
# 11. ja nie, nowe spodnie
cu = c(11)
S("jaNie", cu, "czerw", [A("zero", 0, 0, 0, "cool")] + [A(["maly", "burmistrz", "straznik", "maly"][i], x, z, 0, "worried", clips=[("kneel", -20)]) for i, (x, z) in enumerate([(-4.4, -4), (4.4, -4), (-3.6, -9), (4.2, -9.6)])], cam([0, 3.4, 11], [0, 4.0, -2], [0, 3.9, 8.4], [0, 4.4, 0]), [king([0, 0, -78], 4.6, 0, headPitch=18)], (), [("puls", 0, -3)])
cu = c(11, 3)
S("spodnie", cu, "czerw", [A("zero", 0, 0, 0, "coolSmirk", clips=["calm", "brush"])], cam([0.6, 2.0, 6.2], [0, 1.5, 0], [0.6, 3.8, 7.4], [0, 4.0, 0], ease="easeInOutSine"), (), (), [("dzyn", 3, -5)])
# 12. przez cały plac w mur
cu = c(12)
S("machnal", cu, "czerw", [A("zero", 0, 2, 180, "cool")], cam([1.2, 3.6, 10], [0, 15, -30], [0.8, 3.4, 9]), [king([0, 0, -58], 5, 0, R_arm=[(0, 60), (8, 70), (22, 50, "easeInCubic")], R_roll=[(0, 70), (8, 80), (22, -30, "easeInCubic")], R_elbow=15, twist=[(0, -25), (8, -30), (22, 34, "easeInCubic")], jaw=20)], (), [("whoosh_air", 6, 0)], params={"hall": False})
cu = c(12, 4)
S("leci", cu, "czerw", [A("zero", -9, -4, -90, "hollowShock", clips=[("thrown", 0)], lift=2.4, trail=5, trailLag=0.7, to=[9, -4])], cam([-9, 4.4, 10], [-10.5, 4.8, -4], [6, 4.4, 10], [7.5, 4.8, -4], ease="linear"), [V("speedlines", at=[0.5, 0.5], k=0.35, color="#ffd0c0"), king([0, 0, -80], 5, 0)], (), [("whoosh_air", 0, 2), ("wiatr", 0, -6)], params={"hall": False})
WALL = V("props", items=[{"shape": "box", "pos": [0, 5, -7], "size": [16, 10, 2.4], "color": "#4a4668"}] + [{"shape": "box", "pos": [x, y, -5.7], "size": [w, 1.5, 0.35], "color": q} for x, y, w, q in [(-6, 2, 2.6, "#5c5880"), (5.4, 1.3, 3, "#3c3858"), (-5, 7, 3.2, "#3c3858"), (5.8, 6.4, 2.6, "#5c5880"), (0, 9, 3, "#5c5880")]])
cu = c(12, 8)
S("mur", cu, "czerw", [A("zero", 0, 6, 0, "grittedAngry", clips=[("thrown", 0)], lift=2.2, path=[{"f": 0, "pos": [0, 4]}, {"f": 4, "pos": [0, -4.6]}, {"f": 300, "pos": [0, -4.6]}])], cam([1.4, 4.8, 9], [0, 4.6, -5], [1.0, 4.8, 8], shake=SH(4, 18, 1.4)),
  [WALL, V("shockwave", pos=[0, 4.6, -5.4], size=9, on=4, life=14, pal="gold", tilt=[1.571, 0, 0], dome=False), V("debris", pos=[0, 5, -5], n=34, power=0.42, size=0.6, on=4, area=7, areaY=6, dir=[0, 0, 0.45], colors=["#4a4668", "#5c5880", "#3c3858"]), V("flash", on=4, life=4, k=0.45)], (), [("cios", 4, 2), ("gruz", 5, -3)], params={"hall": False})
# 13. otrzepał spodnie
cu = c(13)
S("otrzepal", cu, "czerw", [A("zero", 0, 0, 0, "cool", clips=["calm", ("brush", L(c(13, 2), cu))])], cam([1.2, 4.0, 8.8], [0, 4.0, 0]), [WALL, V("steam", pos=[0, 0.6, -2.5], count=12, spread=5, rise=3, size=4, period=50, opacity=0.4, color="#8a7a98"), V("debris", pos=[0, 1, -3], n=26, power=0.12, size=0.9, on=-90, area=9)], (), [("pac", L(c(13, 2), cu), -4), ("pac", L(c(13, 2), cu) + 7, -4)], params={"hall": False})
# 14. pękła ziemia
cu = c(14)
S("uderza", cu, "czerw", [A("zero", 0, 0, 180, "cool")], cam([0.8, 2.6, 8.4], [0, 14, -20], [0.8, 2.6, 7.6], [0, 11, -20]), [king([-8, 0, -46], 4.6, 6, R_arm=[(0, 170), (14, 176), (28, 62, "easeInCubic")], R_elbow=[(0, 50), (14, 60), (28, 4, "easeInCubic")], R_grip=1, lean=[(0, -8), (14, -12), (28, 40, "easeInCubic")], jaw=[(0, 10), (12, 40)])], (), [("ryk_krol", 0, -3), ("whoosh_air", 14, 0)], params={"hall": False})
cu = c(14, 3)
S("krater", cu, "czerw", [], cam([4, 14, 24], [0, 4, -6], [3, 12, 21], shake=SH(0, 24, 1.8)), [V("flash", on=0, life=6, k=0.7, color="#ffe8c0"), V("shockwave", pos=[0, 0, -6], size=34, on=0, life=26, pal="red"), V("shockwave", pos=[0, 0, -6], size=20, on=5, life=20, pal="gold", dome=False), V("debris", pos=[0, 0, -6], n=90, power=0.95, size=1.1, on=0, area=9, spread=0.75, colors=["#33324a", "#6a6886", "#4a4865"])], [crowd([-18, -28, 18, -20], 14, "scared", 10)], [("cios", 0, 4), ("gruz", 3, 0)], params={"hall": False})
# 15. też wstałem
cu = c(15)
S("tezWstalem", cu, "czerw", [A("zeroMoc", 0, 0, 0, "cool")], cam([0.8, 3.0, 11], [0, 4.6, 0], [0.8, 4.2, 8.0], [0, 4.7, 0]), [aura(0, 0, "blue", 4, gain=0.35, h=7), V("steam", pos=[0, 0.4, 2.5], count=14, spread=7, rise=3, size=5, period=60, opacity=0.35, color="#8a7a98"), V("debris", pos=[0, 0, -2], n=40, power=0.2, size=1.3, on=-90, area=14), V("debris", pos=[0, 3, -3], n=14, power=0.05, size=0.6, on=-60, area=9, areaY=5, float=True)], (), [("puls", 2, 0), ("aura", 4, -7)], params={"hall": False})
# 16-17. kryształ i strażnik
cu = c(16)
S("peka", cu, "noc", [], cam([1.4, 5.6, 4.0], [0, 6.6, -9], [0.8, 5.6, 2.2], shake=RUMBLE(0.18)), CRY("00", 1.0, crack=2, glitch=True), BACK(10, "scared", 11), [("krysztal", 2, 0), ("trzask", 8, -3), ("trzask", 16, -3)])
cu = c(16, 5)
S("straznik", cu, "bleki", [A("straznik", 0, 0, 0, "worried", faces=[(c(16, 7), "hollowShock")])], cam([1.2, 4.9, 8.4], [0, 4.7, 0]), (), BACK(8, "scared", 12), [("puls", L(c(16, 7), cu), -3)])
cu = c(17)
S("nieMa", cu, "bleki", [A("straznik", 0, 0, 8, "worried", talk=[cu, c(17, 3)], faces=[(c(17, 4), "hollowShock")])], cam([-1.0, 4.9, 7.8], [0, 4.7, 0], [-0.8, 4.9, 6.9]), (), BACK(8, "scared", 12), [("dudnienie", 0, -8)])
cu = c(17, 5)
_n = max(8, L(c(17, 7), cu))
S("licznik", cu, "bleki", [A("straznik", -2.2, -3.0, 180, "worried")], cam([1.6, 3.8, 6.0], [0, 7.4, -9], [0.8, 4.4, 3.4], [0, 8.4, -9], ease="easeInOutSine", shake=RUMBLE(0.25)),
  CRY(lit=[{"f": 0, "v": 1.0}, {"f": _n, "v": 2.2}], crack=-40, glitch=True, keys=[{"f": 0, "t": "97"}, {"f": _n // 3, "t": "98"}, {"f": 2 * _n // 3, "t": "99"}, {"f": _n, "t": "00"}]), (), [("click", 0, -2), ("click", _n // 3, -2), ("click", 2 * _n // 3, -2), ("cios", _n, -2), ("krysztal", _n, -3)])
# 18. oczy góry
cu = c(18); _o = L(c(18, 4), cu)
S("oczy", cu, "noc", [A("zero", 0, 0, 180, "cool")], cam([0, 9, 14], [0, 46, -100], [0, 18, 2], [0, 66, -120], ease="easeInOutSine"), [{**SLEEP, "keys": K(L_arm=4, R_arm=4, eyes=[(0, 0), (_o, 0), (_o + 7, 1, "easeOutCubic")], glow=[(0, 0), (_o + 4, 0), (_o + 26, 1)])}], (), [("dudnienie", 0, -2), ("ryk_gora", _o, -4), ("puls", _o, 1)], params={"hall": False})
# 19. mój potwór
cu = c(19)
S("wstajeGora", cu, "bleki", [], cam([10, 24, 6], [0, 48, -160], [8, 24, -2], [0, 74, -160], shake=RUMBLE(0.4)), [{**SLEEP, "pos": [0, -70, -175], "scale": 14, "keys": K(y=[(0, 0), (52, 66, "easeInOutSine")], lean=[(0, 22), (52, 0)], L_arm=[(0, 20), (52, 30)], R_arm=[(0, 20), (52, 30)], L_elbow=50, R_elbow=50, L_grip=[(20, 0.3), (46, 1)], R_grip=[(20, 0.3), (46, 1)], glow=[(0, 0.4), (40, 1.1)])}, V("debris", pos=[0, 30, -140], n=110, power=1.4, size=5, on=0, area=110, areaY=20, floor=-10, colors=["#20243a", "#2b3142", "#1d3a3e"]), V("bolts", a=[-60, 200, -200], b=[-50, 40, -190], n=3, w=1.2, spread=30)], (), [("gruz", 0, 0), ("dudnienie", 0, 0), ("grzmot", 20, -2)], params={"hall": False})
cu = c(19, 6)
S("mojPotwor", cu, "bleki", [A("zeroMoc", 0, 0, 0, "coolSmirk", clips=["fists"])], cam([1.4, 2.6, 9.4], [0, 13, -20], [0.8, 2.7, 8.4], shake=SH(3, 16, 0.8)), [aura(0, 0, "blue", 1, h=9), mount([0, 0, -74], 7, 0, L_arm=28, R_arm=28, L_elbow=70, R_elbow=70, L_grip=1, R_grip=1, headPitch=14), V("bolts", a=[-26, 100, -100], b=[-24, 10, -90], n=3, w=0.6, spread=14)], (), [("aura", 0, 1), ("ryk_gora", 2, 0), ("grzmot", 8, -3)], params={"hall": False})
# 20. spał, aż ktoś mnie wkurzył
cu = c(20)
S("spal", cu, "bleki", [], cam([12, 58, -46], [0, 76, -110], [6, 60, -52]), [mount([0, 0, -118], 9, 0, headPitch=[(0, 20), (30, 4)], headYaw=[(0, -14), (40, 6)], jaw=[(24, 0), (40, 12)]), V("rift", pos=[0, 230, -300], size=360, pal="blue")], (), [("dudnienie", 0, -4)], params={"hall": False})
cu = c(20, 4)
S("wkurzyl", cu, "bleki", [A("zeroMoc", 0, 0, 0, "cool", faces=[(c(20, 8), "coolAngry")], clips=["fists"])], cam([1.1, 4.8, 8.4], [0, 4.7, 0], [0.5, 4.8, 6.6], [0, 4.8, 0]), [aura(0, 0, "blue", gain=0.55), aura(0, 0, "violet", L(c(20, 8), cu), r=2.6, h=12, gain=0.4)], (), [("aura", 0, -6), ("puls", L(c(20, 8), cu), 0)])
# 21. Król rusza
WALKK = dict(L_hip=[(0, 38), (10, -30), (20, 38), (30, -30), (40, 38)], R_hip=[(0, -30), (10, 38), (20, -30), (30, 38), (40, -30)], L_knee=[(0, 20), (10, 50), (20, 20), (30, 50), (40, 20)], R_knee=[(0, 50), (10, 20), (20, 50), (30, 20), (40, 50)])
cu = c(21)
S("szarza", cu, "czerw", [], cam([4, 26, 2], [0, 44, -110], [4, 24, 4], [0, 44, -80], shake=RUMBLE(0.5)), [king([0, 0, -165], 7, 0, z=[(0, 0), (50, 72, "easeInSine")], lean=24, jaw=[(0, 20), (12, 42)], headPitch=-14, R_arm=[(0, 0), (30, -50)], R_elbow=90, L_arm=[(0, 60), (30, 70)], L_elbow=70, **WALKK), V("rift", pos=[0, 220, -300], size=360, pal="red"), V("debris", pos=[0, 2, -84], n=50, power=1.1, size=3, on=16, area=40, colors=ROOFS)], (), [("ryk_krol", 0, 1), ("krok", 0, 0), ("krok", 10, 0), ("krok", 20, 0), ("krok", 30, 0)], params=OPEN)
# 22. pięść w pięść
cu = c(22)
def duel(hit, **k): return [king([-33, 0, -128], 6.6, 90, R_arm=[(0, -40), (hit, 90, "easeInCubic")], R_elbow=[(0, 100), (hit, 4, "easeInCubic")], R_grip=1, L_arm=-20, L_elbow=80, L_grip=1, lean=[(0, -4), (hit, 15, "easeInCubic")], twist=[(0, -30), (hit, 14, "easeInCubic")], x=[(0, -10), (hit, 0, "easeInCubic"), (hit + 30, -4)], jaw=30, L_hip=26, R_hip=-18),
                            mount([34, 0, -128], 7.4, -90, L_arm=[(0, -40), (hit, 86, "easeInCubic")], L_elbow=[(0, 100), (hit, 4, "easeInCubic")], L_grip=1, R_arm=-20, R_elbow=80, R_grip=1, lean=[(0, -4), (hit, 11, "easeInCubic")], twist=[(0, 30), (hit, -14, "easeInCubic")], x=[(0, 10), (hit, 0, "easeInCubic")], jaw=12, R_hip=26, L_hip=-18)]
_h = max(8, L(c(22, 3), cu) - 2)
S("piescWpiesc", cu, "czerw", [], cam([0, 40, 14], [0, 45, -128], [0, 41, 2], [0, 46, -128], fov=58, shake=SH(_h, 26, 2.0)), duel(_h) + [V("shockwave", pos=[0, 49, -122], size=48, on=_h, life=24, pal="gold", tilt=[1.571, 0, 0]), V("flash", on=_h, life=6, k=0.75, color="#fff4d8"), V("bolts", a=[0, 49, -120], b=[0, 90, -120], n=8, w=0.8, spread=60, on=_h, off=_h + 16, color="#ffe0a0")], (), [("whoosh_air", 0, 1), ("cios", _h, 5), ("grzmot", _h + 2, -2)], params={**OPEN, "clear": [[-60, -110, 60, -50]]})
cu = c(22, 5)
S("dachy", cu, "czerw", [], cam([10, 26, 14], [0, 16, -60], [12, 30, 18], [0, 20, -60], shake=SH(0, 40, 1.2)), [V("debris", pos=[0, 20, -72], n=170, power=1.7, size=5, on=0, area=130, areaY=8, dir=[0, 0.1, 1.0], spread=0.6, g=0.03, colors=ROOFS), V("shockwave", pos=[0, 2, -90], size=110, on=-6, life=30, pal="gold"), V("debris", pos=[0, 14, -70], n=120, power=1.5, size=1.6, on=0, area=120, areaY=6, dir=[0, 0, 1], g=0.03, colors=["#ffb648", "#4a4570", "#5a4a66"])], (), [("gruz", 0, 3), ("wiatr", 0, 0)], params={"hall": False, "roofs": False})
# 23. promień
cu = c(23)
S("zbiera", cu, "czerw", [], cam([-12, 44, -22], [0, 46, -120], [-7, 44, -34], [0, 50, -120], shake=RUMBLE(0.3)), [king([0, 0, -122], 7, 0, jaw=[(0, 6), (50, 34)], L_arm=[(0, 20), (30, 74)], R_arm=[(0, 20), (30, 74)], L_roll=[(0, 14), (30, -16)], R_roll=[(0, 14), (30, -16)], L_elbow=62, R_elbow=62, L_grip=0.3, R_grip=0.3, glow=[(0, 1), (50, 1.9)]), {**aura(0, -122, "red", 0, r=24, h=95), "sparks": 80, "front": 0.25}, V("rift", pos=[0, 220, -300], size=360, pal="red"), V("bolts", a=[-60, 180, -180], b=[-6, 60, -120], n=4, w=0.8, spread=30, color="#ff6a4a")], (), [("ladowanie", 0, 0)], params=OPEN)
cu = c(23, 6)
S("paszcza", cu, "czerw", [], cam([-5, 54, -78], [0, 63, -120], [-2, 56, -88], shake=RUMBLE(0.45)), [king([0, 0, -120], 7.5, 0, jaw=[(0, 20), (20, 46)], headPitch=-2, glow=2.0, L_arm=60, R_arm=60, L_elbow=80, R_elbow=80), {**aura(0, -126, "red", r=26, h=100), "front": 0}, V("speedlines", at=[0.5, 0.42], k=0.3, color="#ff9a7a")], (), [("ladowanie", 0, 0)], params=OPEN)
BEAM = dict(pal="red", r=1.7, lamp=260)
cu = c(23, 9)
S("strzelil", cu, "czerw", [], cam([30, 26, -10], [2, 44, -130], [34, 28, -4], [6, 44, -120], shake=SH(3, 30, 1.1)), [king([-30, 0, -160], 7.5, 38, jaw=46, headPitch=4, L_arm=-36, R_arm=-36, L_roll=36, R_roll=36, L_grip=1, R_grip=1, lean=12), V("beam", **{"from": [-20, 62, -146], "to": [80, 40, -84]}, on=3, grow=4, **BEAM), V("flash", on=3, life=5, k=0.55, color="#ffd0c0")], (), [("promien", 2, 3)], params=OPEN)
# 24. złapał gołą ręką, zgasił
cu = c(24)
S("zlapal", cu, "bleki", [], cam([-26, 34, -28], [6, 50, -108], [-22, 34, -36], [6, 51, -108], shake=RUMBLE(0.5)), [mount([20, 0, -112], 7.4, -52, L_arm=[(0, 60), (6, 90, "easeOutCubic")], L_elbow=6, L_grip=0.0, L_wristX=-70, R_arm=-14, R_elbow=70, lean=-6, stance=14, R_hip=-14, L_hip=14), V("beam", **{"from": [-90, 60, -90], "to": [1, 49, -78]}, on=-20, gain=0.42, **BEAM), V("debris", pos=[1, 49, -78], n=40, power=1.0, size=1.2, on=2, spread=1, colors=["#ff8a5a", "#ffd0a0"], emissive="#ff5a2a")], (), [("promien", 0, 0), ("cios", 4, 0)], params=OPEN)
cu = c(24, 5); _g = max(5, L(c(24, 6), cu))
S("zgasil", cu, "bleki", [], cam([-36, 50, -40], [8, 51, -92], [-31, 50, -46], [8, 51, -92]), [mount([20, 0, -112], 7.4, -52, L_arm=90, L_elbow=6, L_grip=[(0, 0.05), (_g + 3, 1, "easeOutCubic")], L_wristX=[(0, -70), (_g + 3, -10)], R_arm=-14, R_elbow=70, lean=-6), V("beam", **{"from": [-90, 60, -90], "to": [1, 49, -78]}, on=-20, off=_g + 4, gain=0.42, **BEAM), V("steam", pos=[0, 49, -77], count=10, spread=5, rise=12, size=9, period=36, opacity=0.4, color="#9aa8c8")], (), [("gasnie", _g, 2), ("puls", _g + 4, 0)], params=OPEN)
# 25. oddał. raz.
cu = c(25)
S("zamach", cu, "bleki", [], cam([14, 44, -34], [0, 58, -120], [10, 45, -44], shake=RUMBLE(0.3)), [mount([0, 0, -122], 8, 12, R_arm=[(0, 10), (16, -58)], R_elbow=[(0, 30), (16, 110)], R_grip=1, twist=[(0, 0), (16, -36)], L_arm=12, L_elbow=40, jaw=10, glow=[(0, 1), (20, 2)], headPitch=8), {**aura(0, -122, "blue", 0, r=26, h=100), "front": 0.2}, V("rift", pos=[0, 230, -300], size=360, pal="blue")], (), [("ladowanie", 0, 0)], params=OPEN)
cu = c(25, 2)
S("raz", cu, "bleki", [], cam([0, 40, 14], [0, 46, -128], [0, 41, 0], [-3, 47, -128], fov=58, shake=SH(2, 34, 2.4)), [king([-21, 0, -128], 6.6, 90, lean=[(0, 0), (4, -30, "easeOutCubic")], headPitch=[(0, 0), (4, -30, "easeOutCubic")], x=[(0, 0), (24, -16, "easeOutCubic")], tip=[(0, 0), (24, -16, "easeOutCubic")], jaw=40, L_arm=[(0, 20), (6, 110)], R_arm=[(0, 20), (6, 110)], L_grip=0, R_grip=0), mount([31, 0, -128], 7.4, -90, x=[(0, 10), (3, -10, "easeInCubic")], R_arm=[(0, 40), (3, 88, "easeInCubic")], R_elbow=4, R_grip=1, twist=[(0, -20), (3, 20, "easeInCubic")], lean=14, L_arm=-20, L_elbow=80, L_grip=1, R_hip=-20, L_hip=26, glow=1.8),
  V("flash", on=2, life=5, k=0.7, color="#e8f6ff"), V("shockwave", pos=[-14, 50, -120], size=62, on=2, life=26, pal="blue", tilt=[1.571, 0, 0]), V("bolts", a=[-14, 50, -118], b=[-30, 90, -118], n=9, w=0.5, spread=70, on=2, off=18), V("speedlines", at=[0.4, 0.45], k=0.4, color="#d8f0ff", off=12)], (), [("cios", 2, 7), ("grzmot", 4, 1)], params={**OPEN, "clear": [[-60, -110, 60, -50]]})
# 26. pył i róg
cu = c(26)
S("pyl", cu, "bleki", [A("zeroMoc", 0, 0, 180, "cool")], cam([1.4, 3.4, 9], [0, 22, -50], [1.2, 3.4, 8]), [king([-6, 0, -84], 6, 4, burst=[(0, 0.02), (L(c(26, 5), cu), 0.72, "linear")], glow=1.2, jaw=44, L_arm=60, R_arm=60, headPitch=-20), V("steam", pos=[-6, 20, -80], count=18, spread=34, rise=20, size=26, period=70, opacity=0.35, color="#6a5a70")], [crowd([-18, -28, 18, -16], 10, "shock", 13)], [("gruz", 0, 0), ("wiatr", 0, -3)], params={"hall": False})
cu = c(26, 5)
def HORN(x, z, y0=0, f1=6):
    it = []
    for i in range(7):
        w = 1.15 - i * 0.15; it.append({"shape": "box", "pos": [x + 0.03 * i * i, 0.4 + i * 0.85, z], "size": [w, 1.0, w], "color": ["#cdbb96", "#a8926a"][i % 2]})
    return V("props", items=it)
S("rog", cu, "bleki", [A("kasjan", 2.6, -5.5, -20, "hollowShock", wind=1)], cam([-1.0, 3.4, 6.8], [0.6, 3.6, -4], [-0.8, 3.4, 6.0], shake=SH(0, 12, 1.0)), [HORN(-1.6, -3), V("shockwave", pos=[-1.6, 0, -3], size=7, on=0, life=14, pal="blue", dome=False), V("debris", pos=[-1.6, 0, -3], n=24, power=0.3, size=0.5, on=0, area=1.5), V("embers", count=40, area=[-8, -12, 8, 2])], (), [("cios", 0, -2), ("bim", 1, -8)])
# 27-28. kim ty jesteś, zero
cu = c(27)
S("kimTy", cu, "bleki", [A("kasjan", 0, 0, 0, "nervous", clips=[("kneelBoth", -20)], talk=[cu, c(27, 2)], wind=0.6, faces=[(c(27, 3), "worried")])], cam([0.9, 4.8, 7.8], [0, 3.8, 0], [0.7, 4.6, 7.0]), (), BACK(6, "scared", 14), [])
cu = c(28)
S("zero", cu, "bleki", [A("zero", 0, 0, 0, "cool", faces=[(c(28, 1), "coolSmirk")])], cam([1.0, 4.5, 8.2], [0, 4.8, 0], [0.7, 4.5, 6.8], [0, 4.85, 0]), [mount([0, 0, -80], 7, 0, headPitch=16)], (), [("puls", 0, 1)], params={"hall": False})
cu = c(28, 2)
S("doDomu", cu, "swit", [A("zero", 0, -4, 0, "cool", clips=["walk"], to=[0, 4])], cam([1.8, 3.0, 13], [0, 8.4, -6], [1.8, 3.0, 15.5], [0, 8.4, 0]), [mount([0, 0, -82], 6.5, 0, headPitch=14), HORN(-5.5, -8)], [crowd([-20, -25, -8, -12], 6, "shock", 15), crowd([8, -25, 20, -12], 6, "shock", 16)], [("kroki", 0, -4)], params={"hall": False})
# 29. góry już nie ma
cu = c(29)
S("bezGory", cu, "swit", [], cam([0, 16, 14], [0, 26, -100], [0, 19, 6], [0, 28, -100], ease="easeInOutSine"), (), [crowd([-16, -24, 16, -10], 10, "nervous", 17)], [("wiatr", 0, -5)], params={"hall": False})
cu = c(29, 6)
S("zaMna", cu, "swit", [A("zero", 0, -2, 0, "coolSmirk", clips=["walk"], to=[0, 6])], cam([-1.8, 2.8, 15], [0, 13, -14], [-1.8, 2.8, 17.5], [0, 13, -8]), [mount([0, 0, -76], 5.6, 0, z=[(0, 0), (60, 22, "linear")], headPitch=12, L_hip=[(0, 24), (18, -20), (36, 24), (54, -20), (72, 24)], R_hip=[(0, -20), (18, 24), (36, -20), (54, 24), (72, -20)], L_arm=[(0, -8), (18, 26), (36, -8), (54, 26), (72, -8)], R_arm=[(0, 26), (18, -8), (36, 26), (54, -8), (72, 26)])], (), [("krok", 0, 0), ("krok", 18, 0), ("krok", 36, 0)], params={"hall": False, "clear": [[-22, -90, 22, -40]]})
# 30-32. kryształ, nikogo nie było, drugie oczy
EYES = lambda o: {"type": "titan", "kind": "gora", "pos": [0, -10, -150], "scale": 11, "glow": "#b03cff", "lamp": 0, "keys": K(eyes=[(0, 0), (o, 0), (o + 6, 1, "easeOutCubic")], glow=[(0, 0), (o, 0), (o + 20, 0.5)], headPitch=8)}
cu = c(30)
S("noc", cu, "noc", [], cam([3, 7, 12], [0, 6, -9], [2, 6.4, 7], [0, 6, -9]), CRY(lit=0.25, crack=-60), (), [("wiatr", 0, -3)], params={"hall": False, "lit": 0.12})
cu = c(30, 4)
S("znowu", cu, "noc", [], cam([1.0, 5.4, 4.4], [0, 7.4, -9], [0.4, 5.6, 2.0]), CRY("00", [{"f": 0, "v": 0.25}, {"f": L(c(30, 7), cu), "v": 1.6}], "violet", crack=-60, at=L(c(30, 7), cu)), (), [("krysztal", 0, -4), ("bim", L(c(30, 7), cu), -2)], params={"hall": False, "lit": 0.12})
cu = c(31)
S("nikogo", cu, "noc", [], cam([0, 5.4, 12], [0, 18, -40], [0, 5.2, 14], [0, 24, -40]), CRY("00", 1.2, "violet", crack=-60) + [EYES(L(c(31, 3), cu))], (), [("dudnienie", 0, -2), ("puls", L(c(31, 3), cu), 2)], params={"hall": False, "lit": 0.12})
cu = c(32)
S("druga", cu, "noc", [], cam([0, 60, -70], [0, 76, -140], [0, 66, -98], [0, 80, -140], ease="linear", shake=RUMBLE(0.15)), [{**EYES(-60), "keys": K(eyes=1, glow=[(0, 0.5), (60, 1)], headPitch=6, jaw=[(30, 0), (60, 14)])}, V("rift", pos=[0, 240, -330], size=380, pal="violet")], (), [("ryk_gora", 4, -6), ("dudnienie", 0, -2)], params={"hall": False, "lit": 0.12})

story = {"audio": "audio/zero.wav", "width": 720, "height": 1280, "energy": False, "endHoldFrames": 60, "names": ["Kasjan", "Król", "Króla", "Rogaty", "Rogatego", "Zero"], "shots": shots, "music": [{"cue": 0, "mood": "napiecie"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć; średnio {W[-1]['end'] / len(shots):.2f} s")
for i, s in enumerate(shots):
    n = (fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else fr(len(W) - 1) + 80) - fr(s["cue"])
    if n < 18: print("KRÓTKIE", s["id"], n)
