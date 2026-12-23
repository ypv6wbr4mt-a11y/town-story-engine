"""element_cell: Mayor Goro's prison cell (saved set; metadata in element_cell.json). x -9..9, y -9..7, 11 high.
Big stone blocks, a barred window with moonlight high in the back wall, a wooden bunk (seat "bunk"), chains, a lantern.
The bars are a PLAN PROP: "cell_bars" at [0, 4, 0] and [9, 4, 0] / [-9, 4, 0]; slide them with a path.
Built for "everyone has an element" (2026-12-22)."""
import sets as S
import sets_school as K
from sets import Batch, plane, mat, emit_mat, cutaway


def build(rng, lk):
    X, Y0, Y1, H = 9.0, -9.0, 22.0, 11.0
    bl = [mat("ec_b%d" % i, c, 0.95) for i, c in enumerate(("#6b7088", "#5d627a", "#787d96", "#535870"))]
    plane("ec_floor", -40, -40, 40, 40, 0.0, mat("ec_grout", "#3a3e52", 0.95))
    F = Batch("ec_tiles")
    for i in range(-9, 10):
        for j in range(-6, 14):
            F.box((i * 2.0, j * 2.0, .04), (1.88, 1.88, .1), bl[(i * 7 + j * 3 + rng.randrange(2)) % 4])
    F.build()

    def wall(name, p, n, along, window=False):
        B = Batch(name)
        for r in range(6):
            u = -13.5 - (r % 2) * 1.5
            while u < 13:
                w = 3.0
                z = r * 1.9 + .95
                c = u + w / 2
                if window and abs(c) < 2.9 and 6 < z < 9.5:
                    u += w
                    continue
                q = [p[0], p[1]]
                q[0 if along == "x" else 1] = c
                sz = (w - .12, 1.0 + rng.uniform(-.1, .1), 1.8) if along == "x" else (1.0 + rng.uniform(-.1, .1), w - .12, 1.8)
                B.box((q[0], q[1], z), sz, rng.choice(bl))
                u += w
        g = (34, .8, H + 1) if along == "x" else (.8, 34, H + 1)
        if not window:
            B.box((p[0] - n[0] * .1, p[1] - n[1] * .1, H / 2), g, mat("ec_grout", "#3a3e52", 0.95))
        else:
            for x0, x1, z0, z1 in ((-17, -1.9, 0, 12), (1.9, 17, 0, 12), (-1.9, 1.9, 0, 6.4), (-1.9, 1.9, 9.6, 12)):
                B.box(((x0 + x1) / 2, p[1] - .1, (z0 + z1) / 2), (x1 - x0, .8, z1 - z0), mat("ec_grout", "#3a3e52", 0.95))
            B.box((0, p[1] - .6, 8), (4, .1, 3.4), emit_mat("ec_moon", "#9fb8ff", 1.0))
            for i in range(4):
                B.box((-1.35 + i * .9, p[1] + .1, 8), (.2, .2, 3.4), mat("ec_iron", "#2b303f", 0.4))
        cutaway(B.build(), (p[0], p[1], 0), n, margin=1.6)
    wall("ec_back", (0, Y0), (0, 1, 0), "x", True)
    wall("ec_front", (0, Y1), (0, -1, 0), "x")
    wall("ec_l", (X + 3, 0), (-1, 0, 0), "y")
    wall("ec_r", (-X - 3, 0), (1, 0, 0), "y")
    C = Batch("ec_roof")
    C.box((0, 0, H + .6), (40, 40, 1), bl[3])
    cutaway(C.build(), (0, 0, H), (0, 0, -1))
    B = Batch("ec_bunk")
    wd = mat("ec_wood", "#7a5230", 0.9)
    B.box((-5.6, -7.0, 1.4), (5.2, 2.4, .35), wd)
    B.box((-5.6, -7.0, 1.7), (4.9, 2.2, .3), mat("ec_blanket", "#8b8f77", 1))
    for x in (-7.9, -3.3):
        B.box((x, -7.0, .7), (.35, 2.2, 1.4), wd)
    for x in (4.4, 6.6):                                        # chains
        for k in range(6):
            B.box((x, Y0 + .7, 7.4 - k * .55), (.28 if k % 2 else .12, .16, .5), mat("ec_iron", "#2b303f", 0.4))
        B.box((x, Y0 + .75, 4.0), (.8, .3, .4), mat("ec_iron", "#2b303f", 0.4))
    B.build()
    K.area_light((0, 0, H - .5), (10, 10), 520.0, "#aab6ff", shadow=True)
    S.point((0, 9.5, 7.0), "#fff0dc", 1500.0, 2.5)
    S.point((7.5, -3.0, 7.0), "#ffb460", 380.0, .8)
