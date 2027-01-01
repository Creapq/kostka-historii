"""Ujęcia filmu „Nie otwieraj”. usage: python film.py --klatki 0,10,20 | --czesc 3/20 [--skala 100] [--out dir]"""
import sys, os, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scena import *
from time import time
O = json.load(open(HERE/"os.json")); FPS = O["fps"]; N = O["n"]; Z = O["Z"]
A = lambda k: Z[k][0]
B = lambda k: Z[k][1]
SMS = Z["sms"]; HIT = Z["hit"]
cl = lambda x: max(0., min(1., x))
ss = lambda x: (lambda u: u*u*(3-2*u))(cl(x))
mix = lambda a, b, u: tuple(p+(q-p)*u for p, q in zip(a, b)) if isinstance(a, tuple) else a+(b-a)*u
def ucisk(t, g):  # rozchylenie ust z głosu: prosta obwiednia ze słów
    for k in O["glosy"]:
        if k["g"] == g:
            for w in k["slowa"]:
                if w["t"] <= t < w["end"]: return .35+.65*abs(math.sin((t-w["t"])*21))
    return 0
def drg(t, a=1): return (a*(math.sin(t*1.9)+.6*math.sin(t*4.3+1)+.25*math.sin(t*11.7)), a*(math.sin(t*2.3+2)+.6*math.sin(t*5.1)+.25*math.sin(t*13.1+1)))

UJ = [("wiz1", 0), ("sms1", A("N2")-.1), ("przedpokoj", A("N3")-.12), ("puste", A("N4")-.08), ("wiz2", Z["puk2"][0]-.12), ("cechy", A("N5")-.05), ("oczy", A("N6")-.1),
      ("sms2", SMS[1]-.35), ("pstryk", A("N8")-.1), ("ciemne", A("N8")+.85), ("podejscie", A("N9")-.1), ("pusto", A("pusto")), ("twarz", HIT[0]), ("dzwoni", A("dzwonek")),
      ("mama", A("odbior")), ("gdzie", A("N11")-.1), ("mama2", A("M2")-.08), ("szpara", A("koniecM")+.1), ("pisze", A("N13")-.1), ("mieszkanie", A("N13")+1.95), ("sms3", SMS[2]-.25),
      ("obrot", A("obrot")), ("A", A("N15")-.08), ("B", A("N16")-.08), ("final", A("N17")-.05), ("cios", A("cios")), ("czern", A("cios")+.2)]
def ujecie(t):
    r = UJ[0]
    for i, u in enumerate(UJ):
        if u[1] <= t+1e-6: r = (u[0], u[1], UJ[i+1][1] if i+1 < len(UJ) else A("koniec"))
    return r

