"""Kael's home at night: his bed (left), window with the city outside, birthday corner on the right, door (saved set; metadata in raven_home.json). Built for "Every Child Is Born With a Curse"."""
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
    rng = random.Random(9)
    X0, X1, Y0, Y1, H = -13.0, 13.0, -10.0, 9.0, 11.0

    def back(B, W):
        sky = N.em("rho_sky", "#2b2060", 1.1)
        B.box((0, Y0 + 0.2, 6.2), (7.6, 0.4, 6.4), N.m("rho_fr", "#5b4030", 0.6))
        W.box((0, Y0 + 0.45, 6.2), (6.6, 0.1, 5.4), sky)
        for k in range(9):                                       # tiny town outside
            x, h = -2.9 + k * 0.72, rng.uniform(1.0, 3.2)
            B.box((x, Y0 + 0.55, 3.6 + h / 2), (0.62, 0.1, h), N.m("rho_t", "#120e24", 0.8))
            W.box((x, Y0 + 0.62, 3.9 + h * 0.5), (0.16, 0.05, 0.3), N.em("rk_win_a", "#ffb861", 1.9))
        for x in (0,):
            B.box((x, Y0 + 0.66, 6.2), (0.25, 0.15, 5.4), N.m("rho_fr", "#5b4030", 0.6))
        B.box((0, Y0 + 0.66, 6.2), (6.6, 0.15, 0.25), N.m("rho_fr", "#5b4030", 0.6))
        for sx in (-1, 1):
            B.box((sx * 4.1, Y0 + 0.7, 6.0), (1.6, 0.4, 7.4), N.m("rho_cur", "#4c1d95", 0.95))
        if lk.get("party"):
            cols = ("#ff5fa8", "#5ad1ff", "#ffd23f", "#a855f7", "#4ade80")
            for k in range(15):
                u = -9.8 + k * 1.4
                W.cone((u, Y0 + 1.0, 9.6 - 0.9 * math.sin(math.pi * k / 14) - 0.9), 0.05, 0.55, 0.9, N.em("rho_flag%d" % (k % 5), cols[k % 5], 1.3), sides=4)
            for (x, z, c) in ((-7.4, 7.2, 0), (-8.8, 6.0, 1), (7.4, 7.4, 2), (8.8, 6.2, 3), (9.8, 7.9, 4)):
                o = FX.ball(N.em("rho_bal%d" % c, cols[c], 1.0))
                o.location, o.scale, o.hide_render = (x, Y0 + 1.6, z), (0.8, 0.8, 1.0), False
    R.room(X0, X1, Y0, Y1, H, dict(back=back, right=lambda B, W: (B.box((X1 - 0.3, 2.5, 3.9), (0.5, 4.2, 7.8), N.m("ry_door", "#3b2437", 0.5)),
                                                                   W.box((X1 - 0.6, 2.5, 0.25), (0.1, 4.0, 0.12), N.em("rk_win_a", "#ffb861", 1.9)))),
           floor="#4a3540", arches=False, wall=N.m("rho_wall", "#544a78", 0.9))
    B = Batch("rho_bed")
    wood, sheet = N.m("rho_wood", "#5b3a2c", 0.6), N.m("rho_sheet", "#5b4bb0", 0.9)
    B.box((-8.6, -3.0, 0.9), (6.2, 10.4, 1.4), wood)
    B.box((-8.6, -3.0, 1.95), (5.9, 10.0, 1.0), sheet)
    B.box((-8.6, -8.4, 2.4), (6.4, 0.5, 4.8), wood)
    B.box((-8.6, -6.9, 2.6), (3.6, 1.8, 0.4), N.m("rho_pil", "#e6def8", 0.9))
    B.build()
    Q = Batch("rho_rug")
    Q.cone((2.0, -1.0, 0.02), 5.4, 5.4, 0.05, N.m("rho_rug", "#5a2e74", 0.95), sides=28)
    Q.build(shadows=False)
    P = Batch("rho_side")
    P.box((-4.2, -7.6, 1.4), (1.8, 1.8, 2.8), wood)
    P.cone((-4.2, -7.6, 2.8), 0.3, 0.3, 0.8, N.m("rk_brass", "#b08d3a", 0.3), sides=10)
    P.cone((-4.2, -7.6, 3.5), 0.9, 0.55, 1.1, R.lamp_mat("#ffc27a", 3.0), sides=14)
    P.box((10.8, -7.6, 3.4), (3.4, 2.2, 6.8), wood)
    P.build()
    S.point((-4.2, -6.6, 5.0), "#ffb878", 900, 1.0)
    S.point((3, 1, 8.5), "#ffd2a8", 1500, 2.0)
    S.point((0, 6, 7), "#b9a8ff", 700, 2.0)
