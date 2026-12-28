"""The examination hall: the great curse crystal stands at (0, -7), giant ranking board on the back wall (face z 13.5), stained glass, purple torches (saved set; metadata in raven_hall.json). Built for "Every Child Is Born With a Curse"."""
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
    X0, X1, Y0, Y1, H = -26.0, 26.0, -20.0, 18.0, 24.0

    def back(B, W):
        B.box((0, Y0 + 0.5, 13.6), (22.6, 0.8, 11.4), N.m("rk_iron", "#15131f", 0.4))
        B.box((0, Y0 + 0.95, 13.6), (21.2, 0.2, 10.0), N.m("rh_scr", "#07050f", 0.95))
        for sx in (-1, 1):
            W.box((sx * 11.0, Y0 + 1.0, 13.6), (0.25, 0.2, 10.6), R.lamp_mat(R.PURPLE, 5.0))
            R.stained(W, B, sx * 17.5, Y0 + 0.1, 12, 7, 15)
            B.box((sx * 12.9, Y0 + 0.6, 9.5), (2.4, 0.2, 13), N.m("rh_ban", "#4c1d95", 0.9))
            W.box((sx * 12.9, Y0 + 0.75, 10.5), (1.0, 0.1, 1.6), N.em("rh_banm", "#d8b4fe", 2.2))
        for z in (18.7, 8.5):
            W.box((0, Y0 + 1.0, z), (22.0, 0.2, 0.25), R.lamp_mat(R.PURPLE, 5.0))

    def side(sx):
        def f(B, W):
            for y in (-11, 0, 11):
                R.stained(W, B, sx * (X1 - 0.1), y, 11, 5.6, 13, "x", -sx)
            for y in (-16, -5.5, 5.5, 15):
                R.torch(sx * (X1 - 1.0), y, 6.0, B=B)
        return f
    R.room(X0, X1, Y0, Y1, H, dict(back=back, left=side(-1), right=side(1), front=lambda B, W: [R.stained(W, B, x, Y1 - 0.1, 12, 7, 14, "y", -1) for x in (-15, 0, 15)]))
    C = Batch("rh_ring")                                      # glowing rune circle round the crystal
    for r, n in ((4.6, 30), (6.2, 40)):
        for k in range(n):
            a = 2 * math.pi * k / n
            C.box((r * math.cos(a), -7 + r * math.sin(a), 0.03), (2 * math.pi * r / n * (0.9 if k % 5 else 0.35), 0.16, 0.03), R.lamp_mat(R.PURPLE, 3.4), yaw=math.degrees(a) + 90)
    C.build(shadows=False)
    if lk.get("board") == "ranks":
        for i, (r, t, c) in enumerate((("X", "FORBIDDEN", "#ff2d55"), ("S", "LEGENDARY", "#ff7a3d"), ("A", "EXTREME", "#ffd23f"), ("B", "RARE", "#c084fc"),
                                       ("C", "DANGEROUS", "#60a5fa"), ("D", "UNUSUAL", "#4ade80"), ("E", "MINOR", "#cbd5e1"))):
            z = 17.4 - i * 1.28
            K.text(r, (8.6, Y0 + 1.2, z), 1.25, c, emit=6.0, extrude=0.03)
            K.text(t, (-1.0, Y0 + 1.2, z), 1.12, c, emit=4.5, extrude=0.03)
    S.point((0, -2, 13), "#cdb8ff", 5200, 3.0)
    S.point((0, 9, 9), "#b9a8ff", 1800, 3.0)
    S.point((-15, -9, 7), R.PURPLE, 1500, 2.0)
    S.point((15, -9, 7), R.PURPLE, 1500, 2.0)
