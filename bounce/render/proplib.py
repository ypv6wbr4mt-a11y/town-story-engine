"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import os
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def bike_old(k):
    """The same bike, forgotten in the garage for a year: rusty brown frame, flat dusty tyres, a cobweb-grey seat."""
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.1, (0, y, 0.84), "#3b3a36", rot=(0, 90, 0))                    # flat: sits lower
        k.cyl(0.08, 0.2, (0, y, 0.84), "#6b6256", rot=(0, 90, 0))
        for a in range(0, 180, 45):
            k.box((0.03, 1.5, 0.03), (0, y, 0.84), "#8a8072", rot=(a, 0, 0), bevel=0.0)
    col = "#8a5a3c"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.67), col, rot=(-8, 0, 0), rough=0.9, bevel=0.05)
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.17), col, rot=(38, 0, 0), rough=0.9, bevel=0.05)
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.47), col, rot=(-15, 0, 0), rough=0.9, bevel=0.05)
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.37), col, rot=(18, 0, 0), rough=0.9, bevel=0.05)
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.19), "#6b7280", rough=0.9, bevel=0.06)
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.12), "#4b5563", rough=0.9, bevel=0.04)
    k.cyl(0.18, 0.2, (0, -0.1, 0.84), "#6b6256", rot=(0, 90, 0))
    for x, y, z in ((0.1, 0.4, 1.74), (-0.1, -0.3, 1.3), (0.08, 1.3, 1.6)):           # rust patches
        k.box((0.18, 0.35, 0.18), (x, y, z), "#b45309", rough=1.0, bevel=0.03)


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


# ------------------------------------------------------------------ shrinking coins (2026-12-06)

GOLD, GOLD2, GOLDD = "#facc15", "#fbbf24", "#b7791f"


def _coin(k, x, y, z, r=0.32, tilt=(0, 0, 0)):
    k.cyl(r, 0.1, (x, y, z), GOLD, rot=tilt, sides=20, rough=0.25, bevel=0.03)
    k.cyl(r * 0.62, 0.11, (x, y, z), GOLD2, rot=tilt, sides=16, rough=0.3, bevel=0.0)


def coin(k):
    """One big cartoon gold coin, held up on edge (faces +y)."""
    k.cyl(0.42, 0.12, (0, 0, 0.42), GOLD, rot=(90, 0, 0), sides=24, rough=0.22, bevel=0.04)
    k.cyl(0.27, 0.13, (0, 0, 0.42), GOLD2, rot=(90, 0, 0), sides=20, rough=0.3, bevel=0.0)
    k.box((0.08, 0.14, 0.32), (0, 0, 0.42), GOLDD, rough=0.4, bevel=0.0)


def coin_pile(k):
    """A heap of gold coins (about 2.6 wide, 1.3 tall)."""
    r = random.Random(7)
    for i in range(46):
        a, d = r.uniform(0, 2 * math.pi), r.uniform(0, 1.0) ** 0.7
        x, y = math.cos(a) * d * 1.2, math.sin(a) * d * 1.2
        z = 0.08 + (1 - d) * 1.1 * r.uniform(0.7, 1.0)
        _coin(k, x, y, z, tilt=(r.uniform(-25, 25), r.uniform(-25, 25), 0))


def coin_burst(k):
    """A spray of loose coins (falls from the sky as one cluster with a path)."""
    r = random.Random(11)
    for i in range(30):
        _coin(k, r.uniform(-1.8, 1.8), r.uniform(-1.2, 1.2), r.uniform(0.2, 3.2), r=0.34,
              tilt=(r.uniform(-80, 80), r.uniform(-80, 80), 0))


def coin_cart(k):
    """The Banker's push cart: wooden tray on two big wheels, piled with gold coins, a purple-and-gold canopy and a
    push handle at the back (-y). About 4.4 wide, 3.4 deep, 6.2 tall."""
    wood, wood2, purple = "#9a5b2a", "#7c4520", "#7e22ce"
    k.box((4.0, 2.6, 1.0), (0, 0, 2.0), wood, rough=0.75, bevel=0.1)
    k.box((4.2, 2.8, 0.25), (0, 0, 2.55), wood2, rough=0.75, bevel=0.06)
    k.box((3.4, 0.08, 0.5), (0, 1.33, 2.0), GOLD, rough=0.3, bevel=0.02)              # gold stripe on the front
    for x in (-2.15, 2.15):
        k.cyl(1.05, 0.3, (x, 0, 1.05), "#3f2a1a", rot=(0, 90, 0), sides=20, rough=0.8, bevel=0.06)
        k.cyl(0.35, 0.34, (x, 0, 1.05), GOLD, rot=(0, 90, 0), sides=12, rough=0.3, bevel=0.03)
    k.box((0.25, 0.25, 0.7), (0, 1.1, 0.35), wood2, rough=0.8)                          # front leg
    r = random.Random(5)
    for i in range(40):                                                                 # heap of coins
        x, y = r.uniform(-1.7, 1.7), r.uniform(-1.0, 1.0)
        _coin(k, x, y, 2.7 + (1.0 - abs(x) / 1.7) * 0.8 * r.uniform(0.5, 1.0), r=0.3,
              tilt=(r.uniform(-30, 30), r.uniform(-30, 30), 0))
    for (x, y) in ((-1.9, -1.2), (1.9, -1.2), (-1.9, 1.2), (1.9, 1.2)):                 # canopy poles
        k.box((0.16, 0.16, 3.0), (x, y, 4.1), GOLD2, rough=0.4, bevel=0.03)
    k.box((4.4, 3.0, 0.3), (0, 0, 5.65), purple, rough=0.6, bevel=0.1)
    for i in range(9):                                                                  # scalloped trim
        k.box((0.42, 0.1, 0.4), (-1.9 + i * 0.475, 1.52, 5.35), GOLD if i % 2 else purple, rough=0.5, bevel=0.03)
    k.box((1.6, 0.5, 0.6), (0, 0, 6.0), GOLD, rough=0.3, bevel=0.1)                     # $ crest
    k.box((3.0, 0.2, 0.2), (0, -2.0, 3.1), wood2, rough=0.7, bevel=0.05)                # push handle
    for x in (-1.4, 1.4):
        k.box((0.2, 0.9, 0.2), (x, -1.6, 2.85), wood2, rot=(25, 0, 0), rough=0.7, bevel=0.05)


def ledger(k):
    """The Banker's giant ledger, closed: thick maroon book with gold corners and a $ (held up, faces +y)."""
    k.box((1.9, 0.45, 2.4), (0, 0, 1.2), "#7f1d1d", rough=0.7, bevel=0.08)
    k.box((1.8, 0.4, 2.3), (0.06, 0, 1.2), "#fef3c7", rough=0.9, bevel=0.02)            # pages
    k.box((1.92, 0.47, 2.42), (-0.9, 0, 1.2), "#7f1d1d", rough=0.7, bevel=0.06)
    for (x, z) in ((-0.8, 0.15), (0.8, 0.15), (-0.8, 2.25), (0.8, 2.25)):
        k.box((0.3, 0.5, 0.3), (x, 0, z), GOLD, rough=0.3, bevel=0.04)
    k.box((0.9, 0.06, 0.9), (0, 0.24, 1.35), GOLD, rough=0.3, bevel=0.03)
    k.box((0.12, 0.08, 0.7), (0, 0.27, 1.35), "#7f1d1d", rough=0.5, bevel=0.0)


