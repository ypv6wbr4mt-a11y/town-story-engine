"""A classroom in the academy: rows of desks with seats, blackboard, hanging lamps, tall windows (saved set; metadata in raven_class.json). Built for "Every Child Is Born With a Curse"."""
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
    X0, X1, Y0, Y1, H = -15.0, 15.0, -13.0, 11.0, 12.0

    def back(B, W):
        B.box((0, Y0 + 0.3, 6.4), (15.6, 0.4, 6.2), N.m("rc_fr", "#4a3040", 0.6))
        B.box((0, Y0 + 0.55, 6.4), (14.6, 0.2, 5.3), N.m("rc_bb", "#16241f", 0.8))
        K.text(lk.get("chalk", "CONTROL YOUR CURSE"), (0, Y0 + 0.7, 7.7), 1.0, "#e9e4ff", emit=1.2, extrude=0.01)
        for k in range(5):
            W.box((-5 + k * 2.5, Y0 + 0.7, 5.6), (1.1, 0.05, 0.12), N.em("rc_ch", "#cfc6ee", 1.0))
            W.box((-5 + k * 2.5, Y0 + 0.7, 5.0), (0.12, 0.05, 1.1), N.em("rc_ch", "#cfc6ee", 1.0))
        for sx in (-1, 1):
            R.stained(W, B, sx * 11.4, Y0 + 0.1, 6.6, 3.6, 7.4)

    def side(sx):
        def f(B, W):
            for y in (-8, -1, 6):
                R.stained(W, B, sx * (X1 - 0.1), y, 6.4, 4.2, 7.4, "x", -sx, cols=("#6d5bd0", "#8b7cf0", "#5566dd", "#a78bfa"))
        return f
    R.room(X0, X1, Y0, Y1, H, dict(back=back, left=side(-1), right=side(1)), floor="#3a2f3c")
    skip = lk.get("empty_desk")
    for i, (x, y) in enumerate([(-8, -4.4), (-2.7, -4.4), (2.7, -4.4), (8, -4.4), (-8, 1.6), (8, 1.6)]):
        r = proplib.build("school_desk")
        r.location = (x, y + 1.9, 0)
        S.occluder([o for o in r.children_recursive])
        Q = Batch("rc_stool")
        Q.box((x, y - 0.1, 0.75), (1.5, 1.3, 1.5), N.m("rc_stool", "#4a3040", 0.7))
        Q.build()
    for x in (-8, 0, 8):
        for y in (-6, 2):
            L = Batch("rc_lamp")
            L.box((x, y, 10.6), (0.08, 0.08, 2.8), N.m("rk_iron", "#15131f", 0.4))
            L.cone((x, y, 8.7), 1.0, 0.3, 0.7, N.m("rk_iron", "#15131f", 0.4), sides=12)
            L.cone((x, y, 8.1), 0.45, 0.45, 0.6, R.lamp_mat("#ffd9a0", 6.0), sides=10)
            L.build(shadows=False)
    S.point((-6, 0, 8), "#ffd2a0", 1500, 2.0)
    S.point((6, 0, 8), "#ffd2a0", 1500, 2.0)
    S.point((0, 7, 7), "#cdb8ff", 900, 2.0)
