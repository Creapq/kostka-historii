"""Scena części 3: wszystko z części 2 + większe lustro w przedpokoju i chłopiec za drzwiami (ten sam sweter co ręce widza)."""
import sys
from pathlib import Path
_T = Path(__file__).resolve().parent; sys.path.insert(0, str(_T.parent.parent/"niety2/film"))
import scena2
from scena2 import *
TU = _T

class Swiat3(Swiat2):
    def __init__(s):
        super().__init__(); s.chlopiec(); s.lustro()
        im = s.d_ekran.data.materials[0].node_tree.nodes["T"]; im.image = bpy.data.images.load(str(TU/"ekrany/jego3.png"))
        for m in bpy.data.materials:
            if m.use_nodes: m.cycles.emission_sampling = "NONE"
    def lustro(s):
        W = .82
        for o in list(bpy.context.scene.collection.objects):  # stare małe lustro z ramą
            if o.type == "MESH" and not o.parent and abs(o.location.y-1.15) < .001 and abs(o.location.z-1.5) < .001: bpy.data.objects.remove(o)
        zl = mat("#8a6a2c", .3, metal=1, bump=.3, bscale=40); y, z, b, h = 1.15, 1.48, 1.0, 1.2
        box((.008, b, h), (-W+.03, y, z), mat("#e8eef0", .015, metal=1), 0)
        for dy in (-1, 1): box((.05, .07, h+.14), (-W+.03, y+dy*(b/2+.035), z), zl, .018)
        for dz in (-1, 1): box((.05, b, .07), (-W+.03, y, z+dz*(h/2+.035)), zl, .018)
    def chlopiec(s):
        p = s.syn = Postac(kurtka="#6b7078", szalik="#5d6168", wlos="#5a3a22", skora="#efbd98"); bez_czapki(p); H = mat("#5a3a22", .7, bump=.7, bscale=70); K = mat("#6b7078", .95, bump=1, bscale=140, sheen=.5)
        for o in list(p.glowa.children):  # bez wąsów
            if o.type == "MESH" and abs(o.location.z-.108) < .002: bpy.data.objects.remove(o)
        for o in list(p.tors.children):  # bez śniegu, suwaka i końcówki szalika
            if o.type == "MESH" and (o.data.materials[0].name == mat("#ffffff", .9).name or abs(o.location.y-.2) < .001 or abs(o.location.y-.182) < .001): bpy.data.objects.remove(o)
        box((.60, .385, .62), (0, 0, .30), K, .09, p.tors, seg=6)
        box((.50, .46, .14), (0, -.01, .455), H, .065, p.glowa, seg=6); box((.5, .2, .34), (0, -.15, .30), H, .07, p.glowa, seg=5)
        for i, (x, k) in enumerate(((-.17, .25), (-.06, .1), (.05, -.12), (.16, -.28))): box((.125, .06, .13), (x, .212, .40), H, .025, p.glowa, rot=(0, k, 0))
        for o, _ in p.oczy: o.scale = (1.13,)*3
        powieki(p, "#e3ad86"); p.root.scale = (.70,)*3; p.root.location = (0, 95, 0)
