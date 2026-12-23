"""academy_front: the grounds of the luxury academy at sunset (saved set, In This Academy 2026-12-23).

Golden gates at y 40 (posts x +-9, sign arch), a marble avenue x -8..8 from y 40 to the castle door at y -86, the giant
fountain at (0, -34) (radius 11: the avenue goes round it), gardens both sides, the castle: front wall y -90, x -78..78,
60 high, golden domes to 120. Pool pavilion at x 100, sports field at x -110, student houses behind them. The camera
side (y 0..36) is clear. Built for drone shots: looks right from every side, also from above.
"""
import math
import random

import academy_kit as A
import sets as S
from sets import Batch, plane


def spire(B, x, y, r, h, roof, gold, wall, sides=12, win=True):
    B.cone((x, y, 0), r * 1.08, r, h, wall, sides)
    for z in (h * .33, h * .66, h - 1.5):
        B.cone((x, y, z), r * 1.09, r * 1.09, 1.1, gold, sides)
    B.cone((x, y, h), r * 1.25, r * 1.25, 1.6, gold, sides)
    B.cone((x, y, h + 1.6), r * 1.18, 0, roof, A.M("roof", "#2b3a78", .45, 0, .6), sides)
    B.cone((x, y, h + 1.6 + roof * .78), r * .3, 0, roof * .42, gold, 8)
    if win:
        g = A.glow("#ffd68a", 1.15, "win")
        for zz in range(8, int(h) - 8, 11):
            for a in range(0, 360, 60):
                q = math.radians(a + 90)
                B.box((x + math.cos(q) * r * 1.0, y + math.sin(q) * r * 1.0, zz + 3), (1.9, .9, 5.5), g, a)


def dome(B, x, y, z, r, m, gold, rows=6, sides=16):
    for i in range(rows):
        a0, a1 = math.pi / 2 * i / rows, math.pi / 2 * (i + 1) / rows
        B.cone((x, y, z + r * math.sin(a0)), r * math.cos(a0), max(0, r * math.cos(a1)) if i < rows - 1 else 0, r * (math.sin(a1) - math.sin(a0)), m, sides)
    B.cone((x, y, z + r), .9, .1, r * .7, gold, 8)


def fountain(B, x, y):
    mb, g, w = A.marble(), A.gold(), A.M("water", "#39b8ea", .06, .25, .9)
    white = A.glow("#dff6ff", 1.1, "spray")
    B.cone((x, y, 0), 12, 12, .5, mb, 24)
    for i in range(24):
        a = 2 * math.pi * i / 24
        B.box((x + 10.6 * math.cos(a), y + 10.6 * math.sin(a), 1.2), (1.0, 2.9, 2.0), mb, math.degrees(a))
        B.box((x + 10.6 * math.cos(a), y + 10.6 * math.sin(a), 2.3), (1.3, 3.0, .3), g, math.degrees(a))
    B.cone((x, y, .5), 10.2, 10.2, 1.0, w, 24)
    B.cone((x, y, 0), 1.8, 1.3, 6.5, mb, 12)
    B.cone((x, y, 5.6), 1.4, 5.6, 1.4, mb, 20)
    B.cone((x, y, 7.0), 5.7, 5.7, .3, g, 20)
    B.cone((x, y, 7.1), 5.2, 5.2, .25, w, 20)
    B.cone((x, y, 7), 1.0, .7, 5.0, mb, 12)
    B.cone((x, y, 11.6), .8, 3.0, 1.0, mb, 16)
    B.cone((x, y, 12.6), 3.05, 3.05, .25, g, 16)
    B.cone((x, y, 12.7), .5, .15, 4.5, white, 8)
    for R, z0, z1, n in ((5.6, 7.2, 1.5, 20), (3.0, 12.7, 7.3, 12)):             # falling sheets and arcs of water
        for i in range(n):
            a = 2 * math.pi * i / n
            for j in range(5):
                u = j / 5
                r = R + 1.6 * math.sqrt(u)
                B.box((x + r * math.cos(a), y + r * math.sin(a), z0 + (z1 - z0) * (u ** 1.6 * .8 + .1)), (.2, .2, (z0 - z1) * .24), white if j % 2 else w, math.degrees(a))


