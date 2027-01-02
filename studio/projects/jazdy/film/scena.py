"""Scena 3D filmu „Prawo Jazdy”: nocna ulica, Irlandia, posterunek, scena z nagrodą; policjanci, kierowcy, tajemniczy pan i chodząca karta."""
from klocki import *
import klocki, numpy as np
TEX = HERE/"tex"; pi = math.pi; rad = math.radians; FONT = str(HERE/"../../../kreska/fonty/Poppins-ExtraBold.ttf")
cl = lambda x: max(0., min(1., x)); ss = lambda x: (lambda u: u*u*(3-2*u))(cl(x)); mix = lambda a, b, u: a+(b-a)*u
def kolekcja(n): c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); klocki.KOL[0] = c; return c
def kreska(p, m, gr, parent=None, loc=None, rot=None, cyk=False):
    cu = bpy.data.curves.new("l", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = gr; cu.bevel_resolution = 3; cu.use_fill_caps = True; s = cu.splines.new("POLY"); s.points.add(len(p)-1); s.use_cyclic_u = cyk
    for q, a in zip(s.points, p): q.co = (*a, 1)
    cu.materials.append(m); return link(bpy.data.objects.new("l", cu), parent, loc, rot)
def ukryj(o, h):
    o.hide_render = h
    for c in o.children: ukryj(c, h)
def obraz(n, rough=.6, emit=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(TEX/n), check_existing=True); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Base Color"].default_value = (0, 0, 0, 1); nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    else: nt.links.new(t.outputs[0], b.inputs["Base Color"])
    return m
def szklo():
    m = bpy.data.materials.new("szklo"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (.82, .9, .95, 1); g = nt.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .05; x = nt.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = .08
    nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m
# przód postaci patrzy w -Y (w stronę kamery)
class Ludzik:
    def __init__(s, skora="#eab491", kurtka="#333333", kurtka2=None, wlosy="#5a2c12", fryz="krotkie", was=None, broda=None, okul=False, czapka=None, oczy="#4a6a3a", gr=1.0, kam=False, usta="#5a1a1c", karta=None):
        s.root = empty(); S = mat(skora, .5, sheen=.2); K = mat(kurtka, .85, bump=.4, bscale=80, sheen=.2); K2 = mat(kurtka2 or kurtka, .85, bump=.4, bscale=80); H = mat(wlosy, .9, bump=.8, bscale=70); W = mat("#f7f6f2", .1, coat=1); B = mat("#08080a", .08, coat=1); t = s.tors = empty((0, 0, 0), s.root)
        for i in range(4): box(((.50+.06*(1.5-abs(i-1.2)))*gr, .36*gr, .175), (0, 0, .09+i*.155), K, .07, t, seg=5)
        if kam:  # odblaskowa kamizelka
            Y = mat("#d8ef2a", .6, emit=.25); Q = mat("#dfe6ea", .25, metal=.4)
            for i in range(4): box(((.53+.06*(1.5-abs(i-1.2)))*gr, .385*gr, .15), (0, 0, .09+i*.155), Y, .06, t, seg=4)
            for z in (.18, .40): box((.62*gr, .40*gr, .045), (0, 0, z), Q, .015, t)
        s.ram = []
        for x in (-1, 1):
            a = empty((x*(.28*gr+.06), 0, .60), t); s.ram.append(a); [box((.155, .18, .17), (0, 0, -.06-i*.15), K, .06, a, seg=5) for i in range(3)]; box((.13, .15, .14), (0, 0, -.52), S, .05, a, seg=5)
        s.nogi = []
        for x in (-1, 1): e = empty((x*.13, 0, .03), t); s.nogi.append(e); [box((.19, .22, .2), (0, 0, -.09-i*.17), K2 if kurtka2 else mat("#1d2433", .9), .05, e, seg=4) for i in range(3)]; box((.19, .30, .13), (0, -.04, -.57), mat("#14100e", .5), .045, e)
        g = s.glowa = empty((0, 0, .70), t); box((.16, .16, .1), (0, 0, .0), S, .04, g); box((.42, .38, .42), (0, 0, .24), S, .10, g, seg=6); [box((.05, .1, .12), (x*.218, .01, .23), S, .022, g) for x in (-1, 1)]; f = -.19
        if fryz in ("krotkie", "dlugie", "kok"):
            box((.455, .42, .13), (0, .015, .43), H, .055, g, seg=5); box((.46, .18, .34), (0, .13, .28), H, .06, g, seg=5); [box((.09, .07, .09), (-.16+i*.08, -.17, .44+.012*(i % 2)), H, .03, g, rot=(0, (i-2)*.2, 0)) for i in range(5)]
            if fryz == "dlugie": [box((.10, .26, .46), (x*.225, .05, .15), H, .045, g, seg=5) for x in (-1, 1)]; box((.44, .12, .5), (0, .17, .13), H, .05, g, seg=5)
            if fryz == "kok": ball(.13, (0, .06, .58), H, g)
        if fryz == "irokez": [box((.06, .11, .2), (0, -.16+i*.08, .50), H, .025, g, rot=(.3-.15*i, 0, 0)) for i in range(5)]
        if czapka == "policja":
            C = mat("#101a33", .7, sheen=.3); cyl(.27, .09, (0, 0, .455), mat("#0b1224", .6), g, seg=40); cyl(.25, .12, (0, 0, .545), C, g, seg=40, r2=.315); cyl(.315, .03, (0, 0, .615), C, g, seg=40); box((.36, .18, .025), (0, -.27, .42), B, .012, g, rot=(.28, 0, 0), seg=4); ball(.045, (0, -.285, .53), mat("#e7c04a", .2, metal=1), g, (1, .4, 1.1))
        if czapka == "bejs": c = mat("#d8342b", .8); ball(.245, (0, 0, .38), c, g, (1, .95, .75)); box((.28, .2, .025), (0, -.28, .40), c, .012, g, rot=(.15, 0, 0))
        if czapka == "welna": c = mat("#2c8f86", .95, bump=1, bscale=90); box((.46, .43, .2), (0, 0, .44), c, .09, g, seg=6); box((.475, .445, .08), (0, 0, .37), mat("#f2e7cf", .95, bump=1, bscale=90), .03, g); ball(.07, (0, 0, .58), mat("#f2e7cf", .95, bump=1, bscale=60), g)
        I = mat(oczy, .2); s.oczy = []; s.pow = []
        for x in (-.095, .095):
            o = empty((x, f+.012, .255), g); ball(.052, (0, 0, 0), W, o, (1, .45, 1.08)); p = empty((0, 0, 0), o); ball(.028, (0, -.016, 0), I, p, (1, .3, 1)); ball(.016, (0, -.0225, 0), B, p, (1, .3, 1)); ball(.006, (-.008, -.028, .010), mat("#ffffff", .1, emit=2), p); s.oczy.append((o, p)); s.pow.append(ball(.0575, (x, f+.012, .255), S, g, (1, .5, 1.08)))
        s.brwi = [box((.10, .03, .03), (x, f-.006, .335), H, .012, g) for x in (-.095, .095)]; box((.075, .09, .09), (0, f-.03, .175), mat(skora, .45, sheen=.3), .032, g, seg=5)
        s.rum = [ball(.045, (x*.15, f+.004, .15), mat("#e8705e", .7), g, (1, .2, .75), 16) for x in (-1, 1)]
        if was: [box((.15, .06, .065), (x*.07, f-.02, .118), mat(was, .95, bump=1, bscale=60), .028, g, rot=(0, x*.28, 0), seg=5) for x in (-1, 1)]
        if broda: box((.40, .13, .15), (0, f+.05, .06), mat(broda, .95, bump=1, bscale=60), .05, g, seg=5)
        if okul: G = mat("#1a1a1e", .3, coat=.6); [kreska([(x+.072*math.cos(a), f-.035, .255+.066*math.sin(a)) for a in [i/24*math.tau for i in range(24)]], G, .008, g, cyk=True) for x in (-.095, .095)]; kreska([(-.025, f-.036, .262), (.025, f-.036, .262)], G, .007, g)
        s.usta = bpy.data.objects.new("u", bpy.data.meshes.new("u")); link(s.usta, g); s.usta.data.materials.append(mat(usta, .5)); s._u = None; s.f = f; s.zb = .09 if not was else .075; s.usmiech(.4); s.oko(1)
        if karta: e = s.kar = empty((0, -.05, -.60), s.ram[1]); mini(e)
    def oko(s, k):
        for o, p in s.oczy: o.scale = (max(1, k), 1, max(.25, k))
        for q in s.pow: q.location.z = .255+.12*cl(k)**.8; q.location.y = s.f+.012+.035*cl(k); q.hide_render = k >= .98
    def patrz(s, x, z):
        for o, p in s.oczy: p.location = (x*.024, 0, z*.024)
    def brew(s, u=0, kat=0):
        for b, x in zip(s.brwi, (-1, 1)): b.location.z = .335+u; b.rotation_euler = (0, x*kat, 0)
    def usmiech(s, k, otw=0):
        if s._u == (k, otw): return
        s._u = (k, otw); n = 18; hw = .05+.045*abs(k)-.012*otw; v = []; fc = []
        for i in range(n+1): u = i/n*2-1; e = 1-abs(u)**2.6; z = s.zb-.012*k+.045*k*u*u; v += [(u*hw, s.f-.006+.01*u*u, z-(.007+.05*otw)*e), (u*hw, s.f-.006+.01*u*u, z+(.006+.012*otw)*e)]
        for i in range(n): fc.append((i*2, i*2+2, i*2+3, i*2+1))
        s.usta.data.clear_geometry(); s.usta.data.from_pydata(v, [], fc); s.usta.data.update()
    def rece(s, l, p, rl=0, rp=0): s.ram[0].rotation_euler = (-l, rl, 0); s.ram[1].rotation_euler = (-p, -rp, 0)
def mini(e, k=1.0): box((.30*k, .012, .192*k), (0, .007, 0), mat("#e88ba2", .5), .004, e); quad(.30*k, .192*k, (0, -.0005, 0), obraz("karta.png", .4), e)
class PanKarta:
    """Chodząca karta: różowy prostokąt z oczami, rękami w białych rękawiczkach i kapeluszem."""
    def __init__(s):
        s.root = empty(); r = s.cialo = empty((0, 0, 1.02), s.root); P = mat("#e88ba2", .45, coat=.3); W = mat("#f7f6f2", .1, coat=1); B = mat("#08080a", .08, coat=1); C = mat("#2a1a20", .6); G = mat("#fafafa", .7)
        box((1.30, .09, .84), (0, .047, 0), P, .03, r, seg=4); quad(1.28, .82, (0, -.0005, 0), obraz("karta.png", .4), r); s.oczy = []; s.pow = []
        for x in (-.15, .15):
            o = empty((x, -.01, .10), r); ball(.13, (0, 0, 0), W, o, (1, .4, 1.15)); p = empty((0, 0, 0), o); ball(.06, (0, -.046, -.01), B, p, (1, .3, 1.1)); ball(.018, (-.022, -.064, .02), mat("#ffffff", .1, emit=2), p); s.oczy.append((o, p)); q = ball(.137, (x, -.01, .10), P, r, (1, .45, 1.15)); s.pow.append(q)
        s.brwi = [box((.20, .03, .035), (x, -.05, .285), C, .014, r) for x in (-.15, .15)]
        s.usta = kreska([(.17*u, -.02, -.085+.07*u*u) for u in [i/12*2-1 for i in range(13)]], C, .014, r); s.ust2 = box((.20, .012, .09), (0, -.012, -.085), mat("#7a1524", .5), .04, r, seg=5)
        s.ram = []; s.nogi = []
        for x in (-1, 1):
            a = empty((x*.64, .04, .05), r); s.ram.append(a); kreska([(0, 0, 0), (x*.10, -.02, -.18), (x*.10, -.05, -.38)], C, .028, a); e = empty((x*.10, -.06, -.44), a); box((.13, .11, .13), (0, 0, 0), G, .045, e, seg=5); [box((.036, .05, .09), (-.042+i*.042, -.01, -.09), G, .016, e) for i in range(3)]; box((.05, .05, .08), (-x*.075, -.01, -.02), G, .02, e)
            n = empty((x*.25, .04, -.42), r); s.nogi.append(n); kreska([(0, 0, 0), (0, 0, -.46)], C, .032, n); box((.17, .30, .12), (0, -.06, -.50), mat("#1b1412", .3, coat=.6), .05, n, seg=5)
        s.kap = empty((0, .02, .42), r); kapelusz(s.kap, 1.5)
    def oko(s, k):
        for o, p in s.oczy: o.scale = (1, 1, max(.2, min(1.15, k)))
        for q in s.pow: q.location.z = .10+.30*cl(k)**.8; q.hide_render = k > .6
    def patrz(s, x, z):
        for o, p in s.oczy: p.location = (x*.05, 0, z*.05)
def kapelusz(e, k=1.0, kol="#3a2c22"):
    F = mat(kol, .9, sheen=.4); cyl(.33*k, .025*k, (0, 0, .0), F, e, seg=48); cyl(.20*k, .20*k, (0, 0, .10*k), F, e, seg=40, r2=.165*k); cyl(.205*k, .05*k, (0, 0, .035*k), mat("#120c0a", .6), e, seg=40)
class Cien:
    """Tajemniczy pan w prochowcu: twarz w cieniu, świecą tylko oczy."""
    def __init__(s):
        s.root = empty(); P = mat("#2a2622", .9, sheen=.3); D = mat("#1a1714", .9); K = mat("#040404", 1); cyl(.40, 1.05, (0, 0, .55), P, s.root, seg=32, r2=.27); box((.66, .36, .30), (0, 0, 1.12), P, .12, s.root, seg=5); [box((.17, .2, .62), (x*.37, -.02, .92), P, .07, s.root, rot=(.12, x*.10, 0), seg=5) for x in (-1, 1)]; [box((.20, .08, .24), (x*.12, -.14, 1.33), D, .03, s.root, rot=(0, x*.4, 0), seg=4) for x in (-1, 1)]; box((.5, .5, .06), (0, 0, .72), D, .02, s.root)
        g = s.glowa = empty((0, 0, 1.30), s.root); ball(.20, (0, 0, .16), K, g, (1, .95, 1.1)); s.oczy = [ball(.030, (x*.075, -.19, .17), mat("#fff2c0", .5, emit=5), g, (1, .4, 1)) for x in (-1, 1)]; e = empty((0, 0, .30), g); kapelusz(e, 1.12, "#25201c"); [box((.18, .30, .12), (x*.13, -.05, .06), mat("#0d0a08", .4), .04, s.root) for x in (-1, 1)]
    def oko(s, k):
        for o in s.oczy: o.scale = (1, .4, max(.05, k))
class Auto:
    def __init__(s, kol):
        s.root = empty(); r = s.root; C = mat(kol, .25, coat=.8); D = mat("#14151a", .6); G = szklo(); Q = mat("#cdd2d8", .2, metal=1)
        box((2.5, 1.3, .46), (0, 0, .58), C, .13, r, seg=6); box((1.36, 1.16, .07), (.10, 0, 1.36), C, .05, r, seg=5)
        for y in (-.55, .55): [box((.07, .06, .60), (x, y, 1.08), C, .02, r, rot=(0, k, 0)) for x, k in ((-.66, .32), (.10, 0), (.84, -.25))]; box((1.30, .008, .48), (.10, y*1.0, 1.08), G, 0, r)
        box((.008, 1.05, .56), (-.68, 0, 1.08), G, 0, r, rot=(0, .32, 0)); box((1.3, 1.1, .05), (.1, 0, .78), D, .01, r); s.kola = [cyl(.27, .2, (x, y, .28), D, r, (pi/2, 0, 0)) for x in (-.80, .80) for y in (-.58, .58)]; [cyl(.15, .21, (x, y, .28), Q, r, (pi/2, 0, 0), seg=8) for x in (-.80, .80) for y in (-.59, .59)]
        [ball(.11, (-1.22, y, .64), mat("#fff3cf", .2, emit=4), r, (.4, 1, 1)) for y in (-.42, .42)]; [box((.04, .2, .12), (1.25, y, .66), mat("#ff2a1a", .3, emit=2), .015, r) for y in (-.45, .45)]; box((.06, 1.2, .1), (-1.26, 0, .42), D, .03, r); s.kier = empty((-.16, 0, .58), r)

class Swiat:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; s.sc = sc; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; s.niebo = w.node_tree.nodes["Background"]
        sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 8; cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; cy.caustics_refractive = False
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
        s.K = {}; s.K["sw"] = kolekcja("sw"); cd = bpy.data.cameras.new("k"); s.cam = link(bpy.data.objects.new("k", cd)); sc.camera = s.cam; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 24; cd.clip_start = .01; cd.dof.use_dof = True; s.cd = cd
        s.sl = light("SUN", (0, 0, 9), 0, "#fff0d8", .04); s.L = [light("AREA", (0, 0, 3), 0, "#ffffff", z) for z in (.6, .6, 1.5)]; s.sp = light("SPOT", (0, 0, 4), 0, "#fff0d0", .06); s.sp.data.spot_size = rad(42); s.sp.data.spot_blend = .35
        for l in (s.sl, *s.L, s.sp): l.visible_camera = l.visible_glossy = False
        s.ulica(); s.irlandia(); s.biuro(); s.gala(); s.postacie(); s.rekwizyty()
        for m in bpy.data.materials:
            if m.use_nodes: m.cycles.emission_sampling = "NONE"
    def pokaz(s, *n):
        for k, c in s.K.items(): c.hide_render = k != "sw" and k not in n
    def ulica(s):
        s.K["ulica"] = kolekcja("ulica"); A = mat("#171b22", .12, bump=.25, bscale=9); box((16, 10, .1), (0, -3.2, -.05), A, 0); box((16, 1.5, .14), (0, 1.0, .05), mat("#3a4048", .5, bump=.3, bscale=12), .02); R = [mat(c, .9, bump=.6, bscale=30) for c in ("#4a2a24", "#553027", "#3e2420", "#5f382c")]; r = random.Random(2)
        for j in range(20):
            for i in range(-13, 14): box((.36, .1, .165), (i*.38+(j % 2)*.19, 1.8, .22+j*.182), r.choice(R), .012, seg=1)
        box((11, .05, 3.9), (0, 1.84, 1.95), mat("#22201f", 1), 0); box((1.0, .08, 1.3), (-2.1, 1.74, 2.35), mat("#1c1a18", .6), .02); s.okno = quad(.86, 1.14, (-2.1, 1.695, 2.35), mat("#ffbf5e", .6, emit=1.6)); box((.05, .05, 1.14), (-2.1, 1.68, 2.35), mat("#1c1a18", .6), 0); box((.86, .05, .05), (-2.1, 1.68, 2.35), mat("#1c1a18", .6), 0)
        s.plakat = quad(.78, 1.04, (.95, 1.72, 1.62), obraz("plakat.png", .8)); X = 1.72; M = mat("#0e1013", .5, metal=.5); cyl(.045, 3.3, (X, .75, 1.65), M); kreska([(X, .75, 3.3), (X-.15, .6, 3.45), (X-.45, .35, 3.42)], M, .035); cyl(.16, .14, (X-.45, .35, 3.36), M, r2=.06); ball(.09, (X-.45, .35, 3.27), mat("#ffe2a0", .5, emit=14)); cyl(.24, .62, (-1.25, 1.15, .43), mat("#4c555e", .4, metal=.7), seg=24); cyl(.27, .07, (-1.25, 1.15, .77), mat("#5a646e", .35, metal=.7), seg=24)
        s.K["deszcz"] = kolekcja("deszcz"); s.dz = bpy.data.objects.new("dz", bpy.data.meshes.new("dz")); link(s.dz); s.dz.data.materials.append(mat("#a9c4e6", .3, emit=.5)); s.dr = np.random.default_rng(3).uniform(0, 1, (420, 3))
    def deszcz(s, t):
        p = s.dr*np.array([6, 5, 5]); p[:, 2] = (p[:, 2]-t*9) % 5; p[:, 0] -= 3; p[:, 1] -= 3.6; k = np.linalg.norm(p-np.array(s.cam.location), axis=1) < .8; p[k] = (0, 0, -9); n = len(p); w = .0035; V = np.stack([p+[-w, 0, 0], p+[w, 0, 0], p+[w+.02, 0, .17], p+[-w+.02, 0, .17]], 1).reshape(-1, 3); F = np.arange(n*4).reshape(-1, 4); me = s.dz.data; me.clear_geometry(); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    def irlandia(s):
        s.K["irl"] = kolekcja("irl"); T = [mat(c, .95, bump=.6, bscale=30, sheen=.4) for c in ("#3f9a3a", "#57b046", "#2f8038", "#7cc354")]; box((80, 60, .1), (0, 20, -.07), T[1], 0); [ball(rr, (x, y, -rr*.62), T[i % 4], None, (1.5, 1, .85), 64) for i, (x, y, rr) in enumerate(((-7, 17, 7), (6, 20, 9), (0, 27, 12), (-15, 26, 12), (16, 28, 12)))]
        box((60, 2.6, .06), (0, 0, 0), mat("#4a4e55", .8, bump=.3, bscale=25), .01); [box((.8, .09, .01), (i*1.8, 0, .036), mat("#f2f2ea", .7), 0) for i in range(-14, 15)]; r = random.Random(4); Z = [mat(c, .95, bump=.8, bscale=25) for c in ("#8b8f92", "#a3a59f", "#74797e")]
        for i in range(-34, 35):
            for j in range(3): box((.38+r.uniform(-.06, .05), .28, .2), (i*.36+(j % 2)*.18, 1.95+r.uniform(-.03, .03), .1+j*.19), r.choice(Z), .05, seg=2)
        c = s.dom = empty((1.7, 6.2, .25)); box((2.9, 1.7, 1.4), (0, 0, .7), mat("#f4f1e6", .9, bump=.3, bscale=12), .06, c); [box((3.2, 1.45, .2), (0, y*.52, 1.75), mat("#c49a4c", 1, bump=1, bscale=40), .08, c, rot=(-y*.72, 0, 0)) for y in (-1, 1)]; box((.5, .06, .95), (0, -.86, .48), mat("#c8342c", .5), .02, c); [box((.5, .06, .46), (x, -.86, .85), mat("#8fc4de", .2), .02, c) for x in (-.95, .95)]; box((.36, .36, .7), (1.0, 0, 2.25), mat("#9a8f86", .9), .03, c)
        s.owce = []
        for x, y, k in ((-1.5, 3.4, 1.2), (-.4, 4.4, 1.0), (-2.6, 5.2, 1.0)):
            e = empty((x, y, .0)); e.scale = (k,)*3; W = mat("#f6f3ea", 1, bump=1, bscale=50, sheen=.6); B = mat("#1d1a1c", .7); rr = random.Random(6); [ball(rr.uniform(.13, .18), (rr.uniform(-.24, .24), rr.uniform(-.13, .13), .40+rr.uniform(-.09, .12)), W, e, seg=14) for _ in range(20)]; g = empty((-.36, -.05, .52), e); box((.19, .16, .24), (0, 0, 0), B, .06, g, seg=5); [ball(.03, (x_, -.085, .05), mat("#fafafa", .2), g, seg=10) for x_ in (-.045, .045)]; [ball(.013, (x_, -.112, .05), B, g, seg=8) for x_ in (-.045, .045)]; ball(.11, (0, .02, .14), W, g, seg=12); [cyl(.03, .3, (x_, y_, .15), B, e, seg=10) for x_ in (-.17, .17) for y_ in (-.08, .08)]; s.owce.append((e, g))
        for i, c_ in enumerate(("#ff4a3d", "#ff9a2e", "#ffe14a", "#4ad06a", "#3f9cff", "#8a5cff")): kreska([(11*math.cos(a)*(1-i*.028), 30, 11*math.sin(a)*(1-i*.028)+1) for a in [k/40*pi for k in range(41)]], mat(c_, 1, emit=.55), .17, None)
        W = mat("#ffffff", 1, emit=.35); [ball(rr, (x, 32, z), W, None, (1.7, .5, .8), 20) for x, z, rr in ((-5, 13, 1.5), (-3, 13.5, 1.9), (-1, 13, 1.4), (5, 15.5, 1.5), (7, 15.9, 1.8))]
        e = s.radar = empty((-1.15, 1.75, 0)); cyl(.04, 1.5, (0, 0, .75), mat("#d9dde0", .4), e); box((.34, .26, .40), (0, 0, 1.62), mat("#e9c21c", .4, coat=.4), .04, e); s.obj = cyl(.09, .03, (0, -.14, 1.66), mat("#0a0a0c", .1, coat=1), e, (pi/2, 0, 0)); s.fl = quad(.2, .07, (0, -.137, 1.50), mat("#ffffff", .3, emit=9), e)
        p = empty((1.25, 1.55, 0)); cyl(.035, 1.9, (0, 0, .95), mat("#d9dde0", .4), p); cyl(.27, .03, (0, 0, 1.85), mat("#f4f4f4", .4), p, (pi/2, 0, 0), seg=40); cyl(.23, .035, (0, -.003, 1.85), mat("#2250c0", .4), p, (pi/2, 0, 0), seg=40); [box((.05, .012, .42), (0, -.022, 1.85), mat("#d8232a", .4), 0, p, rot=(0, q, 0)) for q in (pi/4, -pi/4)]; box((.27+.2, .03, .27+.2), (0, .006, 1.85), mat("#d8232a", .4), .22, p, seg=8).hide_render = True
    def biuro(s):
        s.K["biuro"] = kolekcja("biuro"); W = mat("#54705c", .95, bump=.1, bscale=20); box((8, .1, 4), (0, 1.9, 2), W, 0); box((8, .12, 1.0), (0, 1.86, .5), mat("#4a2e1c", .5, coat=.3), .01); box((8, 6, .1), (0, -1, -.05), mat("#3a2a1e", .35, coat=.3), 0)
        s.tab = empty((.0, 1.80, 1.92)); box((1.42, .06, 1.66), (0, .01, 0), mat("#3c2414", .4), .02, s.tab); quad(1.32, 1.56, (0, -.025, 0), obraz("mapa.png", .9), s.tab); r = random.Random(7); P = [(.28, .42), (.10, .05), (-.28, -.08), (-.18, -.36), (.18, -.25), (-.06, .30), (.22, -.45), (-.30, -.58), (.05, -.50), (.26, .12)]; s.piny = []
        for i, (x, z) in enumerate(P): e = empty((x, -.03, z), s.tab); ball(.03, (0, -.03, 0), mat(("#e5262b", "#ffd21f", "#ffffff")[i % 3], .25, coat=1), e, seg=14); kreska([(0, -.03, 0), (.0-x, -.045, .0-z+.02)], mat("#d8232a", .8), .005, e); k = empty((.11*(1 if i % 2 else -1), -.012, .07), e); box((.17, .004, .10), (0, 0, 0), mat("#fbf7ea", .9), 0, k, rot=(0, r.uniform(-.2, .2), 0)); [box((.12-.03*q, .004, .010), (-.01*q, -.003, .02-.022*q), mat("#6a6a70", .9), 0, k) for q in range(3)]; s.piny.append(e)
        z = empty((0, -.05, .02), s.tab); box((.34, .006, .42), (0, 0, 0), mat("#fafafa", .6), 0, z); box((.28, .006, .30), (0, -.004, .03), mat("#a8a294", .9), 0, z); ball(.075, (0, -.008, .06), mat("#0c0a09", 1), z, (1, .1, 1.15)); box((.2, .006, .025), (0, -.010, .135), mat("#0c0a09", 1), 0, z); box((.11, .006, .07), (0, -.010, .17), mat("#0c0a09", 1), .01, z); box((.22, .006, .11), (0, -.009, -.065), mat("#0c0a09", 1), .004, z)
        s.K["biurko"] = kolekcja("biurko"); D = mat("#6b4022", .35, coat=.5, bump=.06, bscale=14); box((2.1, .95, .07), (0, 0, .80), D, .02); box((2.0, .06, .7), (0, -.38, .42), D, .01); lam = empty((-.78, .15, .835)); M = mat("#1d6b3a", .25, coat=.8); cyl(.10, .03, (0, 0, .015), mat("#c79b3a", .25, metal=1), lam); cyl(.014, .34, (0, 0, .19), mat("#c79b3a", .25, metal=1), lam); box((.36, .15, .10), (0, -.02, .40), M, .045, lam, seg=6); box((.28, .09, .01), (0, -.02, .346), mat("#ffe9b8", .5, emit=5), 0, lam)
        s.K["komp"] = kolekcja("komp"); k = s.komp = empty((.12, 0, .835)); g = mat("#cfc8b4", .5); box((.66, .50, .52), (0, .10, .32), g, .05, k, seg=5); box((.58, .04, .44), (0, -.16, .33), mat("#a89f88", .5), .03, k); s.ekr = quad(.52, .395, (0, -.184, .335), obraz("ekran0.png", .3, 1.5), k); cyl(.14, .05, (0, .08, .03), g, k); box((.56, .2, .035), (0, -.33, .02), g, .01, k); [box((.034, .034, .02), (-.24+i*.04, -.39+j*.04, .043), mat("#efe9d8", .6), .006, k, seg=1) for i in range(13) for j in range(4)]
        s.ekrany = [obraz(f"ekran{n}.png", .3, 1.5) for n in range(8)]; s.ekr_l = light("AREA", (.12, -.35, 1.25), 0, "#7dffa8", .4, (rad(-90), 0, 0)); s.ekr_l.visible_camera = s.ekr_l.visible_glossy = False
        s.K["ksiega"] = kolekcja("ksiega"); s.ks = empty((.15, -.12, .84)); s.ks_z = empty((0, 0, 0), s.ks); box((.44, .60, .11), (0, 0, .055), mat("#8a1f2b", .6), .012, s.ks_z); box((.42, .57, .09), (.015, 0, .055), mat("#efe6cf", .9), .004, s.ks_z); quad(.44, .59, (0, 0, .1115), obraz("okladka.png", .5), s.ks_z, (-pi/2, 0, 0)); s.ks_o = empty((0, 0, 0), s.ks); box((.90, .62, .03), (0, 0, .015), mat("#8a1f2b", .6), .01, s.ks_o); box((.86, .58, .05), (0, 0, .05), mat("#efe6cf", .9), .01, s.ks_o); quad(.86, .58, (0, 0, .0765), obraz("slownik.png", .9), s.ks_o, (-pi/2, 0, 0))
    def gala(s):
        s.K["gala"] = kolekcja("gala"); C = [mat(c, .8, sheen=.8) for c in ("#a31526", "#8a1020")]; [cyl(.22, 5, (i*.30-3.3, 1.9+.06*(i % 2), 2.4), C[i % 2], seg=18) for i in range(23)]; box((9, 6, .2), (0, 0, -.1), mat("#7a4a22", .25, coat=.6, bump=.05, bscale=10), .01); box((.70, .45, .95), (0, .55, .47), mat("#2a1c3a", .4, coat=.5), .03); box((.74, .5, .05), (0, .55, .97), mat("#d8ae48", .25, metal=1), .01)
        s.pu = empty((0, .5, 1.0)); G = mat("#f0bc3a", .18, metal=1); cyl(.16, .07, (0, 0, .035), mat("#1d1410", .3), s.pu); cyl(.035, .22, (0, 0, .17), G, s.pu); cyl(.08, .28, (0, 0, .40), G, s.pu, r2=.20, seg=40); ball(.082, (0, 0, .27), G, s.pu); [kreska([(x*.14, 0, .50), (x*.28, 0, .48), (x*.26, 0, .34), (x*.11, 0, .30)], G, .016, s.pu) for x in (-1, 1)]; cyl(.05, .1, (0, 0, .6), mat("#f3b6c4", .5), s.pu, seg=3)
        s.konf = []; r = random.Random(9); cols = [mat(c, .5, emit=.5) for c in ("#ff5a5a", "#ffd21f", "#4ad06a", "#4aa8ff", "#ff8ad0")]
        s.K["konf"] = kolekcja("konf"); [s.konf.append((box((.05, .004, .03), (0, 0, -9), cols[i % 5], 0), r.uniform(-1.5, 1.5), r.uniform(-.9, 1.0), r.uniform(0, 3.4), r.uniform(.5, 1.1), r.uniform(0, 6))) for i in range(110)]
    def konfetti(s, t):
        for o, x, y, z, v, f in s.konf: o.location = (x+.12*math.sin(t*3+f), y, (z-t*v) % 3.4); o.rotation_euler = (t*4+f, f, t*3)
    def postacie(s):
        L = lambda n, **k: (s.K.__setitem__(n, kolekcja(n)), Ludzik(**k))[1]
        s.gruby = L("gruby", skora="#efb697", kurtka="#15203c", wlosy="#c9581c", was="#c9581c", czapka="policja", kam=True, gr=1.22, oczy="#3f7a4a"); s.chudy = L("chudy", skora="#f1c9ae", kurtka="#1a2747", wlosy="#2a1b14", okul=True, czapka="policja", gr=.92, oczy="#4a5a8a")
        s.kie = [L("k0", kurtka="#2f6fb0", wlosy="#b98a4a", karta=1), L("k1", kurtka="#a8457c", wlosy="#6a2f1c", fryz="dlugie", usta="#a01c3a", karta=1), L("k2", kurtka="#4a4f57", wlosy="#3a3a3a", fryz="", broda="#7d7f84", czapka="bejs", karta=1), L("k3", kurtka="#d08a2a", wlosy="#e6c36a", fryz="irokez", karta=1), L("k4", kurtka="#6a8a3a", wlosy="#4a2a18", czapka="welna", okul=True, karta=1)]
        s.polka = L("polka", skora="#f3c9ab", kurtka="#2b9a8f", kurtka2="#1f2b45", wlosy="#3a1f16", fryz="kok", usta="#b01c3c", karta=1, oczy="#5a3a22"); s.K["pan"] = kolekcja("pan"); s.pan = PanKarta(); s.K["cien"] = kolekcja("cien"); s.cien = Cien()
    def rekwizyty(s):
        s.auta = []
        for i, c in enumerate(("#d8342b", "#2f7fd0", "#e6b422", "#7a4ab0")): s.K[f"a{i}"] = kolekcja(f"a{i}"); s.auta.append(Auto(c))
        s.K["mandat"] = kolekcja("mandat"); s.man = empty((0, 0, 0)); box((.17, .012, .26), (0, 0, 0), mat("#f7f3e2", .9), .003, s.man); [box((.12, .003, .012), (0, -.0075, .05-.03*i), mat("#8a8a90", .9), 0, s.man) for i in range(5)]; box((.13, .003, .035), (0, -.0075, .095), mat("#d8232a", .7), 0, s.man)
        s.K["portfel"] = kolekcja("portfel"); p = s.por = empty((0, 0, 0)); B = mat("#5a2f18", .45, coat=.3, bump=.3, bscale=60); s.klapa = empty((0, .0, 0), p); box((.50, .03, .36), (0, .02, 0), B, .015, p); [box((.46, .010, .17-.035*i), (0, -.002-.011*i, -.09-.016*i), mat(("#6e3c20", "#64361c", "#7a4526")[i], .5, bump=.3, bscale=60), .006, p) for i in range(3)]; s.por_k = empty((.0, .004, -.02), p); mini(s.por_k, 1.25); [box((.20, .004, .11), (x, .010, .11+z), mat(c, .8), 0, p, rot=(0, q, 0)) for x, z, c, q in ((-.13, .07, "#7fae7a", .12), (.14, .06, "#c98a6a", -.1))]
        S = mat("#e9b593", .5, sheen=.2); s.por_r = []
        for x in (-1, 1): e = empty((x*.27, 0, -.06), p); s.por_r.append(e); box((.10, .09, .16), (x*.02, .03, -.02), S, .035, e, seg=5); box((.05, .05, .12), (-x*.04, -.045, .03), S, .02, e, rot=(0, -x*.5, 0), seg=5); box((.15, .15, .40), (x*.07, .05, -.28), mat("#37507a", .9, bump=.5, bscale=90), .05, e, rot=(0, -x*.3, 0), seg=5)
    def kieruj(s, o, loc, look): o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(look)-Vector(loc)).to_track_quat("-Z", "Y")
