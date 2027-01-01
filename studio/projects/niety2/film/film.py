"""Ujęcia części 2. usage: python film.py --klatki 0,10 | --czesc 3/20 [--skala 100] [--zakres a-b] [--out dir] | --wideo (obraz rozmowy na telefon) | --proba (klatka z każdego ujęcia)"""
import os, json, argparse
from scena2 import *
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
TR = A("N7")+.35  # trzask drzwi
UJ = [("drzwi", 0), ("zamna", A("N2")-.08), ("zamek", A("N3")-.2), ("otwiera", A("otw")), ("gasnieusmiech", A("N4")-.05), ("obrot", A("obrot")), ("drugi", A("T2")-.1), ("bieg", A("N6")-.05), ("trzask", A("N7")-.1), ("trzyma", TR+.9), ("usmiecha", A("T3")-.1),
      ("dzwoni", A("dzwonek")-.1), ("mama", A("odbior")), ("bal", Z["hit"][1]), ("kto", A("glitch")), ("sms4", Z["sms"][0]-.3), ("patrzy", A("patrzy")), ("polnoc", A("N12")-.1), ("ciemno", A("gasnie")), ("obok", A("zapala")), ("oczy", A("N14")-.08),
      ("A", A("N15")-.06), ("B", A("N16")-.08), ("final", A("N17")-.06), ("winda", Z["obrot"][1]), ("cios", A("cios")), ("czern", A("cios")+.25)]
def ujecie(t):
    r = UJ[0]
    for i, u in enumerate(UJ):
        if u[1] <= t+1e-6: r = (u[0], u[1], UJ[i+1][1] if i+1 < len(UJ) else A("koniec"))
    return r
MR = lambda t, t0: (lambda k: 1 if k in (0, 5) else 2 if 0 < k < 5 else 0)(int(round((t-t0)*FPS)))  # jedno mrugnięcie: 6 klatek
def ek(nazwa): return str(TU/"ekrany"/nazwa)
def emis(o, e): o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e

