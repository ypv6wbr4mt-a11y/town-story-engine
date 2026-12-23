"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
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


GEMS = ("#ff7a1a", "#2f9bff", "#b9ffe6", "#c98a3e", "#ffe23d")


def _stone(k, glow, crack=False, gems=GEMS, second=None):
    """The giant Stone of the village: a rune-carved monolith on two steps with a glowing crystal heart."""
    rock, dark = "#6f7896", "#4d5470"
    k.cyl(4.6, 0.6, (0, 0, 0.3), "#a7adc0", sides=10, rough=0.9, bevel=0.08)
    k.cyl(3.9, 0.6, (0, 0, 0.9), "#8f96ad", sides=10, rough=0.9, bevel=0.08)
    k.cyl(3.0, 7.0, (0, 0, 4.6), rock, r2=2.5, sides=6, rough=0.85, bevel=0.1)
    k.cyl(2.5, 4.2, (0, 0, 10.1), rock, r2=0.5, sides=6, rough=0.85, bevel=0.1)
    for a in (35, 95, 145, 215, 265, 325):                                   # chunky facets so it reads as rock
        x, y = math.cos(math.radians(a)) * 2.5, math.sin(math.radians(a)) * 2.0
        k.box((1.5, 1.3, 3.4 + (a % 7) * 0.6), (x, y * .8, 2.6), dark if a % 2 else rock, rot=(4 * math.sin(a), 6 * math.cos(a), a), rough=0.9, bevel=0.2)
    k.cyl(1.75, 0.9, (0, 2.6, 5.6), "#2a2f45", rot=(-90, 0, 0), sides=28)
    k.cyl(1.4, 1.0, (0, 2.66, 5.6), glow, rot=(-90, 0, 0), sides=28, emit=1.5)
    if second:
        k.box((1.2, 1.1, 2.3), (-0.62, 2.66, 5.6), second, emit=1.5, bevel=0.3)
    k.torus(1.75, 0.14, (0, 3.05, 5.6), "#e8ecff", rot=(90, 0, 0), emit=1.2)
    for i, c in enumerate(gems):                                             # the five element gems round the heart
        a = math.radians(90 + 72 * i)
        k.box((0.62, 0.8, 0.62), (math.cos(a) * 2.4, 2.75 - .35 * abs(math.cos(a)), 5.6 + math.sin(a) * 2.4), c, rot=(0, 45, 0), emit=1.3, bevel=0.06)
    for z in (1.9, 8.6, 9.6):
        k.box((1.5 - .1 * z, 0.12, 0.16), (0, 2.6 - max(0, z - 6) * .28, z), glow, emit=1.4, bevel=0.02)
    if crack:
        pts = [(0.4, 11.4), (-0.5, 9.7), (0.45, 8.3), (-0.35, 7.0), (0.5, 5.6), (-0.7, 4.2), (0.1, 2.9), (-0.6, 1.4)]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            L, ang = math.hypot(x1 - x0, z1 - z0), math.degrees(math.atan2(x1 - x0, z1 - z0))
            yy = (3.15 if 3.6 < (z0 + z1) / 2 < 7.6 else 2.75) - max(0, (z0 + z1) / 2 - 7) * .33
            k.box((0.5, 0.3, L + .25), ((x0 + x1) / 2, yy - .04, (z0 + z1) / 2), "#0a0b12", rot=(0, ang, 0), bevel=0.03)
            k.box((0.13, 0.3, L + .12), ((x0 + x1) / 2, yy + .06, (z0 + z1) / 2), "#fff3c4", rot=(0, ang, 0), emit=1.6, bevel=0.02)
        for x0, z0, x1, z1 in ((0.45, 8.3, 1.9, 7.4), (-0.35, 7.0, -1.9, 7.9), (0.5, 5.6, 2.2, 4.5), (-0.7, 4.2, -2.2, 3.2)):
            L, ang = math.hypot(x1 - x0, z1 - z0), math.degrees(math.atan2(x1 - x0, z1 - z0))
            k.box((0.3, 0.3, L), ((x0 + x1) / 2, 3.0, (z0 + z1) / 2), "#0a0b12", rot=(0, ang, 0), bevel=0.02)
            k.box((0.07, 0.3, L * .9), ((x0 + x1) / 2, 3.1, (z0 + z1) / 2), "#fff3c4", rot=(0, ang, 0), emit=1.6, bevel=0.02)