def ledger_open(k):
    """The giant ledger lying open on a desk: two big cream pages of red and black number rows (5.0 x 3.4)."""
    k.box((5.0, 3.4, 0.25), (0, 0, 0.12), "#7f1d1d", rough=0.7, bevel=0.06)
    for sx in (-1, 1):
        k.box((2.3, 3.1, 0.3), (sx * 1.22, 0, 0.3), "#fef3c7", rot=(0, sx * -4, 0), rough=0.9, bevel=0.04)
        for i in range(9):
            w = 1.4 if i % 3 else 1.9
            k.box((w, 0.08, 0.02), (sx * 1.22 - 0.1, 1.2 - i * 0.3, 0.47 + (1.1 - abs(sx * 1.22 - 0.1)) * 0.0),
                  "#dc2626" if (i + (sx > 0)) % 3 == 0 else "#1f2937", rough=0.8, bevel=0.0)
    k.box((0.1, 3.2, 0.3), (0, 0, 0.35), "#5b1414", rough=0.6, bevel=0.0)
    k.box((0.12, 1.2, 0.12), (1.6, -0.3, 0.55), "#1f2937", rot=(0, 0, 35), rough=0.5, bevel=0.03)   # quill pen
    k.box((0.3, 0.9, 0.06), (1.95, 0.15, 0.62), "#f8fafc", rot=(0, 0, 35), rough=0.7, bevel=0.02)


def stink_bomb(k):
    """A cartoon stink bomb: green glass ball with a cork and a skull-and-fumes label."""
    k.sphere(0.45, (0, 0, 0.5), "#65a30d", rough=0.25)
    k.cyl(0.16, 0.3, (0, 0, 1.0), "#a16207", rough=0.8, bevel=0.03)
    k.box((0.42, 0.08, 0.3), (0, 0.42, 0.5), "#f8fafc", rough=0.7, bevel=0.02)
    k.box((0.1, 0.09, 0.1), (0, 0.44, 0.55), "#111827", rough=0.7, bevel=0.0)


def stink_cloud(k):
    """A big puffy green stink cloud (about 7 wide, 5 tall)."""
    r = random.Random(9)
    for i in range(14):
        k.sphere(r.uniform(1.0, 1.8), (r.uniform(-2.6, 2.6), r.uniform(-1.4, 1.4), r.uniform(1.2, 4.0)),
                 r.choice(("#84cc16", "#a3e635", "#65a30d")), rough=0.95)


def trash_can(k):
    """A green metal street trash can with a lid (kicked over in the hook)."""
    k.cyl(0.95, 2.6, (0, 0, 1.3), "#15803d", sides=18, rough=0.5, bevel=0.05)
    for z in (0.5, 1.3, 2.1):
        k.cyl(0.98, 0.12, (0, 0, z), "#166534", sides=18, rough=0.5, bevel=0.0)
    k.cyl(1.02, 0.18, (0, 0, 2.7), "#14532d", sides=18, rough=0.5, bevel=0.04)
    k.box((0.6, 0.2, 0.2), (0, 0, 2.85), "#14532d", rough=0.5, bevel=0.05)


