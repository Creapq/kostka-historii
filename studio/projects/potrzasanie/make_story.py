"""story.json dla „Potwór zabiera tych, co potrząsają prezentem” (zgłoszenie #28, film PL, 22.12.2026).
usage: python projects/potrzasanie/make_story.py   (z folderu studio), potem npx tsx scripts/build-video.ts projects/potrzasanie
Jedno miejsce: wesołe miasteczko w Wigilię (set funfair). Własne rzeczy: budka z frytkami (FB), choinka (TREE),
rząd czapek przy karuzeli, czapki na bruku. Zasada świata widoczna: czerwony „!” nad głową (vfx "bang", silnik vfx/index.ts).
Potwór (monster, skala 1.4) stoi przy budce; Papafritas (olbrzymi ziemniak, skala 3) wstaje zza budki."""
import json, os, math, re

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

_SENT, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"):
    _SENT.append(_i); _i += len(re.findall(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż'-]+", _l))
c = lambda n, k=0: _SENT[n - 1] + k

# ---------------------------------------------------------------- światło
DAY = {"sky": {"top": "#3f8ae8", "horizon": "#cfe6fa", "gradientHeight": 0.5, "haze": "#e4eefa", "hazeHeight": 0.05, "cloudLight": "#ffffff", "cloudDark": "#b8c8e0", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 3},
       "fog": {"color": "#d8e6f6", "density": 0.004},
       "lights": {"hemi": {"sky": "#e2ecff", "ground": "#d8cfc4", "intensity": 0.85}, "key": {"color": "#fff0da", "intensity": 2.2, "from": [0.55, 0.42, 0.65], "shadow": True}},
       "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.1, "radius": 0.6, "threshold": 1.0}, "ao": {"radius": 1.2, "intensity": 0.8}, "grade": {"saturation": 1.12, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.97], "gamma": 1, "vignette": 0.12}}}
GOLD = json.loads(json.dumps(DAY)); GOLD["lights"]["key"].update(color="#ffcf9c", intensity=2.0, **{"from": [0.6, 0.26, 0.7]}); GOLD["sky"].update(horizon="#ffc89a", haze="#f8d8b8", cloudLight="#ffe0c8")
GOLD["fog"]["color"] = "#ecd4c4"; GOLD["post"]["grade"]["gain"] = [1.07, 1.0, 0.92]

MX, MZ = 4.4, -9.4          # potwór przy budce
FBX, FBZ = 5.6, -16.5       # budka z frytkami (front do +z)
PFX, PFZ = 6.0, -30.0       # Papafritas za budką
TRX, TRZ = -5.4, -21.0      # choinka
CLEAR = [[2.4, -20.0, 9.0, -13.2], [-8.8, -24.0, -2.0, -18.0], [-1.0, -32.0, 11.0, -21.0]]
SCENES = {
    "day": dict(set="funfair", setParams={"clear": CLEAR}, look="SUNNY_TOY", lookOverrides=DAY, shadow={"focus": [0, 0, -10], "extent": 40}),
    "gold": dict(set="funfair", setParams={"clear": CLEAR}, look="SUNNY_TOY", lookOverrides=GOLD, shadow={"focus": [0, 0, -12], "extent": 48}),
}

# ---------------------------------------------------------------- aktorzy i kamera
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), talk=False, **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": cl, "word": w} if isinstance(w, int) and w >= 0 else {"clip": cl, "at": -w - 1000}) for cl, w in clips]
    if talk: a["talk"] = True
    a.update(kw); return a
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "mouthSmall": "dotSmile", "disgust": "nervous"}

def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.7, tto=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push * 1.2) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    t1 = list(tto) if tto else t
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear" if not tto else "easeInOutSine"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
# zbliżenia na twarz: Ola (0.8), Staś (0.56), dorośli (1.0), potwór (1.4), ziemniak (3)
def olaC(x, z, side=1.2, dist=6.6, ty=3.6, h=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def stasC(x, z, side=1.0, dist=5.2, ty=2.5, h=2.8, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def adC(x, z, side=1.4, dist=7.4, ty=4.5, h=4.8, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def monC(x=MX, z=MZ, side=-1.6, dist=15.0, ty=7.6, h=7.0, **kw):
    kw.setdefault("push", 0.05); return cam([x, ty, z], [x + side, h, z + dist], **kw)
def monW(x=MX, z=MZ, side=-3.0, dist=17.0, ty=5.2, h=4.6, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def med(x, z, side=2.0, dist=11.5, h=4.2, ty=3.4, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.7, 0.7], "mode": "alt", "decay": 0.75}]

def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def cone(pos, r, h, color, **kw): return dict(shape="cone", pos=list(pos), size=[r, h], color=color, **kw)
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def BANG(x, y, z, at=0, size=1.5): return {"type": "bang", "pos": [x, y, z], "at": at, "size": size}
def PUFF(x, z, y=2.0, size=3.0): return {"type": "steam", "pos": [x, y, z], "count": 10, "spread": 2.0, "rise": 3.0, "size": size, "period": 40, "opacity": 0.55, "color": "#f4eef8"}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": 0.0, "seed": seed, **kw}

# ---------------------------------------------------------------- budka z frytkami, choinka, czapki
def BOOTH():
    x, z = FBX, FBZ
    return [box([x, 1.2, z], [4.4, 2.4, 2.2], "#ffc928"), box([x, 2.5, z + 0.3], [4.8, 0.2, 2.8], "#fff6e4"),
            box([x - 2.1, 3.8, z - 0.6], [0.3, 2.6, 0.3], "#fff6e4"), box([x + 2.1, 3.8, z - 0.6], [0.3, 2.6, 0.3], "#fff6e4"),
            box([x, 5.25, z], [5.2, 0.4, 3.0], "#ff4d5e"), box([x, 5.5, z], [4.8, 0.2, 2.6], "#fbfdff"),   # daszek ze śniegiem
            box([x, 6.9, z - 0.4], [1.6, 2.6, 0.9], "#e8202c"),                                               # szyld: czerwona paczka
            box([x - 0.5, 8.6, z - 0.4], [0.32, 1.6, 0.32], "#ffd04a"), box([x, 8.9, z - 0.4], [0.32, 2.1, 0.32], "#f6b92e"), box([x + 0.5, 8.5, z - 0.4], [0.32, 1.4, 0.32], "#ffd04a"),
            dict(shape="plate", pos=[x, 3.0, z + 1.16], size=[3.6, 0.9, 0.08], color="#e8202c", text="FRYTKI", bg="#e8202c", ink="#fff2a0")]
def TREE():
    x, z = TRX, TRZ
    it = [cyl([x, 0.7, z], 0.5, 1.4, "#7a4a28"), cone([x, 4.0, z], 3.2, 5.0, "#2f8a4a"), cone([x, 6.6, z], 2.5, 4.0, "#3ba05a"), cone([x, 9.0, z], 1.7, 3.2, "#2f8a4a"),
          sph([x, 10.9, z], 0.5, "#ffd24a", glow=0.6)]
    for k, (dx, y, dz, col) in enumerate([(-1.8, 3.2, 1.6, "#e8202c"), (1.7, 3.6, 1.5, "#2fa8ff"), (0.4, 5.6, 1.9, "#ffd24a"), (-1.0, 7.4, 1.3, "#ff86b4"), (1.1, 8.0, 1.0, "#e8202c"), (-0.2, 4.4, 2.6, "#fff6e4")]):
        it.append(sph([x + dx, y, z + dz], 0.32, col, glow=0.25))
    return it
HAT_COLS = ["#2f7ae0", "#3fae4a", "#ff86b4", "#a8703a", "#8a4ac8", "#ffc928"]
def HATROW(x0=-4.0, z=-7.0):
    it = []
    for k, col in enumerate(HAT_COLS):
        x = x0 + k * 1.45
        it += [sph([x, 0.02, z], 0.6, col, mrotX=0), sph([x, 0.72, z], 0.2, "#fbfdff")] if k % 2 == 0 else [cyl([x, 0.32, z], 0.6, 0.6, col), box([x, 0.08, z + 0.6], [1.1, 0.1, 0.6], col)]
    return it
def CAP(x, z, col="#a8703a", spin=None):
    base = dict(pivot=[x, 0.0, z])
    if spin: base.update(rotY=0, rotY1=spin[2], f0=spin[0], f1=spin[1])
    return [cyl([x, 0.34, z], 0.62, 0.62, col, **base), box([x, 0.08, z + 0.62], [1.1, 0.1, 0.6], col, **base)]
def REDCAP(x, z, spin=None):
    base = dict(pivot=[x, 0.0, z])
    if spin: base.update(rotY=0, rotY1=spin[2], f0=spin[0], f1=spin[1])
    return [sph([x, 0.02, z], 0.58, "#e02a32", **base), sph([x, 0.72, z], 0.2, "#e02a32", **base)]
def GIFTB(x, z, col="#2fae5a"): return [box([x, 0.45, z], [0.95, 0.85, 0.85], col), box([x, 0.46, z], [1.0, 0.88, 0.2], "#f2c230")]
def NOTOUCH(): return [box([-6.4, 1.5, -5.0], [0.2, 3.0, 0.2], "#8a6bff"), dict(shape="plate", pos=[-6.4, 3.2, -4.86], size=[2.6, 1.0, 0.1], color="#fff2a0", text="NIE DOTYKAĆ", bg="#fff2a0", ink="#e8202c")]
def SET(*extra): return [props(*BOOTH(), *TREE(), *[e for e in extra if "shape" in e])] + [e for e in extra if "type" in e]

def CROWD(seed=1, n=6, mood="calm", walk=0.5, back=-14):
    return [crowd([-6.8, back - 18, 1.0, back], n, "water", 0, seed, mood=mood, walk=walk, walkDir=0, bothWays=True),
            crowd([-7.2, -6, -6.0, 2], 2, "fire", 90, seed + 3, mood=mood, walk=0.3, walkDir=0, bothWays=True)]

# ---------------------------------------------------------------- ujęcie
MANUAL_SFX = {}
def sfx(cue, kind, at_=0, gain=-4, **kw): MANUAL_SFX.setdefault(cue, []).append({"type": kind, "at": at_, "gain": gain, **kw})
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), still=False, **over):
    if still: camera["punch"] = [{"f": 0, "z": 1}]   # bez doskoku na twarz (kadr na stopę, buty, budkę)
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    s.update(over)
    ex = list(MANUAL_SFX.get(cue, []))
    if any(k.get("f") == -1 for k in camera.get("keys", [])): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if shots and shots[-1]["lookOverrides"] != s["lookOverrides"]: ex.append({"type": "transition", "at": 0, "gain": -5})
    pops = ["pop_soft", "pop_c", "pop_soft_in", "pop_b"]
    for a in actors:
        for fc in a["faces"][1:2]:
            if "word" in fc: ex.append({"type": pops[(len(shots) + fc["word"]) % 4], "word": fc["word"], "gain": -10})
    for v in s.get("vfx", []):
        if v.get("type") == "bang": ex.append({"type": "dzyn", "at": v["at"], "gain": -6})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"
    shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)