def stone(k):
    _stone(k, "#7de8ff")


def stone_red(k):
    _stone(k, "#ff4a1f")


def stone_green(k):
    _stone(k, "#d99a45")


def stone_two(k):
    _stone(k, "#2f9bff", second="#ff5a1f")


def stone_cracked(k):
    _stone(k, "#ff4a1f", crack=True)


def stone_broken(k):
    """What is left after the blast: the steps and jagged stumps, no glow."""
    k.cyl(4.6, 0.6, (0, 0, 0.3), "#a7adc0", sides=10, rough=0.9, bevel=0.08)
    k.cyl(3.9, 0.6, (0, 0, 0.9), "#8f96ad", sides=10, rough=0.9, bevel=0.08)
    for i, (x, y, h, r) in enumerate(((-1.6, 0, 2.6, 12), (0.2, -.5, 1.6, -8), (1.7, .2, 3.0, 16), (0.4, 1.3, .9, 30), (-2.9, 2.3, .8, 50), (3.2, 2.0, .7, 20))):
        k.cyl(1.1, h, (x, y, 1.1 + h / 2), ("#6f7896", "#4d5470")[i % 2], r2=0.35, rot=(r * .5, r, r * 3), sides=5, rough=0.9)


def _root(k, crack):
    """The underside of the Stone, hanging through the cave roof: a big glowing crystal point."""
    k.cyl(0.4, 6.0, (0, 0, 3.4), "#6fd6ff" if not crack else "#8fe0ff", r2=2.6, sides=6, rough=0.2, emit=0.75, bevel=0.05)
    k.cyl(2.7, 2.0, (0, 0, 7.2), "#6f7896", r2=3.2, sides=6, rough=0.9)
    for i, c in enumerate(GEMS):
        a = math.radians(20 + 72 * i)
        k.cyl(0.12, 2.8, (math.cos(a) * 2.0, math.sin(a) * 1.6, 5.2), c, r2=0.7, rot=(12 * math.sin(a), -12 * math.cos(a), 0), sides=5, emit=1.0)
    if crack:
        pts = [(0.5, 6.4), (-0.6, 5.3), (0.5, 4.2), (-0.35, 3.1), (0.3, 2.2)]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            L, ang = math.hypot(x1 - x0, z1 - z0), math.degrees(math.atan2(x1 - x0, z1 - z0))
            y = .55 + .33 * (z0 + z1) / 2
            k.box((0.5, 0.3, L + .2), ((x0 + x1) / 2, y, (z0 + z1) / 2), "#080a14", rot=(0, ang, 0), bevel=0.02)
            k.box((0.13, 0.3, L + .12), ((x0 + x1) / 2, y + .1, (z0 + z1) / 2), "#fff3c4", rot=(0, ang, 0), emit=1.6, bevel=0.02)


def stone_root(k):
    _root(k, False)


def stone_root_cracked(k):
    _root(k, True)


def watch_tower(k):
    """The old village watch tower (stands, then topples with a path pitch)."""
    st, wd = "#9a95a6", "#7a4a2a"
    k.cyl(2.5, 13.0, (0, 0, 6.5), st, r2=2.1, sides=10, rough=0.9)
    for z in (2.2, 5.2, 8.2, 11.2):
        k.torus(2.45 - z * .03, 0.16, (0, 0, z), "#7b7688", seg=10)
    k.box((1.5, 0.4, 2.8), (0, 2.3, 1.5), wd, rough=0.8)
    for z in (6.6, 9.8):
        k.box((1.0, 0.4, 1.5), (0, 2.2, z), "#ffd98a", emit=0.9)
    k.cyl(3.1, 0.6, (0, 0, 13.2), wd, sides=10)
    for i in range(6):
        a = math.radians(60 * i + 30)
        k.box((0.35, 0.35, 3.0), (math.cos(a) * 2.5, math.sin(a) * 2.5, 15.0), wd)
    k.cyl(0.9, 1.3, (0, 0, 15.3), "#e0a83a", r2=0.5, rough=0.3)
    k.cyl(3.6, 3.6, (0, 0, 18.2), "#c2413a", r2=0.1, sides=10, rough=0.7)


