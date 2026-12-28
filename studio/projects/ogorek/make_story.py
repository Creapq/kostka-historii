"""story.json dla „Zjarany w sklepie? Ogórek zacznie się drzeć” (zgłoszenie #62).
usage: python3 projects/ogorek/make_story.py (z folderu studio), potem npx tsx scripts/build-video.ts projects/ogorek, python3 projects/ogorek/dzwiek.py
Miejsce: set `shop` (sklep). Własne proste bryły: lada z kasą i kartką „ZJARANYCH NIE OBSŁUGUJEMY”, zamrażarka skrzyniowa,
skrzynka, na której stoi ogórek, różowy szyld NOCNY, butelka wody na ladzie (puenta).
Zasada w obrazie: ogórek (stwór `cucumber`) drze się na Darka zieloną falą; słyszą go tylko zjarani."""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
_S, _i = [], 0
for _l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().strip().split("\n"): _S.append(_i); _i += len(_l.split())
assert _i == len(W), (_i, len(W))
c = lambda n, k=0: _S[n - 1] + k
shots = []

DX, DZ = 0.6, 1.0            # Darek w alejce
OX, OZ, OL = -2.9, -1.6, 1.32  # ogórek na skrzynce (lift)
LX, LZ = 5.0, -3.6           # lada (środek)
HX, HZ = 5.0, -5.7           # Halina za ladą
FX, FZ = -4.6, -6.4          # zamrażarka
PX, PZ = -4.6, -8.3          # pizza za zamrażarką
CD = (3.4, -0.9)             # Darek przy ladzie
SETP = {}

PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "worried": "nervous", "nervous": "worried", "blank": "deadpan", "smug": "happyArcs",
        "angryTalk": "angryFrown", "angryFrown": "angryTalk", "hollowShock": "blank", "scream": "hollowShock", "softSmile": "dotSmile", "sad": "worried"}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": q[0], "word": q[2]} if len(q) == 3 else {"clip": q[0], "at": q[1]}) for q in clips]
    a.update(kw); return a
Dk = lambda x=DX, z=DZ, face="neutralTalk", **k: A("darek", x, z, k.pop("yaw", 0), face, **k)
Og = lambda x=OX, z=OZ, face="scream", **k: A("ogorek", x, z, k.pop("yaw", 30), face, lift=k.pop("lift", OL), **k)
Ha = lambda face="angryTalk", ch="halina", **k: A(ch, HX, HZ, k.pop("yaw", 0), face, **k)
Pz = lambda face="scream", **k: A("pizza", PX, PZ, k.pop("yaw", 10), face, **k)
def cam(target, frm, push=0.12, whip=None, shake=None, fov=47, rise=0, to=None, drift=0.4):
    t = list(target); p0 = list(frm); near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += drift * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": t, "ease": "linear"}]
    cm = {"fov": fov, "keys": keys}
    if shake: cm["shake"] = shake
    return cm