OLA = lambda x, z, face="neutralTalk", **k: A("ola", x, z, k.pop("yaw", 0), face, **k)
STAS = lambda x, z, face="neutralTalk", **k: A(k.pop("ch", "stas"), x, z, k.pop("yaw", 0), face, **k)
PAN = lambda x, z, face="neutralTalk", **k: A("pan", x, z, k.pop("yaw", 0), face, **k)
BAB = lambda x, z, face="neutralTalk", **k: A("babcia", x, z, k.pop("yaw", 0), face, **k)
MON = lambda x=MX, z=MZ, face="grittedAngry", **k: A("potwor", x, z, k.pop("yaw", -15), face, **k)
PF = lambda x=PFX, z=PFZ, face="dotSmile", **k: A("papafritas", x, z, k.pop("yaw", 0), face, **k)
PY, SY, OY = 6.4, 3.4, 4.6     # wysokość „!” nad: panem, Stasiem, Olą
MBY = 12.2                      # „!” nad potworem

# ================================================================ 1. zasada (pan potrząsa, „!” od 1. klatki)
cu = c(1)
S("rule", cu, "day", [PAN(-0.6, -4.0, "hollowShock", yaw=10, prop="gift", propColor="#e8202c", clips=[("jarShake", -1000)], faces=[(c(1, 7), "scream")], look=[0.03, 0.0]),
                      MON(MX, -12.0, "smug", yaw=-25, life=0.6)],
  cam([0.4, 4.7, -6.0], [-0.6, 4.9, 2.2], push=0.06, whip=-2), vfx=SET(BANG(-0.6, PY, -4.0, 0)), crowds=CROWD(1, back=-16))
