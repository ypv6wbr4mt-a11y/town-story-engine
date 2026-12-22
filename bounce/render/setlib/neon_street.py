"""neon_street: a big city street at night (saved set; metadata in neon_street.json). Built for "time is money".

A pedestrian street runs along y (toward the camera's -y), 28 wide between building walls at x = +-14. Wet, glossy
road with neon reflections. Neon light strips (pink, cyan, purple) are strung across the street every 12 studs at
z 15-17. Shop fronts with neon signs on both sides at street level. At the far end (-y) a cross street, then a
building facing the camera with a giant portrait billboard (screen x 6..22, z 13..37 at y -95.6: a plan frame
"billboard" there frames it). Far behind, centred, the giant digital clock skyscraper (y -230, 190 tall), its
clock face on the top floors. Look keys (plan beat "look": {...}): "clock": "off" (dark clock face; live digits
via plan "texts" at the face), "billboard": "mayor" (the screen shows the Mayor's wrist: timer 00:00:00).
The bread stall sits at x -9.5, y 3 (counter top z 3.0) and the RENT door at x 12.9, y -6 (facing -x).
"""
import math

import sets as S
import sets_school as K
import neon_kit as N
from sets import Batch, plane

BILLBOARD = dict(x=14.0, y=-95.6, z=25.0, w=16.0, h=24.0)


