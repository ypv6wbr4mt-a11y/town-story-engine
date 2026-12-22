"""key_tower: the Locksmith's penthouse at the top of the tallest skyscraper (one key, 2026-12-22; metadata in json).

A dark glossy hall (x -18..18, y -14..13, 15 high) with floor-to-ceiling glass on the back and both sides: the lit
city skyline all around, purple sky. Hundreds of stolen keys hang from the ceiling. A steel cage stands at the back
left of the stage (x -12..-4, y -10..-3, 9 tall); its doorway is x -10..-6 in the front bars (y -3). The door itself
is the plan prop "cage_door" at [-10, -3, 0.3]: yaw 0 = shut, 100 = open. Walls are cutaways.
"""
import math

import bpy

import neon_kit as N
import proplib
import sets as S
import sets_school as K
from sets import Batch, cutaway, plane

CX0, CX1, CY0, CY1, CH = -12.0, -4.0, -10.0, -3.0, 9.0
DX0, DX1 = -10.0, -6.0


def cage():
    st = N.m("kt_steel", "#8f8aa8", 0.3, spec=0.7)
    gold = N.m("kt_gold", "#d99a1c", 0.3, spec=0.8)
    B = Batch("kt_cage")
    cx, cy = (CX0 + CX1) / 2, (CY0 + CY1) / 2
    B.box((cx, cy, 0.15), (CX1 - CX0 + 0.6, CY1 - CY0 + 0.6, 0.3), N.m("kt_cbase", "#2a2440", 0.4))
    B.box((cx, cy, CH + 0.15), (CX1 - CX0 + 0.6, CY1 - CY0 + 0.6, 0.3), st)
    B.box((cx, cy, CH + 0.6), (5.0, 4.0, 0.6), st)
    B.box((cx, cy, CH + 1.2), (0.6, 0.6, 0.9), gold)
    for z in (0.5, 2.5):
        B.box((cx, CY0, z), (CX1 - CX0, 0.26, 0.26), st)
        for x in (CX0, CX1):
            B.box((x, cy, z), (0.26, CY1 - CY0, 0.26), st)
        for (a, b) in ((CX0, DX0), (DX1, CX1)):
            B.box(((a + b) / 2, CY1, z), (b - a, 0.26, 0.26), st)
    B.box((cx, CY1, 8.15), (CX1 - CX0, 0.3, 0.3), st)
    x = CX0
    while x <= CX1 + 0.01:
        B.box((x, CY0, CH / 2), (0.22, 0.22, CH), st)
        if x <= DX0 + 0.01 or x >= DX1 - 0.01:
            B.box((x, CY1, CH / 2), (0.22, 0.22, CH), st)
        else:
            B.box((x, CY1, 8.6), (0.22, 0.22, 0.9), st)
        x += 1.0
    y = CY0
    while y <= CY1 + 0.01:
        for x in (CX0, CX1):
            B.box((x, y, CH / 2), (0.22, 0.22, CH), st)
        y += 1.0
    B.build()
    S.point((cx, cy, 8.0), "#ffd0a0", 420.0, 1.0)


