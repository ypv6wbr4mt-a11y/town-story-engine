"""Ravenwood town square in the storm: the statue of the old king (0, -22), fountain (14, -7), purple lamps, gothic skyscrapers, the giant castle behind (saved set; metadata in raven_square.json). Built for "Every Child Is Born With a Curse"."""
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
    rng = random.Random(12)
    R.ground(tint="#34304f")
    G = Batch("rs_ring")
    for r, n in ((15.0, 40), (27.0, 64)):                       # paving rings round the statue
        for k in range(n):
            a = 2 * math.pi * k / n
            G.box((r * math.cos(a), -22 + r * math.sin(a), 0.02), (2 * math.pi * r / n * 0.86, 0.7, 0.04), N.m("rs_pave", "#4a4468", 0.35), yaw=math.degrees(a) + 90)
    G.build(shadows=False)
    B, W = Batch("rs_b"), Batch("rs_w")
    for sx in (-1, 1):
        y = 62.0
        while y > -120:
            d = rng.uniform(18, 26)
            w = 22.0
            R.tower(B, W, sx * (36 + w / 2), y - d / 2, w, d - 1, rng.uniform(52, 120), rng, faces=("-x" if sx > 0 else "+x", "+y", "-y"))
            y -= d
    for x in (-86, -60, 60, 86):
        R.tower(B, W, x, -134, 22, 20, rng.uniform(70, 130), rng)
    B.build()
    W.build(shadows=False)
    R.skyline(rng, [(-170, -250, -70), (-175, 70, 250), (-215, -330, -90), (-215, 90, 330)])
    R.skyline(rng, [(96, -150, 150)], faces=("-y",), hmin=50, hmax=110)
    if lk.get("wide"):                                          # the city from the air
        R.skyline(rng, [(-60, -330, -80), (-60, 80, 330), (0, -330, -80), (0, 80, 330), (60, -300, -80), (60, 80, 300)], hmin=40, hmax=120)
    R.castle(0, -285, 1.25, 46)
    if lk.get("statue") != "gone":
        R.statue(0, -22)
    R.fountain(14, -7)
    mode = lk.get("fountain", "water")                          # "water" | "stone" | "both" (fx "swap" changes it)
    if mode != "stone":
        F = Batch("rs_water")
        F.cone((14, -7, 2.0), 4.0, 4.0, 0.1, N.em("rs_water", "#4cc9ff", 1.3), sides=16)
        for k in range(8):
            a = 2 * math.pi * k / 8
            for j in range(5):
                r = 1.7 + 0.32 * j
                F.box((14 + r * math.cos(a), -7 + r * math.sin(a), 5.2 - 0.16 * j * j - 0.1 * j), (0.22, 0.22, 0.6), N.em("rs_water2", "#a5e4ff", 1.6))
        F.build(shadows=False)
    if mode != "water":
        F = Batch("rs_black")
        bk = N.m("rs_blackstone", "#0d0b14", 0.35)
        F.cone((14, -7, 2.0), 4.0, 4.0, 0.12, bk, sides=16)
        for k in range(8):
            a = 2 * math.pi * k / 8
            F.cone((14 + 2.6 * math.cos(a), -7 + 2.6 * math.sin(a), 2.0), 0.5, 0.0, 2.6, bk, sides=5)
            for j in range(5):
                r = 1.7 + 0.32 * j
                F.box((14 + r * math.cos(a), -7 + r * math.sin(a), 5.2 - 0.16 * j * j - 0.1 * j), (0.3, 0.3, 0.7), bk)
        F.build(shadows=False)
    for (x, y) in ((-11, -12), (11, -15), (-20, 2), (21, 4), (-20, -30), (20, -32), (-20, -62), (20, -62), (-20, 28), (20, 30)):
        R.lamp(x, y, light=1500 if abs(x) < 12 else 0)
    S.point((0, -14, 5), R.PURPLE, 1100, 2.0)
    S.point((0, 8, 12), "#b9a8ff", 1500, 3.0)
