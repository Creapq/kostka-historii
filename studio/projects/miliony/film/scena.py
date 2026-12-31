"""Scena 3D filmu „Na tym banknocie jest błąd”: pokój z 1994, stół, pieniądze, bank, szuflada, tata, babcia, kasjerka, kot."""
from klocki import *
import klocki
TEX = HERE/"tex"; pi = math.pi; rad = math.radians
FONT = str(HERE/"../../../kreska/fonty/Poppins-ExtraBold.ttf")
_i = {}
def obraz(n, rough=.75, emit=0):
    k = (n, rough, emit)
    if k in _i: return _i[k]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.name = "T"
    p = TEX/n; t.image = bpy.data.images.load(str(p), check_existing=True); t.interpolation = "Cubic"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    _i[k] = m; return m
def kolekcja(n): c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); klocki.KOL[0] = c; return c
def kartka(w, h, m, parent=None, loc=None, rot=None, wyg=0, n=14, gr=.0006):
    """arkusz w płaszczyźnie XY (góra +Y, przód +Z) z wygięciem; z tyłu ten sam materiał"""
    v = []; f = []
    for i in range(n+1): u = i/n*2-1; v += [(u*w/2, -h/2, -wyg*u*u), (u*w/2, h/2, -wyg*u*u)]
    for i in range(n): f.append((i*2, i*2+2, i*2+3, i*2+1))
    me = bpy.data.meshes.new("k"); me.from_pydata(v, [], f); uv = me.uv_layers.new()
    for l in me.loops: q = l.vertex_index; uv.data[l.index].uv = ((q//2)/n, q % 2)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); return link(bpy.data.objects.new("k", me), parent, loc, rot)
def napis(tx, s, m, parent=None, loc=None, rot=None, gl=.12, bev=.02, al="CENTER"):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = tx; cu.size = s; cu.align_x = al; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.extrude = s*gl; cu.bevel_depth = s*bev; cu.bevel_resolution = 2; cu.materials.append(m)
    return link(bpy.data.objects.new("t", cu), parent, loc, rot)
def kreska(p, m, gr, parent=None, loc=None):
    cu = bpy.data.curves.new("l", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = gr; cu.bevel_resolution = 2; cu.use_fill_caps = True; s = cu.splines.new("POLY"); s.points.add(len(p)-1)
    for q, a in zip(s.points, p): q.co = (*a, 0 if len(a) == 2 else a[2], 1)[:4] if len(a) == 2 else (*a, 1)
    cu.materials.append(m); return link(bpy.data.objects.new("l", cu), parent, loc)
def plik(n_, m, parent, loc, rot=0, w=.30, h=.137, r=None):
    """paczka banknotów z banderolą"""
    e = empty(loc, parent); e.rotation_euler[2] = rot; r = r or random.Random(n_)
    for i in range(n_): box((w, h, .0065), (r.uniform(-.004, .004), r.uniform(-.004, .004), .0035+i*.007), mat(("#e8e0cc", "#d8ceb4", "#efe8d8")[i % 3], .9), 0, e)
    kartka(w, h, m, e, (0, 0, n_*.007+.0006)); box((.05, h+.006, n_*.007+.003), (0, 0, n_*.0035+.001), mat("#f7f4ea", .8), .001, e); return e

class Osoba:
    """Klockowa osoba patrząca w +Y. Nowe twarze: szerokość głowy, nos, włosy, okulary i usta zależą od `typ`."""
    def __init__(s, typ):
        s.typ = typ; s.root = empty(); r = s.root; K = dict(tata=("#efc19c", "#5a3a22", .43, .44), babcia=("#f0cdb2", "#d9d6d2", .44, .40), pani=("#f3c9a6", "#e2b04e", .40, .45))[typ]; S = mat(K[0], .5, sheen=.2); H = mat(K[1], .85, bump=.7, bscale=70); gw, gh = K[2:]
        C = {"tata": ("#7a2f36", "#e3d6b8", "#2f5a57", "#7a2f36"), "babcia": ("#6d5b8c", "#6d5b8c", "#6d5b8c", "#6d5b8c"), "pani": ("#23407a", "#23407a", "#23407a", "#23407a")}[typ]; M = [mat(c, .95, bump=.8, bscale=120, sheen=.4) for c in C]
        s.tors = empty((0, 0, .78), r); t = s.tors; sz = {"tata": .60, "babcia": .58, "pani": .50}[typ]
        for i in range(4): box((sz-.012*abs(i-1.5), .34, .172), (0, 0, .06+i*.155), M[i], .06, t, seg=5)
        if typ == "tata":  # romby na swetrze, kołnierzyk
            for i in range(5): box((.075, .02, .075), (-.22+i*.11, .172, .37), M[1], .008, t, rot=(0, pi/4, 0))
            for x in (-1, 1): box((.13, .05, .07), (x*.075, .165, .60), mat("#dfe7ef", .8), .015, t, rot=(0, x*.5, 0))
        if typ == "babcia":
            F = mat("#e9e2d4", .9); box((.40, .03, .50), (0, .175, .22), F, .02, t); r_ = random.Random(3)
            for i in range(14): ball(.02, (r_.uniform(-.17, .17), .193, r_.uniform(0, .44)), mat(r_.choice(("#c8473f", "#3f78a8", "#e0a030")), .7), t, (1, .3, 1), 10)
            for i in range(11): a = (i/10-.5)*2.2; ball(.021, (math.sin(a)*.15, .16+math.cos(a)*.03, .60-math.cos(a)*.06), mat("#f4efe6", .15, coat=1), t, seg=12)
        if typ == "pani":
            for x in (-1, 1): box((.10, .03, .30), (x*.07, .175, .45), mat("#f5f5f5", .7), .01, t, rot=(0, x*.25, 0)); box((.12, .2, .06), (x*.21, 0, .60), M[0], .025, t)
            box((.06, .03, .1), (0, .19, .56), mat("#c22f4e", .6), .02, t)
        s.ramiona = []
        for x in (-1, 1):
            a = empty((x*(sz/2+.07), 0, .56), t); s.ramiona.append(a)
            for i in range(3): box((.165, .19, .165), (0, 0, -.06-i*.14), M[3-i if typ == "tata" else 0], .06, a, seg=5)
            box((.13, .15, .14), (0, .01, -.50), S, .05, a, seg=5); box((.05, .06, .1), (-x*.075, .05, -.48), S, .022, a)
        s.glowa = empty((0, .01, .68), t); g = s.glowa; fy = .205
        box((.17, .17, .12), (0, 0, .0), S, .05, g); box((gw, .40, gh), (0, 0, gh/2+.03), S, .09, g, seg=6); s.gora = gh+.03
        for x in (-1, 1): box((.05, .1, .12), (x*(gw/2+.012), -.01, .23), S, .022, g)
        # włosy
        if typ == "tata":
            box((gw+.05, .42, .13), (0, -.015, gh+.03), H, .05, g, seg=5); box((gw+.055, .20, .40), (0, -.13, .24), H, .06, g, seg=5)
            for i in range(6): box((.075, .07, .09), (-.18+i*.072, .185, gh+.015+.012*(i % 2)), H, .03, g, rot=(.35, 0, (i-2.5)*.1))
            for x in (-1, 1): box((.04, .09, .17), (x*(gw/2+.012), .09, .30), H, .015, g)
            for x in range(-3, 4): ball(.006, (x*.03, .2, .055+.004*abs(x)), H, g, seg=6)
        if typ == "babcia":
            box((gw+.05, .40, .14), (0, -.02, gh), H, .065, g, seg=6); box((gw+.05, .16, .30), (0, -.14, .28), H, .06, g, seg=5); ball(.125, (0, -.10, gh+.13), H, g)
            for x in (-1, 1): box((.21, .07, .08), (x*.115, .17, gh-.01), H, .035, g, rot=(.2, x*.32, 0), seg=5)
        if typ == "pani":
            r_ = random.Random(8)
            for i in range(70):
                a = r_.uniform(0, math.tau); b = r_.uniform(-.2, 1.25); p = Vector((math.cos(a)*math.cos(b)*.28, math.sin(a)*math.cos(b)*.25-.05, math.sin(b)*.27+.29))
                if p.y > .10 and p.z < .43: continue
                ball(r_.uniform(.06, .085), p, H, g, seg=14)
            for x in (-1, 1): ball(.026, (x*(gw/2+.03), .05, .14), mat("#e23f6d", .2, coat=1), g)
        # oczy z powiekami
        W = mat("#f6f4ee", .12, coat=1); B = mat("#050506", .08, coat=1); I = mat({"tata": "#4a6a3a", "babcia": "#4f7ea8", "pani": "#6b4a2a"}[typ], .2); s.oczy = []; s.pow = []; ey = .245; ex = .095
        for x in (-ex, ex):
            o = empty((x, fy-.012, ey), g); ball(.052, (0, 0, 0), W, o, (1, .45, 1.08)); p = empty((0, 0, 0), o); ball(.027, (0, .018, 0), I, p, (1, .3, 1)); ball(.016, (0, .0245, 0), B, p, (1, .3, 1)); ball(.006, (.008, .03, .010), mat("#ffffff", .1, emit=1.5), p); s.oczy.append((o, p)); s.pow.append(ball(.0565, (x, fy-.012, ey), S, g, (1, .47, 1.1)))
            if typ == "pani": box((.105, .012, .012), (x, fy+.022, ey+.056), B, .005, g)
        s.brwi = [box((.10, .028, .02 if typ != "tata" else .032), (x, fy+.008, .325), H if typ != "babcia" else mat("#b9b4ae", .9), .01, g) for x in (-ex, ex)]
        nw = {"tata": (.075, .10, .10), "babcia": (.06, .07, .07), "pani": (.045, .055, .07)}[typ]; box(nw, (0, fy+.025, .165), S, .026, g, seg=5)
        for x in (-1, 1): ball(.036, (x*.135, fy-.013, .125), mat("#e88f7d", .7), g, (1, .25, .75), 16)
        if typ in ("tata", "babcia"):  # okulary
            G = mat("#3b2f26" if typ == "tata" else "#b08a3a", .25, metal=.6 if typ == "babcia" else 0, coat=.5); R = .068
            for x in (-ex, ex):
                p = [(x+R*(1.12 if typ == "tata" else 1)*math.cos(a), fy+.042, ey-.005+R*math.sin(a)*(1 if typ == "babcia" else .95)) for a in [i/28*math.tau for i in range(29)]]; kreska(p, G, .0065 if typ == "tata" else .0045, g)
            kreska([(-.03, fy+.044, ey+.01), (.03, fy+.044, ey+.01)], G, .006, g); [kreska([(x*(ex+.07), fy+.042, ey+.01), (x*(gw/2+.02), fy-.05, ey+.015), (x*(gw/2+.02), 0, ey+.01)], G, .006, g) for x in (-1, 1)]
        if typ == "babcia":
            for x in (-1, 1):
                for i in range(3): kreska([(x*(.155+i*.0), fy-.004, ey-.02+i*.014-.014), (x*.19, fy-.012, ey-.035+i*.03-.014)], mat("#cf9f82", .8), .0025, g)
        s.fy = fy; s.usta = bpy.data.objects.new("u", bpy.data.meshes.new("u")); link(s.usta, g); s.usta.data.materials.append(mat("#3a0d0f" if typ != "pani" else "#8f1530", .5)); s.zeby = bpy.data.objects.new("z", bpy.data.meshes.new("z")); link(s.zeby, g); s.zeby.data.materials.append(mat("#f3ecd9", .22, coat=.6)); s._u = None; s.usmiech(.4); s.oko(1); s.dod = {}
    def oko(s, k):
        """k: 1 otwarte, 0 zamknięte, >1 wytrzeszcz"""
        for o, p in s.oczy: o.scale = (max(1, k), max(.25, min(1, k)), max(1, k))
        for q, (o, p) in zip(s.pow, s.oczy): q.location.z = o.location.z+.115*min(1, k)**.8; q.location.y = o.location.y-(.035*min(1, k)); q.hide_render = k >= .98
    def brew(s, u=0, kat=0):
        for b, x in zip(s.brwi, (-1, 1)): b.location.z = .325+u; b.rotation_euler = (0, x*kat, 0)
    def usmiech(s, k, otw=0):
        """k -1..1 (smutek..uśmiech), otw 0..1"""
        if s._u == (k, otw): return
        s._u = (k, otw); n = 20; hw = .05+.045*abs(k)-.012*otw; cur = .045*k; z0 = .085-.012*k
        def pas(ob, d, a, b, w):
            v = []; f = []
            for i in range(n+1): u = (i/n*2-1); e = (1-abs(u)**2.6); x = u*hw*w; z = z0+cur*u*u*w*w; v += [(x, s.fy+d-.01*u*u, z-a*e), (x, s.fy+d-.01*u*u, z+b*e)]
            for i in range(n): f.append((i*2, i*2+1, i*2+3, i*2+2))
            ob.data.clear_geometry(); ob.data.from_pydata(v, [], f); ob.data.update()
        pas(s.usta, .004, .006+.05*otw, .005+.012*otw, 1); s.zeby.hide_render = otw < .25; pas(s.zeby, .0065, -.002*otw, .010*otw+.002, .8)
    def patrz(s, x, z):
        for o, p in s.oczy: p.location = (x*.024, 0, z*.024)
    def ręce(s, l, p, r=.0):
        s.ramiona[0].rotation_euler = (l, 0, r); s.ramiona[1].rotation_euler = (p, 0, -r)
def cylinder(parent, z, s=1.0):
    e = empty((0, -.01, z), parent); c = mat("#2c2c3a", .3, coat=.6, sheen=.4); cyl(.235*s, .025*s, (0, 0, .0), c, e, seg=48); cyl(.155*s, .26*s, (0, 0, .13*s), c, e, seg=48, r2=.165*s); cyl(.161*s, .05*s, (0, 0, .045*s), mat("#b3202c", .5), e, seg=48); return e
class Kot:
    def __init__(s):
        s.root = empty(); r = s.root; O = mat("#d9812f", .95, bump=1, bscale=120, sheen=.6); O2 = mat("#b8611c", .95, bump=1, bscale=120); W = mat("#f7ead8", .95, bump=1, bscale=120); B = mat("#0a0a0a", .1, coat=1)
        box((.20, .26, .26), (0, -.03, .14), O, .08, r, seg=5); box((.13, .06, .18), (0, .09, .13), W, .03, r)
        for i in range(3): box((.205, .04, .05), (0, -.12+i*.06, .245-.0*i), O2, .015, r)
        for x in (-1, 1): box((.065, .09, .06), (x*.06, .1, .03), W, .025, r)
        s.og = empty((.07, -.14, .05), r); [box((.055, .055, .07), (.012*i, -.01, .03+i*.05), O2 if i % 2 else O, .025, s.og) for i in range(6)]
        s.g = empty((0, .05, .27), r); g = s.g; box((.24, .20, .19), (0, .01, .09), O, .06, g, seg=6); box((.12, .04, .075), (0, .112, .05), W, .025, g); box((.03, .02, .02), (0, .135, .085), mat("#d9707a", .4), .008, g); s.pow = []
        for x in (-1, 1):
            box((.075, .05, .085), (x*.08, 0, .195), O, .02, g, rot=(0, x*.25, 0)); ball(.03, (x*.057, .10, .118), mat("#d7e04a", .1, coat=1), g, (1, .5, 1)); ball(.018, (x*.057, .113, .118), B, g, (.5, .4, 1)); s.pow.append(box((.066, .02, .03), (x*.057, .112, .142), O, .008, g))
            for q in (-1, 0, 1): kreska([(x*.05, .125, .055), (x*.16, .13, .05+q*.022)], mat("#ffffff", .5), .0014, g)
        s.kap = cylinder(g, .19, .62)

class Swiat:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; s.sc = sc
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; s.niebo = w.node_tree.nodes["Background"]; s.niebo.inputs[0].default_value = (.5, .6, .8, 1); s.niebo.inputs[1].default_value = .05
        sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
        cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; cy.caustics_refractive = False; sc.render.use_persistent_data = True
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
        s.K = {}; s.K["kam"] = kolekcja("kam"); cd = bpy.data.cameras.new("k"); s.cam = link(bpy.data.objects.new("k", cd)); sc.camera = s.cam; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 24; cd.clip_start = .01; cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6; s.cd = cd
        s.reka(); s.pokoj(); s.na_stole(); s.ludzie(); s.bank(); s.szuflada()
        for m in bpy.data.materials:
            if m.use_nodes: m.cycles.emission_sampling = "NONE"
    def reka(s):
        """banknot w dwóch klockowych dłoniach, dziecko kamery"""
        s.K["note"] = kolekcja("note"); s.nota = empty((0, 0, -.5), s.cam); n = s.nota; S = mat("#efbd98", .5, sheen=.2); R = mat("#46618c", .95, bump=1, bscale=140, sheen=.5); s.n_k = kartka(.40, .1826, obraz("rewers.jpg", .7), n, wyg=.012, n=30); s.dl = []
        for x in (-1, 1):
            e = empty((x*.206, -.018, 0), n); s.dl.append(e); box((.034, .075, .03), (-x*.004, .012, .016), S, .013, e, rot=(.1, 0, x*.95), seg=5)
            for i in range(4): box((.06, .023, .024), (x*.002, .045-i*.026, -.03), S, .010, e, seg=5)
            box((.07, .11, .055), (x*.05, -.015, -.012), S, .024, e, seg=5); box((.10, .09, .085), (x*.085, -.095, -.012), R, .03, e, rot=(0, 0, x*.5), seg=5); box((.105, .4, .09), (x*.175, -.29, -.02), R, .035, e, rot=(0, 0, x*.4), seg=5)
        s.n_l = light("AREA", (.05, .30, .35), 1.6, "#ffe6c0", .3, (rad(-40), 0, 0), n)
        # czerwony flamaster: kółko, daszek i litera N
        F = mat("#e01020", .35, emit=.25); X, Y = -.40/2+.40*760/4096, .1826/2-.1826*1430/1870; s.sl = (X, Y)
        k = [(X+.0725*(1+.05*math.sin(a*.5))*math.cos(a+2.2), Y+.0125*(1+.10*math.sin(a*.7))*math.sin(a+2.2)-.0004, .0016) for a in [i/60*(math.tau+.5) for i in range(61)]]; s.kolko = kreska(k, F, .0011, n)
        q = X+.0535; s.dasz = kreska([(q-.0045, Y-.0150, .0024), (q, Y-.0085, .0024), (q+.0045, Y-.0150, .0024)], F, .0008, n); s.N = [kreska([a, b], F, .0011, n) for a, b in (((q-.0055, Y-.034, .0022), (q-.006, Y-.0180, .0022)), ((q-.006, Y-.0180, .0022), (q+.006, Y-.034, .0022)), ((q+.006, Y-.034, .0022), (q+.0058, Y-.0175, .0022)))]
    def pokoj(s):
        s.K["pok"] = kolekcja("pok"); dr = mat("#6b3d20", .32, coat=.5, bump=.06, bscale=14); dr2 = mat("#8a5630", .35, coat=.4); tap = tex_mat("tapeta", "#c7b48a", "#d8c8a2", .8, .9); Y = 2.35
        box((7, 7, .1), (0, 0, -.05), tex_mat("parkiet", "#8a5a30", "#a06c3c", 1, .35, "#3a2413", .3), 0); box((3.2, 2.2, .02), (0, .3, .01), mat("#7c2b2b", 1, bump=1, bscale=200), .005); box((7, .1, 2.7), (0, Y+.05, 1.35), tap, 0); box((.1, 7, 2.7), (-2.35, 0, 1.35), tap, 0); box((.1, 7, 2.7), (2.35, 0, 1.35), tap, 0); box((7, 7, .1), (0, 0, 2.72), mat("#ddd6c6", .9), 0); box((7, .1, 2.7), (0, -3.4, 1.35), tap, 0)
        # meblościanka po lewej
        for x0 in (-1.95, -1.12):
            box((.82, .45, 2.15), (x0, Y-.23, 1.075), dr, .012)
            for z, h in ((.35, .62), (1.95, .34)): [box((.385, .02, h), (x0+q*.2, Y-.465, z), dr2, .008) for q in (-1, 1)]; [ball(.014, (x0+q*.04, Y-.485, z), mat("#c9a24a", .25, metal=1), seg=10) for q in (-1, 1)]
            for z in (.95, 1.35): box((.74, .02, .34), (x0, Y-.462, z), mat("#23140b", .5), .004); box((.76, .06, .02), (x0, Y-.475, z-.17), dr2, .004)
        r = random.Random(5); kr = mat("#dbe9ee", .06, coat=1)
        for i in range(9): x = -2.24+i*.072; box((.055, .05, r.uniform(.2, .29)), (x, Y-.50, .80+.12), mat(r.choice(("#8c2f22", "#2f4a6b", "#c9a24a", "#3f5f43", "#e0d6c0")), .7), .006)
        for i in range(5): cyl(.03, .14, (-2.2+i*.13, Y-.50, 1.26), kr, r2=.05, seg=10)
        for i in range(6): cyl(.022, .10, (-1.42+i*.11, Y-.50, 1.235), kr, r2=.032, seg=10)
        box((.5, .1, .30), (-1.12, Y-.50, .94), mat("#1c1c1f", .4), .02); s.tv = quad(.36, .24, (-1.16, Y-.553, .94), obraz("tv.png", .4, 1.6)); s.tv_l = light("AREA", (-1.16, Y-.62, .94), 6, "#8fb8ff", .4, (rad(-90), 0, 0))
        # okno w tle, fajerwerki
        box((1.15, .06, 1.35), (.30, Y-.01, 1.55), mat("#efece2", .4), .012); s.szyba = quad(1.02, 1.22, (.30, Y-.045, 1.55), mat("#0b1534", .3, emit=.5)); s.szyba_d = quad(1.02, 1.22, (.30, Y-.046, 1.55), mat("#dfeaf6", .5, emit=2.4)); s.okna = []
        for i in range(16):
            for j in range(9):
                if r.random() < .3: s.okna.append(quad(.03, .042, (-.17+i*.063, Y-.05, 1.0+j*.075), mat(r.choice(("#ffcf7a", "#ffe2b0", "#9fc4ff")), 1, emit=2)))
        box((.04, .05, 1.3), (.30, Y-.06, 1.55), mat("#efece2", .4), .008); box((1.12, .05, .04), (.30, Y-.06, 1.75), mat("#efece2", .4), .008)
        for x in (-.42, 1.02): [cyl(.045, 1.75, (x+(i-1.5)*.066, Y-.12, 1.5), mat("#b9584a", .95), seg=14) for i in range(4)]
        s.ognie = []
        for q, (x, z, c) in enumerate(((.05, 1.95, "#ff4a5a"), (.58, 1.9, "#ffd24a"), (.32, 1.6, "#58c8ff"))):
            e = empty((x, Y-.07, z)); m_ = mat(c, 1, emit=14)
            for i in range(26): a = i/26*math.tau; k = 1 if i % 2 else .62; box((.05, .006, .008), (math.cos(a)*k, 0, math.sin(a)*k), m_, 0, e, rot=(0, -a, 0))
            e.scale = (.001,)*3; s.ognie.append(e)
        s.blysk = light("AREA", (.30, Y-.2, 1.6), 0, "#ffffff", 1.0, (rad(-90), 0, 0)); s.dzien = light("AREA", (.30, Y-.2, 1.6), 0, "#dce9ff", 1.1, (rad(-75), 0, 0))
        # choinka
        ch = empty((1.62, 1.65, 0)); s.lampki = []; [cyl(.5-i*.09, .46, (0, 0, .55+i*.3), mat("#1b4a2a", .9, bump=1, bscale=40), ch, seg=14, r2=.1) for i in range(5)]; cols = [mat(c, .4, emit=9) for c in ("#ff3b30", "#ffcc33", "#33a0ff", "#3ddc6a")]
        for i in range(46): z = .4+i/46*1.6; R = .5*(1-(z-.3)/1.85)+.03; a = i*2.4; (s.lampki.append(ball(.02, (math.cos(a)*R, math.sin(a)*R, z), cols[i % 4], ch, seg=8)) if i % 3 else ball(.045, (math.cos(a)*R, math.sin(a)*R, z), mat(("#c22", "#c9a24a")[i % 2] if 0 else ("#c02525", "#d0a540")[i % 2], .15, metal=.7), ch, seg=16))
        # kalendarz na drzwiach meblościanki -> na ścianie po prawej od okna
        s.kal = empty((1.17+.12, Y-.03, 1.75)); 
        # zegar ścienny
        # stół
        s.st = empty((0, 0, 0)); TT = .76; s.TT = TT; box((1.5, .95, .05), (0, 0, TT-.028), dr, .012, s.st); kartka(1.44, .89, obraz("cerata.png", .32), s.st, (0, 0, TT)); [box((.07, .07, .72), (x*.66, y*.38, .36), dr, .01, s.st) for x in (-1, 1) for y in (-1, 1)]
        s.klosz = cyl(.27, .20, (0, -.05, 2.02), mat("#c9772e", .8, emit=.35), seg=32, r2=.11); s.sznur = cyl(.006, .6, (0, -.05, 2.4), mat("#222222", .6)); s.lampa = light("AREA", (0, -.05, 1.90), 26, "#ffd9a0", .42); s.wyp = light("AREA", (-.9, -2.1, 2.0), 12, "#ffe3c0", 1.2, (rad(52), 0, rad(-20)))
    def na_stole(s):
        T = s.TT; N1, N5, N0, N50 = (obraz(n) for n in ("n1m.jpg", "n500k.jpg", "n100k.jpg", "n50.jpg"))
        s.K["kasa"] = kolekcja("kasa"); r = random.Random(3)  # stosy pieniędzy 1994
        s.stosy = [plik(int(a), m, None, (x, y, T), q, .26, .119) for a, m, x, y, q in ((22, N5, -.50, .02, .15), (30, N0, -.50, .24, -.1), (16, N1, .50, .03, -.2), (26, N0, .48, .24, .12))]
        s.luz = [kartka(.26, .119, (N1, N5, N0)[i % 3], None, (r.uniform(-.24, .24), r.uniform(-.22, .12), T+.004+i*.0014), (0, 0, r.uniform(-.7, .7)), -.004) for i in range(9)]
        s.K["odc"] = kolekcja("odc"); s.odc = kartka(.36, .203, obraz("odcinek.png"), None, (0, -.24, T+.12), (rad(62), 0, .06), .006)
        s.K["jajko"] = kolekcja("jajko"); s.jajo = empty((0, 0, T)); j = ball(.062, (0, 0, .105), mat("#e9c4a0", .45, bump=.05, bscale=200), s.jajo, (1, 1, 1.3), 48); cyl(.045, .05, (0, 0, .025), mat("#f6f3ec", .15, coat=1), s.jajo, r2=.058, seg=40); cyl(.07, .012, (0, 0, .006), mat("#f6f3ec", .15, coat=1), s.jajo, seg=40); s.cn = []
        for n in ("cena_jajko", "cena_nowa"): e = empty((0, -.13, T)); box((.27, .008, .126), (0, 0, .066), mat("#d8c227", .7), .003, e, rot=(-.22, 0, 0)); q = quad(.268, .125, (0, -.0055, .0665), obraz(n+".png", .6), e, (-.22, 0, 0)); s.cn.append(e)
        s.gr = empty((.2, -.2, T)); cyl(.045, .008, (0, 0, .004), mat("#cfd3d8", .25, metal=1), s.gr, seg=40); napis("20", .042, mat("#8f959c", .4, metal=1), s.gr, (0, -.015, .0085), gl=.03, bev=.005)
        s.K["cukier"] = kolekcja("cukier"); s.cuk = empty((0, 0, T)); box((.20, .13, .28), (0, 0, .14), mat("#f3f1ea", .85, bump=.4, bscale=30), .018, s.cuk); box((.19, .05, .05), (0, 0, .29), mat("#f3f1ea", .85, bump=.4, bscale=30), .015, s.cuk); quad(.17, .232, (0, -.0665, .145), obraz("cukier.png", .8), s.cuk); e = s.cuk_c = empty((0, -.15, T)); box((.27, .008, .126), (0, 0, .066), mat("#d8c227", .7), .003, e, rot=(-.22, 0, 0)); quad(.268, .125, (0, -.0055, .0665), obraz("cena_cukier.png", .6), e, (-.22, 0, 0))
        s.K["cyfry"] = kolekcja("cyfry"); G = mat("#e8b23a", .22, metal=1, bump=.03, bscale=80); s.cyf = []; X = [-.555, -.335, -.185, -.035, .185, .335, .485]
        for i, (c, x) in enumerate(zip("5000000", X)): e = empty((x+.03, -.05, T)); napis(c, .25, G, e, (0, 0, .006), (pi/2, 0, 0), .13, .014).scale = (1, 1.75, 1); s.cyf.append(e)
        s.cyX = [x+.03 for x in X]
        s.K["nowe"] = kolekcja("nowe"); s.nowe = [kartka(.24, .11, N50, None, (-.20+(i % 5)*.10, -.10-(i//5)*.14, T+.003+i*.0016), (0, 0, .35-(i % 5)*.17), -.003) for i in range(10)]
        s.K["mlot"] = kolekcja("mlot"); dr = mat("#5a2c14", .3, coat=.7); gz = mat("#c9a24a", .25, metal=1); s.ram = empty((0, .10, T)); box((.62, .03, .36), (0, .012, .20), dr, .012, s.ram, rot=(-.16, 0, 0)); box((.56, .02, .30), (0, .0, .198), mat("#173a2c", 1, sheen=.6), .004, s.ram, rot=(-.16, 0, 0)); kartka(.50, .228, obraz("rewers.jpg", .6), s.ram, (0, -.012, .196), (pi/2-.16, 0, 0)); cyl(.10, .025, (.28, -.22, T+.0125), dr, seg=40); s.mlo = empty((.62, -.25, T+.06)); cyl(.045, .16, (-.34, 0, .02), dr, s.mlo, (0, 0, 0), seg=32); [cyl(.048, .014, (-.34, 0, .02+z), gz, s.mlo, seg=32) for z in (-.05, .05)]; cyl(.015, .36, (-.15, 0, .02), dr, s.mlo, (0, pi/2, 0))
        s.K["herb"] = kolekcja("herb"); cu = mat("#f6f3ec", .15, coat=1); s.kub = empty((-.36, -.12, T)); cyl(.10, .012, (0, 0, .006), cu, s.kub, seg=40); cyl(.045, .09, (0, 0, .055), cu, s.kub, r2=.062, seg=40); cyl(.055, .002, (0, 0, .096), mat("#7a3510", .1, coat=1), s.kub, seg=40); s.cias = empty((.34, -.1, T)); cyl(.17, .012, (0, 0, .006), cu, s.cias, seg=48)
        for i in range(3): a = i*2.1; e = empty((math.cos(a)*.07, math.sin(a)*.07, .015), s.cias); e.rotation_euler[2] = a; box((.10, .085, .03), (0, 0, .015), mat("#a86a32", .8, bump=.5), .008, e); box((.10, .085, .035), (0, 0, .048), mat("#f3dc8a", .7), .008, e); box((.10, .085, .012), (0, 0, .072), mat("#5a2f18", .4, coat=.4), .005, e)
        # zegar i kalendarz: osobne zbliżenia na ścianie
        s.K["zeg"] = kolekcja("zeg"); z = s.zeg = empty((0, -6, 1.6)); box((1.6, .05, 2.6), (0, .06, 0), tex_mat("tapeta", "#c7b48a", "#d8c8a2", .8, .9), 0, z); d2 = mat("#5a2c14", .3, coat=.6); cyl(.33, .09, (0, 0, 0), d2, z, (pi/2, 0, 0), 64); cyl(.292, .012, (0, -.044, 0), mat("#c9a24a", .25, metal=1), z, (pi/2, 0, 0), 64); q = quad(.56, .56, (0, -.0515, 0), obraz("zegar.png", .5), z)
        me = q.data; me.clear_geometry(); v = [(.28*math.cos(a), 0, .28*math.sin(a)) for a in [i/64*math.tau for i in range(64)]]; me.from_pydata(v, [], [tuple(range(64))]); uv = me.uv_layers.new(); [setattr(uv.data[l.index], "uv", (.5+v[l.vertex_index][0]/.56, .5+v[l.vertex_index][2]/.56)) for l in me.loops]
        BL = mat("#17110c", .3); s.wsk = []
        for dl, gr, y in ((.13, .022, -.060), (.205, .015, -.066), (.22, .005, -.071)): e = empty((0, y, 0), z); box((gr, .005, dl+.04), (0, 0, dl/2-.02), BL if gr > .01 else mat("#b3202c", .4), .002, e); s.wsk.append(e)
        cyl(.018, .03, (0, -.065, 0), mat("#c9a24a", .25, metal=1), z, (pi/2, 0, 0)); s.z_l = light("AREA", (-.4, -1.0, .8), 14, "#ffdca8", .5, (rad(52), 0, rad(-22)), z)
        s.K["kal"] = kolekcja("kal"); k = s.kal = empty((0, -12, 1.6)); box((1.8, .05, 2.8), (0, .06, 0), tex_mat("tapeta", "#9fb0a0", "#b2c0ae", .8, .9), 0, k); box((.62, .05, .82), (0, .012, 0), mat("#e8e2d2", .9), .006, k); box((.64, .08, .05), (0, -.005, .42), mat("#7a2020", .4), .01, k); s.kstr = quad(.6, .8, (0, -.022, 0), obraz("k94.png", .8), k); s.kfl = empty((0, -.026, .40), k); s.kf = quad(.6, .8, (0, 0, -.40), obraz("k94.png", .8), s.kfl); light("AREA", (.4, -1.2, .9), 20, "#fff0d8", .6, (rad(50), 0, rad(20)), k)
    def ludzie(s):
        s.K["tata"] = kolekcja("tata"); s.tata = Osoba("tata"); s.t_kap = cylinder(s.tata.glowa, s.tata.gora+.065); s.K["babcia"] = kolekcja("babcia"); s.babcia = Osoba("babcia"); s.b_kap = cylinder(s.babcia.glowa, s.babcia.gora+.09, .8); s.K["kot"] = kolekcja("kot"); s.kot = Kot()
        for o in (s.tata, s.babcia): o.root.rotation_euler[2] = pi
    def bank(s):
        s.K["bank"] = kolekcja("bank"); b = s.bnk = empty((12, 0, 0)); m = mat("#d8dde2", .6); drw = mat("#7a5230", .35, coat=.4); box((4, .1, 3), (0, 1.6, 1.5), mat("#9fb2bd", .9), 0, b); box((4, .45, 1.0), (0, 0, .5), drw, .015, b); box((4, .55, .05), (0, -.02, 1.02), mat("#3a3f45", .25, coat=.5), .015, b)
        for x in (-1.1, 1.1): box((1.4, .12, 1.7), (x, .08, 1.9), m, .01, b)
        box((.9, .12, .75), (0, .08, 2.32), m, .01, b); quad(.86, .19, (0, .015, 2.12), obraz("wymiana.png", .6), b); s.zal = empty((0, .03, 1.95), b)
        for i in range(12): box((.86, .03, .078), (0, 0, .04+i*.08), mat("#a9b0b6", .35, metal=.7), .012, s.zal)
        s.zam = quad(.60, .35, (0, -.02, .50), obraz("zamkniete.png", .7), s.zal); s.b_l = light("AREA", (0, -1.3, 2.7), 60, "#eaf4ff", 1.2, (rad(35), 0, 0), b); light("AREA", (0, .8, 2.7), 22, "#ffffff", .6, None, b); s.pani = Osoba("pani"); s.pani.root.parent = b; s.pani.root.location = (0, .62, .02); s.pani.root.rotation_euler[2] = pi
        s.b_st = plik(24, obraz("n500k.jpg"), b, (-.14, -.12, 1.046), .12, .28, .128); s.b_st2 = plik(12, obraz("n100k.jpg"), b, (.20, -.13, 1.046), -.2, .28, .128)
    def szuflada(s):
        s.K["szuf"] = kolekcja("szuf"); q = s.szu = empty((20, 0, 0)); dr = mat("#6b3d20", .32, coat=.5, bump=.06, bscale=14); dj = mat("#b98a54", .7, bump=.1, bscale=20); box((1.4, .7, .06), (0, .45, 1.03), dr, .01, q); box((1.4, .02, 1), (0, .8, .5), dr, 0, q)
        for x in (-.62, .62): box((.16, .7, 1.0), (x, .45, .5), dr, .01, q)
        box((1.1, .68, .58), (0, .47, .29), dr, .01, q); kartka(.9, .5, mat("#efe7d6", .95), q, (0, .42, 1.062)); box((3, 3, .02), (0, -.5, -.01), tex_mat("parkiet", "#8a5a30", "#a06c3c", 1, .35, "#3a2413", .3), 0, q); box((4, .1, 3), (0, .9, 1.5), tex_mat("tapeta", "#c7b48a", "#d8c8a2", .8, .9), 0, q)
        e = s.szu_r = empty((0, 0, .60), q); box((1.04, .62, .02), (0, .42, .02), dj, 0, e); [box((.02, .62, .26), (x*.52, .42, .14), dj, .003, e) for x in (-1, 1)]; box((1.04, .02, .26), (0, .73, .14), dj, .003, e); box((1.10, .035, .36), (0, .095, .18), dr, .012, e); box((.98, .01, .26), (0, .075, .18), mat("#8a5630", .35, coat=.4), .006, e)
        for x in (-.26, .26): cyl(.03, .04, (x, .05, .18), mat("#c9a24a", .25, metal=1), e, (pi/2, 0, 0)); 
        r = random.Random(11); N = [obraz(n) for n in ("n1m.jpg", "n500k.jpg", "n100k.jpg")]; s.sz_b = []
        for i in range(46): s.sz_b.append(kartka(.26, .119, N[i % 3], e, (r.uniform(-.36, .36), r.uniform(.21, .62), .06+i*.0032), (r.uniform(-.09, .09), r.uniform(-.09, .09), r.uniform(-1.6, 1.6)), r.uniform(-.012, .012)))
        cyl(.05, .02, (.38, .30, .225), mat("#c23b3b", .4, coat=.6), e, seg=30); ball(.03, (-.41, .24, .22), mat("#3f78a8", .3, coat=1), e); 
        s.lec = []; r = random.Random(2)
        for i in range(22): o = kartka(.26, .119, N[i % 3], q, wyg=.012); s.lec.append((o, r.uniform(-.3, .3), r.uniform(-.5, .5), r.uniform(1.0, 1.75), [r.uniform(-4, 4) for _ in range(3)], r.uniform(0, .5)))
        s.s_l = light("AREA", (-.3, -.7, 1.75), 26, "#ffe2b4", .5, (rad(32), 0, rad(-15)), q); s.s_g = light("AREA", (0, .30, .84), 0, "#ffcf70", .5, (pi, 0, 0), e)
        s.s_l.visible_glossy = False; s.dlon = empty((0, .0, .78), q); S = mat("#efbd98", .5, sheen=.2); R = mat("#46618c", .95, bump=1, bscale=140, sheen=.5); [box((.022, .06, .024), (-.036+i*.025, .015, -.004), S, .01, s.dlon, seg=5) for i in range(4)]; box((.105, .09, .05), (0, -.055, .006), S, .022, s.dlon, seg=5); box((.03, .07, .03), (-.062, -.03, .0), S, .012, s.dlon, rot=(0, 0, -.5), seg=5); box((.12, .36, .09), (0, -.27, .0), R, .035, s.dlon, rot=(-.0, 0, 0), seg=5)
    def pokaz(s, *n):
        for k, c in s.K.items(): c.hide_render = k != "kam" and k not in n
