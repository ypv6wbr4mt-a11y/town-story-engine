"""academy_lab: the secret laboratory under the academy (saved set, In This Academy 2026-12-23).

x -24..24, y -36..28, 22 high: dark stone and black steel. Back wall: the round FINAL TEST vault door (centre z 9.5) with
blue and red light leaking out, two chained doors beside it. Left of screen (wall x 24): old photographs of students at
y PORTRAITS, 7 studs apart, centre z 7.5: their glowing eyes are PLAN PROPS "portrait_eyes" at (22.02, y, 8.3) yaw 90.
Right wall (x -24): ancient books and glass tubes. Floor: glowing symbols round (0, -8)."""
import math
import random

import academy_kit as A
import sets as S
import sets_school as K
from sets import Batch, cutaway, plane

PORTRAITS = (-24.0, -16.0, -8.0, 0.0, 8.0)
YEARS = ("1921", "1947", "1968", "1989", "2011")


def glyph(B, P, u, z, s, m, r):
    """A made-up rune: a few bars on a wall. P(a, z) -> 3D point."""
    pts = [(r.choice((-1, 0, 1)), r.choice((-1, 0, 1))) for _ in range(5)]
    for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
        d = math.hypot(a1 - a0, b1 - b0)
        if d < .1:
            continue
        nx, nz = -(b1 - b0) / d * .12, (a1 - a0) / d * .12
        A.poly(B, [P(u + s * (a0 + nx), z + s * (b0 + nz)), P(u + s * (a1 + nx), z + s * (b1 + nz)), P(u + s * (a1 - nx), z + s * (b1 - nz)), P(u + s * (a0 - nx), z + s * (b0 - nz))], m)


