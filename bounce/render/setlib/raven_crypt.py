"""The chamber under Ravenwood: a stone coffin stands at the back, chains from the ceiling, a rune circle on the floor (saved set; metadata in raven_crypt.json). Built for "Every Child Is Born With a Curse"."""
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
    rng = random.Random(14)
    X0, X1, Y0, Y1, H = -19.0, 19.0, -17.0, 13.0, 19.0

    def back(B, W):
        for k in range(16):
            x, z = rng.uniform(X0 + 1, X1 - 1), rng.uniform(1, H - 2)
            B.cone((x, Y0 + 0.2, z), rng.uniform(0.8, 2.0), 0.4, rng.uniform(1, 3), N.m("rcr_rock", "#262038", 0.95), sides=6)
        for sx in (-1, 1):
            for x in (7.5, 12.0, 16.0):
                W.box((sx * x, Y0 + 0.9, 8.5), (0.18, 0.1, 5.0), R.lamp_mat("#a855f7", 4.0))
                W.box((sx * x, Y0 + 0.9, 9.5), (1.3, 0.1, 0.18), R.lamp_mat("#a855f7", 4.0))
                W.box((sx * x, Y0 + 0.9, 7.4), (0.9, 0.1, 0.18), R.lamp_mat("#a855f7", 4.0))
    R.room(X0, X1, Y0, Y1, H, dict(back=back), floor="#1f1a30", wall=R.stone("rcr_wall", "#2c2642", "#221d36"))
    C = Batch("rcr_ring")
    for r, n in ((5.5, 34), (8.0, 48)):
        for k in range(n):
            a = 2 * math.pi * k / n
            C.box((r * math.cos(a), -9 + r * math.sin(a), 0.03), (2 * math.pi * r / n * (0.9 if k % 4 else 0.3), 0.2, 0.03), R.lamp_mat("#a855f7", 4.0), yaw=math.degrees(a) + 90)
    C.build(shadows=False)
    cm = S.mat("rcr_chain", "#4b4563", 0.35)
    for (x, y, tx, ty, tz) in ((-13, -14, -2.2, -11, 7.5), (13, -14, 2.2, -11, 7.5), (-9, -16, -1.6, -11.5, 9), (9, -16, 1.6, -11.5, 9), (-16, -8, -2.5, -10.5, 5), (16, -8, 2.5, -10.5, 5),
                                (-6, 2, -6, 2, 9), (7, 0, 7, 0, 8), (-14, 4, -14, 4, 7), (13, 5, 13, 5, 10)):
        for o, u in FX.chain_links((x, y, H), (tx, ty, tz), cm, 1.25):
            o.hide_render = False
    Q = Batch("rcr_c")
    for k in range(22):
        a, r = rng.uniform(0, 6.283), rng.uniform(9, 14)
        x, y, h = r * math.cos(a), -5 + r * math.sin(a) * 0.8, rng.uniform(0.5, 1.6)
        if y > 6:
            continue
        Q.cone((x, y, 0), 0.24, 0.22, h, N.m("rst_wax", "#cfc3dd", 0.6), sides=8)
        Q.cone((x, y, h), 0.13, 0, 0.42, R.lamp_mat("#c084fc", 9.0), sides=6)
    Q.build(shadows=False)
    S.point((0, -5, 8), "#a878ff", 2600, 2.0)
    S.point((0, 7, 8), "#8a7ae0", 1300, 3.0)
