"""moon_surface: out on the open Moon (saved set). Grey dust, craters and rocks under a black sky, the Earth up on the
left, small dome cities on the horizon, racing beacons along the track. The ground is flat round the stage (radius 26).
A big jump crater lies behind the stage at (0, -34), radius 15. The airlock of Dome Twelve stands at x 13..23, y -12
(its open doorway at (18, -7.6) faces the camera). Hero dome cities are plan props: "dome_city" / "dome_city_dark".
Look keys: "domes": false (none on the horizon), "airlock": true (show the airlock)."""
import random

import moon_kit as MK
import sets as S
from sets import Batch


def build(rng, lk):
    MK.ground(flat=17.0, craters=[(0, -34, 15, 6.5)], seed=4)
    MK.earth((95, -330, 185), 34)
    if lk.get("domes", True):
        for (x, y, r) in ((-190, -330, 34), (215, -390, 44), (-60, -420, 30)):
            MK.city(x, y, r, random.Random(int(x)), lit=True)
    B = Batch("ms_beacons")
    pole = MK.m("ms_pole", "#dfe5ee", .5)
    for i in range(9):
        for sx in (-1, 1):
            y = 24 - i * 22
            if abs(y + 34) < 17:
                continue
            B.box((sx * 14, y, 2), (.35, .35, 4), pole)
            B.box((sx * 14, y, 4.3), (.9, .9, .7), MK.em("ms_beacon%d" % (sx > 0), MK.AMBER if sx > 0 else MK.CYAN, 5))
    for o in B.build():
        S.occluder([o]) if False else None
    if lk.get("airlock"):
        A = Batch("ms_airlock")
        w, w2 = MK.m("mk_white", "#e8edf5", .45), MK.m("ms_grey", "#8b97aa", .5)
        A.box((13.5, -12, 4.5), (2, 9, 9), w)
        A.box((22.5, -12, 4.5), (2, 9, 9), w)
        A.box((18, -12, 9.6), (11, 9.4, 2.2), w)
        A.box((18, -16.3, 4.2), (8, .5, 8.4), w2)
        A.box((18, -16, 4.2), (4.4, .3, 7.4), MK.em("ms_lockglow", "#ffe2ab", 2.2))
        for i in range(8):
            A.box((14.4 + i * 1.02, -7.25, 9.0), (.5, .12, .7), MK.em("ms_haz1", "#ffc21f", 1.2) if i % 2 else MK.m("ms_haz2", "#171a22", .6))
        A.box((14.65, -7.4, 4.4), (.25, .3, 8.4), MK.em("mk_band_on", MK.CYAN, 2.2))
        A.box((21.35, -7.4, 4.4), (.25, .3, 8.4), MK.em("mk_band_on", MK.CYAN, 2.2))
        A.box((18, -12, 11.4), (7, 6, 1.4), w2)
        A.build()
        MK.sign("AIRLOCK 12", (18, -7.1, 10.4), 1.0, MK.CYAN)
        S.point((18, -10, 6), "#ffdca0", 700, 1)
        MK.dome_shell(30, -75, 58, ribs=18, rings=6, rib=.6, strength=1.0, a0=.05, a1=.5)
        T, W = Batch("ms_twr"), Batch("ms_twin")
        for (x, y, h) in ((2, -70, 24), (14, -86, 38), (27, -66, 30), (38, -84, 44), (50, -68, 26), (62, -80, 22)):
            MK.tower(T, W, x, y, 10, 10, h, rng, faces=("+y",))
        T.build(); W.build(shadows=False)