def cell_bars(k):
    for i in range(9):
        k.cyl(0.13, 8.8, (-4.0 + i, 0, 4.5), "#3b4152", sides=8, rough=0.35)
    for z in (0.3, 4.6, 8.8):
        k.box((9.0, 0.36, 0.36), (0, 0, z), "#2b303f", rough=0.4)


def watering_can(k):
    k.cyl(0.42, 0.8, (0, 0, 0.45), "#4aa3df", rough=0.35)
    k.cyl(0.09, 1.1, (0, 0.8, 0.6), "#4aa3df", rot=(-50, 0, 0))
    k.torus(0.35, 0.06, (0, -0.4, 0.6), "#2f7fb8", rot=(0, 90, 0))


def goro_throne(k):
    """Mayor Goro's giant chair: the five coloured pipes end in its back."""
    d, g = "#2a2440", "#d9a531"
    k.box((6.0, 4.4, 0.8), (0, 0, 0.4), "#3a3356", rough=0.5, bevel=0.1)
    k.box((3.6, 3.0, 1.8), (0, 0.1, 1.7), d, bevel=0.1)
    k.box((3.0, 2.6, 0.3), (0, 0.3, 2.6), "#7c2fb8", rough=0.9, bevel=0.1)
    k.box((4.0, 0.8, 7.4), (0, -1.5, 5.2), d, bevel=0.15)
    k.box((3.0, 0.2, 5.4), (0, -1.05, 5.6), "#7c2fb8", rough=0.9, bevel=0.1)
    for s in (-1, 1):
        k.box((0.7, 3.0, 1.0), (s * 2.0, 0.1, 3.4), g, rough=0.3, bevel=0.1)
        k.cyl(0.35, 2.0, (s * 1.9, -1.5, 9.6), g, r2=0.02, sides=6, rough=0.3)
    for i, c in enumerate(GEMS):
        k.sphere(0.36, (-1.4 + 0.7 * i, -1.0, 8.7), c, emit=1.4)
# ------------------------------------------------------------------ one key (2026-12-22): keys, the cage door, the bracelet

def _key(k, color, teeth=1, emit=0.9, chain=False, gem=None):
    """A chunky cartoon key hanging bow-up: ring at the top (z 1.5), teeth at the bottom right. More teeth = more forms."""
    k.torus(0.36, 0.12, (0, 0, 1.5), color, rot=(90, 0, 0), rough=0.25, emit=emit)
    if gem:
        k.sphere(0.2, (0, 0.02, 1.5), gem, scale=(1, 0.6, 1), emit=5.0)
    k.box((0.34, 0.24, 0.2), (0, 0, 1.08), color, rough=0.25, emit=emit)
    k.box((0.2, 0.2, 1.1), (0, 0, 0.55), color, rough=0.25, emit=emit)
    spots = [(1, 0.12), (1, 0.46), (-1, 0.12), (-1, 0.46), (1, 0.8), (-1, 0.8)]
    for i, (sx, z) in enumerate(spots[:teeth + 1 if teeth == 1 else teeth + 1]):
        c = color if i < 2 else ("#7df9ff", "#ff7ae0", "#9dff6a", "#ffd23f")[(i - 2) % 4]
        k.box((0.42, 0.2, 0.2), (sx * 0.28, 0, z), c, rough=0.25, emit=emit if i < 2 else 4.0)
    if chain:                                         # a neck chain: two straps up to the shoulders
        for sx in (-1, 1):
            k.box((0.09, 0.09, 0.95), (sx * 0.3, 0.0, 2.12), color, rot=(0, sx * 38, 0), rough=0.3, emit=emit * 0.5, bevel=0.02)


GOLD = "#ffc21f"


def key_gold(k):
    _key(k, GOLD)


def key_multi(k):
    """Kai's key after it kept growing: six teeth in different alien colours."""
    _key(k, GOLD, teeth=5, gem="#7df9ff")


def key_neck1(k):
    _key(k, GOLD, chain=True)


def key_neck2(k):
    _key(k, GOLD, teeth=2, chain=True)


def key_neck3(k):
    _key(k, GOLD, teeth=3, chain=True, gem="#7df9ff")