class Film(Swiat2):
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
    def klatka_sw(s, m):  # światło na klatce 0..1
        g = s.noc_kl; s.k_lampa.data.energy = (60, 30, 17)[g]*m; s.k_lampa.data.color = lin(("#ffe2a8", "#f6e2a8", "#cfe8a0")[g])[:3]; emis(s.k_klosz, (5, 3.2, 2.2)[g]*m); s.k_boczne.data.energy = (0, 11, 8)[g]*m if s.kl else 0; s.k_boczne.data.color = lin("#ffe2b8" if g < 2 else "#d8f0c0")[:3]; s.k_tyl.data.energy = 0 if s.kl else 7*m
    def otworz(s, u):
        s.drzwi.rotation_euler = (0, 0, 1.62*u); z = u < .02
        for o in s.prog: o.hide_render = not z
        s.szpara.data.energy = (1.5 if z else 0) if not s.kl else 0
    def dwaj(s, t, y, u1, u2, dx=.33):
        """Obaj obok siebie przodem do widza; lewy (na ekranie) to ten z mieszkania."""
        for p, x, u in ((s.drugi, -dx, u1), (s.tata, dx, u2)):
            p.root.location = (x, y, 0); p.root.rotation_euler = (0, 0, math.pi+(.12 if x < 0 else -.12)); p.usmiech(*u); p.patrz(0, -.05); p.glowa.rotation_euler = (0, 0, 0); p.ramiona[0].rotation_euler = (0, .05, 0); p.ramiona[1].rotation_euler = (0, -.05, 0)
    def sala_st(s, t, h):
        """h: 0 mama na pierwszym planie, 1 zbliżenie trzeciego taty"""
        X = 40; s.mama.root.location = (X+.11, .66, 0); s.trzeci.root.location = (X-.45, mix(1.8, .98, h), 0)
        for p in (s.mama, s.trzeci): p.root.rotation_euler = (0, 0, math.pi)
        s.mama.tors.rotation_euler = (0, .05*math.sin(t*5), -.1); s.mama.glowa.rotation_euler = (0, .08*math.sin(t*5+1), 0); s.mama.ramiona[1].rotation_euler = (0, -.1, 0); s.mama.ramiona[0].rotation_euler = (1.35, .1, .15)
        s.trzeci.usmiech(.75+.25*h, 0); s.trzeci.patrz(0, 0); s.trzeci.glowa.rotation_euler = (0, .12+.18*h, 0)
        for q, x, i in s.tlum: q.location.x = x+.10*math.sin(t*5+i*2); q.location.z = .07*abs(math.sin(t*5+i)); q.rotation_euler[2] = .5*math.sin(t*2.5+i)
        c = math.sin(t*3.1); s.b2.data.energy = 180+110*c; s.b3.data.energy = 180-110*c; s.b1.data.energy = 45
    def stan(s, t):
        u, t0, t1 = ujecie(t); p = (t-t0)/max(.01, t1-t0); T = s.tata; D = s.drugi; d = t-t0; W = "trzyma" ; s.kl = t >= A("N6")+.3 and u not in ("bal", "kto"); s.noc_kl = 0 if not s.kl else 1 if t < A("zapala") else 2
        s.m_lampa.data.energy = 0; s.m_klosz.data.materials[0] = s.m_klosz_off; s.noc.data.energy = 11; s.pstryk.rotation_euler[0] = -.12; s.reka.blask.data.energy = .3 if not s.kl else .08
        s.mrok1.data.energy = s.mrok2.data.energy = 5; s.drz.data.energy = 9; s.fil.data.energy = 0; s.ch_l.data.energy = 3; s.awar.data.energy = 0; s.w_lampa.data.energy = 0; s.w_przod.data.energy = 0
        s.b1.data.energy = s.b2.data.energy = s.b3.data.energy = 0
        s.reka.root.location = s.palec.location = (0, 0, 5); s.klamka.rotation_euler = s.klamka2.rotation_euler = (0, 0, 0); s.drzwi.location.y = .1; s.otworz(0); s.klatka_sw(1)
        for k, e in zip((-1, 1), s.skrz): e.location.x = -.62+k*.232
        for i, l in enumerate(s.lampki): l.hide_render = (int(t*2)+i) % 4 == 0
        for q in s.stopy: q.location.z = -1
        s.d_tel.scale = (1, 1, 1) if not s.kl else (.001,)*3
        for q in (T, D): q.mrug(0); q.tors.rotation_euler = (0, 0, 0); q.root.location = (0, 60, 0); q.root.rotation_euler = (0, 0, 0)
        s.trzeci.mrug(0); s.mama.mrug(0); s.trzeci.root.location = (0, 90, 0); s.mama.root.location = (40, 90, 0); s.blyski([])
        T.glowa.rotation_euler = (0, 0, 0); T.patrz(0, -.25); T.usmiech(.5); T.ramiona[0].rotation_euler = (0, .06, 0); T.ramiona[1].rotation_euler = (0, -.06, 0)
        def w_drzwiach(k, otw=0): T.root.location = (0, -.42, 0); T.usmiech(k, otw)
        def trzymaj(uk, otw=0, glowa=0, szarp=1):
            T.root.location = (-.07, -.47, 0); T.root.rotation_euler = (0, 0, math.pi+.10); T.glowa.rotation_euler = (0, .06*glowa, mix(.75, -.10, glowa)); T.usmiech(uk, otw); T.patrz(0, -.05)
            j = szarp*(.5+.5*math.sin(t*3.1))*math.sin(t*47); T.ramiona[0].rotation_euler = (-.98+.03*j, 0, .0); T.tors.rotation_euler = (.03*j, 0, .02*j); s.klamka2.rotation_euler[1] = -.35*abs(j); s.drzwi.location.y = .1-.008*abs(j)
        KL = (-.05, -2.5, 1.45)
        if u == "drzwi":
            k = max([math.exp(-((t-b)/.075)**2) for b in (.05, .5, .86, 1.26)]); s.kam((0, -.02, 1.55), (0, -2, 1.44), 9.2+1.6*ss(p), t, .002); T.root.location = (0, -.96+.02*k, 0); T.ramiona[1].rotation_euler = (1.95+.32*k, 0, -.35); T.tors.rotation_euler = (-.03*k, 0, 0); T.usmiech(.55+.45*ss(p)); T.glowa.rotation_euler = (0, .16*ss(p), 0); T.patrz(0, -.1)
        elif u == "zamna":
            q = 1-ss(d/.28); a = math.pi*q*.6; s.kam((0, .85, 1.45), (math.sin(a)*3, .85+math.cos(a)*3, 1.40), 15.5+2*p, t, .01); D.root.location = (0, 2.55, 0); s.druga(t, 1); s.fil.data.energy = 6; s.d_blask.data.energy = 1.2; s.d_ek(2.2); s.blyski([(d-.12, 1900, "#ff6a5a", 0)])
        elif u == "zamek":
            s.kam((.16, .62, 1.30), (.33, .1, 1.14), 15, t, .006); s.stopy_ust(1); s.palec.location = mix((.2, -.3, -.3), (.015, -.07, -.36), ss(d/.35)); s.klamka.rotation_euler[1] = -.55*ss((t-A("N3")-.25)/.25)
        elif u == "otwiera":
            s.otworz(1-(1-cl(d/.95))**2.2); s.kam((.05, mix(.98, 1.12, ss(p)), 1.48), (0, -1, 1.45), 14.5, t, .007); w_drzwiach(.95); s.fil.data.energy = 0; s.k_lampa.data.energy = 60
        elif u == "gasnieusmiech":
            s.otworz(1); q = ss((t-A("N4")-.25)/.9); w_drzwiach(mix(.95, -.05, q), ust(t, "T", 1)*.8); T.patrz(-.5*ss((t-B("N4"))/.3), .1*ss((t-B("N4"))/.3)); s.kam((.02, mix(1.0, .62, ss(p)), 1.53), (0, -1, 1.60), mix(15.5, 19, ss(p)), t, .005); T.glowa.rotation_euler = (0, .10*ss((t-A("T1"))/.5), 0)
        elif u == "obrot":
            s.otworz(1); a = -math.pi*(1-ss(d/.42)); s.kam((0, .80, 1.47), (math.sin(a)*3, .80+math.cos(a)*3, 1.50), mix(15.5, 19, ss((d-.5)/1.5)), t, .012); D.root.location = (0, 1.95, 0); s.druga(t, 1); s.d_blask.data.energy = 1.2; s.d_ek(2.2); s.fil.data.energy = 7; s.blyski([(t-Z["hit"][0], 2400, "#ff5a5a", 1), (t-Z["hit"][0]-1.2, 1500, "#86b8ff", 2)]); w_drzwiach(-.05)
        elif u == "drugi":
            s.otworz(1); D.root.location = (0, mix(1.95, 1.62, ss(p)), 0); s.druga(t, .9); D.usmiech(.95, ust(t, "T", 2)*.8); D.glowa.rotation_euler = (0, .12+.18*ss(p), 0); s.d_blask.data.energy = 1.2; s.d_ek(2.2); s.fil.data.energy = 7; s.kam((0, .80, 1.47), (0, 4, 1.72), 20, t, .008); s.blyski([(d-.3, 1500, "#ffb070", 0)])
        elif u == "bieg":
            s.otworz(1); q = ss(p)**.9; T.root.location = (.95, -.75, 0); T.root.rotation_euler = (0, 0, 1.2); T.usmiech(0); s.klatka_sw(1); s.kam((0, mix(.8, -1.9, q), 1.45+.045*math.sin(t*19)), (mix(0, -.25, q), -4, mix(1.1, 1.35, q)), 13.5, t, .02, .05*math.sin(t*9.5)); s.k_boczne.data.energy = 0
        elif u == "trzask":
            c = t-TR; s.otworz(1-cl((c+.16)/.16)); trzymaj(-.05, 0, 0, 1 if c > .25 else 0); D.root.location = (0, mix(1.9, .9, cl((c+.5)/.5)), 0); D.root.rotation_euler = (0, 0, math.pi); D.usmiech(1); D.patrz(0, 0); s.fil.data.energy = 7
            if c < -.1: T.ramiona[0].rotation_euler = (1.2, 0, -.2)
            a = math.pi*(1-ss(d/.3)); s.kam((-.05, mix(-1.9, -2.4, ss(d/.5)), 1.45), (math.sin(a)*3, -2.4+math.cos(a)*3, 1.25), 14.5, t, .012 if c < 0 or c > .4 else .03)
        elif u == "trzyma":
            trzymaj(-.05, 0, .15*ss(p)); s.kam(mix((.62, -1.62, 1.36), (.52, -1.42, 1.34), p), (.14, -.2, 1.22), 15, t, .009)
        elif u == "usmiecha":
            g = ss((t-A("T3"))/.5); k = ss((t-B("T3")+.2)/.8); trzymaj(mix(-.05, 1, k), ust(t, "T", 3)*.7, g, 1-.7*k); s.kam(mix((.25, -1.6, 1.44), (-.02, -1.32, 1.5), ss(p)), (0, -.3, 1.52), mix(15, 20, ss(p)), t, .006)
        elif u == "dzwoni":
            trzymaj(1, 0, 1, .3); s.kam(KL, (0, 0, 1.25), 15.5, t, .012 if d < .5 else .007); s.tel(.4+.6*ss(d/.3), "wideo_dzwoni.png", t)
        elif u == "mama":
            trzymaj(1, 0, 1, .3); k = min(WN-1, int((t-A("odbior"))*12)); s.kam(KL, (0, 0, 1.25), mix(15.5, 17, p), t); s.tel(1, f"wideo/{k:03d}.jpg", t)
        elif u in ("bal", "kto"):
            h = 1; s.sala_st(t, 1); X = 40; s.mama.root.location = (X, 90, 0); q = 1-math.exp(-d*16) if u == "bal" else 1; e = ss((t-A("glitch"))/3)
            s.trzeci.root.location = (X+mix(.15, 0, q), mix(1.1, .60, q)-.07*e, 0); s.trzeci.glowa.rotation_euler = (0, mix(.5, .22, q)+.16*e, 0); s.trzeci.usmiech(1, .12*(u == "kto")*ss((t-A("N10"))/.3)); s.kam((X, -.1, 1.5), (X, 2, 1.63), 15.5, t, .02 if u == "bal" and d < .4 else .003); s.b1.data.energy = 16
        elif u == "sms4":
            trzymaj(1, 0, 1, .3); s.kam(KL, (0, 0, 1.25), 15.5, t); s.tel(.75+.25*ss(d/.25), "sms3b.png" if t < Z["sms"][0] else "sms4.png", t)
        elif u == "patrzy":
            trzymaj(1, 0, 1, .15); s.kam((-.06, mix(-1.5, -1.25, ss(p)), 1.5), (.0, -.3, 1.60), mix(18, 23, ss(p)), t, .004)
        elif u == "polnoc":
            trzymaj(1, 0, 1, 0); s.kam((-.05, -2.3, 1.45), (0, 0, 1.3), 15, t, .006); x = t-t0; m = 1 if x < .5 else (.25 if int(t*FPS) % 7 in (2, 3) else 1); s.klatka_sw(m)
        elif u == "ciemno":
            s.klatka_sw(0); s.k_tyl.data.energy = 0; x = t-A("kroki"); k = ss((x+.1)/.9); s.otworz(.75*k); s.awar.data.energy = 5*(1 if int(t*2.2) % 2 == 0 else .35); s.fil.data.energy = 0; s.noc.data.energy = 60; s.mrok1.data.energy = 30; s.mrok2.data.energy = 45; s.blyski([(x-.5, 2200, "#7fb0ff", 0), (x-1.5, 2400, "#ff6a5a", 2)])
            T.root.location = (mix(.1, .75, ss(x/1.2)), -.7, 0); T.root.rotation_euler = (0, 0, math.pi); T.usmiech(1); D.root.location = (0, mix(1.9, .1, cl((x-.3)/1.8)), 0); D.root.rotation_euler = (0, 0, math.pi); D.usmiech(1); D.patrz(0, 0); s.kam((-.05, -2.35, 1.45), (0, 0, 1.3), 15, t, .009)
        elif u == "obok":
            k = cl(d/.12); m = 1 if d > .3 else (1 if int(d*FPS) % 3 else .2); s.otworz(1); s.klatka_sw(m); v = ust(t, "T", 4)*.7; s.dwaj(t, -1.12, (.6, v), (.6, v)); s.kam((0, mix(-2.42, -2.3, ss(p)), 1.46), (0, 0, 1.46), 14.5, t, .006 if d > .3 else .025)
        elif u in ("oczy", "A", "B", "final"):
            s.otworz(1); y = -1.25; L = R = (.6, 0); pan = 0; f = 15
            if u == "oczy": f = mix(14.2, 15.6, ss(p))
            s.dwaj(t, y, L, R, .285)
            if u == "oczy": D.mrug(MR(t, A("mrug")))
            if u == "A": pan = -.20*ss(d/.3); D.glowa.rotation_euler[1] = .22*ss(d/.4); D.usmiech(.6+.3*ss(d/.4)); f = 15.6
            if u == "B": pan = mix(-.20, .20, ss(d/.35)); T.glowa.rotation_euler[1] = -.22*ss(d/.4); T.usmiech(.6+.3*ss(d/.4)); f = 15.6
            if u == "final": pan = mix(.20, 0, ss(d/.35)); k = ss(p*1.1); D.usmiech(.6+.4*k); T.usmiech(.6+.4*k); D.root.location.y = T.root.location.y = y-.06*k; D.glowa.rotation_euler[1] = .2*k; T.glowa.rotation_euler[1] = -.2*k; f = 15
            s.kam((pan*.5, -2.16, 1.52), (pan*1.6, 0, 1.60), f, t, .005)
        elif u in ("winda", "cios"):
            s.otworz(1); s.klatka_sw(.45); s.k_boczne.data.energy = 0; a = -math.pi*(1-ss(d/.45)) if u == "winda" else 0; x = t-A("drzwiw"); k = ss(x/1.0); q = p if u == "cios" else 0
            for z, e in zip((-1, 1), s.skrz): e.location.x = -.62+z*(.232+.42*k)
            s.w_lampa.data.energy = 26; s.w_przod.data.energy = 9*k; c = (-.42, -2.05, 1.46); fx, fy = -.2*math.cos(a)+math.sin(a)*3, -3*math.cos(a)
            T3 = s.trzeci; T3.root.location = (-.62+.05*q, mix(mix(-4.25, -3.95, ss((x-.5)/1)), -2.62, q), 0); T3.root.rotation_euler = (0, 0, 0); T3.usmiech(1, .9*q); T3.patrz(0, 0); T3.glowa.rotation_euler = (0, .2+.2*ss((x-.9)/.5), 0)
            T3.ramiona[0].rotation_euler = (1.4*q, 0, .3*q); T3.ramiona[1].rotation_euler = (1.4*q, 0, -.3*q); s.dwaj(t, -1.25, (1, 0), (1, 0), .3); s.kam(c, (c[0]+fx, c[1]+fy, 1.42), mix(15, 17, k), t, .01 if u == "winda" else .03)
            if u == "cios": s.k_boczne.data.energy = 0; s.w_przod.data.energy = 14
        else: s.kam((0, 50, -50), (0, 60, -50), 16, t)
    def d_ek(s, e): emis(s.d_ekran, e)
    def druga(s, t, k, pokaz=0):
        D = s.drugi; D.root.rotation_euler[2] = math.pi; D.usmiech(k); D.patrz(0, -.1); D.glowa.rotation_euler = (0, .12, 0); D.ramiona[1].rotation_euler = (1.02, 0, .5); D.ramiona[0].rotation_euler = (0, .06, 0); s.d_tel.rotation_euler = (-.77, 0, 0)
    def stopy_ust(s, jest, dx=0):
        for q, x in zip(s.stopy, (-.16, .13)): q.location = (x+dx, .165, .006 if jest else -1)
    def dodaj(s):
        cz = mat("#050505", 1); s.stopy = [box((.2, .025, .03), (0, 0, -1), cz, 0) for _ in range(2)]
        e = empty((0, 0, 5), s.cam); S = mat("#efbd98", .5, sheen=.2); Bl = mat("#6b7078", .95, bump=1, bscale=140, sheen=.5); s.palec = e
        box((.1, .075, .13), (-.028, -.022, .12), S, .03, e, seg=5)
        for i in range(4): box((.026, .034, .08), (.012-i*.026, -.012, .045), S, .012, e, seg=5)
        box((.035, .03, .1), (.032, -.03, .1), S, .013, e, rot=(0, .3, 0), seg=5); box((.1, .08, .42), (-.03, -.03, .37), Bl, .036, e, seg=5)
        s.mrok1 = light("AREA", (0, 1.7, 2.35), 5, "#5f86d8", 1.0); s.mrok2 = light("AREA", (0, 4.2, 2.35), 5, "#5f86d8", 1.0); s.drz = light("AREA", (0, 1.9, 2.1), 9, "#6f93e0", .7, (math.radians(-60), 0, 0)); s.fil = light("AREA", (0, .5, 1.0), 0, "#9db8ff", .5, (math.radians(105), 0, 0))