for _f in (2, 6, 10): sfx(cu, "click", _f, -6)
cu = c(1, 4)
S("takes", cu, "day", [MON(MX, MZ, "smug", yaw=-10, faces=[(c(1, 6), "bigHappy")], look=[0.0, 0.03])], monC(side=-1.2, push=0.08), vfx=SET(), crowds=CROWD(2, n=4))
# ================================================================ 2. jeden grzechot… chaps
cu = c(2)
for _f in (2, 5, 8, 11): sfx(cu, "click", _f, -7)
S("rattle", cu, "day", [PAN(-0.8, -4.0, "dotSmile", yaw=15, prop="gift", propColor="#e8202c", clips=[("jarShake", -1000)], faces=[(c(2, 3), "hollowShock")])],
  adC(-0.8, -4.0, side=1.6, ty=4.8, h=5.0), vfx=SET(BANG(-0.8, PY, -4.0, L(c(2, 3), cu))), crowds=CROWD(3, n=4))
cu = c(2, 6)
S("chaps", cu, "day", [MON(1.2, -9.0, "scream", yaw=0, clips=[("reachBoth", 0)])],
  cam([1.2, 6.6, -9.0], [-0.6, 4.2, 4.0], push=0.12, whip=3, shake=IMPACT(2)), vfx=SET(PUFF(-0.8, -4.0), props(*CAP(-0.8, -4.0))), crowds=CROWD(4, n=3, mood="panic"))
sfx(cu, "lup", 1, -2); sfx(cu, "bum", 2, -6)
cu = c(2, 8)
S("onlyCap", cu, "day", [MON(MX, -12.5, "happyArcs", yaw=-20, life=0.5)],
  cam([-0.8, 0.6, -4.0], [0.6, 2.0, 1.6], push=0.05), vfx=SET(props(*CAP(-0.8, -4.0)), PUFF(-0.8, -4.0, y=1.2, size=2.0)), crowds=CROWD(5, n=4), still=True)
