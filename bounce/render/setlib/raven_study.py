"""The headmaster's locked room: the forbidden painting on the back wall (frame named by plan at (0, -10.4)), bookshelves, candles, purple lamp (saved set; metadata in raven_study.json). Built for "Every Child Is Born With a Curse"."""
import math
import random

import curse_fx as FX
import neon_kit as N
import proplib
import raven_kit as R
import sets as S
import sets_school as K
from sets import Batch, plane

def build(rng, lk):
    rng = random.Random(3)
    X0, X1, Y0, Y1, H = -13.0, 13.0, -11.0, 10.0, 16.0

    def back(B, W):
        gold = N.m("rst_gold", "#a8823a", 0.35)
        B.box((0, Y0 + 0.2, 7.6), (11.4, 0.4, 13.2), gold)
        B.box((0, Y0 + 0.35, 7.6), (10.0, 0.3, 11.8), N.m("rst_can", "#1a0f2a", 0.9))
        for k in range(26):                                      # dark brushed sky + chains painted behind him
            W.box((rng.uniform(-4.4, 4.4), Y0 + 0.52, rng.uniform(2.5, 13)), (rng.uniform(0.6, 2.4), 0.02, rng.uniform(0.1, 0.3)), N.em("rst_b%d" % (k % 3), ("#3b1663", "#5b1e4d", "#24104a")[k % 3], 0.9))
        for sx in (-1, 1):
            for z in range(7):
                B.box((sx * 9.8, Y0 + 0.9, 1.0 + z * 2.0), (4.6, 1.6, 0.2), N.m("rst_wood", "#3f2830", 0.6))
                x = sx * 9.8 - 2.1
                while x < sx * 9.8 + 2.0:
                    w, h = rng.uniform(0.25, 0.5), rng.uniform(1.0, 1.6)
                    B.box((x + w / 2, Y0 + 0.9, 1.1 + z * 2.0 + h / 2), (w * 0.92, 1.1, h), N.m("rst_bk%d" % rng.randint(0, 5), rng.choice(("#5b2333", "#2d3a6b", "#3b2a63", "#6b5426", "#234a3f", "#54306b")), 0.8))
                    x += w
    R.room(X0, X1, Y0, Y1, H, dict(back=back, left=lambda B, W: R.stained(W, B, X0 + 0.1, 0, 7.5, 5, 9, "x", 1),
                                   right=lambda B, W: R.stained(W, B, X1 - 0.1, 0, 7.5, 5, 9, "x", -1)), floor="#33283a", arches=False)
    who = lk.get("painting", "original")
    s = 1.72
    rig = R.figure("kael" if who == "kael" else "shadow_kid", 0, Y0 + 0.62, 2.3, 0, s, "evil" if who == "kael" else None, {"Left Arm": (14, 22, 0), "Right Arm": (14, -22, 0)}, "rst_fig")
    rig["root"].scale = (s, 0.16, s)
    FX.BUILD["eyes"]({"who": "f", "color": "#a855f7", "strength": 2.2} if who == "kael" else dict(EYES), {"f": rig})
    import bpy
    for o in bpy.data.objects:
        if o.name.startswith("fx") and o.parent == rig["parts"]["Head"]:
            o.hide_render = False
    cm = S.mat("rst_chain", "#6d6488", 0.4)
    for (a, b) in (((-4.8, 12.6), (4.6, 4.4)), ((4.8, 12.8), (-4.6, 5.0)), ((-4.8, 8.4), (4.8, 7.4)), ((-4.7, 3.4), (4.8, 10.2)), ((4.7, 2.6), (-4.8, 10.6)), ((-4.8, 5.8), (4.8, 6.4))):
        for o, u in FX.chain_links((a[0], Y0 + 1.0, a[1]), (b[0], Y0 + 1.0, b[1]), cm, 0.52):
            o.hide_render = False
    C = Batch("rst_cand")
    for (x, y) in ((-6.6, -8.6), (6.6, -8.6), (-10.5, 3), (10.5, 3)):
        C.box((x, y, 2.0), (0.25, 0.25, 4.0), N.m("rk_iron", "#15131f", 0.4))
        for dx in (-0.6, 0, 0.6):
            C.box((x + dx, y, 4.5), (0.26, 0.26, 0.9), N.m("rst_wax", "#e8dcc4", 0.6))
            C.cone((x + dx, y, 4.98), 0.13, 0, 0.42, R.lamp_mat("#ffb43a", 9.0), sides=6)
    S.occluder(C.build(shadows=False))
    S.point((0, -4, 11), "#d8b8ff", 1500, 2.0)
    S.point((-6, -6, 5.5), "#ffb060", 700, 1.0)
    S.point((6, -6, 5.5), "#ffb060", 700, 1.0)
    S.point((0, 6, 7), "#b9a8ff", 700, 2.0)


EYES = {"who": "f", "color": "#d946ef"}