def build(rng, lk):
    X, Y0, Y1, H = 24.0, -36.0, 28.0, 22.0
    st = [A.M("lab%d" % i, c, .85) for i, c in enumerate(("#3d4470", "#353b63", "#474f7f", "#2f3458"))]
    steel, g = A.M("steel", "#22263e", .3, 0, .8, .5), A.gold(.12)
    blue, red = A.glow("#38a8ff", 1.6, "lblue"), A.glow("#ff4a2c", 1.6, "lred")
    r = random.Random(12)
    plane("lb_floor", -50, -60, 50, 50, 0, A.marble("labfloor", "#2b3056", "#454d86", .12, .16, 4.0, "#c4c8ee"))
    A.seal(0, -8, .03, 9.5, "#58b4ff", 8, (1.0, .84, .45), 1.3, "lb_seal")
    A.seal(0, -8, .05, 6.4, "#ff5a38", 4, (1.0,), 1.3, "lb_seal2")

    def blocks(B, at, axis, out, u0, u1):
        for z in range(0, int(H), 2):
            u = u0 - rng.uniform(0, 2)
            while u < u1:
                w = rng.uniform(3, 5.5)
                d = rng.uniform(.6, 1.0)
                c = (u + w / 2, at + out * (d / 2 - .5), z + 1) if axis == "x" else (at + out * (d / 2 - .5), u + w / 2, z + 1)
                B.box(c, (w * .985, d + .4, 1.96) if axis == "x" else (d + .4, w * .985, 1.96), rng.choice(st))
                u += w
    B = Batch("lb_back")
    n, cz, op = 40, 9.5, lk.get("open")
    if op:                                                                                   # the door has rolled away: a round hole,
        blocks(B, Y0, "x", 1, -24, -14)                                                      # a tunnel of light, stone figures inside
        blocks(B, Y0, "x", 1, 15.5, 24)
        for ix in range(-13, 13):
            for iz in range(0, 22):
                if math.hypot(ix * 1.2 + .6, iz + .5 - cz) > 7.7:
                    B.box((ix * 1.2 + .6, Y0 + .3, iz + .5), (1.19, 1.4, .98), st[(ix // 3 + iz // 2) % 4])
        tun = A.M("lab_tun", "#39426f", .8, .1)
        for i in range(16):
            a0, a1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
            p = [(7.9 * math.cos(a), cz + 7.9 * math.sin(a)) for a in (a0, a1)]
            A.poly(B, [(p[0][0], Y0 + .8, p[0][1]), (p[1][0], Y0 + .8, p[1][1]), (p[1][0], Y0 - 22, p[1][1]), (p[0][0], Y0 - 22, p[0][1])], tun)
        A.poly(B, [(9, Y0 - 21.8, 0), (-9, Y0 - 21.8, 0), (-9, Y0 - 21.8, 19), (9, Y0 - 21.8, 19)], A.glow("#9cc2ff", 1.35, "labdeep"))
        B.box((0, Y0 - 11, 1.9), (9, 22, .6), st[0])
        rock = A.M("lab_rock", "#3b4266", .95)
        for x, y, h in ((-3.6, -5, 0), (3.6, -6, .9), (-1.2, -11, .1), (1.7, -14, 1.2)):       # four stone students in the light
            for c, s_ in (((x, Y0 + y, 5.3), (2, 1, 2)), ((x - 1.5, Y0 + y, 5.3 + h), (1, 1, 2)), ((x + 1.5, Y0 + y, 5.3), (1, 1, 2)), ((x, Y0 + y, 3.2), (2, 1, 2.2)), ((x, Y0 + y, 6.95), (1.25, 1.2, 1.25))):
                B.box(c, s_, rock)
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            A.poly(B, [(q * math.cos(a), Y0 + 1.25, cz + q * math.sin(a)) for q, a in ((7.3, a0), (9.3, a0), (9.3, a1), (7.3, a1))], g)
        S.point((0, Y0 + 3, 9), "#7fa8ff", 3200, 3.0).data.use_shadow = False
        S.point((0, Y0 - 10, 13), "#9fc0ff", 2600, 3.0).data.use_shadow = False
    else:
        blocks(B, Y0, "x", 1, -24, 24)
    PB = lambda a, z, d=0.0: (a, Y0 + 1.0 + d, z)
    for r0, r1, d, m in (() if op else ((0, 7.0, .7, steel), (7.0, 8.4, 1.1, g), (4.6, 5.0, .85, blue), (2.2, 2.6, .9, red), (0, 1.5, 1.2, g))):
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            A.poly(B, [PB(q * math.cos(a), cz + q * math.sin(a), d) for q, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))][(1 if r0 == 0 else 0):], m)
    for i in range(0 if op else 12):
        a = 2 * math.pi * i / 12
        B.box((7.7 * math.cos(a), Y0 + 2.2, cz + 7.7 * math.sin(a)), (.8, .5, .8), steel)
        a += .26
        A.poly(B, [PB(q * math.cos(a + w), cz + q * math.sin(a + w), .8) for q, w in ((5.2, -.03), (6.8, -.03), (6.8, .03), (5.2, .03))], blue if i % 2 else red)
    for zz, m in () if op else ((1, blue), (-1, red)):                                                     # light leaking along the seam
        A.poly(B, [PB(-.12, cz + zz * 1.6, .86), PB(.12, cz + zz * 1.6, .86), PB(.12, cz + zz * 6.9, .86), PB(-.12, cz + zz * 6.9, .86)], m)
    for s in (-1, 1):                                                                        # the chained doors
        x = s * 16.5
        B.box((x, Y0 + .9, 5), (7, .7, 10), steel)
        B.box((x, Y0 + 1.2, 10.2), (7.8, .9, .8), g)
        for q in (-3.7, 3.7):
            B.box((x + q, Y0 + 1.2, 5), (.7, .9, 10.4), g)
        for k in range(9):
            for t in (-1, 1):
                B.box((x - 3 + k * .75, Y0 + 1.6, 5 + t * (-2.6 + k * .65)), (.65, .25, .4), A.M("chain", "#a9b0cc", .3, .05, .8, .5), 0)
        B.box((x, Y0 + 1.9, 5), (1.7, .7, 1.5), g)
        B.box((x, Y0 + 2.3, 4.9), (.3, .1, .6), A.M("eye", "#111111", .6))
        glyph(B, lambda a, z: (a, Y0 + 1.35, z), x - 1.6, 8.2, .8, blue if s > 0 else red, r)
        glyph(B, lambda a, z: (a, Y0 + 1.35, z), x + 1.6, 8.2, .8, red if s > 0 else blue, r)
    obs = B.build()
    tx = K.text("FINAL TEST", (0, Y0 + 1.7, 19.0), 2.5, "#ffd24a", emit=2.2)
    cutaway(obs + [tx], (0, Y0, 0), (0, 1, 0), margin=1.4)
    # the wall of old photographs
    W = Batch("lb_photos")
    blocks(W, X, "y", -1, Y0, Y1)
    sep, dark, skin = A.M("sepia", "#d9b67c", .9, .4), A.M("sep_d", "#4a3420", .9, .02), A.M("sep_s", "#f0d2a0", .9, .4)
    txt = []
    for i, y in enumerate(PORTRAITS):
        b = lambda dy, d, z, sy, sd, sz, m: W.box((X - 1.0 - d, y + dy, z), (sd, sy, sz), m)
        b(0, .15, 7.6, 6.2, .5, 7.8, g)
        b(0, .42, 7.6, 5.2, .1, 6.8, sep)
        b(0, .55, 5.4, 3.6, .3, 2.3, dark)                                                   # shoulders in the old uniform
        b(0, .72, 5.9, .9, .1, 1.3, A.M("sep_w", "#efe0bd", .9, .1))
        b(0, .8, 5.7, .3, .08, 1.0, dark)
        b(0, .6, 8.0, 2.1, .4, 2.3, skin)
        b(0, .66, 9.35, 2.5, .5, .8, A.M("sep_h", ("#2a1c10", "#5e4426")[i % 2], .9))
        for q in (-1.15, 1.15):
            b(q, .6, 8.6 - (i % 2) * .5, .35, .45, 1.6 + (i % 2), A.M("sep_h", ("#2a1c10", "#5e4426")[i % 2], .9))
        b(0, .83, 7.35, .8, .05, .12, dark)
        for q in (-.5, .5):
            b(q, .82, 8.3, .24, .04, .36, dark)
        b(0, .5, 3.0, 3.4, .3, 1.0, g)
        txt.append(K.text(YEARS[i], (X - 1.75, y, 2.98), .95, "#1c1206", rot=(math.radians(90), 0, math.radians(-90))))
        for q in (-3.7,):
            W.cone((X - 1.8, y + q - .3, 7), .15, .4, .7, g, 6)
            W.cone((X - 1.8, y + q - .3, 7.7), .42, .05, 1.2, A.glow("#ffb45a", 1.7, "candle"), 6)
    cutaway(W.build() + txt, (X, 0, 0), (-1, 0, 0), margin=1.4)
    L = Batch("lb_right")
    blocks(L, -X, "y", 1, Y0, Y1)
    for y in (-28, -10, 8):
        A.bookcase(L, rng, y, 8, 0, 14, -X + 1.0, "y", 1, 1.8, A.M("wood_d", "#33190f", .7))
    cutaway(L.build(), (-X, 0, 0), (1, 0, 0), margin=1.4)
    # tubes of captured energy, a desk of ancient books, pillars with symbols
    D = Batch("lb_things")
    for i, (x, y) in enumerate(((-15.5, -19), (-15.5, -1), (-13, -30), (13, -30))):
        c = blue if i % 2 else red
        D.cone((x, y, 0), 2.4, 2.2, 1.4, steel, 14)
        D.cone((x, y, 1.4), 1.5, 1.5, 8, c, 12)
        for k in range(4):
            a = math.pi / 2 * k + .78
            D.box((x + 1.9 * math.cos(a), y + 1.9 * math.sin(a), 5.4), (.35, .35, 8), g)
        D.cone((x, y, 9.4), 2.2, 2.4, 1.4, steel, 14)
        D.cone((x, y, 10.8), .7, .7, 11, steel, 8)
    D.box((-6.5, -20, 3.1), (7, 3.6, .5), A.M("wood", "#5a2f1c", .55))
    for q in (-3, 3):
        D.box((-6.5 + q, -20, 1.5), (.7, 3.2, 3), A.M("wood_d", "#33190f", .7))
    for i in range(9):
        D.box((-9.2 + (i % 5) * 1.3, -20.4 + (i // 5) * 1.1, 3.55 + .32 * (i % 3 == 0)), (1.15, .85, .34), A.M("bk", ("#8c2f2a", "#5b2a63", "#7a4526", "#b98a34", "#2e5a4a")[i % 5], .8), 17 * i)
    for t in (-1, 1):
        D.box((-5 + t * .72, -19.2, 3.55), (1.4, 1.9, .16), A.M("page", "#f3e4bf", .9, .15), 0)
    for s in (-1, 1):
        for y in (-22, 2, 22):
            D.box((s * 18.5, y, H / 2), (2.2, 2.2, H), st[2])
            for z in (1, H - 1):
                D.box((s * 18.5, y, z), (2.9, 2.9, 1), g)
            for z in (5, 8.5, 12):
                glyph(D, lambda a, q, s=s, y=y: (s * 18.5 + a, y + 1.15, q), 0, z, .8, blue if (z + y) % 2 else red, r)
                glyph(D, lambda a, q, s=s, y=y: (s * 17.35, y + a, q), 0, z, .8, red if (z + y) % 2 else blue, r)
    D.build()
    C = Batch("lb_ceil")
    C.box((0, -4, H + .5), (52, 68, 1), st[3])
    for y in range(-30, 28, 10):
        C.box((0, y, H - .5), (50, 1.6, 1.4), steel)
    for x in (-8, 8):
        C.cone((x, -6, H - 1.6), .8, .8, 1.6, steel, 8)
    cutaway(C.build(), (0, 0, H - 1), (0, 0, -1))
    F = Batch("lb_front")
    blocks(F, Y1, "x", -1, -24, 24)
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0), margin=1.4)
    S.point((0, 12, 12), "#e6e9ff", 2600, 4.0)
    S.point((-6, -30, 9), "#4aa8ff", 1500, 2.0).data.use_shadow = False
    S.point((6, -30, 9), "#ff5a3a", 1300, 2.0).data.use_shadow = False
    for y in (-20, -4, 8):
        S.point((15.5, y, 8), "#ffc98a", 520, 2.0).data.use_shadow = False
    S.point((-14, -8, 9), "#7a7cff", 900, 2.0).data.use_shadow = False
