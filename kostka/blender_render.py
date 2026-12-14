"""Etap 2 (Blender/bpy): buduje sceny 3D z plan.json i renderuje klatki (Cycles, bez ekranu).

Uruchomienie: python -m kostka.blender_render out/x/plan.json [--chunk 0/4] [--preview]
"""
import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector, Quaternion, Euler

CELL = 0.62          # metry na kratkę planszy 0..8
RES = (720, 1280)

# ---------------------------------------------------------------- materiały

_mats = {}


def hexcol(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


def mat(color, rough=0.45, emit=0.0, metal=0.0):
    key = (color, rough, emit, metal)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(f"m_{len(_mats)}")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = hexcol(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = hexcol(color)
        b.inputs["Emission Strength"].default_value = emit
    _mats[key] = m
    return m


def img_mat(path):
    key = ("img", path)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(Path(path).stem)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.6
    _mats[key] = m
    return m


# ---------------------------------------------------------------- geometria

def box(name, size, loc=(0, 0, 0), color="#cccccc", bevel=0.03, parent=None, origin="center", material=None,
        rough=0.45, emit=0.0):
    sx, sy, sz = size
    zoff = {"center": 0, "top": -sz / 2, "bottom": sz / 2}[origin]
    v = [(x * sx / 2, y * sy / 2, z * sz / 2 + zoff) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.limit_method = "NONE"
    for p in me.polygons:
        p.use_smooth = True
    ob.data.materials.append(material or mat(color, rough, emit))
    if parent:
        ob.parent = parent
    return ob


def plane(name, size, loc, material, parent=None, rot=(math.pi / 2, 0, 0)):
    w, h = size
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    uv = me.uv_layers.active.data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv[i].uv = c
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.data.materials.append(material)
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def grid_xy(x, y):
    return ((x - 4) * CELL, (4 - y) * CELL)


# ---------------------------------------------------------------- postać

class Character:
    """Klockowy ludzik: nogi, tułów, ręce, kanciasta głowa z twarzą (tekstury), włosy/czapka."""

    def __init__(self, cid, spec, faces_dir):
        self.id = cid
        skin = spec.get("skin", "#f1c27d")
        shirt = spec.get("shirt", spec.get("color", "#3b82f6"))
        pants = spec.get("pants", spec.get("legs", "#1f2937"))
        shoes = spec.get("shoes", "#222222")
        self.root = empty(f"{cid}_root")
        r = self.root
        # nogi (pivot w biodrze)
        self.legs = []
        for side in (-1, 1):
            hip = empty(f"{cid}_hip{side}", (side * 0.165, 0, 0.72), r)
            box(f"{cid}_leg{side}", (0.31, 0.32, 0.62), (0, 0, 0), pants, 0.025, hip, origin="top")
            box(f"{cid}_shoe{side}", (0.315, 0.35, 0.11), (0, -0.01, -0.665), shoes, 0.03, hip)
            self.legs.append(hip)
        # tułów
        self.torso = empty(f"{cid}_torso", (0, 0, 0.72), r)
        box(f"{cid}_body", (0.66, 0.34, 0.66), (0, 0, 0.33), shirt, 0.03, self.torso)
        if spec.get("pattern") == "paski":
            for i in range(3):
                box(f"{cid}_stripe{i}", (0.665, 0.345, 0.07), (0, 0, 0.12 + i * 0.2), spec.get("pattern_color", "#ffffff"), 0.0, self.torso)
        if spec.get("jacket"):
            box(f"{cid}_jacketL", (0.2, 0.35, 0.67), (-0.23, 0, 0.33), spec["jacket"], 0.02, self.torso)
            box(f"{cid}_jacketR", (0.2, 0.35, 0.67), (0.23, 0, 0.33), spec["jacket"], 0.02, self.torso)
        # ręce (pivot w barku)
        self.arms = []
        sleeves = spec.get("sleeves", "long")
        for side in (-1, 1):
            sh = empty(f"{cid}_sh{side}", (side * 0.495, 0, 0.64), self.torso)
            if sleeves == "short":
                box(f"{cid}_sleeve{side}", (0.31, 0.33, 0.24), (0, 0, 0), spec.get("jacket", shirt), 0.025, sh, origin="top")
                box(f"{cid}_arm{side}", (0.29, 0.31, 0.44), (0, 0, -0.22), skin, 0.025, sh, origin="top")
            else:
                box(f"{cid}_arm{side}", (0.3, 0.32, 0.56), (0, 0, 0), spec.get("jacket", shirt), 0.025, sh, origin="top")
                box(f"{cid}_hand{side}", (0.27, 0.29, 0.12), (0, 0, -0.62), skin, 0.03, sh)
            self.arms.append(sh)
        # głowa (pivot w szyi)
        self.neck = empty(f"{cid}_neck", (0, 0, 0.67), self.torso)
        box(f"{cid}_head", (0.46, 0.44, 0.44), (0, 0, 0.245), skin, 0.085, self.neck)
        self.eyes, self.mouths = {}, {}
        fd = faces_dir
        for m in ("normal", "radosc", "smutek", "szok", "strach", "zlosc", "mrug"):
            self.eyes[m] = plane(f"{cid}_e_{m}", (0.42, 0.42), (0, -0.2215, 0.245), img_mat(f"{fd}/eyes_{m}.png"), self.neck)
        for m in ("normal", "radosc", "smutek", "szok", "strach", "zlosc", "otwarte1", "otwarte2"):
            self.mouths[m] = plane(f"{cid}_m_{m}", (0.42, 0.42), (0, -0.2225, 0.245), img_mat(f"{fd}/mouth_{m}.png"), self.neck)
        self._hair(spec)
        self.blink_off = random.Random(cid).uniform(0, 3)

    def _hair(self, spec):
        hc = spec.get("hair")
        style = spec.get("hair_style", "krotkie")
        n, cid = self.neck, self.id
        if spec.get("hat"):
            box(f"{cid}_hat", (0.5, 0.48, 0.16), (0, 0, 0.52), spec["hat"], 0.04, n)
            box(f"{cid}_brim", (0.5, 0.2, 0.04), (0, -0.3, 0.46), spec["hat"], 0.02, n)
        if not hc:
            return
        if style == "lyse":
            return
        box(f"{cid}_hairtop", (0.5, 0.48, 0.1), (0, 0.005, 0.485), hc, 0.04, n)
        box(f"{cid}_hairback", (0.5, 0.08, 0.3), (0, 0.215, 0.36), hc, 0.03, n)
        box(f"{cid}_hairL", (0.06, 0.46, 0.2), (-0.245, 0.01, 0.4), hc, 0.02, n)
        box(f"{cid}_hairR", (0.06, 0.46, 0.2), (0.245, 0.01, 0.4), hc, 0.02, n)
        if style in ("krotkie", "grzywka", "kolce"):
            box(f"{cid}_fringe", (0.5, 0.08, 0.09), (0.04 if style == "grzywka" else 0, -0.215, 0.42), hc, 0.03, n)
        if style == "kolce":
            for i, x in enumerate((-0.15, 0.0, 0.15)):
                b = box(f"{cid}_spike{i}", (0.14, 0.14, 0.14), (x, 0, 0.55), hc, 0.02, n)
                b.rotation_euler = (0.3, 0.7, 0.4 * i)
        if style == "dlugie":
            box(f"{cid}_long", (0.52, 0.1, 0.55), (0, 0.22, 0.08), hc, 0.03, n)
            box(f"{cid}_longL", (0.08, 0.2, 0.45), (-0.25, 0.12, 0.12), hc, 0.02, n)
            box(f"{cid}_longR", (0.08, 0.2, 0.45), (0.25, 0.12, 0.12), hc, 0.02, n)
        if style == "kucyk":
            box(f"{cid}_tail", (0.14, 0.14, 0.32), (0, 0.3, 0.25), hc, 0.04, n)

    def pose(self, t, loc, yaw, mood="normal", talking=False, amp=0.0, walking=False, visible=True):
        for ob in [self.root] + list(self.root.children_recursive):
            ob.hide_render = not visible
        if not visible:
            return
        r = self.root
        r.location = (loc[0], loc[1], 0)
        r.rotation_euler = (0, 0, yaw)
        sw = math.sin(t * 9.0) * 0.55 if walking else 0.0
        breath = math.sin(t * 2.2) * 0.012
        self.legs[0].rotation_euler = (sw, 0, 0)
        self.legs[1].rotation_euler = (-sw, 0, 0)
        r.location.z = abs(math.sin(t * 9.0)) * 0.035 if walking else 0
        self.torso.scale = (1, 1, 1 + breath)
        la = ra = 0.0
        lz = rz = 0.0
        if walking:
            la, ra = -sw * 0.8, sw * 0.8
        if mood == "szok":
            la, ra, lz, rz = -0.2, -0.2, -0.45, 0.45
        elif mood == "strach":
            la, ra, lz, rz = -0.35, -0.35, -0.75, 0.75  # ręce w górę na boki ze strachu
        elif mood == "zlosc":
            lz, rz = 0.25, -0.25
        elif mood == "radosc" and not walking:
            ra = -0.3 + math.sin(t * 3) * 0.15
        if talking:
            ra += -0.25 - math.sin(t * 5.3) * 0.25
        self.arms[0].rotation_euler = (la, 0, lz)
        self.arms[1].rotation_euler = (ra, 0, rz)
        shake = math.sin(t * 47) * 0.02 if mood == "strach" else 0
        tilt = -0.18 if mood == "smutek" else 0.0
        nod = math.sin(t * 7.0) * 0.05 * amp if talking else 0
        self.neck.rotation_euler = (tilt + nod, 0, math.sin(t * 0.7) * 0.06 + shake)
        blink = ((t + self.blink_off) % 3.3) < 0.12
        em = "mrug" if blink else (mood if mood in self.eyes else "normal")
        for k, ob in self.eyes.items():
            ob.hide_render = k != em
        if talking and amp > 0.08:
            mm = "otwarte2" if amp > 0.55 else "otwarte1"
        else:
            mm = mood if mood in self.mouths else "normal"
        for k, ob in self.mouths.items():
            ob.hide_render = k != mm

    def head_world(self):
        bpy.context.view_layer.update()
        return self.neck.matrix_world @ Vector((0, 0, 0.245))


# ---------------------------------------------------------------- sceneria

OUTDOOR = {
    "laka": dict(ground="#5fb544", sky=("#5aa9f0", "#cfe9ff"), sun=4.0),
    "wioska": dict(ground="#67b84a", sky=("#5aa9f0", "#d6ecff"), sun=4.0, path="#c9a56b"),
    "ulica": dict(ground="#8c939b", sky=("#6fb2ec", "#e3f1fc"), sun=4.0, road=True),
    "plaza": dict(ground="#f0d89a", sky=("#4fb7f5", "#d3f2ff"), sun=4.5, water=True),
    "pustynia": dict(ground="#e9c97a", sky=("#ffb46b", "#ffe7b8"), sun=5.0),
    "zima": dict(ground="#f2f6fa", sky=("#a9c9e6", "#eef5fb"), sun=3.0),
    "zamek": dict(ground="#8e969e", sky=("#8fb0dc", "#e6edf7"), sun=3.5),
    "noc": dict(ground="#2c5a33", sky=("#050a1c", "#15224a"), sun=0.25, night=True),
    "jaskinia": dict(ground="#4d443c", sky=("#0a0806", "#1a1410"), sun=0.0, night=True),
}
INDOOR = {
    "pokoj": dict(floor="#b9834f", wall="#9ec3e6", accent="#7fa9d6"),
    "klasa": dict(floor="#a87b4f", wall="#efe7cc", accent="#d8cfae", board=True),
    "kuchnia": dict(floor="#e8e8e8", wall="#f5d9a0", accent="#e8c27e", checker=True),
    "korytarz": dict(floor="#8f8172", wall="#c9d3db", accent="#aab6c0"),
    "sypialnia_noc": dict(floor="#6d4a2c", wall="#2f3d63", accent="#25304f", night=True),
}

IN_SPOTS = [(1, 0.6), (4.5, 0.6), (7.2, 0.6), (0.6, 3.5), (7.6, 3.5), (2.5, 2.2), (6, 2.2)]
OUT_SPOTS = [(0.5, -1.5), (6.5, -1.8), (3.5, -3), (-1.5, 2), (9, 1.5), (1.5, -4), (8, -4)]


def prop(name, x, y, rot=0.0, night=False):
    X, Y = grid_xy(x, y)
    p = empty(f"prop_{name}_{x}_{y}", (X, Y, 0))
    p.rotation_euler = (0, 0, rot)
    B = lambda n, s, l, c, **k: box(f"{name}_{n}_{x}_{y}", s, l, c, parent=p, **k)
    if name == "lozko":
        B("frame", (1.1, 2.0, 0.35), (0, 0, 0.18), "#7a4a2d")
        B("mat", (1.0, 1.9, 0.16), (0, 0, 0.43), "#f4f4f4", bevel=0.06)
        B("blanket", (1.04, 1.2, 0.1), (0, -0.35, 0.52), "#d94a4a", bevel=0.05)
        B("pillow", (0.6, 0.35, 0.14), (0, 0.72, 0.56), "#ffffff", bevel=0.06)
        B("head", (1.1, 0.12, 0.8), (0, 1.0, 0.4), "#7a4a2d")
    elif name == "szafa":
        B("body", (1.0, 0.55, 2.0), (0, 0, 1.0), "#8b5a2b")
        B("line", (0.02, 0.56, 1.8), (0, 0, 1.0), "#5c3a1a", bevel=0)
        B("h1", (0.05, 0.6, 0.2), (-0.08, 0, 1.0), "#d4af37", bevel=0.01)
        B("h2", (0.05, 0.6, 0.2), (0.08, 0, 1.0), "#d4af37", bevel=0.01)
    elif name in ("stol", "biurko"):
        B("top", (1.3, 0.8, 0.08), (0, 0, 0.75), "#9b6a3c")
        for i, (dx, dy) in enumerate(((-0.55, -0.32), (0.55, -0.32), (-0.55, 0.32), (0.55, 0.32))):
            B(f"leg{i}", (0.08, 0.08, 0.72), (dx, dy, 0.36), "#7a4a2d", bevel=0.01)
        if name == "biurko":
            B("lamp", (0.12, 0.12, 0.35), (0.45, 0.2, 0.95), "#333333")
    elif name == "krzeslo":
        B("seat", (0.5, 0.5, 0.07), (0, 0, 0.45), "#a0522d")
        B("back", (0.5, 0.07, 0.5), (0, 0.22, 0.72), "#a0522d")
        for i, (dx, dy) in enumerate(((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2))):
            B(f"l{i}", (0.06, 0.06, 0.45), (dx, dy, 0.22), "#7a4a2d", bevel=0.01)
    elif name == "lawka":
        B("top", (1.2, 0.6, 0.07), (0, 0, 0.72), "#c69c6d")
        B("legs", (1.1, 0.5, 0.06), (0, 0, 0.36), "#555555")
        B("l1", (0.06, 0.5, 0.7), (-0.55, 0, 0.36), "#555555", bevel=0.01)
        B("l2", (0.06, 0.5, 0.7), (0.55, 0, 0.36), "#555555", bevel=0.01)
    elif name == "lodowka":
        B("body", (0.75, 0.7, 1.9), (0, 0, 0.95), "#f3f5f7", rough=0.2)
        B("line", (0.76, 0.71, 0.02), (0, 0, 1.25), "#c8ccd0", bevel=0)
        B("h", (0.05, 0.75, 0.35), (0.28, -0.02, 1.45), "#9aa0a6", bevel=0.01)
    elif name == "lampa":
        B("base", (0.3, 0.3, 0.05), (0, 0, 0.03), "#333333")
        B("pole", (0.05, 0.05, 1.4), (0, 0, 0.7), "#333333", bevel=0.01)
        B("shade", (0.4, 0.4, 0.3), (0, 0, 1.5), "#fff1c1", emit=3.0)
        light(f"lamp_{x}_{y}", "POINT", (X, Y, 1.4), 60, "#ffd9a0", 0.2)
    elif name == "telewizor":
        B("stand", (1.2, 0.45, 0.5), (0, 0, 0.25), "#3b2a1a")
        B("tv", (1.1, 0.08, 0.65), (0, 0, 0.9), "#111111", rough=0.15)
        B("screen", (1.0, 0.09, 0.55), (0, -0.005, 0.9), "#4fa3ff", emit=1.5, bevel=0)
    elif name == "skrzynia":
        B("box", (0.8, 0.55, 0.5), (0, 0, 0.25), "#b7791f")
        B("lid", (0.82, 0.57, 0.12), (0, 0, 0.56), "#8a5a14")
    elif name == "drzewo":
        B("trunk", (0.4, 0.4, 1.6), (0, 0, 0.8), "#7a4a21")
        B("leaves", (1.7, 1.7, 1.3), (0, 0, 2.1), "#3f9b3a", bevel=0.1)
        B("leaves2", (1.1, 1.1, 0.7), (0, 0, 3.0), "#4aae44", bevel=0.08)
    elif name == "choinka":
        B("trunk", (0.3, 0.3, 0.5), (0, 0, 0.25), "#7a4a21")
        for i, s in enumerate((1.6, 1.15, 0.7)):
            B(f"t{i}", (s, s, 0.6), (0, 0, 0.75 + i * 0.55), "#2e7d32", bevel=0.05)
        B("star", (0.25, 0.25, 0.25), (0, 0, 2.25), "#ffd400", emit=3)
    elif name == "dom":
        B("walls", (3.0, 2.6, 2.4), (0, 0, 1.2), "#e8d3a9")
        B("roof", (3.3, 2.9, 0.5), (0, 0, 2.65), "#c0392b")
        B("roof2", (2.4, 2.0, 0.45), (0, 0, 3.1), "#c0392b")
        B("door", (0.7, 0.06, 1.3), (0, -1.31, 0.65), "#7a4a21", bevel=0.01)
        B("win1", (0.6, 0.06, 0.6), (-0.95, -1.31, 1.5), "#bfe6ff", emit=0.4 if night else 0.0, bevel=0.01)
        B("win2", (0.6, 0.06, 0.6), (0.95, -1.31, 1.5), "#bfe6ff", emit=0.4 if night else 0.0, bevel=0.01)
    elif name == "latarnia":
        B("pole", (0.12, 0.12, 2.8), (0, 0, 1.4), "#2f2f2f", bevel=0.01)
        B("lamp", (0.35, 0.35, 0.35), (0, 0, 2.95), "#ffe9a8", emit=4.0 if night else 0.5)
        if night:
            light(f"street_{x}_{y}", "POINT", (X, Y, 2.6), 250, "#ffcf7a", 0.3)
    elif name == "samochod":
        B("body", (1.9, 1.0, 0.55), (0, 0, 0.45), "#2563eb", rough=0.25)
        B("cab", (1.1, 0.95, 0.45), (-0.1, 0, 0.95), "#2563eb", rough=0.25)
        B("glass", (1.12, 0.97, 0.3), (-0.1, 0, 0.98), "#a7d8ff", rough=0.05)
        for i, (dx, dy) in enumerate(((-0.6, -0.5), (0.6, -0.5), (-0.6, 0.5), (0.6, 0.5))):
            B(f"w{i}", (0.42, 0.18, 0.42), (dx, dy, 0.21), "#111111", bevel=0.08)
    elif name == "kamien":
        B("r", (0.9, 0.7, 0.5), (0, 0, 0.25), "#8d8d8d", bevel=0.08)
    elif name == "ognisko":
        B("logs", (0.8, 0.8, 0.2), (0, 0, 0.1), "#6b3e1e")
        B("fire", (0.4, 0.4, 0.5), (0, 0, 0.45), "#ff7a00", emit=6)
        light(f"fire_{x}_{y}", "POINT", (X, Y, 0.8), 150, "#ff9a3c", 0.3)
    elif name == "krysztal":
        B("c", (0.35, 0.35, 0.7), (0, 0, 0.35), "#38bdf8", emit=2.0)
    elif name == "balwan":
        B("b1", (0.8, 0.8, 0.7), (0, 0, 0.35), "#ffffff", bevel=0.12)
        B("b2", (0.55, 0.55, 0.5), (0, 0, 0.95), "#ffffff", bevel=0.1)
        B("nose", (0.08, 0.25, 0.08), (0, -0.35, 1.0), "#f97316")
    elif name == "kaktus":
        B("c", (0.4, 0.4, 1.6), (0, 0, 0.8), "#2f9e44")
        B("arm", (0.5, 0.3, 0.3), (0.35, 0, 0.9), "#2f9e44")
    elif name == "wieza":
        B("t", (2, 2, 4.5), (0, 0, 2.25), "#9ca3af")
        B("top", (2.3, 2.3, 0.4), (0, 0, 4.7), "#6b7280")
    elif name == "zegar":
        B("c", (0.6, 0.08, 0.6), (0, 0, 2.0), "#ffffff", bevel=0.05)
        B("h1", (0.04, 0.09, 0.22), (0, -0.01, 2.08), "#111111", bevel=0)
        B("h2", (0.18, 0.09, 0.04), (0.08, -0.01, 2.0), "#111111", bevel=0)
    return p


def light(name, kind, loc, energy, color="#ffffff", size=0.5, rot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = hexcol(color)[:3]
    if kind == "SUN":
        ld.angle = math.radians(size)
    elif kind == "AREA":
        ld.size = size
    else:
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    return ob


def world(top, bottom, strength=1.0):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol(bottom)
    ramp.color_ramp.elements[1].color = hexcol(top)
    ramp.color_ramp.elements[1].position = 0.45
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength


def build_set(setting, props, story_seed=0):
    rnd = random.Random(story_seed)
    if setting in INDOOR:
        st = INDOOR[setting]
        night = st.get("night")
        world("#20242c", "#15171c", 0.3)
        # podłoga z desek / kafelków
        for i in range(10):
            for j in range(10):
                if st.get("checker"):
                    col = "#f2f2f2" if (i + j) % 2 else "#2f3640"
                    box(f"floor_{i}_{j}", (0.6, 0.6, 0.1), ((i - 4.5) * 0.6, (j - 4.5) * 0.6, -0.05), col, 0.004, rough=0.3)
                elif j % 1 == 0 and i % 2 == 0:
                    col = st["floor"] if (i // 2 + j) % 2 else "#a8743f" if st["floor"] == "#b9834f" else st["floor"]
                    box(f"floor_{i}_{j}", (1.2, 0.6, 0.1), ((i - 4) * 0.6, (j - 4.5) * 0.6, -0.05), col, 0.006, rough=0.5)
        wz = 4.2
        box("wall_back", (6.4, 0.25, wz), (0, 3.05, wz / 2), st["wall"], 0.0, rough=0.9)
        box("wall_left", (0.25, 6.4, wz), (-3.05, 0, wz / 2), st["wall"], 0.0, rough=0.9)
        box("wall_right", (0.25, 6.4, wz), (3.05, 0, wz / 2), st["wall"], 0.0, rough=0.9)
        box("skirt_b", (6.4, 0.28, 0.15), (0, 3.05, 0.075), "#ffffff", 0.0)
        box("skirt_l", (0.28, 6.4, 0.15), (-3.05, 0, 0.075), "#ffffff", 0.0)
        box("skirt_r", (0.28, 6.4, 0.15), (3.05, 0, 0.075), "#ffffff", 0.0)
        # okno w tylnej ścianie
        box("window_frame", (1.5, 0.3, 1.3), (1.4, 3.0, 1.7), "#ffffff", 0.02)
        box("window_glass", (1.3, 0.31, 1.1), (1.4, 3.0, 1.7), "#9fd6ff" if not night else "#1b2a55", 0.0,
            emit=1.2 if not night else 0.3)
        if st.get("board"):
            box("board", (2.4, 0.08, 1.1), (-1.2, 2.9, 1.6), "#1f4d3a", 0.02, rough=0.8)
            box("board_frame", (2.55, 0.07, 1.25), (-1.2, 2.92, 1.6), "#8b5a2b", 0.02)
        light("ceiling", "AREA", (0, 0, 3.2), 120 if not night else 15, "#fff4e0", 4.0)
        light("window_light", "AREA", (1.4, 2.6, 1.8), 40 if not night else 5, "#cfe8ff", 1.2,
              rot=(math.radians(-90), 0, 0))
        light("fill", "AREA", (0, -5, 2.5), 160 if not night else 25, "#ffffff", 5.0, rot=(math.radians(70), 0, 0))
        spots = IN_SPOTS
    else:
        st = OUTDOOR.get(setting, OUTDOOR["laka"])
        night = st.get("night")
        world(st["sky"][0], st["sky"][1], 1.0 if not night else 0.4)
        box("ground", (60, 60, 0.2), (0, 0, -0.1), st["ground"], 0.0, rough=0.9)
        # kępki trawy / bloczki na ziemi dla faktury
        for i in range(60):
            x, y = rnd.uniform(-9, 9), rnd.uniform(-3, 14)
            if abs(x) < 2.5 and -3 < y < 3:
                continue
            box(f"tuft{i}", (0.3, 0.3, 0.08), (x, y, 0.02), st["ground"], 0.01, rough=0.9).data.materials[0] = \
                mat("#4ea33a" if st["ground"].startswith("#5") or st["ground"].startswith("#6") else st["ground"], 0.9)
        if st.get("road"):
            box("road", (60, 3.2, 0.04), (0, 3.6, 0.0), "#3b3e43", 0.0, rough=0.8)
            for i in range(-10, 11):
                box(f"lane{i}", (1.0, 0.15, 0.045), (i * 2.4, 3.6, 0.0), "#f2f2f2", 0.0)
            box("sidewalk", (60, 1.2, 0.12), (0, 1.5, 0.0), "#b8bcc2", 0.01)
        if st.get("path"):
            box("path", (1.6, 30, 0.03), (0, 10, 0.0), st["path"], 0.0, rough=0.9)
        if st.get("water"):
            box("sea", (60, 30, 0.05), (0, 22, 0.0), "#2f9de8", 0.0, rough=0.05)
        if night:
            box("moon", (1.6, 1.6, 1.6), (-8, 40, 18), "#fff8d6", 0.2, emit=4)
            light("moon", "SUN", (0, 0, 10), 0.6, "#9db4ff", 2, rot=(math.radians(55), 0, math.radians(30)))
            rs = random.Random(3)
            for i in range(80):
                box(f"star{i}", (0.15, 0.15, 0.15), (rs.uniform(-40, 40), rs.uniform(35, 60), rs.uniform(6, 30)), "#ffffff", 0.0, emit=8)
            light("fill", "AREA", (0, -6, 3), 60, "#8fa8ff", 6.0, rot=(math.radians(70), 0, 0))
        else:
            light("sun", "SUN", (0, 0, 10), st["sun"], "#fff3dd", 3, rot=(math.radians(50), math.radians(10), math.radians(35)))
            light("fill", "AREA", (0, -6, 3), 120, "#ffffff", 6.0, rot=(math.radians(70), 0, 0))
        # tło: kilka drzew/domków w oddali
        for i in range(8):
            prop("drzewo", rnd.uniform(-8, 16), rnd.uniform(-12, -7), night=night)
        spots = OUT_SPOTS
    for i, name in enumerate(props[:len(spots)]):
        x, y = spots[i]
        prop(name, x, y, night=bool(st.get("night")))


# ---------------------------------------------------------------- kamera

def look_at(cam, eye, target, roll=0.0):
    cam.location = eye
    d = Vector(target) - Vector(eye)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", roll)


def setup_render(preview=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 6 if preview else int(os.environ.get("KOSTKA_SAMPLES", "8"))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 1
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 50 if preview else 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.3


# ---------------------------------------------------------------- główna pętla

def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def render_plan(plan_path, chunk=(0, 1), preview=False, only_frames=None):
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    story = plan["story"]
    fps = plan["fps"]
    total = plan["total_frames"]
    base = Path(plan_path).resolve().parent
    frames_dir = base / plan["frames_dir"]; frames_dir.mkdir(parents=True, exist_ok=True)
    faces_dir = str(base / plan["faces"])
    ci, cn = chunk
    per = math.ceil(total / cn)
    my = range(ci * per, min(total, (ci + 1) * per)) if only_frames is None else only_frames
    chars_spec = {c["id"]: c for c in story.get("characters", [])}
    lines = plan["lines"]
    scenes_needed = sorted({ln["scene"] for ln in lines if any(ln["start"] <= f < ln["start"] + ln["frames"] for f in my)})
    for si in scenes_needed:
        sc_def = story["scenes"][si]
        slines = [ln for ln in lines if ln["scene"] == si]
        s0 = slines[0]["start"]
        s_frames = sum(ln["frames"] for ln in slines)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _mats.clear()
        setup_render(preview)
        bpy.context.scene.cycles.seed = si
        build_set(sc_def.get("setting", "laka"), sc_def.get("props", []), si)
        cast = []
        for pc in sc_def.get("cast", []):
            spec = dict(chars_spec.get(pc["id"], {}))
            cast.append((pc, Character(pc["id"], spec, faces_dir)))
        camd = bpy.data.cameras.new("cam")
        camd.sensor_fit = "VERTICAL"
        camd.sensor_height = 24
        camo = bpy.data.objects.new("cam", camd)
        bpy.context.scene.collection.objects.link(camo)
        bpy.context.scene.camera = camo
        # efekty: iskry / śnieg
        fx = sc_def.get("effect")
        sparks = []
        if fx == "iskry":
            for k in range(18):
                sparks.append(box(f"spark{k}", (0.045, 0.045, 0.045), (0, 0, 0), "#fff3a0", 0.0, emit=12))
        flakes = []
        if fx == "snieg" or sc_def.get("setting") == "zima":
            rs = random.Random(9)
            for k in range(150):
                flakes.append((box(f"flake{k}", (0.05, 0.05, 0.05), (0, 0, 0), "#ffffff", 0.0, emit=0.5),
                               rs.uniform(-4, 4), rs.uniform(-4, 6), rs.uniform(0, 4), rs.uniform(0.4, 0.9)))

        for ln in slines:
            rnd = random.Random(si * 100 + ln["index"])
            side = rnd.choice((-1, 1))
            for f in range(ln["start"], ln["start"] + ln["frames"]):
                if f not in my:
                    continue
                out = frames_dir / f"{f:05d}.png"
                if out.exists():
                    continue
                t = f / fps
                ts = (f - s0) / fps
                us = smooth(ts / max(0.01, s_frames / fps * 0.55))
                u = (f - ln["start"]) / max(1, ln["frames"] - 1)
                # pozycje postaci
                positions = {}
                for pc, ch in cast:
                    x0, y0 = pc.get("from", pc.get("at", [4, 4]))
                    x1, y1 = pc.get("to", [x0, y0])
                    x, y = x0 + (x1 - x0) * us, y0 + (y1 - y0) * us
                    positions[pc["id"]] = (grid_xy(x, y), (x0, y0) != (x1, y1) and us < 0.999)
                ids = list(positions)
                cx = sum(p[0][0] for p in positions.values()) / max(1, len(ids))
                cy = sum(p[0][1] for p in positions.values()) / max(1, len(ids))
                for pc, ch in cast:
                    (X, Y), walking = positions[pc["id"]]
                    if walking:
                        x0, y0 = pc.get("from"); x1, y1 = pc.get("to")
                        dx, dy = grid_xy(x1, y1)[0] - grid_xy(x0, y0)[0], grid_xy(x1, y1)[1] - grid_xy(x0, y0)[1]
                        yaw = math.atan2(-dx, dy) + math.pi
                    elif "face" in pc:
                        yaw = math.radians(pc["face"])
                    elif len(ids) > 1:
                        # lekko w stronę pozostałych, ale przodem do kamery
                        yaw = max(-0.6, min(0.6, (cx - X) * 0.5))
                    else:
                        yaw = 0.0
                    talking = ln["talker"] == pc["id"]
                    k = f - ln["start"]
                    amp = ln["mouth"][k] if talking and k < len(ln["mouth"]) else 0.0
                    mood = ln["moods"].get(pc["id"], "normal")
                    ch.pose(t, (X, Y), yaw, mood, talking, amp, walking)
                # kamera
                shot = ln["shot"]
                target_ch = next((ch for pc, ch in cast if pc["id"] == ln.get("on")), cast[0][1] if cast else None)
                shake = Vector((math.sin(t * 1.3) * 0.02, math.sin(t * 1.7) * 0.015, math.sin(t * 1.1) * 0.015))
                if fx == "wstrzas":
                    shake += Vector((math.sin(t * 40) * 0.04, 0, math.cos(t * 37) * 0.03))
                if shot in ("close", "medium") and target_ch:
                    hw = target_ch.head_world()
                    yaw = target_ch.root.rotation_euler.z
                    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
                    ang = side * 0.35
                    dirv = Quaternion((0, 0, 1), ang) @ fwd
                    if shot == "close":
                        dist = 2.25 - 0.3 * smooth(u)
                        eye = hw + dirv * dist + Vector((0, 0, 0.08))
                        tgt = hw + Vector((0, 0, -0.22))
                        camd.lens = 45
                        camd.dof.use_dof = True
                        camd.dof.focus_distance = dist
                        camd.dof.aperture_fstop = 2.2
                    else:
                        dist = 2.9 - 0.3 * smooth(u)
                        eye = hw + dirv * dist + Vector((0, 0, 0.1))
                        tgt = hw + Vector((0, 0, -0.45))
                        camd.lens = 40
                        camd.dof.use_dof = True
                        camd.dof.focus_distance = dist
                        camd.dof.aperture_fstop = 3.5
                    look_at(camo, eye + shake, tgt + shake * 0.5, roll=side * 0.03)
                    # ukryj postacie, które stoją między kamerą a bohaterem ujęcia
                    seg = tgt - eye
                    for pc, ch in cast:
                        if ch is target_ch:
                            continue
                        h = ch.head_world()
                        k_ = max(0.0, min(1.0, (h - eye).dot(seg) / seg.length_squared))
                        if (eye + seg * k_ - h).length < 0.75 and k_ < 0.98:
                            for ob in [ch.root] + list(ch.root.children_recursive):
                                ob.hide_render = True
                else:
                    ang = side * 0.3 + (u - 0.5) * 0.12 * side
                    indoor = sc_def.get("setting") in INDOOR
                    dist = (5.4 if indoor else 7.2) - 0.5 * smooth(u)
                    tgt = Vector((cx, cy, 1.0))
                    eye = tgt + Vector((math.sin(ang) * dist, -math.cos(ang) * dist, 1.3 if indoor else 1.8))
                    camd.lens = 30
                    camd.dof.use_dof = False
                    look_at(camo, eye + shake, tgt + shake)
                # efekty
                for sp in sparks:
                    sp.hide_render = shot == "close"
                for kq, sp in enumerate(sparks):
                    a = kq * 0.35 + t * 2.0
                    hw = target_ch.head_world() if target_ch else Vector((0, 0, 1.6))
                    sp.location = hw + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5 + 0.15, 0.3 + 0.2 * math.sin(t * 3 + kq)))
                for ob, fx0, fy0, fz0, sp in flakes:
                    ob.location = (fx0 + math.sin(t + fz0) * 0.2, fy0, 4.0 - ((fz0 + t * sp) % 4.0))
                bpy.context.scene.frame_set(f)
                if os.environ.get("KOSTKA_DEBUG"):
                    print("CAM", tuple(round(v, 2) for v in camo.location), tuple(round(v, 2) for v in camo.rotation_euler),
                          "TGT", tuple(round(v, 2) for v in (target_ch.head_world() if target_ch else (0, 0, 0))))
                bpy.context.scene.render.filepath = str(out)
                t0 = time.time()
                bpy.ops.render.render(write_still=True)
                print(f"klatka {f}/{total} ({time.time() - t0:.1f}s)", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--chunk", default="0/1")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--frames", default=None, help="np. 10,50,90 (tylko te klatki)")
    a = ap.parse_args(argv)
    ci, cn = (int(v) for v in a.chunk.split("/"))
    only = [int(v) for v in a.frames.split(",")] if a.frames else None
    render_plan(a.plan, (ci, cn), a.preview, only)