def statue(k, stache=False):
    """The town founder's statue on a pedestal: a stone man in a long coat, one hand on his chest (8.6 tall)."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    k.box((2.6, 0.08, 0.7), (0, 2.02, 1.4), "#a16207", rough=0.4, bevel=0.02)          # brass plaque
    for x in (-0.55, 0.55):
        k.box((0.95, 1.0, 2.2), (x, 0, 3.8), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.3, 2.4), (0, 0, 6.1), STONE2, rough=0.9, bevel=0.1)                  # coat
    k.box((2.6, 1.4, 0.9), (0, 0, 4.9), STONE2, rough=0.9, bevel=0.1)                  # coat tails
    k.box((0.9, 1.0, 2.1), (-1.65, 0, 6.0), STONE2, rough=0.9, bevel=0.1)
    k.box((0.9, 0.9, 1.6), (1.25, 0.6, 6.5), STONE2, rot=(-60, 0, 20), rough=0.9, bevel=0.1)
    k.box((1.6, 1.4, 1.5), (0, 0, 8.05), STONE, rough=0.9, bevel=0.15)                 # head
    k.box((0.22, 0.05, 0.22), (-0.35, 0.72, 8.25), "#6b7280", rough=0.9, bevel=0.0)
    k.box((0.22, 0.05, 0.22), (0.35, 0.72, 8.25), "#6b7280", rough=0.9, bevel=0.0)
    k.box((1.8, 1.6, 0.25), (0, 0, 8.9), STONE2, rough=0.9, bevel=0.05)                # hat brim
    k.box((1.2, 1.1, 0.9), (0, 0, 9.4), STONE2, rough=0.9, bevel=0.08)
    if stache:                                                                          # fresh black paint
        k.box((1.3, 0.12, 0.28), (0, 0.74, 7.88), "#111827", rough=0.25, bevel=0.06)
        for sx in (-1, 1):
            k.box((0.45, 0.12, 0.24), (sx * 0.78, 0.74, 8.0), "#111827", rot=(0, sx * -35, 0), rough=0.25, bevel=0.06)


def statue_mustache(k):
    statue(k, stache=True)


def paintbrush(k):
    """A big paintbrush dipped in black paint."""
    k.cyl(0.12, 1.6, (0, 0, 0.8), "#b45309", sides=10, bevel=0.03)
    k.box((0.42, 0.22, 0.25), (0, 0, 1.7), "#9ca3af", rough=0.3, bevel=0.03)
    k.box((0.4, 0.2, 0.55), (0, 0, 2.05), "#111827", rough=0.4, bevel=0.06)


def donut(k):
    """A jelly donut: sugared bun with red jelly peeking out."""
    k.sphere(0.48, (0, 0, 0.45), "#d97706", scale=(1, 1, 0.75), rough=0.8)
    k.sphere(0.5, (0, 0, 0.47), "#fef3c7", scale=(0.92, 0.92, 0.6), rough=0.95)
    k.sphere(0.16, (0, 0.42, 0.45), "#dc2626", rough=0.2)


def donut_box(k):
    """An open pink box of jelly donuts, held flat like a tray."""
    k.box((2.2, 1.6, 0.35), (0, 0, 0.17), "#f9a8d4", rough=0.7, bevel=0.05)
    k.box((2.2, 0.06, 1.4), (0, -0.82, 1.0), "#f9a8d4", rot=(-20, 0, 0), rough=0.7, bevel=0.03)
    for (x, y) in ((-0.65, -0.35), (0.0, -0.35), (0.65, -0.35), (-0.65, 0.4), (0.0, 0.4), (0.65, 0.4)):
        k.sphere(0.32, (x, y, 0.42), "#d97706", scale=(1, 1, 0.7), rough=0.8)
        k.sphere(0.1, (x, y + 0.28, 0.45), "#dc2626", rough=0.2)


def broom(k):
    """A straw broom (held at the middle of the stick, bristles down)."""
    k.cyl(0.12, 4.6, (0, 0, 3.1), "#b45309", sides=10, bevel=0.03)
    k.box((1.3, 0.45, 0.3), (0, 0, 0.95), "#a16207", rough=0.8, bevel=0.06)
    k.box((1.5, 0.4, 0.95), (0, 0, 0.45), "#eab308", rough=0.95, bevel=0.08)


def hammer(k):
    k.cyl(0.11, 1.5, (0, 0, 0.75), "#92400e", sides=10, bevel=0.03)
    k.box((0.9, 0.35, 0.35), (0.1, 0, 1.55), "#6b7280", rough=0.3, bevel=0.06)


def mitten(k):
    """A knitted red mitten with a white cuff (lost and found)."""
    k.box((0.75, 0.45, 1.0), (0, 0, 0.6), "#dc2626", rough=0.95, bevel=0.2)
    k.box((0.3, 0.4, 0.5), (0.45, 0, 0.65), "#dc2626", rot=(0, 25, 0), rough=0.95, bevel=0.12)
    k.box((0.85, 0.5, 0.3), (0, 0, 0.12), "#f8fafc", rough=0.95, bevel=0.08)


def lunch(k):
    """A bright lunch box with a handle on top."""
    k.box((1.4, 0.7, 1.0), (0, 0, 0.5), "#2563eb", rough=0.5, bevel=0.1)
    k.box((1.42, 0.72, 0.2), (0, 0, 0.75), "#facc15", rough=0.5, bevel=0.04)
    k.box((0.6, 0.15, 0.15), (0, 0, 1.15), "#1e3a8a", rough=0.5, bevel=0.05)
    for x in (-0.3, 0.3):
        k.box((0.12, 0.12, 0.2), (x, 0, 1.03), "#1e3a8a", rough=0.5, bevel=0.03)


def fence(k):
    """A white picket fence section with one broken, crooked picket (about 8 wide, 3.4 tall)."""
    for i in range(9):
        x = -3.6 + i * 0.9
        if i == 4:
            k.box((0.55, 0.2, 2.2), (x + 0.3, 0.3, 0.9), "#f8fafc", rot=(0, 30, 0), rough=0.7, bevel=0.05)
            continue
        k.box((0.55, 0.2, 3.0), (x, 0, 1.5), "#f8fafc", rough=0.7, bevel=0.05)
        k.box((0.4, 0.2, 0.4), (x, 0, 3.1), "#f8fafc", rot=(0, 45, 0), rough=0.7, bevel=0.05)
    for z in (0.9, 2.3):
        k.box((8.2, 0.18, 0.3), (0, -0.18, z), "#e5e7eb", rough=0.7, bevel=0.04)


def vault_door(k):
    """A giant round steel vault door leaf, hinged at its x = 0 edge (spans x 0..7.2, faces +y). Swing it with a path
    yaw (0 = shut; -100 = open toward +y)."""
    k.cyl(3.5, 1.0, (3.6, 0, 3.7), "#9ca3af", rot=(90, 0, 0), sides=40, rough=0.25, bevel=0.12)
    k.cyl(2.7, 1.1, (3.6, 0, 3.7), "#6b7280", rot=(90, 0, 0), sides=36, rough=0.3, bevel=0.06)
    k.torus(2.1, 0.18, (3.6, 0.6, 3.7), "#d1d5db", rot=(90, 0, 0), rough=0.2)
    k.cyl(0.45, 0.5, (3.6, 0.75, 3.7), "#e5e7eb", rot=(90, 0, 0), sides=20, rough=0.2, bevel=0.05)
    for a in range(0, 360, 60):                                                       # wheel spokes
        k.box((0.18, 0.18, 1.6), (3.6 + math.cos(math.radians(a)) * 0.8, 0.85, 3.7 + math.sin(math.radians(a)) * 0.8),
              "#e5e7eb", rot=(0, -a + 90, 0), rough=0.2, bevel=0.04)
    for a in range(0, 360, 30):                                                       # bolts round the rim
        k.cyl(0.16, 0.2, (3.6 + math.cos(math.radians(a)) * 3.1, 0.55, 3.7 + math.sin(math.radians(a)) * 3.1),
              GOLD2, rot=(90, 0, 0), sides=10, rough=0.3, bevel=0.03)
    k.box((7.2, 0.4, 7.4), (3.6, -0.55, 3.7), "#4b5563", rough=0.35, bevel=0.1)       # square backing plate
    for z in (1.8, 5.6):                                                              # hinges
        k.box((0.9, 1.2, 0.8), (0.2, 0, z), "#4b5563", rough=0.4, bevel=0.08)


def vault_lever(k):
    """A big wall lever: steel box plate with a red-knobbed handle. Pull it by pitching the prop (path pitch)."""
    k.box((1.0, 0.3, 1.6), (0, -0.15, 0.0), "#4b5563", rough=0.4, bevel=0.06)
    k.cyl(0.1, 1.9, (0, 0.1, 0.95), "#d1d5db", sides=10, rough=0.2, bevel=0.03)
    k.sphere(0.32, (0, 0.1, 1.95), "#dc2626", rough=0.3)


# ------------------------------------------------------------------ time is money (2026-12-15)

def bread(k):
    """A crusty loaf (hand)."""
    k.box((1.4, 0.75, 0.55), (0, 0, 0.3), "#d38f45", rough=0.75, bevel=0.22)
    for dx in (-0.4, 0.0, 0.4):
        k.box((0.12, 0.8, 0.08), (dx, 0, 0.58), "#f3c27e", rot=(0, 0, 25), rough=0.8, bevel=0.03)


def wrist_timer(k):
    """A glowing wrist timer band, taken off (hand): a cyan loop with a dark face and its digits glow."""
    k.box((1.2, 0.18, 0.7), (0, 0, 0.4), "#22e5ff", emit=4.0, bevel=0.06)
    k.box((0.9, 0.06, 0.45), (0, 0.11, 0.4), "#05060c", bevel=0.03)
    k.box((0.7, 0.04, 0.14), (0, 0.15, 0.4), "#ff2d55", emit=6.0, bevel=0.01)


def glass_door(k):
    """A sliding glass door leaf of the Time Bank: pale lit glass in a dark frame (front +y)."""
    k.box((3.4, 0.12, 7.6), (0, 0, 3.8), "#bfe9ff", emit=0.9, rough=0.1, bevel=0.02)
    k.box((3.4, 0.3, 0.25), (0, 0, 7.75), "#0c1424", bevel=0.04)
    k.box((3.4, 0.3, 0.2), (0, 0, 0.1), "#0c1424", bevel=0.04)
    k.box((0.2, 0.3, 7.8), (-1.6, 0, 3.9), "#0c1424", bevel=0.04)
    k.box((0.2, 0.3, 7.8), (1.6, 0, 3.9), "#0c1424", bevel=0.04)
    k.box((0.1, 0.35, 2.2), (1.25, 0.05, 3.8), "#22e5ff", emit=4.0, bevel=0.02)


def hover_car(k):
    """A flying city car (moves past windows on a plan path): sleek dark body, glass bubble, pink underglow."""
    k.box((2.6, 5.6, 1.2), (0, 0, 1.0), "#232845", rough=0.3, bevel=0.4)
    k.box((2.2, 2.6, 0.9), (0, -0.3, 1.9), "#7fd8ff", emit=0.8, rough=0.1, bevel=0.35)
    k.box((2.4, 5.0, 0.15), (0, 0, 0.35), "#ff3ea5", emit=6.0, bevel=0.05)
    k.box((2.0, 0.15, 0.3), (0, 2.82, 1.1), "#fff4d6", emit=6.0, bevel=0.05)
    k.box((2.0, 0.15, 0.3), (0, -2.82, 1.1), "#ff2d55", emit=6.0, bevel=0.05)


# ------------------------------------------------------------------ the 24-hour Moon race (2026-12-28)

def _rover(k, main, trim, glow="#4fe3ff", crew=("#eef2f7", "#eef2f7"), number="12", worn=False):
    """A six-wheeled Moon racing rover, two suited drivers under a glass bubble (6.4 wide, 10.5 long, 5.8 tall)."""
    import moon_kit as MK
    dark = "#1f2633"
    k.box((3.8, 8.6, 1.0), (0, 0, 1.9), main, bevel=0.3, rough=0.35)
    k.box((4.2, 5.0, 0.35), (0, -0.4, 1.45), dark, bevel=0.1)
    k.box((3.0, 2.2, 0.7), (0, 3.6, 2.5), main, rot=(-14, 0, 0), bevel=0.25, rough=0.35)          # nose
    k.box((3.9, 0.35, 0.3), (0, 4.4, 1.9), trim, bevel=0.08)
    k.box((0.7, 7.4, 0.12), (0, -0.2, 2.45), trim, bevel=0.03)
    for sx in (-1, 1):
        k.box((0.8, 0.3, 0.5), (sx * 1.2, 4.62, 2.3), "#fff6d8", emit=7.0, bevel=0.08)             # headlights
        k.box((0.18, 7.0, 0.18), (sx * 1.98, -0.2, 2.05), glow, emit=3.5, bevel=0.03)
        for y in (-3.3, 0.0, 3.3):
            k.box((1.0, 0.3, 0.3), (sx * 2.1, y, 1.4), "#8a96a8", bevel=0.05)
            k.cyl(1.15, 1.1, (sx * 2.65, y, 1.15), dark, rot=(0, 90, 0), sides=22, rough=0.85, bevel=0.12)
            k.cyl(0.62, 1.16, (sx * 2.65, y, 1.15), trim, rot=(0, 90, 0), sides=14, rough=0.4, bevel=0.05)
            for a in range(0, 360, 45):
                k.box((1.16, 0.34, 0.2), (sx * 2.65, y + 1.12 * math.cos(math.radians(a)), 1.15 + 1.12 * math.sin(math.radians(a))),
                      "#323c4e", rot=(a + 90, 0, 0), rough=0.9, bevel=0.03)                        # chunky treads
        k.box((0.5, 0.5, 1.5), (sx * 1.3, -3.7, 3.0), "#8a96a8", bevel=0.05)
        k.cyl(0.55, 1.4, (sx * 0.95, -4.6, 2.2), "#4b5668", rot=(90, 0, 0), sides=16, bevel=0.08)
        k.cyl(0.4, 0.2, (sx * 0.95, -5.3, 2.2), glow, rot=(90, 0, 0), sides=16, emit=5.0, bevel=0.0)
        x = sx * 0.85                                                                             # two drivers
        if not crew:
            k.box((1.2, 0.9, 1.6), (x, -0.5, 3.1), "#1f2633", bevel=0.15)                         # empty seats
            continue
        k.box((1.1, 0.7, 1.2), (x, 0.1, 2.9), crew[(sx + 1) // 2], bevel=0.08)
        k.box((0.72, 0.7, 0.72), (x, 0.15, 3.85), "#e8b48a", bevel=0.16)
        k.box((0.8, 0.8, 0.3), (x, 0.1, 4.25), ("#e9cf8f", "#20242e")[(sx + 1) // 2], bevel=0.12)
        for ex in (-0.14, 0.14):
            k.box((0.09, 0.05, 0.16), (x + ex, 0.51, 3.92), "#15181f", bevel=0.0)
    k.box((4.4, 1.0, 0.25), (0, -3.8, 3.85), trim, rot=(10, 0, 0), bevel=0.08)                     # spoiler
    b = k.sphere(1.0, (0, 0.1, 2.5), "#ffffff")
    b.scale = (2.0, 2.3, 2.45)
    b.data.materials.clear()
    b.data.materials.append(MK.glass("rover_glass", "#d8f6ff", 0.05, 0.42, 1.0))
    b.visible_shadow = False
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(b.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.12], context="VERTS")             # a dome, not a ball
    bm.to_mesh(b.data)
    bm.free()
    k.torus(1.0, 0.09, (0, 0.1, 2.52), "#aeb9ca").scale = (2.02, 2.32, 1.6)
    k.cyl(0.05, 2.2, (-1.5, -3.0, 4.6), "#cbd5e1", sides=8, bevel=0.0)
    k.sphere(0.17, (-1.5, -3.0, 5.75), "#ff3b4e", emit=5.0)
    if worn:
        r = random.Random(2)
        for i in range(9):
            k.box((r.uniform(.4, 1.0), r.uniform(.4, 1.2), 0.05), (r.uniform(-1.4, 1.4), r.uniform(-3.5, 1.5), 2.42), "#5b6577",
                  rot=(0, 0, r.uniform(0, 90)), rough=0.9, bevel=0.0)
        k.torus(0.62, 0.09, (0, 4.75, 2.75), "#7df9ff", rot=(76, 0, 0), emit=4.0)                  # Kai's symbol
        k.sphere(0.2, (0, 4.75, 2.75), "#7df9ff", emit=4.0)


def rover_blue(k):
    _rover(k, "#2f6fed", "#ffd23f")


def rover_dark(k):
    _rover(k, "#2a3347", "#7df9ff", glow="#7df9ff", crew=("#293247", "#eef2f7"), worn=True)


def rover_blue_parked(k):
    _rover(k, "#2f6fed", "#ffd23f", crew=None)


def rover_dark_parked(k):
    _rover(k, "#2a3347", "#7df9ff", glow="#7df9ff", crew=None, worn=True)


def kai_helmet_side(k):
    """The same helmet carried at the hip."""
    kai_helmet(k)


def rover_gold(k):
    _rover(k, "#f0b323", "#fff3c4", glow="#ff9d2e", crew=("#3a2a10", "#3a2a10"))


def rover_red(k):
    _rover(k, "#e04444", "#f8fafc", glow="#ff8a5c")


def rover_wheel(k):
    """One loose rover wheel, origin in its MIDDLE (put it at z 1.15). Rolls with the path pitch."""
    k.cyl(1.15, 1.1, (0, 0, 0), "#1f2633", rot=(0, 90, 0), sides=22, rough=0.85, bevel=0.12)
    k.cyl(0.62, 1.2, (0, 0, 0), "#ffd23f", rot=(0, 90, 0), sides=14, rough=0.4, bevel=0.05)
    for a in range(0, 360, 45):
        k.box((1.16, 0.34, 0.2), (0, 1.12 * math.cos(math.radians(a)), 1.12 * math.sin(math.radians(a))), "#323c4e",
              rot=(a + 90, 0, 0), rough=0.9, bevel=0.03)


def dome_city(k, lit=True):
    """A whole dome city seen from outside, 80 studs across. `dome_city_dark` = the power is off."""
    import moon_kit as MK
    for o in MK.city(0, 0, 40, random.Random(12), lit=lit):
        o.parent = k.root


def dome_city_dark(k):
    dome_city(k, lit=False)


def air_fan(k):
    """A giant air fan in a round frame (11 wide, 12 tall). Its blades turn with the plan's "spin"."""
    k.torus(5.2, 0.55, (0, 0, 6.2), "#e2e8f0", rot=(90, 0, 0), seg=48, rough=0.4)
    k.torus(4.6, 0.14, (0, 0.5, 6.2), "#4fe3ff", rot=(90, 0, 0), seg=48, emit=3.0)
    k.cyl(5.1, 0.3, (0, -0.9, 6.2), "#111827", rot=(90, 0, 0), sides=40, bevel=0.0)
    k.box((7.0, 2.2, 1.1), (0, 0, 0.55), "#64748b", bevel=0.15)
    hub = bpy.data.objects.new("spin_hub", None)
    bpy.context.scene.collection.objects.link(hub)
    hub.parent = k.root
    hub.location = (0, 0, 6.2)
    parts = [k.cyl(0.95, 1.0, (0, 0.1, 0), "#f59e0b", rot=(90, 0, 0), sides=24, bevel=0.15)]
    for i in range(5):
        a = math.radians(i * 72)
        b = k.box((1.9, 0.16, 3.7), (math.sin(a) * 2.6, 0, math.cos(a) * 2.6), "#dbe4f0" if i else "#f59e0b", bevel=0.05)
        b.rotation_mode = "XYZ"
        b.rotation_euler = (0, a, 0)
        b.rotation_euler.rotate_axis("Z", math.radians(24))
        parts.append(b)
    for p in parts:
        p.parent = hub


