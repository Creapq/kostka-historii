"""Ujęcia części 3. usage: python film.py --klatki 0,10 | --czesc 3/20 [--skala 100] [--zakres a-b] [--out dir] | --proba (klatka z każdego ujęcia) | --co 12"""
import os, json, argparse
from scena3 import *
from time import time
O = json.load(open(TU/"os.json")); FPS = O["fps"]; N = O["n"]; Z = O["Z"]
A = lambda k: Z[k][0]
B = lambda k: Z[k][1]
cl = lambda x: max(0., min(1., x))
ss = lambda x: (lambda u: u*u*(3-2*u))(cl(x))
mix = lambda a, b, u: tuple(p+(q-p)*u for p, q in zip(a, b)) if isinstance(a, tuple) else a+(b-a)*u
def ust(t, g, nr):
    for k in O["glosy"]:
        if k["g"] == g and k["nr"] == nr:
            for w in k["slowa"]:
                if w["t"] <= t < w["end"]: return .35+.65*abs(math.sin((t-w["t"])*21))
    return 0
def drg(t, a=1): return (a*(math.sin(t*1.9)+.6*math.sin(t*4.3+1)+.25*math.sin(t*11.7)), a*(math.sin(t*2.3+2)+.6*math.sin(t*5.1)+.25*math.sin(t*13.1+1)))
UJ = [("lewy", 0), ("wciaga", A("wciaga")), ("zamyka", A("zamyka")), ("wizjer1", A("N3")-.12), ("mrugaja", A("mrugaja")), ("nauczyli", A("N5")-.1), ("pytam", A("N6")-.15), ("zabka", A("N7")-.1), ("drapie", A("drapie")),
      ("sms5", Z["sms"][0]-.25), ("lustro", A("lustro")), ("ja", A("N11")-.45), ("obrot", A("obrot")), ("puka", A("puka")), ("wizjer2", A("wizjer")), ("syn", A("S1")-.15),
      ("A", A("N14")-.06), ("B", A("N15")-.08), ("final", A("N16")-.06), ("odwrot", Z["obrot"][1]), ("cios", A("cios")), ("czern", A("cios")+.25)]
def ujecie(t):
    r = UJ[0]
    for i, u in enumerate(UJ):
        if u[1] <= t+1e-6: r = (u[0], u[1], UJ[i+1][1] if i+1 < len(UJ) else A("koniec"))
    return r
MR = lambda t, t0: (lambda k: 1 if k in (0, 5) else 2 if 0 < k < 5 else 0)(int(round((t-t0)*FPS)))  # jedno mrugnięcie: 6 klatek
MRUG2 = (A("mrugaja")+.12, A("mrugaja")+.72, A("N4")+1.0, A("N5")+.5)  # obaj naraz
def ek(nazwa): return str(TU/"ekrany"/nazwa)
def emis(o, e): o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e

