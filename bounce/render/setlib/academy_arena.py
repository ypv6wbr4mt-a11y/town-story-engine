"""academy_arena: the magical training arena (saved set, In This Academy 2026-12-23).

Round floor radius 32 with glowing rings, tiers of students behind and beside the action (all round except the +y camera
side), eight pillars with floating crystals, golden flying hoops at (-9, -14, 13) and (11, -18, 18), a golden rib dome
open to the evening sky. Stage: x -14..14, y -14..12."""
import math
import random

import academy_kit as A
import sets as S
from sets import Batch, plane


def hoop(B, x, y, z, R, yaw):
    g = A.glow("#ffd24a", 1.5, "hoop")
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    n = 28
    for i in range(n):
        for d0, d1 in ((-.25, .25),):
            q = []
            for a, r in ((i, R), (i + 1, R), (i + 1, R - .45), (i, R - .45)):
                t = 2 * math.pi * a / n
                q.append((x + r * math.cos(t) * c, y + r * math.cos(t) * s, z + r * math.sin(t)))
            A.poly(B, q, g)


def build(rng, lk):
    g, mb = A.gold(.25), A.marble("arenawall", "#d9d6ee", "#b9b4dd", .08, .4)
    plane("aa_ground", -200, -200, 200, 200, -.05, A.M("aa_ground", "#23264a", .9))
    F = Batch("aa_floor")
    n = 48
    for r0, r1, m in ((0, 12, A.marble("arenafloor", "#3a4384", "#5a66b8", .1, .15)), (12.5, 22, A.marble("arenafloor2", "#2c336a", "#4a55a0", .1, .15)), (22.5, 33, A.marble("arenafloor", "#3a4384", "#5a66b8", .1, .15))):
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            A.poly(F, [(r * math.cos(a), r * math.sin(a), 0) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))][(1 if r0 == 0 else 0):], m)
    for r, w, c in ((12.25, .5, "#ffd24a"), (22.25, .5, "#4fc3ff")):
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            A.poly(F, [(q * math.cos(a), q * math.sin(a), .01) for q, a in ((r - w / 2, a0), (r + w / 2, a0), (r + w / 2, a1), (r - w / 2, a1))], A.glow(c, 1.3, "ring"))
    F.build(shadows=False)
    A.seal(0, 0, .02, 8.5, "#ffd24a", em=1.2, name="aa_seal")
    r = random.Random(8)
    T, P = Batch("aa_tiers"), Batch("aa_people")
    seg = 40
    for i in range(seg):
        a = 2 * math.pi * (i + .5) / seg
        if math.sin(a) > .42:                                              # open towards the camera
            continue
        L = 2 * math.pi / seg
        for t in range(5):
            R, z = 35 + t * 4, 2.5 + t * 2.6
            T.box((R * math.cos(a), R * math.sin(a), z / 2), (4.05, (R + 2) * L * 1.02, z), mb, math.degrees(a))
            T.box(((R - 2) * math.cos(a), (R - 2) * math.sin(a), z), (.25, R * L * 1.0, .3), g, math.degrees(a))
            for k in (-.27, .27):
                if t < 4 and r.random() < .7:
                    b = a + k * L
                    A.mini(P, R * math.cos(b), R * math.sin(b), z, math.degrees(b) + 90 + r.uniform(-14, 14), r)
        if i % 4 == 0:
            x, y = 55 * math.cos(a), 55 * math.sin(a)
            A.column(T, x, y, 30, 2.0, mb)
            T.cone((x, y, 32), 0.1, 2.0, 2.6, A.glow("#6fd0ff" if i % 8 else "#c58bff", 1.4, "cry"), 6)
            T.cone((x, y, 34.6), 2.0, 0, 4.0, A.glow("#6fd0ff" if i % 8 else "#c58bff", 1.4, "cry"), 6)
    for i in range(4):                                                     # dome ribs
        a = math.pi * i / 4 + .3
        for j in range(20):
            t0, t1 = math.pi * j / 20, math.pi * (j + 1) / 20
            x0, z0, x1, z1 = 56 * math.cos(t0), 28 + 34 * math.sin(t0), 56 * math.cos(t1), 28 + 34 * math.sin(t1)
            q = []
            for x, z, w in ((x0, z0, -.8), (x0, z0, .8), (x1, z1, .8), (x1, z1, -.8)):
                q.append((x * math.cos(a) - w * math.sin(a), x * math.sin(a) + w * math.cos(a), z))
            A.poly(T, q, g)
    T.build()
    P.build()
    H = Batch("aa_hoops")
    hoop(H, -9, -14, 13, 4.2, 15)
    hoop(H, 11, -18, 18, 4.2, -20)
    H.build(shadows=False)
    S.point((0, 12, 13), "#fff0dc", 3000, 4.0)
    S.point((0, -10, 24), "#9fc4ff", 5200, 4.0).data.use_shadow = False
    for x, c in ((-26, "#ffb35a"), (26, "#6fb6ff")):
        S.point((x, -14, 10), c, 2600, 3.0).data.use_shadow = False
