"""Ujęcia filmu „Przeżyłbyś?”. usage: python film.py --ujecia | --klatki 0,10,20 | --czesc 3/20 [--skala 100] [--zakres a-b,c-d] [--out dir]"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scena import *
from time import time
O = json.load(open(HERE/"os.json")); FPS = O["fps"]; N = O["n"]; Z = O["Z"]; G = {g["n"]: g for g in O["glosy"]}
A = lambda n: Z[str(n)][0]
B = lambda n: Z[str(n)][1]
S = lambda n, i: G[n]["slowa"][i]["t"]
out = lambda x: 1-(1-cl(x))**3
def drg(t, a=1): return a*(math.sin(t*1.7)+.5*math.sin(t*3.9+1)), a*(math.sin(t*2.1+2)+.5*math.sin(t*4.7))
OCZY = S(2, 3)+.25; SZYBA = S(15, 8)-.1; RUCH = S(16, 3)+.1; OSTAT = S(18, 6)-.1
UJ = [("hak", 0), ("oko", A(2)+.15), ("las", A(3)-.1), ("noc", A(4)-.1), ("kluczyk", S(4, 4)-.1), ("wyjscie", S(5, 1)-.15), ("kabina", S(5, 4)-.1), ("wiatr", S(6, 1)-.1), ("rura", A(7)-.1), ("radio", S(7, 5)-.1), ("zatyka", S(8, 2)-.1), ("czad", S(8, 5)-.1), ("garsc", A(9)-.1), ("kopiec", A(10)-.1), ("dwa", S(10, 3)-.1),
      ("spiwor", A(11)-.1), ("lezy", S(11, 7)-.15), ("zasypuje", A(12)-.1), ("iglo", A(13)-.1), ("iglo2", S(13, 6)-.1), ("twarz", A(14)-.1), ("mis", S(14, 9)+.1), ("skutery", A(15)-.1), ("skrob", S(15, 8)-.25), ("ruch", A(16)+.55), ("przezyl", A(17)-.1), ("policja", S(17, 1)-.1), ("pytanie", A(18)-.1)]
def ujecie(t):
    r = None
    for i, u in enumerate(UJ):
        if u[1] <= t+1e-6 or r is None: r = (u[0], u[1], UJ[i+1][1] if i+1 < len(UJ) else Z["koniec"][0])
    return r
class Film(Swiat):
    def kam(s, loc, look, f, t=0, a=.004, ostr=None, fs=5.6, roll=0):
        dx, dy = drg(t, a); loc = Vector(loc)+Vector((dx*.6, 0, dy*.6)); look = Vector(look)+Vector((dx*.3, 0, dy*.3)); s.cd.lens = f; s.cam.location = loc
        q = (look-loc).to_track_quat("-Z", "Y"); s.cam.rotation_mode = "QUATERNION"; s.cam.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion(); s.cd.dof.focus_distance = ostr or (look-loc).length; s.cd.dof.aperture_fstop = fs
    def pora(s, n, k=1):
        c, m, sc, se, rx, rz = dict(noc=((.10, .19, .42), .38, "#8fb4ff", 1.3, 50, 35), szary=((.42, .55, .78), .75, "#dfe9ff", 1.0, 55, 60), swit=((.34, .42, .72), .55, "#ffc08a", 2.2, 74, 70), zlo=((.20, .30, .52), .45, "#ff9a6a", 1.0, 80, 300))[n]
        s.niebo.inputs[0].default_value = (*c, 1); s.niebo.inputs[1].default_value = m*k; s.ks.data.energy = se*k; s.ks.data.color = lin(sc)[:3]; s.ks.rotation_euler = (rad(rx), 0, rad(rz))
    def sw(s, o, e, loc=None, look=None, kol=None):
        o.data.energy = e
        if loc: s.kieruj(o, loc, look or (loc[0], loc[1], -9))
        if kol: o.data.color = lin(kol)[:3]
    def czlek(s, o, loc, rot, k=1): o.root.location = loc; o.root.rotation_euler = rot; o.root.scale = (k,)*3
    def warstwa_(s, postep, x=.835):
        """śnieg na szybie od zewnątrz; postep = lista punktów starcia (y, z, r)"""
        ny, nz = 190, 90; y0, y1, z0, z1 = -1.16, -.10, .94, 1.44; I = np.arange((ny+1)*(nz+1)).reshape(ny+1, nz+1); Y, Zz = np.meshgrid(np.linspace(y0, y1, ny+1), np.linspace(z0, z1, nz+1), indexing="ij"); X = x+.010*szum(Y, Zz, 22)+.006*szum(Zz, Y, 60)
        X = X-(Zz-1.19)*.05; cy = (Y[:-1, :-1]+Y[1:, 1:])/2; cz = (Zz[:-1, :-1]+Zz[1:, 1:])/2; ok = np.ones_like(cy, bool); n = .022*szum(cy, cz, 26)+.010*szum(cz, cy, 90)
        for a, b, r in postep: ok &= np.hypot(cy-a, cz-b) > r+n
        F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1)[ok]; ustaw(s.warstwa, np.stack([X, Y, Zz], -1).reshape(-1, 3).tolist(), F.reshape(-1, 4).tolist())
    def przekroj(s, L, t, extra=()):
        s.zasyp(L, 1, 0, True); s.pokaz("sw", "las", "zorza", "tyl", "snieg", "sekcja", "pada", "on", "bag", *extra); s.platki(t, (0, -2.05, 0), (7, 4.2, 6), bez=(-.9, .9, -2.2, .3, 1.9), ile=700)
        s.bag.location = (.02, -.64, .71); s.bag.rotation_euler = (rad(82), 0, rad(90)); s.bag.rotation_mode = "XYZ"
        # śpiwór wzdłuż X, głowa po prawej (x+)
        s.bag.matrix_world = Matrix.Translation((-.10, -.60, .74)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Scale(.86, 4)
        s.on.root.rotation_mode = "XYZ"; s.glowa_na((.40, -.56, .80), t)
    def glowa_na(s, p, t):
        """tylko głowa postaci wystaje ze śpiwora: twarzą do kamery (+Y), czubkiem w prawo i lekko w górę"""
        o = s.on; ukryj(o.tors, True); ukryj(o.glowa, False); k = .74; M = Matrix.Translation(p) @ Matrix.Rotation(rad(68), 4, "Y") @ Matrix.Rotation(rad(8), 4, "X") @ Matrix.Scale(k, 4); o.root.matrix_world = M @ Matrix.Translation((0, 0, -.68))
    def stan(s, t):
        u, t0, t1 = ujecie(t); d = t-t0; p = cl(d/max(.01, t1-t0)); o = s.on; w = s.wed; mrug = 0 if (t*.37) % 1 < .035 else 1
        for l in (*s.refl, s.wn, s.pul, s.kl, s.kl2, s.cz, s.sn): l.data.energy = 0
        s.sc.view_settings.exposure = 0; ukryj(o.root, False); o.root.rotation_mode = "XYZ"; o.glowa.rotation_euler = (0, 0, 0); o.oko(mrug); o.patrz(0, 0); [ukryj(x, False) for x in s.tylne+s.lampyG]; s.kulka.location = (0, 0, -9); s.ostr = None; s.pora("noc")
        if u in ("hak", "oko", "pytanie", "ruch"):
            s.zasyp(.92, 1, 1); s.pokaz("sw", "las", "zorza", "tyl", "przod", "snieg", "pada", "on", "rek"); ukryj(s.rek, True); s.warstwa_([(-.60, 1.20, .19), (-.78, 1.17, .14), (-.43, 1.22, .14)]); s.czlek(o, (.38, -.60, .32), (0, 0, -pi/2), .98); s.platki(t, (2.2, -.6, 0), (5, 5, 5), (.5, .6), .9, (-1, .95, -2.2, 2.2, 1.9), 500)
            s.sw(s.kl, 60, (2.6, 1.6, 3.4), (.4, -.6, 1.2), "#a9c8ff"); z = u != "oko"; s.sw(s.kl2, 3, (1.7, -1.3, 1.5), (.5, -.6, 1.2), "#cfe2ff")
            if u == "hak": s.kam((mix(4.3, 2.9, ss(p)), mix(-1.9, -1.15, ss(p)), mix(2.35, 1.75, ss(p))), (.35, -.58, 1.25), 28, t, fs=9); o.oko(0); s.kl2.data.energy = .8
            elif u == "oko": s.kam((mix(2.5, 1.85, ss(p)), mix(-1.0, -.72, ss(p)), 1.32), (.5, -.60, 1.2), 30, t, fs=4); o.oko(1.12*ss((t-OCZY)/.09)*(0 if 0 < t-OCZY-.45 < .09 else 1)); s.kl2.data.energy = mix(1.2, 4, ss((t-OCZY)/.2))
            elif u == "ruch": s.kam((mix(1.75, 1.55, p), -.66, 1.24), (.5, -.60, 1.2), 30, t, .004, fs=4); s.sw(s.sn, mix(0, 90, 1), (2.3, -.3, 1.45), (.4, -.6, 1.18)); o.oko(1.2*ss((t-RUCH)/.1)); o.patrz(0, 0); o.glowa.rotation_euler = (0, 0, .10*ss((t-RUCH+.5)/.5)); s.pora("zlo")
            else: q = out((t-OSTAT)/.5); s.kam((mix(2.5, 3.2, ss(p)), mix(-1.0, -1.35, ss(p)), mix(1.5, 1.8, ss(p))), (.35, -.58, 1.22), 28, t, fs=8); o.oko(1.05*mrug); s.sw(s.kl2, mix(4, 9, ss(p)), (1.9, -1.0, 1.5), (.5, -.6, 1.2), '#dbe8ff')
        elif u == "las":  # zbliżenie z góry na auto w lesie
            s.zasyp(.20, 0); s.pokaz("sw", "las", "zorza", "tyl", "przod", "snieg", "pada"); s.pora("noc"); s.platki(t, (1, 5, 0), (12, 14, 10), (2.2, .5), 1.6, ile=900); s.kam((mix(2.9, 2.2, p), mix(10.5, 8.6, p), mix(5.0, 4.0, p)), (0, .2, 1.3), 25, t, fs=11); [s.sw(l, 260) for l in s.refl]; s.cz.data.energy = 14
        elif u == "noc":
            s.zasyp(.30, 0); s.pokaz("sw", "las", "tyl", "przod", "snieg", "pada"); s.platki(t, (0, 3, 0), (8, 9, 6), (3.4, .6), 1.5, (-1, 1, -2.2, 2.2, 1.6)); s.kam((mix(-2.3, -1.9, p), mix(5.7, 5.2, p), 1.15), (.1, .6, 1.0), 24, t, fs=9); k = 1 if t < S(4, 4)-.5 else .15; [s.sw(l, 110*k) for l in s.refl]; s.wn.data.energy = 5
        elif u in ("kluczyk", "kabina", "radio", "czad", "garsc"):
            L = .30 if u in ("kluczyk", "kabina", "radio") else .46; s.zasyp(L, 0); s.pokaz("sw", "las", "tyl", "przod", "kab", "snieg", "pada", "rece"); s.platki(t, (0, 3.3, .2), (6, 4.6, 4), (1.8, -.9), 1.2, (-1, 1, -2.2, 1.9, 1.7), 800); s.pora("noc", 1.2); s.pul.data.energy = 2.2; s.sw(s.kl2, 3, (.15, -.05, 1.37), (-.2, .8, .9), "#ffc27a"); s.sc.view_settings.exposure = .45; [s.sw(l, 60) for l in s.refl]
            r0, r1 = s.rece; r0.location = (-.55, .575, 1.0); r1.location = (-.21, .575, 1.0); r0.rotation_euler = (-.3, 0, .1); r1.rotation_euler = (-.3, 0, -.1); tr = .003*math.sin(t*41)
            if u == "kluczyk": s.kam((-.33, -.03, 1.20), (-.22, .9, .98), 15, t, .006, ostr=.95); r1.location = (-.13+tr*2, .60, .88+tr); m = .25+.75*(math.sin(t*37) > 0)*(d > .25)*(d < .8); s.pul.data.energy = 2.2*m; s.kl2.data.energy = 5*m; [s.sw(l, 60*m) for l in s.refl]
            elif u == "kabina": s.kam((mix(-.26, -.34, p), -.04, 1.20), (-.26, .95, 1.02), 14, t, .004, ostr=1.1); r0.location.x += tr; r1.location.x += tr
            elif u == "radio": s.kam((mix(.02, .07, p), mix(.30, .38, p), 1.02), (.10, .80, .925), 22, t, .003, ostr=.46); s.sw(s.kl2, 3.5, (.0, .30, 1.30), (.12, .85, .92), '#ffb872'); s.wn.data.energy = 1.5; s.wn.location = (.1, .25, 1.25); r1.location = (.27, mix(.55, .69, ss(d/.35)), .89); r1.rotation_euler = (-.9, 0, .1)
            elif u == "czad": q = ss(p); s.kam((-.34+.03*math.sin(t*1.1), -.04, 1.19-.08*q), (-.15+.1*math.sin(t*.9), .9, 1.05-.16*q), 15, t, .008, ostr=1.0, fs=mix(5.6, 1.6, q), roll=.20*math.sin(d*.9)*q); s.kl2.data.energy = mix(5, 1.5, q); s.kl2.data.color = lin("#d6e07a")[:3]; r0.location = (-.55, .55, mix(1.0, .80, q)); r1.location = (-.21, .55, mix(1.0, .72, q))
            else:
                s.kam((-.26, -.06, 1.27), (-.26, .42, .97), 15, t, .004, ostr=.48); e = out(d/.6); z = mix(.72, .99, e); r0.location = (-.35, .30+tr, z); r1.location = (-.17, .30+tr, z); r0.rotation_euler = (.9, 0, -.5); r1.rotation_euler = (.9, 0, .5); s.kulka.location = (-.26, .33+tr, z+.055); s.sw(s.kl2, 6, (-.1, -.05, 1.37), (-.26, .35, .98), "#cfe0ff")
        elif u in ("wyjscie", "wiatr"):
            s.zasyp(.34, 0); s.pokaz("sw", "las", "snieg", "pada", "wed", *(("tyl", "przod") if u == "wyjscie" else ())); q = t*5.5; zz = .62
            for i, n in enumerate(s.nogi): n.rotation_euler[0] = .55*math.sin(q+i*pi)
            if u == "wyjscie":
                s.czlek(w, (.3, 4.6+d*.55, zz+.05*abs(math.sin(q))), (-.16, 0, .05*math.sin(q))); w.ram[0].rotation_euler = (-.5*math.sin(q), 0, 0); w.ram[1].rotation_euler = (.5*math.sin(q), 0, 0); s.platki(t, (0, 4, 0), (7, 8, 6), (4.5, -1), 1.3); s.kam((mix(-.5, -.3, p), mix(.4, .9, p), 2.05), (.25, 6.2, 1.1), 24, t, .012, fs=9); [s.sw(l, 260) for l in s.refl]
            else:
                s.czlek(w, (0, 7-d*.35, zz+.03*abs(math.sin(q))), (.26, .05*math.sin(t*3), pi+.1)); w.ram[0].rotation_euler = (1.5, 0, -.55); w.ram[1].rotation_euler = (1.45, 0, .55); w.oko(.45); s.platki(t, (0, 5.4, 0), (5, 5, 5), (7.5, 1.2), 1.3); s.kam((mix(.5, .35, p), mix(4.3, 4.5, p), 1.35), (0, 7-d*.3, 1.38), 27, t, .014, fs=6, roll=.03*math.sin(t*2)); s.sw(s.kl, 70, (1.5, 4.0, 3), (0, 6.8, 1.2), "#9fc4ff"); [setattr(x, "scale", (1,)*3) for x in s.wed.ram]
        elif u in ("rura", "zatyka"):
            L = .08 if u == "rura" else mix(.10, .42, ss(d/1.4)); s.zasyp(L, 0); s.pokaz("sw", "las", "tyl", "przod", "snieg", "pada", "para"); s.platki(t, (-.4, -3.2, 0), (4, 3, 4), (1.2, .3), .9, ile=420); s.cz.data.energy = 9; s.cz.location = (-.1, -2.75, .85); q = ss(p); s.dym(t, (-.5, -2.36, .32), (-.5, -.55, 1.0), r0=.03, r1=.20, a=.20, ile=14, koniec=S(8, 4)-.1); s.kam((mix(-1.05, -.92, q), mix(-3.75, -3.5, q), .78), (-.40, -2.2, .60), 26, t, fs=5, ostr=1.6); s.sw(s.kl, 16, (-1.8, -3.6, 2.2), (-.4, -2.2, .4), "#a9c8ff"); k = 1+.15*math.sin(t*23); s.cz.data.energy *= k if u == "rura" else k*mix(1, .5, p)
        elif u in ("kopiec", "dwa"):
            s.zasyp(.50 if u == "kopiec" else .80, 1); s.pokaz("sw", "las", "tyl", "przod", "snieg", "pada"); s.pora("szary" if u == "kopiec" else "swit"); s.platki(t, (2, 1, 0), (9, 9, 7), (.4, .2), .7, ile=450 if u == "kopiec" else 150); a = mix(.5, .8, p) if u == "kopiec" else mix(.8, 1.0, p); s.kam((math.sin(a)*6.4, math.cos(a)*6.4, mix(3.0, 2.6, p)), (0, 0, 1.2), 27 if u == "kopiec" else 34, t, fs=11)
        elif u in ("spiwor", "lezy", "zasypuje", "iglo", "iglo2"):
            L = {"spiwor": mix(.28, .32, p), "lezy": mix(.32, .36, p), "zasypuje": mix(.36, 1.0, ss(cl(d/(S(12, 7)+.35-t0)))), "iglo": 1, "iglo2": 1}[u]; s.przekroj(L, t*(5 if u == "zasypuje" else 1)); oz = .0
            s.wn.data.energy = 9; s.wn.location = (-.25, -.15, 1.30); s.sw(s.kl, 45, (-1.5, 3.4, 3.4), (0, 0, 1), "#a9c8ff")
            if u == "spiwor": s.kam((mix(1.1, .6, ss(p)), mix(5.6, 4.4, ss(p)), 1.6), (0, 0, 1.15), 27, t, fs=11); o.oko(mrug); o.patrz(0, -.3)
            elif u == "lezy": q = ss(p); s.kam((mix(.45, .28, q), mix(2.6, 2.2, q), 1.25), (.08, -.5, .93), 27, t, fs=5); o.oko(mrug*.8); o.patrz(0, 0)
            elif u == "zasypuje": n = .5+.5*math.sin(d*7.5); s.pora("szary", mix(.45, 1.0, n)); s.kam((mix(.6, 0, ss(p)), mix(4.2, 4.7, p), mix(1.6, 1.75, p)), (0, 0, mix(1.1, 1.3, p)), 27, t, fs=11); o.oko(.5*mrug)
            else: q = ss(p); s.kam((mix(0, .12, q), mix(4.7, 4.0, q), 1.7) if u == "iglo" else (.12, mix(3.8, 3.1, q), mix(1.6, 1.4, q)), (.0, 0, 1.32 if u == "iglo" else mix(1.28, 1.12, q)), 27, t, fs=9); o.oko(0); s.wn.data.energy = 13
        elif u == "twarz":
            s.sc.view_settings.exposure = .45
            s.przekroj(1, t); s.pokaz("sw", "tyl", "on", "bag"); q = ss(p); s.kam((mix(.42, .50, q), mix(.62, .42, q), 1.02), (.52, -.5, .82), 30, t, .002, fs=4, roll=mix(-.15, -.05, q)); o.oko(.45*(1-ss(d/1.6))*(0 if .5 < d < .6 else 1)); s.sw(s.kl2, 5, (.1, .3, 1.35), (.5, -.5, .8), mixhex("#ffd2a0", "#8fb8ff", ss(d/2.2))); s.wn.data.energy = 2.5*(1-q)
        elif u == "mis":
            s.pokaz("sw", "mis"); s.pora("noc", .35); b = 1+.018*math.sin(t*1.8); s.brz.scale = (1.15*b, .85*b, .82*b); q = ss(p); s.kam((40+mix(-.45, -.25, q), mix(-3.3, -2.8, q), .95), (39.95, 0, .55), 27, t, fs=6); s.sw(s.kl, 50, (38.5, -3.2, 2.6), (40, 0, .4), "#a9c8ff"); s.sw(s.kl2, 14, (40.7, -1.3, 1.5), (40, -.2, .4), "#ffb870")
        elif u == "skutery":
            s.zasyp(.96, 1); s.pokaz("sw", "las", "tyl", "przod", "snieg", "pada", "sku"); s.pora("zlo", 1.1); s.platki(t, (1.5, 5, 0), (9, 9, 6), (.3, .2), .5, ile=200); e = out(d/2.4)
            for i, k in enumerate(s.sku): k.scale = (1.15,)*3; x = (1.3, 2.9)[i]; y = mix(17+i*3, 2.9+i*.9, e); z = 1.28+.05*math.sin(y*2.1+i); k.location = (x, y, z); k.rotation_euler = (.05*math.cos(y*2.1), 0, pi-.12+.35*ss((d-1.6)/.7))
            s.sw(s.sn, 900, (1.3, mix(16, 1.8, e), 2.5), (.2, mix(4, -1, e), 1.6)); s.sw(s.kl, 120, (-2, -1, 4.5), (1.6, 3.4, 1.8), '#9fc0ff'); s.kam((mix(-3.0, -2.5, ss(p)), mix(-2.6, -2.0, ss(p)), 3.1), (mix(1.2, 1.7, p), 2.6, 1.55), 35, t, fs=9)
        elif u == "skrob":  # z wnętrza: ktoś odkopuje szybę
            s.zasyp(.92, 1, 1); s.pokaz("sw", "tyl", "przod", "snieg", "rek", "kask", "las"); s.pora("zlo", .8); ukryj(s.rek, False); a = t-SZYBA; pkt = []
            tor = lambda q: (-.62+.22*math.sin(q*8.5), 1.28-.13*cl(q/1.3)+.03*math.sin(q*17))
            for i in range(40):
                q = i*.035
                if q <= a: y_, z_ = tor(q); pkt.append((y_, z_, .085+.02*math.sin(i)))
            s.warstwa_(pkt); y_, z_ = tor(max(0, a)); s.rek.location = (.90+.25*ss((a-1.3)/.25)+.2*ss(-a/.25), y_, z_-.05); s.rek.rotation_euler = (.5*math.cos(a*8.5), 0, 0); s.kask.location = (mix(1.75, 1.32, ss((a-.4)/1.0)), -.60, 1.27); s.sw(s.sn, 260, (2.7, -1.3, 1.8), (.0, -.45, 1.1)); s.sc.view_settings.exposure = .7; s.sw(s.kl2, 4, (-.3, -.3, 1.36), (.8, -.6, 1.2), "#7fa4e0"); s.kam((mix(-.42, -.30, p), -.42, 1.10), (.82, -.62, 1.19), 21, t, .006, ostr=1.15, fs=5.6)
        elif u == "przezyl":
            s.zasyp(.7, 1, 1); s.pokaz("sw", "tyl", "przod", "snieg", "las", "on", "bag"); s.pora("swit", 1.2); s.bag.matrix_world = Matrix.Translation((.28, -.66, .46)) @ Matrix.Rotation(-pi/2, 4, "Z") @ Matrix.Scale(.9, 4); s.czlek(o, (.28, -.62, .30), (0, 0, -pi/2), .98); s.sw(s.kl, 130, (2.4, 1.0, 2.0), (.4, -.6, 1.2), "#ffd0a0"); s.kam((mix(1.9, 1.7, p), mix(-.95, -.8, p), 1.28), (.4, -.60, 1.19), 30, t, fs=4); o.oko(1 if (d+.55) % 1 > .1 else 0); o.patrz(-.2, .1)
        elif u == "policja":
            s.zasyp(.62, .35, 1); s.pokaz("sw", "las", "tyl", "przod", "snieg", "pada", "pol"); s.pora("zlo", 1.3); s.platki(t, (1, 2, 0), (9, 9, 6), (.3, .2), .6, ile=300); f = int(t*3.2) % 2; [ukryj(x, i == f) for i, x in enumerate(s.radio_w)]; s.sw(s.kl, 190, (2.5+.6*f, 2.6, 3.0), (0, -.4, .9), "#2a5cff"); s.sw(s.sn, 500, (3.0, .8, 2.1), (.6, -.6, 1.1)); s.sw(s.kl2, 60, (4.5, -3, 4.5), (1, .5, 1.2), "#a9c8ff"); q = ss(p); s.kam((mix(4.0, 3.3, q), mix(-5.0, -4.4, q), mix(3.5, 3.1, q)), (1.5, .6, 1.25), 25, t, fs=10)
            for k in s.K["pol"].objects: pass
def mixhex(a, b, u): x = [int(a[i:i+2], 16) for i in (1, 3, 5)]; y = [int(b[i:i+2], 16) for i in (1, 3, 5)]; return "#"+"".join("%02x" % round(p+(q-p)*u) for p, q in zip(x, y))
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--klatki"); a.add_argument("--ujecia", action="store_true"); a.add_argument("--tylko"); a.add_argument("--czesc"); a.add_argument("--zakres"); a.add_argument("--co", type=int, default=1); a.add_argument("--skala", type=int, default=100); a.add_argument("--probki", type=int); a.add_argument("--out", default="/tmp/kl"); a = a.parse_args()
    w = Film(); r = w.sc.render; r.resolution_percentage = a.skala; r.image_settings.file_format = "PNG"; r.image_settings.compression = 30; os.makedirs(a.out, exist_ok=True)
    if a.probki: w.sc.cycles.samples = a.probki
    if a.ujecia or a.tylko: K = [round((ujecie(u[1])[1]*.4+ujecie(u[1])[2]*.6)*FPS) for u in UJ if not a.tylko or u[0] in a.tylko.split(",")]
    elif a.klatki: K = [int(float(x)) for x in a.klatki.split(",")]
    else: i, n = map(int, a.czesc.split("/")); X = [k for z in a.zakres.split(",") for k in range(int(z.split("-")[0]), int(z.split("-")[1])+1)] if a.zakres else range(0, N, a.co); K = [k for k in X if (k//a.co) % n == i]
    for f in K:
        p = f"{a.out}/{f:05d}.png"
        if os.path.exists(p): continue
        q = time(); w.stan(f/FPS); w.sc.cycles.seed = f; r.filepath = p; bpy.ops.render.render(write_still=True); print("klatka", f, ujecie(f/FPS)[0], round(time()-q, 1), flush=True)