def spanner(k):
    """A big steel spanner (upright)."""
    k.box((0.3, 0.16, 1.7), (0, 0, 0.95), "#cbd5e1", rough=0.25, bevel=0.05)
    for z, s in ((0.1, -1), (1.8, 1)):
        k.box((0.75, 0.18, 0.32), (0, 0, z), "#cbd5e1", rough=0.25, bevel=0.06)
        for sx in (-1, 1):
            k.box((0.22, 0.18, 0.42), (sx * 0.27, 0, z + s * 0.28), "#cbd5e1", rough=0.25, bevel=0.05)


def kai_helmet(k):
    """Kai's old scratched helmet: dark shell, gold visor and the glowing ring symbol nobody knows (faces +y)."""
    k.sphere(0.95, (0, 0, 0.95), "#39445c", rough=0.45)
    k.sphere(0.86, (0, 0.2, 0.98), "#c9922c", scale=(0.92, 1.0, 0.66), rough=0.12)
    k.torus(0.72, 0.13, (0, 0, 0.13), "#8a96a8", rough=0.4)
    k.torus(0.26, 0.05, (0, 0.78, 1.62), "#7df9ff", rot=(50, 0, 0), emit=6.0)
    k.sphere(0.09, (0, 0.78, 1.62), "#7df9ff", emit=6.0)
    for sx in (-1, 1):
        k.cyl(0.28, 0.2, (sx * 0.95, 0, 0.95), "#7df9ff", rot=(0, 90, 0), sides=16, emit=1.2, bevel=0.03)
        k.torus(0.2, 0.045, (sx * 1.07, 0, 0.95), "#7df9ff", rot=(0, 90, 0), emit=6.0)
    for (x, z, a) in ((-0.5, 1.5, 30), (0.45, 1.25, -25), (0.6, 0.5, 50)):
        k.box((0.4, 0.04, 0.05), (x, 0.74, z), "#aab4c5", rot=(0, a, 0), bevel=0.0)


