"""story.json filmu „sylwester78” (30.12.2026): prawdziwa historia rodziny z Ursynowa, noc 31.12.1978 (źródła: zrodla.md).
usage: python3 projects/sylwester78/make_story.py (z folderu studio), potem npx tsx scripts/build-video.ts projects/sylwester78, python3 projects/sylwester78/dzwiek.py
Miejsca: nowe sety `blokowisko` (zimowa noc, parametry extra, zaspa, tory) i `mieszkanie` (meblościanka, parametry drzwi, godz, seed)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(_l.split())
assert _i == len(W)
c = lambda n, k=0: _S[n - 1] + k
SC = {k: v.get("scale", 1) for k, v in json.load(open(os.path.join(HERE, "cast.json"), encoding="utf-8")).items()}
shots = []

def Lk(top, hor, haze, cl, cd, cover, fog, dens, hs, hg, hi, kc, ki, frm, bloom=0.3, gain=(1, 1, 1), sat=1.1, thr=0.9, vig=0.3):
    return {"sky": {"top": top, "horizon": hor, "gradientHeight": 0.5, "haze": haze, "hazeHeight": 0.06, "cloudLight": cl, "cloudDark": cd, "cloudCover": cover, "cloudScale": 1.3, "cloudSeed": 7}, "fog": {"color": fog, "density": dens},
            "lights": {"hemi": {"sky": hs, "ground": hg, "intensity": hi}, "key": {"color": kc, "intensity": ki, "from": list(frm), "shadow": True}},
            "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": bloom, "radius": 0.75, "threshold": thr}, "ao": {"radius": 1.4, "intensity": 0.9}, "grade": {"saturation": sat, "contrast": 1.05, "lift": [0, 0, 0], "gain": list(gain), "gamma": 1, "vignette": vig}}}
LOOK = {
 "noc": Lk("#0c1a4a", "#3a5490", "#48609c", "#5a70a8", "#141e4a", 0.5, "#3c5088", 0.0085, "#9ab4f0", "#a8b4d0", 1.0, "#ffd0a0", 1.45, (-0.5, 0.45, 0.75), bloom=0.32),
 "zmrok": Lk("#5a7ab0", "#d8c8d0", "#e0d4dc", "#f0e8f0", "#8a9ac0", 0.6, "#b4bcd4", 0.006, "#d4dcf4", "#b0b0c4", 1.0, "#fff0dc", 1.5, (-0.5, 0.5, 0.75), bloom=0.12, thr=1.0),
 "swit": Lk("#3a4a9a", "#ffb080", "#ffc498", "#ffd8b8", "#5a5a98", 0.4, "#b098a8", 0.005, "#b8c0f4", "#e0c8c0", 0.95, "#ffcc90", 1.7, (-0.5, 0.4, 0.75), bloom=0.3, gain=(1.05, 1.0, 0.97)),
}
CIEMNO = {"lights": {"hemi": {"sky": "#6a7ac0", "ground": "#7a6070", "intensity": 0.75}, "key": {"color": "#ffb878", "intensity": 0.6, "from": [0.5, 0.6, 0.6], "shadow": True}}}

ARM = 0
def A(ch, x, z, face="neutralTalk", yaw=0, faces=(), clips=(), **k):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": q[0], "word": q[2]} if len(q) == 3 else {"clip": q[0], "at": q[1]}) for q in clips]
    a.update(k); return a
def rodzina(x, z, tata="tata", ft="worried", fs="sad", yaw=0, to=None, y=0, dziecko=True, fts=(), fss=(), clips=(), **k):
    """tata z synkiem na barkach (synek stoi za karkiem, nogi schowane za plecami taty)"""
    b = math.radians(yaw); dx, dz = -math.sin(b) * 0.82, -math.cos(b) * 0.82
    t = A(tata, x, z, ft, yaw, fts, clips, **k); s = A("synek", x + dx, z + dz, fs, yaw, fss, lift=3.35 + y, emote=False)
    if to: t["path"] = [[x, z], list(to)]; s["path"] = [[x + dx, z + dz], [to[0] + dx, to[1] + dz]]; t.setdefault("clips", []).insert(0, {"clip": "walk", "at": 0})
    return [t] + ([s] if dziecko else [])
def cam(t, p, to=None, tto=None, push=0.07, fov=46, shake=None, whip=None):
    t, p = list(t), list(p); q = list(to) if to else [p[i] + (t[i] - p[i]) * push for i in range(3)]
    if not to: q[0] += 0.35 * (1 if len(shots) % 2 else -1)
    keys = ([{"f": -1, "pos": p, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p, "target": t}]) + [{"u": 1, "pos": q, "target": list(tto) if tto else t, "ease": "linear" if not tto else "easeInOutSine"}]
    r = {"fov": fov, "keys": keys}
    if shake: r["shake"] = shake
    return r
def face(ch, x, z, side=1.2, dist=6.6, up=0.4, ty=None, lift=0, **k):
    """zbliżenie: twarz w górnej połowie kadru, napis pod brodą"""
    s = SC[ch]; y = lift + 4.6 * s - 0.55 if ty is None else ty
    return cam([x, y, z], [x + side, y + up, z + dist], **k)
SH = lambda f=0, a=0.8, n=12: [{"f0": f, "f1": f + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
V = lambda t, **k: {"type": t, **k}
def para(x, y, z): return V("steam", pos=[x, y, z], count=5, spread=0.3, rise=1.0, size=0.6, period=44, opacity=0.4, color="#ffffff")
def wiatr(cx=0, cz=-4, n=420): return V("snow", count=n, box=[34, 16, 30], centre=[cx, 8, cz], size=0.1, speed=0.12, wind=0.12)
def lampa(x, z, k=0.35): return V("flare", pos=[x, 7.3, z], size=2.6, color="#ffe0a0", lit=[{"f": 0, "v": k}])
def swiatla(x, z, k=0.5, on=0): return [V("flare", pos=[x + d, 1.7, z + 4.95], size=2.2, color="#fff0c0", lit=[{"f": 0, "v": 0 if on else k}] + ([{"f": on, "v": 0}, {"f": on + 3, "v": k}] if on else [])) for d in (-1.45, 1.45)]
def napis(t, pos, size, f=0, col="#ffffff"): return V("counter", pos=list(pos), size=size, keys=[{"f": f, "t": t}], color=col, solid=True, gain=1)
def puch(p, f, n=70): return V("debris", pos=list(p), n=n, power=0.32, size=0.15, colors=["#ffffff", "#eef4ff"], on=f, spread=1, g=0.012, float=False)
def tlum(area, n, seed, facing=0, mood="worried", **k): return {"palette": ["fire", "water"][seed % 2], "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, "mood": mood, **k}

def S(id, cue, set_, look, actors, camera, vfx=(), crowds=(), sfx=(), params=None, still=False, vivid=0.5, **over):
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, "set": set_, "look": "SUNNY_TOY" if set_ == "blokowisko" else "INTERIOR_BRIGHT", "vivid": vivid, "actors": actors, "camera": camera, "vfx": list(vfx), "motionBlur": "off"}
    if set_ == "blokowisko": s["lookOverrides"] = json.loads(json.dumps(LOOK[look])); s["shadow"] = {"focus": [actors[0]["pos"][0] if actors else 0, 0, actors[0]["pos"][1] if actors else -8], "extent": 24}
    elif look == "ciemno": s["lookOverrides"] = CIEMNO
    if params: s["setParams"] = params
    if crowds: s["crowds"] = list(crowds)
    if still: camera["punch"] = [{"f": 0, "z": 1}]
    ex = [({"type": q[0], "at": q[1], "gain": q[2]} if isinstance(q[1], int) else {"type": q[0], "word": q[1][1], "gain": q[2]}) for q in sfx]
    if ex: s["sfx"] = ex
    s.update(over); shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)
B, M = "blokowisko", "mieszkanie"

# ================= 1. wąsy przymarzły do ust (pierwszy kadr = najmocniejszy obraz)
cu = c(1)
S("wasy", cu, B, "noc", rodzina(0, -2, "tataM", "hollowShock", "sad", y=0.4, life=0.5, emote=False), cam([0, 4.1, -2.3], [1.4, 6.6, 4.2], push=0.08, fov=48),
  [wiatr(0, -19), para(2.3, 4.0, -0.9), lampa(-10.5, -11)], sfx=[("lup", 0, -2), ("wiatr", 0, -4), ("krysztal", 3, -4)], still=True)
cu = c(1, 3); fz = L(c(1, 4), cu)
S("lod", cu, B, "noc", [A("tataM", 0, -2, "hollowShock", 0, [(c(1, 5), "worried")], life=0.25, emote=False, blink=False)], cam([0, 4.35, -1.5], [0.35, 4.3, 1.9], push=0.12, fov=44, shake=SH(fz, 0.5, 9)),
  [wiatr(0, -19), V("flare", pos=[0.1, 4.25, -1.2], size=1.6, color="#a8e0ff", lit=[{"f": fz, "v": 0}, {"f": fz + 3, "v": 0.6}, {"f": fz + 16, "v": 0.12}])], sfx=[("krysztal", fz, 0), ("trzask", fz, -6)], still=True)
# ================= 2. synek płacze
cu = c(2)
S("synek", cu, B, "noc", rodzina(0, -2, "tataM", "worried", "sad", life=0.5, to=(0.3, -0.6), emote=False), cam([0, 4.55, -2.4], [-1.5, 5.0, 5.4], push=0.1, fov=46), [wiatr(0, -16), para(-1.6, 4.0, -0.8), lampa(10.5, -11)], sfx=[("kroki", 0, -8)], still=True)
cu = c(2, 7)
S("nozki", cu, B, "noc", rodzina(0, -2, "tataM", "nervous", "scream", life=0.4, fss=[(c(2, 9), "sad")], emote=False), cam([0, 5.65, -2.8], [0.8, 5.7, 1.5], push=0.1, fov=46, shake=SH(0, 0.5, 9)), [wiatr(0, -19)], sfx=[("pisk", 0, -14)], still=True)
shots[-1]["actors"][1]["talk"] = [c(2, 7), c(2, 9)]
# ================= 3. naprawdę, Warszawa 1978
cu = c(3)
S("naprawde", cu, B, "noc", [], cam([0, 11, -40], [-3, 7, 13], to=[1, 5.2, 9], tto=[0, 9, -40], fov=54), [wiatr(0, -8, 500)] + [lampa(x, z) for x in (-10.5, 10.5) for z in (-11, -23)], [tlum([-6, -34, 6, -12], 7, 3, walk=0.7, walkDir=90, bothWays=True)], [("dudnienie", 0, -4), ("wiatr", 0, -6)], still=True)
cu = c(3, 4); rk = L(c(3, 6), cu)
S("rok", cu, B, "noc", [], cam([0, 13, -40], [0.7, 4.4, 10], to=[-0.3, 4.8, 7.5], fov=52), [wiatr(0, -8, 500), napis("WARSZAWA", (0, 11.2, -8), 3.7, 2), napis("1978", (0, 8.1, -8), 4.2, rk, "#ffd24a")] + [lampa(x, z) for x in (-10.5, 10.5) for z in (-11, -23)], [], [("bum", rk, -4), ("whoosh_air", 0, -8)], still=True)
# ================= 4. po południu tylko pada śnieg
cu = c(4)
S("poludnie", cu, B, "zmrok", rodzina(-1.2, -9, "tata", "bigHappy", "laugh", to=(-0.6, -5)) + [A("mama", 2.4, -8.6, "happyArcs", path=[[2.4, -8.6], [2.9, -4.8]], clips=[("walk", 0)])],
  cam([0.8, 3.7, -7], [-1.4, 3.6, 5.4], fov=48, push=0.03), [wiatr(0, -6, 160)], [tlum([-7, -34, 7, -18], 8, 4, mood="calm", walk=0.8, walkDir=90, bothWays=True)], [("kroki", 0, -8), ("dzyn", 4, -10)], still=True, vivid=0.7)
cu = c(4, 5)
S("niktsienieboi", cu, B, "zmrok", [A("mama", 2.4, -5, "happyArcs", -10, [(c(4, 8), "laugh")], [("showHand", 2)])], face("mama", 2.4, -5, side=-1.1, dist=6.2), [wiatr(0, -6, 160)], [tlum([-7, -34, 7, -16], 6, 5, mood="calm", walk=0.8, walkDir=90, bothWays=True)], [("whoosh_quick", 0, -10)], vivid=0.7)
# ================= 5. stają autobusy, trójka utyka
BUS = {"extra": [["autobus", -1.5, -17, 14, 1]], "zaspa": 0.7}
cu = c(5); st = L(c(5, 2), cu)
S("autobus", cu, B, "noc", [], cam([-1.2, 4.0, -9], [5.5, 2.0, 5.5], to=[4.6, 2.2, 3.4], fov=50, shake=SH(st, 0.9, 14)), [wiatr(0, -6, 600), puch((-0.5, 1.6, -7.5), st, 110), lampa(10.5, -11)], [], [("lup", st, 0), ("psss", st + 6, -4), ("wiatr", 0, -4)], params=BUS, still=True)
cu = c(5, 4)
S("utyka", cu, B, "noc", rodzina(-1.3, -2, "tataM", "nervous", "sad", fts=[(c(5, 7), "hollowShock")], life=0.6) + [A("mama", 2.4, -2.2, "worried", -10, [(c(5, 8), "nervous")], [("fists", 0)])], cam([0.5, 4.3, -2], [1.6, 4.0, 7.4], fov=48), [wiatr(0, -4, 600), para(-0.8, 4.3, -0.9), para(2.6, 3.9, -1.2)], [], [("dudnienie", 0, -8)], params=BUS, still=True)
# ================= 6. postój: tłum, taksówek prawie nie ma
POST = {"extra": [["postoj", 5.6, -7, 0, 1]]}
Q = lambda seed, mood="worried", facing=0, gap=2.4: [tlum([-8.5, -20, -gap, -7.5], 11, seed, facing=facing, mood=mood, walk=0.0), tlum([gap, -20, 8.5, -8.6], 9, seed + 1, facing=facing, mood=mood, walk=0.0)]
cu = c(6)
S("postoj", cu, B, "noc", [], cam([1.0, 4.6, -10], [-3.2, 7.2, 6.5], to=[-1.6, 5.4, 4.6], fov=52), [wiatr(0, -8, 500), lampa(10.5, -11), lampa(-10.5, -11)], Q(20, gap=0.2), [("whoosh_air", 0, -8), ("wiatr", 0, -8)], params=POST, still=True)
cu = c(6, 4)
S("brak", cu, B, "noc", [A("kolejkaA", 2.2, -6, "worried", -8, [(c(6, 7), "sad")], [("shrugOut", 6)])], cam([3.2, 4.9, -6.4], [1.6, 4.5, 3.4], fov=50), [wiatr(0, -8, 500)], [tlum([-8, -20, 0, -10], 8, 22, walk=0.0)], [("wiatr", 0, -8)], params=POST)
# ================= 7. zmarznięci ludzie robią krok w bok
cu = c(7)
S("spojrzenie", cu, B, "noc", [A("kolejkaB", -1.3, -5.6, "blank", 12, [(c(7, 3), "awe")], life=0.6), A("kolejkaA", 1.9, -6.0, "worried", -8, [(c(7, 4), "softSmile")], life=0.6)], cam([0.3, 3.9, -5.8], [-0.7, 4.0, 2.6], fov=46), [wiatr(0, -8, 300), para(-1.0, 3.7, -4.6), para(2.1, 4.2, -5.0)], Q(20), [("plum", 0, -8)], params=POST, still=True)
cu = c(7, 5); n = L(c(8), cu)
S("krok", cu, B, "noc", [A("kolejkaB", -1.3, -5.6, "softSmile", 12, path=[[-1.3, -5.6], [-4.2, -5.4]], clips=[("walk", 0)]), A("kolejkaA", 1.5, -6.0, "softSmile", -8, path=[[1.5, -6.0], [4.4, -5.7]], clips=[("walk", 0)]), A("dziadek", -1.4, -9.2, "softSmile", 0, path=[[-1.4, -9.2], [-4.4, -9.0]], clips=[("walk", 0)]), A("gospodyni", 1.4, -9.6, "softSmile", 0, path=[[1.4, -9.6], [4.4, -9.2]], clips=[("walk", 0)])],
  cam([0, 3.4, -7], [0, 5.6, 5.4], push=0.08, fov=52), [wiatr(0, -8, 300), V("flare", pos=[0, 3.5, -20], size=7, color="#ffd890", lit=[{"f": 4, "v": 0}, {"f": n, "v": 0.4}])], Q(20, "calm", gap=3.6), [("kroki", 0, -2), ("blask", 6, -6)], params=POST, still=True)
# ================= 8. rodzina na początek
cu = c(8)
S("szpaler", cu, B, "noc", rodzina(-0.9, -13, "tataM", "awe", "awe", to=(-0.8, -8), fts=[(c(8, 3), "softSmile")], fss=[(c(8, 3), "dotSmile")]) + [A("mama", 1.9, -13.2, "awe", path=[[1.9, -13.2], [1.9, -8.2]], clips=[("walk", 0)], faces=[(c(8, 4), "softSmile")])],
  cam([0.3, 3.9, -10], [0.2, 4.0, 2.8], fov=48, push=0.02), [wiatr(0, -8, 300), V("flare", pos=[0.4, 4, -24], size=8, color="#ffd890", lit=[{"f": 0, "v": 0.4}])], [tlum([-9, -18, -4.6, -5], 9, 24, facing=60, mood="calm", walk=0.0), tlum([4.8, -18, 9, -5], 8, 25, facing=-60, mood="calm", walk=0.0)], [("kroki", 0, -8)], still=True)
cu = c(8, 4)
S("poczatek", cu, B, "noc", rodzina(0, -6, "tataM", "softSmile", "dotSmile", fss=[(c(8, 5), "bigHappy")], life=0.6), cam([0, 5.2, -6.2], [1.0, 5.1, 0.2], fov=46), [wiatr(0, -8, 260)], [tlum([-9, -18, -4, -9], 6, 24, mood="calm", walk=0.0), tlum([4, -18, 9, -9], 6, 25, mood="calm", walk=0.0)], [("dzyn", 2, -6)])
# ================= 9. obca pani i jej taksówka
cu = c(9)
S("pani", cu, B, "noc", [A("pani", 2.7, -5.8, "bigHappy", -15, clips=[("wave", 0)], faces=[(c(9, 2), "softSmile")])], cam([1.4, 3.7, -7], [0.8, 3.9, 4.2], fov=50), [wiatr(0, -8, 260), V("auto", **{"from": [-1.9, -24], "to": [-1.9, -9.5], "f0": -14, "f1": 26, "taxi": True, "brake": True})], [], [("samochod" if os.path.exists("sfx/samochod.wav") else "klakson", 0, -10), ("psss", 22, -8)], still=True)
cu = c(9, 3)
S("dotaksowki", cu, B, "noc", [A("pani", 2.3, -4.6, "softSmile", -20, clips=[("showHand", 0)], faces=[(c(9, 5), "happyArcs")])] + rodzina(-2.2, -4.2, "tataM", "awe", "bigHappy", yaw=15, fts=[(c(9, 5), "happyArcs")]), cam([0.05, 3.9, -5], [0.3, 4.8, 9.0], fov=50),
  [wiatr(0, -8, 260), V("auto", **{"from": [0, -11.5], "taxi": True})] + swiatla(0, -11.5, 0.3), [], [("dzyn", 0, -8)], still=True)
# ================= 10. kierowca hamuje
cu = c(10); hm = L(c(10, 4), cu)
S("hamuje", cu, B, "noc", [], cam([0, 2.6, -9], [4.8, 2.1, 5.6], fov=52, shake=SH(hm, 1.2, 16)), [wiatr(0, -8, 700), V("auto", **{"from": [0, -34], "to": [0, -7.5], "f0": -10, "f1": hm + 6, "taxi": True, "brake": True}), puch((0, 0.8, -2), hm, 160)], [], [("dudnienie", 0, -6), ("pisk", hm - 4, -10), ("lup", hm + 4, 0)], params={"zaspa": 0.45}, still=True)
cu = c(10, 5)
S("niejade", cu, B, "noc", [A("kierowca", 3.7, -5, "angryTalk", -18, clips=[("handUpInR", 2)], talk=[c(10, 5), c(10, 7)])], cam([2.6, 4.2, -5], [1.6, 4.0, 2.9], fov=48, shake=SH(L(c(10, 6), cu), 0.5, 8)), [wiatr(0, -8, 700), V("auto", **{"from": [-1.4, -10], "taxi": True})] + swiatla(-1.4, -10, 0.35), [], [("stuk", L(c(10, 6), cu), -4)], params={"zaspa": 0.45})
# ================= 11. pieszo, aż mały u dziadków
cu = c(11)
S("brna", cu, B, "noc", rodzina(-1.2, -9, "tataM", "grittedAngry", "worried", to=(-0.8, -5.4)) + [A("mama", 2.2, -10, "worried", path=[[2.2, -10], [2.4, -6.2]], clips=[("walk", 0)])], cam([0.5, 3.6, -7.5], [-1.4, 3.5, 4.8], fov=48, push=0.03), [wiatr(0, -6, 800), para(-0.4, 4.3, -5)], [], [("kroki", 0, 0), ("wiatr", 0, -2)], params={"zaspa": 1.0}, still=True)
cu = c(11, 3)
S("dziadkowie", cu, M, "", [A("babcia", -2.9, -1.6, "softSmile", 12, clips=[("presentPlate", 0)], faces=[(c(11, 7), "happyArcs")]), A("synek", -0.2, -1.0, "dotSmile", 0, [(c(11, 5), "bigHappy")]), A("dziadek", 2.7, -1.7, "happyArcs", -12)], cam([0, 3.0, -1.6], [0.6, 3.4, 8.0], fov=46), [para(-0.1, 2.8, -0.4)], [], [("dzyn", 0, -6), ("dom", 0, -6)], params={"seed": 1, "clear": [[-4, -7, 4.5, -3]], "godz": [19, 40]}, still=True)
# ================= 12. normalny człowiek zostałby w domu
cu = c(12)
S("zostalby", cu, M, "", [A("tata", -1.5, -1.6, "deadpan", 8, [(c(12, 3), "smug")]), A("mama", 1.7, -1.6, "neutralTalk", -8, [(c(12, 2), "coolSmirk")])], cam([0.1, 4.0, -1.6], [-0.4, 4.1, 6.8], fov=45), [], [], [("clock_tick", 0, -4)], params={"seed": 1, "clear": [[-4, -7, 4.5, -3]], "godz": [19, 55]}, still=True)
# ================= 13. wracają w śnieg po pas
cu = c(13); ps = L(c(13, 4), cu)
S("wracaja", cu, B, "noc", [A("tataM", -1.8, -10, "brave", path=[[-1.8, -10], [-1.4, -6]], clips=[("walk", 0)]), A("mama", 1.7, -10.4, "brave", path=[[1.7, -10.4], [1.9, -6.2]], clips=[("walk", 0)])], cam([0, 3.7, -8], [3.2, 3.6, 4.4], fov=50, push=0.03, shake=SH(ps, 0.6, 10)), [wiatr(0, -6, 900), puch((0, 2.2, -6), ps, 90)], [], [("lup", 0, -4), ("wiatr", 0, 0), ("kroki", 4, -2)], params={"zaspa": 1.95}, still=True)
cu = c(13, 7)
S("sylwester", cu, B, "noc", [A("mama", 1.5, -4, "bigHappy", -8, [(c(13, 9), "laugh")], [("armsUp", L(c(13, 9), cu))]), A("tataM", -2.0, -4.8, "awe", 10, [(c(13, 9), "bigHappy")])], cam([0, 4.0, -4.4], [0.6, 3.7, 4.2], fov=48), [wiatr(0, -6, 500), para(1.8, 3.9, -3), puch((1.5, 2.2, -3.4), L(c(13, 9), cu), 90)], [], [("okrzyk_hej", L(c(13, 9), cu), -8), ("dzyn", L(c(13, 9), cu), -4)], params={"zaspa": 1.95}, still=True)
# ================= 14. samochody stają i zabierają obcych
cu = c(14); sj = L(c(14, 4), cu)
S("samochod", cu, B, "noc", [], cam([-0.6, 3.0, -9], [-5.2, 3.0, 5.0], fov=52), [wiatr(0, -8, 500), V("auto", **{"from": [0, -36], "to": [0, -9.5], "f0": -10, "f1": sj + 8, "brake": True, "color": "#d8483a"}), V("flare", pos=[0, 2, -5], size=5, color="#fff0c0", lit=[{"f": 0, "v": 0.1}, {"f": sj + 8, "v": 0.45}])], [], [("klakson", 2, -10), ("psss", sj + 4, -8)], params={"zaspa": 0.4}, still=True)
cu = c(14, 5)
S("obcych", cu, B, "noc", [A("kierowca", 2.7, -4.8, "bigHappy", -20, clips=[("wave", 0)]), A("tataM", -2.0, -4.6, "awe", 20, [(c(14, 7), "bigHappy")]), A("mama", -4.3, -7.4, "happyArcs", 25)], cam([-0.2, 3.9, -5], [0, 4.6, 8.4], fov=52), [wiatr(0, -8, 400), V("auto", **{"from": [0, -10.6], "color": "#d8483a"})] + swiatla(0, -10.6, 0.4), [], [("dzyn", 4, -6)], params={"zaspa": 0.4}, still=True)
# ================= 15. impreza bez gości
CL = [[-4, -3, 4, 2]]
cu = c(15)
S("docieraja", cu, M, "", [A("tataM", 3.6, -6.4, "bigHappy", -8, clips=[("armsUp", 6)]), A("mama", 6.6, -6.2, "bigHappy", -12, clips=[("wave", 4)])], cam([5.0, 4.0, -6.6], [3.6, 4.2, 2.8], fov=48), [puch((4.6, 4.4, -5.6), 6, 80)], [], [("stuk", 0, 0), ("okrzyk_hej", 6, -8)], params={"drzwi": True, "godz": [21, 30], "clear": [[-4, -7, 4.5, -3]]}, still=True)
cu = c(15, 5); ju = L(c(15, 7), cu)
S("pusto", cu, M, "", [A("gospodarz", -4.9, -2.4, "blank", 25, [(c(15, 7), "worried")], life=0.4), A("gospodyni", 5.4, -2.4, "blank", -25, [(c(15, 7), "worried")], life=0.4)], cam([0, 3.2, -5], [0, 5.6, 8.6], to=[0, 4.6, 6.2], fov=52), [], [], [("wiatr", 0, -10), ("clock_tick", 4, 0), ("plum", ju, -4)], params={"godz": [21, 31]}, still=True)
# ================= 16. siedzą w kożuchach
cu = c(16)
S("czekaja", cu, M, "", [A("tata", -4.6, -1.2, "deadpan", 14, life=0.4), A("mama", -1.6, -1.0, "blank", 5, [(c(16, 3), "deadpan")], life=0.4), A("gospodyni", 1.5, -1.0, "deadpan", -5, life=0.4), A("gospodarz", 4.6, -1.2, "blank", -14, [(c(16, 4), "nervous")], life=0.4)], cam([0, 3.7, -1.2], [0, 4.0, 10.2], fov=48), [], [], [("clock_tick", 0, 0), ("clock_tick", 30, 0)], params={"godz": [22, 45], "clear": [[-1, -7, 1, -3]]}, still=True)
# ================= 17. ktoś puka
cu = c(17); pk = L(c(17, 1), cu)
S("puka", cu, M, "", [A("gospodyni", 2.2, -4.6, "blank", 20, [(c(17, 1), "hollowShock")])], cam([3.6, 4.0, -8], [1.4, 4.0, 1.4], fov=48, shake=SH(pk, 0.7, 10)), [V("shockwave", pos=[5, 4.2, -10.4], size=2.4, on=pk, life=12, pal="gold", dome=False, tilt=[math.pi / 2, 0, 0])], [], [("stuk", pk, 2), ("stuk", pk + 6, 2)], params={"godz": [23, 5], "clear": [[-4, -7, 4.5, -3]]}, still=True)
cu = c(17, 2)
S("jeszcze", cu, M, "", [A("gosc", 5.0, -7.2, "bigHappy", -5, clips=[("armsUp", 2)], faces=[(c(17, 4), "laugh")]), A("gospodarz", 1.4, -5.6, "awe", 25, [(c(17, 4), "bigHappy")])], cam([3.6, 4.0, -7], [2.4, 4.1, 2.8], fov=48), [puch((5, 4.8, -6.4), 3, 120)], [], [("stuk", 0, 0), ("okrzyk_hej", 4, -6)], params={"drzwi": True, "godz": [23, 20], "clear": [[-4, -7, 4.5, -3]]}, still=True)
# ================= 18. po północy: trójka rodzeństwa
cu = c(18); pn = L(c(18, 2), cu)
S("polnoc", cu, M, "", [A("tata", -0.8, -4.2, "blank", 15, [(c(18, 2), "hollowShock")], look=[0.05, -0.02])], cam([0.9, 5.2, -6.5], [-0.5, 4.3, 2.4], fov=48), [V("flare", pos=[1.7, 7.3, -10.5], size=2.4, color="#ffd070", lit=[{"f": pn, "v": 0}, {"f": pn + 3, "v": 0.5}])], [], [("bim", pn, 0)], params={"godz": [0, 25], "clear": [[-4, -7, 4.5, -3]]}, still=True)
cu = c(18, 3); tr = L(c(18, 6), cu)
S("rodzenstwo", cu, M, "", [A("siostra", 2.0, -6.0, "bigHappy", 5, clips=[("wave", tr)]), A("brat", 5.0, -7.0, "bigHappy", 0, clips=[("armsUp", tr)], faces=[(c(18, 7), "laugh")]), A("brat2", 8.0, -6.0, "laugh", -10)], cam([5.0, 4.0, -6.6], [4.2, 4.2, 4.2], fov=50, shake=SH(tr, 0.6, 10)), [puch((5, 5, -5.4), tr, 150)], [], [("stuk", 0, 0), ("bum", tr, -4), ("oklaski", tr + 4, -10)], params={"drzwi": True, "godz": [0, 26], "clear": [[-4, -7, 4.5, -3], [8, -10, 11, -6]]}, still=True)
# ================= 19. pieszo torami tramwajowymi
cu = c(19)
S("centrum", cu, B, "noc", [A("brat", 0, -14, "brave", path=[[0, -14], [0, -9.6]], clips=[("walk", 0)]), A("siostra", -2.6, -16.4, "brave", path=[[-2.6, -16.4], [-2.6, -12]], clips=[("walk", 0)]), A("brat2", 2.8, -17, "worried", path=[[2.8, -17], [2.8, -12.6]], clips=[("walk", 0)])], cam([0, 3.9, -12], [2.6, 3.4, 1.4], fov=48, push=0.03), [wiatr(0, -8, 800)], [], [("wiatr", 0, 0), ("kroki", 0, -2)], params={"tory": True}, still=True)
cu = c(19, 4); tw = L(c(19, 5), cu)
S("tory", cu, B, "noc", [A("brat", 0, -19, "brave", 180, path=[[0, -19], [0, -23]], clips=[("walk", 0)]), A("siostra", -2.6, -17, "brave", 180, path=[[-2.6, -17], [-2.6, -21]], clips=[("walk", 0)]), A("brat2", 2.8, -16.4, "brave", 180, path=[[2.8, -16.4], [2.8, -20.4]], clips=[("walk", 0)])], cam([0, 4.6, -30], [0.2, 1.7, 3.6], to=[0.2, 7.2, 5.6], tto=[0, 3.4, -30], fov=52), [wiatr(0, -8, 800)] + [lampa(x, z, 0.45) for x in (-10.5, 10.5) for z in (-11, -23, -35)], [], [("kroki", 0, 0), ("dudnienie", tw, -4)], params={"tory": True}, still=True)
# ================= 20. nikt nie wraca, wszyscy śpią
cu = c(20)
S("razem", cu, M, "", [A("tata", -4.4, -1.2, "laugh", 14, clips=[("cheerLoop", 0)]), A("brat", -1.0, -1.4, "bigHappy", 4), A("mama", 2.0, -1.2, "laugh", -6), A("siostra", 5.0, -1.4, "bigHappy", -14, clips=[("cheerLoop", 4)])], cam([0.3, 3.8, -1.2], [0.4, 4.0, 9.8], fov=48), [V("embers", count=60, box=[10, 5, 4], centre=[0, 5, 0], color="#ffd24a", size=0.1, speed=-0.04)], [], [("oklaski", 0, -6), ("okrzyk_hej", 2, -6)], params={"godz": [1, 40]}, still=True)
cu = c(20, 4)
LEZ = dict(lift=0.62, pitch=90, blink=False, life=0.2, emote=False)
S("spia", cu, M, "ciemno", [A("tata", -3.9, -1.6, "eyesClosedTalk", 0, **LEZ), A("mama", -1.2, -1.6, "happyArcs", 0, **LEZ), A("brat", 1.6, -1.6, "yawn", 0, **LEZ), A("siostra", 4.3, -1.6, "happyArcs", 0, **LEZ)], cam([0.2, 0.8, -3.2], [0.4, 10.5, 5.6], to=[0.2, 9.6, 4.6], fov=46), [], [], [("chrapanie", 0, 0)], params={"godz": [3, 15], "clear": [[-6, -7, 6, 1]]}, still=True)
# ================= 21. zima stulecia
cu = c(21); zs = L(c(21, 4), cu)
S("swit", cu, B, "swit", [], cam([0, 9, -40], [-1.2, 9.5, 12], to=[1.0, 7, 9.5], tto=[0, 11, -40], fov=54), [wiatr(0, -8, 300), napis("ZIMA", (0, 14.4, -14), 5.4, L(c(21, 3), cu)), napis("STULECIA", (0, 10.8, -14), 5.6, zs, "#ffd24a")], [], [("dudnienie", 0, -4), ("bum", zs, 0)], params={"zaspa": 1.8, "extra": [["autobus", -2, -19, 25, 1]]}, still=True)
# ================= 22. zadzwoń do dziadków (ta sama para, 48 lat później: wąsy znowu białe)
OLD = {"seed": 1, "clear": [[-4, -7, 4.5, -3]], "godz": [18, 0]}
cu = c(22)
S("dzis", cu, M, "", [A("tataStary", -1.4, -1.6, "softSmile", 8, [(c(22, 3), "happyArcs")]), A("mamaStara", 1.6, -1.6, "happyArcs", -8, [(c(22, 3), "bigHappy")], [("wave", L(c(22, 1), cu))])], cam([0.3, 3.7, -1.6], [0.1, 3.9, 9.0], fov=45), [], [], [("dzyn", 0, 0), ("dzyn", 8, -2)], params=OLD, still=True)
cu = c(22, 4)
S("wasybiale", cu, M, "", [A("tataStary", 0, -1.6, "softSmile", 0, [(c(22, 6), "coolSmirk"), (c(22, 8), "bigHappy")], [("nod", L(c(22, 6), cu))])], face("tataStary", 0, -1.6, side=0.8, dist=5.6, push=0.1), [], [], [("plum", 0, -6), ("krysztal", L(c(22, 8), cu), -8)], params=OLD, still=True)

for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 30
    d = nxt - fr(s["cue"])
    if d < 18: print("KRÓTKIE", s["id"], d)
    for a in s["actors"]:
        p = a.get("path")
        if p: a["path"] = [{"f": round((d - 1) * k / (len(p) - 1)), "pos": list(q)} for k, q in enumerate(p)]
story = {"audio": "audio/sylwester78.wav", "width": 720, "height": 1280, "names": ["Warszawa,"], "sfx": [], "endHoldFrames": 30, "shots": shots, "music": [{"cue": 0, "mood": "napiecie"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(shots), "ujęć")
