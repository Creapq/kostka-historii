"""Ujęcia filmu „Regulamin windy”. usage: python film.py --klatki 0,10 | --ujecia nazwa[:p],... | --czesc 3/20 [--zakres a-b,..] [--skala 100] [--out dir]"""
import sys, os, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scena import *
from time import time
O = json.load(open(HERE/"os.json")); FPS = O["fps"]; N = O["n"]; Z = O["Z"]
A = lambda k: Z[k][0]
E_ = lambda k: Z[k][1]
cl = lambda x: max(0., min(1., x))
ss = lambda x: (lambda u: u*u*(3-2*u))(cl(x))
mix = lambda a, b, u: tuple(p+(q-p)*u for p, q in zip(a, b)) if isinstance(a, tuple) else a+(b-a)*u
def ucisk(t, g):
    for k in O["glosy"]:
        if k["g"] == g:
            for w in k["slowa"]:
                if w["t"] <= t < w["end"]: return .35+.65*abs(math.sin((t-w["t"])*21))
    return 0
def drg(t, a=1): return (a*(math.sin(t*1.9)+.6*math.sin(t*4.3+1)+.25*math.sin(t*11.7)), a*(math.sin(t*2.3+2)+.6*math.sin(t*5.1)+.25*math.sin(t*13.1+1)))
UJ = [("hak", 0), ("dom", A("dom")), ("kartka", A("N3")-.1), ("punkt1", A("N4")-.08), ("lustro", A("lustro")), ("wsk9", A("stop9")-.15), ("sasiad", A("otw9")-.1), ("oczy", A("panstwu")-.02), ("sam", A("N7")+.75), ("cofa", A("S2")-.1),
      ("guzik", A("guzik0")), ("wskg", A("gora")-.1), ("punkt2", A("N9")-.08), ("wsk11", A("wsk")), ("ciemno", A("otw11")-.1), ("mama", A("N11")-.1), ("zamyka", A("zam11")), ("ulga", A("N12c")-.12),
      ("tasma", A("N13")-.1), ("punkt3", A("N14")-.06), ("obrot", A("obrot")), ("ty", A("N15b")-.08), ("cofnij", A("cofnij")), ("final", A("final")), ("czern", A("cios"))]
def ujecie(t):
    r = None
    for i, u in enumerate(UJ):
        if u[1] <= t+1e-6: r = (u[0], u[1], UJ[i+1][1] if i+1 < len(UJ) else A("koniec"))
    return r
NAG = A("lustro")  # początek ujęcia z lustrem; „cofnij” pokazuje je drugi raz

