"""time_bank_vault: inside the Time Bank's vault hall at night (saved set; metadata in time_bank_vault.json).
Built for "time is money".

A sleek dark hall (x -16..16, y -12..10, 13 high): polished black floor with cyan inlay lines, dark steel walls with
glowing cyan and purple neon strips, a "VAULT" neon sign. In the back wall (y -12) the giant round vault door stands
OPEN (swung to the right of the opening, x 4..12) and the vault room behind the opening (x -5..5) is EMPTY: rows
of empty glowing shelves with nothing on them, an "EMPTY" readout. Tall glass columns of dim light on the sides.
Indoor: every wall and the ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
import neon_kit as N
from sets import Batch, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -16.0, 16.0, -12.0, 10.0, 13.0
    VX0, VX1, VZ = -5.0, 5.0, 10.0                    # the round opening's bounding box
    plane("tv_floor", X0 - 40, Y0 - 40, X1 + 40, Y1 + 40, 0.0, N.m("tv_floor", "#0b0d18", 0.12, spec=0.8))
    F = Batch("tv_inlay")
    for x in (-10, -5, 0, 5, 10):
        F.box((x, -1.0, 0.02), (0.12, 22.0, 0.02), N.em("tv_inlay", "#1fb6d9", 1.6))
    F.box((0, -9.0, 0.02), (30.0, 0.12, 0.02), N.em("tv_inlay", "#1fb6d9", 1.6))
    F.build(shadows=False)
    wall = N.m("tv_wall", "#151a2c", 0.35, spec=0.6)
    panel = N.m("tv_panel", "#1d2440", 0.3, spec=0.7)
    cyan, purple = N.em("tv_cyan", N.NEON["cyan"], 5.0), N.em("tv_purple", N.NEON["purple"], 5.0)

    def wall_group(name, center, size, p, n, extra=None, hole=False):
        B = Batch(name)
        cx, cy = center
        if hole:                                         # back wall around the vault opening (a square hole)
            for (a0, a1, z0, z1) in ((X0, VX0, 0, H), (VX1, X1, 0, H), (VX0, VX1, VZ, H)):
                B.box(((a0 + a1) / 2, cy, (z0 + z1) / 2), (a1 - a0, size[1], z1 - z0), wall)
        else:
            B.box((cx, cy, H / 2), (size[0], size[1], H), wall)
        horiz = size[0] > size[1]
        for z, c in ((2.2, cyan), (H - 1.2, purple)):
            if hole:
                for (a0, a1) in ((X0, VX0 - 1.6), (VX1 + 1.6, X1)):
                    B.box(((a0 + a1) / 2, cy + 0.3, z), (a1 - a0, 0.15, 0.2), c)
            elif horiz:
                B.box((cx, cy - 0.3 * (1 if cy > 0 else -1), z), (size[0], 0.15, 0.2), c)
            else:
                B.box((cx - 0.3 * (1 if cx > 0 else -1), cy, z), (0.15, size[1], 0.2), c)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        y = Y0 + 0.35
        for x in (-12.0, -8.5, 8.5, 12.0):               # tall glowing panels
            B.box((x, y, 6.2), (2.2, 0.2, 8.4), panel)
            B.box((x, y + 0.12, 6.2), (0.25, 0.1, 7.6), cyan)
        # thick steel ring round the opening
        steel = N.m("tv_steel", "#8a93ad", 0.25, spec=0.9)
        B.box((VX0 - 0.6, y, VZ / 2), (1.2, 1.6, VZ + 1.2), steel)
        B.box((VX1 + 0.6, y, VZ / 2), (1.2, 1.6, VZ + 1.2), steel)
        B.box(((VX0 + VX1) / 2, y, VZ + 0.6), (VX1 - VX0 + 2.4, 1.6, 1.2), steel)

    def side(B, sx):
        x = sx * (X1 - 0.35)
        for y in (-7.0, 0.0, 6.0):
            B.box((x, y, 6.0), (0.2, 2.4, 9.0), panel)
            B.box((x - sx * 0.12, y, 6.0), (0.1, 0.3, 8.2), purple if y else cyan)

    wall_group("tv_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back, hole=True)
    wall_group("tv_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("tv_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), lambda B: side(B, -1))
    wall_group("tv_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), lambda B: side(B, 1))
    N.sign("VAULT", (0.0, Y0 + 0.9, VZ + 1.3), 1.3, N.NEON["cyan"], panel="#090b16")

    # the open vault door: a thick disc swung open to the right, facing the camera side
    D = Batch("tv_door")
    steel = N.m("tv_door_steel", "#9aa3bd", 0.22, spec=0.9)
    dark = N.m("tv_door_dark", "#4b5370", 0.3)
    D.cone((9.4, Y0 + 3.2, 0.0), 0.6, 0.6, 0.5, dark, sides=10)
    door_c = (9.6, Y0 + 2.6, 5.0)
    import bpy
    me_r = 4.8
    disc = Batch("tv_disc")
    disc.cone((0, 0, -0.6), me_r, me_r, 1.2, steel, sides=36)
    disc.cone((0, 0, 0.6), me_r * 0.8, me_r * 0.8, 0.15, dark, sides=36)
    disc.cone((0, 0, 0.75), 1.1, 1.1, 0.4, steel, sides=20)
    obs = disc.build()
    root = bpy.data.objects.new("tv_door_root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in obs:
        o.parent = root
    for k in range(3):                                   # the wheel spokes
        sp = S.box("tv_spoke", (0, 0, 1.05), (3.6, 0.35, 0.3), steel, bevel=0.05)
        sp.rotation_euler = (0, 0, math.radians(60 * k))
        sp.parent = root
    root.location = door_c
    root.rotation_euler = (math.radians(90), 0, math.radians(200))   # stands up, face turned toward the camera
    D.build()
    S.box("tv_hinge", (VX1 + 1.3, Y0 + 0.8, 5.0), (0.8, 1.6, 6.0), dark, bevel=0.1)

    # the empty vault room behind the opening
    V = Batch("tv_room")
    vwall = N.m("tv_vwall", "#20283f", 0.3, spec=0.7)
    V.box((0, Y0 - 9.0, 6.0), (16.0, 0.5, 12.0), vwall)
    for sx in (-1, 1):
        V.box((sx * 8.0, Y0 - 4.5, 6.0), (0.5, 9.0, 12.0), vwall)
    V.box((0, Y0 - 4.5, 12.2), (16.5, 9.5, 0.4), vwall)
    shelf = N.m("tv_shelf", "#5d6788", 0.3, spec=0.8)
    for z in (1.8, 4.2, 6.6):
        for sx in (-1, 1):
            V.box((sx * 6.6, Y0 - 4.5, z), (2.0, 8.0, 0.2), shelf)
            V.box((sx * 6.6, Y0 - 4.5, z + 0.12), (1.6, 7.6, 0.04), N.em("tv_shelf_glow", "#2b7a99", 1.5))
        V.box((0, Y0 - 8.0, z), (11.0, 2.0, 0.2), shelf)
        V.box((0, Y0 - 8.0, z + 0.12), (10.6, 1.6, 0.04), N.em("tv_shelf_glow", "#2b7a99", 1.5))
    V.build()
    K.text("EMPTY", (0, Y0 - 8.6, 8.8), 1.1, N.NEON["red"], emit=7.0)
    S.point((0.0, Y0 - 4.0, 9.0), "#7fd8ff", 900.0, 2.0)
    # ceiling + light
    C = Batch("tv_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 40, Y1 - Y0 + 40, 0.4), N.m("tv_ceil", "#0a0c16", 0.5))
    for x in (-8, 0, 8):
        C.box((x, -1.0, H - 0.1), (0.4, 18.0, 0.2), N.em("tv_ceil_line", "#9fe8ff", 3.0))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0.0, 0.0, H - 0.5), (14.0, 10.0), 900.0, "#a9b8ff", shadow=True)
    S.point((-10.0, 4.0, 8.0), N.NEON["purple"], 1000.0, 2.0)
    S.point((10.0, 4.0, 8.0), N.NEON["cyan"], 1000.0, 2.0)
