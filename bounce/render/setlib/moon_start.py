"""moon_start: the start line of the Moon Race (saved set). A wide grey track toward the camera, thousands of spectators
behind tall glass walls left and right (x +-31), a START arch over y -8, and the open launch hall behind (y -62, doorway
44 wide, 15 high). Line rovers up in rows at y -18 and -31. Plan props "hall_door" x2 slide open in front of the doorway."""
import random

import moon_kit as MK
import sets as S
from sets import Batch


def build(rng, lk):
    MK.ground(flat=70.0, craters=[], seed=11, amp=.7)
    for o in S.bpy.data.objects:
        if o.name.startswith("moon_rocks"):
            o.location = (0, -110, 0)
    MK.earth((-70, -330, 175), 32)
    w, w2 = MK.m("mk_white", "#e8edf5", .45), MK.m("ms_grey", "#8b97aa", .5)
    H = Batch("sl_hall")
    for sx in (-1, 1):
        H.box((sx * 34, -66, 12), (24, 10, 24), w)
        H.box((sx * 22.4, -60.8, 8), (.6, .4, 16), MK.em("mk_band_on", MK.CYAN, 2.2))
    H.box((0, -66, 20), (46, 10, 9), w)
    H.box((0, -70.5, 8), (46, 1, 16), MK.em("sl_glow", "#ffe7b8", 1.5))
    H.box((0, -60.8, 16.0), (45, .4, .6), MK.em("mk_band_on", MK.CYAN, 2.2))
    H.build()
    MK.sign("MOON RACE", (0, -60.6, 20.2), 4.2, MK.AMBER)
    MK.dome_shell(0, -150, 96, ribs=22, rings=7, rib=.8, strength=.9, a0=.05, a1=.45)
    T, Q = Batch("sl_twr"), Batch("sl_twin")
    for i in range(11):
        MK.tower(T, Q, -66 + i * 13.2, -112 - (i % 3) * 14, 11, 11, 30 + (i * 37) % 34, rng, faces=("+y",))
    T.build(); Q.build(shadows=False)
    A = Batch("sl_arch")
    for sx in (-1, 1):
        A.box((sx * 27, -8, 7.5), (1.6, 1.6, 15), w)
        A.box((sx * 27, -7.1, 7.5), (.4, .2, 14), MK.em("sl_amber", MK.AMBER, 4))
    A.box((0, -8, 15.4), (56, 1.6, 2.2), MK.m("mk_panel_16223a", "#16223a", .5))
    for i in range(28):
        for j in range(2):
            A.box((-27 + i * 2 + 1, -8, .04 + 0 * j), (1, 1, .05), MK.m("sl_chk%d" % ((i + j) % 2), ("#f8fafc", "#141824")[(i + j) % 2], .7))
    A.build()
    B, C = Batch("sl_stand"), Batch("sl_fans")
    cols = [MK.m("fan%d" % i, c, .7) for i, c in enumerate(("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#f472b6", "#f8fafc", "#a855f7", "#fb923c"))]
    skin = [MK.m("fsk%d" % i, c, .7) for i, c in enumerate(("#f2c9a0", "#c68a5e", "#8d5a3b", "#f5cdb0"))]
    for sx in (-1, 1):
        for r in range(9):
            z, x = 1.5 + r * 2.0, sx * (34 + r * 2.7)
            B.box((x, -20, z / 2), (2.7, 82, z), w2)
            for i in range(43):
                if rng.random() < .86:
                    y, h = -60 + i * 1.9, rng.choice((0, 0, .4, .9))
                    C.box((x, y, z + .8 + h), (.7, 1.2, 1.6), rng.choice(cols))
                    C.box((x, y, z + 2.1 + h), (.8, .8, .8), rng.choice(skin))
        G = Batch("sl_glass")
        G.box((sx * 31.5, -20, 11), (.3, 82, 22), MK.glass("sl_glass", "#8fdcff", .07, .2, .9))
        for o in G.build(shadows=False):
            o.visible_shadow = False
        for i in range(9):
            B.box((sx * 31.5, -60 + i * 10, 11), (.5, .5, 22), w)
        B.box((sx * 31.5, -20, 22), (.7, 82, .7), MK.em("mk_band_on", MK.CYAN, 2.2))
        B.box((sx * 31.5, -20, .6), (.9, 82, 1.2), w)
    B.build(); C.build(shadows=False)