sfx(cu, "pac", 0, -6)
# ================================================================ 3. rząd czapek, prezenty jak jajka
cu = c(3)
S("hatRow", cu, "day", [BAB(-6.0, -11.0, "nervous", yaw=60, prop="gift", propColor="#2fa8ff", clips=[("giftHold", -1000)], life=0.4)],
  cam([-1.6, 0.8, -7.0], [2.6, 2.4, -2.6], push=0.06, tto=[-4.0, 2.2, -12.0]), vfx=SET(props(*HATROW())), crowds=CROWD(6, n=5, back=-18))
cu = c(3, 8); n_ = fr(c(4)) - fr(cu)
S("eggs", cu, "day", [BAB(-1.0, -5.6, "nervous", yaw=None, prop="gift", propColor="#2fa8ff", clips=[("walk", -1000), ("giftHold", -1000)], faces=[(c(3, 12), "worried")],
                          path=[{"f": 0, "pos": [-1.0, -8.2]}, {"f": n_, "pos": [-1.0, -5.6]}])],
  adC(-1.0, -5.4, side=-0.4, dist=8.0, ty=4.2, h=4.6, push=0.04), vfx=SET(), crowds=CROWD(7, n=5))
sfx(cu, "kroki", 0, -16, dur=2.0)
# ================================================================ 4. potwór pilnuje, stopa wystukuje nutkę
cu = c(4)
S("guard", cu, "day", [MON(MX, MZ, "grittedAngry", yaw=-20, faces=[(c(4, 2), "angryFrown")], look=[-0.04, 0.0])], monW(side=-4.0), vfx=SET(), crowds=CROWD(8, n=6, back=-15))
cu = c(4, 4)
S("tap", cu, "day", [MON(MX, MZ, "grittedAngry", yaw=-20, clips=[("footTap", 0)])],
  cam([MX + 0.3, 2.4, MZ + 0.6], [MX - 3.6, 3.6, MZ + 11.0], push=0.04), vfx=SET(), crowds=CROWD(9, n=3), still=True)
sfx(cu, "pac", 4, -8); sfx(cu, "pac", 17, -8); sfx(cu, "pac", 24, -8)
cu = c(4, 9)
S("booth", cu, "day", [MON(MX, MZ, "happyArcs", yaw=-35, clips=[("hipSway", 0)], life=0.6)],
  cam([5.0, 5.4, -13.0], [-2.6, 4.8, 6.4], push=0.05), vfx=SET({"type": "thought", "pos": [FBX + 0.2, 11.6, FBZ], "icon": "note", "size": 2.4}), crowds=CROWD(10, n=4, back=-20))
sfx(cu, "nucenie", 0, -12)
# ================================================================ 5. moje zadanie
cu = c(5)
S("ola", cu, "day", [OLA(-2.4, -4.0, "smug", yaw=10, faces=[(c(5, 4), "dotSmile")], look=[0.02, 0.0])], olaC(-2.4, -4.0, side=-1.4), vfx=SET(), crowds=CROWD(11, n=5))
cu = c(5, 6)
S("delivery", cu, "day", [OLA(-2.6, -4.0, "dotSmile", yaw=25, faces=[(c(5, 9), "smug")]), STAS(0.0, -3.8, "bigHappy", yaw=-20, prop="gift", clips=[("giftHold", -1000)], look=[0.04, -0.03])],
  cam([-1.3, 2.9, -4.4], [-0.6, 3.6, 5.4], push=0.08), vfx=SET(), crowds=CROWD(12, n=5))
# ================================================================ 6. Staś sprawdza wszystko
cu = c(6)
S("stas", cu, "day", [STAS(-1.0, -4.0, "bigHappy", yaw=-10, prop="gift", clips=[("giftHold", -1000)], faces=[(c(6, 3), "laugh")])], stasC(-1.0, -4.0, whip=2), vfx=SET(), crowds=CROWD(13, n=4))
cu = c(6, 5)
S("noTouch", cu, "day", [STAS(-4.4, -4.4, "happyArcs", yaw=-50, prop="gift", clips=[("pointUp", 2)], faces=[(c(6, 8), "bigHappy")]), OLA(-1.0, -3.0, "worried", yaw=-30, faces=[(c(6, 9), "nervous")])],
  cam([-3.4, 2.6, -4.4], [-1.2, 3.4, 3.4], push=0.06), vfx=SET(props(*NOTOUCH())), crowds=CROWD(14, n=4))