class Film(Swiat):
    def kam(s, loc, look, f, t=0, a=.005, roll=0):
        dx, dy = drg(t, a); loc = Vector(loc)+Vector((dx*.5, 0, dy*.5)); s.lens(f); s.cam.location = loc
        q = (Vector(look)+Vector((dx*2, 0, dy*2))-loc).to_track_quat("-Z", "Y"); s.cam.rotation_mode = "QUATERNION"; s.cam.rotation_quaternion = q @ Euler((0, 0, roll+dx*1.2)).to_quaternion()
    def pietro(s, n, gora=False):
        for k, o in s.cyfry.items(): o.hide_render = k != n
        s.gora.hide_render = not gora
    def drzwi(s, k): s.d_l.location.x = -.41*k; s.d_p.location.x = .41*k; s.szyb.hide_render = k > .001; [setattr(o, "hide_render", k > .001) for o in s.szyb.children]
    def swiatlo(s, k, czerw=0): s.lampa.data.energy = 16*k; s.lampa_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6*k+.05; s.zimna.data.energy = czerw; s.fil.data.energy = 0
    def kor_stan(s, n):
        for k, o in s.numery.items(): o.hide_render = k != n
        dom, zle = n == "10", n == "11"; s.k1.data.energy = 0 if zle else 26; s.k2.data.energy = 0 if zle else 26; s.kl.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .02 if zle else 5
        otw = dom or zle; s.d_kon.location = (-.40, 5.62, 1.03) if otw else (0, 5.2, 1.03); s.d_kon.rotation_euler[2] = 1.5 if otw else 0
        s.l_miesz.data.energy = 40 if dom else 26 if zle else 0; s.l_miesz.data.color = lin("#ffc583" if dom else "#ff9a5a")[:3]; m = s.miesz_m.node_tree.nodes["Principled BSDF"].inputs; m["Emission Strength"].default_value = 1.6 if dom else 1.1 if zle else 0; m["Emission Color"].default_value = lin("#ffcf8a" if dom else "#ff8a4a")
        for o in s.konf.children: o.hide_render = not dom
    def cien(s, k):  # w pierwszym lustrze stoi w cieniu kapelusza, na końcu widać twarz
        for h, e, c0, c1 in ((mat("#b9b8ad", .5, sheen=.2), 0, "#b9b8ad", "#34342f"), (mat("#fffdf0", .2, emit=.5), .5, "#fffdf0", "#6f6d62")):
            b = h.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value = lin(c1 if k else c0); b["Emission Strength"].default_value = 0 if k else e
    def swieci(s, n):
        s.ring.location.z = 1.025 if n else -5
    def stan(s, t):
        u, t0, t1 = ujecie(t); d = t-t0; p = cl(d/max(.01, t1-t0)); ja, sa, ma, on = s.ja, s.sasiad, s.mama, s.on
        for o in (ja, sa, ma, on): o.widoczna(False); o.root.rotation_euler = (0, 0, 0); o.tors.rotation_euler = (0, 0, 0); o.glowa.rotation_euler = (0, 0, 0); [setattr(r, "rotation_euler", (0, x, 0)) for r, x in zip(o.ramiona, (.08, -.08))]
        s.palec.location = s.worek.location = (0, 0, 5); s.drzwi(0); s.kor_stan("9"); s.swiatlo(1); s.swieci(False); s.tasma.rotation_euler = (0, 0, 0); s.tasma.location = (-.165, -.003, -.115 if t < A("N14")-.06 else -9)
        s.szyb.location.z = .7; s.cien(0); OKO = (0, -.78, 1.55)
        jedzie = lambda v: setattr(s.szyb.location, "z", ((t*v+.7) % 2.8))
        mig = 1 if (int(t*FPS)*7919 % 13) > 3 else .25
        def me(reka=0, x=0):  # widz: widać go tylko w lustrze
            ja.widoczna(True, False); ja.root.location = (x, -.62, -.12); ja.root.rotation_euler[2] = math.pi; ja.usmiech(.25); ja.patrz(0, .1); ja.ramiona[1].rotation_euler = (2.55+.10*math.sin(t*9), -.25, -.55) if reka else (.0, -.08, 0)
        if u == "hak":
            j = t >= A("jeden"); s.pietro("11" if j else "10", not j); s.kor_stan("11"); jedzie(2.6) if not j else None
            q = ss(d/A("jeden")); s.kam((0, -.72+.12*q, 1.55), (0, 0, mix(1.72, 1.86, q)), mix(17, 21, q), t, .004 if not j else .012*math.exp(-(t-A("jeden"))*3)+.004); s.swiatlo(1 if not j else mig)
            o = ss((t-A("jeden")-.45)/.9)*.30; s.drzwi(o); ma.widoczna(True); ma.root.location = (0, 5.1, 0); ma.root.rotation_euler[2] = math.pi
        elif u == "dom":
            s.pietro("10"); s.kor_stan("10"); z = ss((t-A("zam10"))/1.3); s.drzwi(1-z); s.kam((0, -.85, 1.55), (0, 2, mix(1.0, 1.3, ss(d/2))), 14.5, t)
            ma.widoczna(True); ma.root.location = (.05, 5.05, 0); ma.root.rotation_euler[2] = math.pi; ma.usmiech(.8); ma.ramiona[1].rotation_euler = (0, -2.45-.25*math.sin(t*8), 0)
            s.worek.location = mix((.10, -.32, -.42), (.12, -.13, -.40), ss(d/.8)) if t < A("zam10")+.3 else (.12, -.13-.4*ss((t-A("zam10")-.3)/.5), -.40)
        elif u == "kartka":
            s.pietro("10"); q = ss(d/.55); a = mix(0, -math.pi/2, q); s.kam((mix(0, -.12, q), -.74, 1.52), (-.12+math.sin(-a)*2, -.74+math.cos(a)*2, 1.45), mix(14.5, 17+2.5*p, q), t)
        elif u in ("punkt1", "punkt2", "punkt3"):
            i = int(u[-1])-1; z = (1.525, 1.43, 1.325)[i]; s.pietro("10")
            if u == "punkt2": jedzie(2.6)
            if u == "punkt3": s.tasma.location = (0, 0, -9); s.swiatlo(mig*.8 if d > 1.2 else 1)
            s.kam((.594-mix(.33, .285, ss(p)), -.72, z+.01), (.6, -.72, z), 21, t, .0016)
        elif u in ("lustro", "cofnij"):
            tt = d if u == "lustro" else d*.55; s.pietro("10"); s.kam((0, -.62, 1.55), (0, -1.4, 1.47), mix(19.5, 21.5, cl(tt/3.5)), t, .003); me(1 if tt < 2.2 else 0); s.fil.data.energy = 4
            on.widoczna(True, False); s.cien(1); on.root.location = (.315, -.14, -.02); on.root.rotation_euler[2] = math.pi; on.glowa.rotation_euler = (-.12, 0, 0); on.usmiech(.15)
            if u == "cofnij": s.swiatlo(.8); s.fil.data.energy = 4
        elif u in ("wsk9", "wskg", "wsk11"):
            f = {"wsk9": "9", "wskg": "10" if t > A("gora")+.75 else "9", "wsk11": "11" if t >= A("p11") else "10"}[u]; s.pietro(f, u != "wsk9" and f != "11")
            if u == "wsk9": jedzie(-2.6) if d < .15 else None
            elif f != "11" or u == "wskg": jedzie(2.6)
            s.kam((0, -.62, 1.62), (0, 0, 1.93), 19+3*p, t, .004); s.swiatlo(mig if u == "wsk11" else 1)
        elif u in ("sasiad", "sam", "cofa"):
            s.pietro("9"); s.drzwi(ss((t-A("otw9"))/.7)*(1-ss((t-A("zam9")+.35)/1.0))); sa.widoczna(True); y = .75 if u != "cofa" else mix(.8, 1.75, ss(d/1.7)); sa.root.location = (0, y, 0); sa.root.rotation_euler[2] = math.pi
            sa.usmiech(.75 if u == "sasiad" else .0, ucisk(t, "S")); sa.patrz(0, 0) if u == "sasiad" else sa.patrz(.75, .15); sa.brew(0 if u == "sasiad" else .03, 0 if u == "sasiad" else .35)
            if u == "sasiad": sa.ramiona[1].rotation_euler = (0, -.08-2.2*ss((d-.7)/.35)*(1-ss((d-1.6)/.4)), 0); sa.glowa.rotation_euler = (-.10*ss((d-.8)/.2)*(1-ss((d-1.1)/.2)), 0, 0)
            else: [setattr(r, "rotation_euler", (.9, x, 0)) for r, x in zip(sa.ramiona, (.2, -.2))]
            s.kam((0, -.80, 1.55), (0, .8, 1.36), {"sasiad": 14.5, "sam": 16+1.5*p, "cofa": 15.5}[u], t)
        elif u == "oczy":
            s.pietro("9"); s.drzwi(1); sa.widoczna(True); sa.root.location = (0, .60, 0); sa.root.rotation_euler[2] = math.pi; q = ss((d-.5)/.25); sa.patrz(.85*q, .2*q); sa.usmiech(.75*(1-ss((d-.6)/.7)), ucisk(t, "S")); sa.brew(.035*q, .35*q)
            s.kam((0, -.45, 1.55), (0, .6, 1.66), mix(20, 25, ss(p)), t, .003)
        elif u == "guzik":
            s.pietro("9"); q = ss(d/.4)-.45*ss((d-.55)/.3); s.swieci(d > .42); c = (.12, -.32, 1.22); s.kam(c, (.575, -.24, 1.05), 17, t, .003)
            s.palec.location = mix((.16, -.22, -.22), (0, 0, -.462), q); s.palec.rotation_euler = (.25, .25, 0)
        elif u in ("ciemno", "mama", "zamyka"):
            s.pietro("11"); s.kor_stan("11"); ma.widoczna(True); ma.root.rotation_euler[2] = math.pi; ma.usmiech(.9); ma.root.location = (0, 5.1, 0); s.swiatlo(.45*mig if u == "ciemno" else .5)
            for r, x in zip(ma.ramiona, (.05, -.05)): r.scale = (1, 1, 1.55)
            zw = A("hit")-A("zam11"); k = ss((d+.1)/1.0) if u == "ciemno" else 1
            if u == "zamyka": k = mix(1, .62, ss(d/zw)) if t < A("hit") else mix(.62, 0, ss((t-A("hit")-.45)/.28))
            s.drzwi(k)
            if u == "ciemno": s.kam((0, mix(-.85, -.7, p), 1.55), (0, 5, 1.3), mix(14.5, 17, p), t); ma.ramiona[1].rotation_euler = (0, -.05, 0)
            elif u == "mama":
                s.kam((0, mix(-.6, -.35, p), 1.55), (0, 5, 1.32), mix(19, 27, ss(p)), t, .003); ma.glowa.rotation_euler = (0, .62*ss((p-.35)/.4), 0); ma.root.location = (0, 5.1-1.7*ss((p-.62)/.38), 0)
            else:
                if t >= A("hit")-.02:
                    h = t-A("hit"); q = 1-math.exp(-(h+.03)*20); ma.root.location = (.0, mix(.9, .40, q), mix(-.05, .02, q)); ma.glowa.rotation_euler = (0, .5, 0); ma.usmiech(1, .25); ma.patrz(0, 0); [setattr(r, "rotation_euler", (1.5, x, 0)) for r, x in zip(ma.ramiona, (.25, -.25))]
                    c = ss((h-.36)/.16); ma.root.location.y += 1.0*c; [setattr(r, "rotation_euler", (1.5*(1-c), x, 0)) for r, x in zip(ma.ramiona, (.25, -.25))]; s.zimna.data.energy = 9; s.kam((0, -.68, 1.56), (0, .4, 1.6), 17.5, t, .03*math.exp(-h*4)+.004); s.swiatlo(.35)
                else: s.kam((0, -.78, 1.55), (0, 5, 1.35), 16, t, .006); ma.root.location = (0, mix(3.4, 2.2, cl(d/zw)), 0); ma.glowa.rotation_euler = (0, .62, 0)
            for r in ma.ramiona: r.scale = (1, 1, 1.45)
        elif u == "ulga":
            s.pietro("10"); jedzie(-2.6); s.kam((0, -.95, 1.55), (0, 0, 1.45), 14.5, t, .004)
        elif u == "tasma":
            s.pietro("10"); q = ss((t-A("zrywa")-.15)/.75); z = 1.36; s.kam((.594-mix(.62, .36, ss(d/1.6)), -.72, z+.08*(1-ss(d/1.6))), (.6, -.72, z), 20, t, .002)
            s.tasma.rotation_euler = (0, 0, 0); s.tasma.rotation_euler[2] = -2.2*q; s.tasma.location = (-.165-.1*q, -.003-.10*q, -.115-.05*q)
            v = ss((t-A("zrywa")+.3)/.35); s.palec.location = mix((.10, -.25, -.20), mix((.13, -.02, -.335), (-.10, -.06, -.20), q), v); s.palec.rotation_euler = (.35, .35, 0)
        elif u in ("obrot", "ty"):
            s.pietro("10"); jedzie(-2.6); me(0); a = -math.pi/2-(math.pi/2-.0)*ss(p) if u == "obrot" else -math.pi; e = (0, -.62, 1.55); s.kam(e, (e[0]-math.sin(a)*2, e[1]+math.cos(a)*2, 1.47), 16 if u == "obrot" else 20+2*p, t, .004); s.swiatlo(mig if u == "obrot" else .6); s.fil.data.energy = 3.5
        elif u == "final":
            s.pietro("10"); me(0, -.12); on.widoczna(True, False); w = A("D1"); s.cien(t < w-.55); q = ss((t-w+.45)/.4); s.kam((.06, -.62, 1.55), (.04, -1.4, 1.5), 21+3*p, t, .004)
            on.root.location = mix((.30, -.13, -.02), (.27, -.34, -.10), q); on.root.rotation_euler[2] = math.pi; on.glowa.rotation_euler = (mix(-.25, .04, ss((t-w+.8)/.4)), .32*q, 0); on.usmiech(mix(.3, 1, q), ucisk(t, "D")*.6); on.patrz(0, 0)
            ja.patrz(.8*q, .2); ja.brew(.03*q, .4*q); s.swiatlo((.5 if d < .3 else .5*mig)+.12, 2.5*q)
            s.fil.data.energy = 3*mig if q < 1 else 3.5
            if A("D1")-.62 < t < A("D1")-.5: s.swiatlo(.02); s.fil.data.energy = 0
        else: s.kam((0, 50, -50), (0, 60, -50), 16, t)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--klatki"); a.add_argument("--ujecia"); a.add_argument("--czesc"); a.add_argument("--zakres"); a.add_argument("--skala", type=int, default=100); a.add_argument("--probki", type=int); a.add_argument("--out", default="/tmp/kl"); a = a.parse_args()
    w = Film(); r = w.sc.render; r.resolution_percentage = a.skala; r.image_settings.file_format = "PNG"; r.image_settings.compression = 30; os.makedirs(a.out, exist_ok=True)
    if a.probki: w.sc.cycles.samples = a.probki
    if a.ujecia:
        K = []
        for z in a.ujecia.split(","):
            n, _, p = z.partition(":"); i = [x[0] for x in UJ].index(n); t0 = UJ[i][1]; t1 = UJ[i+1][1] if i+1 < len(UJ) else A("koniec"); K.append(int((t0+(t1-t0)*float(p or .5))*FPS))
    elif a.klatki: K = [int(float(x)) for x in a.klatki.split(",")]
    else: i, n = map(int, a.czesc.split("/")); X = [k for z in a.zakres.split(",") for k in range(int(z.split("-")[0]), int(z.split("-")[1])+1)] if a.zakres else range(N); K = [k for k in X if k % n == i]
    for f in K:
        p = f"{a.out}/{f:05d}.png"
        if os.path.exists(p): continue
        q = time(); w.stan(f/FPS); w.sc.cycles.seed = f; r.filepath = p; bpy.ops.render.render(write_still=True); print("klatka", f, ujecie(f/FPS)[0], round(time()-q, 1), flush=True)