def torch(k):
    """The little brother's tiny yellow torch, switched on (light shines toward +y)."""
    k.cyl(0.17, 0.85, (0, 0, 0.25), "#facc15", rot=(90, 0, 0), sides=16, bevel=0.04)
    k.cyl(0.27, 0.32, (0, 0.52, 0.25), "#f59e0b", rot=(90, 0, 0), sides=16, bevel=0.04)
    k.cyl(0.22, 0.05, (0, 0.7, 0.25), "#fff3bf", rot=(90, 0, 0), sides=16, emit=16.0, bevel=0.0)
    k.box((0.12, 0.2, 0.08), (0, -0.05, 0.44), "#ef4444", bevel=0.02)


def suitcase(k):
    k.box((1.7, 0.7, 1.5), (0, 0, 0.85), "#e0593e", bevel=0.14)
    for x in (-0.5, 0.5):
        k.box((0.18, 0.74, 1.52), (x, 0, 0.85), "#8a2f1f", bevel=0.03)
    k.box((0.7, 0.16, 0.14), (0, 0, 1.85), "#2b2f3a", bevel=0.04)
    for x in (-0.28, 0.28):
        k.box((0.12, 0.14, 0.3), (x, 0, 1.7), "#2b2f3a", bevel=0.03)


def sofa(k, col="#e46a4e"):
    """A long sofa to sleep on (6.6 wide). Lie on it at z 1.6, head toward -x: turn the sleeper with yaw 90."""
    k.box((6.6, 2.6, 0.9), (0, 0, 0.75), col, rough=0.9, bevel=0.2)
    k.box((6.6, 0.8, 2.6), (0, -1.3, 1.7), col, rough=0.9, bevel=0.25)
    for sx in (-1, 1):
        k.box((0.8, 2.8, 1.7), (sx * 3.4, 0, 1.0), col, rough=0.9, bevel=0.25)
        for y in (-1, 1):
            k.box((0.3, 0.3, 0.35), (sx * 3.2, y, 0.17), "#5b3a22", bevel=0.03)
    for x in (-1.5, 1.5):
        k.box((2.9, 2.2, 0.45), (x, 0.15, 1.35), "#f4a48f" if col == "#e46a4e" else "#9cc4ee", rough=0.95, bevel=0.18)


def sofa_blue(k):
    sofa(k, "#3f7fd0")


def steve(k):
    """Steve, the rock with a painted smile (and his own name sign)."""
    r = random.Random(8)
    k.box((3.4, 2.8, 2.8), (0, 0, 1.3), "#8b8f9a", rot=(4, -5, 8), rough=0.95, bevel=0.6)
    k.box((2.2, 2.0, 1.4), (-0.3, -0.3, 2.7), "#7f838e", rot=(-5, 9, 20), rough=0.95, bevel=0.4)
    for i in range(5):
        k.box((r.uniform(.5, .9),) * 3, (r.uniform(-2.6, 2.6), r.uniform(-1.6, .4), 0.2), "#747883", rot=(20, 10, i * 30), rough=0.95, bevel=0.15)
    for x in (-0.62, 0.62):
        k.sphere(0.27, (x, 1.44, 1.9), "#ffffff", rough=0.4)
        k.sphere(0.15, (x, 1.66, 1.9), "#15181f", rough=0.3)
    for i in range(9):
        a = math.radians(200 + i * 17.5)
        k.sphere(0.09, (math.cos(a) * 0.85, 1.5, 1.5 + math.sin(a) * 0.6), "#ffd23f", emit=0.4)
    k.box((0.16, 0.16, 2.6), (2.7, 0.7, 1.3), "#cbd5e1", bevel=0.03)
    k.box((2.5, 0.16, 1.0), (2.7, 0.8, 2.8), "#ffd23f", bevel=0.08)
    import sets_school
    t = sets_school.text("STEVE", (2.7, 0.92, 2.8), 0.68, "#15181f", extrude=0.02)
    t.parent = k.root


def holo_map(k):
    """A round projector table with a glowing 3D map of the Moon: a ball of light, craters, pins and a race line."""
    k.cyl(1.5, 0.3, (0, 0, 2.3), "#334155", sides=30, bevel=0.06)
    k.cyl(0.5, 2.2, (0, 0, 1.1), "#64748b", sides=20, bevel=0.05)
    k.cyl(1.1, 0.25, (0, 0, 0.12), "#334155", sides=24, bevel=0.05)
    k.torus(1.25, 0.07, (0, 0, 2.48), "#4fe3ff", emit=5.0)
    import moon_kit as MK
    b = k.sphere(1.35, (0, 0, 4.4), "#ffffff")
    b.data.materials.clear()
    b.data.materials.append(MK.glass("holo_ball", "#4fe3ff", 0.28, 0.85, 1.2))
    b.visible_shadow = False
    for e in (-40, 0, 40):
        k.torus(1.36 * math.cos(math.radians(e)), 0.02, (0, 0, 4.4 + 1.36 * math.sin(math.radians(e))), "#bdf6ff", emit=3.0, ring=5)
    r = random.Random(6)
    for i in range(34):
        a, e = r.uniform(0, 6.28), r.uniform(-1.1, 1.1)
        p = (1.38 * math.cos(e) * math.cos(a), 1.38 * math.cos(e) * math.sin(a), 4.4 + 1.38 * math.sin(e))
        k.sphere(r.uniform(.05, .12), p, r.choice(("#ffffff", "#ffd23f", "#ff6fb5")), emit=4.0)
    k.torus(1.42, 0.045, (0, 0, 4.4), "#ffd23f", rot=(24, 10, 0), emit=5.0)


def hover_pod(k, col="#ff7f50"):
    """A little flying family car: round body, glass roof, blue glow underneath."""
    k.box((2.8, 5.4, 1.3), (0, 0, 1.0), col, rough=0.3, bevel=0.5)
    k.box((2.3, 2.7, 1.1), (0, -0.2, 2.0), "#a8ecff", emit=0.5, rough=0.1, bevel=0.45)
    k.box((2.2, 4.6, 0.15), (0, 0, 0.3), "#4fe3ff", emit=6.0, bevel=0.05)
    k.box((2.0, 0.15, 0.3), (0, 2.72, 1.1), "#fff4d6", emit=6.0, bevel=0.05)
    k.box((2.0, 0.15, 0.3), (0, -2.72, 1.1), "#ff3b4e", emit=6.0, bevel=0.05)


def hover_pod_teal(k):
    hover_pod(k, "#2bb7a3")


def hover_pod_white(k):
    hover_pod(k, "#f1f5fb")