sfx(cu, "click", 8, -6)
# ================================================================ 7. prezent od babci, „Tylko nie potrząsaj”
cu = c(7)
S("giftBabci", cu, "day", [STAS(-0.4, -4.0, "dotSmile", yaw=-5, prop="gift", clips=[("giftHold", -1000)], faces=[(c(7, 4), "happyArcs")])], stasC(-0.4, -4.0, side=-1.2, dist=4.8, ty=2.3, h=2.6), vfx=SET(), crowds=CROWD(15, n=4))
cu = c(7, 6)
S("dontShake", cu, "day", [OLA(-2.0, -4.0, "angryFrown", yaw=20, talk=True, clips=[("pointUp", L(c(7, 8), cu))], faces=[(c(7, 9), "angryTalk")])], olaC(-2.0, -4.0, side=1.6), vfx=SET(), crowds=CROWD(16, n=4))
# ================================================================ 8. grzeczne kiwnięcie
cu = c(8)
S("nod", cu, "day", [STAS(-0.6, -4.0, "dotSmile", yaw=-5, prop="gift", clips=[("giftHold", -1000), ("nod", 0)], faces=[(c(8, 3), "happyArcs")], emote=False)], stasC(-0.6, -4.0, side=0.8, dist=4.6), vfx=SET(), crowds=CROWD(17, n=4))
sfx(cu, "bim", 6, -12)
cu = c(8, 4)
S("knew", cu, "day", [OLA(-2.2, -4.0, "deadpan", yaw=25, faces=[(c(8, 7), "blank")], look=[0.04, 0.02])], olaC(-2.2, -4.0, side=-1.0, dist=6.0), vfx=SET(), crowds=CROWD(18, n=4))
# ================================================================ 9. pudełko do ucha
cu = c(9)
S("ear", cu, "day", [STAS(-0.6, -4.0, "mouthSmall", yaw=-15, prop="gift", clips=[("giftEar", 2)], faces=[(c(9, 4), "happyArcs")], look=[-0.03, -0.03])],
  stasC(-0.6, -4.0, side=1.4, dist=4.6, ty=2.6, h=2.6, push=0.08), vfx=SET(), crowds=CROWD(19, n=3))
sfx(cu, "riser", 0, -12, lead=0.4)
# ================================================================ 10. „Ola, tam coś grzechocze!”
cu = c(10)
for _f in (4, 7, 10, 13): sfx(cu, "click", _f, -7)
S("rattles", cu, "day", [STAS(-0.6, -4.0, "bigHappy", yaw=-10, talk=True, prop="gift", clips=[("giftShake", 0)], faces=[(c(10, 3), "laugh")])],
  stasC(-0.6, -4.0, side=-1.0, dist=5.4, ty=2.8, h=2.8, whip=-2), vfx=SET(BANG(-0.6, SY, -4.0, L(c(10, 3), cu), size=1.1)), crowds=CROWD(20, n=4))
cu = None
if cu: S("olaShock", cu, "day", [OLA(-2.4, -4.0, "hollowShock", yaw=30, look=[0.05, 0.0])], olaC(-2.4, -4.0, side=1.2, dist=6.0, shake=IMPACT(0)), vfx=SET(), crowds=CROWD(21, n=4, mood="panic"))
# ================================================================ 11. fioletowa łapa
cu = c(11)
S("paw", cu, "day", [STAS(-0.6, -4.0, "laugh", yaw=0, prop="gift", clips=[("giftShake", -1000)]), MON(3.8, -8.6, "scream", yaw=-30, clips=[("reachBoth", L(c(11, 2), cu))])],
  cam([1.6, 5.2, -7.0], [-3.2, 5.0, 8.0], push=0.06), vfx=SET(BANG(-0.6, SY, -4.0, 0, size=1.1)), crowds=CROWD(22, n=4, mood="panic"))
cu = c(11, 4); sfx(cu, "lup", 0, -2); sfx(cu, "bum", 1, -6)
S("gone", cu, "day", [OLA(-3.0, -3.0, "scream", yaw=30, look=[0.05, 0.0]), MON(3.8, -9.0, "bigHappy", yaw=-30)],
  cam([-1.2, 3.4, -4.4], [-2.6, 3.8, 4.4], push=0.08, shake=IMPACT(0)), vfx=SET(PUFF(-0.6, -4.0, y=1.4, size=2.4), props(*REDCAP(-0.6, -4.0), *GIFTB(0.6, -4.6))), crowds=CROWD(23, n=3, mood="panic"))
# ================================================================ 12. czerwona czapka
cu = c(12)
S("redCap", cu, "day", [], cam([-0.6, 0.6, -4.0], [0.8, 1.9, 0.4], push=0.06), vfx=SET(props(*REDCAP(-0.6, -4.0, spin=(0, 40, 300)), *GIFTB(0.6, -4.6), *HATROW(-4.0, -9.0))), crowds=CROWD(24, n=4, mood="sad", walk=0.2))
sfx(cu, "swisz", 0, -10)
# ================================================================ 13. co ja powiem mamie
cu = c(13)
S("over", cu, "day", [OLA(-2.8, -3.6, "worried", yaw=45, look=[0.04, 0.06])], cam([-1.6, 2.2, -4.0], [0.6, 4.6, 4.6], push=0.06), vfx=SET(props(*REDCAP(-0.6, -4.2), *GIFTB(0.6, -4.8))), crowds=CROWD(25, n=4, mood="sad", walk=0.2))
cu = c(13, 5)
S("mama", cu, "day", [OLA(-2.4, -4.0, "nervous", yaw=10, faces=[(c(13, 9), "worried")], look=[0.0, 0.03])], olaC(-2.4, -4.0, side=0.8, dist=5.8), vfx=SET(), crowds=CROWD(26, n=4, mood="sad", walk=0.2))
# ================================================================ 14. dokładka
cu = c(14)
S("stare", cu, "day", [MON(MX, MZ, "smug", yaw=-30, faces=[(c(14, 3), "happyArcs")], look=[-0.04, 0.02])], monC(side=-2.4, dist=16.0, ty=7.6, h=6.0), vfx=SET(), crowds=CROWD(27, n=4))
sfx(cu, "lup", 8, -10)
cu = c(14, 6)
S("seconds", cu, "day", [OLA(-2.2, -3.4, "nervous", yaw=-10, faces=[(c(14, 7), "scream")]), MON(3.6, -10.0, "bigHappy", yaw=-35)],
  cam([-0.4, 4.2, -5.0], [-3.6, 4.0, 4.6], push=0.06), vfx=SET(), crowds=CROWD(28, n=3))