def build(rng, lk):
    mb, wall, g, gd = A.marble(), A.marble("wall", "#f4e6cf", "#ead9ba", .05, .6), A.gold(), A.gold_d()
    grass = S._noise_mat("ac_grass", "#3f9a3c", "#57b548", 26.0, 0.95)
    plane("ac_lawn", -900, -900, 900, 900, 0, grass)
    F = Batch("ac_floor")
    pave, edge = A.marble("pave", "#efe3cd", "#dccaa8", .10, .3, 4.0, "#e2cfa9"), g
    plane("ac_avenue", -8, -86, 8, 60, .03, pave)
    plane("ac_cross", -78, -40, 78, -28, .025, pave)
    plane("ac_fore", -60, -88, 60, -70, .028, pave)
    for i in range(40):                                                                      # round plaza of the fountain
        a0, a1 = 2 * math.pi * i / 40, 2 * math.pi * (i + 1) / 40
        A.poly(F, [(0, -34, .05), (21 * math.cos(a0), -34 + 21 * math.sin(a0), .05), (21 * math.cos(a1), -34 + 21 * math.sin(a1), .05)], pave)
    for s in (-1, 1):
        for y0, y1 in ((-86, -54), (-14, 60)):
            F.box((s * 8.2, (y0 + y1) / 2, .08), (.5, y1 - y0, .16), edge)
    F.build(shadows=False)
    B = Batch("ac_fountain")
    fountain(B, 0, -34)
    B.build()
    # ---------------------------------------------------------------- the castle
    C = Batch("ac_castle")
    X, Y, H = 78, -90, 44
    C.box((0, Y - 20, H / 2), (2 * X, 40, H), wall)
    C.box((0, Y - 19.6, 1.6), (2 * X + 2, 41.5, 3.2), A.M("base", "#cbb793", .6))
    for z in (16, 31, H):
        C.box((0, Y - 19.6, z), (2 * X + 1.6, 41.2, 1.1), g if z == H else mb)
    for i in range(27):                                                                      # battlement of little gold-capped posts
        x = -X + 6 * i
        C.box((x, Y - .4, H + 1.6), (2.2, 1.8, 2.8), wall)
        C.box((x, Y - .4, H + 3.2), (2.6, 2.2, .4), g)
    C.box((0, Y - 20, H + 5), (2 * X - 10, 26, 10), A.M("roof", "#2b3a78", .45, 0, .6))
    C.box((0, Y - 20, H + 12), (2 * X - 30, 14, 6), A.M("roof2", "#35468e", .45, 0, .6))
    for x in range(-70, 71, 10):
        if abs(x) < 16:
            continue
        for z, h, w in ((4.5, 10, 5.4), (18, 11, 5.4), (33, 8.5, 5.0)):
            A.arch_window(C, x, w, z, h, Y, "x", 1)
        for s in (-1,):
            C.box((x + s * 5, Y + .5, H / 2), (1.3, 1.3, H), mb)
            C.box((x + s * 5, Y + .5, H - 2), (2.0, 2.0, 1.4), g)
    # centre: the great entrance tower with a golden dome
    C.box((0, Y - 8, 36), (30, 24, 72), wall)
    for s in (-1, 1):
        C.box((s * 14.2, Y + 4.3, 36), (3, 3, 72), mb)
        C.box((s * 14.2, Y + 4.3, 70), (4, 4, 2), g)
        C.box((s * 14.2, Y + 4.3, 24), (3.8, 3.8, 1), g)
    C.box((0, Y - 8, 72.6), (33, 27, 1.6), g)
    A.arch_window(C, 0, 13, 30, 24, Y + 4, "x", 1, bars=5)
    C.box((0, Y + 4.4, 60), (9, .8, 9), mb, 0)
    C.cone((0, Y - 8, 73), 13, 12, 9, wall, 16)
    for i in range(12):
        a = 2 * math.pi * i / 12
        C.box((12.2 * math.cos(a), Y - 8 + 12.2 * math.sin(a), 77.5), (1.6, 1.6, 6), A.glow("#ffd68a", 1.15, "win"), math.degrees(a))
    C.cone((0, Y - 8, 82), 13.6, 13.6, 1.2, g, 16)
    dome(C, 0, Y - 8, 83, 13, A.gold(.22), g)
    # the front door: gold arch, open doors, warm light inside, steps with a red carpet
    A.arch_window(C, 0, 12, .6, 21, Y + 4.1, "x", 1, glass=A.glow("#ffbf5e", 1.35, "door"), bars=1)
    for s in (-1, 1):
        C.box((s * 9.6, Y + 6.2, 8.5), (.8, 6.5, 16), A.M("doorwood", "#6b2f18", .4), s * 28)
        for z in (3.5, 8.5, 13.5):
            C.box((s * 9.6 - s * .5, Y + 6.3, z), (.5, 5.0, .6), g, s * 28)
        A.column(C, s * 12.5, Y + 9.5, 23, 1.4, mb)
    C.box((0, Y + 8.4, 24), (30, 7, 2), mb)
    C.box((0, Y + 8.4, 25.4), (31, 8, .8), g)
    A.poly(C, [(-15, Y + 12, 25.8), (15, Y + 12, 25.8), (0, Y + 12, 33)], mb)
    A.poly(C, [(-15.6, Y + 11.9, 25.8), (15.6, Y + 11.9, 25.8), (0, Y + 11.9, 34)], g)
    C.box((0, Y + 12.2, 28.4), (3.4, .4, 3.4), g, 0)
    for i in range(5):
        C.box((0, Y + 12 + 1.4 * (4 - i) / 1.0 * .9, .12 * (i + 1)), (30 - 1.2 * i, 9, .24 * (i + 1) * .5), mb)
    C.box((0, Y + 19, .1), (6, 26, .14), A.M("carpet", "#9e1b32", .9))
    # corner towers and the skyline behind
    for x, y, r, h, rf in ((-78, Y - 4, 9, 66, 28), (78, Y - 4, 9, 66, 28), (-34, Y - 2, 6, 60, 22), (34, Y - 2, 6, 60, 22),
                           (-56, Y - 40, 8, 84, 34), (56, Y - 40, 8, 84, 34), (-22, Y - 52, 9, 104, 40), (24, Y - 56, 9, 112, 42), (0, Y - 70, 12, 96, 44)):
        spire(C, x, y, r, h, rf, g, wall)
    for s in (-1, 1):                                                                        # long wings running back
        C.box((s * 92, Y - 46, 17), (28, 84, 34), wall)
        C.box((s * 92, Y - 46, 34.5), (30, 86, 1.2), g)
        C.box((s * 92, Y - 46, 38), (22, 78, 7), A.M("roof", "#2b3a78", .45, 0, .6))
        for x in range(-9, 10, 9):
            for z in (5, 19):
                A.arch_window(C, s * 92 + x, 5, z, 10, Y - 4, "x", 1)
        for y in range(-20, -76, -10):
            for z in (5, 19):
                A.arch_window(C, Y + y + 8, 5, z, 10, s * 106, "y", s)
        dome(C, s * 92, Y - 12, 38, 9, A.gold(.22), g)
    C.build()
    # ---------------------------------------------------------------- gates
    G = Batch("ac_gate")
    for s in (-1, 1):
        G.box((s * 11, 42, 7), (4.4, 4.4, 14), mb)
        G.box((s * 11, 42, 14.4), (5.6, 5.6, .9), g)
        G.cone((s * 11, 42, 14.8), 1.4, 2.0, 2.6, A.glow("#ffe2a0", 2.0, "lamp"), 8)
        G.cone((s * 11, 42, 17.4), 2.4, 0, 2.4, g, 8)
        for i in range(7):                                                                   # the open gate leaf
            a = math.radians(66)
            px, py = s * (8.6 - i * 1.15 * math.cos(a)), 42 - i * 1.15 * math.sin(a)
            G.cone((px, py, .3), .17, .17, 11 + 1.8 * math.sin(i / 6 * math.pi / 2 + .2), g, 6)
            G.cone((px, py, 11.4 + 1.8 * math.sin(i / 6 * math.pi / 2 + .2)), .4, 0, 1.2, g, 4)
        for z in (1, 5.5, 10):
            G.box((s * (8.6 - 3.45 * math.cos(a)), 42 - 3.45 * math.sin(a), z), (7.6, .3, .45), g, -s * 66 + (180 if s > 0 else 0))
        for i in range(12):                                                                  # the fence along the road
            x = s * (18 + i * 9)
            G.box((x, 42, 4), (1.8, 1.8, 8), mb)
            G.box((x, 42, 8.3), (2.3, 2.3, .6), g)
            G.box((x + s * 4.5, 42, 1), (7.4, .8, 2), mb)
            for z in (2.4, 6.8):
                G.box((x + s * 4.5, 42, z), (7.4, .2, .25), g)
            for j in range(6):
                G.cone((x + s * (1.8 + j * 1.1), 42, 2), .1, .1, 5.8, g, 5)
    G.build()
    # ---------------------------------------------------------------- gardens
    D = Batch("ac_garden")
    for s in (-1, 1):
        for y in list(range(-6, 38, 11)) + [-60, -68]:
            A.topiary(D, s * 12.5, y, 1.0)
        for y in (0, 22):
            A.lamp(D, s * 10.6, y - .5)
        for x0 in (18, 46):
            for y0 in (-22, 8):
                x1, y1 = x0 + 23, y0 + 25
                for q in ((x0 + x1) / 2,):
                    A.hedge(D, s * q, y0, 23, 1.6)
                    A.hedge(D, s * q, y1, 23, 1.6)
                A.hedge(D, s * x0, (y0 + y1) / 2, 1.6, 25)
                A.hedge(D, s * x1, (y0 + y1) / 2, 1.6, 25)
                xs = sorted((s * (x0 + 2.2), s * (x1 - 2.2)))
                A.flowers(D, rng, xs[0], y0 + 2, xs[1], y0 + 7, 60)
                A.flowers(D, rng, xs[0], y1 - 7, xs[1], y1 - 2, 60)
                D.cone((s * (x0 + x1) / 2, (y0 + y1) / 2, 0), 3, 2.4, 1.6, mb, 12)           # gold statue on a plinth
                D.cone((s * (x0 + x1) / 2, (y0 + y1) / 2, 1.6), 1.0, .5, 4.6, g, 8)
                D.cone((s * (x0 + x1) / 2, (y0 + y1) / 2, 6.2), .9, .1, 1.6, g, 8)
        for i in range(16):                                                                  # trees round the grounds
            S.lowpoly_pine(D, s * rng.uniform(80, 170), rng.uniform(-60, 40) if i % 2 else rng.uniform(40, 90), rng.uniform(.9, 1.5), A.M("pine", "#2c6e46", .9), A.M("trunk", "#5a3a28", .9), rng.random())
    # pool pavilion (left of screen) and sports field (right)
    px, py = 100, -50
    D.box((px, py, .3), (44, 30, .6), pave)
    D.box((px, py, .5), (32, 18, .5), A.M("pool", "#22c3ee", .05, .5, .9))
    for i in range(5):
        D.box((px - 12.8 + 6.4 * i, py, .8), (.2, 17, .06), A.M("lane", "#ffffff", .5))
    for x in (-20, -7, 7, 20):
        for q in (-13.5, 13.5):
            A.column(D, px + x, py + q, 11, .7, mb, 10)
    for q in (-13.5, 13.5):
        D.box((px, py + q, 11.4), (43, 2.6, 1), g)
    fx = -112
    D.box((fx, py, .1), (56, 36, .2), A.M("field", "#3fae4a", .9))
    D.box((fx, py, .06), (62, 42, .2), A.M("track", "#b8482f", .9))
    for z, sz in (((0, 0), (.5, 34, .1)), ((-26, 0), (.5, 34, .1)), ((26, 0), (.5, 34, .1)), ((0, 17), (52, .5, .1)), ((0, -17), (52, .5, .1))):
        D.box((fx + z[0], py + z[1], .25), sz, A.M("lane", "#ffffff", .5))
    for s in (-1, 1):
        for i in range(4):
            D.box((fx, py + s * (23 + i * 2), 1 + i * 1.2), (50, 2, 2 + i * 2.4), A.M("seat", "#2b3a78", .6))
    D.build()
    # hundreds of students arriving
    P = Batch("ac_people")
    r2 = random.Random(5)
    for i in range(150):
        s = r2.choice((-1, 1))
        if i < 70:
            x, y = r2.uniform(-7, 7), r2.uniform(-86, -57)
        elif i < 110:
            a, R = r2.uniform(0, 6.28), r2.uniform(14, 20)
            x, y = R * math.cos(a), -34 + R * math.sin(a)
            if abs(x) < 8 and y > -20:
                continue
        else:
            x, y = s * r2.uniform(20, 74), r2.uniform(-39, -29)
        A.mini(P, x, y, .05, 180 + r2.uniform(-25, 25), r2)
    P.build()
    for i in range(20):                                                                      # soft hills far away
        a = 2 * math.pi * i / 20
        R = r2.uniform(330, 430)
        H_ = Batch("ac_hill")
        H_.cone((R * math.cos(a), R * math.sin(a), -2), r2.uniform(60, 110), 12, r2.uniform(26, 70), A.M("hill", r2.choice(("#5f8f6a", "#6f8fa0", "#4f7f66")), .95), 9)
        H_.build(shadows=False)
    S.point((0, Y + 16, 10), "#ffc46a", 2600, 2.0)
    S.point((0, 14, 9), "#ffe3b8", 900, 3.0)
