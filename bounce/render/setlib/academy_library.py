"""academy_library: two storeys of books, and the secret passage (saved set, In This Academy 2026-12-23).

x -24..24, y -24..30, 26 high. The middle bookcase of the back wall is the PLAN PROP "secret_shelf" (8.6 wide, 13 high) at
(0, -24, 0): path it back to y -26.6, then sideways to x 9.4, and the glowing stairway behind it (y -26..-50, going down)
shows. Stage x -12..12, y -20..20. Walls and ceiling are cutaways."""
import math

import academy_kit as A
import sets as S
from sets import Batch, cutaway, plane


def build(rng, lk):
    X, Y0, Y1, H = 24.0, -24.0, 30.0, 27.0
    g, wood, wd = A.gold(), A.M("wood", "#5a2f1c", .45), A.M("wood_d", "#33190f", .7)
    F = Batch("al_floor")
    par = [A.M("par%d" % i, c, .3) for i, c in enumerate(("#8a5230", "#7b4727", "#97603a"))]
    for i in range(24):
        for j in range(9):
            F.box((-23 + 2 * i, -21 + 6 * j + (3 if i % 2 else 0), -.1), (1.97, 5.96, .2), par[(i * 7 + j * 3) % 3])
    F.box((0, -3, .02), (13, 30, .06), A.M("rug", "#1c2f5e", .95))
    F.box((0, -3, .04), (11.4, 28.4, .06), A.M("rug_g", "#c79a3a", .9))
    F.box((0, -3, .06), (10.8, 27.8, .06), A.M("rug2", "#7c1c33", .95))
    F.build(shadows=False)
    for q in ((-60, -25, 60, 60), (-60, -60, -10, -24), (10, -60, 60, -24)):                  # dark floor under everything: no gaps
        plane("al_under", *q, -.21, wd)
    A.seal(0, -3, .1, 4.4, "#e8b53a", em=.3, name="al_seal")

    def fill(B, us, at, axis, out):
        for u in us:
            A.bookcase(B, rng, u, 8.4, 0, 12.6, at, axis, out)
            A.bookcase(B, rng, u, 8.4, 14.6, 10.6, at, axis, out)

    def gallery(B, at, axis, out, L, c):
        bx = (lambda a, d, z, sa, sd, sz, m: B.box((a, at + out * d, z) if axis == "x" else (at + out * d, a, z), (sa, sd, sz) if axis == "x" else (sd, sa, sz), m))
        bx(c, 2.4, 13.6, L, 4.8, .7, wood)
        bx(c, 4.8, 13.6, L, .3, .9, g)
        bx(c, 4.7, 17.0, L, .3, .3, g)
        for i in range(int(L / 1.6)):
            bx(c - L / 2 + 1.6 * i + .8, 4.7, 15.4, .18, .18, 3.0, g)
    B = Batch("al_back")
    fill(B, (-17.6, -8.9, 8.9, 17.6), Y0, "x", 1)
    A.bookcase(B, rng, 0, 8.4, 14.6, 10.6, Y0, "x", 1)
    for x, w in ((-14.4, 20), (14.4, 20)):
        B.box((x, Y0 - .4, 13), (w, .8, 27), wd)
    B.box((0, Y0 - .4, 20), (10, .8, 14), wd)
    gallery(B, Y0, "x", 1, 48, 0)
    for s in (-1, 1):
        B.box((s * 4.5, Y0 + .9, 6.6), (.7, 2.0, 13.2), g)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0), margin=1.0)
    for s in (-1, 1):
        W = Batch("al_side%d" % s)
        fill(W, (-19.5, -10.9, -2.3, 14.9, 23.5), s * X, "y", -s)
        W.box((s * (X + .4), 3, 13), (.8, 56, 27), wd)
        A.arch_window(W, 6.3, 7, 2, 22, s * X, "y", -s, glass=A.glow("#ffcf8e", 1.2, "hwin2"))
        gallery(W, s * X, "y", -s, 54, 3)
        for i in range(14):                                                                  # rolling ladder
            W.box((s * (X - 2.6 - (i * -.12)), -14, .9 * i + .6), (.16, 1.8, .16), g)
        cutaway(W.build(), (s * X, 0, 0), (-s, 0, 0), margin=1.0)
    C = Batch("al_ceil")
    C.box((0, 3, H + .1), (52, 58, 1.4), A.M("ceilw", "#4a2a1c", .7))
    for x in range(-18, 19, 9):
        C.box((x, 3, H - .3), (1, 56, 1), wood)
        C.box((x, 3, H - .85), (.4, 56, .15), g)
    cutaway(C.build(), (0, 0, H - .8), (0, 0, -1))
    D = Batch("al_desks")
    for s in (-1, 1):
        for y in (-12, 9):
            D.box((s * 13.6, y, 3.0), (4.6, 7, .4), wood)
            D.box((s * 13.6, y, 1.5), (3.6, 5.6, 2.6), wd)
            D.box((s * 13.6, y, 3.24), (4.8, 7.2, .1), g)
            for i in range(4):
                D.box((s * 13.6 + (i % 2) * 1.2 - .6, y - 2 + i * 1.2, 3.45 + .0 * i), (1.2, .9, .35), A.M("bk", ("#8c2f2a", "#2e5a4a", "#2f3f7a", "#b98a34")[i], .7), 20 * i)
            D.cone((s * 13.6, y + 2.6, 3.2), .4, .15, 1.6, g, 8)
            D.cone((s * 13.6, y + 2.6, 4.6), 1.0, .5, .8, A.glow("#7de0a0", 1.2, "blamp"), 10)
    D.build()
    # the secret stairway
    T = Batch("al_tunnel")
    st, sd = A.M("tstone", "#4b5280", .9), A.M("tstone2", "#3a4068", .95)
    T.box((0, -28.2, -.3), (18, 8, .6), sd)
    for i in range(16):
        T.box((0, -32.8 - 1.2 * i, -.5 - .7 * i), (8.6, 1.25, .8), st if i % 2 else sd)
        T.box((0, -32.25 - 1.2 * i, -.08 - .7 * i), (8.6, .12, .1), A.glow("#4fb7ff", 1.3, "tstep"))
    for s in (-1, 1):
        for i in range(9):
            for z in range(-6, 8):
                T.box((s * 4.9, -31 - 2.6 * i, 1 + 1.7 * z - .0), (1.2 + rng.uniform(0, .4), 2.55, 1.65), rng.choice((st, sd)))
        for i in range(4):
            T.cone((s * 4.0, -31.5 - 4.6 * i, 5.4 - 2.5 * i), .15, .4, .7, g, 6)
            T.cone((s * 4.0, -31.5 - 4.6 * i, 6.1 - 2.5 * i), .42, .05, 1.2, A.glow("#59c8ff", 1.8, "tfl"), 6)
    T.box((0, -40, 14.3), (12, 32, 1.2), sd)
    T.box((-11, -26.2, 7), (12, .3, 14), wd)
    for s in (-1, 1):
        T.box((s * 6.1, -42, 3), (.8, 24, 30), sd)                                           # solid rock behind the bricks: no sky
        T.box((s * 2.6, -52.2, -3), (.5, .4, 15), A.glow("#ff5a38" if s < 0 else "#4fb7ff", 1.7, "tgate%d" % s))
    T.box((0, -52.2, 4.7), (5.7, .4, .5), A.glow("#ffd24a", 1.4, "tgate"))
    T.box((0, -53, 0), (12, 1, 30), A.glow("#1d4b9a", .55, "tend"))
    T.build()
    S.point((0, -30, 8), "#58b9ff", 700, 1.0)
    S.point((0, -40, 3), "#3f9dff", 1100, 1.0).data.use_shadow = False
    for p, e in (((0, 14, 12), 2300), ((-13, -8, 9), 700), ((13, -8, 9), 700), ((0, -10, 20), 1500)):
        S.point(p, "#ffd9a6", e, 3.0)