def _crew_rover(k, main, trim, glow, crew, worn=False):
    """The same rover with a chosen crew: [(x, y, suit, hair)]."""
    _rover(k, main, trim, glow=glow, crew=None, worn=worn)
    for (x, y, suit, skin, hair) in crew:
        k.box((1.1, 0.7, 1.2), (x, y + .1, 2.9), suit, bevel=0.08)
        k.box((0.72, 0.7, 0.72), (x, y + .15, 3.85), skin, bevel=0.16)
        k.box((0.82, 0.8, 0.34), (x, y + .06, 4.25), hair, bevel=0.12)
        for ex in (-0.14, 0.14):
            k.box((0.09, 0.05, 0.16), (x + ex, y + .51, 3.92), "#15181f", bevel=0.0)


def rover_team(k):
    """Jax (left), Mia (right) and Zane (back middle)."""
    _crew_rover(k, "#2f6fed", "#ffd23f", "#4fe3ff", [(-0.85, .1, "#eef2f7", "#f0c9a0", "#e9cf8f"), (0.85, .1, "#eef2f7", "#a8683e", "#1d1a1c"), (0, -1.0, "#eef2f7", "#c68a5e", "#6b4a33")])


def rover_kai(k):
    _crew_rover(k, "#2a3347", "#7df9ff", "#7df9ff", [(0, 0, "#293247", "#7a4a2c", "#16161a")], worn=True)


def rover_vex(k):
    _crew_rover(k, "#f0b323", "#2a2116", "#ff9d2e", [(0, 0, "#2a2116", "#f2c9a0", "#7a1fa2")])


def rover_green(k):
    _rover(k, "#22a35a", "#f8fafc", glow="#7dffb0")


def rover_white(k):
    _rover(k, "#e8edf5", "#ef4444", glow="#ff8a5c")


def rover_purple(k):
    _rover(k, "#7c3aed", "#facc15", glow="#d7a8ff")


def rover_orange(k):
    _rover(k, "#f97316", "#1f2937", glow="#ffd23f")


def rover_pink(k):
    _rover(k, "#ec4899", "#f8fafc", glow="#ff9ad5")


def rover_teal(k):
    _rover(k, "#0ea5a4", "#fde68a", glow="#7df9ff")


def rover_alien(k):
    """An alien racer: a black hovering wedge with a purple glow and a three-eyed driver (7 wide, 11 long)."""
    k.box((5.4, 9.0, 1.1), (0, 0, 2.0), "#1d1b33", rough=0.2, bevel=0.45)
    k.box((3.0, 4.2, 0.9), (0, 5.0, 1.9), "#2b2850", rot=(-7, 0, 0), rough=0.2, bevel=0.4)
    k.box((4.6, 8.0, 0.2), (0, 0, 1.3), "#b07bff", emit=6.0, bevel=0.05)
    for sx in (-1, 1):
        k.box((1.1, 6.4, 1.7), (sx * 3.0, -0.8, 1.9), "#2b2850", rot=(0, sx * 16, 0), rough=0.2, bevel=0.4)
        k.box((0.18, 6.0, 0.18), (sx * 3.55, -0.6, 2.2), "#7df9ff", emit=5.0, bevel=0.03)
        k.box((0.5, 2.2, 3.0), (sx * 2.7, -4.0, 3.3), "#1d1b33", rot=(-22, 0, 0), rough=0.2, bevel=0.15)
        k.box((0.9, 0.2, 0.35), (sx * 1.0, 7.0, 1.95), "#d7a8ff", emit=9.0, bevel=0.05)
    k.box((1.7, 1.1, 1.6), (0, -0.6, 3.1), "#aab4cc", rough=0.25, bevel=0.2)
    k.sphere(0.85, (0, -0.5, 4.6), "#c3cbe0", scale=(0.95, 0.95, 1.15), rough=0.2)
    for ex, ez in ((-0.36, 4.55), (0.36, 4.55), (0, 5.02)):
        k.sphere(0.2, (ex, 0.24, ez), "#9dfcff", emit=9.0)


def alien_fleet(k):
    """Hundreds of alien racers in rows (110 wide, y 0 .. -110), all looking at the camera."""
    src = Kit("fleet_src")
    rover_alien(src)
    parts = [o for o in src.root.children]
    bpy.context.view_layer.update()
    for r in range(9):
        for c in range(13):
            x, y = (c - 6) * 8.6 + (r % 2) * 4.3, -r * 12.0
            for p in parts:
                q = p.copy()
                q.parent = k.root
                q.location = (p.location.x + x, p.location.y + y, p.location.z)
                bpy.context.scene.collection.objects.link(q)
    for p in parts:
        bpy.data.objects.remove(p)
    bpy.data.objects.remove(src.root)


def hall_door(k):
    """Half of the launch hall's giant door (22 wide, 16 high)."""
    k.box((22, 1.0, 16), (0, 0, 8), "#b7c3d6", rough=0.4, bevel=0.2)
    for i in range(3):
        k.box((20, 0.3, 0.5), (0, 0.6, 3 + i * 5), "#8593aa", bevel=0.08)
    for i in range(11):
        k.box((1.0, 0.2, 1.6), (-10 + i * 2, 0.6, 1.0), "#ffc21f" if i % 2 else "#171a22", bevel=0.0)


def speed_track(k):
    """Rocks and beacons that rush past a rover: slide it along y (300 long, from y +10 to -290)."""
    r = random.Random(5)
    for i in range(16):
        for sx in (-1, 1):
            y = 8 - i * 19
            k.box((0.5, 0.5, 5), (sx * 13, y, 0.1), "#dfe5ee", bevel=0.05)
            k.box((1.3, 1.3, 1.0), (sx * 13, y, 3.0), "#ffb84d" if sx > 0 else "#4fe3ff", emit=5.0, bevel=0.1)
            s = r.uniform(1.4, 4.2)
            k.box((s * 1.3, s, s), (sx * r.uniform(17, 40), y - 8, s * .2 - 2), r.choice(("#8b8f9a", "#747883")), rot=(r.uniform(-9, 9), 8, r.uniform(0, 90)), rough=0.95, bevel=0.3)


def speed_tunnel(k):
    """Crystals and rock ribs that rush past inside the lava tunnel (300 long)."""
    r = random.Random(6)
    for i in range(20):
        for sx in (-1, 1):
            y, col = 6 - i * 15 + sx * 3, ("#4fe3ff", "#b07bff", "#ff7ac8")[(i + (sx > 0)) % 3]
            for j in range(4):
                h = r.uniform(3, 9)
                k.cyl(0.9, h, (sx * r.uniform(11, 15), y + r.uniform(-2, 2), h / 2 - 2), col, rot=(0, -sx * r.uniform(0, 16), 0), r2=0.06, sides=6, emit=1.8, bevel=0.0)


def sandwich(k):
    for z, c, h in ((0.1, "#d9a566", 0.16), (0.24, "#7bc96f", 0.08), (0.33, "#f3c64b", 0.08), (0.42, "#e06b5a", 0.1), (0.55, "#d9a566", 0.16)):
        k.box((0.95, 0.9, h), (0, 0, z), c, rough=0.8, bevel=0.04)


def track_barrier(k):
    """A striped track barrier (12 wide)."""
    for sx in (-1, 1):
        k.box((0.6, 0.6, 3.2), (sx * 5, 0, 1.6), "#dfe5ee", bevel=0.05)
    for i in range(8):
        k.box((1.5, 0.4, 1.3), (-5.25 + i * 1.5, 0.2, 2.2), "#ef4444" if i % 2 else "#f8fafc", bevel=0.05)
    k.box((1.6, 0.2, 0.5), (0, 0.45, 3.3), "#ff3b4e", emit=5.0, bevel=0.05)


def barrier_bit(k):
    k.box((2.8, 0.4, 1.3), (0, 0, 0), "#ef4444", bevel=0.05)
    k.box((1.2, 0.45, 1.32), (0.2, 0, 0), "#f8fafc", bevel=0.05)