def dC(x=DX, z=DZ, side=1.0, dist=7.6, ty=4.3, h=4.8, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def hC(side=-0.8, dist=7.0, ty=3.6, h=4.1, **kw): return cam([HX, ty, HZ], [HX + side, h, HZ + dist], **kw)
def oC(x=OX, z=OZ, lift=OL, side=0.9, dist=5.8, ty=3.0, h=3.4, **kw): return cam([x, ty + lift, z], [x + side, h + lift, z + dist], **kw)
def pC(side=0.6, dist=5.6, ty=2.6, h=3.2, **kw): return cam([PX, ty, PZ], [PX + side, h, PZ + dist], **kw)
SH = lambda f=0, a=0.8, n=12: [{"f0": f, "f1": f + n, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]

def V(type, **k): return {"type": type, **k}
def box(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def cyl(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def sph(pos, r, color, **kw): return dict(shape="sphere", pos=list(pos), size=[r], color=color, **kw)
def plate(pos, size, text, bg, ink, **kw): return dict(shape="plate", pos=list(pos), size=list(size), color=bg, text=text, bg=bg, ink=ink, **kw)
def props(*items): return V("props", items=[dict(i) for i in items])
def wave(p, f, size=6, pal="green", k=0.08, life=20, dome=True):
    out = [V("shockwave", pos=list(p), size=size, on=f, life=life, pal=pal, tilt=[0, 0, 0], **({} if dome else {"dome": False})),
           V("flare", pos=list(p), size=size * 0.35, color={"green": "#9aff7a", "red": "#ff7a5a", "violet": "#d0a8ff", "gold": "#ffd070", "pink": "#ff9ad8"}[pal], lit=[{"f": f, "v": 0}, {"f": f + 2, "v": 0.45}, {"f": f + 12, "v": 0, "ease": "easeOutCubic"}])]
    if k: out.append(V("flash", on=f + 1, life=5, k=k, color={"green": "#d8ffd0", "red": "#ffd0c8", "violet": "#ecd8ff", "gold": "#fff0c8", "pink": "#ffd8f0"}[pal]))
    return out
def cans(x, y, z, f0, n=3):
    return props(*[cyl([x + i * 0.5, y, z], 0.22, 0.5, ["#ff4d5e", "#ffc928", "#3f9bff"][i % 3], to=[x + i * 0.7 + 0.4, 0.25, z + 1.2 + i * 0.3], f0=f0 + i * 2, f1=f0 + 12 + i * 2, rotZ=0, rotZ1=160) for i in range(n)])

BOTTLE = lambda: [cyl([3.3, 3.45, -3.2], 0.32, 1.25, "#cfefff"), cyl([3.3, 3.42, -3.2], 0.33, 0.42, "#2a8af0"), cyl([3.3, 4.18, -3.2], 0.16, 0.2, "#1a6ad8")]
def STAGE(sign=True, bottle=False, red=False):
    it = [box([LX, 1.4, LZ], [5.4, 2.8, 1.8], "#ffffff"), box([LX, 2.86, LZ], [5.6, 0.12, 2.0], "#8a3ad0"),
          box([LX + 1.6, 3.42, LZ - 0.2], [1.4, 1.0, 1.0], "#3a3f4a"), box([LX + 1.6, 4.1, LZ - 0.35], [1.1, 0.5, 0.12], "#7ad8ff", glow=0.4),
          box([OX, 0.65, OZ], [1.8, 1.3, 1.6], "#c98a4e"), box([OX, 1.32, OZ], [1.9, 0.06, 1.7], "#ffc83a"),
          box([FX, 1.1, FZ], [4.2, 2.2, 2.2], "#f4f8ff"), box([FX, 2.24, FZ], [4.0, 0.08, 2.0], "#a8e4ff", glow=0.35),
          box([FX, 1.1, FZ + 1.12], [3.6, 0.5, 0.04], "#3f9bff"),
          plate([LX, 7.4, -9.0], [5.0, 1.6, 0.2], "NOCNY 24h", "#ff4ac0", "#ffffff")]
    if sign: it.append(plate([LX - 0.9, 1.65, LZ + 0.93], [2.9, 1.45, 0.05], "ZJARANYCH|NIE OBSŁUGUJEMY", "#ffffff", "#e2262e", textSize=58))
    if bottle: it += BOTTLE()
    out = [props(*it)]
    out.append(V("flare", pos=[LX, 7.4, -8.6], size=3.2, color="#ff3a3a" if red else "#ff6ad0", lit=[{"f": 0, "v": 0.3}]))
    return out

def S(id, cue, actors, camera, vfx=(), sfx=(), still=False, sign=True, bottle=False, red=False, vivid=1.0, **over):
    if still: camera["punch"] = [{"f": 0, "z": 1}]
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, "set": "shop", "setParams": json.loads(json.dumps(SETP)), "look": "INTERIOR_BRIGHT",
         "vivid": vivid, "shadow": {"focus": [0, 0, -4], "extent": 26}, "actors": actors, "camera": camera}
    s["vfx"] = STAGE(sign, bottle, red) + list(vfx)
    ex = [({"type": q[0], "at": q[1], "gain": q[2]}) for q in sfx]
    if any(k.get("f") == -1 for k in camera.get("keys", [])): ex.append({"type": ["whoosh_short", "whoosh_air"][len(shots) % 2], "at": 0, "gain": -5})
    if ex: s["sfx"] = ex
    s["motionBlur"] = "off"; s.update(over); shots.append(s)
L = lambda w, cue: fr(w) - fr(cue)
OM = [OX + 0.3, 4.2 + OL - 0.6, OZ + 0.5]   # usta ogórka (skąd bije fala)

# 1. ogórek już drze się Darkowi w twarz
cu = c(1)
S("drze", cu, [Dk(DX - 0.5, DZ, "scream", yaw=-25, faces=[(c(1, 5), "hollowShock")], emote=False, look=[-0.06, 0]), Og(face="scream", yaw=50, talk=[[0, 200]], emote=False)],
  cam([-1.1, 4.3, -0.4], [-1.0, 4.6, 7.4], push=0.06, fov=56, shake=SH(3, 0.9, 16)),
  wave(OM, 3, 5) + wave(OM, 30, 6, k=0) + [cans(-9, 4.2, -1, 4), cans(-9, 2.6, 1.5, 12)], [("bum", 0, 0), ("ryk_gora", 2, -2), ("gruz", 6, -6)], still=True)
cu = c(1, 8)
S("ogorek", cu, [Og(face="scream", yaw=20, talk=[[0, 200]], faces=[(c(1, 12), "angryTalk")])],
  oC(side=-0.6, shake=SH(2, 0.7, 12)), wave(OM, 2, 4, k=0.06), [("ryk_gora", 0, -4)])
# 2. Ciszej tam!
cu = c(2); ci = L(c(2, 2), cu)
S("ciszej", cu, [Ha("angryTalk", clips=[("fingerUp", ci - 4)], talk=[[ci, ci + 24]], look=[-0.06, 0])], hC(side=-1.0, shake=SH(ci, 0.4, 8)), [], [("stuk", ci, -2)])
cu = c(2, 4)
S("ja", cu, [Dk(face="hollowShock", yaw=-10, clips=[("shrugOut", 4)], faces=[(c(2, 7), "worried")], look=[0.05, 0])], dC(side=1.2), [], [("pop_soft", 4, -6)])
# 3. trzeźwy by nie słyszał -> mina jak do dowodu
cu = c(3)
S("macha", cu, [Dk(face="blank", yaw=-20, blink=False, look=[0.06, 0]), Og(face="dotSmile", yaw=60, clips=[("wave", 0)])],
  cam([-1.0, 3.9, -0.3], [-1.6, 4.4, 9.0], push=0.08, fov=48), [], [("whoosh_quick", 6, -8)], still=True)
cu = c(3, 5); dw = L(c(3, 10), cu)
S("dowod", cu, [Dk(face="blank", yaw=0, blink=False, life=0.15, faces=[(c(3, 10), "deadpan")])], dC(side=0.0, dist=7.0, push=0.05),
  [V("flare", pos=[DX - 1.2, 4.6, DZ + 0.6], size=1.1, color="#9aff7a", lit=[{"f": 0, "v": 0.2}, {"f": 20, "v": 0.45}, {"f": 30, "v": 0.2}, {"f": 40, "v": 0.5}])],
  [("clock_tick", 0, -6), ("camera_shutter", dw, -4)])
# 4. BUM, ryczy w ucho, czytam skład makaronu
cu = c(4)
S("bum", cu, [Dk(face="blank", yaw=-25, blink=False, life=0.2), Og(face="scream", yaw=55, talk=[[0, 200]], lift=OL + 0.25)],
  cam([-1.1, 4.1, -0.3], [-0.2, 4.5, 8.6], push=0.06, fov=52, shake=SH(1, 1.2, 18)),
  wave(OM, 1, 8, k=0.1) + [cans(-9, 4.2, -2, 6, 4)], [("bum", 0, 0), ("ryk_gora", 2, -2), ("gruz", 8, -6)], still=True)
cu = c(4, 6)
S("makaron", cu, [Dk(-5.6, -1.0, "blank", yaw=30, clips=[("nod", 10)], blink=False, faces=[(c(4, 9), "deadpan")], look=[-0.06, 0.02])],
  cam([-5.6, 4.3, -1.0], [-3.2, 4.7, 6.2], push=0.06, fov=46), wave([-4.2, 4.0, -0.5], 6, 4, k=0), [("ryk_gora", 4, -8), ("gruz", 10, -8)])
# 5. kartka: ZJARANYCH NIE OBSŁUGUJEMY
cu = c(5)
S("kartka", cu, [Ha("smug", clips=[("pointDown", 8)])], cam([LX - 0.9, 2.2, LZ + 0.9], [LX + 1.2, 4.6, LZ + 9.0], to=[LX - 0.5, 2.6, LZ + 5.0], fov=46),
  [], [("whoosh_air", 0, -4), ("stuk", 14, -2)], still=True)
cu = c(5, 5)
S("zjaranych", cu, [Ha("cool", look=[0.0, 0.04])], cam([LX - 0.9, 2.0, LZ + 0.93], [LX - 0.6, 2.6, LZ + 6.6], push=0.05, fov=46),
  [V("flare", pos=[LX - 0.9, 3.0, LZ + 1.4], size=1.6, color="#ff3a3a", lit=[{"f": 0, "v": 0.15}, {"f": 6, "v": 0.4}])], [("dudnienie", 0, -4), ("stuk", 4, -4)], still=True, red=True)
# 6. inne sklepy zamknięte, język jak wycieraczka
cu = c(6)
S("zamkniete", cu, [Dk(face="sad", yaw=10, look=[0.03, 0.03])], dC(side=-1.2, dist=8.4),
  [V("flare", pos=[-6 + i * 4, 9.5, -15], size=1.8, color=["#ff6ad0", "#ffd24a", "#7ad8ff", "#9aff7a"][i], lit=[{"f": 0, "v": 0.5}, {"f": 6 + i * 8, "v": 0.5}, {"f": 8 + i * 8, "v": 0}]) for i in range(4)],
  [("click", 6, -6), ("click", 14, -6), ("click", 22, -6), ("click", 30, -6)], red=True)
cu = c(6, 3)
S("wycieraczka", cu, [Dk(face="disgust", yaw=0, faces=[(c(6, 9), "worried")], clips=[("scratchHead", 6)])], dC(side=0.8, dist=7.2, push=0.06), [], [("zgrzyt", 10, -6)], red=True)
# 7. ja tylko po wodę
cu = c(7); wd = L(c(7, 7), cu)
S("powode", cu, [Dk(*CD, "softSmile", yaw=-10, clips=[("nod", 6)], faces=[(c(7, 5), "bigHappy")], look=[0.05, -0.02]),
                 Og(-0.6, -5.6, "bigHappy", yaw=20, lift=0, clips=[("armsUp", 2)], faces=[(c(7, 7), "hollowShock")]), Ha("blank", look=[-0.05, 0.0])],
  cam([2.4, 3.8, -3.4], [-0.6, 4.8, 9.0], push=0.06, fov=54), [], [("kroki", 0, -8), ("pop_b", wd, -4)], still=True, red=True)
# 8. patrzy zza okularów, pocę się
cu = c(8)
S("okulary", cu, [Ha("blank", look=[-0.04, 0.0], life=0.1, blink=False)], hC(side=0.0, dist=6.4, push=0.08),
  [V("flare", pos=[HX - 0.25, 3.95, HZ + 0.8], size=0.7, color="#ff5a5a", lit=[{"f": 0, "v": 0}, {"f": 20, "v": 0.5}, {"f": 50, "v": 0.2}])], [("puls", 0, -4)], red=True)
cu = c(8, 6)
S("poce", cu, [Dk(*CD, "nervous", yaw=-15, look=[0.05, -0.02])], dC(*CD, side=-0.8, dist=7.0, push=0.06),
  [props(sph([CD[0] + 0.25, 5.25, CD[1] + 0.62], 0.12, "#7ad8ff", to=[CD[0] + 0.25, 4.5, CD[1] + 0.66], f0=4, f1=30))], [("plum", 26, -2), ("puls", 0, -6)], red=True)
# 9. biorę wodę, pizza ryczy
cu = c(9)
S("woda", cu, [Dk(FX + 3.2, FZ + 2.6, "smug", yaw=-20, prop="bottle")],
  cam([FX + 2.6, 3.6, FZ + 2.2], [FX + 5.6, 4.4, FZ + 10.8], push=0.06, fov=48), [], [("pop_c", 4, -4)])
cu = c(9, 2); rk = L(c(9, 6), cu)
S("pizzaRyk", cu, [Pz("scream", talk=[[rk, 200]])],
  cam([PX, 2.7, PZ + 0.5], [PX + 1.6, 3.4, PZ + 8.2], push=0.08, fov=48, shake=SH(rk, 1.0, 14)),
  wave([PX, 2.9, PZ + 0.6], rk, 6, pal="red", k=0.08) + [V("debris", pos=[PX, 2.3, PZ + 1.3], n=60, power=0.25, size=0.12, colors=["#ffffff", "#bfe8ff"], on=rk, spread=1, g=0.01)],
  [("trzask", rk, -2), ("ryk_gora", rk + 2, -4)], still=True)
cu = c(9, 7)
S("umre", cu, [Pz("scream", talk=[[0, 200]], clips=[("flail", 0)], faces=[(c(9, 10), "sad")])], pC(shake=SH(2, 0.5, 10)), [V("flare", pos=[PX, 2.9, PZ + 0.8], size=2.0, color="#bfe8ff", lit=[{"f": 0, "v": 0.3}])], [("wiatr", 0, -10)])
# 10. gastrofaza, w trzy gryzy
cu = c(10)
S("gastro", cu, [Dk(FX + 3.4, FZ + 2.8, "dotSmile", yaw=-25, life=0.15, faces=[(c(10, 4), "happyArcs")])], dC(FX + 3.4, FZ + 2.8, side=1.4, dist=7.4, push=0.07),
  [V("aura", pos=[FX + 3.4, 0, FZ + 2.8], r=1.6, h=5.8, pal="gold", on=6, gain=0.18, front=0.08)], [("blask", 6, -6), ("brzuch", 30, -2)])
cu = c(10, 5)
S("gryzy", cu, [Pz("worried", faces=[(c(10, 9), "scream")], yaw=10, clips=[("flail", 20)])],
  pC(side=-0.8, dist=5.8, push=0.06), [], [("pac", 20, -4), ("pop_b", 30, -6)], still=True)
# 11. trzeźwy nie gada z pizzą, tylko woda (znak lajka)
cu = c(11); lk = 10
S("tylkoWoda", cu, [Dk(FX + 3.6, FZ + 3.2, "brave", yaw=-10, prop="bottle", path=[[FX + 3.6, FZ + 3.2], [FX + 4.6, FZ + 4.6]])],
  dC(FX + 4.1, FZ + 3.9, side=-1.0, dist=7.8, push=0.04),
  [V("counter", pos=[FX + 6.4, 6.4, FZ + 4.2], size=0.6, keys=[{"f": lk, "t": "lajk"}, {"f": lk + 52, "t": ""}], color="#ffffff", solid=True),
   V("counter", pos=[FX + 6.4, 5.85, FZ + 4.2], size=0.3, keys=[{"f": lk, "t": "ZOSTAW LAJKA"}, {"f": lk + 52, "t": ""}], color="#ffffff", solid=True)],
  [("dzyn", lk, -12), ("lup", 20, -8)])
# 12. ogórek się obraża i skacze za mną do kasy
cu = c(12); n12 = fr(c(13)) - fr(cu)
hops = [{"f": f, "v": v} for i, f in enumerate(range(0, n12, 10)) for v in ([0.0] if i % 2 == 0 else [1.6])]
S("skacze", cu, [Dk(-1.2, 1.4, "brave", yaw=60, prop="bottle", path=[[-1.2, 1.4], [CD[0], CD[1]]], clips=[("walk", 0)]),
                 A("ogorek", -5.2, 2.0, 70, "angryFrown", path=[[-5.2, 2.0], [-0.4, 1.8]], rise=hops, faces=[(c(12, 4), "angryTalk")])],
  cam([0.0, 3.0, 0.4], [-0.6, 5.6, 12.8], push=0.04, fov=50),
  [V("shockwave", pos=[-5.2 + 4.8 * f / max(1, n12), 0.1, 1.9], size=2.6, on=f, life=14, pal="green", dome=False, tilt=[0, 0, 0]) for f in range(10, n12, 20)],
  [("bum", 10, -6), ("bum", 30, -6), ("bum", 50, -6)], still=True)
# 13. kasjerka pyta, czy coś słyszę
cu = c(13); sl = L(c(13, 5), cu)
S("slyszysz", cu, [Ha("worried", look=[0.04, 0.03], faces=[(c(13, 2), "angryTalk")], talk=[[0, 200]])], hC(side=0.9, dist=6.8, push=0.07),
  [V("flare", pos=[HX - 3.5, 1.8, HZ + 3.2], size=1.2, color="#9aff7a", lit=[{"f": 0, "v": 0.3}])], [("stuk", 0, -4), ("bzyk", sl, -6)], bottle=True)
# 14. nic, trzy razy i za głośno
cu = c(14)
S("nic", cu, [Dk(*CD, "nervous", yaw=-20, clips=[("shrugOut", 2)], faces=[(c(14, 2), "bigHappy")])], dC(*CD, side=-1.0, dist=7.4, push=0.06), [], [("pop_soft", 4, -4), ("pop_c", 12, -4)], bottle=True)
cu = c(14, 3); g3 = L(c(14, 6), cu)
S("glosno", cu, [Dk(*CD, "nervous", yaw=-40, faces=[(c(14, 6), "bigHappy")], look=[0.05, 0]), Og(0.6, -0.8, "scream", yaw=60, lift=0, talk=[[0, 200]])],
  cam([2.0, 3.8, -1.2], [1.2, 4.4, 8.4], push=0.05, fov=52, shake=SH(g3, 0.7, 12)), wave([1.0, 3.2, -0.5], 2, 5, k=0.06), [("ryk_gora", 0, -4), ("whoosh_quick", 6, -8)], still=True, bottle=True)
# 15. ogórek: a ta co, w okularach w nocy?
cu = c(15)
S("pyta", cu, [Og(0.6, -0.8, "smug", yaw=10, lift=0)], oC(0.6, -0.8, 0, side=-0.8, dist=5.6, push=0.06), [], [("whoosh_quick", 2, -6)], bottle=True)
cu = c(15, 3)
S("wnocy", cu, [Og(0.6, -0.8, "smug", yaw=60, lift=0, clips=[("pointFwd", 4)], talk=[[0, 200]]), Ha("blank", look=[-0.05, 0.0])],
  cam([2.8, 3.4, -3.6], [-1.6, 4.0, 6.4], push=0.05, fov=50),
  [V("flare", pos=[HX - 0.25, 3.95, HZ + 0.9], size=1.0, color="#ffffff", lit=[{"f": 0, "v": 0}, {"f": 8, "v": 0.6}])], [("dzyn", 8, -4)], still=True, bottle=True)
# 16. Zamknij się, kurwa, ogórku!
cu = c(16)
S("ona", cu, [Ha("blank", life=0.1)], hC(side=0.4, dist=6.2, push=0.05), [], [("riser", 0, -6)], bottle=True)
cu = c(16, 2); zk = 2
S("zamknij", cu, [Ha("scream", clips=[("stomp", zk)], talk=[[0, 200]], faces=[(c(16, 5), "hollowShock")])],
  hC(side=-0.6, dist=7.4, shake=SH(zk + 2, 1.3, 20)),
  wave([HX, 3.6, HZ + 1.2], zk + 2, 12, pal="violet", k=0.12) + wave([HX, 3.0, HZ + 1.2], zk + 6, 9, pal="green", k=0) +
  [V("debris", pos=[HX, 4.0, HZ + 1.5], n=70, power=0.35, size=0.2, colors=["#ff4d5e", "#ffc928", "#3f9bff", "#3fcf7a"], on=zk + 2, spread=1, g=0.012)],
  [("grzmot", zk + 2, 0), ("bum", zk + 2, -2)], bottle=True)
# 17. okulary zjeżdżają, oczy czerwieńsze niż moje
cu = c(17)
S("zjezdzaja", cu, [Ha("hollowShock", ch="halinaOczy", look=[0.0, 0.0], blink=False)], hC(side=0.0, dist=5.8, ty=3.75, push=0.06),
  [V("flare", pos=[HX, 3.9, HZ + 0.9], size=1.0, color="#ff3a3a", lit=[{"f": 4, "v": 0}, {"f": 14, "v": 0.4}])], [("zgrzyt", 2, -4), ("gruz", 30, -8)], bottle=True)
cu = c(17, 5)
S("czerwiensze", cu, [Ha("hollowShock", ch="halinaOczy", yaw=-10, look=[0.04, 0.0], faces=[(c(17, 9), "nervous")])], hC(side=1.2, dist=6.6, push=0.06),
  [V("flare", pos=[HX + 0.6, 4.1, HZ + 0.9], size=0.8, color="#ff3a3a", lit=[{"f": 0, "v": 0.3}])], [("dzyn", 4, -4)], bottle=True)
# 18. dumny wynoszę pizzę i ogórka, a ten pyta, gdzie woda
cu = c(18); n18 = fr(c(18, 5)) - fr(cu)
S("dumny", cu, [Dk(2.6, -0.6, "bigHappy", yaw=-25, prop="pizzaHeld", path=[[2.6, -0.6], [0.4, 3.6]], clips=[("walk", 0)]),
                A("ogorek", -1.0, -1.4, -20, "bigHappy", path=[[-1.0, -1.4], [-2.6, 2.6]], rise=[{"f": f, "v": (0.0 if i % 2 == 0 else 1.2)} for i, f in enumerate(range(0, n18 + 10, 9))]),
                Ha("happyArcs", ch="halinaOczy")],
  cam([0.4, 3.8, 1.6], [0.0, 4.8, 13.6], to=[-0.2, 4.6, 11.4], fov=52),
  [V("aura", pos=[1.5, 0, 1.5], r=1.8, h=6.0, pal="gold", on=0, off=n18 - 2, gain=0.18, front=0.08)], [("okrzyk_hej", 0, -6), ("kroki", 0, -10)], still=True, sign=False, bottle=True)
cu = c(18, 5)
S("gdzieWoda", cu, [A("ogorek", -1.2, 1.2, 10, "blank", faces=[(c(18, 8), "worried")], look=[0.05, 0.03], talk=[[0, 200]])],
  oC(-1.2, 1.2, 0, side=0.8, dist=5.6, push=0.06), [], [("pop_b", 6, -6)], sign=False, bottle=True)
# 19. Ja pierdolę, przecież ja tylko po wodę
cu = c(19)
S("pierdole", cu, [Dk(0.4, 3.0, "hollowShock", yaw=-160, prop="pizzaHeld", faces=[(c(19, 1), "sad")])], dC(0.4, 3.0, side=0.6, dist=-7.4, push=0.05),
  [], [("plask", 4, -6)], sign=False, bottle=True)
cu = c(19, 2)
S("pustaWoda", cu, [Ha("blank", ch="halinaOczy", clips=[("pointDown", 4)], look=[0.0, 0.05])],
  cam([3.4, 3.6, -3.2], [3.0, 4.6, 3.6], push=0.06, fov=46),
  [V("flare", pos=[3.3, 3.6, -2.9], size=1.6, color="#ffffff", lit=[{"f": 0, "v": 0}, {"f": 4, "v": 0.45}])], [("click", 0, -2), ("gasnie", 40, -8)], sign=False, bottle=True, energy=False)

for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 45
    d = nxt - fr(s["cue"])
    for a in s["actors"]:
        pth = a.get("path")
        if pth and not isinstance(pth[0], dict):
            n = len(pth); a["path"] = [{"f": round((d - 2) * k / (n - 1)), "pos": list(q)} for k, q in enumerate(pth)]
            a["pos"] = list(pth[0])
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
story = {"audio": "audio/ogorek.wav", "width": 720, "height": 1280, "names": ["Kasjerka"], "sfx": ["BUM"], "endHoldFrames": 45, "shots": shots,
         "music": [{"cue": 0, "mood": "napiecie"}, {"cue": c(9, 2), "mood": "zwawa"}, {"cue": c(16, 2), "mood": "napiecie"}]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} ujęć; {len(shots) / W[-1]['end'] * 60:.0f} cięć/min")
for i, s in enumerate(shots):
    nxt = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else round(W[-1]["end"] * 30) + 45
    if nxt - fr(s["cue"]) < 18: print("KRÓTKIE", s["id"], nxt - fr(s["cue"]))
