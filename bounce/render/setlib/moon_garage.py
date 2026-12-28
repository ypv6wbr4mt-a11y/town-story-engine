"""moon_garage: the racing team's messy garage beside the airlock (saved set). Big striped airlock door in the back wall
(x -7..7), tools on the left wall panel, shelves and a TEAM 12 banner on the right, strip lights. Park the plan props
"rover_blue" at [-12, -7, 0] and "rover_dark" at [12, -7, 0]. Stage x -10..10, y -4..8. Every wall is a cutaway."""
import moon_kit as MK
import sets as S
import sets_school as K
from sets import Batch, plane, cutaway


def build(rng, lk):
    X, Y0, Y1, H = 23, -15, 14, 15
    plane("mg_floor", -60, -50, 60, 50, 0, S._noise_mat("mg_floor", "#5f6b80", "#556075", scale=20, rough=.35))
    wall, pan, rib = MK.m("mg_wall", "#cfd7e4", .6), MK.m("mg_panel", "#3d4b66", .6), MK.m("mg_rib", "#8a98b0", .5)
    y1, y2 = MK.m("mg_haz1", "#ffc21f", .6), MK.m("mg_haz2", "#171a22", .6)
    B = Batch("mg_back")
    B.box((0, Y0 - .5, H / 2), (2 * X, 1, H), wall)
    B.box((0, Y0 + .05, 1.6), (2 * X, .3, 3.2), pan)
    B.box((0, Y0 + .2, 5.6), (15.4, .6, 11.4), rib)                       # the airlock door
    for sx in (-1, 1):
        B.box((sx * 3.5, Y0 + .55, 5.2), (6.8, .4, 10.2), MK.m("mg_door", "#b7c3d6", .4))
        B.box((sx * 3.5, Y0 + .8, 7.6), (3.6, .15, 2.0), MK.m("mg_doorwin", "#0a0d18", .1, spec=.9))
        for i in range(7):
            B.box((sx * (.7 + i * .95), Y0 + .8, 1.2), (.48, .12, 1.3), y1 if i % 2 else y2, yaw=0)
    B.box((0, Y0 + .85, 5.2), (.25, .2, 10.2), y2)
    B.box((0, Y0 + .7, 11.8), (6, .5, 1.6), MK.m("mk_panel_16223a", "#16223a", .5))
    for x in (-19, 19):                                                    # tool boards
        B.box((x, Y0 + .2, 7), (6.4, .3, 5.4), MK.m("mg_board", "#b98a55", .8))
        for i in range(6):
            B.box((x - 2.4 + i * .95, Y0 + .5, 7 + (i % 2) * .7), (.28, .15, 1.8 + (i % 3) * .5), rib)
            B.box((x - 2.4 + i * .95, Y0 + .55, 8 + (i % 2) * .8), (.65, .18, .4), MK.m("mg_t%d" % (i % 3), ("#ef4444", "#3b82f6", "#facc15")[i % 3], .5))
        for sx in (-1, 1):
            B.box((x + sx * 4.2, Y0 + .2, H / 2), (.8, .6, H), rib)
    obs = B.build()
    obs.append(K.text("AIRLOCK", (0, Y0 + 1.0, 11.8), 1.1, MK.AMBER, emit=4, extrude=.03))
    cutaway(obs, (0, Y0, 0), (0, 1, 0))
    for sx in (-1, 1):
        Q = Batch("mg_side")
        Q.box((sx * (X + .5), 0, H / 2), (1, Y1 - Y0 + 2, H), wall)
        Q.box((sx * (X - .05), 0, 1.6), (.3, Y1 - Y0, 3.2), pan)
        for y in (-9, -1, 7):
            Q.box((sx * (X - .2), y + 4, H / 2), (.6, .8, H), rib)
            for z in (4.2, 7.0):                                            # shelves with boxes and spare parts
                Q.box((sx * (X - 1.2), y, z), (2, 6, .25), pan)
                for j in range(4):
                    Q.box((sx * (X - 1.2), y - 2.2 + j * 1.45, z + .7), (1.3, 1.1, 1.0 + .3 * (j % 2)),
                          MK.m("mg_b%d" % ((j + int(z)) % 5), ("#ef8a3c", "#4aa3df", "#7bc96f", "#e5e7eb", "#b07be0")[(j + int(z)) % 5], .7))
        obs = Q.build()
        obs.append(K.text("TEAM 12", (sx * (X - .4), -1, 11.4), 2.2, "#2563eb", rot=(1.5708, 0, 3.14159 + (1.5708 if sx > 0 else -1.5708)), extrude=.03))
        cutaway(obs, (sx * X, 0, 0), (-sx, 0, 0))
    F = Batch("mg_front")
    F.box((0, Y1 + .5, H / 2), (2 * X, 1, H), wall)
    F.box((0, Y1 - .05, 1.6), (2 * X, .3, 3.2), pan)
    F.box((0, Y1 - .1, 8), (20, .2, 5), MK.m("mg_banner", "#2563eb", .8))
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0))
    C = Batch("mg_ceil")
    C.box((0, 0, H + .3), (2 * X, 32, .6), pan)
    for y in (-9, 0, 9):
        C.box((0, y, H - .4), (34, .9, .4), MK.em("mg_tube", "#f4f9ff", 4))
    cutaway(C.build(), (0, 0, H), (0, 0, -1))
    P = Batch("mg_floorline")
    for sx in (-1, 1):
        for (dx, dy, w, d) in ((0, 7, 9, .25), (0, -7, 9, .25), (4.5, 0, .25, 14), (-4.5, 0, .25, 14)):
            P.box((sx * 12 + dx, -7 + dy, .03), (w, d, .04), y1)
    P.build(shadows=False)
    M = Batch("mg_mess")                                                   # crates and barrels round the edges
    for (x, y, s, c) in ((-20.5, 2, 2.2, "#ef8a3c"), (-20, 4.6, 1.6, "#4aa3df"), (20.5, 1, 2.4, "#7bc96f"), (20.6, 4, 1.6, "#ef8a3c"), (-20.6, 2, 0, "#fff")):
        if s:
            M.box((x, y, s / 2), (s, s, s), MK.m("mg_c" + c.strip("#"), c, .75), yaw=x * 3)
    M.cone((5.4, -12.6, 0), .9, .9, 2.6, MK.m("mg_barrel", "#dc2626", .5), 16)
    M.cone((-5.6, -12.8, 0), .9, .9, 2.6, MK.m("mg_barrel2", "#2563eb", .5), 16)
    M.build()
    for (x, y) in ((-11, 2), (11, 2), (0, -7)):
        K.area_light((x, y, H - .8), (9, 5), 1500, "#fff6ea")