def key_neck4(k):
    _key(k, GOLD, teeth=5, chain=True, gem="#7df9ff")


def key_neck_dull(k):
    """Nia's 'broken' key: grey, no glow."""
    _key(k, "#77758a", emit=0.0, chain=True)


def key_neck_purple(k):
    _key(k, "#b03cff", emit=5.0, chain=True, gem="#ffffff")


def key_purple(k):
    _key(k, "#b03cff", emit=5.0, gem="#ffffff")


COAT = "#2a1648"


def key_green(k):
    """The unknown new key of the last shot (the user's pick: green)."""
    _key(k, "#0fd60a", emit=2.2, gem="#e9ffd9")


def _coat_keys(k, x0, rows):
    """Small stolen keys sewn on the coat: two columns round x0, rows [(z, colour row)]."""
    cols = (GOLD, "#ffe08a", "#ff9b2f", GOLD)
    for z, r in rows:
        for q in (-1, 1):
            x, c = x0 + q * 0.18, cols[(r + (q > 0)) % 4]
            k.torus(0.11, 0.04, (x, 0.7, z), c, rot=(90, 0, 0), seg=12, ring=6, emit=1.6)
            k.box((0.07, 0.07, 0.4), (x, 0.7, z - 0.3), c, emit=1.6, bevel=0.01)
            k.box((0.16, 0.07, 0.07), (x + 0.07, 0.7, z - 0.44), c, emit=1.6, bevel=0.01)


def key_coat(k):
    """Worn on the Locksmith's torso: coat fronts, a high collar and rows of stolen keys (origin = torso centre). The tails
    are separate (key_coat_l / key_coat_r on the legs), so they move with the legs when he walks or kneels."""
    for sx in (-1, 1):                                # coat fronts, open in the middle
        k.box((0.72, 0.12, 1.98), (sx * 0.66, 0.58, 0), COAT, rough=0.8)
        k.box((0.5, 0.25, 0.5), (sx * 0.62, 0.45, 0.98), "#4a2a80", rot=(12, sx * 18, 0), rough=0.8)
        _coat_keys(k, sx * 0.66, [(0.55, 0), (-0.25, 1)])
    k.box((2.04, 0.12, 1.98), (0, -0.58, 0), COAT, rough=0.8)


def _coat_tail(k, sx):
    k.box((0.76, 0.12, 1.6), (sx * 0.14, 0.58, 0.17), COAT, rough=0.8)
    k.box((0.12, 1.1, 1.6), (sx * 0.57, 0, 0.17), COAT, rough=0.8)
    k.box((1.0, 0.12, 1.6), (0, -0.58, 0.17), COAT, rough=0.8)
    _coat_keys(k, sx * 0.16, [(0.72, 2), (0.06, 3)])


def key_coat_l(k):
    """The coat's left tail, worn on the Left Leg (origin = leg centre)."""
    _coat_tail(k, -1)


def key_coat_r(k):
    """The coat's right tail, worn on the Right Leg."""
    _coat_tail(k, 1)


def key_swarm(k):
    """A stream of stolen keys flying through the air (moves on a plan path)."""
    rng = random.Random(4)
    for i in range(9):
        x, y, z = rng.uniform(-3, 3), rng.uniform(-1, 1), rng.uniform(0, 4)
        a = rng.uniform(-60, 60)
        k.torus(0.3, 0.1, (x, y, z), GOLD, rot=(90, 0, 0), seg=14, ring=6, emit=1.5)
        ra = math.radians(a)
        k.box((0.17, 0.17, 1.0), (x + math.sin(ra) * 0.75, y, z + math.cos(ra) * 0.75), GOLD, rot=(0, a, 0), emit=1.5)
        k.box((0.4, 0.16, 0.17), (x + math.sin(ra) * 1.15 + 0.15, y, z + math.cos(ra) * 1.15), GOLD, rot=(0, a, 0), emit=1.5)