WN = int((Z["hit"][1]-A("odbior"))*12)+1

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--klatki"); a.add_argument("--czesc"); a.add_argument("--zakres"); a.add_argument("--wideo", action="store_true"); a.add_argument("--proba", action="store_true"); a.add_argument("--co", type=int); a.add_argument("--skala", type=int, default=100); a.add_argument("--probki", type=int); a.add_argument("--out", default="/tmp/kl"); a = a.parse_args()
    w = Film(); w.dodaj(); r = w.sc.render; r.resolution_percentage = a.skala; r.image_settings.file_format = "PNG"; r.image_settings.compression = 30; os.makedirs(a.out, exist_ok=True)
    if a.probki: w.sc.cycles.samples = a.probki
    if a.wideo:
        import ekrany2; (TU/"ekrany/wideo").mkdir(exist_ok=True); r.resolution_x, r.resolution_y, r.resolution_percentage = 365, 785, 100; w.kl = 0; w.stan(Z["hit"][1]+.1); lat = Z["hit"][1]-A("odbior")
        for k in range(a.co or 0, WN, 3 if a.co is not None else 1):
            t = A("odbior")+k/12; h = ss((t-A("M1")-3.0)/max(.5, lat-3.2)); w.sala_st(t, .75*h); w.mama.usmiech(.75, ust(t, "M", 1)*.8); w.mama.mrug(2 if k % 31 in (14, 15) else 0); w.mama.patrz(0, 0); w.mama.root.location.x += .07*h
            w.kam((40, -.12, 1.5), (40, 2, 1.5), 15, t, .010); r.filepath = f"{a.out}/w{k:03d}.png"; bpy.ops.render.render(write_still=True); ekrany2.wideo(r.filepath, TU/f"ekrany/wideo/{k:03d}.jpg")
        sys.exit()
    if a.klatki: K = [int(float(x)) for x in a.klatki.split(",")]
    elif a.proba: K = [int((u[1]+.72*((UJ+[("", A("koniec"))])[i+1][1]-u[1]))*FPS) for i, u in enumerate(UJ[:-1])]
    elif a.co: K = list(range(0, N, a.co))
    else: i, n = map(int, a.czesc.split("/")); X = [k for z in a.zakres.split(",") for k in range(int(z.split("-")[0]), int(z.split("-")[1])+1)] if a.zakres else range(N); K = [k for k in X if k % n == i]
    for f in K:
        p = f"{a.out}/{f:05d}.png"
        if os.path.exists(p): continue
        q = time(); w.stan(f/FPS); w.sc.cycles.seed = f; r.filepath = p; bpy.ops.render.render(write_still=True); print("klatka", f, ujecie(f/FPS)[0], round(time()-q, 1), flush=True)
