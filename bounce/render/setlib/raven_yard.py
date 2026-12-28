"""The academy courtyard in the rain: gothic academy front with its great door (0, -29) and rose window, lamps, outer wall (saved set; metadata in raven_yard.json). Built for "Every Child Is Born With a Curse"."""
import math
import random

import curse_fx as FX
import neon_kit as N
import proplib
import raven_kit as R
import sets as S
import sets_school as K
from sets import Batch, plane

def build(rng, lk):
    rng = random.Random(5)
    R.ground(tint="#34304f")
    B, W = Batch("ry_b"), Batch("ry_w")
    st, dk, tr = R.stone("rk_wall"), N.m("rk_dark", "#17142a", 0.7), N.m("rk_rib", "#4a4468", 0.7)
    roof = N.m("rk_roof", "#1b1733", 0.5)
    glow, warm = N.em("rk_win_p", "#b26bff", 2.2), N.em("rk_win_a", "#ffb861", 1.9)
    B.box((0, -38, 15), (84, 16, 30), st)
    B.box((0, -35, 21), (22, 18, 42), st)
    B.cone((0, -35, 42), 17, 0, 24, roof, sides=4, rot=math.pi / 4)
    for sx in (-1, 1):
        for x, w, h, sp in ((14, 7, 52, 22), (42, 12, 44, 24), (28, 4, 34, 12)):
            B.box((sx * x, -31, h / 2), (w, w, h), st)
            B.box((sx * x, -31, h), (w * 1.15, w * 1.15, 1.2), dk)
            B.cone((sx * x, -31, h + 0.6), w * 0.78, 0, sp, roof, sides=4, rot=math.pi / 4)
            R.pointed_window(W, sx * x, -31 + w / 2 + 0.1, h * 0.72, w * 0.22, w * 0.7, glow)
        for x in (20, 24, 32, 36):
            for z in (8, 19):
                R.pointed_window(W, sx * x, -29.9, z, 2.0, 5.4, warm if (x // 4 + z) % 3 else glow)
    for k in range(43):
        B.box((-42 + k * 2, -30.4, 30.7), (1.1, 1.0, 1.5), dk)
    # the great door + steps drawn flat, rose window
    B.box((0, -25.8, 5.6), (10.4, 0.8, 11.2), tr)
    B.box((0, -25.4, 5.2), (8.0, 0.5, 10.4), N.m("ry_door", "#2a1a30", 0.5))
    W.box((0, -25.1, 5.2), (0.2, 0.1, 10.0), glow)
    for k in range(12):
        a = 2 * math.pi * k / 12
        W.box((3.0 * math.cos(a), -25.8, 21 + 3.0 * math.sin(a)), (1.35, 0.2, 1.35), glow if k % 2 else N.em("rk_rose", "#ff5fd2", 2.0))
    W.box((0, -25.8, 21), (2.4, 0.2, 2.4), warm)
    B.build()
    W.build(shadows=False)
    N.sign("RAVENWOOD ACADEMY", (0, -25.0, 13.0), 1.25, "#c084fc", panel="#120e20", emit=6.0)
    P = Batch("ry_path")
    for i in range(14):
        P.box((0, -24 + i * 3.2, 0.02), (9.0, 2.7, 0.04), N.m("rs_pave", "#4a4468", 0.35))
    P.build(shadows=False)
    H = Batch("ry_hedge")
    for sx in (-1, 1):
        H.box((sx * 34, -4, 1.4), (3, 38, 2.8), N.m("ry_hedge", "#1f3a34", 0.95))
        H.box((sx * 48, 4, 9), (4, 80, 18), st)
    H.build()
    F = Batch("ry_front")
    for sx in (-1, 1):
        F.box((sx * 30, 42, 6), (44, 3, 12), st)
    F.build()
    R.skyline(rng, [(-90, -190, -50), (-90, 50, 190), (-140, -240, 240)], hmin=60, hmax=140)
    R.skyline(rng, [(80, -170, 170)], faces=("-y",), hmin=45, hmax=110)
    for (x, y) in ((-12, -18), (12, -18), (-22, 2), (22, 2), (-14, 24), (14, 24)):
        R.lamp(x, y, light=1700 if y == -18 else 0)
    S.point((0, 9, 13), "#b9a8ff", 1700, 3.0)
