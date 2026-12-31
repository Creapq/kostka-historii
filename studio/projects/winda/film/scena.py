"""Scena 3D filmu „Regulamin windy”: kabina windy w bloku z prawdziwym lustrem, korytarz piętra, sąsiad, mama, ten z lustra.
Klocki, materiały i uśmiech z filmu niety. Bez klatek kluczowych: film.py ustawia stan dla każdej klatki."""
import sys, importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("baza", Path(__file__).resolve().parents[2]/"niety"/"film"/"scena.py"); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from mathutils import Vector, Euler
import bpy, math, random
lin, mat, tex_mat, link, box, ball, cyl, empty, light, quad = B.lin, B.mat, B.tex_mat, B.link, B.box, B.ball, B.cyl, B.empty, B.light, B.quad
HERE = Path(__file__).resolve().parent; FONT = str(HERE/"../../../kreska/fonty/Poppins-ExtraBold.ttf")

def papier(p, rough=.8):
    m = bpy.data.materials.new("pap"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(p))
    nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; return m
def napis(tx, size, loc, m, rot, parent=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = tx; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.materials.append(m)
    return link(bpy.data.objects.new("t", cu), parent, loc, rot)
def dzieci(o): 
    for c in o.children: yield c; yield from dzieci(c)

class Osoba(B.Postac):
    """Nowe postacie: kto = ja | sasiad | mama | on. Patrzy w +Y."""
    def __init__(s, kto):
        s.kto = kto; s.root = empty(); r = s.root
        K = dict(ja=("#d79a1e", "#f0bd98", "#7a4a22", "#2c3a55"), sasiad=("#6d1f2e", "#e6b090", "#b9b6b0", "#8fa3b8"), mama=("#2f7a5c", "#efbf9f", "#a8431f", "#2b2b36"), on=("#0b0b0e", "#b9b8ad", "#050506", "#08080a"))[kto]
        J = mat(K[0], .85 if kto != "on" else .7, bump=.7, bscale=70, sheen=.3 if kto != "on" else 0); S = mat(K[1], .5, sheen=.2); H = mat(K[2], .85, bump=.8, bscale=60); P = mat(K[3], .85, bump=.4)
        but = mat("#e9e6df" if kto == "ja" else "#5b3a24" if kto == "sasiad" else "#111113", .6)
        for x in (-.12, .12): box((.21, .23, .74), (x, 0, .42), P, .05, r); box((.22, .34, .11), (x, .05, .055), but, .045, r)
        s.tors = empty((0, 0, .78), r); t = s.tors
        if kto == "ja":
            box((.56, .36, .60), (0, 0, .30), J, .12, t, seg=6); box((.34, .05, .19), (0, .175, .17), J, .03, t); box((.44, .42, .14), (0, -.02, .63), J, .06, t, seg=5)
            for x in (-.07, .07): cyl(.008, .2, (x, .2, .52), mat("#f4f0e6", .7), t)
        elif kto == "sasiad":
            box((.62, .42, 1.0), (0, 0, .10), J, .12, t, seg=6); box((.64, .44, .09), (0, 0, .16), mat("#4d1420", .9, bump=.6), .03, t); box((.05, .04, .34), (.1, .23, .02), mat("#4d1420", .9, bump=.6), .015, t)
            box((.2, .03, .36), (0, .205, .44), mat("#dfe6ee", .9), .02, t)
            for i in range(3): box((.02, .035, .36), (-.06+i*.06, .207, .44), mat("#7f9cc0", .9), .004, t)
            for x in (-1, 1): box((.1, .05, .44), (x*.13, .215, .42), mat("#872a3b", .9, bump=.6), .02, t, rot=(0, x*.22, 0), seg=4)
        elif kto == "mama":
            box((.5, .34, .56), (0, 0, .32), J, .12, t, seg=6); box((.62, .46, .5), (0, 0, -.12), J, .16, t, seg=6); box((.4, .03, .7), (0, .235, .02), mat("#f3ead8", .9, bump=.3), .02, t); box((.3, .03, .3), (0, .18, .42), mat("#f3ead8", .9, bump=.3), .02, t)
        else:
            box((.58, .34, 1.25), (0, 0, .02), J, .12, t, seg=6)
            for x in (-1, 1): box((.13, .05, .4), (x*.1, .17, .46), mat("#131318", .6), .02, t, rot=(0, x*.3, 0))
        s.ramiona = []; dl = .62 if kto == "on" else .47
        for x in (-1, 1):
            a = empty((x*(.35 if kto != "sasiad" else .38), 0, .55), t); s.ramiona.append(a)
            box((.17, .2, dl), (0, 0, -dl/2+.05), J, .075, a, seg=5); box((.13, .15, .16), (0, .01, -dl-.02), S, .05, a, seg=5); box((.05, .06, .1), (-x*.075, .05, -dl), S, .022, a)
            if kto == "on":
                for i in range(4): box((.024, .024, .2), (-.05+i*.033, .02, -dl-.15), S, .01, a)
        s.glowa = empty((0, .01, .70), t); g = s.glowa
        if kto == "on": s.glowa.scale = (.88, .9, 1.12)
        box((.44, .40, .43), (0, 0, .23), S, .11, g, seg=7); box((.17, .17, .2), (0, -.01, .68), S, .05, t); ball(.1, (0, -.01, .0), S, g)
        for x in (-1, 1): box((.05, .1, .12), (x*.235, -.01, .2), S, .022, g)
        rn = random.Random(5)
        if kto == "ja":
            box((.47, .43, .15), (0, -.02, .42), H, .06, g, seg=5); box((.47, .16, .3), (0, -.16, .28), H, .05, g)
            for i in range(9): box((.09, .13, .1), (-.2+i*.05, .15+rn.random()*.04, .43-rn.random()*.03), H, .03, g, rot=(.5, rn.uniform(-.4, .4), rn.uniform(-.3, .3)))
            for i in range(5): box((.08, .08, .13), (-.15+i*.075, -.04, .5), H, .025, g, rot=(rn.uniform(-.5, .5), rn.uniform(-.5, .5), 0))
        elif kto == "sasiad":
            for x in (-1, 1): box((.06, .3, .17), (x*.225, -.04, .29), H, .03, g)
            box((.42, .07, .2), (0, -.2, .26), H, .03, g); gz = mat("#e0b23a", .25, metal=1)
            cyl(.1, .27, (.05, -.02, .56), mat("#d9b13b", .3, metal=.7), g, (0, .14, 0), r2=.004); ball(.035, (.07, -.02, .7), mat("#d8232a", .8), g)
            cyl(.103, .02, (.032, -.02, .435), mat("#2a62b8", .4), g, (0, .14, 0))
            for x in (-.105, .105):
                cu = bpy.data.curves.new("ok", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0085; sp = cu.splines.new("POLY"); sp.points.add(31); sp.use_cyclic_u = True; cu.materials.append(mat("#3a2a1c", .3, coat=1))
                for k, pt in enumerate(sp.points): q = k/32*math.tau; pt.co = (math.cos(q)*.086, 0, math.sin(q)*.078, 1)
                link(bpy.data.objects.new("ok", cu), g, (x, .262, .225))
            box((.05, .012, .014), (0, .262, .235), mat("#3a2a1c", .3), .004, g)
        elif kto == "mama":
            box((.48, .42, .2), (0, -.03, .4), H, .08, g, seg=5); box((.48, .16, .38), (0, -.17, .24), H, .06, g); ball(.13, (0, -.1, .58), H, g)
            for x in (-1, 1): box((.06, .16, .3), (x*.225, .06, .27), H, .03, g)
        else:
            box((.46, .3, .3), (0, -.09, .28), H, .08, g, seg=5); cyl(.36, .025, (0, 0, .43), mat("#060608", .8), g, seg=40); cyl(.235, .2, (0, 0, .53), mat("#060608", .8), g, seg=32, r2=.21)
        W = mat("#f6f4ee", .12, coat=1); C = mat("#050506", .08, coat=1); s.oczy = []; q0 = .062 if kto != "on" else .07
        for x in (-.105, .105):
            o = empty((x, .195, .225), g); ball(q0, (0, 0, 0), W if kto != "on" else mat("#fffdf0", .2, emit=.5), o, (1, .42, 1.12)); p = empty((0, 0, 0), o)
            ball(.026 if kto != "on" else .0125, (0, .022 if kto != "on" else .027, 0), C, p, (1, .35, 1)); s.oczy.append((o, p))
            if kto != "on": ball(.007, (.009, .032, .011), mat("#ffffff", .1, emit=1.5), p)
        s.brwi = [box((.12, .03, .026), (x, .215, .325), H, .01, g) for x in (-.105, .105)] if kto != "on" else []
        box((.07 if kto != "sasiad" else .1, .08, .085), (0, .225, .15), S, .032, g, seg=5)
        s.usta = link(bpy.data.objects.new("u", bpy.data.meshes.new("u")), g); s.usta.data.materials.append(mat("#1a0505", .5))
        s.zeby = link(bpy.data.objects.new("z", bpy.data.meshes.new("z")), g); s.zeby.data.materials.append(mat("#f3ecd9" if kto != "on" else "#e8dfb8", .22, coat=.6)); s.zeby.data.materials.append(mat("#8d8068", .5))
        s.usmiech(.4)
    def brew(s, z, k=0):
        for i, b in enumerate(s.brwi): b.location.z = .325+z; b.rotation_euler[1] = k*(-1 if i == 0 else 1)
    def widoczna(s, jest, kam=True):
        for o in [s.root, *dzieci(s.root)]: o.hide_render = not jest; o.visible_camera = kam

class Swiat:
    lens = B.Swiat.lens
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; s.sc = sc
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
        sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05
        cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; cy.caustics_refractive = False
        sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
        cd = bpy.data.cameras.new("k"); s.cam = link(bpy.data.objects.new("k", cd)); sc.camera = s.cam
        cd.type = "PANO"; (cd if hasattr(cd, "panorama_type") else cd.cycles).panorama_type = "FISHEYE_EQUISOLID"; s.fe = cd if hasattr(cd, "fisheye_lens") else cd.cycles
        cd.sensor_width = 36; s.fe.fisheye_fov = math.radians(179); s.lens(16); cd.clip_start = .005
        s.kabina(); s.korytarz()
        s.ja, s.sasiad, s.mama, s.on = [Osoba(k) for k in ("ja", "sasiad", "mama", "on")]
        s.dlon()
        for m in bpy.data.materials:
            if m.use_nodes: m.cycles.emission_sampling = "NONE"
    # kabina: x -.6..+.6, y -1.35 (lustro) .. 0 (drzwi), z 0..2.2
    def kabina(s):
        lam = mat("#8c7660", .4, coat=.3, bump=.12, bscale=7); al = mat("#a9adb0", .32, metal=.9); cz = mat("#17181a", .6)
        box((1.4, 1.6, .1), (0, -.7, -.05), mat("#3a3d3f", .55, bump=.5, bscale=120), 0); box((1.4, 1.6, .1), (0, -.7, 2.25), mat("#c9c6ba", .6), 0)
        for x in (-1, 1):
            box((.08, 1.5, 2.2), (x*.64, -.7, 1.1), lam, 0); box((.02, 1.5, .1), (x*.595, -.7, .05), al, .004); box((.02, 1.5, .03), (x*.595, -.7, .86), al, .004)
            for y in (-.45, -.9): box((.006, .012, 2.2), (x*.599, y, 1.1), cz, 0)
            box((.22, .1, 2.2), (x*.51, .0, 1.1), al, .004)
        box((1.4, .08, 2.2), (0, -1.39, 1.1), lam, 0); box((.84, .1, .18), (0, 0, 2.12), al, .004)
        box((1.06, .02, 1.12), (0, -1.345, 1.42), al, .006); s.lustro = box((1.0, .01, 1.06), (0, -1.333, 1.42), mat("#e9f0ee", .015, metal=1), 0)
        cyl(.018, 1.0, (0, -1.29, .82), al, rot=(0, math.pi/2, 0))
        s.d_l = empty((0, .03, 0)); s.d_p = empty((0, .03, 0)); dr = mat("#7d8a86", .36, metal=.55, bump=.05)
        for e, x in ((s.d_l, -1), (s.d_p, 1)):  # skrzydła z wąskim okienkiem
            box((.13, .04, 2.05), (x*.065, 0, 1.02), dr, .004, e); box((.18, .04, 2.05), (x*.32, 0, 1.02), dr, .004, e); box((.1, .04, 1.1), (x*.18, 0, .55), dr, 0, e); box((.1, .04, .35), (x*.18, 0, 1.875), dr, 0, e)
            for q in (-.055, .055): box((.012, .05, .62), (x*.18+q, 0, 1.4), cz, .003, e)
            box((.012, .045, 2.05), (x*.006, 0, 1.02), cz, 0, e)
        # szyb za okienkami: pasy światła pięter
        s.szyb = empty((0, .22, 0)); box((2.4, .03, 26), (0, 0, 0), mat("#15161a", .9), 0, s.szyb)
        for i in range(-4, 5): box((1.6, .035, .5), (0, -.004, i*2.8), mat("#ffdf9e", .8, emit=2.2), 0, s.szyb)
        # wyświetlacz
        box((.34, .05, .16), (0, -.055, 2.12), mat("#0a0a0b", .2, coat=1), .012); s.cz = mat("#ff2a18", .5, emit=9); s.cyfry = {}
        for n in ("0", "9", "10", "11"): s.cyfry[n] = napis(n, .15, (.05, -.082, 2.115), s.cz, (math.pi/2, 0, 0))
        s.gora = link(bpy.data.objects.new("g", bpy.data.meshes.new("g")), None, (-.1, -.082, 2.12)); s.gora.data.from_pydata([(-.035, 0, -.03), (.035, 0, -.03), (0, 0, .04)], [], [(0, 1, 2)]); s.gora.data.materials.append(s.cz)
        # panel guzików (prawa ściana)
        box((.02, .2, .95), (.592, -.24, 1.22), al, .008); s.guziki = {}; bi = mat("#e9e4d4", .35)
        for i, n in enumerate(["10", "9", "8", "7", "6", "5", "4", "3", "2", "1", "0"]):
            y = -.195-.09*(i % 2); z = 1.62-(i//2)*.115 if n != "0" else 1.045-.02
            if n == "0": y = -.24
            cyl(.034, .03, (.575, y, z), bi, rot=(0, math.pi/2, 0)); napis(n, .04, (.557, y, z), cz, (math.pi/2, 0, -math.pi/2)); s.guziki[n] = (y, z)
        s.ring = cyl(.041, .024, (.577, -.24, 1.025), mat("#ff5a1f", .4, emit=5), rot=(0, math.pi/2, 0))
        # regulamin: środek y=-.72, z=1.45
        s.reg = empty((.594, -.72, 1.45), None); s.reg.rotation_euler[2] = -math.pi/2; quad(.36, .509, (0, 0, 0), papier(HERE/"ekrany"/"regulamin.png"), s.reg)
        for x in (-.15, .15): box((.06, .003, .03), (x, -.002, .245), mat("#d9d2b0", .3), 0, s.reg, rot=(0, x*3, 0))
        s.tasma = empty((-.165, -.003, -.115), s.reg); quad(.335, .124, (.165, 0, -.0235), papier(HERE/"ekrany"/"tasma.png", .35), s.tasma)
        # lampa
        s.lampa_m = mat("#f0fae6", .4, emit=6.01); box((.5, .2, .03), (0, -.7, 2.19), s.lampa_m, .01); s.lampa = light("AREA", (0, -.7, 2.16), 16, "#eaf6e2", .4); s.fil = light("AREA", (0, -1.30, 1.75), 0, "#e6f2e4", .6, (math.radians(80), 0, 0)); s.fil.visible_glossy = False; s.fil.visible_camera = False; s.zimna = light("AREA", (0, -.25, 2.1), 0, "#ff3a22", .3)
    def korytarz(s):
        s.kor = empty(); r = s.kor; dol = mat("#4f6f86", .35, coat=.3, bump=.1, bscale=9); gora = mat("#d5cfbd", .9, bump=.25, bscale=18); L = 5.2; dw = mat("#5b3a24", .45, coat=.2)
        las = tex_mat("lastryko", "#87837b", "#b1aa9b", 1, .3, "#5a544c", .3); box((3, L, .1), (0, .1+L/2, -.05), las, 0, r); box((3, L, .1), (0, .1+L/2, 2.6), gora, 0, r)
        for x in (-1, 1):
            box((.1, L, 1.3), (x*1.1, .1+L/2, .65), dol, 0, r); box((.1, L, 1.3), (x*1.1, .1+L/2, 1.95), gora, 0, r)
            box((.75, .08, 2.6), (x*.785, .12, 1.3), gora, 0, r)
            for y in (1.6, 3.6): box((.04, .95, 2.08), (x*1.045, y, 1.04), dw, .01, r); box((.05, .82, 2.0), (x*1.035, y, 1.0), mat("#7a4c2a" if x > 0 else "#6a3a2a", .4, coat=.3, bump=.15), .015, r); ball(.022, (x*1.0, y-.33, 1.05), mat("#c9a24a", .25, metal=1), r, seg=12); box((.3, .6, .02), (x*.85, y, .012), mat("#4d3a27", 1, bump=1, bscale=200), .006, r)
        box((.8, .08, .5), (0, .12, 2.35), gora, 0, r)
        # ściana końcowa z otwartym mieszkaniem
        Y = L; 
        for x in (-1, 1): box((.68, .1, 1.3), (x*.77, Y, .65), dol, 0, r); box((.68, .1, 1.3), (x*.77, Y, 1.95), gora, 0, r)
        box((.9, .1, .55), (0, Y, 2.33), gora, 0, r)
        for x in (-.45, .45): box((.08, .16, 2.1), (x, Y, 1.05), dw, .01, r)
        s.d_kon = box((.84, .06, 2.05), (0, Y, 1.03), mat("#7a4c2a", .4, coat=.3, bump=.15), .015, r)
        s.miesz_m = mat("#ffcf8a", .9, emit=2.51); s.tlo_m = box((2.4, .05, 2.6), (0, Y+1.3, 1.3), s.miesz_m, 0, r); s.l_miesz = light("AREA", (0, Y+.9, 1.6), 40, "#ffc583", .8, (math.radians(-90), 0, 0), r)
        num = mat("#8c2f22", .7); s.numery = {n: napis(n, .42, (.77, Y-.054, 1.9), num, (math.pi/2, 0, 0), r) for n in ("9", "10", "11")}
        s.k1 = light("AREA", (0, 1.3, 2.5), 26, "#ffe7b5", .4, None, r); s.k2 = light("AREA", (0, 3.6, 2.5), 26, "#ffe7b5", .4, None, r)
        s.kl = mat("#fff3d2", .4, emit=5.01); [box((.4, .3, .05), (0, y, 2.53), s.kl, .01, r) for y in (1.3, 3.6)]
        rn = random.Random(8); s.konf = empty((0, 0, 0), r)  # konfetti po sylwestrze
        for i in range(150): box((.03, .018, .002), (rn.uniform(-.95, .95), rn.uniform(.3, L-.2), .004), mat(rn.choice(("#ff3b5c", "#ffd21f", "#2fa8ff", "#3ddc84", "#ff8ad0")), .6), 0, s.konf, rot=(0, 0, rn.random()*3))
        for i, c in enumerate(("#d8232a", "#ffd21f", "#2f7ae5")): ball(.16, (-.78+i*.13, 4.7-i*.12, 1.9+.1*(i % 2)), mat(c, .2, coat=1), s.konf, (1, 1, 1.2)); cyl(.003, 1.7, (-.78+i*.13, 4.7-i*.12, .95), mat("#dddddd", .8), s.konf)
    def dlon(s):
        S = mat("#f0bd98", .5, sheen=.2); J = mat("#d79a1e", .85, bump=.7, bscale=70, sheen=.3)
        e = s.palec = empty((0, 0, 5), s.cam)  # palec wskazujący, koniec w (0,0,0), idzie w głąb -Z
        box((.021, .021, .09), (0, 0, .045), S, .0095, e, seg=5); box((.075, .06, .085), (.022, -.018, .125), S, .024, e, seg=5)
        for i in range(3): box((.021, .024, .055), (.022+i*.02, -.012, .08), S, .01, e, seg=5)
        box((.024, .07, .03), (-.018, -.02, .1), S, .011, e, rot=(.5, 0, .3), seg=5); box((.085, .075, .4), (.03, -.03, .35), J, .03, e, seg=5)
        w = s.worek = empty((0, 0, 5), s.cam); pl = mat("#101114", .22, coat=.6, bump=1, bscale=14)
        ball(.17, (0, -.24, 0), pl, w, (1, 1.1, .9)); cyl(.03, .14, (0, -.05, 0), pl, w, (math.pi/2, 0, 0), r2=.05); box((.09, .07, .08), (0, .015, 0), S, .03, w, seg=5); box((.1, .1, .34), (.03, .01, .2), J, .035, w, rot=(.1, .1, 0), seg=5)
        for i in range(4): box((.02, .03, .05), (-.035+i*.023, -.005, -.04), S, .009, w, seg=5)
        cyl(.022, .16, (.09, -.13, -.06), mat("#1f5a2c", .1, coat=1), w, (1.3, .4, 0))
