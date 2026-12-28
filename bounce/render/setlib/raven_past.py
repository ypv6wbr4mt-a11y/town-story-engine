"""Five hundred years ago: burning red sky, black plain, broken pillars, the castle far behind (saved set; metadata in raven_past.json). Built for "Every Child Is Born With a Curse"."""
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
    rng = random.Random(4)
    R.ground("rp_g", tint="#4a2a34")
    B, W = Batch("rp"), Batch("rpw")
    st = N.m("rp_st", "#4a3444", 0.9)
    for k in range(46):
        a, r = rng.uniform(0, 6.283), rng.uniform(26, 130)
        x, y = r * math.cos(a), r * math.sin(a)
        if y > 8 and abs(x) < 22:
            continue
        h = rng.uniform(3, 17)
        B.cone((x, y, 0), rng.uniform(1.0, 2.2), rng.uniform(0.8, 1.9), h, st, sides=8)
        B.box((x + rng.uniform(-4, 4), y + rng.uniform(-3, 3), 0.7), (rng.uniform(1.5, 4), rng.uniform(1.2, 2.4), 1.4), st, yaw=rng.uniform(0, 90))
        if k % 3 == 0:
            W.cone((x + 2.6, y + 1.5, 0), 1.0, 0, rng.uniform(2.4, 4.6), N.em("rp_fire", "#ff7a2a", 5.0), sides=6)
            W.cone((x + 2.6, y + 1.7, 0), 0.55, 0, rng.uniform(1.4, 2.4), N.em("rp_fire2", "#ffe08a", 7.0), sides=6)
    B.build()
    W.build(shadows=False)
    R.castle(0, -230, 1.1, 34)
    R.skyline(rng, [(-150, -240, -80), (-150, 80, 240)], hmin=20, hmax=60)
    S.point((0, 5, 9), "#ff9a6a", 1800, 3.0)
    S.point((0, -12, 8), R.PURPLE, 2200, 2.0)
