"""rover_cabin: inside a racing rover, seen through the windscreen (saved set). Seats "cab_l" (x -2.3), "cab_r" (x 2.3),
"cab_mid" (behind, higher) and "cab_one" (a single driver in the middle). Behind them: the big back window. Make it move
with the plan prop "speed_track" (Moon) or "speed_tunnel" (look {"out": "tunnel"}) on a path that slides toward -y.
Look keys: "trim" colour of the rover, "out": "moon"|"tunnel"|"city", "alarm": true (red light)."""
import random

import moon_kit as MK
import sets as S
import sets_school as K
from sets import Batch


def build(rng, lk):
    trim, out = lk.get("trim", "#2f6fed"), lk.get("out", "moon")
    al = lk.get("alarm")
    dark, mid = MK.m("rc_dark", "#222a3a", .5), MK.m("rc_mid", "#47536b", .5)
    tm = MK.m("rc_trim" + trim.strip("#"), trim, .35)
    B = Batch("rc_body")
    B.box((0, -1.5, -.15), (11, 13, .3), dark)
    for sx in (-1, 1):
        B.box((sx * 5.4, -1.5, 1.3), (.5, 13, 2.8), tm)
        B.box((sx * 5.35, -1.5, 2.8), (.7, 13, .25), mid)
        B.box((sx * 5.35, -7.6, 4.6), (.45, .45, 6.4), mid)
        B.box((sx * 5.12, -1.5, 2.2), (.1, 12, .18), MK.em("rc_led" + ("a" if al else ""), "#ff3b4e" if al else MK.CYAN, 3))
    B.box((0, -7.7, 1.3), (11, .5, 2.8), tm)
    B.box((0, -7.6, 7.8), (11.1, .45, .45), mid)
    seats = [(-2.75, 0), (2.75, 0), (0, -3.5)] if not lk.get("single") else [(0, 0)]
    for (x, y) in seats:
        z = 1.5 if y < -1 else 0
        B.box((x, y, .65 + z), (2.6, 2.4, 1.3 + z * 0), mid)
        B.box((x, y - 1.35, 2.5 + z), (2.5, .6, 3.4), dark)
        B.box((x, y - 1.35, 4.4 + z), (1.5, .6, .8), tm)
    if len(seats) > 1:
        B.box((0, -3.5, .5), (3.4, 3, 1.6), dark)
    B.box((0, 3.1, .85), (10.8, 1.5, 1.7), dark)                            # dashboard (low: faces stay clear)
    B.box((0, 3.1, 1.75), (10.8, 1.6, .16), tm)
    B.box((0, 11.5, .75), (10.4, 15.4, 1.3), tm)                             # the bonnet, right up to the camera
    for sx in (-1, 1):
        B.box((sx * 2.2, 11.5, 1.42), (.5, 15.4, .06), mid)
    for i in range(11):
        B.box((-4.6 + i * .92, 2.8, 1.88), (.34, .3, .12), MK.em("rc_b%d" % (i % 4), ("#ff3b4e", "#ffd23f", "#3ddc84", "#4fe3ff")[i % 4], 3))
    B.build()
    if out == "tunnel":
        MK.tube(26, -230, 8, seed=5)
        for (x, y, c) in ((-14, -22, "#4fe3ff"), (14, -44, "#b07bff"), (-12, -80, "#ff8a5c")):
            S.point((x, y, 12), c, 5000, 3)
    else:
        MK.ground(flat=17.0, craters=[(-60, -120, 30, 9), (70, -170, 34, 9)], seed=4)
        for o in S.bpy.data.objects:
            if o.name.startswith("moon_ground"):
                o.location.z = -2.4
            if o.name.startswith("moon_rocks"):
                o.location = (0, -40, -2.4)
        MK.earth((64, -330, 120), 30)
    K.area_light((0, 5.0, 8.2), (7, 4), 620, "#ff9aa0" if al else "#fff2e0")
    S.point((0, 3.6, 2.6), "#ff5a5a" if al else "#9fe8ff", 90, .8)