def build(rng, lk):
    X, Y0, Y1, H = 18.0, -14.0, 30.0, 15.0
    plane("kt_floor", -X, Y0, X, Y1, 0.0, N.m("kt_floor", "#171029", 0.14, spec=0.8))
    F = Batch("kt_inlay")
    gold = N.em("kt_inlay", "#ffb42a", 1.5)
    for x in range(-16, 17, 8):
        F.box((x, (Y0 + Y1) / 2, 0.02), (0.12, Y1 - Y0, 0.02), gold)
    for y in (-10.0, -2.0, 6.0, 14.0, 22.0):
        F.box((0, y, 0.02), (2 * X, 0.12, 0.02), gold)
    F.build(shadows=False)
    fr = N.m("kt_frame", "#1d1530", 0.35, spec=0.6)
    neon = N.em("kt_neon", N.NEON["purple"], 5.0)

    def glass_wall(name, c, size, p, n):
        """Mullions, rails and neon edges only: the city shows straight through."""
        B = Batch(name)
        horiz = size[0] > size[1]
        L = size[0] if horiz else size[1]
        for z, h in ((0.4, 0.8), (H - 0.5, 1.0), (H * 0.55, 0.25)):
            B.box((c[0], c[1], z), (size[0], size[1], h), fr)
        k = int(L // 6)
        for i in range(k + 1):
            o = -L / 2 + i * L / k
            B.box((c[0] + (o if horiz else 0), c[1] + (0 if horiz else o), H / 2), (0.45, 0.45, H), fr)
        inn = 0.3
        B.box((c[0] + n[0] * inn, c[1] + n[1] * inn, 0.95), (L if horiz else 0.12, 0.12 if horiz else L, 0.14), neon)
        B.box((c[0] + n[0] * inn, c[1] + n[1] * inn, H - 1.2), (L if horiz else 0.12, 0.12 if horiz else L, 0.14), neon)
        cutaway(B.build(), p, n)

    glass_wall("kt_back", (0, Y0), (2 * X, 0.5), (0, Y0, 0), (0, 1, 0))
    glass_wall("kt_front", (0, Y1), (2 * X, 0.5), (0, Y1, 0), (0, -1, 0))
    glass_wall("kt_left", (-X, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (-X, 0, 0), (1, 0, 0))
    glass_wall("kt_right", (X, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X, 0, 0), (-1, 0, 0))
    C = Batch("kt_ceiling")
    C.box((0, (Y0 + Y1) / 2, H + 0.2), (2 * X, Y1 - Y0 + 1, 0.4), N.m("kt_ceil", "#120c22", 0.6))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    # the stolen keys, hanging at different heights near the glass
    P = Batch("kt_strings")
    for i in range(30):
        x, y = rng.uniform(-16, 16), rng.uniform(-13, -4) if i % 3 else rng.uniform(4, 11)
        if CX0 - 1 < x < CX1 + 1 and CY0 - 1 < y < CY1 + 2:
            continue
        z, sc = rng.uniform(8.6, 12.0), rng.uniform(0.7, 1.1)
        r = proplib.build("key_gold")
        r.location, r.scale = (x, y, z), (sc, sc, sc)
        r.rotation_euler = (0, 0, math.radians(rng.uniform(-50, 50)))
        P.box((x, y, (z + 1.9 * sc + H) / 2), (0.05, 0.05, H - z - 1.9 * sc), fr)
    P.build(shadows=False)
    cage()
    # the city below and around
    B, W = Batch("kt_out"), Batch("kt_outw")
    crowns = [N.NEON["pink"], N.NEON["cyan"], N.NEON["amber"], None]
    for ring, (d, hmin, hmax) in enumerate(((44, -14, 9), (78, -6, 26), (120, 4, 44))):
        for i in range(13):
            u = -d * 1.2 + i * d * 0.2
            for (x, y, f) in ((u, -d, "+y"), (-d, u, "+x"), (d, u, "-x")):
                if f != "+y" and abs(y) > d:
                    continue
                top = rng.uniform(hmin, hmax)
                w = rng.uniform(9, 14)
                h = top + 90.0
                T, V = Batch("t"), Batch("v")
                N.tower(_Low(B), _Low(W), x, y + rng.uniform(-6, 6), w, w, h, rng, faces=(f,), lit=0.6 if ring < 2 else 0.45,
                        floor=3.4, col=2.8, crown=rng.choice(crowns))
    B.build()
    W.build(shadows=False)
    plane("kt_ground", -500, -500, 500, 500, -90.0, N.m("kt_ground", "#1a0f38", 0.6))
    K.area_light((2.0, 2.0, H - 0.6), (18.0, 14.0), 1300.0, "#d9c4ff", shadow=True)
    S.point((8.0, 6.0, 9.0), "#ffcf8f", 900.0, 2.0)
    S.point((-9.0, 5.0, 8.0), N.NEON["purple"], 900.0, 2.0)
    S.point((14.0, -8.0, 6.0), N.NEON["cyan"], 700.0, 2.0)
    for o in bpy.data.objects:                       # small coloured fills: no shadows (much faster without a GPU)
        if o.type == "LIGHT" and o.data.type == "POINT":
            o.data.use_shadow = False
            o.data.specular_factor = 0.0                 # no coloured blobs mirrored in the shiny floor


class _Low:
    """A batch whose boxes are shifted 90 studs down (the penthouse floor is z 0) and skipped far below the floor."""
    def __init__(self, b):
        self.b = b

    def box(self, c, size, m, **kw):
        z = c[2] - 90.0
        if z + size[2] / 2 > -45:
            self.b.box((c[0], c[1], z), size, m, **kw)
