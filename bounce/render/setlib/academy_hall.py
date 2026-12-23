"""academy_hall: the grand marble hall (saved set, In This Academy 2026-12-23).

x -30..30, y -58..46, 36 high. Polished checker marble with a gold seal at (0, 0) (radius 9), columns at x +-19 every 13
studs, giant arched windows with sunset light in both side walls, balconies full of students above them (z 15), the grand
staircase at the back (first step y -32, landing y -46, two flights up to the balconies), a stained-glass wheel window
over it, crystal chandeliers as PLAN PROPS (ac_chandelier / ac_chandelier_off, hang them at z 34). Walls and ceiling are
cutaways. The power machine (prop "power_machine") stands at (0, -8).
"""
import math
import random

import academy_kit as A
import sets as S
import sets_school as K
from sets import Batch, cutaway, plane


def build(rng, lk):
    X, Y0, Y1, H = 30.0, -58.0, 46.0, 36.0
    mb, g, wall = A.marble(), A.gold(), A.marble("hallwall", "#fbf3e4", "#f0e4ca", .06, .5)
    plane("ah_floor", -60, -80, 60, 70, 0.0, A.marble("hallfloor", "#fdf8ee", "#e4d6bb", .11, .12, 5.0, "#e6cfa0"))
    A.seal(0, 0, .02, 9.0)
    F = Batch("ah_carpet")
    F.box((0, -23, .03), (8.0, 20, .05), A.M("carpet", "#8f1730", .9))
    for s in (-1, 1):
        F.box((s * 3.8, -23, .04), (.35, 20, .05), g)
    F.build(shadows=False)

    def side(s):
        B = Batch("ah_side%d" % s)
        B.box((s * (X + .5), -6, H / 2), (1, 106, H), wall)
        for z, h in ((.8, 1.6), (14.4, .8), (H - 1, 2.0)):
            B.box((s * (X - .1), -6, z), (.8, 106, h), g if h < 1.5 else mb)
        for y in range(-51, 46, 13):
            A.arch_window(B, y, 7.2, 2.4, 11.6, s * X, "y", -s, glass=A.glow(lk.get("win", "#ffd9a0"), 1.25 if not lk.get("win") else .8, "hwin"), bars=3)
            A.arch_window(B, y, 7.2, 17.5, 15.5, s * X, "y", -s, glass=A.glow(lk.get("win", "#ffcf8e"), 1.25 if not lk.get("win") else .8, "hwin2"), bars=3)
        cutaway(B.build(), (s * X, 0, 0), (-s, 0, 0), margin=1.2)
        # balcony with students, columns, banners
        C = Batch("ah_balc%d" % s)
        r = random.Random(20 + s)
        C.box((s * (X - 5.2), -6, 14.4), (10.4, 104, 1.2), mb)
        C.box((s * (X - 10.3), -6, 14.4), (.5, 104, 1.5), g)
        C.box((s * (X - 10.2), -6, 18.0), (.5, 104, .4), g)
        for i in range(52):
            C.cone((s * (X - 10.2), -57 + 2 * i, 15.0), .2, .2, 2.9, g, 6)
        for i in range(20):
            lk.get("nobody") or A.mini(C, s * (X - 8.3 + r.uniform(-.2, .8)), -54 + 5 * i + r.uniform(-1.2, 1.2), 15.0, s * 90 + r.uniform(-20, 20), r)
        cutaway(C.build(), (s * (X - 11), 0, 0), (-s, 0, 0), margin=1.2)
        D = Batch("ah_cols%d" % s)
        for y in range(-44, 45, 13):
            A.column(D, s * 19.4, y, H, 1.35, mb)
            D.box((s * 17.7, y, 24), (.12, 3.0, 9), A.M("banner", "#1c1f45", .85))
            D.box((s * 17.62, y, 24), (.1, 1.6, 2.4), g, 0)
            D.box((s * 17.68, y, 19.3), (.16, 3.2, .4), g)
        cutaway(D.build(), (s * 18, 0, 0), (-s, 0, 0), margin=1.8)
    side(1)
    side(-1)
    B = Batch("ah_back")
    B.box((0, Y0 - .5, H / 2), (62, 1, H), wall)
    for z, h in ((.8, 1.6), (H - 1, 2.0)):
        B.box((0, Y0 + .1, z), (62, .8, h), mb)
    for x in (-23, 23):
        A.arch_window(B, x, 8, 17, 16, Y0, "x", 1, glass=A.glow(lk.get("win", "#ffcf8e"), 1.25 if not lk.get("win") else .8, "hwin2"))
    # the wheel window: stained glass in gold
    cz, R = 24.5, 9.0
    cols = ("#ffb63d", "#ff6d4a", "#4aa8ff", "#7a5cff", "#ffe08a", "#38c6d9")
    for ring, (r0, r1, n) in enumerate(((1.6, 4.6, 12), (5.0, R, 24))):
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + .06) / n, 2 * math.pi * (i + .94) / n
            A.poly(B, [(r * math.cos(a), Y0 + .3, cz + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))], A.glow(cols[(i + ring * 2) % 6], .45 if lk.get("win") else 1.2, "glass"))
    A.poly(B, [(1.4 * math.cos(2 * math.pi * i / 16), Y0 + .35, cz + 1.4 * math.sin(2 * math.pi * i / 16)) for i in range(16)], A.glow("#ffffff", 1.3, "glass"))
    for i in range(40):
        a = 2 * math.pi * i / 40
        for r, t in ((R + .4, 1.0), (4.8, .4)):
            A.poly(B, [(q * math.cos(b), Y0 + .5, cz + q * math.sin(b)) for q, b in ((r - t / 2, a), (r + t / 2, a), (r + t / 2, a + .158), (r - t / 2, a + .158))], g)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0), margin=1.2)
    St = Batch("ah_stairs")
    for i in range(14):
        z, y = .5 * (i + 1), -32 - i * 1.0
        w = 24 - .45 * i
        St.box((0, y - 7, z / 2), (w, 14, z), mb)
        St.box((0, y + .02, z - .07), (w, .12, .14), g)
        St.box((0, y - .5, z + .03), (7, 1.05, .06), A.M("carpet", "#8f1730", .9))
    St.box((0, -52, 7.02), (40, 12, .1), mb)
    for s in (-1, 1):
        for i in range(15):
            St.box((s * (9.5 + i * 1.1), -52, 7 + .27 * (i + 1)), (1.15, 10, .54 * (i + 1)), mb)
        for i in range(15):                                                                  # sweeping gold banister
            x, y, z = s * (12.3 - .22 * i), -31.5 - i * 1.0, .5 * i
            St.cone((x, y, z), .16, .16, 3.4, g, 6)
            St.box((x, y - .5, z + 3.6), (.6, 1.3, .5), g, 0)
        St.box((s * 12.6, -31, 2.4), (2.2, 2.2, 4.8), mb)
        St.box((s * 12.6, -31, 5), (2.7, 2.7, .5), g)
        St.cone((s * 12.6, -31, 5.2), .5, 1.1, 1.0, g, 8)
        St.cone((s * 12.6, -31, 6.2), 1.1, .5, 1.6, A.glow("#fff0c4", 1.8, "orb"), 8)
    r = random.Random(3)
    for x, y, z in ((-8, -37, 2.9), (-6.5, -41, 5), (7.5, -38, 3.4), (8.2, -43, 6), (-5, -47, 7.1), (4.5, -47, 7.1), (-9, -48, 7.1), (9.5, -48, 7.1)):
        lk.get("nobody") or A.mini(St, x, y, z, r.uniform(-20, 20), r)
    St.build()
    W = Batch("ah_front")
    W.box((0, Y1 + .5, H / 2), (62, 1, H), wall)
    A.arch_window(W, 0, 14, .5, 24, Y1, "x", -1, glass=A.glow(lk.get("win", "#ffcf8e"), 1.2 if not lk.get("win") else .8, "hwin2"), bars=4)
    for x in (-21, 21):
        A.arch_window(W, x, 8, 3, 26, Y1, "x", -1, glass=A.glow(lk.get("win", "#ffcf8e"), 1.2 if not lk.get("win") else .8, "hwin2"))
    cutaway(W.build(), (0, Y1, 0), (0, -1, 0), margin=1.2)
    T = Batch("ah_ceil")
    T.box((0, -6, H + .5), (64, 108, 1), A.M("ceil", "#efe2c8", .7))
    for y in range(-51, 46, 13):
        T.box((0, y, H - .3), (62, 1.6, 1.4), mb)
        T.box((0, y, H - 1.05), (62, .5, .2), g)
    for x in (-10, 10):
        T.box((x, -6, H - .3), (1.6, 106, 1.2), mb)
    cutaway(T.build(), (0, 0, H - 1), (0, 0, -1))
    n = lk.get("lights", 1.0)
    for s in (-1, 1):                                                                        # sunset pouring in + soft faces
        for y in (-30, 4, 34):
            S.point((s * 21, y, 11), "#ffc98a", 1500 * n, 3.0).data.use_shadow = False
    for y in (-26, 0, 24):
        S.point((0, y, 23), "#ffe8c0", 3000 * n, 2.0)
    S.point((0, 17, 8), "#fff2de", 2600 * n, 4.0).data.use_shadow = False
    S.point((0, -50, 16), "#ffd9a0", 2200 * n, 3.0).data.use_shadow = False
