"""Scena 3D filmu „Nie otwieraj” (Blender/Cycles): klatka schodowa w bloku, przedpokój, tata, ten drugi, ręce z telefonem.
Bez klatek kluczowych: film.py ustawia stan sceny dla każdej klatki i renderuje."""
import bpy, math, random
from mathutils import Vector, Euler, Matrix
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = None

def lin(h, a=1.0):
    h = h.lstrip("#"); s = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return (*[c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in s], a)

_m = {}
def mat(color, rough=.5, emit=0, metal=0, bump=0, bscale=60, sheen=0, coat=0):
    k = (color, rough, emit, metal, bump, bscale, sheen, coat)
    if k in _m: return _m[k]
    m = bpy.data.materials.new("m%d" % len(_m)); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; b.inputs["Sheen Weight"].default_value = sheen
    if emit: b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = emit
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 4
        co = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .01
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    _m[k] = m; return m

def tex_mat(kind, c1, c2, scale=1, rough=.5, c3=None, coat=0):
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    co = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nt.links.new(co.outputs["Object"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (scale,)*3
    if kind == "lastryko":
        v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 45; nt.links.new(mp.outputs[0], v.inputs["Vector"])
        s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(v.outputs["Color"], s.inputs[0])
        r = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(s.outputs[0], r.inputs[0])
        e = r.color_ramp; e.interpolation = "CONSTANT"; e.elements[0].color = lin(c1); e.elements[1].position = .62; e.elements[1].color = lin(c2)
        x = e.elements.new(.84); x.color = lin(c3)
        nt.links.new(r.outputs[0], b.inputs["Base Color"])
    elif kind == "parkiet":
        mp.inputs["Rotation"].default_value = (0, 0, math.pi/2)
        v = nt.nodes.new("ShaderNodeTexBrick"); nt.links.new(mp.outputs[0], v.inputs["Vector"])
        v.inputs["Color1"].default_value = lin(c1); v.inputs["Color2"].default_value = lin(c2); v.inputs["Mortar"].default_value = lin(c3)
        v.inputs["Scale"].default_value = 1; v.inputs["Brick Width"].default_value = .7; v.inputs["Row Height"].default_value = .11; v.inputs["Mortar Size"].default_value = .003
        nt.links.new(v.outputs[0], b.inputs["Base Color"])
    elif kind == "tapeta":
        s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(mp.outputs[0], s.inputs[0])
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "ADD"; nt.links.new(s.outputs[0], a.inputs[0]); nt.links.new(s.outputs[1], a.inputs[1])
        w = nt.nodes.new("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 38; nt.links.new(a.outputs[0], w.inputs[0])
        q = nt.nodes.new("ShaderNodeMath"); q.operation = "SINE"; nt.links.new(w.outputs[0], q.inputs[0])
        r = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(q.outputs[0], r.inputs[0])
        e = r.color_ramp; e.elements[0].position = .3; e.elements[0].color = lin(c1); e.elements[1].position = .42; e.elements[1].color = lin(c2)
        nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m

def link(o, parent=None, loc=None, rot=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    if loc: o.location = loc
    if rot: o.rotation_euler = rot
    return o

def box(size, loc, m, bev=.01, parent=None, rot=None, seg=3, origin=(0, 0, 0)):
    sx, sy, sz = [s/2 for s in size]; ox, oy, oz = origin
    v = [(x*sx+ox, y*sy+oy, z*sz+oz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    me = bpy.data.meshes.new("b"); me.from_pydata(v, [], [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    o = link(bpy.data.objects.new("b", me), parent, loc, rot); me.materials.append(m)
    if bev:
        d = o.modifiers.new("b", "BEVEL"); d.width = min(bev, min(size)*.49); d.segments = seg; d.limit_method = "NONE"
        for p in me.polygons: p.use_smooth = True
    return o

def ball(r, loc, m, parent=None, scale=(1, 1, 1), seg=32):
    import bmesh
    me = bpy.data.meshes.new("s"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new("s", me), parent, loc); o.scale = scale; me.materials.append(m); return o

def cyl(r, h, loc, m, parent=None, rot=None, seg=28, r2=None):
    import bmesh
    me = bpy.data.meshes.new("c"); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = link(bpy.data.objects.new("c", me), parent, loc, rot); me.materials.append(m); return o

def empty(loc=(0, 0, 0), parent=None): return link(bpy.data.objects.new("e", None), parent, loc)

def light(kind, loc, power, color, size=.2, rot=None, parent=None):
    l = bpy.data.lights.new("l", kind); l.energy = power; l.color = lin(color)[:3]
    if kind == "AREA": l.size = size
    else: l.shadow_soft_size = size
    return link(bpy.data.objects.new("l", l), parent, loc, rot)

def img_mat(path, emit=1.0):
    m = bpy.data.materials.new("img"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(path)); t.name = "T"
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = .25
    nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m

def quad(w, h, loc, m, parent=None, rot=None):  # w płaszczyźnie XZ, patrzy w -Y
    me = bpy.data.meshes.new("q"); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)], [], [(0,1,2,3)])
    me.uv_layers.new(); 
    for i, c in enumerate([(0,0),(1,0),(1,1),(0,1)]): me.uv_layers.active.data[i].uv = c
    o = link(bpy.data.objects.new("q", me), parent, loc, rot); me.materials.append(m); return o


class Postac:
    """Klockowy człowiek patrzący w +Y. Twarz z brył: oczy, brwi, wąsy, uśmiech o zmiennej szerokości."""
    def __init__(s, kurtka="#2b3f63", szalik="#a32a2a", czapka="#5b616b", skora="#e8b48c", wlos="#4a2f1f"):
        s.root = empty(); r = s.root
        J = mat(kurtka, .42, bump=.5, bscale=25, coat=.15); J2 = mat(kurtka, .5); S = mat(skora, .5, sheen=.2); P = mat("#23252c", .8, bump=.3)
        G = mat("#1a1a1d", .6); H = mat(wlos, .8, bump=.6, bscale=80); K = mat(czapka, .95, bump=1, bscale=120, sheen=.4); Z = mat(szalik, .95, bump=1, bscale=110, sheen=.4)
        for x in (-.13, .13):
            box((.235, .25, .74), (x, 0, .42), P, .04, r); box((.25, .36, .13), (x, .05, .065), mat("#3a2a20", .5), .045, r)
        s.tors = empty((0, 0, .78), r); t = s.tors
        for i in range(4): box((.6-.012*abs(i-1.5), .36, .175), (0, 0, .06+i*.155), J, .075, t, seg=5)
        box((.018, .02, .6), (0, .182, .3), mat("#c9ccd2", .3, metal=1), .004, t)
        box((.46, .4, .13), (0, .005, .64), Z, .06, t, seg=5); box((.13, .05, .34), (.1, .2, .46), Z, .02, t, rot=(0, .08, 0))
        s.ramiona = []
        for x in (-1, 1):
            a = empty((x*.375, 0, .57), t); s.ramiona.append(a)
            for i in range(3): box((.195, .22, .17), (0, 0, -.07-i*.145), J, .07, a, seg=5)
            box((.17, .19, .19), (0, .01, -.55), G, .06, a, seg=5); box((.07, .08, .12), (-x*.09, .06, -.52), G, .03, a)
        s.glowa = empty((0, .01, .70), t); g = s.glowa
        box((.46, .42, .43), (0, 0, .23), S, .085, g, seg=6)
        for x in (-1, 1): box((.05, .11, .12), (x*.245, -.01, .2), S, .022, g)
        # czapka
        box((.50, .46, .19), (0, 0, .465), K, .085, g, seg=6); box((.52, .48, .1), (0, 0, .392), K, .035, g); ball(.062, (0, 0, .585), Z, g)
        for i in range(10): box((.012, .012, .1), (-.235+i*.052, .236, .392), K, .004, g)
        box((.48, .3, .16), (0, -.08, .24), H, .05, g)
        # oczy
        W = mat("#f6f4ee", .12, coat=1); B = mat("#050506", .08, coat=1); s.oczy = []; s.powieki = []
        for x in (-.105, .105):
            o = empty((x, .205, .225), g); ball(.062, (0, 0, 0), W, o, (1, .42, 1.12)); p = empty((0, 0, 0), o)
            ball(.026, (0, .022, 0), B, p, (1, .35, 1)); ball(.007, (.009, .032, .011), mat("#ffffff", .1, emit=1.5), p); s.oczy.append((o, p))
        s.brwi = [box((.12, .03, .03), (x, .225, .315), H, .012, g) for x in (-.105, .105)]
        box((.075, .08, .085), (0, .235, .155), S, .032, g, seg=5)
        # wąsy
        for x in (-1, 1): box((.115, .04, .044), (x*.053, .228, .108), H, .019, g, rot=(0, x*.2, 0))
        # usta: ciemny wykrój i zęby
        s.usta = bpy.data.objects.new("u", bpy.data.meshes.new("u")); link(s.usta, g); s.usta.data.materials.append(mat("#1a0505", .5))
        s.zeby = bpy.data.objects.new("z", bpy.data.meshes.new("z")); link(s.zeby, g); s.zeby.data.materials.append(mat("#f3ecd9", .22, coat=.6)); s.zeby.data.materials.append(mat("#8d8068", .5))
        for i in range(9):  # śnieg na ramionach
            rnd = random.Random(i); ball(.014+rnd.random()*.014, (rnd.choice((-1, 1))*(.2+rnd.random()*.22), rnd.uniform(-.1, .12), .60+rnd.random()*.03), mat("#ffffff", .9), t, (1.5, 1.4, .5), 12)
        s.usmiech(.5); s._u = None
    def usmiech(s, k, otw=.0):
        """k 0..1 szerokość i wygięcie, otw 0..1 rozchylenie"""
        if getattr(s, "_u", None) == (k, otw): return
        s._u = (k, otw); n = 24; hw = .055+.092*k; cur = .012+.068*k; th = .012+.03*k+.035*otw; y0 = .2125
        def curve(u, d): return (u*hw, y0+d-.012*u*u*(k > .6), .052+cur*(u*u)-.022*k)
        def mesh(ob, d, tb, tt, w=1, gaps=False):
            v = []; f = []; mi = []
            for i in range(n+1):
                u = (i/n*2-1)*w; x, y, z = curve(u, d); e = max(.0, 1-abs(u)**3.2)
                v += [(x, y, z-tb*e), (x, y, z+tt*e)]
            for i in range(n): f.append((i*2, i*2+1, i*2+3, i*2+2))
            ob.data.clear_geometry(); ob.data.from_pydata(v, [], f)
            if gaps:
                for i, p in enumerate(ob.data.polygons): p.material_index = 0
            ob.data.update()
        mesh(s.usta, .0035, th, th*.7); mesh(s.zeby, .0065, th*.62, th*.42, .93)
        # linie między zębami: cienkie pionowe paski
        me = s.zeby.data; v = [tuple(q.co) for q in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]; m = [0]*len(f)
        for i in range(-5, 6):
            u = i/5.6*.93; x, y, z = curve(u, .0072); e = max(0, 1-abs(u)**3.2); b = len(v); w = .0011
            v += [(x-w, y, z-th*.62*e), (x+w, y, z-th*.62*e), (x+w, y, z+th*.42*e), (x-w, y, z+th*.42*e)]; f.append((b, b+1, b+2, b+3)); m.append(1)
        me.clear_geometry(); me.from_pydata(v, [], f)
        for p, q in zip(me.polygons, m): p.material_index = q
        me.update()
    def patrz(s, x, z):
        for o, p in s.oczy: p.location = (x*.026, 0, z*.03)


class Dlon:
    """Ręka widza z telefonem, dziecko kamery (kamera patrzy w -Z)."""
    def __init__(s, cam):
        s.root = empty((0, 0, 0), cam); r = s.root; S = mat("#efbd98", .5, sheen=.2); B = mat("#6b7078", .95, bump=1, bscale=140, sheen=.5)
        # telefon: x szer., y wys., z ku widzowi
        box((.078, .162, .009), (0, 0, 0), mat("#15161a", .25, metal=.6), .0045, r, seg=4)
        s.ekran_m = img_mat(HERE/"ekrany"/"blokada.png", 1.6)
        me = bpy.data.meshes.new("e"); w, h = .0365, .0785; me.from_pydata([(-w,-h,.0047),(w,-h,.0047),(w,h,.0047),(-w,h,.0047)], [], [(0,1,2,3)]); me.uv_layers.new()
        for i, c in enumerate([(0,0),(1,0),(1,1),(0,1)]): me.uv_layers.active.data[i].uv = c
        e = link(bpy.data.objects.new("e", me), r); me.materials.append(s.ekran_m)
        box((.07, .1, .032), (.02, -.03, -.024), S, .015, r, seg=5)
        for i in range(4): box((.024, .021, .02), (-.043, .018-i*.0235, -.004), S, .0085, r, seg=5); box((.05, .021, .02), (-.02, .018-i*.0235, -.016), S, .0085, r, seg=5)
        s.kciuk = box((.021, .062, .02), (.041, -.02, .008), S, .009, r, rot=(.1, 0, .32), seg=5)
        box((.066, .06, .05), (.034, -.1, -.026), S, .02, r, rot=(0, 0, .25), seg=5)
        box((.096, .06, .078), (.05, -.15, -.028), B, .024, r, rot=(0, 0, .3), seg=5); box((.105, .4, .088), (.115, -.355, -.034), B, .035, r, rot=(0, 0, .3), seg=5)
        s.blask = light("AREA", (0, 0, .012), .06, "#cfe0ff", .07, (math.pi, 0, 0), r)
    def ekran(s, nazwa):
        t = s.ekran_m.node_tree.nodes["T"]; p = str(HERE/"ekrany"/(nazwa+".png"))
        if t.image.filepath != p: t.image = bpy.data.images.load(p, check_existing=True)


class Swiat:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; s.sc = sc
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
        sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05
        cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; cy.caustics_refractive = False
        sc.render.use_persistent_data = True
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
        cd = bpy.data.cameras.new("k"); s.cam = link(bpy.data.objects.new("k", cd)); sc.camera = s.cam
        cd.type = "PANO"; (cd if hasattr(cd, "panorama_type") else cd.cycles).panorama_type = "FISHEYE_EQUISOLID"; s.fe = cd if hasattr(cd, "fisheye_lens") else cd.cycles
        cd.sensor_width = 36; s.fe.fisheye_fov = math.radians(179); s.lens(16); cd.clip_start = .005
        s.klatka(); s.mieszkanie()
        s.tata = Postac(); s.tata.root.location = (0, -.98, 0)
        s.drugi = Postac(); s.drugi.root.location = (0, 5.6, 0); s.drugi.root.rotation_euler[2] = math.pi
        g = s.drugi.ramiona[1]; s.d_tel = empty((0, .1, -.6), g)
        box((.085, .012, .17), (0, 0, 0), mat("#15161a", .3), .005, s.d_tel); s.d_ekran = quad(.076, .16, (0, -.0075, 0), img_mat(HERE/"ekrany"/"jego.png", 2.2), s.d_tel)
        s.d_blask = light("AREA", (0, -.03, 0), 1.2, "#b9ceff", .1, (math.radians(-90), 0, 0), s.d_tel)
        s.reka = Dlon(s.cam)
    def lens(s, f): s.fe.fisheye_lens = f

    def klatka(s):
        kr = mat("#d8cfae", .85, bump=.25, bscale=18); lam = mat("#5f8a62", .28, coat=.35, bump=.1, bscale=9); pas = mat("#3f5f43", .3)
        las = tex_mat("lastryko", "#8f8a80", "#b9b2a2", 1, .3, "#5a544c", .3)
        X0, X1, Y0 = -1.55, 2.3, -3.3
        box((6, 5, .2), (0, -2.48, -.1), las, 0); box((6, 5, .2), (0, -2.48, 2.75), mat("#cfc9b8", .9), 0)
        def sciana(size, loc):
            sx, sy, _ = size; x, y = loc
            box((sx, sy, 1.4), (x, y, .7), lam, 0); box((sx, sy, 1.4), (x, y, 2.1), kr, 0); box((sx+.006, sy+.006, .035), (x, y, 1.4), pas, 0)
        sciana((.2, 4), (X0-.1, Y0/2)) if False else sciana((.2, 4, 0), (X0-.1, Y0/2)); sciana((.2, 4, 0), (X1+.1, Y0/2)); sciana((4.4, .2, 0), (.3, Y0-.1))
        # winda na wprost
        me = mat("#7b7f7a", .35, metal=.7); box((1.0, .08, 2.1), (-.62, Y0+.03, 1.05), mat("#4a4d48", .5, metal=.4), .01); box((.86, .06, 2.0), (-.62, Y0+.07, 1.0), mat("#8a4a2c", .45, coat=.2, bump=.1), .01)
        box((.12, .03, .7), (-.62, Y0+.1, 1.35), mat("#0a0c0d", .1), .01); box((.03, .06, .22), (-.28, Y0+.13, 1.05), me, .01)
        box((.09, .03, .15), (.05, Y0+.02, 1.2), me, .008); s.guzik = cyl(.018, .02, (.05, Y0+.04, 1.2), mat("#ff3b1f", .3, emit=6), rot=(math.pi/2, 0, 0))
        # numer piętra
        cu = bpy.data.curves.new("t", "FONT"); cu.body = "4"; cu.size = .55; cu.align_x = "CENTER"; cu.font = bpy.data.fonts.load(str(HERE/"../../../kreska/fonty/Poppins-ExtraBold.ttf"))
        link(bpy.data.objects.new("t", cu), None, (.42, Y0+.004, 1.75), (math.pi/2, 0, math.pi)); cu.materials.append(mat("#8c2f22", .7))
        # schody w górę po prawej i poręcz
        for i in range(9): box((1.0, .28, .16), (1.62, -.95-i*.27, .08+i*.16), las, .01)
        met = mat("#3d5a45", .4, metal=.3)
        for i in range(9): cyl(.011, .85, (1.1, -.95-i*.27, .55+i*.16), met)
        a = math.atan2(.16, .27); box((.06, 2.7, .05), (1.1, -2.0, 1.62), mat("#6b3f22", .4, coat=.4), .02, rot=(-a, 0, 0)); box((.03, 2.7, .03), (1.1, -2.0, 1.55), met, .004, rot=(-a, 0, 0))
        # drzwi sąsiada po lewej + wycieraczka, wieniec
        box((.05, .95, 2.08), (X0+.02, -1.75, 1.04), mat("#3a2417", .5), .01); box((.05, .82, 1.98), (X0+.045, -1.75, .99), mat("#74451f", .4, coat=.3, bump=.15), .015)
        for a_ in range(16):
            t = a_/16*math.tau; ball(.055, (X0+.1, -1.75+math.cos(t)*.17, 1.55+math.sin(t)*.17), mat("#1f5a2c", .9, bump=1), None, (1, 1, 1), 12)
            if a_ % 4 == 0: ball(.022, (X0+.155, -1.75+math.cos(t)*.17, 1.55+math.sin(t)*.17), mat("#d02020", .2, coat=1), None, (1, 1, 1), 12)
        box((.75, .45, .02), (0, -.5, .01), mat("#4d3a27", 1, bump=1, bscale=200), .008)
        # licznik i skrzynka
        box((.05, .5, .6), (X0+.03, -.7, 1.75), mat("#b9b49c", .5), .01)
        # lampa
        s.k_klosz = box((.32, .32, .09), (0, -1.75, 2.6), mat("#fff1c9", .4, emit=5), .04); s.k_lampa = light("AREA", (0, -1.75, 2.52), 60, "#ffe2a8", .34)
        s.k_tyl = light("AREA", (0, -.12, 2.0), 7, "#ffe9c4", .3, (math.radians(62), 0, 0)); s.k_tyl.rotation_euler = (math.radians(-55), 0, 0)

    def mieszkanie(s):
        W, L, H = .82, 5.0, 2.55; s.L = L
        tap = tex_mat("tapeta", "#b9a789", "#c9b899", 1, .85); ply = mat("#d9d3c6", .9, bump=.15, bscale=20); li = mat("#6b4427", .4, coat=.3)
        par = tex_mat("parkiet", "#8a5a30", "#a06c3c", 1, .3, "#3a2413", .3)
        box((8, 9.4, .2), (0, 4.72, -.1), par, 0); box((8, 9.4, .2), (0, 4.72, H+.1), ply, 0)
        # ściana z drzwiami
        for x in (-1, 1): box((3.5, .16, H), (x*(1.75+.47), .1, H/2), tap, 0)
        box((.94, .16, H-2.08), (0, .1, 2.08+(H-2.08)/2), tap, 0)
        # przedpokój: ściany boczne z otworem drzwi do pokoju po lewej (x<0 patrząc w głąb = prawa)
        box((.12, L, H), (W+.06, L/2+.1, H/2), tap, 0)
        box((.12, 2.6, H), (-W-.06, 1.4, H/2), tap, 0); box((.12, 1.4, H), (-W-.06, L-.6, H/2), tap, 0); box((.12, .92, H-2.05), (-W-.06, 3.18, 2.05+(H-2.05)/2), tap, 0)
        for x in (W-.008, -W+.008):
            box((.02, L if x > 0 else 2.6, .1), (x, (L/2+.1) if x > 0 else 1.4, .05), li, .005)
            box((.03, L if x > 0 else 2.6, .05), (x, (L/2+.1) if x > 0 else 1.4, 1.0), li, .01)
        for y in (2.72, 3.64): box((.18, .06, 2.08), (-W-.05, y, 1.04), li, .01)
        box((.045, .85, 2.0), (-W-.42, 2.98, 1.0), mat("#e6dfd0", .5), .01, rot=(0, 0, 1.1))
        # drzwi wejściowe: pikowany skaj
        s.drzwi = empty((-.46, .1, 0)); d = s.drzwi; sk = mat("#5d1f23", .33, coat=.35, bump=.25, bscale=90); gz = mat("#c9a24a", .25, metal=1)
        for x in (-.02, .94): box((.09, .22, 2.05), (x, .02, 1.025), li, .012, d)
        box((1.05, .235, .09), (.46, .02, 2.1), li, .012, d); box((.88, .06, 2.03), (.46, 0, 1.02), sk, .012, d)
        a = .155
        for iz in range(-1, 13):
            for ix in range(0, 6):
                x = .09+ix*a+(a/2 if iz % 2 else 0); z = .16+iz*a
                if x > .86 or z < .1 or z > 1.98: continue
                o = box((a*.7, .05, a*.7), (x, .03, z), sk, .024, d, rot=(0, math.pi/4, 0), seg=4)
                ball(.0085, (x, .042, z+a/2 if z+a/2 < 1.98 else z), gz, d, seg=10) if z+a/2 < 1.98 else None
        cyl(.024, .03, (.46, .075, 1.55), gz, d, (math.pi/2, 0, 0)); s.wizjer = cyl(.013, .034, (.46, .077, 1.55), mat("#ffe9b0", .2, emit=3), d, (math.pi/2, 0, 0))
        box((.05, .02, .22), (.83, .07, 1.05), gz, .01, d); s.klamka = empty((.83, .1, 1.1), d); box((.15, .024, .026), (-.055, .02, 0), gz, .01, s.klamka); cyl(.013, .05, (0, 0, 0), gz, s.klamka, (math.pi/2, 0, 0))
        cyl(.022, .03, (.83, .08, .97), gz, d, (math.pi/2, 0, 0)); box((.14, .05, .09), (.8, .075, 1.3), mat("#8f9298", .3, metal=1), .012, d); box((.05, .02, .025), (.8, .11, 1.3), gz, .008, d)
        for i in range(9): ball(.012, (.7-i*.022+.1, .1, 1.42-abs(i-4)**2*-.004-.06), gz, d, (1.3, .5, .8), 10)
        s.szpara = light("AREA", (0, .16, .012), 1.5, "#ffe2a8", .8, (math.radians(75), 0, 0)); s.szpara.data.shape = "RECTANGLE"; s.szpara.data.size_y = .01
        box((.8, .012, .012), (0, .15, .006), mat("#ffe2a8", .5, emit=4), 0)
        box((.7, .42, .025), (.0, .55, .012), mat("#5a6b52", 1, bump=1, bscale=200), .01)
        # włącznik
        box((.085, .02, .085), (.62, .19, 1.15), mat("#efeadd", .35), .01); s.pstryk = box((.05, .02, .055), (.62, .2, 1.15), mat("#fffaf0", .3), .006)
        # wieszak z kurtkami po stronie x>0
        box((.03, .9, .12), (W-.02, 1.15, 1.72), li, .01)
        for i, c in enumerate(("#a8752a", "#39524a", "#7a2e3b")):
            y = .85+i*.3; box((.13, .25, .8), (W-.1, y, 1.25), mat(c, .95, bump=1, bscale=70, sheen=.3), .055, seg=5); box((.1, .09, .5), (W-.16, y+.1, 1.3), mat(c, .95, bump=1, bscale=70), .04, rot=(0, .06, 0)); box((.1, .02, .02), (W-.06, y, 1.69), gz, .008)
        for i, c in enumerate(("#d8d8d8", "#2a2a33", "#8c3a2a")):
            for q in (0, .12): box((.27, .1, .09), (W-.17, .8+i*.32+q, .045), mat(c, .6), .035)
        # szafka z lustrem po stronie x<0
        box((.22, .8, .8), (-W+.12, 1.15, .4), mat("#7a5230", .4, coat=.3), .015); box((.012, .4, .35), (-W+.235, 1.35, .5), mat("#6a4526", .4), .005); box((.012, .37, .35), (-W+.235, .95, .5), mat("#6a4526", .4), .005)
        box((.03, .62, .95), (-W+.015, 1.15, 1.5), li, .012); box((.008, .54, .87), (-W+.032, 1.15, 1.5), mat("#e8eef0", .03, metal=1), 0)
        box((.1, .1, .015), (-W+.12, 1.0, .81), gz, .004); cyl(.035, .12, (-W+.12, 1.32, .86), mat("#2f6f78", .2, coat=1)); 
        # obrazki
        for y, z, c in ((2.2, 1.6, "#4b6a86"), (3.3, 1.55, "#86634b"), (4.2, 1.62, "#5d7a55")): box((.025, .34, .44), (W-.01, y, z), li, .01); box((.01, .27, .37), (W-.028, y, z), mat(c, .5), 0)
        # lampa w przedpokoju
        s.m_klosz = ball(.13, (0, 1.6, H-.1), mat("#ffe8c0", .5, emit=4), None, (1, 1, .7)); s.m_lampa = light("POINT", (0, 1.6, H-.3), 55, "#ffd39a", .14)
        s.m_klosz_off = mat("#d8cdb8", .4); s.m_klosz_on = s.m_klosz.data.materials[0]
        # salon: okno balkonowe, choinka, kanapa
        Y = 9.2
        for x in (-2.6, 2.6): box((2.8, .15, H), (x, Y, H/2), tap, 0)
        box((2.5, .15, .3), (0, Y, H-.15), tap, 0); s.okno_y = Y
        for x in (-1.2, -.4, .4, 1.2): box((.07, .08, 2.25), (x, Y, 1.12), mat("#efefe9", .4), .01)
        for z in (.05, .8, 2.22): box((2.45, .08, .07), (0, Y, z), mat("#efefe9", .4), .01)
        for x in (-1.32, 1.32):
            for i in range(5): cyl(.07, 2.35, (x+(i-2)*.1, Y-.16, 1.2), mat("#7f7565", .95), seg=16)
        s.niebo_m = mat("#0b1230", 1, emit=1.0); quad(14, 8, (0, Y+7, 3), s.niebo_m)
        rnd = random.Random(4)
        for b in range(4):  # bloki za oknem
            bx = -4.5+b*3; hh = 1.5+rnd.random()*2; box((2.4, .5, 5+hh), (bx, Y+5.5, hh/2-1), mat("#11141d", .9), 0)
            for i in range(5):
                for j in range(9):
                    if rnd.random() < .42: quad(.24, .3, (bx-.9+i*.45, Y+5.23, -2.4+j*.62+hh/3), mat(rnd.choice(("#ffcf7a", "#ffe2b0", "#9fc4ff", "#ffb25a")), 1, emit=1.8))
        s.blysk = light("AREA", (0, Y+.9, 2.2), 0, "#ffffff", 2.6, (math.radians(-75), 0, 0))
        s.noc = light("AREA", (0, Y-.15, 1.4), 7, "#5b7cd0", 2.0, (math.radians(-90), 0, 0))
        # sztuczne ognie: iskry
        s.ognie = []
        for q in range(3):
            e = empty(((-.75, .7, .05)[q], Y+4.4, (2.4, 2.75, 1.9)[q])); m_ = mat(("#ff4a5a", "#ffd24a", "#58c8ff")[q], 1, emit=30)
            for i in range(46):
                k = i+.5; ph = math.acos(1-2*k/46); th = math.pi*(1+5**.5)*k; v_ = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), math.cos(ph)))
                o = box((.02, .02, .13), v_, m_, 0, e); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = v_.to_track_quat("Z", "Y")
            e.scale = (.001,)*3; s.ognie.append(e)
        ch = empty((-1.35, 7.9, 0)); s.lampki = []
        for i in range(5): cyl(.55-i*.1, .5, (0, 0, .55+i*.33), mat("#1b4a2a", .9, bump=1, bscale=40), ch, seg=14, r2=.12)
        cols = [mat(c, .4, emit=14) for c in ("#ff3b30", "#ffcc33", "#33a0ff", "#3ddc6a")]
        for i in range(46):
            z = .4+i/46*1.75; r = .56*(1-(z-.3)/2.0)+.03; t = i*2.4; s.lampki.append(ball(.021, (math.cos(t)*r, math.sin(t)*r, z), cols[i % 4], ch, seg=8))
        s.ch_l = light("POINT", (-.9, 7.3, 1.2), 5, "#ff9a5a", .4)
        box((.8, 1.7, .42), (1.7, 7.2, .25), mat("#4a5560", .95, bump=.6), .1, seg=5); box((.25, 1.7, .8), (2.1, 7.2, .5), mat("#4a5560", .95, bump=.6), .1, seg=5)
        for m in bpy.data.materials:  # drobne źródła świecą tylko do kamery (szybszy render)
            if m.use_nodes: m.cycles.emission_sampling = "NONE"
