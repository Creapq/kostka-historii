"""Ujęcia filmu „Na tym banknocie jest błąd”. usage: python film.py --klatki 0,10,20 | --czesc 3/20 [--skala 100] [--zakres a-b,c-d] [--out dir]"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scena import *
from time import time
O = json.load(open(HERE/"os.json")); FPS = O["fps"]; N = O["n"]; Z = O["Z"]; G = {g["n"]: g for g in O["glosy"]}
A = lambda n: Z[str(n)][0]
B = lambda n: Z[str(n)][1]
S = lambda n, i: G[n]["slowa"][i]["t"]
cl = lambda x: max(0., min(1., x))
ss = lambda x: (lambda u: u*u*(3-2*u))(cl(x))
out = lambda x: 1-(1-cl(x))**3
mix = lambda a, b, u: tuple(p+(q-p)*u for p, q in zip(a, b)) if isinstance(a, tuple) else a+(b-a)*u
def drg(t, a=1): return a*(math.sin(t*1.7)+.5*math.sin(t*3.9+1)), a*(math.sin(t*2.1+2)+.5*math.sin(t*4.7))
def odbij(x, h=1):
    """spadek z odbiciem: x czas od puszczenia (s), zwraca wysokość 1..0"""
    g = 9; t1 = (2*h/g)**.5
    if x < 0: return h
    if x < t1: return h-g*x*x/2
    x -= t1; t2 = t1*.7
    if x < t2: return g/2*x*(t2-x)*.9
    return 0
GONG = B(8)+.12; ZERA = [S(9, 6)+.02, S(9, 7)-.02, S(9, 8)-.02, S(9, 8)+.42]; WYPAD = S(14, 9); KOLKO = S(18, 1)+.05; LITERA = A(19)+.1; MLOT = S(20, 6)-.05; KRATA = S(15, 3)
UJ = [("orzel", 0), ("caly", S(1, 4)-.1), ("sejm0", A(2)+1.9), ("caly2", A(3)-.05), ("kal94", B(3)+.12), ("pokoj", S(4, 2)-.05), ("tata", A(5)-.1), ("odcinek", S(5, 2)-.15), ("jajko", A(6)-.1), ("cukier", S(6, 3)-.05), ("milion", A(7)-.1), ("smutek", S(7, 4)-.05),
      ("zegar", A(8)-.12), ("polnoc", GONG+.9), ("piec", A(9)-.12), ("cena", S(9, 3)-.05), ("zera", S(9, 6)-.35), ("sen", A(10)-.1), ("rano", S(10, 4)-.05), ("kartki", A(11)-.1), ("spokoj", A(12)-.08), ("grosz", S(12, 5)-.08), ("bank", A(13)-.08),
      ("szuflada", A(14)-.05), ("krata", A(15)-.08), ("znowu", A(16)-.45), ("czytaj", A(17)-.08), ("napis", A(18)-.15), ("litera", A(19)-.08), ("aukcja", A(20)-.1), ("babcia", A(21)-.1), ("zajrzyj", S(21, 6)-.08), ("final", A(22)-.1)]
def ujecie(t):
    r = None
    for i, u in enumerate(UJ):
        if u[1] <= t+1e-6 or r is None: r = (u[0], u[1], UJ[i+1][1] if i+1 < len(UJ) else Z["koniec"][0])
    return r
def usta(t):  # postacie milczą, mówi lektor
    return 0
class Film(Swiat):
    def kam(s, loc, look, f, t=0, a=.004, ostr=None, fs=5.6, roll=0):
        dx, dy = drg(t, a); loc = Vector(loc)+Vector((dx*.6, 0, dy*.6)); look = Vector(look)+Vector((dx*.3, 0, dy*.3)); s.cd.lens = f; s.cam.location = loc
        q = (look-loc).to_track_quat("-Z", "Y"); s.cam.rotation_mode = "QUATERNION"; s.cam.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion(); s.cd.dof.focus_distance = ostr or (look-loc).length; s.cd.dof.aperture_fstop = fs
    def noc(s, on=1, k=1):
        s.lampa.data.energy = 26*k if on else 6; s.wyp.data.energy = 12*k if on else 26; s.wyp.data.color = lin("#ffe3c0" if on else "#dce9ff")[:3]; s.tv_l.data.energy = 6 if on else 0; s.tv.hide_render = not on; s.szyba.hide_render = not on; s.szyba_d.hide_render = bool(on); s.dzien.data.energy = 0 if on else 60
        for o in s.okna: o.hide_render = not on
        s.niebo.inputs[1].default_value = .05*k if on else .35
    def ognie_(s, lista):
        e = 0
        for o in s.ognie: o.scale = (.001,)*3
        for w, m, k, i in lista:
            if 0 <= w < 1.4:
                x = (1-math.exp(-w*5))*(.24, .2, .28)[i]*(1 if w < .9 else 1-(w-.9)/.5); s.ognie[i].scale = (max(.001, x),)*3; s.ognie[i].rotation_euler[1] = w*.2; q = math.exp(-w*3)*m
                if q > e: e = q; s.blysk.data.color = lin(k)[:3]
        s.blysk.data.energy = e
    def note(s, x=0, y=0, z=-.47, rot=(0, 0, 0), dl=1, t=0, fs=7):
        """położenie środka banknotu przed kamerą"""
        dx, dy = drg(t+2, .0014); s.nota.location = (x+dx, y+dy, z); s.nota.rotation_euler = (rot[0]+dx*4, rot[1]+dy*6, rot[2]+dx*2); s.cd.dof.focus_distance = abs(z); s.cd.dof.aperture_fstop = fs
        for d in s.dl:
            for c in d.children: c.hide_render = not dl
    def stan(s, t):
        u, t0, t1 = ujecie(t); d = t-t0; p = cl(d/max(.01, t1-t0)); T = s.tata; Bb = s.babcia; K = s.kot; TT = s.TT; mrug = 0 if (t*.31) % 1 < .03 else 1
        s.noc(1); s.ognie_([]); s.kolko.data.bevel_factor_end = 0; s.kolko.hide_render = s.dasz.hide_render = True; s.n_l.data.energy = 1.6; [setattr(x, 'hide_render', True) for x in s.N]; s.n_l.data.color = lin("#ffe6c0")[:3]
        for i, l in enumerate(s.lampki): l.hide_render = (int(t*2)+i) % 5 == 0
        for o in (T, Bb): o.oko(mrug); o.brew(0, 0); o.usmiech(.4); o.patrz(0, 0); o.glowa.rotation_euler = (0, 0, 0); o.tors.rotation_euler = (0, 0, 0); o.ręce(1.0, 1.0, .25)
        T.root.location = (0, .80, -.20); Bb.root.location = (.62, .86, -.30); Bb.root.rotation_euler[2] = pi+.25; K.root.location = (-.52, .02, TT); K.root.rotation_euler = (0, 0, pi+.35); K.g.rotation_euler = (0, 0, 0); K.og.rotation_euler = (0, .35*math.sin(t*2.2), 0)
        kap = lambda x: [[setattr(c, "hide_render", not x) for c in e.children] for e in (s.t_kap, s.b_kap, K.kap)]; kap(False)
        for q in K.pow: q.hide_render = False
        for c in s.cn: [setattr(x, "hide_render", True) for x in c.children]
        [setattr(x, "hide_render", True) for x in s.gr.children]
        bg = lambda: s.kam((-.25, -.75, 1.30), (.95, 1.65, 1.16), 26, t); s.klosz.hide_render = s.sznur.hide_render = u != 'pokoj'
        if u in ("orzel", "caly", "sejm0", "caly2", "znowu", "czytaj", "napis", "litera", "final"):
            s.pokaz("note", "pok"); bg(); dz = u == "final"; s.noc(0 if dz else 1, .8); s.cd.lens = 24*.47/.44  # przy z=-.47 kadr ma ok. .44 szerokości
            Xs, Ys = s.sl
            if u == "orzel": q = ss(p); s.note(mix(-.012, 0, q), mix(-.02, .03, q), mix(-.20, -.31, q), (0, .10*(1-q), .05*(1-q)), t=t)
            elif u == "caly": q = out(d/.45); s.note(0, mix(.03, .05, q), mix(-.31, -.485, q)-.0*p, (0, .05*math.sin(t), 0), t=t)
            elif u == "sejm0": s.note(mix(-.02, .03, p), .03, -.36, (0, mix(-.16, .16, p), .02), t=t)
            elif u in ("caly2", "final"): q = 1 if u == "caly2" else out(d/.4); s.note(0, mix(-.2, .05, q), mix(-.485, -.465, p), (-.04, .07*math.sin(t*1.3), .012*math.sin(t*2)), t=t)
            elif u == "znowu": q = out(d/.8); s.note(0, mix(-.32, .05, q), mix(-.50, -.44, p), (-.5*(1-q), .35*math.sin(d*1.6)*(1-p*.6), 0), t=t); s.n_l.data.energy = 1.4+1.6*q; s.noc(1, .35)
            elif u == "czytaj": q = ss(p); z = mix(-.44, -.20, q); s.note(-(Xs+.02)*q, mix(.05, -Ys+.005, q), z, t=t, dl=1); s.noc(1, .35); s.n_l.data.energy = 2.2
            else:
                s.noc(1, .35); s.n_l.data.energy = 2.2; q = p
                if u == "napis":  # przejazd po literach
                    r = ss((t-S(18, 1)+.1)/.8); s.note(mix(-(Xs-.03), -(Xs+.0), r)+.0, -Ys+.006, mix(-.135, -.185, r), t=t); s.kolko.hide_render = t < KOLKO+.55; s.kolko.data.bevel_factor_end = cl((t-KOLKO-.55)/.5)
                else:
                    s.kolko.hide_render = False; s.kolko.data.bevel_factor_end = 1; r = out(d/.35); s.note(-(Xs+.008*r), -Ys+.012*r+.004, mix(-.185, -.158, r)+.008*p, (0, 0, -.04*r), t=t); a = t-LITERA
                    s.dasz.hide_render = a < .05; s.dasz.data.bevel_factor_end = cl(a/.15); [(setattr(x, 'hide_render', a < .22+i*.14), setattr(x.data, 'bevel_factor_end', cl((a-.22-i*.14)/.14))) for i, x in enumerate(s.N)]
        elif u in ("kal94", "kartki"):
            s.pokaz("kal"); m = lambda n: obraz(n+".png", .8); s.kfl.hide_render = False
            if u == "kal94": s.kam((mix(.1, .0, p), -13.15, 1.62), (0, -12, 1.6), 24+3*p, t); s.kstr.data.materials[0] = m("k94"); s.kf.hide_render = True
            else:
                L = ["k94"]+[f"k{r}" for r in range(1995, 2028)]; e = ss((t-S(11, 0)-.25)/(S(11, 5)-S(11, 0)-.1)); x = e*(len(L)-1); i = min(len(L)-1, int(x)); f = x-i
                s.kstr.data.materials[0] = m(L[min(i+1, len(L)-1)]); s.kf.data.materials[0] = m(L[i]); s.kf.hide_render = i >= len(L)-1; s.kfl.rotation_euler = (-min(1, f)*1.62, 0, 0); q = ss((t-S(11, 5))/.3); s.kam((0, mix(-13.25, -13.0, q), 1.62), (0, -12, 1.58), 24, t, .004+.004*(1-q))
        elif u == "pokoj":
            s.pokaz("pok", "tata", "babcia", "kasa", "kot"); s.kam((mix(.42, .15, ss(p)), mix(-2.5, -2.05, ss(p)), 1.66), (.06, .7, 1.10), 28, t, fs=11); T.patrz(-.3, -.8); T.glowa.rotation_euler = (-.12, 0, .1); Bb.patrz(-.6, -.4); q = math.sin(t*9)*.05; T.ręce(1.02+q, 1.02-q, .28); s.ognie_([(d-.5, 40, "#ffb070", 0), (d-1.4, 45, "#86b8ff", 2)])
        elif u == "tata":
            s.pokaz("pok", "tata", "kasa"); s.kam((-.12, mix(-1.0, -.88, p), 1.36), (0, .7, 1.22), 25, t); T.usmiech(.9, .25*ss(d/.4)); T.brew(.012); T.patrz(0, mix(-.9, .1, ss((d-.35)/.3))); q = math.sin(t*14)*.06; T.ręce(1.12+q, 1.12-q, .3)
        elif u == "odcinek":
            s.pokaz("pok", "tata", "kasa", "odc"); q = out(d/.25); s.kam((.0, -.98, 1.14), (0, .1, .93), 27+2*p, t, ostr=.80, fs=9); s.odc.location = (0, mix(-.6, -.24, q), TT+mix(.4, .125, q)); s.odc.rotation_euler = (rad(66), 0, mix(.5, .05, q)); T.usmiech(1, .6); T.patrz(0, -.7)
        elif u in ("jajko", "spokoj", "grosz", "cena"):
            s.pokaz("pok", "jajko", "tata"); s.jajo.location = (-.16, 0, TT); s.jajo.scale = (1.35,)*3; w = 1 if u in ("spokoj", "grosz") else 0; T.usmiech(.1 if not w else .7); T.patrz(0, -1); T.glowa.rotation_euler = (-.22, 0, 0); T.oko(1.12 if not w else 1); s.noc(1-w)
            s.kam((mix(.06, -.05, p), -.86, 1.04), (0, .1, .935), 27, t, ostr=.80, fs=6.5)
            if u == "jajko": a = t-S(6, 1); c = s.cn[0]; [setattr(x, "hide_render", a < -.05) for x in c.children]; c.location = (.13, -.10, TT+.5*odbij(a+.05, .5))
            elif u == "cena": c = s.cn[0]; [setattr(x, "hide_render", False) for x in c.children]; c.location = (.13+.004*math.sin(t*60)*p, -.10, TT); s.kam((0, -.80, 1.0), (0, .05, .90), 27+4*p, t, .004+.006*p, ostr=.72, fs=6.5)
            else:
                c = s.cn[1]; a = t-S(12, 8); [setattr(x, "hide_render", u == "spokoj" or a < -.05) for x in c.children]; c.location = (.13, -.10, TT+.5*odbij(a+.05, .5))
                if u == "spokoj": s.kam((-.08, -1.05, 1.32), (0, .7, 1.2), 25+2*p, t); T.patrz(0, mix(-1, .1, ss((d-.5)/.3))); T.usmiech(.8, .2); T.glowa.rotation_euler = (0, 0, .05*math.sin(t*3))
                else: b = t-S(12, 9)-.1; [setattr(x, "hide_render", b < 0) for x in s.gr.children]; s.gr.location = (.05, -.24, TT+.4*odbij(b, .4)); s.gr.rotation_euler = (1.2*math.exp(-b*5)*math.sin(b*26) if b > 0 else 0, 0, .2)
        elif u == "cukier":
            a = t-S(6, 5); s.cuk_c.location = (.14, -.10, TT+.4*odbij(a+.05, .4)); [setattr(x, 'hide_render', a < -.05) for x in s.cuk_c.children]; s.pokaz("pok", "cukier", "babcia"); Bb.root.location = (0, .85, -.30); Bb.root.rotation_euler[2] = pi; Bb.patrz(0, -.8); Bb.brew(.025, -.12); Bb.usmiech(-.5); Bb.glowa.rotation_euler = (-.12, 0, .12*math.sin(d*5)*ss((d-1)/.2)); s.cuk.location = (-.17, 0, TT+.35*odbij(d, .35)); s.kam((mix(-.08, .05, p), -.98, 1.10), (0, .15, .97), 26, t, ostr=.86, fs=6.5)
        elif u in ("milion", "smutek"):
            s.pokaz("pok", "tata", "babcia", "kot", "kasa"); kap(True); s.kam((0, mix(-1.75, -1.6, p), 1.45), (.03, .7, 1.20), 25 if u == "milion" else 26+2*p, t, fs=9); Bb.root.location = (.56, .88, -.30); K.root.location = (-.50, .0, TT)
            T.ręce(1.0, 1.0, .25)
            for e, z0, q in ((s.t_kap, T.gora+.065, 0), (s.b_kap, Bb.gora+.245, .15), (K.kap, .19, .3)): a = t-S(7, 0)-.05-q; e.location.z = z0+(.5*odbij(a, .5) if u == "milion" else 0); [setattr(c, "hide_render", a < -.02) for c in e.children]
            if u == "milion": T.usmiech(1, .5); Bb.usmiech(1, .3); T.glowa.rotation_euler = (.06, .05*math.sin(t*5), 0); Bb.glowa.rotation_euler = (.05, -.05*math.sin(t*5), 0); T.brew(.02); K.g.rotation_euler = (0, .06*math.sin(t*5), 0)
            else:
                q = ss((d-.25)/.5); T.usmiech(mix(1, -.9, q)); Bb.usmiech(mix(1, -.8, q)); T.patrz(-.9*q, -.3*q); Bb.patrz(.6*q, -.9*q); T.brew(.01, -.28*q); Bb.brew(.01, -.25*q); T.glowa.rotation_euler = (-.10*q, 0, .16*q); Bb.glowa.rotation_euler = (-.10*q, 0, -.1*q); s.t_kap.rotation_euler = (0, .22*q, 0); K.g.rotation_euler = (0, 0, .5*q)
        elif u == "zegar":
            s.pokaz("zeg"); r = t < GONG; a = GONG-t; sek = -math.ceil(max(0, a)*1.25)*6; g = ss((t-GONG)/.05); w = .02*math.sin((t-GONG)*50)*math.exp(-(t-GONG)*5) if not r else 0
            s.wsk[2].rotation_euler[1] = rad(sek); s.wsk[1].rotation_euler[1] = mix(rad(-6), 0, 0 if r else 1)+w; s.wsk[0].rotation_euler[1] = mix(rad(-2), 0, 0 if r else 1); q = ss(d/(GONG-t0)); s.kam((mix(.2, 0, q), mix(-7.25, -6.95, q)-(.12*out((t-GONG)/.2) if not r else 0), 1.6), (0, -6, 1.6), 22, t, .003 if r else .008, roll=mix(-.10, 0, q))
        elif u == "polnoc":
            s.pokaz("pok", "tata", "babcia", "kasa"); s.kam((.1, mix(-1.5, -1.3, p), 1.5), (.12, .9, 1.28), 23, t, fs=9); s.noc(1, .3); s.ognie_([(d, 130, "#ff8a66", 0), (d-.35, 150, "#ffd890", 1)]); T.patrz(0, .8); Bb.patrz(-.5, .8); T.oko(1.2); Bb.oko(1.2); T.brew(.03, -.1); Bb.brew(.03, -.1); T.usmiech(-.1, .5); Bb.usmiech(-.1, .5)
        elif u in ("piec", "zera"):
            s.pokaz("pok", "tata", "cyfry"); T.oko(1.2); T.brew(.03, -.1); T.usmiech(-.3, .3 if u == "piec" else .7); s.noc(1, .75); T.patrz(0, -.7); T.glowa.rotation_euler = (-.1, 0, 0)
            q = out((t-ZERA[3]-.25)/.35); ile = sum(t > z for z in ZERA); w = max([math.exp(-(t-z-.24)*9)*(t > z+.24) for z in ZERA]); s.kam((mix(.10, 0, p), -1.34-.05*p, 1.22), (0, .1, 1.06), 24, t, .004+.016*w, fs=9)
            if u == "zera": s.kam((.0, -1.38, mix(1.22, 1.16, p)), (0, .05, 1.0), 24, t, .004+.014*w, fs=9)
            for i, e in enumerate(s.cyf):
                e.location = (s.cyX[i], -.05, TT); e.rotation_euler = (0, 0, 0)
                if u == "piec": e.location.z += .012*abs(math.sin(t*22+i))*ss((d-.7)/.4)
                if i > 2 and u == "zera":
                    a = t-ZERA[6-i]
                    if a > 0:  # przewraca się ku kamerze i zjeżdża ze stołu
                        r = min(1, (a/.24)**2); od = .10*math.sin(min(pi, (a-.24)/.16*pi)) if .24 < a < .40 else 0; e.rotation_euler = (pi/2*r-od, 0, .5*max(0, a-.3)*(1 if i % 2 else -1)); b = max(0, a-.38); e.location.y -= 3.2*b*b+.12*max(0, a-.2); y = e.location.y; e.location.z += .02*r-(4.9*max(0, a-.52)**2 if y < -.42 else 0); e.location.x += .3*b*(1 if i % 2 else -1)
                elif u == "zera" and i <= 2: e.location.x = mix(s.cyX[i], (-.185, 0, .165)[i], q); e.location.z += .05*math.sin(pi*cl((t-ZERA[3]-.25)/.35))
        elif u == "sen":
            s.pokaz("pok", "tata", "kasa"); s.noc(1, .10); s.lampa.data.energy = 6; s.wyp.data.energy = 26; s.wyp.data.color = lin("#6d8fe0")[:3]; T.root.location = (0, .86, -.22); T.tors.rotation_euler = (-.80, 0, 0); T.glowa.rotation_euler = (.30+.02*math.sin(t*2.2), .30, 0); T.oko(0); T.usmiech(.8); T.ręce(1.9, 1.9, .6); s.kam((mix(-.25, -.12, p), -1.02, 1.30), (0, .22, 1.02), 26, t)
        elif u == "rano":
            s.pokaz("pok", "tata", "nowe"); s.noc(0); T.oko(mix(0, 1.25, ss(d/.12))); T.brew(.035, -.05); T.usmiech(-.4, .75*ss((d-.35)/.25)); T.patrz(0, mix(-1.1, .1, ss((d-1.0)/.12))); T.glowa.rotation_euler = (mix(-.25, 0, ss((d-1.0)/.2)), 0, 0); T.ręce(1.15, 1.15, .35); s.kam((0, mix(-1.02, -.92, out(d/.3)), 1.42), (0, .45, 1.07), 25, t, fs=9)
        elif u in ("bank", "krata"):
            s.pokaz("bank"); P = s.pani; P.oko(mrug); P.brew(0, 0); P.usmiech(.7); P.patrz(0, 0); P.ręce(.95, .95, .2); P.glowa.rotation_euler = (0, 0, 0)
            if u == "bank":
                s.zal.location.z = 1.95; k = max(0, math.sin(d*5)); [setattr(c, "hide_render", True) for c in s.zal.children]; s.b_st.location = (-.14, -.12, 1.046+.5*odbij(d-.3, .5)); s.b_st2.location = (.20, -.13, 1.046+.5*odbij(d-.9, .5)); [setattr(c, 'hide_render', d < q) for e, q in ((s.b_st, .3), (s.b_st2, .9)) for c in e.children]; P.patrz(0, -.7*ss((d-.4)/.3)); P.ręce(.95+.12*k, .95, .2); s.kam((12+mix(.12, -.04, p), mix(-1.5, -1.35, p), 1.60), (12, .3, 1.50), 28, t, fs=9)
            else:
                a = (t-KRATA+.18)/.2; s.zal.location.z = mix(1.95, 1.05, cl(a)**2)+(.03*math.sin((a-1)*8)*math.exp(-(a-1)*2) if a > 1 else 0); s.b_st.location.y = s.b_st2.location.y = -9; [setattr(c, 'hide_render', s.zal.location.z+c.location.z > 1.99 or (c == s.zam and a < .8)) for c in s.zal.children]; P.usmiech(-.3); P.brew(0, .15); P.oko(.6); P.glowa.rotation_euler = (0, 0, .13*math.sin(d*7)); w = math.exp(-max(0, a-1)*1.2)*(a > 1); s.kam((12, -1.35, 1.60), (12, .3, 1.55), 25, t, .003+.02*w, fs=9)
        elif u in ("szuflada", "zajrzyj"):
            s.pokaz("szuf"); w = u == "zajrzyj"; st = .15 if w else .45; q = ss((d-st)/(1.0 if w else 1.3)); y = -.50*q; s.szu_r.location.y = y; s.dlon.location = (.26, y+.045 if d > st-.2 else mix(-.4, .045, ss(d/(st-.2))), .78); s.dlon.rotation_euler = (.12, 0, .05)
            for c in s.dlon.children: c.hide_render = d > st+1.6 and not w
            s.kam((20+mix(-.10, .04, p), mix(-1.02, -.88, q), mix(1.52, 1.78, q)), (20, mix(.0, -.13, q), mix(.80, .74, q)), 22, t, fs=9); s.s_g.data.energy = 5*q if w else 0
            for o, x, yy, h, ro, op in s.lec:
                a = t-WYPAD-op*.5; o.hide_render = w or a < 0
                if a >= 0: k = 1-math.exp(-a*2.6); o.location = (x*(.5+1.1*k), mix(-.2, -.2+yy*.5, k), .80+(h-.72)*1.25*k-.22*a*a); o.rotation_euler = (ro[0]*a*.7, ro[1]*a*.7, ro[2]*a*.5+x*4)
        elif u == "aukcja":
            s.pokaz("pok", "mlot", "pani"); s.noc(1, .7); a = t-MLOT; k = mix(.75, 0, cl((a+.12)/.12)**2) if a > -.12 else mix(.15, .75, ss((a+.9)/.5)); k += .10*math.sin(a*30)*math.exp(-a*12) if a > 0 else 0; s.mlo.rotation_euler = (0, k, 0); w = math.exp(-a*8)*(a > 0); s.kam((mix(-.04, .10, p), mix(-.86, -.80, p), 1.10), (.05, .05, .90), 24, t, .003+.012*w, ostr=.84, fs=9)
        elif u == "babcia":
            s.pokaz("pok", "babcia", "herb", "kot"); s.noc(0); Bb.root.location = (0, .84, -.27); Bb.root.rotation_euler[2] = pi; K.root.location = (.52, .20, TT); K.root.rotation_euler[2] = pi-.3; Bb.usmiech(.9, .15); Bb.ręce(1.05, 1.05, .3); Bb.glowa.rotation_euler = (0, .07*math.sin(t*2.4), 0); Bb.brew(.012, -.05); s.kam((mix(-.10, .04, p), mix(-1.22, -1.12, p), 1.33), (.03, .7, 1.12), 24, t, fs=8)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--klatki"); a.add_argument("--ujecia", action="store_true"); a.add_argument("--czesc"); a.add_argument("--zakres"); a.add_argument("--skala", type=int, default=100); a.add_argument("--probki", type=int); a.add_argument("--out", default="/tmp/kl"); a = a.parse_args()
    w = Film(); r = w.sc.render; r.resolution_percentage = a.skala; r.image_settings.file_format = "PNG"; r.image_settings.compression = 30; os.makedirs(a.out, exist_ok=True)
    if a.probki: w.sc.cycles.samples = a.probki
    if a.ujecia: K = [round((ujecie(u[1])[1]*.35+ujecie(u[1])[2]*.65)*FPS) for u in UJ]
    elif a.klatki: K = [int(float(x)) for x in a.klatki.split(",")]
    else: i, n = map(int, a.czesc.split("/")); X = [k for z in a.zakres.split(",") for k in range(int(z.split("-")[0]), int(z.split("-")[1])+1)] if a.zakres else range(N); K = [k for k in X if k % n == i]
    for f in K:
        p = f"{a.out}/{f:05d}.png"
        if os.path.exists(p): continue
        q = time(); w.stan(f/FPS); w.sc.cycles.seed = f; r.filepath = p; bpy.ops.render.render(write_still=True); print("klatka", f, ujecie(f/FPS)[0], round(time()-q, 1), flush=True)
