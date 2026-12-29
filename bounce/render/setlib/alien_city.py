"""alien_city: the abandoned alien city inside a crater (saved set). Dark plaza with a ring pattern, crater walls. The
towers are plan props so the lights can come on mid-beat: "alien_towers_0" (dark), "_1" (one window), "_2" (ten), "_3"
(all lit) at [0, -95, 0]; the air bubble is "alien_bubble". Look keys: "feature": "door" (three times too tall, three-finger
handle), "stairs", "wall" (the symbol wall) or none, all standing at y -14; "power": true (lit plaza)."""
import random

import moon_kit as MK
import sets as S
from sets import Batch


def build(rng, lk):
    on = bool(lk.get("power"))
    MK.ground(flat=70.0, craters=[], seed=21, amp=.6)
    for o in S.bpy.data.objects:
        if o.name.startswith("moon_rocks"):
            o.location = (0, -190, 0)
    P = Batch("ac_floor")
    dk, dk2 = MK.m("ac_f1", "#3a3f58", .35), MK.m("ac_f2", "#30344b", .35)
    P.cone((0, -14, -.5), 46, 46, .62, dk, sides=48)
    P.build()
    line = MK.em("ac_line_on", "#7df9ff", 3.2) if on else MK.m("ac_line_off", "#565d7c", .4)
    for r in (13, 27, 43):
        MK.ring((0, -14, .16), r, .22, line)
    L = Batch("ac_spokes")
    for i in range(12):
        L.box((0, 0, 0), (.01, .01, .01), line)
    L.build()
    f = lk.get("feature")
    B = Batch("ac_feat")
    a, b, c = MK.m("ac_a", "#4a4f73", .3, spec=.6), MK.m("ac_b", "#626a96", .3, spec=.6), MK.m("ac_gold", "#d9a13a", .25, spec=.8)
    gl = MK.em("ac_glow_on", "#7df9ff", 3.5) if on else MK.m("ac_glow_off", "#6f7aa6", .35)
    if f == "door":
        B.box((0, -16, 13), (24, 3, 26), a)
        B.box((0, -14.3, 11), (15, .6, 22), b)
        B.box((0, -13.9, 11), (.3, .2, 21), MK.m("ac_gap", "#141726", .5))
        for sx in (-1, 1):
            B.box((sx * 9.6, -14.2, 13), (1.2, 1, 26), c)
            B.box((sx * 2.0, -13.6, 9.2), (1.7, .5, 1.9), c)                  # palm plate + three finger slots
            for j in (-1, 0, 1):
                B.box((sx * 2.0 + j * .62, -13.55, 11.0 + (j == 0) * .3), (.42, .5, 2.0), c)
                B.box((sx * 2.0 + j * .62, -13.25, 11.0 + (j == 0) * .3), (.2, .1, 1.6), gl)
        B.box((0, -14, 24), (20, 1.4, 2), c)
    elif f == "stairs":
        for i in range(6):
            B.box((0, -12 - i * 5, (i + 1) * 2.4), (30, 5, (i + 1) * 4.8), (a, b)[i % 2])
            B.box((0, -9.45 - i * 5, (i + 1) * 4.8 - .25), (30, .12, .3), gl)
    elif f == "wall":
        B.box((0, -16, 9), (34, 2, 18), a)
        for sx in (-1, 1):
            B.box((sx * 17, -15.6, 10), (2, 3, 20), b)
        B.box((0, -15.8, 18.4), (36, 3, 1.4), c)
    B.build()
    if f == "wall" and not lk.get("no_symbol"):
        MK.glyph((0, -14.8, 8.6), 5.2, yaw=0, seed=0, on=on)
        for i in range(6):
            MK.glyph(((-13, -9.6, 9.6, 13, -11.3, 11.3)[i], -14.8, (12, 6, 12, 6, 3, 15)[i]), 1.7, yaw=0, seed=i + 1, on=on)
    for i in range(12):                                                    # crater wall all round, behind the towers
        pass
    if on:
        for (x, y) in ((-22, -6), (22, -6), (0, -40)):
            S.point((x, y, 12), "#a9eaff", 5200, 4)
