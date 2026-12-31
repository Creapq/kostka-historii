"""Klocki: materiały i bryły (z silnika filmu „Nie otwieraj”)."""
import bpy, math, random
from mathutils import Vector, Euler, Matrix
from pathlib import Path
HERE = Path(__file__).resolve().parent
KOL = [None]  # bieżąca kolekcja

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
    KOL[0].objects.link(o)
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