def cage_door(k):
    """The cage's barred door, hinged at x = 0 (spans x 0..4, 7.6 tall). Swing it with a path yaw (0 shut, 100 open)."""
    steel = "#8f8aa8"
    for z in (0.35, 2.5, 7.4):
        k.box((4.0, 0.3, 0.3), (2.0, 0, z), steel, rough=0.3)
    for x in (0.1, 1.2, 2.8, 3.9):                    # a wide middle gap: the face behind the door stays readable
        k.box((0.22, 0.22, 7.2), (x, 0, 3.9), steel, rough=0.3)
    k.box((0.7, 0.5, 0.9), (3.45, 0.1, 2.5), GOLD, rough=0.25, emit=0.6)                 # the lock plate
    k.box((0.14, 0.1, 0.36), (3.45, 0.38, 2.45), "#111111", bevel=0.02)


def bracelet(k):
    """Nia's beaded bracelet lying on the floor (big enough to read)."""
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.sphere(0.2, (0.72 * math.cos(a), 0.72 * math.sin(a), 0.2), ("#ff5fb8", "#b45cff", "#ffd23f")[i % 3], emit=0.7, rough=0.3)
    k.box((0.42, 0.42, 0.12), (0, 0.9, 0.22), "#ffd23f", rot=(0, 0, 45), emit=1.2)


def broken_door(k):
    """A smashed apartment doorway (front +y): splintered frame, dark hall with a purple glow, the door hanging off one
    hinge and leaning, bits of wood on the floor."""
    k.box((4.4, 0.2, 7.6), (0, -0.3, 3.8), "#0b0714", rough=0.9, bevel=0)
    k.box((3.2, 0.06, 6.6), (0, -0.16, 3.4), "#6a2bd0", emit=1.6, bevel=0)
    for sx in (-1, 1):
        k.box((0.45, 0.6, 7.8), (sx * 2.1, 0, 3.9), "#d9c7a8", rot=(0, sx * 1.5, 0), rough=0.7)
    k.box((4.8, 0.6, 0.5), (0, 0, 7.8), "#d9c7a8", rot=(0, 4, 0), rough=0.7)
    k.box((3.5, 0.3, 6.8), (1.3, 0.9, 3.3), "#7a4a2e", rot=(-12, 24, 12), rough=0.6)     # the door, off its hinges
    for (dx, z) in ((-0.2, 4.9), (0.9, 2.2)):
        k.box((2.0, 0.12, 1.7), (1.3 + dx * 0.8, 1.15 - (z - 3.3) * 0.2, z), "#5e371f", rot=(-12, 24, 12), rough=0.6)
    for (x, y, a) in ((-1.6, 1.6, 20), (-0.4, 2.3, -35), (2.6, 2.6, 60), (-2.4, 2.8, 80)):
        k.box((1.1, 0.22, 0.16), (x, y, 0.1), "#a8713f", rot=(0, 0, a), rough=0.7)


# ------------------------------------------------------------------ in this academy (2026-12-23)

def ac_chandelier(k):
    import academy_kit
    academy_kit.chandelier(k, True)


def ac_chandelier_off(k):
    import academy_kit
    academy_kit.chandelier(k, False)