def build(rng, lk):
    keys = lk.get("theme") == "keys"                     # one key: the same street with key signs (setlib/key_city.py)
    N.wet_ground(-600, -600, 600, 600)
    G = Batch("ns_curbs")
    curb = N.m("ns_curb", "#2b2e45", 0.5)
    walk = N.m("ns_walk", "#262839", 0.35)
    for sx in (-1, 1):
        G.box((sx * 11.0, -40, 0.12), (6.0, 320, 0.24), walk)          # sidewalks
        G.box((sx * 8.0, -40, 0.16), (0.4, 320, 0.32), curb)
    G.build()
    # lane markings (cyan dashes, reflect)
    D = Batch("ns_dash")
    for y in range(-180, 60, 8):
        D.box((0, y, 0.02), (0.35, 3.6, 0.02), N.em("ns_dash", "#7fe9ff", 1.2))
    D.build(shadows=False)

    # buildings: street walls at x = +-14, blocks of different heights from y +80 to -84
    B, W = Batch("ns_body"), Batch("ns_win")
    bodies = [N.m("ns_b1", "#171b31", 0.55), N.m("ns_b2", "#1d1733", 0.55), N.m("ns_b3", "#13202f", 0.55)]
    shops = []
    for sx in (-1, 1):
        y = 80.0
        while y > -84:
            d = rng.uniform(16, 24)
            if y - d < -84:
                d = y + 84
            h = rng.uniform(34, 95)
            w = 22.0
            x = sx * (14 + w / 2)
            N.tower(B, W, x, y - d / 2, w, d - 0.8, h, rng, faces=("-x" if sx > 0 else "+x", "+y"),
                    body=rng.choice(bodies), lit=0.55, crown=rng.choice([None, N.NEON["pink"], N.NEON["cyan"]]))
            shops.append((sx, y - d / 2, d))
            y -= d
    # cross street at y -86..-94, then the billboard block facing the camera and its neighbours
    for (x, w, h) in ((-34, 40, 70), (14, 30, 58), (46, 30, 88)):
        N.tower(B, W, x, -96 - 14, w, 28, h, rng, faces=("+y",), body=rng.choice(bodies), lit=0.5)
    B.build()
    W.build(shadows=False)

    # shop fronts: lit window + door at street level, neon sign above
    names = ["RAMEN", "24/7", "ARCADE", "HOTEL", "CAFE", "NOODLES", "OPEN", "SUSHI", "TATTOO", "KARAOKE", "BAR",
             "PIZZA", "TIME = $", "LAUNDRY", "GAMES", "DINER"]
    if keys:
        names[names.index("TIME = $")] = "KEYS"
    cols = [N.NEON["pink"], N.NEON["cyan"], N.NEON["purple"], N.NEON["amber"], N.NEON["blue"], N.NEON["green"]]
    F = Batch("ns_shopfront")
    k = 0
    for (sx, yc, d) in shops:
        fx = sx * 13.9
        if -12 < yc < 2 and sx > 0:
            continue                                   # the RENT door block (below)
        if -2 < yc < 9 and sx < 0:
            continue                                   # the bread stall block (below)
        F.box((fx, yc, 2.8), (0.2, d * 0.6, 4.4), N.em("ns_shopwin_%d" % (k % 3), ["#ffd28a", "#a8e7ff", "#ffb3e6"][k % 3], 1.4))
        F.box((fx - sx * 0.05, yc, 5.2), (0.3, d * 0.66, 0.4), N.m("ns_awning", "#0e0f1c", 0.5))
        c = cols[k % len(cols)]
        N.sign(names[k % len(names)], (fx - sx * 0.4, yc, 6.6), 1.5, c, yaw=90 if sx > 0 else -90)
        N.glow_streak(sx * 10.5, yc, 4.0, d * 0.4, c, alpha=0.07)
        k += 1
    F.build()

    # vertical blade signs sticking out over the sidewalk
    for (sx, y, c, txt) in ((-1, -24, N.NEON["cyan"], "OPEN"), (1, -40, N.NEON["pink"], "HOTEL"), (-1, -62, N.NEON["purple"], "BAR"),
                            (1, 20, N.NEON["amber"], "CAFE"), (-1, 34, N.NEON["pink"], "24/7")):
        x = sx * 12.6
        S.box("ns_blade", (x, y, 12.0), (2.6, 0.5, 2.0 + 1.9 * len(txt)), N.m("ns_blade", "#0b0b16", 0.5), bevel=0.1)
        for i, ch in enumerate(txt):
            K.text(ch, (x, y + 0.3, 12.0 + (len(txt) / 2 - i - 0.5) * 1.9 - 0.6), 1.6, c,
                   rot=(math.radians(90), 0, math.radians(180)), emit=7.0, extrude=0.04)
        S.box("ns_blade_rim", (x, y - 0.05, 12.0), (2.9, 0.4, 2.3 + 1.9 * len(txt)), N.em("ns_rim_" + c.strip("#"), c, 3.0), bevel=0.1)

    # neon strips across the street (the light the actors stand under) + their glow on the road
    pal = [N.NEON["pink"], N.NEON["cyan"], N.NEON["purple"]]
    for j, y in enumerate(range(48, -90, -12)):
        c = pal[j % 3]
        z = 15.5 + (j % 2) * 1.5
        N.strip(-14, y, 14, y + rng.uniform(-3, 3), z, c, sag=1.6)
        N.glow_streak(0, y + 6, 8.0, 5.0, c, alpha=0.05)
    for (y, c) in ((12, pal[0]), (0, pal[1]), (-12, pal[2])):
        S.point((0.0, y, 13.0), c, 2600.0, 3.0)
    S.point((-11.0, 3.0, 7.0), N.NEON["amber"], 900.0, 1.5)
    S.point((11.0, -6.0, 7.0), N.NEON["purple"], 900.0, 1.5)

    # the bread stall (x -9.5, y 3): counter, awning, bread loaves, price sign
    P = Batch("ns_stall")
    wood = N.m("ns_stall_wood", "#5a3a2a", 0.6)
    P.box((-10.4, 3.0, 1.5), (3.6, 6.0, 3.0), wood)
    P.box((-10.4, 3.0, 3.05), (4.0, 6.4, 0.15), N.m("ns_stall_top", "#3a2a22", 0.5))
    for dy in (-2.9, 2.9):
        P.box((-11.9, 3.0 + dy, 5.0), (0.25, 0.25, 4.0), wood)
    P.box((-10.6, 3.0, 7.1), (4.6, 7.0, 0.3), N.m("ns_stall_awn", "#7a1f4d", 0.6))
    bread = N.m("ns_bread", "#d99a4e", 0.7)
    for dy in (-1.8, -0.6, 0.6, 1.8):
        P.box((-10.2, 3.0 + dy, 3.45), (1.6, 0.9, 0.7), bread)
    P.build()
    N.sign("BAKERY" if keys else "BREAD  1 HOUR", (-9.0, 3.0, 8.0), 0.85, N.NEON["amber"], yaw=-90)
    N.glow_streak(-8.0, 4.0, 4.0, 5.0, N.NEON["amber"], alpha=0.08)

    # the RENT door (x 12.9, y -6, facing -x): a lit doorway in the right wall
    R = Batch("ns_rent")
    R.box((13.95, -6.0, 3.8), (0.3, 4.6, 7.6), N.m("ns_door_frame", "#0e0f1c", 0.5))
    R.box((13.8, -6.0, 3.6), (0.12, 3.6, 7.0), N.em("ns_door_glow", "#ffd9a3", 1.3))
    R.build()
    N.sign("POST" if keys else "RENT  1 WEEK", (13.5, -6.0, 8.6), 0.85, N.NEON["cyan"], yaw=90)

    # billboard facing the camera at the end of the street
    bb = BILLBOARD
    S.box("ns_bb_frame", (bb["x"], bb["y"] - 0.4, bb["z"]), (bb["w"] + 1.2, 0.6, bb["h"] + 1.2), N.m("ns_bb_frame", "#0a0a12", 0.4), bevel=0.2)
    S.box("ns_bb_rim", (bb["x"], bb["y"] - 0.55, bb["z"]), (bb["w"] + 1.8, 0.3, bb["h"] + 1.8), N.em("ns_bb_rim", N.NEON["cyan"], 4.0), bevel=0.2)
    if lk.get("billboard") == "mayor":
        _billboard_mayor(bb)
    else:
        S.box("ns_bb_screen", (bb["x"], bb["y"] - 0.05, bb["z"]), (bb["w"], 0.1, bb["h"]), N.em("ns_bb_ad", "#2a0f45", 1.5), bevel=0)
        words = (("ONE", 4.6), ("KEY", 4.6), ("EACH", 4.0)) if keys else (("TIME", 4.2), ("IS", 4.2), ("MONEY", 3.6))
        for (wd, sz), dz, c in zip(words, (5.0, -0.5, -6.0), ("amber", "cyan", "amber") if keys else ("pink", "cyan", "pink")):
            K.text(wd, (bb["x"], bb["y"] + 0.1, bb["z"] + dz), sz, N.NEON[c], emit=7.0)

    # far away: skyline + the clock tower centred at the end of the street
    N.skyline(rng, -140, -330, -260, 260, hmin=50, hmax=150)
    N.skyline(rng, 130, 60, -260, 260, hmin=40, hmax=110, faces=("-y",))
    if keys:
        _key_tower(rng)
    else:
        N.clock_tower(0.0, -230.0, 46.0, 190.0, lk)
    for (x, y) in ((-9.6, 22), (9.6, -18), (-9.6, -52), (9.6, 40)):
        LB = Batch("ns_lamp")
        N.lamp_post(LB, x, y, N.NEON["cyan"])
        S.occluder(LB.build())                         # hidden on shots where a pole would block the subject


