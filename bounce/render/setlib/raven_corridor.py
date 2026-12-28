"""A long stone corridor in the academy (runs along y): arched doors at y -24, -14, -4, 6 on both sides, torches, curse marks on the walls, a great window at the end (saved set; metadata in raven_corridor.json). Built for "Every Child Is Born With a Curse"."""
import math
import random

import curse_fx as FX
import neon_kit as N
import proplib
import raven_kit as R
import sets as S
import sets_school as K
from sets import Batch, plane

DOORS = (-34, -24, -14, -4, 6)


def build(rng, lk):
    X0, X1, Y0, Y1, H = -7.5, 7.5, -46.0, 16.0, 15.0

    def back(B, W):
        R.stained(W, B, 0, Y0 + 0.1, 7.4, 8.0, 12.5)

    def side(sx):
        def f(B, W):
            x = sx * X1
            for y in DOORS:
                B.box((x - sx * 0.3, y, 4.3), (0.7, 4.8, 8.6), N.m("rk_rib", "#4a4468", 0.7))
                if lk.get("doors") == "open":
                    W.box((x - sx * 0.7, y, 3.9), (0.1, 3.6, 7.4), N.em("rk_dopen", "#1b0f33", 1.0))
                else:
                    B.box((x - sx * 0.72, y, 3.9), (0.25, 3.6, 7.6), N.m("ry_door", "#3b2437", 0.5))
                    B.box((x - sx * 0.9, y + 1.2, 3.6), (0.2, 0.25, 0.5), N.m("rk_brass", "#b08d3a", 0.3))
            for y in (-29, -19, -9, 1, 11):
                R.torch(x - sx * 1.0, y, 6.4, B=B)
                if lk.get("wallmarks", 1):
                    for (dy, dz, a, b) in ((0, 1.1, 0.14, 1.7), (-0.5, 0.4, 0.14, 1.0), (0.5, 0.4, 0.14, 1.0), (0, -0.6, 1.3, 0.14)):
                        W.box((x - sx * 0.85, y, 10.0 + dz) if dy == 0 else (x - sx * 0.85, y + dy, 10.0 + dz), (0.08, a, b), R.lamp_mat("#c084fc", 4.0 if lk.get("marks_on") else 1.6))
        return f
    R.room(X0, X1, Y0, Y1, H, dict(back=back, left=side(-1), right=side(1)))
    C = Batch("rco_rug")
    C.box((0, -15, 0.03), (5.0, 62, 0.04), N.m("rco_rug", "#3b1a5c", 0.95))
    for sx in (-1, 1):
        C.box((sx * 2.3, -15, 0.05), (0.18, 62, 0.04), N.m("rco_rug2", "#b08d3a", 0.6))
    C.build(shadows=False)
    for y in (-32, -14, 4):
        S.point((0, y, 10), "#cdb8ff", 2300, 2.0)