def power_machine(k):
    """The power-testing machine (front +y): gold arch with a crystal core (props pm_core_*), two coil pylons, dials, and a hand
    pedestal at y +3.4 (top z 3.4). About 11 wide, 11 high."""
    d, g, st = "#1b1d30", "#f0b93a", "#e9e4f5"
    k.cyl(5.6, .05, (0, 0, .025), st, sides=28, rough=.2)
    k.cyl(5.65, .03, (0, 0, .02), g, sides=28, rough=.3, emit=.15)
    k.cyl(5.2, .05, (0, 0, .045), d, sides=28, rough=.3)
    k.torus(3.5, .5, (0, 0, 6.0), d, rot=(90, 0, 0), seg=36, rough=.3)
    k.torus(3.5, .2, (0, .42, 6.0), g, rot=(90, 0, 0), seg=36, emit=.25, rough=.25)
    k.torus(4.05, .13, (0, 0, 6.0), g, rot=(90, 0, 0), seg=36, emit=.25, rough=.25)
    for i in range(12):
        a = math.radians(30 * i)
        k.box((.5, .5, .5), (3.5 * math.cos(a), .5, 6 + 3.5 * math.sin(a)), g, rot=(0, -math.degrees(a), 0), rough=.25, emit=.2)
    k.box((3.2, 2.2, 2.6), (0, 0, 1.3), d, rough=.3)
    k.box((2.6, .2, .9), (0, 1.15, 1.75), "#0a2036", emit=.2)
    for i in range(5):
        k.box((.3, .1, .2 + .12 * i), (-.9 + .45 * i, 1.28, 1.5 + .06 * i), ("#38a8ff", "#38a8ff", "#ffffff", "#ff4a2c", "#ff4a2c")[i], emit=1.6)
    for s in (-1, 1):
        x = s * 5.0
        k.cyl(.85, 1.5, (x, 0, .75), d, sides=12, rough=.3)
        k.cyl(.42, 7.6, (x, 0, 4.9), st, sides=12, rough=.2)
        for i in range(5):
            k.torus(.72, .16, (x, 0, 2.6 + 1.15 * i), g, seg=18, ring=6, emit=.25, rough=.25)
        k.sphere(.85, (x, 0, 9.3), "#38a8ff" if s > 0 else "#ff4a2c", emit=1.2)
        k.torus(.95, .1, (x, 0, 9.3), g, rot=(90, 0, 0), seg=18, ring=6)
        k.cyl(.55, .3, (x, .8, 4.6), "#fffaf0", rot=(-90, 0, 0), sides=16, emit=.4)
        k.box((.08, .1, .4), (x + .08, 1.0, 4.7), "#c0202a", rot=(0, 35 * s, 0))
    k.cyl(.9, .7, (0, 3.4, .35), g, sides=14, rough=.3)
    k.cyl(.45, 2.2, (0, 3.4, 1.7), d, sides=12, r2=.35, rough=.3)
    k.cyl(.5, .5, (0, 3.4, 3.0), g, sides=14, r2=.95, rough=.3)


def _core(k, cols, r=1.75, e=1.3, spikes=0):
    n = len(cols)
    for i, c in enumerate(cols):
        x = 0 if n == 1 else (.62 if i == 0 else -.62) * r * .5
        k.sphere(r, (x, .1, 6.0), c, scale=(1 if n == 1 else .72, .8, 1), emit=e)
        k.sphere(.5, (x * .9, 3.4, 3.55), c, scale=(1 if n == 1 else .7, 1, .8), emit=e)
    for i in range(spikes):
        a = 2 * math.pi * i / spikes
        k.cyl(.02, 1.7, (2.4 * math.cos(a), .2, 6 + 2.4 * math.sin(a)), cols[0 if math.cos(a) > 0 else -1], r2=.35, rot=(0, 90 - math.degrees(a) + 180, 0), sides=5, emit=e)


def pm_core_idle(k):
    _core(k, ["#e6f6ff"], 1.5, .8)


def pm_core_blue(k):
    _core(k, ["#2f9bff"])


def pm_core_two(k):
    _core(k, ["#2f9bff", "#ff4326"])


def pm_core_crazy(k):
    _core(k, ["#63b6ff", "#ff6a48"], 2.1, 1.7, 12)


def pm_ring(k):
    """A spinning gyroscope ring round the core (turn it with a path yaw / pitch): origin = its centre."""
    k.torus(2.75, .13, (0, 0, 0), "#ffd970", rot=(90, 0, 0), seg=36, ring=8, emit=.7, rough=.25)
    for a in (0, 90, 180, 270):
        k.sphere(.26, (2.75 * math.cos(math.radians(a)), 0, 2.75 * math.sin(math.radians(a))), "#ffffff", emit=1.4)


def secret_shelf(k):
    """The bookcase that is a door (8.6 wide, 13 high, back at y 0, front +y 1.6)."""
    rng = random.Random(77)
    w, d, g = "#5a2f1c", "#33190f", "#f0b93a"
    cols = ("#8c2f2a", "#2e5a4a", "#2f3f7a", "#b98a34", "#5b2a63", "#7a4526", "#d9c9a3", "#1f2a3a")
    k.box((8.4, .3, 12.8), (0, .15, 6.5), d)
    for s in (-1, 1):
        k.box((.45, 1.6, 12.9), (s * 4.0, .8, 6.5), w)
        k.box((.18, .14, 12.9), (s * 4.0, 1.66, 6.5), g, rough=.3)
    for i in range(7):
        k.box((8.0, 1.6, .24), (0, .8, .2 + 2.1 * i), w)
        if i == 6:
            break
        a = -3.7
        while a < 3.4:
            t, h = rng.uniform(.4, .75), rng.uniform(1.2, 1.75)
            k.box((t * .92, 1.1, h), (a + t / 2, .85, .35 + 2.1 * i + h / 2), rng.choice(cols), rough=.7, bevel=.03)
            a += t


