import sys, math; sys.path.insert(0, "."); from scena import *
w = Swiat(); sc = w.sc; sc.render.resolution_percentage = 40; sc.cycles.samples = 24
from time import time
def k(n, loc, look, f, reka=None, ekran=None):
    w.lens(f); w.cam.location = loc; w.cam.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    w.reka.root.location = reka or (0, 0, 5)
    if ekran: w.reka.ekran(ekran)
    sc.render.filepath = f"/tmp/s/{n}.png"; t = time(); bpy.ops.render.render(write_still=True); print(n, time()-t)
k("p1", (0, -.02, 1.55), (0, -2, 1.45), 8.6)
k("p2", (0, 1.5, 1.45), (0, 0, 1.35), 16, (.03, -.09, -.2), "sms1")
k("p3", (0, .9, 1.45), (0, 5, 1.3), 16)
k("p4", (0, 1.2, 1.45), (0, 0, 1.2), 16, (.005, -.01, -.115), "sms1")
w.m_lampa.data.energy = 0; w.m_klosz.data.materials[0] = w.m_klosz_off; w.blysk.data.energy = 900; w.drugi.root.location = (0, 3.2, 0); w.ognie[1].scale = (.9,)*3
k("p5", (0, .7, 1.45), (0, 5, 1.35), 16)