def cliff(k):
    """A giant rock cliff with a hidden tunnel mouth (hole 40 wide, 44 high). cliff_slab_l / _r cover the hole."""
    r = random.Random(9)
    for i in range(46):
        x = r.uniform(-95, 95)
        z = r.uniform(4, 70)
        if abs(x) < 34 and z < 58:
            continue
        s = r.uniform(18, 32)
        k.box((s, r.uniform(16, 26), s), (x, r.uniform(-12, -6), z), r.choice(("#7c7f8a", "#6c6f7a", "#8a8d98")), rot=(r.uniform(-14, 14), r.uniform(-14, 14), r.uniform(-20, 20)), rough=0.95, bevel=2.0)
    for sx in (-1, 1):
        k.box((16, 22, 62), (sx * 28.5, -8, 26), "#747782", rot=(0, sx * 5, sx * 8), rough=0.95, bevel=2.5)
    k.box((64, 22, 20), (0, -8, 54), "#7c7f8a", rot=(3, 2, 0), rough=0.95, bevel=2.5)
    k.box((44, 1, 48), (0, -26, 22), "#1b1830", emit=0.0, rough=1.0, bevel=0.0)
    for i in range(12):
        sx = -1 if i % 2 else 1
        k.cyl(1.1, 8, (sx * r.uniform(14, 18), -12 - r.uniform(0, 10), 3), ("#4fe3ff", "#b07bff")[i % 2 == 0], r2=0.1, sides=6, emit=2.2, bevel=0.0)
    k.torus(17, 0.5, (0, -24, 22), "#7df9ff", rot=(90, 0, 0), emit=4.0, seg=48)
    k.sphere(4, (0, -24, 22), "#7df9ff", emit=4.0)


def cliff_slab(k):
    """Half of the rock door in front of the hidden tunnel (21 wide, 46 high)."""
    k.box((21.5, 6, 47), (0, 0, 22), "#7f828d", rough=0.95, bevel=1.4)
    r = random.Random(4)
    for i in range(9):
        k.box((r.uniform(5, 10), 4, r.uniform(6, 12)), (r.uniform(-7, 7), 2.4, 4 + i * 4.6), r.choice(("#747782", "#8a8d98")), rot=(r.uniform(-12, 12), r.uniform(-20, 20), 0), rough=0.95, bevel=1.0)


def _alien_towers(k, share):
    """The alien city: curved black towers and twisted bridges, 170 wide. share = part of the windows that are lit."""
    import moon_kit as MK
    r = random.Random(33)
    body, body2 = MK.m("at_a", "#2f3352", .25, spec=.7), MK.m("at_b", "#3d4268", .25, spec=.7)
    on = [MK.em("at_w1", "#7df9ff", 3.2), MK.em("at_w2", "#c9a2ff", 3.0), MK.em("at_w3", "#ffe08a", 2.8)]
    off = MK.m("at_off", "#171a2c", .15, spec=.8)
    edge = MK.em("at_edge", "#7df9ff", 3.0) if share >= 1 else MK.m("at_edge0", "#596089", .4)
    spots = [(-70, -30, 74), (-46, -8, 50), (-26, -30, 92), (0, -52, 124), (24, -26, 84), (46, -6, 56), (72, -34, 78), (-90, -60, 60), (92, -64, 66), (-12, -10, 34), (13, -8, 40)]
    count = [0]
    tops = []
    for ti, (x, y, h) in enumerate(spots):
        n, w = int(h / 6.2), 13 * (1 if h > 45 else .72)
        lean = (1 if x < 0 else -1) * h * .15 if abs(x) > 5 else 0
        for i in range(n):
            u = i / max(1, n - 1)
            sc = (1 - .62 * u ** 1.6) * w
            cx = x + lean * u * u
            z = i * 6.2
            b = k.box((sc, sc, 6.1), (cx, y, z + 3.05), "#2f3352", rot=(0, math.degrees(math.atan2(2 * lean * u, h)), u * 24), bevel=0.0)
            b.data.materials[0] = body if i % 2 else body2
            for c in (-1, 0, 1):
                count[0] += 1
                lit = (share >= 1 and r.random() < .8) or (share == 1 / 2 and count[0] % 23 == 5) or (share == 1 / 4 and ti == 10 and i == 3 and c == 0)
                a = math.radians(u * 24)
                fx, fy = c * sc * .29, sc / 2 + .08
                q = k.box((sc * .17, .16, 3.0), (cx + fx * math.cos(a) - fy * math.sin(a), y + fx * math.sin(a) + fy * math.cos(a), z + 3), "#171a2c", rot=(0, 0, u * 24), bevel=0.0)
                q.data.materials[0] = r.choice(on) if lit else off
                q.visible_shadow = False
        tops.append((x + lean, y, h))
        t = k.cyl(w * .19, 9, (x + lean, y, h + 4), "#2f3352", r2=0.05, sides=8, bevel=0.0)
        t.data.materials[0] = edge
    for (a, b, z) in ((0, 2, 32), (2, 3, 58), (3, 4, 50), (4, 6, 30), (1, 9, 20), (10, 5, 24)):       # twisted bridges
        p, q = tops[a], tops[b]
        for i in range(9):
            u = i / 8
            c = k.box((abs(q[0] - p[0]) / 8 + 1, 2.2, 1.0), (spots[a][0] + (spots[b][0] - spots[a][0]) * u, p[1] + (q[1] - p[1]) * u, z + 7 * math.sin(math.pi * u)),
                      "#3d4268", rot=(u * 180, -40 * math.cos(math.pi * u) * (1 if q[0] > p[0] else -1), 0), bevel=0.1)
            if i % 2 == 0:
                c.data.materials[0] = edge
    if share >= 1:
        for (x, y, c) in ((-40, 14, "#7df9ff"), (40, 14, "#b07bff"), (0, 10, "#9fe8ff")):
            o = S.point((x, y, 20), c, 26000, 8)
            o.parent = k.root


def alien_towers_0(k):
    _alien_towers(k, 0)


def alien_towers_1(k):
    _alien_towers(k, 1 / 4)


def alien_towers_2(k):
    _alien_towers(k, 1 / 2)


def alien_towers_3(k):
    _alien_towers(k, 1)


def alien_bubble(k):
    """The shimmering air bubble over the alien city."""
    import moon_kit as MK
    for o in MK.dome_shell(0, 0, 150, squash=.9, ribs=20, rings=6, rib=.7, glow="#c9a2ff", strength=1.0, a0=.05, a1=.3):
        o.parent = k.root