def portrait_eyes(k):
    """Two glowing eyes in two colours for the old photographs (front +y)."""
    for s, c in ((1, "#38a8ff"), (-1, "#ff4326")):
        k.box((.42, .1, .55), (s * .5, 0, 0), c, emit=1.7)
        k.box((.16, .1, .26), (s * .5, .05, .02), "#ffffff", emit=1.5)


def time_clock(k):
    """A magic clock face of light, 9 wide, centre at the origin, facing +y."""
    c = "#ffcf45"
    k.torus(4.4, .14, (0, 0, 0), c, rot=(90, 0, 0), seg=48, ring=6, emit=1.5)
    k.torus(3.5, .06, (0, 0, 0), c, rot=(90, 0, 0), seg=48, ring=6, emit=1.5)
    for i in range(12):
        a = math.radians(30 * i)
        L = 1.0 if i % 3 == 0 else .55
        k.box((.2 if i % 3 else .32, .12, L), ((4.0 - L / 4) * math.sin(a), 0, (4.0 - L / 4) * math.cos(a)), "#fff1bd", rot=(0, math.degrees(a), 0), emit=1.5)


def _hand(k, L, w):
    k.box((w, .1, L), (0, 0, L / 2 - .3), "#ffffff", emit=1.7)
    k.box((w * 2.4, .1, w * 2.4), (0, 0, L - .4), "#ffcf45", rot=(0, 45, 0), emit=1.6)
    k.sphere(.28, (0, 0, 0), "#ffcf45", emit=1.6)


def clock_hand_long(k):
    _hand(k, 3.4, .2)


def clock_hand_short(k):
    _hand(k, 2.3, .28)


