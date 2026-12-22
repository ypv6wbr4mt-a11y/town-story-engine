"""element_village: the village where everyone has an element (saved set; metadata in element_village.json).

A round cobbled square (radius 21) on green grass. The Stone is a PLAN PROP ("stone", "stone_red", "stone_cracked"...)
at [0, -12, 0.1]. Timber-frame houses with coloured roofs stand in an arc behind it (y < -20), the baker's open oven
stall is on the left (oven mouth at (22, -7.4), z 2.6; the baker stands at (18.6, -5)), the flower garden on the
right (beds x -27..-17, y -9..-3), the school with its bell far behind at x -6. Banners in the five element colours.
+x is screen LEFT for the default camera. Built for "everyone has an element" (2026-12-22).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, plane, mat, emit_mat

FIVE = ("#ff7a1a", "#2f9bff", "#8ff0d0", "#b98a4e", "#ffd52e")


def build(rng, lk):
    dusk = lk.get("name") == "dusk"
    plane("ev_ground", -900, -900, 900, 900, 0.0, S.grass_mat("ev_grass"))
    G = Batch("ev_square")
    st = [mat("ev_cob%d" % i, c, 0.9) for i, c in enumerate(("#c9c1b4", "#b9b0a4", "#d6cec0", "#aca398"))]
    G.cone((0, 0, 0), 22.0, 22.0, 0.08, mat("ev_grout", "#8f877c", 0.95), sides=48)
    r = 1.2
    while r < 21.6:                                             # rings of cobbles
        n = max(6, int(2 * math.pi * r / 1.75))
        for k in range(n):
            a = 2 * math.pi * (k + .5 * (int(r) % 2)) / n
            G.box((math.cos(a) * r, math.sin(a) * r, 0.08), (1.12, 2 * math.pi * r / n - .16, 0.1), rng.choice(st), yaw=math.degrees(a))
        r += 1.27
    for x0, y0, x1, y1 in ((-120, -1.6, -20, 3.4), (20, -1.6, 120, 3.4)):
        G.box(((x0 + x1) / 2, (y0 + y1) / 2, 0.04), (x1 - x0, y1 - y0, 0.08), mat("ev_path", "#cdb894", 0.95))
    G.build()
    wall, wall2 = mat("ev_wall", "#f6ead2", 0.9), mat("ev_wall2", "#f2dcc0", 0.9)
    beam = mat("ev_beam", "#6b4226", 0.8)
    glass = emit_mat("ev_glass", "#ffe2a0", 1.25 if dusk else 0.9)
    door = [mat("ev_door%d" % i, c, 0.7) for i, c in enumerate(("#3b7a57", "#a8452f", "#2f5d8a", "#7d4f9e"))]
    roofs = [mat("ev_roof%d" % i, c, 0.8) for i, c in enumerate(("#c8503c", "#3e74b8", "#4d9a6a", "#d08a34", "#8a58b0"))]

    def house(B, x, y, w, d, h, yaw, roof, k):
        """Timber-frame cottage, its front toward local +y."""
        a = math.radians(yaw)
        ca, sa = math.cos(a), math.sin(a)

        def bx(lx, ly, z, sx, sy, sz, m):
            B.box((x + lx * ca - ly * sa, y + lx * sa + ly * ca, z), (sx, sy, sz), m, yaw=yaw)
        bx(0, 0, h / 2, w, d, h, wall if k % 2 else wall2)
        bx(0, 0, .45, w + .3, d + .3, .9, mat("ev_base", "#9d978f", 0.9))
        f = d / 2 + .06
        for lx in (-w / 2 + .25, 0 if w > 9 else w / 2 - .25, w / 2 - .25):
            bx(lx, f, h / 2, .5, .25, h, beam)
        for z in (h * .52, h - .25):
            bx(0, f, z, w, .25, .45, beam)
        for lx in (-w * .27, w * .27):
            bx(lx, f + .02, h * .76, 1.7, .2, 1.7, beam)
            bx(lx, f + .1, h * .76, 1.3, .2, 1.3, glass)
            bx(lx, f + .2, h * .76 - 1.0, 1.9, .5, .4, mat("ev_box", "#8a5a34", 0.9))
            for j in (-.6, 0, .6):
                bx(lx + j, f + .28, h * .76 - .66, .4, .4, .4, mat("ev_fl%d" % (j > 0), "#ff6fa5" if j else "#ffd24a", 0.7))
        bx(-w * .24, f + .08, 1.9, 2.1, .25, 3.8, beam)
        bx(-w * .24, f + .16, 1.85, 1.7, .2, 3.5, door[k % 4])
        bx(w * .24, f + .08, 2.3, 2.2, .2, 1.9, beam)
        bx(w * .24, f + .15, 2.3, 1.8, .2, 1.5, glass)
        n = 9                                                    # stepped gable roof, ridge along local x
        for i in range(n):
            u = i / n
            bx(0, 0, h + .25 + u * d * .5, w + 1.6, (d + 1.8) * (1 - u), d * .5 / n + .06, roof)
        bx(w * .3, -d * .15, h + d * .42, 1.2, 1.2, 3.2, mat("ev_chim", "#a0644c", 0.9))
    BK = Batch("ev_houses")
    k = 0
    for ang, rad, w, h in ((-62, 30, 10, 8), (-38, 33, 11, 9.5), (-17, 36, 10, 8.5), (20, 36, 11, 9), (42, 33, 10, 8), (66, 30, 11, 9)):
        a = math.radians(-90 + ang)
        house(BK, math.cos(a) * rad, math.sin(a) * rad, w, 9, h, -ang * -.75, roofs[k % 5], k)
        k += 1
    for i in range(11):                                          # second row
        house(BK, -88 + i * 17 + rng.uniform(-2, 2), -58 + rng.uniform(-5, 5), 11, 10, rng.uniform(8, 13), 0, roofs[(i * 2) % 5], i)
    S.cutaway(BK.build(), (0, -24.0, 0), (0, 1, 0))
    F = Batch("ev_front")                                        # houses behind the camera (reverse shots)
    for i in range(9):
        house(F, -76 + i * 19, 41 + rng.uniform(-3, 5), 11, 9, rng.uniform(8, 11), 180, roofs[(i + 1) % 5], i)
    S.cutaway(F.build(), (0, 33.0, 0), (0, -1, 0))
    # the school: white, blue roof, bell tower
    Q = Batch("ev_school")
    Q.box((-6.5, -47, 6), (16, 10, 12), mat("ev_sch", "#fbf7ee", 0.8))
    Q.cone((-6.5, -47, 12), 11.5, 5.0, 4, roofs[1], sides=4, rot=math.pi / 4)
    Q.box((-6.5, -45, 18), (4.4, 4.4, 6), mat("ev_sch", "#fbf7ee", 0.8))
    Q.cone((-6.5, -45, 21), 3.9, 0, 5, roofs[1], sides=4, rot=math.pi / 4)
    Q.box((-6.5, -42.6, 18.2), (1.8, .3, 2.4), mat("ev_bell", "#e0a83a", 0.3))
    Q.build()
    # the baker's stall + stone oven (screen left)
    O = Batch("ev_oven")
    brick, dk = mat("ev_brick", "#b8694c", 0.9), mat("ev_soot", "#1c1310", 1.0)
    for sx, w in ((-1.95, 1.3), (1.95, 1.3)):
        O.box((22 + sx, -9.6, 2.3), (w, 4.2, 4.6), brick)
    O.box((22, -9.6, .75), (3.0, 4.2, 1.5), brick)
    O.box((22, -11.3, 2.7), (3.0, .8, 3.0), dk)
    O.box((22, -9.7, 1.55), (2.6, 3.6, .1), dk)
    O.box((22, -9.6, 4.4), (5.2, 4.2, 1.2), brick)
    O.cone((22, -9.6, 5.0), 3.0, 1.2, 1.8, brick, sides=12)
    O.box((22, -10.4, 8.0), (1.4, 1.4, 4.4), brick)
    O.box((22, -7.35, 1.45), (3.4, .5, .3), mat("ev_ledge", "#d8cdbd", 0.8))
    O.build()
    T = Batch("ev_stall")
    for i in range(8):
        T.box((23.9 + i * 1.0, -6.2, 6.9 - .0), (1.0, 5.4, .25), mat("ev_aw%d" % (i % 2), "#e2503c" if i % 2 else "#fff6e6", 0.8))
    for x in (23.7, 31.2):
        T.box((x, -3.8, 3.4), (.3, .3, 6.8), beam)
    T.box((27.6, -5.0, 1.5), (6.8, 2.2, 3.0), beam)
    for i in range(6):
        T.box((25.0 + i * 1.05, -4.8, 3.25), (.8, 1.3, .55), mat("ev_bread%d" % (i % 2), "#d99a4e" if i % 2 else "#c07f38", 0.7))
    S.occluder(T.build())
    # the garden (screen right)
    B = Batch("ev_garden")
    for r_ in range(3):
        y = -9.0 + r_ * 2.5
        B.box((-22, y, .25), (11, 1.5, .5), mat("ev_soil", "#6a4730", 1.0))
        for i in range(11):
            x = -27 + i * 1.0
            c = ("#ff5d8f", "#ffd24a", "#a06bff", "#ff8a3c", "#ffffff")[(i + r_ * 2) % 5]
            hh = rng.uniform(.7, 1.2)
            B.box((x, y, .5 + hh / 2), (.14, .14, hh), mat("ev_stem", "#3f9a45", 0.8))
            B.box((x, y, .6 + hh), (.62, .62, .36), mat("ev_petal" + c, c, 0.6))
            B.box((x, y, .8 + hh), (.26, .26, .16), mat("ev_mid", "#fff2a8", 0.6))
    for x in range(-29, -14, 2):
        B.box((x, -11.0, .9), (.3, .25, 1.8), mat("ev_fence", "#fbfaf5", 0.7))
    B.box((-22, -11.0, 1.2), (15, .15, .25), mat("ev_fence", "#fbfaf5", 0.7))
    B.build()
    # banners in the five colours, trees, hills
    N = Batch("ev_banners")
    for i, c in enumerate(FIVE):
        a = math.radians(-90 + (-58, -30, -12.5, 13, 34)[i])
        x, y = math.cos(a) * 22.6, math.sin(a) * 22.6
        N.box((x, y, 4.5), (.3, .3, 9), beam)
        N.box((x + 1.0, y, 7.0), (1.8, .12, 3.4), mat("ev_ban%d" % i, c, 0.8))
        N.box((x, y, 9.1), (.6, .6, .5), emit_mat("ev_lan%d" % i, c, 1.3))
    N.build()
    R = Batch("ev_trees")
    leaf, leaf2, trunk = mat("ev_leaf", "#4fae4e", 0.85), mat("ev_leaf2", "#f7a8c4", 0.85), mat("ev_trunk", "#7a4a2c", 0.9)
    for x, y in ((-34, -14), (35, -15), (-31, 12), (33, 13), (-15, -26), (13.5, -27)):
        K._round_tree(R, x, y, 1.5, leaf2, trunk, rng)            # cherry blossom
    for _ in range(90):
        a, rr = rng.uniform(0, 6.28), rng.uniform(85, 230)
        K._round_tree(R, math.cos(a) * rr, math.sin(a) * rr, rng.uniform(1.8, 3), leaf, trunk, rng)
    R.build()
    H = Batch("ev_hills")
    for i in range(16):
        a = 2 * math.pi * i / 16
        H.cone((math.cos(a) * 330, math.sin(a) * 330, -5), rng.uniform(60, 95), 4, rng.uniform(45, 95), mat("ev_hill%d" % (i % 2), "#7fa7c9" if i % 2 else "#93b8d4", 1.0), sides=7, rot=i)
    H.build(shadows=False)