def kai_statue(k):
    """A giant golden statue of Kai holding up a trophy (18 tall, on a round base)."""
    import rbx_import
    import moon_kit as MK
    gold, gold2 = MK.m("st_gold", "#f2b632", .22, emit=.12, spec=.9), MK.m("st_gold2", "#8a5a10", .4)
    k.cyl(6.5, 1.6, (0, 0, .8), "#4a4f73", sides=36, bevel=0.2)
    k.cyl(5.0, 1.6, (0, 0, 2.4), "#626a96", sides=36, bevel=0.2)
    k.torus(5.1, .12, (0, 0, 3.2), "#7df9ff", emit=5.0, seg=48)
    rig = rbx_import.import_avatar(os.path.join(rbx_import_root(), "assets", "avatars_classic", "kai_moon"), "kai_gold")
    hold = bpy.data.objects.new("statue", None)
    bpy.context.scene.collection.objects.link(hold)
    hold.parent = k.root
    rig["root"].parent = hold
    for o in rig["collection"].objects:
        if o.type == "MESH":
            if "face" in o.name.lower():
                o.hide_render = True
                continue
            o.data = o.data.copy()
            for i in range(max(1, len(o.data.materials))):
                if o.data.materials:
                    o.data.materials[i] = gold
                else:
                    o.data.materials.append(gold)
    arm = rig["parts"].get("Right Arm")
    arm.rotation_mode = "XYZ"
    arm.rotation_euler = (math.radians(172), 0, 0)
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ v.co).z for o in rig["collection"].objects if o.type == "MESH" and "Leg" in o.name for v in o.data.vertices] or [0]
    S_ = 2.7
    hold.scale = (S_,) * 3
    hold.location = (0, 0, 3.2 - min(zs) * S_)
    hd = rig["parts"]["Head"]
    for x in (-.24, .24):                                          # Kai's half-closed eyes and smirk
        for (sz, loc) in (((.26, .1, .26), (x, .62, .1)), ((.34, .13, .1), (x, .62, .25))):
            o = S.box("st_eye", (0, 0, 0), sz, gold2 if sz[2] > .2 else gold, bevel=.03)
            o.parent = hd
            o.matrix_parent_inverse.identity()
            o.location = loc
    o = S.box("st_mouth", (0, 0, 0), (.36, .1, .06), gold2, yaw=0, bevel=.01)
    o.parent = hd
    o.matrix_parent_inverse.identity()
    o.location, o.rotation_euler = (.05, .62, -.27), (0, math.radians(-14), 0)
    X = 1.5 * S_
    k.cyl(1.0, 2.2, (X, .4, 19.6), "#ffd76a", r2=1.7, sides=24, rough=.2, emit=.5)
    k.cyl(.3, 1.4, (X, .4, 18.0), "#ffd76a", sides=16, rough=.2, emit=.5)
    k.torus(1.6, .14, (X, .4, 20.7), "#7df9ff", emit=5.0)


def rbx_import_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _screen(k, on, figure=False):
    k.box((34, 1.2, 25), (0, -.8, 14.5), "#2b2850", rough=.3, bevel=.5)
    k.box((31, .3, 22), (0, 0, 14.5), "#7be0ea" if on else "#0b0d18", emit=1.1 if on else 0.0, rough=.1, bevel=.1)
    if on:
        r = random.Random(3)
        for i in range(46):                                         # static
            k.box((r.uniform(3, 16), .1, r.uniform(.08, .3)), (r.uniform(-8, 8), .2, r.uniform(4, 25)), r.choice(("#e9feff", "#2f8f9e", "#b7f6ff")), emit=1.2, bevel=0.0)
    for sx in (-1, 1):
        k.box((1.0, .5, 25), (sx * 16.6, .2, 14.5), "#7df9ff" if on else "#596089", emit=4.0 if on else 0.0, bevel=.1)
    if figure:
        d = "#0d1430"
        k.box((7, .4, 11), (0, .4, 8.5), d, rough=.9, bevel=1.4)
        k.sphere(3.0, (0, .4, 18), d, scale=(.95, .2, 1.2), rough=.9)
        for sx in (-1, 1):
            k.box((1.7, .4, 11), (sx * 5.4, .4, 10.5), d, rot=(0, -sx * 18, 0), rough=.9, bevel=.5)
            k.box((1.5, .4, 9), (sx * 4.8, .4, 6.8), d, rot=(0, -sx * 44, 0), rough=.9, bevel=.5)
        for ex, ez in ((-1.15, 17.8), (1.15, 17.8), (0, 19.6)):
            k.sphere(.55, (ex, 1.0, ez), "#eaffff", emit=10.0)


def alien_screen_off(k):
    _screen(k, False)


def alien_screen_static(k):
    _screen(k, True)


def alien_screen_figure(k):
    _screen(k, True, True)


def alien_hand(k):
    """A long silver arm with three fingers reaching toward +y (origin at the shoulder)."""
    c = "#c3cbe0"
    k.box((2.0, 13, 2.0), (0, -6.5, 0), c, rough=.22, bevel=.5)
    k.box((2.3, .6, 2.3), (0, -2.4, 0), "#7df9ff", emit=3.0, bevel=.1)
    k.box((3.4, 3.0, 1.3), (0, 1.2, 0), c, rough=.22, bevel=.4)
    for x, a in ((-1.25, 9), (0, 0), (1.25, -9)):
        k.box((.85, 3.4, .85), (x * 1.15, 4.0, .1), c, rot=(-10, 0, a), rough=.22, bevel=.3)
        k.box((.75, 2.2, .75), (x * 1.42, 6.4, -.6), c, rot=(-34, 0, a), rough=.22, bevel=.3)


def _dome_map(k, lit):
    """A glowing map of the Moon: 12 domes in a ring, 12 cables back to the alien city in the middle. lit = domes still on."""
    k.box((22, .4, 22), (0, -.6, 12.5), "#101427", rough=.2, bevel=.6)
    k.cyl(9.6, .3, (0, -.3, 12.5), "#3a4060", rot=(90, 0, 0), sides=60, bevel=0.0)
    k.torus(9.7, .14, (0, 0, 12.5), "#7df9ff", rot=(90, 0, 0), emit=4.0, seg=60)
    k.sphere(1.5, (0, 0, 12.5), "#c9a2ff", emit=4.0, scale=(1, .3, 1))
    k.torus(2.0, .13, (0, .1, 12.5), "#7df9ff", rot=(90, 0, 0), emit=5.0)
    for i in range(12):
        a = math.radians(90 - i * 30)
        x, z = math.cos(a) * 7.6, 12.5 + math.sin(a) * 7.6
        on = i < lit
        k.box((5.0, .15, .2), (math.cos(a) * 4.4, .1, 12.5 + math.sin(a) * 4.4), "#7df9ff" if on else "#2a2f47", rot=(0, -math.degrees(a), 0), emit=4.0 if on else 0.0, bevel=0.0)
        k.sphere(1.0, (x, .1, z), "#ffe08a" if on else "#23273c", emit=3.0 if on else 0.0, scale=(1, .4, 1))


def dome_map_12(k):
    _dome_map(k, 12)


def dome_map_9(k):
    _dome_map(k, 9)


def dome_map_6(k):
    _dome_map(k, 6)


def dome_map_3(k):
    _dome_map(k, 3)


def dome_map_0(k):
    _dome_map(k, 0)


def glyph_big(k):
    """The glowing ring symbol (5 wide), centred on its origin."""
    import moon_kit as MK
    MK.glyph((0, 0, 0), 5.3, parent=k.root)


def air_station(k):
    """A glowing air station beside the track."""
    k.box((9, 7, 8), (0, 0, 4), "#e8edf5", bevel=.3)
    k.box((5, .3, 6), (0, 3.6, 3), "#9ff5c9", emit=2.0, bevel=.1)
    for sx in (-1, 1):
        k.cyl(1.4, 7, (sx * 6.2, 0, 3.5), "#3ddc84", sides=20, bevel=.3)
    import sets_school
    t = sets_school.text("AIR", (0, 3.8, 9.4), 2.6, "#3ddc84", emit=5.0, extrude=.05)
    t.parent = k.root


MOON = ("rover_blue_parked rover_dark_parked kai_helmet_side rover_blue rover_dark rover_gold rover_red rover_wheel dome_city dome_city_dark air_fan spanner kai_helmet torch suitcase "
        "sofa sofa_blue steve holo_map hover_pod hover_pod_teal hover_pod_white "
        "rover_team rover_kai rover_vex rover_green rover_white rover_purple rover_orange rover_pink rover_teal rover_alien alien_fleet hall_door speed_track speed_tunnel sandwich track_barrier barrier_bit cliff cliff_slab alien_towers_0 alien_towers_1 alien_towers_2 alien_towers_3 alien_bubble kai_statue alien_screen_off alien_screen_static alien_screen_figure alien_hand dome_map_12 dome_map_9 dome_map_6 dome_map_3 dome_map_0 air_station glyph_big").split()

BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike bike_old "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "coin coin_pile coin_burst coin_cart ledger ledger_open stink_bomb stink_cloud trash_can statue statue_mustache "
    "paintbrush donut donut_box broom hammer mitten lunch fence vault_door vault_lever bread wrist_timer glass_door hover_car").split() + MOON}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