class Film(Swiat):
    def kam(s, loc, look, f, t=0, a=.006, roll=0):
        dx, dy = drg(t, a); loc = Vector(loc)+Vector((dx*.5, 0, dy*.5)); s.lens(f); s.cam.location = loc
        q = (Vector(look)+Vector((dx*2, 0, dy*2))-loc).to_track_quat("-Z", "Y"); s.cam.rotation_mode = "QUATERNION"; s.cam.rotation_quaternion = q @ Euler((0, 0, roll+dx*1.2)).to_quaternion()
    def tel(s, u, ekran, t=0):
        """u: 0 nisko (poza kadrem), .5 w dłoni, 1 przed oczami"""
        a, b, c = (.035, -.27, -.17), (.032, -.085, -.2), (.004, -.004, -.118)
        p = mix(a, b, ss(u*2)) if u < .5 else mix(b, c, ss(u*2-1)); d = drg(t+3, .0009); s.reka.root.location = (p[0]+d[0], p[1]+d[1], p[2])
        s.reka.root.rotation_euler = (mix(-.35, -.05, u), mix(.12, 0, u), mix(-.12, -.015, u)+d[0]*8); s.reka.ekran(ekran); s.reka.root.hide_render = False
    def swiatlo(s, on):
        s.m_lampa.data.energy = 55 if on else 0; s.m_klosz.data.materials[0] = s.m_klosz_on if on else s.m_klosz_off
        s.reka.blask.data.energy = .05 if on else .3; s.noc.data.energy = 5 if on else 11; s.pstryk.rotation_euler[0] = .12 if on else -.12
        s.mrok1.data.energy = s.mrok2.data.energy = 0 if on else 5; s.fil.data.energy = 0; s.drz.data.energy = 0 if on else 9
    def blyski(s, lista):
        """lista (wiek, moc, kolor, ktory)"""
        e = 0; c = (1, 1, 1)
        for o in s.ognie: o.scale = (.001,)*3
        for w, m, k, i in lista:
            if 0 <= w < 1.6:
                q = (math.exp(-w*3.2)*(.8+.2*math.sin(w*60)) if w > .04 else w/.04)*m
                if q > e: e = q; c = lin(k)[:3]
                x = (1-math.exp(-w*4))*1.25*(.8+.2*i); s.ognie[i].scale = (x,)*3; s.ognie[i].location.z = (2.4, 2.75, 1.9)[i]-.35*w*w
        s.blysk.data.energy = e; s.blysk.data.color = c
    def stan(s, t):
        u, t0, t1 = ujecie(t); p = (t-t0)/max(.01, t1-t0); T = s.tata; D = s.drugi; d = t-t0
        gasi = Z["gasi"][0]; on = t < gasi; s.swiatlo(on)
        # domyślne pozy
        T.root.location = (0, -.98, 0); T.root.rotation_euler = (0, 0, 0); T.glowa.rotation_euler = (0, 0, 0); T.tors.rotation_euler = (0, 0, 0); T.patrz(0, -.25); T.usmiech(.45, ucisk(t, "T"))
        T.ramiona[0].rotation_euler = (0, .06, 0); T.ramiona[1].rotation_euler = (0, -.06, 0)
        D.root.location = (0, 60, 0); s.reka.root.location = (0, 0, 5); s.d_blask.data.energy = 0; s.k_lampa.data.energy = 60; s.k_klosz.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5
        for q in s.stopy: q.location.z = -1
        s.palec.location = (0, 0, 5); s.klamka.rotation_euler = (0, 0, 0); s.drzwi.rotation_euler = (0, 0, 0)
        tl = (t*1.3) % 2.6; far = [(tl, 160, "#ff8a66", 0), ((t*1.3+1.4) % 3.1, 120, "#7fb4ff", 2)]; s.blyski(far if u in ("puste", "mieszkanie") else [])
        for i, l in enumerate(s.lampki): l.hide_render = (int(t*2)+i) % 4 == 0
        s.ch_l.data.energy = 5 if on else 3
        W = (0, -.02, 1.55)
        def puk(start):  # ręka puka: trzy uderzenia
            x = t-start; k = max([math.exp(-((x-b)/.075)**2) for b in s.uderz] or [0]); T.ramiona[1].rotation_euler = (1.95+.32*k, 0, -.35); T.root.location.y = -.98+.02*k; T.tors.rotation_euler[0] = -.03*k
        if u == "wiz1":
            s.kam(W, (0, -2, 1.42), 8.9-.0*p, t, .002); puk(Z["puk1"][0]); T.usmiech(.45+.1*p)
        elif u == "sms1":
            s.kam((0, 1.25, 1.45), (.0, 0, 1.2), 15.5, t); s.tel(.55+.45*ss(d/.28), "sms1", t)
        elif u == "przedpokoj":
            s.kam((0, mix(2.6, 1.9, p), 1.48), (0, 0, 1.2), 14.5, t); s.tel(.42, "blokada", t)
        elif u == "puste":
            s.kam((mix(.12, -.1, p), mix(.75, 1.2, p), 1.45), (mix(.25, -.12, p), 6, 1.3), 14.5, t)
        elif u == "wiz2":
            s.kam(W, (0, -2, 1.44), 8.9+.7*p, t, .002); puk(Z["puk2"][0]) if d < 1.35 else None; T.usmiech(.5, ucisk(t, "T")); T.glowa.rotation_euler = (0, .10*ss((t-A("T1"))/.8), 0)
        elif u == "cechy":
            w = [k for k in O["glosy"] if k["g"] == "N"][4]["slowa"]; a, b = w[3]["t"]-.05, w[5]["t"]-.05
            T.glowa.rotation_euler = (0, .10, 0)
            if t < a: s.kam(W, (0, -.8, 1.62), 15+d, t, .002)
            elif t < b: s.kam(W, (.05, -.8, 1.12), 15+(t-a), t, .002)
            else: s.kam(W, (0, -.8, 1.60), 24+2*(t-b), t, .0015); T.usmiech(.55)
        elif u == "oczy":
            s.kam(W, (0, -.8, mix(1.60, 1.68, ss(p))), mix(10, 25, ss(p)**1.3), t, .0015); T.usmiech(.5+.5*ss((t-B("N6")+.1)/.6)); T.glowa.rotation_euler = (0, .10+.16*ss((t-B("N6")+.1)/.6), 0)
        elif u == "sms2":
            s.kam((0, 1.2, 1.45), (0, 0, 1.2), 15.5, t); s.tel(.8+.2*ss(d/.3), "sms1p" if t < SMS[1] else "sms2", t)
        elif u == "pstryk":
            s.kam((.3, .95, 1.36), (.60, .2, 1.17), 15, t); q = ss((t-gasi+.42)/.36)-.5*ss((t-gasi-.08)/.3); s.palec.location = mix((-.25, -.32, -.3), (-.045, .012, -.60), q)
        elif u == "ciemne":
            s.kam((0, mix(1.9, 1.6, p), 1.45), (0, 0, 1.3), 15, t); s.stopy_ust(0)
        elif u == "podejscie":
            s.kam((0, mix(1.5, .30, ss(p)**1.2), mix(1.45, 1.55, p)), (0, 0, 1.54), mix(15, 19, p), t, .008); s.szum = 1
        elif u == "pusto":
            T.root.location.y = 60; s.kam(W, (0, -2, 1.46), 8.9, t, .002); m = .25 if (int(t*FPS) % 9 in (3, 4) and p > .3) or p > .93 else 1; s.k_lampa.data.energy = 60*m; s.k_klosz.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5*m
        elif u == "twarz":
            q = 1-math.exp(-d*22); T.root.location = (mix(.12, 0, q), mix(-.75, -.485, q), mix(-.35, -.13, q)); T.glowa.rotation_euler = (0, mix(.5, .16, q)+.04*math.sin(t*1.3), 0); T.patrz(0, 0)
            s.kam(W, (0, -1, 1.55), 9.6, t, .002 if d > .4 else .02); T.usmiech(1, ucisk(t, "T")*.7); s.k_lampa.data.energy = 26
        elif u == "dzwoni":
            s.kam((0, 1.3, 1.45), (0, 0, 1.2), 15.5, t, .012 if d < .5 else .007); s.tel(.4+.6*ss(d/.3), "mama", t)
        elif u in ("mama", "mama2"):
            s.kam((0, 1.35, 1.45), (0, 0, 1.2), 15.5 if u == "mama" else mix(15.5, 17, p), t); s.tel(.85 if u == "mama" else 1, "mama2", t); s.stopy_ust(1)
        elif u == "gdzie":
            s.kam((0, mix(1.5, 1.3, p), 1.45), (0, 0, 1.25), 16, t); s.tel(.38, "mama2", t); s.stopy_ust(1)
        elif u == "szpara":
            s.kam((0, mix(1.35, 1.0, p), mix(.75, .5, p)), (0, .1, mix(.45, .12, p)), 15.5, t); s.stopy_ust(1, .02*math.sin(t*2)); s.klamka.rotation_euler[1] = 0
        elif u == "pisze":
            s.kam((0, 1.3, 1.45), (0, 0, 1.2), 15.5, t); s.tel(1, "sms2", t); s.stopy_ust(1)
        elif u == "mieszkanie":
            a = mix(-1.15, -.12, ss(p)); s.kam((.15, 1.2, 1.45), (.15+math.sin(a)*3, 1.2+math.cos(a)*3, 1.35), 15, t, .009)
        elif u == "sms3":
            s.kam((0, 1.2, 1.45), (0, 0, 1.2), 15.5, t, .01); s.tel(.75+.25*ss(d/.25), "sms3", t); s.stopy_ust(1)
        elif u == "obrot":
            a = math.pi*(1-ss(d/.55)); y0 = .85; s.kam((0, y0, 1.45), (math.sin(a)*3, y0+math.cos(a)*3, 1.38), 15.5, t, .012); fa, fb, h = Z["fa"][0], Z["fb"][0], HIT[1]
            y = 5.6 if t < fa+.75 else 3.9 if t < fb+.7 else 2.05; D.root.location = (0, y, 0); s.druga(t, 1 if t >= fb+.7 else .6)
            s.blyski([(t-fa, 1500, "#ffb070", 0), (t-fb, 1800, "#86b8ff", 2), (t-h, 2600, "#ff5a5a", 1)]); s.d_blask.data.energy = .5 if t < fa+.6 else 0 if t < h else 1.6; s.fil.data.energy = 5*ss((t-h)/.6); s.d_ek(.6 if t < fa+.6 else 0 if t < h else 2.2)
        elif u == "A":
            s.kam((0, mix(1.35, 1.1, p), 1.42), (.02, 0, 1.18), 15.5, t, .01); s.stopy_ust(1, .02*math.sin(t*9)); x = t-Z["klamka"][0]; r = abs(math.sin(x*13))*(math.sin(x*2.1) > -.2); s.klamka.rotation_euler[1] = -.5*r; s.drzwi.location.y = .1+.004*r*math.sin(x*40)
        elif u in ("B", "final"):
            y = 2.05 if u == "B" else mix(2.05, 1.72, ss(d/.5)); D.root.location = (0, y, 0); s.druga(t, 1, 1 if u == "B" else 1-ss(d/.4)); s.kam((0, .85, 1.45), (0, 4, 1.42), 15.5+(1.5*p if u == "final" else 0), t, .009)
            s.blyski([(t-A("N16")-.1, 900, "#6fdc8a", 0), (t-A("N16")-1.5, 1100, "#ffb070", 2), (t-A("N17")-.5, 1300, "#86b8ff", 1), (t-A("N17")-1.5, 1600, "#ff5a5a", 0)]); s.d_blask.data.energy = 1.6; s.d_ek(2.2); s.fil.data.energy = 6
            if u == "final": D.root.rotation_euler[2] = math.pi; D.glowa.rotation_euler[1] = .12+.3*ss((t-B("N17"))/.5)
        elif u == "cios":
            q = p; D.root.location = (0, mix(1.72, 1.18, q), -.1*q); s.druga(t, 1, 0); D.usmiech(1, .9*q); D.glowa.rotation_euler[1] = .42; s.kam((0, .85, 1.45), (0, 4, 1.5), 17, t, .03); s.blyski([(d, 2600, "#ff5a5a", 1)]); s.d_blask.data.energy = 2
            D.ramiona[1].rotation_euler = (1.35+.3*q, 0, -.45); D.ramiona[0].rotation_euler = (1.35+.3*q, 0, .45)
        else: s.kam((0, 50, -50), (0, 60, -50), 16, t)
    def d_ek(s, e): s.d_ekran.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e
    def druga(s, t, k, pokaz=0):
        D = s.drugi; D.root.rotation_euler[2] = math.pi; D.usmiech(k); D.patrz(0, -.2); D.glowa.rotation_euler = (0, .12, 0)
        a = mix(1.02, 1.42, pokaz); D.ramiona[1].rotation_euler = (a, 0, mix(.5, .28, pokaz)); D.ramiona[0].rotation_euler = (0, .06, 0)
        s.d_tel.rotation_euler = (-a+.25*(1-pokaz), 0, 0) if pokaz < .5 else (-a, 0, 0); s.d_tel.rotation_euler.rotate_axis("Z", math.pi*pokaz)
    def stopy_ust(s, jest, dx=0):
        for q, x in zip(s.stopy, (-.16, .13)): q.location = (x+dx, .165, .006 if jest else -1)
    def dodaj(s):
        cz = mat("#050505", 1); s.stopy = [box((.2, .025, .03), (0, 0, -1), cz, 0) for _ in range(2)]
        e = empty((0, 0, 5), s.cam); S = mat("#efbd98", .5, sheen=.2); Bl = mat("#6b7078", .95, bump=1, bscale=140, sheen=.5); s.palec = e
        box((.03, .028, .16), (0, 0, .05), S, .013, e, seg=5); box((.1, .075, .13), (-.028, -.022, .18), S, .03, e, seg=5)
        for i in range(3): box((.026, .03, .07), (-.03-i*.024, -.022, .115), S, .012, e, seg=5)
        box((.035, .03, .1), (.032, -.03, .14), S, .013, e, rot=(0, .3, 0), seg=5); box((.1, .08, .42), (-.03, -.03, .43), Bl, .036, e, seg=5)
        s.mrok1 = light("AREA", (0, 1.7, 2.35), 5, "#5f86d8", 1.0); s.mrok2 = light("AREA", (0, 4.2, 2.35), 5, "#5f86d8", 1.0); s.drz = light("AREA", (0, 1.9, 2.1), 9, "#6f93e0", .7, (math.radians(-60), 0, 0)); s.fil = light("AREA", (0, .5, 1.0), 0, "#9db8ff", .5, (math.radians(105), 0, 0))
        s.uderz = [0, .5, 1.0]; f = HERE/"uderzenia.json"
        if f.exists(): s.uderz = json.load(open(f))

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--klatki"); a.add_argument("--czesc"); a.add_argument("--zakres"); a.add_argument("--skala", type=int, default=100); a.add_argument("--probki", type=int); a.add_argument("--out", default="/tmp/kl"); a = a.parse_args()
    w = Film(); w.dodaj(); r = w.sc.render; r.resolution_percentage = a.skala; r.image_settings.file_format = "PNG"; r.image_settings.compression = 30; os.makedirs(a.out, exist_ok=True)
    if a.probki: w.sc.cycles.samples = a.probki
    if a.klatki: K = [int(float(x)) for x in a.klatki.split(",")]
    else: i, n = map(int, a.czesc.split("/")); X = [k for z in a.zakres.split(",") for k in range(int(z.split("-")[0]), int(z.split("-")[1])+1)] if a.zakres else range(N); K = [k for k in X if k % n == i]
    for f in K:
        p = f"{a.out}/{f:05d}.png"
        if os.path.exists(p): continue
        q = time(); w.stan(f/FPS); w.sc.cycles.seed = f; r.filepath = p; bpy.ops.render.render(write_still=True); print("klatka", f, ujecie(f/FPS)[0], round(time()-q, 1), flush=True)