# ================================================================ 15. zza budki wstał Papafritas
cu = c(15)
S("behindBooth", cu, "day", [MON(1.0, -12.0, "worried", yaw=60, look=[0.04, 0.0], life=0.4)], cam([FBX, 5.0, FBZ], [9.0, 6.0, 2.0], push=0.05), vfx=SET(), crowds=CROWD(29, n=4), still=True)
cu = c(15, 6); sfx(cu, "dudnienie", 0, -6)
S("rises", cu, "day", [PF(PFX, PFZ, "dotSmile", faces=[(c(15, 7), "bigHappy")]), OLA(-1.2, -3.6, "hollowShock", yaw=170)],
  cam([FBX - 0.6, 4.0, FBZ], [0.2, 2.6, 6.0], push=0.02, tto=[PFX, 14.0, PFZ]), vfx=SET(), crowds=CROWD(30, n=4, back=-14))
# ================================================================ 16. wielki ziemniak, którego nikt nie zauważa
cu = c(16)
S("potato", cu, "day", [PF(PFX, PFZ, "bigHappy", faces=[(c(16, 3), "dotSmile")])], cam([PFX, 14.6, PFZ], [PFX - 1.0, 13.2, -8.0], push=0.04), vfx=SET(), crowds=CROWD(31, n=4, back=-14))
cu = c(16, 6)
S("fries", cu, "day", [PF(PFX, PFZ, "happyArcs", life=0.5)],
  cam([FBX - 1.0, 4.4, FBZ], [-1.6, 2.6, 4.8], push=0.05), vfx=SET(),
  crowds=[crowd([-4.4, -10.5, 4.0, -6.0], 7, "water", 155, 32, mood="happy", walk=0), crowd([-7.0, -12, -5.0, -4], 2, "fire", 120, 33, mood="happy", walk=0)])
# ================================================================ 17. puścił oko i tańczy (muzyczka „frytki”)
BEAT = 1800 / 135
cu = c(17)
S("wink", cu, "day", [PF(PFX, PFZ, "happyArcs", faces=[(c(17, 2), "bigHappy")])], cam([PFX, 14.0, PFZ], [PFX + 1.0, 12.6, -8.0], push=0.04, whip=3), vfx=SET(), crowds=CROWD(34, n=3, back=-14))
cu = c(17, 3)
S("dance", cu, "day", [PF(PFX, PFZ, "bigHappy", clips=[("frytki", 0)], emote=False), OLA(-2.6, -3.0, "hollowShock", yaw=120, faces=[(c(17, 5), "bigHappy")])],
  cam([PFX - 1.0, 9.0, PFZ], [-0.6, 3.0, 6.0], push=0.03), vfx=SET(), crowds=CROWD(35, n=4, back=-14, mood="happy"))
cu = c(17, 6)
S("shoes", cu, "day", [PF(PFX, PFZ, "bigHappy", clips=[("frytki", 0)], emote=False)], cam([PFX, 2.0, PFZ], [PFX - 5.0, 2.6, PFZ + 10.0], push=0.04), vfx=SET(), crowds=CROWD(36, n=3, back=-14, mood="happy"), still=True)
sfx(cu, "pac", 0, -4); sfx(cu, "pac", 13, -4); sfx(cu, "pac", 27, -4)
# ================================================================ 18. stopa potwora
cu = c(18)
S("monTap", cu, "day", [MON(MX, MZ, "grittedAngry", yaw=-20, clips=[("footTap", 0)], emote=False)], cam([MX + 0.3, 2.4, MZ + 0.6], [MX + 1.0, 3.6, MZ + 11.0], push=0.04), vfx=SET(), crowds=CROWD(37, n=3), still=True)
cu = c(18, 4)
S("monSurprise", cu, "day", [MON(MX, MZ, "hollowShock", yaw=-15, clips=[("footTap", 0)], faces=[(c(18, 6), "nervous")], look=[0.0, 0.05])], monC(side=-1.0, dist=9.4), vfx=SET(), crowds=CROWD(38, n=3))
# ================================================================ 19. biodra mają inne zdanie
cu = c(19)
S("stern", cu, "day", [MON(MX, MZ, "grittedAngry", yaw=-15, clips=[("hipSway", 0)], faces=[(c(19, 3), "angryFrown")], emote=False)], monW(side=-2.0, dist=15.0, ty=5.6), vfx=SET(), crowds=CROWD(39, n=4, mood="happy"))
cu = c(19, 5)
S("hips", cu, "day", [MON(1.2, -9.0, "laugh", yaw=0, clips=[("frytki", 0)], emote=False), PF(PFX + 2.0, PFZ, "bigHappy", clips=[("frytki", 0)], emote=False)],
  cam([2.2, 7.0, -14.0], [-0.6, 4.2, 9.0], push=0.04), vfx=SET(), crowds=CROWD(40, n=4, mood="happy"))
