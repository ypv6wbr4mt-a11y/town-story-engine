"""fan_hall: the air plant of a Moon city (saved set). A long metal hall; the giant air fans are plan props "air_fan"
(11 wide, stand them at [-13, -13, 0], [0, -13, 0], [13, -13, 0], turning with "spin"). A power board on the right.
Look key "power": "off" = red emergency light."""
import moon_kit as MK
import sets as S
import sets_school as K
from sets import Batch, plane, cutaway


def build(rng, lk):
    on = lk.get("power") != "off"
    plane("fh_floor", -60, -40, 60, 40, 0, K.checker_mat("fh_tiles", "#7f8ca3", "#6f7c93", 3.0, rough=.3))
    B = Batch("fh_back")
    wall, rib = MK.m("fh_wall", "#54617a", .6), MK.m("fh_rib", "#8391aa", .5)
    B.box((0, -16, 9), (70, 1, 18), wall)
    for x in (-32, -19.5, -6.5, 6.5, 19.5, 32):
        B.box((x, -15.2, 9), (1.4, 1, 18), rib)
        B.box((x, -14.6, 9), (.3, .2, 16), MK.em("fh_strip", MK.CYAN, 3) if on else MK.em("fh_strip_off", MK.RED, 2.5))
    B.box((0, -14.8, 16.2), (70, 1.6, 1.6), rib)
    for (z, c) in ((14.6, "#f59e0b"), (15.2, "#38bdf8")):
        B.box((0, -13.6, z), (70, .5, .5), MK.m("fh_pipe" + c.strip("#"), c, .4))
    cutaway(B.build(), (0, -15.5, 0), (0, 1, 0))
    for sx in (-1, 1):
        Q = Batch("fh_side")
        Q.box((sx * 32, 0, 9), (1, 40, 18), wall)
        for y in (-10, 0, 10):
            Q.box((sx * 31.3, y, 9), (.6, 1.4, 18), rib)
        cutaway(Q.build(), (sx * 31.5, 0, 0), (-sx, 0, 0))
    C = Batch("fh_ceil")
    C.box((0, 0, 18.3), (70, 40, .6), wall)
    cutaway(C.build(), (0, 0, 18), (0, 0, -1))
    F = Batch("fh_line")
    for i in range(30):
        F.box((-29 + i * 2, -9.2, .03), (1, .6, .05), MK.m("fh_haz1", "#ffc21f", .6) if i % 2 else MK.m("fh_haz2", "#171a22", .6))
    F.build(shadows=False)
    MK.sign("AIR PLANT", (0, -13.2, 17.0), 1.5, MK.CYAN if on else MK.RED)
    for x in (-13, 0, 13):
        K.area_light((x, 2, 17), (8, 8), 2200 if on else 420, "#e9f4ff" if on else "#ff5a4a")
    K.area_light((0, 16, 12), (24, 6), 1700 if on else 500, "#dfeaff" if on else "#8a93d8", rot=(-1.0, 0, 0))
