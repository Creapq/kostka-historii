"""Scena części 2: klatka i mieszkanie z „Nie otwieraj” + otwierane drzwi z obu stron, kabina windy, sala balowa, mama i trzeci tata."""
import sys
from pathlib import Path
TU = Path(__file__).resolve().parent; sys.path.insert(0, str(TU.parent.parent/"niety/film"))
import scena
from scena import *
import bmesh
scena.HERE = TU.parent.parent/"niety/film"

def powieki(p, kolor="#dca57c"):
    """Powieki: pełne zamknięcie i pół. p.mrug(0 | 1 | 2)."""
    S = mat(kolor, .5, sheen=.2); p.pow = ([], [])
    for o, _ in p.oczy:
        a = ball(.0655, (0, 0, 0), S, o, (1, .60, 1.13)); b = ball(.0655, (0, 0, 0), S, o, (1, .60, 1.13))
        bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, .002), plane_no=(0, 0, -1), clear_outer=True); bm.to_mesh(b.data); bm.free()
        box((.118, .006, .008), (0, .034, -.014), mat("#4a2f1f", .8), .002, a); p.pow[0].append(b); p.pow[1].append(a)
    def mrug(k):
        for i in (0, 1):
            for x in p.pow[i]:
                x.hide_render = k != i+1
                for c in x.children: c.hide_render = k != i+1
    p.mrug = mrug; mrug(0)

def bez_czapki(p):
    for o in list(p.glowa.children):
        if o.type == "MESH" and o.location.z > .38: bpy.data.objects.remove(o)
def stozek(p, kol, rot=(0, .18, 0)):  # czapeczka imprezowa
    e = empty((.03, 0, .52), p.glowa); e.rotation_euler = rot; cyl(.13, .34, (0, 0, .15), mat(kol, .3, metal=.5), e, r2=.01, seg=36)
    for i in range(3): cyl(.131-.036*i, .03, (0, 0, .03+.095*i), mat("#f4f0e6", .4), e, seg=36, r2=.121-.036*i)
    ball(.035, (0, 0, .33), mat("#f4f0e6", .9), e)