def _key_tower(rng):
    """The Locksmith's skyscraper at the end of the street: the tallest one, a giant glowing key on its top floors."""
    B, W = Batch("ns_kt_body"), Batch("ns_kt_win")
    N.tower(B, W, 0.0, -200.0, 40.0, 30.0, 150.0, rng, faces=("+y",), lit=0.5, floor=3.4, col=3.0, crown=N.NEON["purple"])
    B.box((0, -200, 162), (30, 24, 24), N.m("ns_kt_top", "#241640", 0.4))
    B.box((0, -200, 182), (1.4, 1.4, 18), N.m("ns_kt_spire", "#3a2a66", 0.4))
    B.build()
    W.build(shadows=False)
    y, g = -184.6, N.em("ns_kt_key", "#ffc21f", 6.0)
    S.box("ns_kt_panel", (0, y - 0.3, 118), (26, 0.4, 56), N.m("ns_kt_panel", "#0c0618", 0.4), bevel=0.3)
    Q = Batch("ns_kt_keyshape")
    for (dx, z, w, h) in ((0, 140, 16, 4), (0, 127, 16, 4), (-6, 133.5, 4, 17), (6, 133.5, 4, 17), (0, 110, 4, 32),
                          (6, 97, 9, 4), (6, 105, 7, 4)):
        Q.box((dx, y, z), (w, 0.6, h), g)
    Q.build(shadows=False)


def _billboard_mayor(bb):
    """The billboard shows the Mayor's wrist (purple sleeve, skin, his timer reading 00:00:00) and 'THE MAYOR'."""
    x, y, z, w, h = bb["x"], bb["y"], bb["z"], bb["w"], bb["h"]
    S.box("ns_bb_screen", (x, y - 0.05, z), (w, 0.1, h), N.em("ns_bb_bg", "#0c1030", 1.2), bevel=0)
    A = Batch("ns_bb_arm")
    A.box((x, y + 0.1, z + 3.0), (6.4, 0.2, h - 6.0), N.em("ns_bb_sleeve", "#5b21b6", 1.1))     # sleeve (purple vest coat)
    A.box((x, y + 0.15, z - 6.5), (6.0, 0.2, 7.0), N.em("ns_bb_skin", "#e8b48a", 1.0))          # wrist + hand
    A.box((x, y + 0.25, z - 4.6), (7.4, 0.2, 3.6), N.em("ns_bb_band", N.NEON["cyan"], 3.5))     # the timer band
    A.box((x, y + 0.32, z - 4.6), (9.6, 0.2, 3.2), N.em("ns_bb_face", "#05060c", 1.0))
    A.build(shadows=False)
    K.text("00:00:00", (x, y + 0.45, z - 5.5), 1.85, N.NEON["red"], emit=9.0, extrude=0.05)
    K.text("THE MAYOR", (x, y + 0.2, z + 8.6), 1.9, "#ffffff", emit=6.0, extrude=0.05)
    K.text("FAKE!", (x, y + 0.2, z - 10.3), 2.2, N.NEON["pink"], emit=8.0, extrude=0.05)