def student_group(k):
    """Twelve far-away students walking together (move it with a path; front +y)."""
    import academy_kit
    import sets as S
    r, B = random.Random(31), S.Batch("group")
    for i in range(12):
        academy_kit.mini(B, (i % 4 - 1.5) * 3.2 + r.uniform(-.7, .7), (i // 4 - 1) * 4 + r.uniform(-1, 1), 0, r.uniform(-12, 12), r)
    for o in B.build():
        o.parent = k.root


def final_door(k):
    """The round FINAL TEST vault door (radius 8.4, origin = its centre, front +y): roll it aside with a path roll (8th value)."""
    d, g, b, r = "#22263e", "#f0b93a", "#38a8ff", "#ff4a2c"
    k.cyl(8.3, .8, (0, 0, 0), d, rot=(90, 0, 0), sides=40, rough=.3)
    k.torus(7.7, .62, (0, .25, 0), g, rot=(90, 0, 0), seg=40, ring=8, emit=.2, rough=.28)
    k.torus(4.8, .2, (0, .42, 0), b, rot=(90, 0, 0), seg=36, ring=6, emit=1.6)
    k.torus(2.4, .2, (0, .42, 0), r, rot=(90, 0, 0), seg=30, ring=6, emit=1.6)
    k.cyl(1.5, .5, (0, .5, 0), g, rot=(90, 0, 0), sides=24, emit=.2, rough=.28)
    for i in range(12):
        a = math.radians(30 * i)
        k.box((.8, .5, .8), (7.7 * math.cos(a), .75, 7.7 * math.sin(a)), d, rot=(0, -30 * i, 0), rough=.3)
        a += .26
        k.box((1.5, .1, .3), (6.0 * math.cos(a), .45, 6.0 * math.sin(a)), b if i % 2 else r, rot=(0, -math.degrees(a), 0), emit=1.6)
    for s, c in ((1, b), (-1, r)):
        k.box((.24, .1, 5.2), (0, .46, s * 4.2), c, emit=1.6)


def portrait_principal(k):
    """The photograph of 1921 with the principal in it (covers one lab photograph; origin = frame centre, back at y 0, front +y)."""
    g, sep, sk, hr = "#f0b93a", "#e0bd84", "#a9714b", "#1d1512"
    k.box((6.4, .3, 8.0), (0, .15, 0), g, emit=.18, rough=.3)
    k.box((5.3, .1, 6.9), (0, .32, 0), sep, emit=.3)
    k.box((3.7, .25, 2.4), (0, .42, -2.25), "#17181f")
    k.box((1.0, .1, 1.5), (0, .56, -1.7), "#f4ead6", emit=.1)
    k.box((.36, .1, 1.6), (0, .62, -1.85), g, emit=.2)
    k.box((2.2, .4, 2.4), (0, .5, .35), sk, emit=.25, bevel=.25)
    k.box((2.3, .5, .62), (0, .52, 1.55), hr, bevel=.12)
    for s in (-1, 1):
        k.box((.22, .5, .7), (s * 1.08, .5, 1.05), hr)
        k.box((.5, .06, .36), (s * .5, .73, .62), "#fffaf0", emit=.3)
        k.box((.2, .08, .26), (s * .5, .76, .57), "#111111")
        k.box((.68, .08, .13), (s * .5, .74, .98), hr, rot=(0, -s * 14, 0))
        k.box((.72, .12, .26), (s * .36, .76, -.02), "#b9bcc4", rot=(0, s * 16, 0), bevel=.08)
    k.box((.8, .06, .1), (0, .73, -.42), "#2a1512")


def ac_plinth(k):
    """A marble pedestal with gold trim for a statue: top at z 2.0, 5.6 wide."""
    m, g = "#f3e9d6", "#f0b93a"
    k.box((6.2, 5.2, .5), (0, 0, .25), m, rough=.2)
    k.box((5.4, 4.4, 1.2), (0, 0, 1.05), m, rough=.2)
    k.box((5.9, 4.9, .4), (0, 0, 1.8), m, rough=.2)
    for z, w in ((.55, 5.7), (1.56, 5.7)):
        k.box((w, w - 1.0, .14), (0, 0, z), g, emit=.2, rough=.28)
    k.box((2.8, .12, .75), (0, 2.24, 1.05), g, emit=.2, rough=.28)


def twin_crystal(k):
    """The heart of the secret chamber: a floating crystal, half blue and half red (centre z 9), over a gold bowl."""
    g, d = "#f0b93a", "#22263e"
    k.cyl(3.6, .8, (0, 0, .4), d, sides=8, rough=.3)
    k.cyl(3.0, .5, (0, 0, 1.0), g, sides=8, emit=.2, rough=.28)
    k.cyl(1.0, 1.8, (0, 0, 2.1), d, sides=8, r2=1.6, rough=.3)
    k.cyl(1.7, .5, (0, 0, 3.2), g, sides=8, r2=2.4, emit=.2, rough=.28)
    for s, c in ((1, "#2f9bff"), (-1, "#ff4326")):
        k.cyl(.02, 3.4, (s * .75, 0, 6.2), c, r2=1.5, sides=6, emit=1.25)
        k.cyl(1.5, 5.0, (s * .75, 0, 10.4), c, r2=.02, sides=6, emit=1.25)
        for i in range(3):
            k.cyl(.3, 1.2, (s * (2.9 + .5 * i), .4 * i, 6.5 + 2.2 * i), c, r2=.02, sides=5, emit=1.4)


def floor_glow(k):
    k.torus(3.0, .1, (0, 0, .1), "#ffcf45", seg=36, ring=6, emit=1.5)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike bike_old "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "coin coin_pile coin_burst coin_cart ledger ledger_open stink_bomb stink_cloud trash_can statue statue_mustache "
    "paintbrush donut donut_box broom hammer mitten lunch fence vault_door vault_lever bread wrist_timer glass_door hover_car "
    "stone stone_red stone_green stone_two stone_cracked stone_broken stone_root stone_root_cracked watch_tower cell_bars watering_can goro_throne "
    "key_gold key_multi key_neck1 key_neck2 key_neck3 key_neck4 key_neck_dull key_neck_purple key_purple key_green key_coat key_coat_l key_coat_r key_swarm "
    "cage_door bracelet broken_door "
    "ac_chandelier ac_chandelier_off power_machine pm_core_idle pm_core_blue pm_core_two pm_core_crazy pm_ring secret_shelf portrait_eyes time_clock "
    "clock_hand_long clock_hand_short student_group floor_glow final_door portrait_principal ac_plinth twin_crystal").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
