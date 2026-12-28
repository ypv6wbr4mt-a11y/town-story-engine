"""apartment: Mum and Leo's small apartment high up in the neon city, at night (saved set; metadata in
apartment.json). Built for "time is money".

A small room (x -11..11, y -9..8, 9 high). Back wall (y -9): a big window (x -4..7, z 1.6..8) looking out over the
lit skyscrapers with a pink "HOTEL" neon sign right outside; pink and cyan neon light pours in through it. Left
(x -11): Leo's bed against the wall (plan seat "bed" and "sleep on bed", top z 2.5; mattress x -10.9..-6.3, y -8.2..1), a small shelf.
Right (x 11): a tiny kitchen counter (top z 3.1: plan props "on": "counter"), a kettle, a fridge. A warm floor lamp,
a worn rug. Indoor: every wall and the ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
import neon_kit as N
from sets import Batch, plane, cutaway


def build(rng, lk):
    X, Y0, Y1, H = 11.0, -9.0, 8.0, 9.0
    WX0, WX1, WZ0, WZ1 = -4.0, 7.0, 1.6, 8.0
    plane("ap_floor", -X - 30, Y0 - 30, X + 30, Y1 + 30, 0.0, N.m("ap_floor", "#4a3a3a", 0.45))
    R = Batch("ap_rug")
    R.box((0.5, -2.5, 0.04), (9.0, 7.0, 0.06), N.m("ap_rug", "#3b2f63", 0.9))
    R.box((0.5, -2.5, 0.05), (8.2, 6.2, 0.06), N.m("ap_rug2", "#55408a", 0.9))
    R.build(shadows=False)
    wall = N.m("ap_wall", "#3a4a6b", 0.8)
    trim = N.m("ap_trim", "#232a40", 0.5)

    def wall_group(name, c, size, p, n, extra=None, window=False):
        B = Batch(name)
        if window:
            y = c[1]
            for (a0, a1, z0, z1) in ((-X, WX0, 0, H), (WX1, X, 0, H), (WX0, WX1, 0, WZ0), (WX0, WX1, WZ1, H)):
                B.box(((a0 + a1) / 2, y, (z0 + z1) / 2), (a1 - a0, size[1], z1 - z0), wall)
            fr = N.m("ap_frame", "#15182a", 0.5)
            B.box(((WX0 + WX1) / 2, y + 0.1, WZ0), (WX1 - WX0 + 0.6, 0.8, 0.3), fr)
            B.box(((WX0 + WX1) / 2, y + 0.1, WZ1), (WX1 - WX0 + 0.6, 0.8, 0.3), fr)
            for x in (WX0, (WX0 + WX1) / 2, WX1):
                B.box((x, y + 0.1, (WZ0 + WZ1) / 2), (0.3, 0.8, WZ1 - WZ0), fr)
            B.box(((WX0 + WX1) / 2, y + 0.55, WZ0 - 0.1), (WX1 - WX0 + 1.0, 0.9, 0.2), N.m("ap_sill", "#2a2f48", 0.5))
        else:
            B.box((c[0], c[1], H / 2), (size[0], size[1], H), wall)
        B.box((c[0], c[1], 0.3), (size[0] + 0.05, size[1] + 0.1, 0.6), trim)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def left(B):                                         # Leo's bed
        wood = N.m("ap_bed", "#4b3426", 0.6)
        B.box((-8.6, -3.6, 0.85), (4.8, 9.6, 1.7), wood)
        B.box((-8.6, -3.6, 2.1), (4.6, 9.2, 0.8), N.m("ap_mattress", "#d8d4e6", 0.8))
        B.box((-8.6, -2.0, 2.55), (4.8, 6.4, 0.2), N.m("ap_blanket", "#2c6ec9", 0.8))
        B.box((-8.6, -7.4, 2.75), (3.4, 1.4, 0.6), N.m("ap_pillow", "#f1ecff", 0.8))
        B.box((-8.6, -8.55, 2.6), (4.8, 0.4, 5.2), wood)                # headboard against the back wall
        B.box((-10.7, 4.5, 5.6), (0.6, 4.0, 0.25), wood)          # shelf
        for k, c in enumerate(("#ef4444", "#22c55e", "#3b82f6", "#eab308")):
            B.box((-10.6, 3.2 + k * 0.7, 6.25), (0.5, 0.45, 1.1), N.m("ap_book%d" % k, c, 0.7))

    def right(B):                                        # kitchen
        B.box((9.6, -3.0, 1.5), (2.6, 7.0, 3.0), N.m("ap_cab", "#2e3550", 0.5))
        B.box((9.6, -3.0, 3.1), (2.9, 7.3, 0.2), N.m("ap_top", "#c9c6d6", 0.35))
        B.box((9.8, 3.6, 3.4), (2.2, 2.6, 6.8), N.m("ap_fridge", "#cfd3e0", 0.3))
        B.box((8.65, 3.6, 4.4), (0.12, 0.2, 1.2), N.m("ap_handle", "#7a7f90", 0.3))
        B.box((9.4, -5.0, 3.7), (0.9, 0.9, 1.0), N.m("ap_kettle", "#e0475b", 0.35))
        B.box((10.6, -3.0, 6.2), (0.6, 6.0, 2.0), N.m("ap_upper", "#2e3550", 0.5))

    def front(B):                                        # the front door (seen on reverse shots)
        B.box((6.0, Y1 - 0.25, 3.6), (3.6, 0.3, 7.2), N.m("ap_door", "#5a3d2e", 0.6))
        B.box((4.6, Y1 - 0.45, 3.5), (0.25, 0.2, 0.25), N.m("ap_knob", "#d4a017", 0.3))
        B.box((-5.0, Y1 - 0.2, 5.0), (3.0, 0.1, 2.0), N.m("ap_photo", "#f2e6c9", 0.6))

    wall_group("ap_back", (0, Y0 - 0.25), (2 * X, 0.5), (0, Y0, 0), (0, 1, 0), window=True)
    wall_group("ap_front", (0, Y1 + 0.25), (2 * X, 0.5), (0, Y1, 0), (0, -1, 0), front)
    wall_group("ap_left", (-X - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (-X, 0, 0), (1, 0, 0), left)
    wall_group("ap_right", (X + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X, 0, 0), (-1, 0, 0), right)
    C = Batch("ap_ceiling")
    C.box((0, 0, H + 0.2), (2 * X + 40, Y1 - Y0 + 40, 0.4), N.m("ap_ceil", "#2a2f46", 0.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    # floor lamp (warm) by the bed
    L = Batch("ap_lamp")
    L.box((-4.8, 5.4, 2.5), (0.25, 0.25, 5.0), N.m("ap_lamp_pole", "#1c1c24", 0.4))
    L.cone((-4.8, 5.4, 4.8), 0.9, 0.5, 1.1, N.em("ap_shade", "#ffcf8a", 1.6), sides=14)
    L.build()
    S.point((-4.8, 5.4, 5.0), "#ffc27a", 300.0, 0.8)

    # outside the window: the city far below and around (lit towers), the HOTEL neon right outside
    B, W = Batch("ap_out_body"), Batch("ap_out_win")
    for (x, y, w, h) in ((-26, -40, 16, 70), (-6, -55, 14, 95), (10, -38, 12, 60), (26, -60, 18, 110),
                         (44, -42, 14, 80), (-44, -58, 18, 100), (2, -90, 20, 140), (-20, -100, 16, 120)):
        N.tower(B, W, x, y, w, 14, h, rng, faces=("+y",), lit=0.6, floor=2.6, col=2.2,
                crown=rng.choice([N.NEON["pink"], N.NEON["cyan"], None]))
    B.build()
    W.build(shadows=False)
    for z in (-20.0,):
        plane("ap_city_floor", -200, -300, 200, Y0 - 1, z, N.m("ap_far_ground", "#100e22", 0.6))
    for (x0, x1, y, z, c) in ((-30, 30, -26, 4, N.NEON["pink"]), (-30, 30, -34, 10, N.NEON["cyan"]),
                              (-30, 30, -46, 2, N.NEON["purple"])):
        N.strip(x0, y, x1, y + 2, z, c, sag=2.0, n=14)
    N.sign("HOTEL", (9.0, -15.0, 6.0), 1.8, N.NEON["pink"], panel="#0a0a16")
    K.area_light((1.5, Y0 + 0.6, 4.8), (11.0, 6.4), 900.0, "#ff6fc8", shadow=False, rot=(math.radians(90), 0, 0))
    S.point((5.0, Y0 + 2.0, 6.5), N.NEON["cyan"], 500.0, 1.5)
    S.point((0.0, 3.0, 8.0), "#b6a8ff", 400.0, 2.0)
    N.glow_streak(1.5, Y0 + 3.0, 10.0, 5.0, "#ff6fc8", alpha=0.12)