# ================================================================ 20. podskoki, ludzie wylatują (złote słońce)
def LAND(ch, x0, z0, x1, z1, f, face="hollowShock", **k):
    return A(ch, x1, z1, k.pop("yaw", 0), face, path=[{"f": 0, "pos": [x0, z0]}, {"f": f, "pos": [x0, z0]}, {"f": f + 5, "pos": [x1, z1]}], **k)
cu = c(20)
S("jump1", cu, "gold", [MON(1.0, -9.0, "laugh", yaw=0, clips=[("frytkiSkok", 0)], emote=False), LAND("pan", 2.8, -6.0, 3.6, -4.4, 0, "hollowShock", faces=[(c(20, 4), "laugh")])],
  cam([1.4, 5.4, -7.0], [0.8, 4.6, 11.0], push=0.04), vfx=SET(PUFF(3.0, -6.0, y=3.0, size=2.2)), crowds=CROWD(41, n=4, mood="happy"), still=True)
sfx(cu, "bum", 2, -4)
cu = c(20, 4)
S("jump2", cu, "gold", [MON(1.0, -9.0, "bigHappy", yaw=0, clips=[("frytkiSkok", 0)], emote=False), A("pan", 3.6, -4.4, -10, "laugh", clips=[("frytkiSkok", 0)], emote=False),
                        LAND("babcia", -0.8, -6.0, -1.7, -4.4, 0, "hollowShock", faces=[(c(20, 8), "bigHappy")])],
  cam([1.0, 5.4, -7.0], [0.6, 4.6, 12.0], push=0.04), vfx=SET(PUFF(-1.0, -6.0, y=3.0, size=2.2)), crowds=CROWD(42, n=4, mood="happy"), still=True)
sfx(cu, "bum", 2, -4)
cu = c(20, 9)
S("bum", cu, "gold", [MON(1.0, -9.0, "laugh", yaw=0, clips=[("frytkiSkok", 0)], emote=False), A("pan", 3.6, -4.4, -10, "laugh", clips=[("frytkiSkok", 0)], emote=False),
                       A("babcia", -1.7, -4.4, 10, "bigHappy", clips=[("frytkiSkok", 3)], emote=False), PF(PFX + 2.0, PFZ, "bigHappy", clips=[("frytki", 0)], emote=False)],
  cam([1.8, 8.6, -12.0], [0.4, 4.2, 14.0], push=0.04, shake=IMPACT(0)), vfx=SET(PUFF(1.0, -6.4, y=2.0, size=2.4)), crowds=[crowd([-6.8, -32, 6.8, -16], 10, "water", 0, 43, mood="happy", walk=0, cheer=1.0)], still=True)
sfx(cu, "bum", 0, -2); sfx(cu, "okrzyk_hej", 4, -8)
# ================================================================ 21. Staś wyleciał ostatni
cu = c(21)
S("stasOut", cu, "gold", [MON(2.4, -9.4, "bigHappy", yaw=-10, clips=[("frytkiSkok", 0)], emote=False), LAND("stasBez", 0.6, -8.4, -1.2, -5.0, 2, "hollowShock", faces=[(c(21, 2), "laugh")])],
  cam([0.7, 4.6, -7.0], [-0.8, 4.0, 9.0], push=0.05), vfx=SET(PUFF(1.0, -7.6, y=2.6, size=2.6), props(*REDCAP(-0.6, -4.2), *GIFTB(0.6, -4.8))), crowds=CROWD(44, n=4, mood="happy"), still=True)
sfx(cu, "bum", 2, -3)
cu = c(21, 3)
S("capOn", cu, "gold", [STAS(-0.6, -4.0, "laugh", yaw=-5, clips=[("armsUp", 2)], faces=[(c(21, 7), "bigHappy")]), OLA(-3.4, -3.8, "bigHappy", yaw=30)],
  cam([-1.8, 2.8, -4.0], [-1.0, 3.2, 4.0], push=0.06), vfx=SET(props(*GIFTB(0.8, -4.8))), crowds=CROWD(45, n=4, mood="happy"))