class Swiat2(Swiat):
    def __init__(s):
        super().__init__(); s.tata3(); s.bal(); powieki(s.tata); powieki(s.drugi)
        for m in bpy.data.materials:
            if m.use_nodes: m.cycles.emission_sampling = "NONE"
    def klatka(s):
        super().klatka(); Y0 = -3.3
        for o in list(bpy.context.scene.collection.objects):  # stara ściana z windą
            x, y, z = o.location
            if o.type == "MESH" and not o.parent and ((abs(y-(Y0-.1)) < .001 and abs(x-.3) < .001) or (abs(x+.62) < .001 and y < Y0+.12 and y > Y0) or (abs(x+.28) < .001 and y < Y0+.2)): bpy.data.objects.remove(o)
        kr = mat("#d8cfae", .85, bump=.25, bscale=18); lam = mat("#5f8a62", .28, coat=.35, bump=.1, bscale=9); pas = mat("#3f5f43", .3)
        def sc(x0, x1, y, g=.2):
            c, w = (x0+x1)/2, x1-x0; box((w, g, 1.4), (c, y, .7), lam, 0); box((w, g, 1.4), (c, y, 2.1), kr, 0); box((w, g+.006, .035), (c, y, 1.4), pas, 0)
        sc(-1.9, -1.09, Y0-.1); sc(-.15, 2.5, Y0-.1); box((.94, .2, .7), (-.62, Y0-.1, 2.45), kr, 0)
        R = mat("#4a4d48", .5, metal=.4)
        for x in (-1.11, -.13): box((.08, .26, 2.1), (x, Y0-.08, 1.05), R, .01)
        box((1.06, .26, .08), (-.62, Y0-.08, 2.12), R, .01)
        s.skrz = []; br = mat("#8a4a2c", .45, coat=.2, bump=.1)
        for x in (-1, 1):
            e = empty((-.62+x*.232, Y0-.03, 0)); s.skrz.append(e); box((.46, .05, 2.06), (0, 0, 1.04), br, .008, e); box((.10, .056, .7), (-x*.1, 0, 1.45), mat("#cfe6b8", .2, emit=1.2), .006, e); box((.02, .06, 2.04), (-x*.222, 0, 1.04), R, .004, e)
        # kabina
        K = mat("#8d9a86", .45, metal=.3, bump=.1); y = Y0-.95
        box((.06, 1.5, 2.3), (-1.16, y, 1.15), K, 0); box((.06, 1.5, 2.3), (-.08, y, 1.15), K, 0); box((1.2, .06, 2.3), (-.62, y-.72, 1.15), K, 0); box((1.2, 1.5, .06), (-.62, y, -.03), mat("#2c2f2c", .6), 0); box((1.2, 1.5, .06), (-.62, y, 2.33), K, 0)
        box((.5, .3, .03), (-.62, y, 2.28), mat("#e6ffd0", .4, emit=3), .01); s.w_lampa = light("AREA", (-.62, y+.1, 2.25), 0, "#d8ffb8", .5); s.w_przod = light("AREA", (-.62, Y0+.5, .5), 0, "#ff7a5a", .4, (math.radians(-115), 0, 0))
        # zewnętrzna ściana mieszkania z otworem
        sc(-1.6, -.47, .0, .03); sc(.47, 2.4, .0, .03); box((.94, .03, .72), (0, 0, 2.44), kr, 0)
        for x in (-.5, .5): box((.1, .06, 2.1), (x, -.02, 1.05), mat("#3a2417", .5), .01)
        box((1.1, .06, .1), (0, -.02, 2.12), mat("#3a2417", .5), .01)
        s.k_boczne = light("AREA", (0, -2.9, 2.3), 0, "#ffe2b8", .5, (math.radians(52), 0, 0))  # twarze od strony widza na klatce
        s.awar = light("AREA", (-1.3, -2.6, 2.3), 0, "#ff3a2a", .3, (math.radians(50), 0, math.radians(-40)))
        cu = bpy.data.curves.new("t", "FONT"); cu.body = "13"; cu.size = .13; cu.align_x = "CENTER"; cu.font = bpy.data.fonts.load(str(scena.HERE/"../../../kreska/fonty/Poppins-ExtraBold.ttf")); s._nr = cu
    def mieszkanie(s):
        super().mieszkanie(); d = s.drzwi
        for o in list(d.children):  # futryna zostaje w ścianie, gdy drzwi się otwierają
            if o.type != "MESH": continue
            vs = [v.co for v in o.data.vertices]; h = max(v.z for v in vs)-min(v.z for v in vs); w = max(v.x for v in vs)-min(v.x for v in vs)
            if (abs(w-.09) < .001 and abs(h-2.05) < .001) or abs(w-1.05) < .001: o.parent = None; o.location = o.location+Vector((-.46, .1, 0))
        dr = mat("#5a3018", .35, coat=.4, bump=.2); gz = mat("#c9a24a", .25, metal=1)
        box((.88, .03, 2.03), (.46, -.045, 1.02), dr, .008, d)
        for z, h in ((.5, .7), (1.45, .9)): box((.62, .02, h), (.46, -.063, z), mat("#4a2611", .35, coat=.4), .02, d)
        cyl(.016, .02, (.46, -.08, 1.55), gz, d, (math.pi/2, 0, 0)); s._nrm = gz; o = link(bpy.data.objects.new("t", s._nr), d, (.46, -.08, 1.70), (math.pi/2, 0, 0)); s._nr.materials.append(gz); s._nr.extrude = .004
        box((.05, .02, .22), (.83, -.065, 1.05), gz, .01, d); s.klamka2 = empty((.83, -.1, 1.1), d); box((.15, .024, .026), (-.055, -.02, 0), gz, .01, s.klamka2); cyl(.013, .07, (0, .01, 0), gz, s.klamka2, (math.pi/2, 0, 0))
        s.prog = [o for o in bpy.context.scene.collection.objects if o.type == "MESH" and not o.parent and abs(o.location.y-.15) < .001 and abs(o.location.z-.006) < .0001]
    def tata3(s):
        p = s.trzeci = Postac(kurtka="#17181d", szalik="#a01826"); bez_czapki(p); H = mat("#4a2f1f", .8, bump=.6, bscale=80); W = mat("#eeeae0", .7)
        for o in list(p.tors.children):  # bez śniegu i szalika: garnitur, koszula i mucha
            if o.type == "MESH" and (o.data.materials[0].name == mat("#ffffff", .9).name or o.location.z > .6 and o.location.y < .1 or abs(o.location.y-.2) < .001): bpy.data.objects.remove(o)
        box((.24, .02, .5), (0, .178, .42), W, .01, p.tors); box((.3, .3, .1), (0, .0, .65), W, .04, p.tors)
        for x in (-1, 1): box((.11, .03, .5), (x*.13, .188, .42), mat("#0c0c10", .25, coat=.4), .012, p.tors, rot=(0, -x*.16, 0)); box((.11, .05, .09), (x*.06, .2, .62), mat("#c01828", .3, coat=.3), .02, p.tors, rot=(0, x*.25, 0))
        box((.48, .44, .12), (0, -.005, .46), H, .055, p.glowa, seg=6); box((.5, .2, .2), (0, -.14, .37), H, .06, p.glowa, seg=5); stozek(p, "#c9a227", (0, .22, 0)); powieki(p); p.root.location = (0, 90, 0)
    def bal(s):
        e = s.sala = empty((40, 0, 0)); X = 40
        box((9, 9, .1), (0, 3, -.05), mat("#5a3320", .2, coat=.5), 0, e); box((9, .1, 4), (0, 6.5, 2), mat("#3a1838", .8), 0, e); box((9, 9, .1), (0, 3, 3.4), mat("#1a0f1e", .9), 0, e)
        for x in (-4, 4): box((.1, 9, 4), (x, 3, 2), mat("#3a1838", .8), 0, e)
        rnd = random.Random(8); s.zar = []
        for r in range(4):
            for i in range(17): x = -3.6+i*.45; s.zar.append(ball(.035, (x, 6.2-r*1.3, 2.75-.35*math.sin((i % 8)/8*math.pi)), mat(("#ffd27a", "#ff8ac0", "#8ac8ff")[(i+r) % 3], .4, emit=9), e, seg=8))
        for i in range(16): ball(.17+.05*rnd.random(), (rnd.uniform(-2.6, 2.6), rnd.uniform(3.2, 6), rnd.uniform(1.9, 3.1)), mat(rnd.choice(("#d4af37", "#b8b8c4", "#c2185b", "#5b2a86")), .18, coat=.8), e, (1, 1, 1.15))
        ball(.32, (.3, 4, 2.9), mat("#dfe4ee", .08, metal=1), e)
        s.tlum = []
        for i in range(9):  # tancerze w tle
            x = (-2.4+i*.6)+rnd.uniform(-.1, .1); y = 4.3+rnd.random()*1.4; q = empty((x, y, 0), e); k = mat(rnd.choice(("#7a2e5b", "#2c3e6b", "#25252c", "#8a6a2a", "#1f5f58")), .5); box((.48, .3, .75), (0, 0, 1.15), k, .08, q, seg=4); box((.36, .26, .8), (0, 0, .4), mat("#1b1b22", .8), .05, q); box((.38, .36, .38), (0, 0, 1.75), mat(rnd.choice(("#e8b48c", "#d9a07a", "#f0c8a8")), .5), .08, q, seg=4); box((.42, .4, .16), (0, .02, 1.93), mat(rnd.choice(("#3a2417", "#1a1a1a", "#b58a4a")), .8), .06, q, seg=4); s.tlum.append((q, x, i))
        m = s.mama = Postac(kurtka="#a8235f", szalik="#f0c8a8", wlos="#8c4a22", skora="#f0c0a0"); bez_czapki(m); H = mat("#8c4a22", .6, bump=.6, bscale=60)
        for o in list(m.glowa.children):
            if o.type == "MESH" and abs(o.location.z-.108) < .002: bpy.data.objects.remove(o)
        for o in list(m.tors.children):
            if o.type == "MESH" and (o.data.materials[0].name == mat("#ffffff", .9).name or abs(o.location.y-.2) < .001 or abs(o.location.y-.182) < .001): bpy.data.objects.remove(o)
        box((.52, .46, .16), (0, -.01, .47), H, .07, m.glowa, seg=6); box((.44, .05, .1), (-.02, .215, .415), H, .024, m.glowa, rot=(0, .1, 0)); box((.54, .2, .62), (0, -.17, .18), H, .08, m.glowa, seg=6)
        for x in (-1, 1): box((.09, .36, .6), (x*.265, -.02, .17), H, .04, m.glowa, seg=5); ball(.022, (x*.25, .18, .05), mat("#f0cf60", .15, metal=1), m.glowa, seg=12)
        m.usta.data.materials[0] = mat("#b01030", .3); stozek(m, "#3a7bd5", (0, -.2, 0)); powieki(m, "#c97a8a"); m.root.location = (X, 90, 0)
        s.b1 = light("AREA", (X-.3, -.5, 2.3), 45, "#ffd9b0", .6, (math.radians(50), 0, 0)); s.b2 = light("AREA", (X-2, 3, 3.2), 180, "#ff4fa0", 1, (0, math.radians(-15), 0)); s.b3 = light("AREA", (X+2, 4, 3.2), 180, "#4f8cff", 1, (0, math.radians(15), 0))
