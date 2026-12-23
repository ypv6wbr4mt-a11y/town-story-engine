"""academy_vault: the hidden chamber behind the FINAL TEST door (saved set, In This Academy part 2, 2026-12-23).

x -26..26, y -34..32, 28 high: dark blue stone, gold columns, tall glowing niches (blue on screen left, red on screen right,
both on the back wall). A round gold seal on the floor at (0, -4) radius 10. The heart is the PLAN PROP "twin_crystal" at
(0, -25, 0). Front wall (y 32): the round doorway back to the laboratory, a dark tunnel with rings of light."""
import math

import academy_kit as A
import sets as S
from sets import Batch, cutaway, plane


def build(rng, lk):
    X, Y0, Y1, H = 26.0, -34.0, 32.0, 28.0
    st = [A.M("vault%d" % i, c, .85) for i, c in enumerate(("#444c7e", "#3a4170", "#515a8e", "#333a64"))]
    g, steel = A.gold(.14), A.M("steel", "#22263e", .3, 0, .8, .5)
    blue, red = A.glow("#38a8ff", 1.35, "vblue"), A.glow("#ff4a2c", 1.35, "vred")
    plane("vt_floor", -50, -60, 50, 60, 0, A.marble("vaultfloor", "#2d3260", "#4c5594", .12, .14, 5.0, "#363c70"))
    A.seal(0, -4, .03, 10.5, "#ffcf5a", 8, (1.0, .86, .5), 1.0, "vt_seal")

    def blocks(B, at, axis, out, u0, u1, hole=None):
        for z in range(0, int(H), 2):
            u = u0
            while u < u1 - .1:
                w = min(rng.uniform(3, 5.5), u1 - u) if not hole else min(1.5, u1 - u)
                d = rng.uniform(.5, .9)
                if not hole or math.hypot(u + w / 2 - hole[0], z + 1 - hole[1]) > hole[2]:
                    c = (u + w / 2, at + out * (d / 2 - .5), z + 1) if axis == "x" else (at + out * (d / 2 - .5), u + w / 2, z + 1)
                    B.box(c, (w * .985, d + .4, 1.96) if axis == "x" else (d + .4, w * .985, 1.96), rng.choice(st))
                u += w

    def niche(B, u, at, axis, out, m, z0=2.0, h=15.0, w=3.0):
        A.arch_window(B, u, w, z0, h, at + out * .75, axis, out, glass=m, bars=2)
    B = Batch("vt_back")
    blocks(B, Y0, "x", 1, -X, X)
    for x, m in ((-19, red), (-9.5, red), (9.5, blue), (19, blue)):
        niche(B, x, Y0, "x", 1, m)
    B.box((0, Y0 + .7, H - 2), (52, 1.0, .8), g)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0), margin=1.2)
    for s, m in ((1, blue), (-1, red)):
        W = Batch("vt_side%d" % s)
        blocks(W, s * X, "y", -s, Y0, Y1)
        for y in (-23, -9, 5, 19):
            niche(W, y, s * X, "y", -s, m)
        W.box((s * (X - .7), -1, H - 2), (1.0, 66, .8), g)
        cutaway(W.build(), (s * X, 0, 0), (-s, 0, 0), margin=1.2)
        C = Batch("vt_cols%d" % s)
        for y in (-30, -16, -2, 12, 26):
            A.column(C, s * 21, y, H, 1.1, st[2])
        cutaway(C.build(), (s * 20, 0, 0), (-s, 0, 0), margin=1.4)
    F = Batch("vt_front")
    cz, R = 9.5, 7.6
    blocks(F, Y1, "x", -1, -X, X, (0, cz, R + .6))
    for i in range(40):
        a0, a1 = 2 * math.pi * i / 40, 2 * math.pi * (i + 1) / 40
        A.poly(F, [(q * math.cos(a), Y1 - 1.0, cz + q * math.sin(a)) for q, a in ((R - .2, a0), (R + 2.2, a0), (R + 2.2, a1), (R - .2, a1))], g)
    # a long dark tunnel: rings of light, smaller and smaller
    for k, (r, c, lum) in enumerate(((13, "#141d52", .8), (7.0, "#3f62e0", .9), (6.7, "#121a4a", .8), (5.0, "#4f7af0", .95), (4.75, "#101743", .8), (3.3, "#6b98ff", 1.0), (3.1, "#0e1439", .8))):
        y = Y1 + 1 - .02 * k
        A.poly(F, [(r * math.cos(i * math.pi / 24), y, 9.5 + r * math.sin(i * math.pi / 24)) for i in range(48)], A.glow(c, lum, "vdoor%d" % k))
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0), margin=1.4)
    T = Batch("vt_ceil")
    T.box((0, -1, H + .5), (56, 70, 1), st[3])
    for y in range(-30, 32, 10):
        T.box((0, y, H - .5), (52, 1.6, 1.4), steel)
        T.box((0, y, H - 1.25), (52, .5, .2), g)
    cutaway(T.build(), (0, 0, H - 1), (0, 0, -1))
    S.point((0, 14, 13), "#e6e9ff", 3400, 4.0)
    for s, c in ((1, "#4aa8ff"), (-1, "#ff5a3a")):
        for y in (-22, 0, 18):
            S.point((s * 17, y, 9), c, 1300, 2.5).data.use_shadow = False
    S.point((0, -20, 14), "#d9c8ff", 1800, 3.0).data.use_shadow = False