sfx(cu, "pop_b", 2, -4)
# ================================================================ 22. prezent dla potwora
cu = c(22)
S("never", cu, "gold", [MON(2.6, -9.4, "worried", yaw=-25, faces=[(c(22, 4), "nervous")], look=[-0.03, 0.05])], monC(2.6, -9.4, side=-1.6, dist=16.0), vfx=SET(), crowds=CROWD(46, n=3, mood="happy"))
cu = c(22, 6)
S("gives", cu, "gold", [STAS(-1.6, -5.0, "dotSmile", yaw=60, prop="gift", clips=[("showHand", 0)]), MON(2.6, -8.6, "nervous", yaw=-60, faces=[(c(22, 8), "bigHappy")])],
  cam([0.9, 4.8, -7.0], [-0.6, 4.4, 10.5], push=0.05), vfx=SET(), crowds=CROWD(47, n=3, mood="happy"), still=True)
sfx(cu, "bell_pop", 6, -8)
cu = c(22, 11)
S("dontShake2", cu, "gold", [STAS(-1.6, -5.0, "angryFrown", yaw=40, talk=True, clips=[("pointUp", 2)], faces=[(c(22, 12), "angryTalk")])], stasC(-1.6, -5.0, side=1.4, dist=5.0), vfx=SET(), crowds=CROWD(48, n=3, mood="happy"))
# ================================================================ 23. potwór kiwa głową
cu = c(23)
S("monNod", cu, "gold", [MON(2.6, -9.4, "dotSmile", yaw=-15, prop="gift", clips=[("giftHold", -1000), ("nod", 0)], faces=[(c(23, 3), "happyArcs")], emote=False)], monC(2.6, -9.4, side=-1.0, dist=16.0), vfx=SET(), crowds=CROWD(49, n=3, mood="happy"))
cu = c(23, 3)
S("olaSus", cu, "gold", [OLA(-2.2, -4.0, "deadpan", yaw=30, faces=[(c(23, 6), "blank")], look=[0.05, 0.02])], olaC(-2.2, -4.0, side=-1.0, dist=6.0), vfx=SET(), crowds=CROWD(50, n=3, mood="happy"))
# ================================================================ 24. każdego
cu = c(24)
S("sneaky", cu, "gold", [MON(2.6, -9.4, "smug", yaw=-15, prop="gift", clips=[("giftEar", 2)], look=[-0.04, 0.0], emote=False)], monC(1.9, -9.4, side=1.2, dist=18.0), vfx=SET(), crowds=CROWD(51, n=3, mood="happy"), still=True)
cu = c(24, 4)
GONE = 62   # zasada działa: potwór znika w obłoku, zostają rogi i prezent, a za nim macha Papafritas
END = [cone([1.5, 0.9, -10.6], 0.55, 1.8, "#f6b93a", rotZ=8), cone([3.6, 0.9, -10.6], 0.55, 1.8, "#f6b93a", rotZ=-8), *GIFTB(2.5, -9.6)]
for it in END: it.update(to=it["pos"], pos=[it["pos"][0], it["pos"][1] - 40, it["pos"][2]], f0=GONE, f1=GONE + 1)
S("everyone", cu, "gold", [MON(2.6, -9.4, "bigHappy", yaw=-15, prop="gift", clips=[("giftShake", 0)], faces=[(c(24, 4), "hollowShock")],
                            path=[{"f": 0, "pos": [2.6, -9.4]}, {"f": GONE, "pos": [2.6, -9.4]}, {"f": GONE + 1, "pos": [2.6, 60.0]}]),
                           PF(8.6, PFZ, "dotSmile", yaw=0, clips=[("wave", -1000 - (GONE + 12))], faces=[(c(24, 4), "bigHappy")], emote=False)],
  monC(2.0, -9.4, side=0.4, dist=21.0, ty=7.2, h=7.6, push=0.03), vfx=SET({**BANG(2.6, 11.3, -9.0, 4, size=2.8), "off": GONE}, *END, {**PUFF(2.6, -6.5, y=3.0, size=6.0), "count": 16, "at": GONE - 5, "period": 26, "opacity": 0.95}), crowds=CROWD(52, n=3, mood="happy", back=-24), still=True)
sfx(cu, "lup", GONE - 3, -1); sfx(cu, "bum", GONE - 2, -5); sfx(cu, "plum", GONE + 20, -5)

# ================================================================ żywe twarze: druga mina w dłuższych ujęciach
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})

story = {"audio": "audio/potrzasanie.wav", "width": 720, "height": 1280, "names": ["Ola", "Staś", "Stasia", "Stasiu", "Wigilię", "Papafritas", "Ola,"], "sfx": ["CHAPS", "BUM"],
         "soundWords": [{"afterWord": len(W) - 1, "text": "CHAPS", "delay": 1.2}], "endHoldFrames": 105, "shots": shots,
         "music": [{"cue": 0, "mood": "zwawa"}, {"cue": c(9), "mood": "napiecie"}, {"cue": c(17), "mood": "frytki"}, {"cue": c(21), "mood": "ciepla"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć -> story.json; średnio {W[-1]['end'] / len(shots):.2f} s")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 40
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