class Film(Swiat3):
    def kam(s, loc, look, f, t=0, a=.006, roll=0):
        dx, dy = drg(t, a); loc = Vector(loc)+Vector((dx*.5, 0, dy*.5)); s.lens(f); s.cam.location = loc
        q = (Vector(look)+Vector((dx*2, 0, dy*2))-loc).to_track_quat("-Z", "Y"); s.cam.rotation_mode = "QUATERNION"; s.cam.rotation_quaternion = q @ Euler((0, 0, roll+dx*1.2)).to_quaternion()
    def tel(s, u, ekran, t=0):
        a, b, c = (.035, -.27, -.17), (.032, -.085, -.2), (.004, -.004, -.118)
        p = mix(a, b, ss(u*2)) if u < .5 else mix(b, c, ss(u*2-1)); d = drg(t+3, .0009); s.reka.root.location = (p[0]+d[0], p[1]+d[1], p[2])
        s.reka.root.rotation_euler = (mix(-.35, -.05, u), mix(.12, 0, u), mix(-.12, -.015, u)+d[0]*8)
        im = s.reka.ekran_m.node_tree.nodes["T"]; p = ek(ekran)
        if im.image.filepath != p: im.image = bpy.data.images.load(p, check_existing=True)
    def blyski(s, lista):
        e = 0; c = (1, 1, 1)
        for o in s.ognie: o.scale = (.001,)*3
        for w, m, k, i in lista:
            if 0 <= w < 1.6:
                q = (math.exp(-w*3.2)*(.8+.2*math.sin(w*60)) if w > .04 else w/.04)*m
                if q > e: e = q; c = lin(k)[:3]
                x = (1-math.exp(-w*4))*1.25*(.8+.2*i); s.ognie[i].scale = (x,)*3; s.ognie[i].location.z = (2.4, 2.75, 1.9)[i]-.35*w*w
        s.blysk.data.energy = e; s.blysk.data.color = c
    def klatka_sw(s, m, g=2):  # światło na klatce 0..1
        s.k_lampa.data.energy = (60, 30, 17)[g]*m; s.k_lampa.data.color = lin(("#ffe2a8", "#f6e2a8", "#cfe8a0")[g])[:3]; emis(s.k_klosz, (5, 3.2, 2.2)[g]*m); s.k_boczne.data.energy = (0, 11, 8)[g]*m if s.kl else 0; s.k_boczne.data.color = lin("#ffe2b8" if g < 2 else "#d8f0c0")[:3]; s.k_tyl.data.energy = 0 if s.kl else 7*m
    def otworz(s, u):
        s.drzwi.rotation_euler = (0, 0, 1.62*u); z = u < .02
        for o in s.prog: o.hide_render = not z
        s.szpara.data.energy = (1.5 if z else 0) if not s.kl else 0
    def hol(s, m):  # lampa w przedpokoju 0..1
        s.m_lampa.data.energy = 26*m; s.m_klosz.data.materials[0] = s.m_klosz_on if m > .02 else s.m_klosz_off
        if m > .02: emis(s.m_klosz, 3.2*m)
    def para(s, t, y, u, dx=.31, zbl=0):
        """Prawy tata i ten w garniturze pod drzwiami, przodem do wizjera."""
        for p, x in ((s.tata, -dx), (s.trzeci, dx)):
            p.root.location = (x, y, 0); p.root.rotation_euler = (0, 0, 0); p.usmiech(u, 0); p.patrz(0, -.1); p.glowa.rotation_euler = (0, (.05+.13*zbl)*(1 if x < 0 else -1), 0); p.ramiona[0].rotation_euler = (0, .05, 0); p.ramiona[1].rotation_euler = (0, -.05, 0)
    def stan(s, t):
        u, t0, t1 = ujecie(t); p = (t-t0)/max(.01, t1-t0); d = t-t0; T = s.tata; D = s.drugi; T3 = s.trzeci; C = s.syn; s.kl = u == "lewy" or (u == "wciaga" and p < .45)
        s.noc.data.energy = 11; s.pstryk.rotation_euler[0] = -.12; s.reka.blask.data.energy = .3; s.mrok1.data.energy = s.mrok2.data.energy = 5; s.drz.data.energy = 9; s.fil.data.energy = 0; s.ch_l.data.energy = 3; s.awar.data.energy = s.w_lampa.data.energy = s.w_przod.data.energy = 0
        s.b1.data.energy = s.b2.data.energy = s.b3.data.energy = 0; s.sala.hide_render = True; s.lus.data.energy = s.syn_l.data.energy = 0
        s.reka.root.location = s.palec.location = (0, 0, 5); s.klamka.rotation_euler = s.klamka2.rotation_euler = (0, 0, 0); s.drzwi.location.y = .1; s.otworz(0); s.klatka_sw(1)
        for k, e in zip((-1, 1), s.skrz): e.location.x = -.62+k*.232
        for i, l in enumerate(s.lampki): l.hide_render = (int(t*2)+i) % 4 == 0
        for q in s.stopy: q.location.z = -1
        s.d_tel.scale = (.001,)*3; s.d_blask.data.energy = 0; s.mama.root.location = (40, 90, 0); s.blyski([])
        for i, q in enumerate((T, D, T3, C)): q.mrug(0); q.tors.rotation_euler = (0, 0, 0); q.root.location = (0, 60+5*i, 0); q.root.rotation_euler = (0, 0, 0); q.glowa.rotation_euler = (0, 0, 0); q.patrz(0, -.1); q.ramiona[0].rotation_euler = (0, .06, 0); q.ramiona[1].rotation_euler = (0, -.06, 0)
        l = A("lampa"); m = 0 if t < l or t >= A("puka") else (1 if t > l+.3 else (1 if int((t-l)*FPS) % 3 else .2))
        if Z["hit"][2]-.1 < t < A("puka"): m = .75 if int(t*FPS*.9) % 11 not in (3, 4, 7) else .18
        s.hol(m); jas = m > 0
        if jas: s.mrok1.data.energy = s.mrok2.data.energy = 2; s.drz.data.energy = 3
        def naprzeciw(y=1.95, k=.3, otw=0): D.root.location = (0, y, 0); D.root.rotation_euler = (0, 0, math.pi); D.usmiech(k, otw)
        def syn_st(g, otw=0): C.root.location = (0, -.66, 0); C.usmiech(g, otw); C.glowa.rotation_euler = (.34, 0, 0); C.patrz(0, .35)
        if u == "lewy":
            s.otworz(1); s.klatka_sw(1); r = ss(d/.5); D.root.location = (-.20, -1.22-.06*r, 0); D.root.rotation_euler = (0, 0, math.pi+.10); D.usmiech(.45); D.ramiona[1].rotation_euler = (.9+.5*r, 0, .25); D.ramiona[0].rotation_euler = (0, .05, 0); D.glowa.rotation_euler = (0, .08*r, 0); D.patrz(0, -.05); D.mrug(MR(t, A("mrug")))
            T.root.location = (.42, -.72, 0); T.root.rotation_euler = (0, 0, math.pi-.15); T.usmiech(1); T.glowa.rotation_euler = (0, -.2-.12*p, 0); T.patrz(.1, -.05); s.kam((0, mix(-2.34, -2.2, ss(p)), 1.50), (-.04, 0, 1.55), mix(14.2, 16, ss(p)), t, .007)
        elif u == "wciaga":
            s.otworz(1); q = ss(p*1.05)**.9; y = mix(-1.7, 1.5, q); D.root.location = (.02, y+1.3, 0); D.usmiech(.2); D.ramiona[0].rotation_euler = (-.9, 0, 0); D.tors.rotation_euler = (-.10, 0, .06*math.sin(t*15)); s.klatka_sw(1); T.root.location = (.95, -.75, 0); T.root.rotation_euler = (0, 0, 1.3); T.usmiech(1)
            s.fil.data.energy = 6; s.kam((-.06, y, 1.45+.05*math.sin(t*18)), (.05, y+3, 1.40), 13.5, t, .02, .06*math.sin(t*9)); s.k_boczne.data.energy = 11*(1-q) if s.kl else 0
        elif u == "zamyka":
            c = t-A("trzask"); s.otworz(1-cl((c+.22)/.22)); a = math.pi*(1-ss(d/.28)); cy = 2.35; D.root.location = (.03, mix(1.15, 1.25, p), 0); D.usmiech(mix(.1, .35, ss((t-A("T1"))/.8)), ust(t, "T", 1)*.7); D.patrz(0, -.1); D.tors.rotation_euler = (-.03, 0, 0); D.glowa.rotation_euler = (0, .10*ss((t-A("T1"))/.5), 0); s.para(t, mix(-1.8, -.9, cl((c+.5)/.5)), 1); s.klatka_sw(1, 1); s.fil.data.energy = 5*(not jas)
            s.kam((0, mix(cy, 2.2, ss(p)), 1.5), (math.sin(a)*3, cy-math.cos(a)*3, 1.5), mix(15, 18, ss(p)), t, .03 if 0 < c < .35 else .007)
        elif u == "wizjer1":
            s.para(t, -1.06, mix(.35, .75, ss(p))); s.kam((0, -.02, 1.55), (0, -2, 1.52), 9.2+.7*ss(p), t, .002); s.klatka_sw(1, 1)
        elif u in ("mrugaja", "nauczyli"):
            z = ss(p) if u == "nauczyli" else 0; s.para(t, mix(-.98, -.80, z), .9+.1*z, mix(.30, .27, z), .4+.6*z); s.klatka_sw(1 if d > .25 or u == "nauczyli" else (1 if int(d*FPS) % 3 else .3), 2); k = max(MR(t, x) for x in MRUG2); T.mrug(k); T3.mrug(k); s.kam((0, -.02, 1.55), (0, -2, 1.66), 10.2+1.2*z+.5*p, t, .002)
        elif u == "pytam":
            a = -math.pi*(1-ss(d/.45)); naprzeciw(1.95, .15); D.patrz(0, 0); s.kam((0, .72, 1.5), (math.sin(a)*3, .72+math.cos(a)*3, 1.55), mix(15, 17.5, ss(p)), t, .007); s.fil.data.energy = 3
        elif u == "zabka":
            x = t-B("N7"); mysli = ss(x/.25)*(1-ss((t-A("T2")+.15)/.2)); k = ss((t-A("T2"))/.6); z = ss((t-A("N8"))/2); naprzeciw(1.95-.12*z, mix(.0, .75, k), ust(t, "T", 2)*.7); D.patrz(.8*mysli, .8*mysli); D.glowa.rotation_euler = (0, -.16*mysli+.08*k, 0); D.mrug(max(MR(t, A("N7")+.6), MR(t, A("N8")+.5)))
            s.kam((0, .72, 1.5), (0, 3.5, 1.62), mix(17.5, 20.5, ss(p)), t, .005); s.fil.data.energy = 3
        elif u == "drapie":
            q = 1-ss(d/.35); a = math.pi*q*.8; x = t-Z["hit"][1]; j = math.sin(t*41)*math.exp(-max(0, x)*2.5); s.drzwi.location.y = .1-.008*abs(j); s.klamka.rotation_euler[1] = -.5*ss((t-A("T3"))/.6)*(1-ss((t-B("T3")-.1)/.2)); s.stopy_ust(1)
            s.kam((.04, mix(1.15, .85, ss(p)), 1.42), (.10+math.sin(a)*2, 1.1-math.cos(a)*2, 1.28), mix(14, 17, ss(p)), t, .008); s.szpara.data.energy = 3
        elif u == "sms5":
            naprzeciw(1.9, .6); s.kam((0, .72, 1.47), (0, 3, 1.35), 15.5, t); s.tel(.55+.45*ss(d/.28), "sms4b.png" if t < Z["sms"][0] else "sms5.png", t); s.d_tel.scale = (1, 1, 1)
        elif u in ("lustro", "ja"):
            D.root.location = (.34, .74, 0); D.root.rotation_euler = (0, 0, math.pi/2); s.lus.data.energy = 7; D.ramiona[1].rotation_euler = (1.02, 0, .5); s.d_tel.scale = (1, 1, 1); s.d_tel.rotation_euler = (-.77, 0, 0); s.d_ek(2.2); s.d_blask.data.energy = .6
            D.usmiech(1 if u == "ja" else mix(.3, 1, ss((p-.35)/.4))); D.patrz(.25 if u == "lustro" else .7, 0); D.glowa.rotation_euler = (0, .12*p, 0); s.fil.data.energy = 0
            if u == "lustro": w = ss(d/.4); v = ss((t-A("N10")-1.3)/1.1); s.kam((mix(.10, .40, w), 1.36, 1.50), (mix(.6, -.8, w), mix(3.4, mix(.98, 1.22, v), w), 1.50), mix(15, 17, w), t, .006)
            else: s.kam((mix(.40, .22, ss(p)), 1.36, 1.50), (-.8, mix(1.22, 1.30, ss(p)), 1.50), mix(17, 20, ss(p)), t, .005)
        elif u == "obrot":
            w = ss(d/.4); k = ss((t-A("T4"))/2.2); D.root.location = (.05, mix(.52, .60, k), 0); D.usmiech(-.05, ust(t, "T", 4)*.7); D.patrz(0, 0); D.glowa.rotation_euler = (0, .22*k, 0); D.mrug(max(MR(t, A("T4")-.3), MR(t, B("T4")+.25))); s.kam((mix(.22, .08, w), 1.42, 1.52), (mix(-3, .05, w), mix(1.36, -1.6, w), 1.62), mix(16, 19, k), t, .005); s.fil.data.energy = 4; s.fil.data.color = lin("#ffe0b8")[:3]
        elif u == "puka":
            s.fil.data.color = lin("#9db8ff")[:3]; w = ss(d/.3); v = ss((t-A("N12"))/1.2); j = max([math.exp(-((d-b)/.05)**2) for b in (.25, .62, 1.0)]); s.drzwi.location.y = .1-.006*j; s.stopy_ust(1); s.szpara.data.energy = 4; s.kam((.0, mix(1.25, .95, ss(p)), 1.42), (.03, .1, mix(1.35, .62, v)), 14.5, t, .007)
            s.noc.data.energy = 30; s.drz.data.energy = 16
        elif u in ("wizjer2", "syn", "final"):
            s.para(t, -2.15, 1, .62); T.root.rotation_euler = (0, 0, -.2); T3.root.rotation_euler = (0, 0, .2); s.klatka_sw(.6, 2); s.syn_l.data.energy = 5
            if u == "wizjer2": v = ss((t-A("N13")-.15)/.9); syn_st(0); C.glowa.rotation_euler = (mix(-.35, .34, ss((t-Z["hit"][3]+.25)/.3)), 0, 0); s.kam((0, -.02, 1.55), (0, -2, mix(1.55, .40, v)), mix(9.2, 12.5, v), t, .002)
            if u == "syn": syn_st(-.05, ust(t, "S", 1)*.8); C.mrug(MR(t, A("S1")+.35)); s.kam((0, -.02, 1.55), (0, -2, .40), mix(12.5, 13.6, ss(p)), t, .002)
            if u == "final": k = ss((p-.15)/.6); syn_st(k); C.mrug(MR(t, B("N16")-.45)); C.glowa.rotation_euler = (.34, .28*k, 0); s.kam((0, -.02, 1.55), (0, -2, .42), mix(12.3, 15, ss(p)), t, .002)
        elif u == "A":
            s.noc.data.energy = 40; s.drz.data.energy = 22; s.kam((.16, .62, 1.30), (.33, .1, 1.14), 15, t, .006); s.stopy_ust(1); s.palec.location = mix((.2, -.3, -.3), (.015, -.07, -.36), ss(d/.35)); s.klamka.rotation_euler[1] = -.25*ss((t-A("N14")-.45)/.4)
        elif u == "B":
            naprzeciw(mix(1.95, 1.8, ss(p)), .4); D.glowa.rotation_euler = (0, .10, 0); D.patrz(0, -.1); s.fil.data.energy = 7; q = ss(d/.3); a = -math.pi*(1-q)*.7; s.kam((0, .80, 1.47), (math.sin(a)*3, .80+math.cos(a)*3, 1.58), 17, t, .008); s.blyski([(d-.15, 1700, "#86b8ff", 2)])
        elif u in ("odwrot", "cios"):
            q = p if u == "cios" else 0; a = -math.pi*(1-ss(d/.35)) if u == "odwrot" else 0; D.root.location = (0, mix(1.62, 1.28, q), 0); D.root.rotation_euler = (0, 0, math.pi); D.usmiech(1, .9*q); D.patrz(0, 0); D.glowa.rotation_euler = (0, .25+.15*q, 0); D.ramiona[0].rotation_euler = (.5+1.1*q, 0, .2*q); D.ramiona[1].rotation_euler = (.5+1.1*q, 0, -.2*q); s.fil.data.energy = 9
            s.kam((0, .72, 1.48), (math.sin(a)*3, .72+math.cos(a)*3, 1.68), mix(17, 20, ss(d/.9)), t, .01 if u == "odwrot" else .03); s.blyski([(d-.32, 2400, "#ff5a5a", 1)] if u == "odwrot" else [(t-Z["obrot"][1]-.32, 2400, "#ff5a5a", 1)])
        else: s.kam((0, 50, -50), (0, 60, -50), 16, t)
    def d_ek(s, e): emis(s.d_ekran, e)
    def stopy_ust(s, jest, dx=0):
        for q, x in zip(s.stopy, (-.16, .13)): q.location = (x+dx, .165, .006 if jest else -1)
    def dodaj(s):
        cz = mat("#050505", 1); s.stopy = [box((.2, .025, .03), (0, 0, -1), cz, 0) for _ in range(2)]
        e = empty((0, 0, 5), s.cam); S = mat("#efbd98", .5, sheen=.2); Bl = mat("#6b7078", .95, bump=1, bscale=140, sheen=.5); s.palec = e
        box((.1, .075, .13), (-.028, -.022, .12), S, .03, e, seg=5)
        for i in range(4): box((.026, .034, .08), (.012-i*.026, -.012, .045), S, .012, e, seg=5)
        box((.035, .03, .1), (.032, -.03, .1), S, .013, e, rot=(0, .3, 0), seg=5); box((.1, .08, .42), (-.03, -.03, .37), Bl, .036, e, seg=5)
        s.syn_l = light("AREA", (.12, -.14, 1.75), 0, "#e9f0c8", .25, (math.radians(-50), 0, 0)); s.lus = light("AREA", (-.55, .95, 2.05), 0, "#ffd9a8", .4, (0, math.radians(-50), 0)); s.mrok1 = light("AREA", (0, 1.7, 2.35), 5, "#5f86d8", 1.0); s.mrok2 = light("AREA", (0, 4.2, 2.35), 5, "#5f86d8", 1.0); s.drz = light("AREA", (0, 1.9, 2.1), 9, "#6f93e0", .7, (math.radians(-60), 0, 0)); s.fil = light("AREA", (0, .5, 1.0), 0, "#9db8ff", .5, (math.radians(105), 0, 0))
        for l in (s.lus, s.mrok1, s.mrok2, s.drz, s.fil): l.visible_glossy = False

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--klatki"); a.add_argument("--czesc"); a.add_argument("--zakres"); a.add_argument("--proba", action="store_true"); a.add_argument("--uj"); a.add_argument("--co", type=int); a.add_argument("--skala", type=int, default=100); a.add_argument("--probki", type=int); a.add_argument("--out", default="/tmp/kl"); a = a.parse_args()
    w = Film(); w.dodaj(); r = w.sc.render; r.resolution_percentage = a.skala; r.image_settings.file_format = "PNG"; r.image_settings.compression = 30; os.makedirs(a.out, exist_ok=True)
    if a.probki: w.sc.cycles.samples = a.probki
    if a.klatki: K = [int(float(x)) for x in a.klatki.split(",")]
    elif a.proba or a.uj: K = [int((u[1]+.72*((UJ+[("", A("koniec"))])[i+1][1]-u[1]))*FPS) for i, u in enumerate(UJ[:-1]) if not a.uj or u[0] in a.uj.split(",")]
    elif a.co: K = list(range(0, N, a.co)); K = [k for j, k in enumerate(K) if not a.czesc or j % int(a.czesc.split("/")[1]) == int(a.czesc.split("/")[0])]
    else: i, n = map(int, a.czesc.split("/")); X = [k for z in a.zakres.split(",") for k in range(int(z.split("-")[0]), int(z.split("-")[1])+1)] if a.zakres else range(N); K = [k for k in X if k % n == i]
    for f in K:
        p = f"{a.out}/{f:05d}.png"
        if os.path.exists(p): continue
        q = time(); w.stan(f/FPS); w.sc.cycles.seed = f; r.filepath = p; bpy.ops.render.render(write_still=True); print("klatka", f, ujecie(f/FPS)[0], round(time()-q, 1), flush=True)
