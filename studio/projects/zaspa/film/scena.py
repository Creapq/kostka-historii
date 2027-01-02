"""Scena 3D filmu „Przeżyłbyś?”: las w Szwecji, zasypane auto (z przekrojem), człowiek w śpiworze, wędrowiec, skutery, niedźwiedź."""
from klocki import *
import klocki
import numpy as np
pi = math.pi; rad = math.radians
cl = lambda x: max(0., min(1., x)); ss = lambda x: (lambda u: u*u*(3-2*u))(cl(x)); mix = lambda a, b, u: a+(b-a)*u
def kolekcja(n): c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); klocki.KOL[0] = c; return c
def kreska(p, m, gr, parent=None, loc=None, rot=None, cyk=False):
    cu = bpy.data.curves.new("l", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = gr; cu.bevel_resolution = 3; cu.use_fill_caps = True; s = cu.splines.new("POLY"); s.points.add(len(p)-1); s.use_cyclic_u = cyk
    for q, a in zip(s.points, p): q.co = (*a, 1)
    cu.materials.append(m); return link(bpy.data.objects.new("l", cu), parent, loc, rot)
okrag = lambda r, n=48: [(r*math.cos(i/n*math.tau), 0, r*math.sin(i/n*math.tau)) for i in range(n)]
def ukryj(o, h):
    o.hide_render = h
    for c in o.children: ukryj(c, h)
def szklo():
    m = bpy.data.materials.new("szklo"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (.80, .88, .93, 1); g = nt.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .08; x = nt.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = .07
    nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m
def siatka(n, m):
    o = link(bpy.data.objects.new(n, bpy.data.meshes.new(n))); o.data.materials.append(m); return o
def ustaw(o, v, f, gl=True):
    me = o.data; me.clear_geometry(); me.from_pydata(v, [], f); me.polygons.foreach_set("use_smooth", [gl]*len(me.polygons)); me.update()
_rng = np.random.default_rng(4); _fz = _rng.uniform(0, 6.28, 12); _fx = _rng.uniform(-1, 1, (12, 2))
def szum(x, y, k=1.0): return sum(np.sin((x*_fx[i, 0]+y*_fx[i, 1])*k*(1.4+i*.45)+_fz[i])/(1+i*.5) for i in range(12))/4
def profil(y):  # wysokość blachy auta wzdłuż osi
    return np.interp(y, [-2.1, -2.0, -1.62, .55, 1.15, 2.05, 2.1], [.95, .97, 1.47, 1.47, .99, .93, .9])
CIECIE = .15

class Czlowiek:
    """Głowa w czapce z pomponem, ruda broda, szron. Patrzy w +Y; korpus w parce."""
    def __init__(s, kaptur=False):
        s.root = empty(); r = s.root; S = mat("#e2ab8c", .5, sheen=.2); s.S = S; P = mat("#c8871f" if not kaptur else "#2d5a4a", .9, bump=.5, bscale=60); P2 = mat("#8f5d12" if not kaptur else "#1d3f34", .9, bump=.5, bscale=60)
        s.tors = empty((0, 0, 0), r); t = s.tors
        for i in range(4): box((.52, .36, .17), (0, 0, .08+i*.15), P if i % 2 else P2, .07, t, seg=5)
        s.ram = []
        for x in (-1, 1):
            a = empty((x*.31, 0, .58), t); s.ram.append(a)
            for i in range(3): box((.17, .2, .17), (0, 0, -.06-i*.15), P if i % 2 else P2, .06, a, seg=5)
            box((.14, .17, .15), (0, .01, -.52), mat("#3a2b22", .9), .05, a, seg=5)
        s.glowa = empty((0, 0, .68), t); g = s.glowa; box((.42, .38, .42), (0, 0, .24), S, .10, g, seg=6)
        C = mat("#a8323a" if not kaptur else "#2d5a4a", .95, bump=1, bscale=90, sheen=.5); box((.46, .43, .2), (0, -.01, .42), C, .09, g, seg=6); box((.475, .445, .09), (0, -.01, .34), mat("#e9e3d4" if not kaptur else "#b99a6a", .98, bump=1, bscale=90), .035, g, seg=5); ball(.07, (0, -.01, .55), mat("#e9e3d4" if not kaptur else "#2d5a4a", .98, bump=1, bscale=60), g)
        if kaptur: box((.50, .36, .5), (0, -.07, .24), P, .12, g, seg=6); box((.44, .2, .16), (0, .12, .07), mat("#b9452f", .95, bump=1, bscale=90), .06, g, seg=5)
        else:
            H = mat("#9c4f22", .95, bump=1, bscale=70); box((.40, .12, .15), (0, .145, .075), H, .05, g, seg=5); box((.20, .05, .045), (0, .2, .135), H, .02, g); [box((.06, .22, .18), (x*.2, .06, .15), H, .025, g) for x in (-1, 1)]
            W = mat("#eaf3fa", .6, bump=1, bscale=120); rr = random.Random(2); s.szron = [ball(rr.uniform(.007, .014), (rr.uniform(-.18, .18), .205+rr.uniform(-.005, .006), rr.uniform(.02, .135)), W, g, seg=8) for _ in range(60)]
            box((.14, .012, .016), (0, .206, .10), mat("#4a1518", .6), .006, g)
        W = mat("#f4f6f8", .1, emit=.05, coat=1); B = mat("#050507", .06, coat=1); I = mat("#5b8fb0" if not kaptur else "#4a3a2a", .2); s.oczy = []; s.pow = []
        for x in (-.095, .095):
            o = empty((x, .178, .245), g); ball(.05, (0, 0, 0), W, o, (1, .45, 1.05)); p = empty((0, 0, 0), o); ball(.027, (0, .016, 0), I, p, (1, .3, 1)); ball(.0155, (0, .0225, 0), B, p, (1, .3, 1)); ball(.006, (.008, .028, .010), mat("#ffffff", .1, emit=3), p); s.oczy.append((o, p)); s.pow.append(ball(.0555, (x, .178, .245), S, g, (1, .5, 1.08)))
            box((.10, .03, .026), (x, .195, .315), mat("#9c4f22" if not kaptur else "#3a2a1c", .95), .011, g)
        box((.07, .09, .085), (0, .215, .175), mat("#d98a72", .5, sheen=.2), .03, g, seg=5)
    def oko(s, k):
        for o, p in s.oczy: o.scale = (1, max(.25, min(1, k)), max(.9, k))
        for q, (o, p) in zip(s.pow, s.oczy): q.location.z = .245+.115*cl(k)**.8; q.location.y = .178-.035*cl(k); q.hide_render = k >= .98
    def patrz(s, x, z):
        for o, p in s.oczy: p.location = (x*.022, 0, z*.022)

class Swiat:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; s.sc = sc
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; s.niebo = w.node_tree.nodes["Background"]
        sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
        cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 10; cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; cy.caustics_refractive = False; sc.render.use_persistent_data = False
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
        kolekcja("kam"); cd = bpy.data.cameras.new("k"); s.cam = link(bpy.data.objects.new("k", cd)); sc.camera = s.cam; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 24; cd.clip_start = .01; cd.dof.use_dof = True; s.cd = cd
        s.SN = mat("#e8f0f8", .75, bump=.25, bscale=18, sheen=.3); s.K = {}
        s.drzewa(); s.auto(); s.sniegi(); s.ludzie(); s.dodatki(); s.swiatla()
        for m in bpy.data.materials:
            if m.use_nodes: m.cycles.emission_sampling = "NONE"
    def pokaz(s, *n):
        for k, c in s.K.items(): c.hide_render = k not in n
    def drzewa(s):
        s.K["las"] = kolekcja("las"); wz = []
        for v in range(3):
            c = bpy.data.collections.new(f"sosna{v}"); klocki.KOL[0] = c; r = random.Random(v); cyl(.13, 1.6, (0, 0, .6), mat("#2a1d18", .95, bump=1, bscale=30), seg=10)
            for i in range(6): R = (1.25-i*.19)*(1+.1*v); z = 1.35+i*.72; cyl(R, .95, (0, 0, z), mat("#14302f", .95, bump=1, bscale=25), seg=11, r2=.10, rot=(r.uniform(-.05, .05), r.uniform(-.05, .05), r.random()*3)); cyl(R*.86, .74, (r.uniform(-.06, .06), 0, z+.20), s.SN, seg=11, r2=.06, rot=(r.uniform(-.1, .1), r.uniform(-.1, .1), r.random()*3))
            wz.append(c)
        klocki.KOL[0] = s.K["las"]; r = random.Random(11); s.sosny = []
        for i in range(230):
            x, y = r.uniform(-24, 24), r.uniform(-20, 30)
            if abs(x+.3*math.sin(y*.3)) < 3.0+.05*abs(y) or math.hypot(x, y) < (9.2 if y > -1 else 5.6) or math.hypot(x-2, y-10) < 4.2: continue
            e = empty((x, y, -.1)); e.instance_type = "COLLECTION"; e.instance_collection = wz[i % 3]; e.rotation_euler[2] = r.random()*6; k = r.uniform(.8, 1.9); e.scale = (k, k, k*r.uniform(.95, 1.3)); s.sosny.append(e)
    def auto(s):
        R = mat("#a63a2c", .35, coat=.6); D = mat("#15171c", .7); G = mat("#31353d", .9, bump=.3, bscale=90); s.G = G; T = mat("#43506a", .95, bump=.8, bscale=120, sheen=.4); C = mat("#c9ced6", .2, metal=1); Sz = s.Sz = szklo()
        def nadw(k, a, b):  # wspólne boki, dach i podłoga między y=a i y=b
            L = b-a; m = (a+b)/2
            for x in (-1, 1): box((.09, L, .62), (x*.82, m, .64), R, .03, rot=None); box((.02, L, .05), (x*.868, m, .66), D, .004); box((.05, L, .05), (x*.80, m, .965), D, .01)
            box((1.66, L, .09), (0, m, .34), D, .01); box((1.60, L, .02), (0, m, .395), G, 0)
        s.K["tyl"] = kolekcja("tyl"); nadw("tyl", -2.05, CIECIE); box((1.56, 1.77, .07), (0, -.735, 1.44), R, .03); box((1.48, 1.72, .02), (0, -.735, 1.395), mat("#b9b3a4", .95), 0)
        box((1.72, .09, .62), (0, -2.07, .64), R, .03); box((1.5, .03, .05), (0, -1.85, 1.2), D, .01, rot=(-.72, 0, 0))
        for x in (-1, 1): box((.07, .07, .55), (x*.78, -1.85, 1.20), R, .02, rot=(-.64, -x*.06, 0)); box((.07, .09, .5), (x*.79, -.10, 1.2), R, .02, rot=(0, -x*.05, 0)); box((.07, .08, .5), (x*.79, -1.15, 1.2), R, .02, rot=(0, -x*.05, 0)); box((.2, .03, .14), (x*.66, -2.12, .76), mat("#ff2a1a", .3, emit=0), .02)
        s.tylne = [box((.18, .02, .11), (x*.66, -2.135, .76), m_, .01) for x, m_ in ((-1, mat("#ff2410", .3, emit=7)), (1, mat("#ff2410", .3, emit=7)))]
        box((1.74, .12, .14), (0, -2.12, .44), D, .04); box((.44, .02, .11), (0, -2.125, .66), mat("#e8e8e0", .5), .01)
        s.szyby = [box((.008, .97, .44), (x*.80, -.62, 1.19), Sz, 0, rot=(0, -x*.05, 0)) for x in (-1, 1)]; [box((.008, .55, .36), (x*.80, -1.47, 1.17), Sz, 0, rot=(0, -x*.05, 0)) for x in (-1, 1)]; box((1.46, .008, .62), (0, -1.83, 1.21), Sz, 0, rot=(-.64, 0, 0))
        for y in (-1.35,):
            for x in (-1, 1): cyl(.33, .2, (x*.78, y, .30), D, rot=(0, pi/2, 0)); cyl(.17, .21, (x*.785, y, .30), C, rot=(0, pi/2, 0), seg=18)
        # kanapa z tyłu
        box((1.46, .55, .22), (0, -.72, .52), T, .07, seg=5); box((1.46, .18, .58), (0, -1.06, .83), T, .07, rot=(.16, 0, 0), seg=5); [box((.3, .1, .18), (x*.42, -1.12, 1.17), T, .05, seg=4) for x in (-1, 1)]
        s.rura = cyl(.035, .3, (-.5, -2.18, .30), mat("#8d9299", .35, metal=1), rot=(pi/2, 0, 0), seg=24); s.rura2 = cyl(.028, .01, (-.5, -2.331, .30), mat("#050505", 1), rot=(pi/2, 0, 0), seg=24)
        s.K["przod"] = kolekcja("przod"); nadw("przod", CIECIE, 2.05); box((1.56, .42, .07), (0, .35, 1.44), R, .03); box((1.48, .40, .02), (0, .35, 1.395), mat("#b9b3a4", .95), 0)
        box((1.72, .95, .07), (0, 1.58, .955), R, .035, rot=(-.05, 0, 0)); box((1.72, .09, .55), (0, 2.07, .64), R, .03); box((1.74, .12, .14), (0, 2.12, .44), D, .04); box((.9, .03, .16), (0, 2.12, .74), D, .02)
        for x in (-1, 1): box((.07, .07, .80), (x*.77, .84, 1.21), R, .02, rot=(.90, 0, 0)); cyl(.33, .2, (x*.78, 1.35, .30), D, rot=(0, pi/2, 0)); cyl(.17, .21, (x*.785, 1.35, .30), C, rot=(0, pi/2, 0), seg=18); box((.008, .72, .42), (x*.80, .30, 1.19), Sz, 0, rot=(0, -x*.05, 0))
        s.lampyG = [cyl(.085, .03, (x*.62, 2.125, .75), mat("#fff0c8", .3, emit=9), rot=(pi/2, 0, 0), seg=24) for x in (-1, 1)]
        s.K["kab"] = kolekcja("kab"); box((1.56, .42, .26), (0, 1.02, .88), G, .07, seg=5); box((.52, .1, .12), (-.38, .82, 1.03), D, .04)
        s.zeg = [quad(.17, .085, (-.47+i*.19, .765, 1.03), m_) for i, m_ in enumerate((mat("#ff9a2e", .5, emit=2.2), mat("#ff7a1e", .5, emit=1.4)))]; box((.26, .03, .1), (.10, .80, .90), D, .01); s.radio = quad(.15, .04, (.10, .783, .91), mat("#1b0d04", .5))
        cu = bpy.data.curves.new("t", "FONT"); cu.body = "02:10"; cu.size = .046; cu.align_x = "CENTER"; cu.font = bpy.data.fonts.load(str(HERE/"../../../kreska/fonty/Poppins-ExtraBold.ttf")); cu.materials.append(mat("#ffa030", .5, emit=5)); s.godz = link(bpy.data.objects.new("t", cu), None, (.10, .781, .894), (pi/2, 0, 0))
        for x in (.36, .60): box((.16, .03, .07), (x, .80, .95), D, .01)
        s.kier = empty((-.38, .60, .96)); s.kier.rotation_euler = (-.42, 0, 0); kreska(okrag(.175), D, .016, s.kier, cyk=True); box((.11, .04, .08), (0, 0, 0), D, .02, s.kier); [box((.13, .018, .03), (x*.10, 0, 0), D, .006, s.kier) for x in (-1, 1)]; box((.03, .018, .13), (0, 0, -.1), D, .006, s.kier)
        for x in (-1, 1): box((.5, .5, .18), (x*.38, .12, .52), T, .07, seg=5); box((.5, .16, .62), (x*.38, -.16, .84), T, .07, rot=(.16, 0, 0), seg=5)
        box((.22, .025, .065), (0, .62, 1.33), D, .02); quad(.20, .05, (0, .605, 1.33), mat("#3a4656", .1, metal=.8)); box((1.46, .008, .78), (0, .85, 1.22), Sz, 0, rot=(.90, 0, 0))
        M = mat("#3b5a86", .95, bump=1, bscale=120, sheen=.5); M2 = mat("#e7e2d6", .95, bump=1, bscale=120); s.Mt = M; s.rece = []
        s.K["rece"] = kolekcja("rece")
        for x in (-1, 1):
            e = empty((-.38+x*.17, .58, 1.0)); s.rece.append(e); box((.10, .09, .13), (0, -.01, .01), M, .04, e, seg=5); box((.045, .06, .08), (-x*.055, -.01, .03), M, .02, e, seg=5); box((.115, .11, .05), (0, -.04, -.075), M2, .02, e, rot=(.5, 0, 0)); box((.12, .34, .12), (x*.05, -.20, -.16), mat("#2c3340", .9, bump=.5, bscale=60), .05, e, rot=(.55, 0, x*.25), seg=5)
        s.kulka = empty((0, 0, 0)); rr = random.Random(5); [ball(rr.uniform(.03, .05), (rr.uniform(-.055, .055), rr.uniform(-.04, .04), rr.uniform(0, .05)), s.SN, s.kulka, seg=14) for _ in range(16)]
    def sniegi(s):
        s.K["snieg"] = kolekcja("snieg"); s.out = siatka("out", s.SN); s.cap = siatka("cap", s.SN); s.K["sekcja"] = kolekcja("sekcja"); s.sek = siatka("sek", mat("#b9d3ee", .8, bump=.5, bscale=14)); box((40, .1, 12), (0, CIECIE-.025, -6), mat("#9a7458", 1, bump=1, bscale=8), 0); rr = random.Random(8); [ball(rr.uniform(.05, .16), (rr.uniform(-3, 3), CIECIE, rr.uniform(-1.6, -.18)), mat(rr.choice(("#8b8f98", "#6f7680", "#a59a8c")), .9, bump=.5, bscale=20), None, (1.3, .6, .8), 14) for _ in range(38)]
        xs = np.concatenate([np.linspace(-26, -4, 24)[:-1], np.linspace(-4, 4, 101), np.linspace(4, 26, 24)[1:]]); ys = np.concatenate([np.linspace(-22, -5, 18)[:-1], np.linspace(-5, 5, 126), np.linspace(5, 32, 28)[1:]]); i0 = int(np.argmin(abs(ys-CIECIE))); ys[i0] = CIECIE
        for v in (-.89, .89): xs[int(np.argmin(abs(xs-v)))] = v
        for v in (-2.18, 2.18): ys[int(np.argmin(abs(ys-v)))] = v
        s.gx, s.gy = np.meshgrid(xs, ys, indexing="ij"); s.i0 = i0
        s.cx, s.cy = np.meshgrid(np.linspace(-.885, .885, 37), np.linspace(-2.17, 2.17, 90), indexing="ij"); s.cj = int(np.argmin(abs(s.cy[0]-CIECIE))); s.cy[:, s.cj] = CIECIE
        s.K["pada"] = kolekcja("pada"); s.pl = siatka("pl", mat("#f4f9ff", .6, emit=.35)); r = np.random.default_rng(9); s.pf = r.uniform(0, 1, (900, 3)); s.pr = r.uniform(.004, .010, 900); s._sn = None
    def pole(s, X, Y, L, wykop):
        dx = np.maximum(abs(X)-.88, 0); dy = np.maximum(abs(Y)-2.14, 0); d = np.hypot(dx, dy)
        h0 = .06+1.62*L**1.15; h = h0+.10*szum(X, Y, .9)*(.4+L)+.35*np.clip((np.hypot(X, Y)-5)/12, 0, 1)*(1+szum(X, Y, .35)); h = h-.10*np.exp(-d*5)*(1-L)+.62*L*L*np.exp(-d*.9)-.60*L*(1-np.exp(-d*.5))
        if wykop: q = np.clip(1-np.hypot((X-1.6)/1.5, (Y+.62)/1.35), 0, 1); h = h-(h-.55)*np.clip(q*2.4, 0, 1)*wykop
        return h
    def zasyp(s, L, szyba=0., wykop=0., ciecie=False):
        """L 0..1 ile śniegu, szyba 0..1 śnieg na przedniej szybie, wykop 0..1 odkopany prawy bok"""
        k = (round(L, 4), round(szyba, 3), round(wykop, 3), ciecie)
        if k == s._sn: return
        s._sn = k; X, Y = s.gx, s.gy; h = s.pole(X, Y, L, wykop)
        wn = (abs(X) < .88) & (abs(Y) < 2.17); Z_ = np.where(wn, -.6, h); ny = s.i0+1 if ciecie else X.shape[1]; nx = X.shape[0]
        I = np.arange(nx*ny).reshape(nx, ny); V = np.stack([X[:, :ny], Y[:, :ny], Z_[:, :ny]], -1).reshape(-1, 3); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); ustaw(s.out, V.tolist(), F.tolist())
        x, y = s.cx, s.cy; e = np.clip((.885-abs(x))/.16, 0, 1)*np.clip((2.17-abs(y))/.2, 0, 1); e = np.sqrt(1-(1-e)**2); g = np.interp(y, [.45, .6, 1.1, 1.25], [1, 0, 0, 1]); g = np.maximum(g, szyba); th = (.03+.70*L**1.1)*(1+.22*szum(x+9, y, 1.7)); c = profil(y)-.02+th*e*g; hp = s.pole(x, y, L, wykop); hp = np.where(g > .5, hp, 0); q_ = np.clip((hp-c)/.05, 0, 1)*(hp > profil(y)+.02); c = np.maximum(c, hp*(q_ > 0)); th = np.where(q_ > 0, 1, th); e = np.where(q_ > 0, 1, e)
        nj = s.cj+1 if ciecie else x.shape[1]; ni = x.shape[0]; I = np.arange(ni*nj).reshape(ni, nj); V = np.stack([x[:, :nj], y[:, :nj], c[:, :nj]], -1).reshape(-1, 3); ustaw(s.cap, V.tolist(), (lambda F_, q: F_[(q[:-1, :-1]+q[1:, :-1]+q[1:, 1:]+q[:-1, 1:]) > .012])(np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1), (th*e*g)[:, :nj]).tolist())
        if ciecie:
            xs = X[:, 0]; zo = Z_[:, s.i0]; v = []; f = []
            def slup(a, b, l0, h0_, l1, h1): n = len(v); v.extend([(a, CIECIE+.02, l0), (b, CIECIE+.02, l1), (b, CIECIE+.02, h1), (a, CIECIE+.02, h0_)]); f.append((n, n+1, n+2, n+3))
            for i in range(len(xs)-1):
                if not (wn[i, s.i0] or wn[i+1, s.i0]): slup(xs[i], xs[i+1], -.1, zo[i], -.1, zo[i+1])
            b = [i for i in range(len(xs)) if wn[i, s.i0]]; slup(xs[b[0]-1], -.88, -.1, min(1.40, zo[b[0]-1]), -.1, min(1.40, zo[b[0]-1])); slup(.88, xs[b[-1]+1], -.1, min(1.40, zo[b[-1]+1]), -.1, min(1.40, zo[b[-1]+1])); slup(-.88, .88, -.1, .295, -.1, .295)
            cz = c[:, s.cj]; [slup(x[i, 0], x[i+1, 0], 1.475 if abs(x[i, 0]) < .78 else 1.40, cz[i], 1.475 if abs(x[i+1, 0]) < .78 else 1.40, cz[i+1]) for i in range(ni-1) if cz[i] > 1.475 or cz[i+1] > 1.475]; ustaw(s.sek, v, f, False)
    def platki(s, t, srodek=(0, 0, 0), zas=(7, 7, 5), wiatr=(1.2, .3), v=1.1, bez=None, ile=900):
        """padający śnieg w pudełku wokół `srodek`; bez=(x0,x1,y0,y1,z1) wycina wnętrze auta"""
        z = np.array(zas); r = np.array([wiatr[0]*t, wiatr[1]*t, -v*t]); p = ((s.pf[:ile]*z+r*(1+s.pf[:ile, 2:3]*.5)) % z)-z/2+np.array(srodek); p[:, 2] += z[2]/2; p[:, 0] += .08*np.sin(t*2+s.pf[:ile, 1]*30)
        if bez: p = np.where(((p[:, 0] > bez[0]) & (p[:, 0] < bez[1]) & (p[:, 1] > bez[2]) & (p[:, 1] < bez[3]) & (p[:, 2] < bez[4]))[:, None], np.array([[0, 0, -50.]]), p)
        kam = np.array(s.cam.location); bl = np.linalg.norm(p-kam, axis=1) < 1.1; p[bl] = [0, 0, -50]
        o = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]); V = (p[:, None]+o[None]*s.pr[:ile, None, None]).reshape(-1, 3); f0 = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); F = (np.arange(ile)[:, None, None]*6+f0[None]).reshape(-1, 3); ustaw(s.pl, V.tolist(), F.tolist())
    def ludzie(s):
        s.K["on"] = kolekcja("on"); s.on = Czlowiek(); s.K["bag"] = kolekcja("bag"); s.bag = empty((0, 0, 0)); B = mat("#2e6e6a", .85, bump=.6, bscale=40, sheen=.3); B2 = mat("#235450", .85, bump=.6, bscale=40, sheen=.3)
        for i in range(8): u = i/7; w = .46-.16*u; box((w, .40-.1*u, .175), (0, 0, .48-i*.142), B if i % 2 else B2, .075, s.bag, seg=5)
        box((.5, .2, .46), (0, -.14, .80), B2, .09, s.bag, seg=5); kreska([(.0, .20, .5), (.0, .17, 0), (0, .15, -.4)], mat("#d9c27a", .3, metal=.8), .006, s.bag)
        s.K["wed"] = kolekcja("wed"); s.wed = Czlowiek(True); s.nogi = []
        for x in (-1, 1): e = empty((x*.13, 0, .03), s.wed.tors); s.nogi.append(e); [box((.19, .22, .2), (0, 0, -.09-i*.17), mat("#26324a", .9, bump=.4, bscale=60), .05, e, seg=4) for i in range(3)]; box((.2, .3, .16), (0, .04, -.58), mat("#1b1411", .8), .05, e)
        box((.40, .22, .48), (0, -.27, .34), mat("#7d6a3c", .9, bump=.5, bscale=50), .08, s.wed.tors, seg=5)
    def dodatki(s):
        s.K["sku"] = kolekcja("sku"); s.sku = []
        for i, (c, c2) in enumerate((("#e0a21c", "#20242c"), ("#2d7fc0", "#20242c"))):
            e = empty(); Q = mat(c, .3, coat=.7); D = mat(c2, .6); box((.46, 1.0, .26), (0, .35, .42), Q, .1, e, seg=5); box((.34, .9, .24), (0, -.55, .48), D, .08, e, seg=4); box((.44, 1.6, .2), (0, -.35, .2), D, .09, e); box((.44, .05, .28), (0, .55, .68), mat("#9fc0d8", .1, coat=1), .02, e, rot=(-.5, 0, 0)); [box((.1, .9, .04), (x*.38, .55, .06), D, .015, e) for x in (-1, 1)]; L = cyl(.085, .03, (0, .865, .46), mat("#fffbe8", .3, emit=22), e, rot=(pi/2, 0, 0))
            P = mat(("#c0392b", "#e07b24")[i], .85, bump=.4, bscale=60); box((.48, .32, .6), (0, -.35, .92), P, .1, e, seg=5); [box((.15, .5, .15), (x*.27, -.08, .98), P, .05, e, rot=(-.35, 0, -x*.12), seg=4) for x in (-1, 1)]; [box((.18, .55, .18), (x*.2, -.1, .6), D, .06, e, rot=(.25, 0, 0)) for x in (-1, 1)]; ball(.21, (0, -.32, 1.38), mat(("#f2f2f2", "#23262e")[i], .2, coat=1), e, (1, 1.08, 1.05)); box((.30, .1, .13), (0, -.14, 1.40), mat("#1a2634", .05, metal=.6, coat=1), .045, e, seg=5); s.sku.append(e)
        s.K["rek"] = kolekcja("rek"); s.rek = empty(); M = mat("#1f2126", .8, bump=.5, bscale=90); box((.06, .15, .17), (0, 0, 0), M, .028, s.rek, seg=5); [box((.055, .032, .1), (0, -.057+i*.038, .12), M, .014, s.rek) for i in range(4)]; box((.055, .1, .045), (0, -.1, .03), M, .018, s.rek, rot=(.6, 0, 0)); box((.1, .18, .12), (.02, 0, -.13), mat("#e0a21c", .6), .04, s.rek); box((.13, .2, .6), (.06, 0, -.45), mat("#c0392b", .85, bump=.4, bscale=60), .06, s.rek, rot=(0, -.15, 0)); s.warstwa = siatka("warstwa", s.SN)
        # kask za szybą
        s.K["kask"] = kolekcja("kask"); s.kask = empty(); ball(.22, (0, 0, 0), mat("#f2f2f2", .2, coat=1), s.kask, (1.05, 1, 1.05)); box((.12, .30, .14), (-.17, 0, .02), mat("#1a2634", .05, metal=.6, coat=1), .05, s.kask, seg=5); box((.3, .5, .4), (.05, 0, -.42), mat("#c0392b", .85, bump=.4, bscale=60), .1, s.kask, seg=5)
        # niedźwiedź w gawrze
        s.K["mis"] = kolekcja("mis"); c = s.mis = empty((40, 0, 0)); F = mat("#5a3822", .98, bump=1, bscale=45, sheen=.6); F2 = mat("#7a5233", .98, bump=1, bscale=45, sheen=.6); s.brz = ball(.62, (.15, 0, .48), F, c, (1.15, .85, .82), 40); ball(.40, (.75, -.1, .36), F, c, (1, .9, .85)); g = s.misg = empty((-.52, -.30, .33), c); box((.46, .44, .40), (0, 0, 0), F, .15, g, seg=6); box((.24, .24, .19), (-.02, -.27, -.08), F2, .08, g, seg=5); box((.1, .05, .07), (-.02, -.40, -.02), mat("#0c0808", .2, coat=1), .025, g); [ball(.095, (x*.18, .04, .2), F, g, (1, .6, 1)) for x in (-1, 1)]; [kreska([(x*.12-.045, -.222, .05), (x*.12, -.232, .035), (x*.12+.045, -.222, .05)], mat("#120a06", .5), .009, g) for x in (-1, 1)]; [box((.22, .5, .18), (-.35+i*.42, -.48, .11), F, .08, c, rot=(0, 0, .3-i*.5), seg=5) for i in range(2)]
        o = ball(1.75, (0, .35, .55), s.SN, c, (1, .95, .80), 64); me = o.data; import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.y < -.75], context="VERTS"); b.to_mesh(me); b.free(); box((14, 14, .1), (0, 0, -.06), mat("#3a2a20", 1, bump=1, bscale=10), 0, c)
        # lusterko wody: tabliczki nie potrzebne; policja
        s.K["pol"] = kolekcja("pol"); s.radio_w = [box((.28, .1, .1), (3.0+x*.16, 3.05, 2.38), m_, .03) for x, m_ in ((-1, mat("#1a4bff", .3, emit=14)), (1, mat("#1a4bff", .3, emit=14)))]; p = empty((3.0, 3.0, .72)); W = mat("#e9edf2", .3, coat=.6); box((1.7, 4, .6), (0, 0, .7), W, .12, p, seg=5); box((1.5, 2, .55), (0, -.1, 1.28), mat("#1b2430", .1, coat=1), .15, p, seg=5); box((1.72, 4.02, .16), (0, 0, .78), mat("#1f55c4", .4), .02, p); [box((.15, .3, .14), (-.88, y, .8), mat("#f0d21c", .4), .01, p) for y in (-1.5, -.9, -.3, .3, .9, 1.5)]
    def swiatla(s):
        kolekcja("sw"); s.K["sw"] = klocki.KOL[0]; s.ks = light("SUN", (0, 0, 10), 1, "#9cc0ff", .06, (rad(48), 0, rad(35))); s.refl = [light("SPOT", (x*.62, 2.2, .78), 0, "#ffe2ae", .05, (rad(84), 0, 0)) for x in (-1, 1)]
        for l in s.refl: l.data.spot_size = rad(62); l.data.spot_blend = .7
        s.wn = light("POINT", (0, -.35, 1.28), 0, "#ffb45c", .12); s.pul = light("AREA", (-.35, .68, 1.0), 0, "#ff9a3c", .3, (rad(100), 0, pi)); s.kl = light("AREA", (0, 0, 3), 0, "#bcd6ff", 1.2); s.kl2 = light("AREA", (0, 0, 3), 0, "#bcd6ff", .5); s.cz = light("POINT", (0, -2.5, .7), 0, "#ff2a14", .15); s.sn = light("SPOT", (0, 0, 2), 0, "#fff2d0", .05); s.sn.data.spot_size = rad(50); s.sn.data.spot_blend = .8
        for o in klocki.KOL[0].objects: o.visible_camera = o.visible_glossy = False
        # zorza i kłęby pary
        s.K["zorza"] = kolekcja("zorza"); m = bpy.data.materials.new("zorza"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); O_ = nt.nodes.new("ShaderNodeOutputMaterial"); uv = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs["UV"], sep.inputs[0]); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(sep.outputs[1], rp.inputs[0]); e = rp.color_ramp; e.elements[0].color = (0, 0, 0, 1); e.elements[1].color = (0, 0, 0, 1)
        for q, c in ((.10, (.10, .95, .45, 1)), (.35, (.05, .55, .42, 1)), (.7, (.10, .12, .35, 1))): x = e.elements.new(q); x.color = c
        em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = .55; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], O_.inputs[0]); s.zo = []
        for y0, k in ((-34, 0), (44, 2), (-40, 4)):
            v = []; f = []; n = 90
            for i in range(n+1): x = -48+96*i/n; y = y0+4*math.sin(x*.13+k)+2*math.sin(x*.31+k*2); z = 8+3*math.sin(x*.07+k); v += [(x, y, z), (x+3, y, z+15+5*math.sin(x*.4+k))]
            f = [(i*2, i*2+2, i*2+3, i*2+1) for i in range(n)]; me = bpy.data.meshes.new("z"); me.from_pydata(v, [], f); u = me.uv_layers.new()
            for l in me.loops: u.data[l.index].uv = (0, l.vertex_index % 2)
            me.materials.append(m); s.zo.append(link(bpy.data.objects.new("z", me)))
        s.K["para"] = kolekcja("para"); m = bpy.data.materials.new("para"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); O_ = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; iv = nt.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; nt.links.new(lw.outputs["Facing"], iv.inputs[1]); pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2; nt.links.new(iv.outputs[0], pw.inputs[0]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(pw.outputs[0], mu.inputs[0]); oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(oi.outputs["Alpha"], mu.inputs[1]); df = nt.nodes.new("ShaderNodeEmission"); df.inputs[0].default_value = (.75, .68, .80, 1); df.inputs[1].default_value = .55; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(df.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], O_.inputs[0]); s.pary = [ball(1, (0, 0, -60), m, seg=24) for _ in range(22)]
        for o in s.pary: o.visible_shadow = False
    def dym(s, t, p, v, okres=1.6, r0=.05, r1=.32, a=.5, ile=22, koniec=None):
        for i, o in enumerate(s.pary):
            w = (t/okres+i/ile) % 1; ur = t-w*okres; ok = i < ile and (koniec is None or ur < koniec); g = w**.7; o.location = (p[0]+v[0]*w+.10*math.sin(i*5+t)*w, p[1]+v[1]*g+.05*math.sin(i*3), p[2]+v[2]*w*w+.03*math.sin(i*7)) if ok else (0, 0, -60); k = mix(r0, r1, g); o.scale = (k, k, k); o.color = (1, 1, 1, a*(1-w)**1.3*min(1, w*12))
    def kieruj(s, o, loc, look): o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(look)-Vector(loc)).to_track_quat("-Z", "Y")
