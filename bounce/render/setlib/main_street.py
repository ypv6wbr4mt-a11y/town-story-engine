"""main_street: Pennyworth's Main Street (saved set; metadata in main_street.json). Day by default; "look": "night"
for the after-dark peek (shop windows glow, street lamps on).

The actors stand on a wide sidewalk (y -5..6). Behind them (front walls at y -6.5) a row of shops facing the
camera, left to right:
  BAKERY     x -31..-15: pink walls, striped awning, display window of bread and cakes, door at x -17.5
  BANK       x -12..8:   stone front, four columns, a pediment with a gold "BANK" sign, a big window at x -9.4..-4.6
             (glass z 2..5.6, no steps in front: a kid at (-3.8, -4.9) beside it can peek in), steps and heavy
             doors at x 1..5
  TOWN HALL  x 11..37:   red brick, white columns, steps, a clock tower, "PENNYWORTH TOWN HALL"
more little shops on both sides beyond. In front of the camera (+y): the curb at y 6.4, the road, and a row of
shops on the far side facing back (reverse shots). Lamps, planters and benches line the sidewalk edges.
Built for "the case of the shrinking coins" (2026-12-06).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, plane, mat, emit_mat


def _night(lk):
    return lk.get("name") == "night" or bool(lk.get("night"))


def build(rng, lk):
    night = _night(lk)
    plane("ms_ground", -900, -900, 900, 900, 0.0, S.grass_mat("ms_grass"))
    concrete = S.concrete_mat("ms_walk", "#d4cfd6")
    asphalt = S.asphalt_mat("ms_road")
    G = Batch("ms_ground")
    G.box((0, -0.5, 0.08), (900.0, 14.0, 0.16), concrete)                     # sidewalk y -7.5 .. 6.5
    for k in range(-80, 81):
        G.box((k * 6.0, -0.5, 0.165), (0.12, 14.0, 0.01), mat("ms_joint", "#aaa5b0", 0.9))
    G.box((0, 6.6, 0.12), (900.0, 0.5, 0.24), mat("ms_curb", "#e2dfe6", 0.8))
    G.box((0, 15.5, 0.03), (900.0, 17.5, 0.06), asphalt)                      # road y 6.8 .. 24
    for k in range(-50, 51):
        G.box((k * 9.0, 15.5, 0.07), (4.0, 0.3, 0.02), mat("ms_line", "#f2c230", 0.6))
    G.box((0, 26.5, 0.08), (900.0, 5.0, 0.16), concrete)                      # far sidewalk
    G.box((0, -30.0, 0.04), (900.0, 30.0, 0.08), mat("ms_back", "#9aa0a6", 0.9))
    G.build()

    glow = 2.2 if night else 1.0
    glass = emit_mat("ms_glass", "#ffd99a" if night else "#bfe3ff", glow)
    white, gold = mat("ms_white", "#fbfaf7", 0.5), mat("ms_gold", "#f5b81c", 0.3)
    dark = mat("ms_dark", "#3b2a20", 0.7)
    YF = -6.5                                                                 # shop fronts
    B = Batch("ms_shops")
    signs = []                                                                # text on the shop fronts

    def shop(x0, x1, h, wall, awning=None, sign=None, sign_c="#1f2937", door=None, win=None, depth=16.0):
        B.box(((x0 + x1) / 2, YF - depth / 2, h / 2), (x1 - x0, depth, h), wall)
        B.box(((x0 + x1) / 2, YF + 0.15, h + 0.4), (x1 - x0 + 0.4, 0.9, 0.8), white)           # cornice
        for (a, b) in (win or ()):
            B.box(((a + b) / 2, YF + 0.06, 3.9), (b - a + 0.5, 0.2, 4.4), white)
            B.box(((a + b) / 2, YF + 0.16, 3.9), (b - a, 0.1, 3.8), glass)
            B.box(((a + b) / 2, YF + 0.45, 1.6), (b - a + 0.7, 0.8, 0.25), white)              # sill
        if door is not None:
            B.box((door, YF + 0.08, 2.9), (2.8, 0.2, 5.8), white)
            B.box((door, YF + 0.18, 2.8), (2.3, 0.1, 5.5), dark)
            B.box((door + 0.8, YF + 0.3, 2.8), (0.2, 0.2, 0.2), gold)
        if awning:
            n = int((x1 - x0) / 1.0)
            for k in range(n):
                B.box((x0 + 0.5 + k * (x1 - x0) / n, YF + 1.2, 6.9), ((x1 - x0) / n, 2.4, 0.3),
                      awning[k % 2], yaw=0.0)
        if sign:
            B.box(((x0 + x1) / 2, YF + 0.25, h - 1.6), (min(x1 - x0 - 1.0, len(sign) * 1.35 + 1.5), 0.3, 2.0),
                  mat("ms_sign_%d" % int(x0), "#fff7ed", 0.6))
            signs.append(K.text(sign, ((x0 + x1) / 2, YF + 0.45, h - 1.6), 1.35, sign_c))

    # BAKERY (x -31 .. -15)
    pink, pink2 = mat("ms_pink", "#f9c6d3", 0.8), mat("ms_pink2", "#ec4899", 0.6)
    shop(-31.0, -15.0, 11.0, pink, awning=(pink2, white), sign="BAKERY", sign_c="#be185d", door=-17.5,
         win=((-29.0, -20.0),))
    D = Batch("ms_bakery_goods")
    bread, cake, frost = mat("ms_bread", "#c98a4b", 0.7), mat("ms_cake", "#fde68a", 0.7), mat("ms_frost", "#f472b6", 0.6)
    for i, x in enumerate((-28.0, -26.6, -25.2, -23.8, -22.4, -21.0)):
        D.box((x, YF + 0.35, 2.15), (1.0, 0.5, 0.55), bread if i % 2 else cake)
        D.box((x, YF + 0.35, 2.55), (0.9, 0.45, 0.25), frost if i % 2 == 0 else bread)
    D.build()

    # BANK (x -12 .. 8): stone, columns, pediment, gold sign, big window, heavy doors
    stone, stone2 = mat("ms_stone", "#e7e1d3", 0.85), mat("ms_stone2", "#d3cbb8", 0.85)
    B.box((-2.0, YF - 8.0, 6.5), (20.0, 16.0, 13.0), stone)
    for k in range(3):                                          # steps up to the doors only (the window is clear)
        B.box((2.7, YF + 1.6 - k * 0.5, 0.2 + k * 0.3), (10.6, 1.2, 0.4 + k * 0.6), stone2)
    for x in (-11.0, -1.5, 6.5):
        B.box((x, YF + 1.3, 6.4), (1.3, 1.3, 11.0), white)
    B.box((-2.0, YF + 1.3, 12.3), (21.0, 2.0, 1.2), white)
    for k in range(6):                                                                          # stepped pediment
        B.box((-2.0, YF + 1.2, 13.15 + k * 0.5), (20.0 - k * 3.4, 1.6, 0.5), stone2)
    # big window at kid height (x -9.4 .. -4.6, glass z 2.0 .. 5.6): frame, 3 x 2 panes, curtains, sill
    wglass = emit_mat("ms_bankglass", "#ffcf7a" if night else "#bfe3ff", 1.1 if night else 0.8)
    curtain = mat("ms_curtain", "#7f1d1d", 0.8)
    B.box((-7.0, YF + 0.06, 3.8), (5.4, 0.25, 4.2), white)                                      # frame
    B.box((-7.0, YF + 0.16, 3.8), (4.8, 0.1, 3.6), wglass)
    for x in (-8.2, -5.8):                                                                      # mullions
        B.box((x, YF + 0.24, 3.8), (0.16, 0.12, 3.6), white)
    B.box((-7.0, YF + 0.24, 3.8), (4.8, 0.12, 0.16), white)
    for x in (-9.05, -4.95):                                                                    # curtains
        B.box((x, YF + 0.2, 3.9), (0.6, 0.1, 3.4), curtain)
    B.box((-7.0, YF + 0.2, 5.55), (4.8, 0.1, 0.35), curtain)
    B.box((-7.0, YF + 0.35, 1.85), (5.8, 0.6, 0.22), white)                                     # sill
    B.box((3.0, YF + 0.08, 3.6), (4.6, 0.2, 7.2), gold)                                        # doors
    B.box((3.0, YF + 0.2, 3.5), (4.0, 0.1, 6.8), mat("ms_bankdoor", "#6b3f1f", 0.6))
    B.box((3.0, YF + 0.26, 3.5), (0.12, 0.1, 6.8), gold)
    B.box((-2.0, YF + 2.45, 10.5), (12.0, 0.3, 2.2), mat("ms_banksign", "#1e1b4b", 0.5))
    signs.append(K.text("BANK", (-2.0, YF + 2.65, 10.5), 1.9, "#facc15", emit=1.2 if night else 0.0))
    signs.append(K.text("$", (-2.0, YF + 1.2, 14.0), 1.6, "#facc15"))

    # TOWN HALL (x 11 .. 37): brick, columns, steps, clock tower
    brick = S._brick_mat("ms_brick", "#b4533f", "#a24735", "#efe2da", scale=1.4)
    B.box((24.0, YF - 9.0, 8.0), (26.0, 18.0, 16.0), brick)
    for (a, b) in ((13.0, 17.0), (31.0, 35.0)):
        for z in (4.0, 11.0):
            B.box(((a + b) / 2, YF + 0.06, z), (b - a + 0.5, 0.2, 4.2), white)
            B.box(((a + b) / 2, YF + 0.16, z), (b - a, 0.1, 3.6), glass)
    for k in range(4):
        B.box((24.0, YF + 2.4 - k * 0.6, 0.2 + k * 0.3), (14.0, 1.2, 0.4 + k * 0.6), stone2)       # steps
    for x in (18.5, 22.2, 25.8, 29.5):
        B.box((x, YF + 1.6, 6.5), (1.2, 1.2, 11.0), white)
    B.box((24.0, YF + 1.6, 12.4), (14.0, 2.2, 1.0), white)
    B.box((24.0, YF + 0.1, 3.4), (3.4, 0.2, 6.6), white)
    B.box((24.0, YF + 0.2, 3.3), (2.8, 0.1, 6.2), dark)
    B.box((24.0, YF + 2.85, 14.2), (16.0, 0.3, 2.0), mat("ms_hallsign", "#14532d", 0.5))
    signs.append(K.text("PENNYWORTH TOWN HALL", (24.0, YF + 3.05, 14.2), 1.05, "#fde68a"))
    B.box((24.0, YF - 6.0, 21.0), (7.0, 7.0, 10.0), brick)                                     # clock tower
    B.box((24.0, YF - 6.0, 26.4), (8.0, 8.0, 0.8), white)
    B.cone((24.0, YF - 6.0, 26.8), 5.2, 0.0, 6.0, mat("ms_roof", "#1e3a5f", 0.6), sides=4, rot=math.pi / 4)
    B.cone((24.0, YF - 2.4, 20.6), 2.4, 2.4, 0.3, white, sides=24)                            # clock face
    S.cutaway(B.build() + signs, (0, YF - 0.6, 0), (0, 1, 0))      # a camera behind the shop fronts never sees a wall
    clock = Batch("ms_clock")
    clock.cone((24.0, YF - 2.0, 20.6), 2.1, 2.1, 0.12, mat("ms_clockface", "#fffbeb", 0.5), sides=24)
    clock.build()
    hands = Batch("ms_hands")
    hands.box((24.0, YF - 2.38, 20.6), (0.2, 0.1, 1.6), mat("ms_hand", "#111827", 0.5))
    hands.box((24.6, YF - 2.38, 20.6), (1.2, 0.1, 0.2), mat("ms_hand", "#111827", 0.5))
    hands.build()

    # side shops (both ends) and the far side of the street (facing back toward the actors)
    colors = ("#93c5fd", "#fde68a", "#a7f3d0", "#fca5a5", "#c4b5fd", "#fdba74")
    aw = [(mat("ms_aw_%d" % i, c, 0.6), white) for i, c in enumerate(("#2563eb", "#16a34a", "#dc2626", "#7c3aed"))]
    k = 0
    for (x0, x1) in ((-49.0, -33.0), (-67.0, -51.0), (-85.0, -69.0), (39.0, 55.0), (57.0, 73.0), (75.0, 91.0)):
        shop(x0, x1, rng.uniform(9.0, 12.5), mat("ms_shop_%d" % k, colors[k % len(colors)], 0.8), awning=aw[k % 4],
             door=x1 - 2.5, win=((x0 + 2.0, x1 - 5.0),))
        k += 1
    F = Batch("ms_far")
    for i in range(12):
        x0 = -100.0 + i * 17.0
        h = rng.uniform(9.0, 13.0)
        F.box((x0 + 8.0, 37.0, h / 2), (16.0, 16.0, h), mat("ms_far_%d" % (i % 6), colors[i % 6], 0.8))
        F.box((x0 + 8.0, 28.85, h + 0.4), (16.4, 0.9, 0.8), white)
        F.box((x0 + 6.0, 28.9, 3.9), (8.0, 0.2, 4.0), glass)
        F.box((x0 + 13.0, 28.9, 2.8), (2.4, 0.2, 5.6), dark)
        for j in range(8):
            F.box((x0 + 2.5 + j * 1.0, 27.8, 6.9), (1.0, 2.4, 0.3), aw[i % 4][j % 2])
    for x in range(-90, 100, 22):                       # far-sidewalk trees go with the far shops
        K._round_tree(F, x + rng.uniform(-3, 3), 25.5, 1.1, mat("ms_leaf", "#3fa548", 0.8),
                      mat("ms_trunk", "#7a4a2c", 0.9), rng)
    S.cutaway(F.build(), (0, 22.0, 0), (0, -1, 0))      # a long wide shot from across the road never sits inside

    # street furniture: lamps (lit at night), planters, benches, trees on the far sidewalk
    pole, lampg = mat("ms_pole", "#1f2937", 0.4), emit_mat("ms_lampglass", "#fff1c1", 6.0 if night else 0.6)
    for x in (-40.0, -13.0, 9.5, 38.0):                 # each lamp hides when it would block the shot's subject
        L = Batch("ms_lamp")
        L.box((x, 5.6, 4.0), (0.35, 0.35, 8.0), pole)
        L.box((x, 5.6, 8.4), (1.0, 1.0, 1.0), lampg)
        L.box((x, 5.6, 9.0), (1.3, 1.3, 0.25), pole)
        S.occluder(L.build())
        if night:
            S.point((x, 5.0, 8.0), "#ffd9a0", 700.0, 0.8)
    box_c, leaf, flower = mat("ms_planter", "#78350f", 0.8), mat("ms_leaf", "#3fa548", 0.8), mat("ms_flower", "#f472b6", 0.6)
    for x in (-33.0, -14.0, 9.8, 37.5, -52.0, 56.0):
        P = Batch("ms_planter")
        P.box((x, -5.4, 0.7), (2.2, 1.2, 1.4), box_c)
        P.box((x, -5.4, 1.6), (2.0, 1.0, 0.6), leaf)
        for j in (-0.6, 0.0, 0.6):
            P.box((x + j, -5.3, 2.0), (0.35, 0.35, 0.35), flower)
        S.occluder(P.build())
    T = Batch("ms_trees")
    trunk = mat("ms_trunk", "#7a4a2c", 0.9)
    for i in range(80):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(120, 300)
        K._round_tree(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(1.8, 3.0), leaf, trunk, rng)
    T.build()
    for x in (-44.0, 46.0):
        K.place("park_bench", (x, 5.0, 0.16), yaw=180, occ=True)
    K.place("mailbox", (-36.5, 5.2, 0.16), yaw=180, occ=True)
    if night:                                   # soft fill from the camera side so faces read at night
        S.point((0, 14.0, 9.0), "#9fb4ff", 900.0, 3.0)
        S.point((-7.0, -2.0, 5.0), "#ffd99a", 260.0, 1.0)      # warm spill from the bank window
