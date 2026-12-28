"""dome_city: inside Dome Twelve, the main square (saved set). White towers with teal windows, bubble trees, the glass
dome and black space above. City Hall at the back (y -30) with the Mayor's balcony: deck top z 9, x -8..8, y -26.5..-20
(stand him at [0, -22, 0, -9]: the 4th value -9 lifts him onto it). SCHOOL on the left, MOON MALL on the right.
Look keys: "power": "off" (windows, signs and lamps dark: use with look base "dome_night"), "hall": false (open square
with a tall avenue instead of City Hall)."""
import moon_kit as MK
import sets as S
import sets_school as K
from sets import Batch, plane


def build(rng, lk):
    on = lk.get("power") != "off"
    plane("dome_floor", -170, -190, 170, 110, 0, K.checker_mat("dome_tiles", "#cfd8e6", "#bcc8da", 4.0, rough=.35))
    MK.dome_shell(0, -30, 150, squash=.8, ribs=22, rings=8, rib=1.0, glow="#7fdcff" if on else "#2c3a57",
                  strength=1.0 if on else .5, a0=.02, a1=.16)
    MK.earth((85, -330, 210), 30)
    G = Batch("dome_road")
    G.box((0, 17, .03), (300, 9, .06), MK.m("dome_road", "#49546a", .4))
    for x in range(-80, 81, 8):
        G.box((x, 17, .07), (4, .3, .04), MK.em("dome_dash", MK.CYAN, 1.6) if on else MK.m("dome_dash_off", "#6b7890"))
    G.cone((0, -9, .02), 9, 9, .05, MK.m("dome_ring1", "#9fb3cf", .4), 40)
    G.cone((0, -9, .06), 8, 8, .05, MK.m("dome_ring2", "#dfe7f2", .4), 40)
    G.build(shadows=False)
    B, W = Batch("dome_body"), Batch("dome_win")
    spots = [(-58, -52, 20, 62), (-34, -66, 18, 84), (36, -68, 19, 78), (60, -50, 22, 58), (-84, -30, 22, 70), (86, -28, 22, 66),
             (-10, -95, 22, 104), (18, -100, 22, 90), (-62, -92, 24, 96), (64, -96, 24, 100), (-100, -70, 24, 80), (104, -72, 24, 84)]
    for (x, y, w, h) in spots:
        MK.tower(B, W, x, y, w, w * .8, h * .82, rng, faces=("+y", "+x", "-x"), lit=on, floor=3.2, col=2.8)
    for i in range(14):                                                  # behind the camera
        x = -120 + i * 18
        MK.tower(B, W, x, 48 + (i % 3) * 7, 14, 12, 24 + (i * 37) % 40, rng, faces=("-y",), lit=on, floor=3.2, col=2.8)
    white, grey = MK.m("mk_white", "#e8edf5", .45), MK.m("mk_grey", "#9aa8bd", .5)

    def shop(x0, x1, y, h, name, color, yaw=0):
        cx, w = (x0 + x1) / 2, x1 - x0
        B.box((cx, y - 5, h / 2), (w, 10, h), white)
        B.box((cx, y + .1, h - .5), (w + .4, .5, 1.0), MK.em("shop_" + color.strip("#"), color, 2.2) if on else grey)
        n = int(w // 4)
        for i in range(n):
            B.box((x0 + (i + .5) * w / n, y + .1, 2.8), (w / n - .8, .2, 4.6), MK.em("shop_glass", "#ffe9bd", 1.1) if on else MK.m("mk_win_off", "#1a2233", .15))
        MK.sign(name, (cx, y + .5, h - 2.6), 1.7, color, lit=on)
    shop(-44, -17, -16, 11, "SCHOOL", "#ffb84d")
    shop(17, 44, -16, 11, "MOON MALL", "#ff6fb5")
    if lk.get("hall", True):
        B.box((0, -33, 13), (27, 14, 26), white)
        B.box((0, -33, 27), (19, 11, 3), grey)
        B.box((0, -33, 30), (8, 8, 5), white)
        for x in (-11, -5.5, 5.5, 11):
            B.box((x, -25.7, 4.4), (1.3, 1.3, 8.8), grey)
        B.box((0, -23.2, 8.6), (18, 6.6, .8), grey)                       # the balcony
        for x in range(-9, 10, 2):
            B.box((x, -20.1, 9.9), (.22, .22, 1.8), white)
        B.box((0, -20.1, 10.9), (18.4, .4, .3), MK.em("hall_rail", MK.CYAN, 2.5) if on else grey)
        B.box((0, -25.9, 13), (5, .3, 8), MK.em("hall_door", "#ffe2ab", 1.4) if on else MK.m("mk_win_off", "#1a2233", .15))
        for x in (-9.3, 9.3):
            B.box((x, -25.9, 15), (3.6, .2, 14), MK.m("hall_flag", "#5b35c9", .8))
            B.cone((x, -25.7, 17), 0, 0, 0, white, 3)
            K.text(lk.get("number", "12"), (x, -25.7, 17), 2.6, "#ffffff", extrude=.03)
        MK.sign(lk.get("title", "DOME TWELVE"), (0, -25.6, 21), 2.1, MK.CYAN, lit=on)
    B.build()
    W.build(shadows=False)
    for (x, y) in ((-13, -14), (13, -14), (-52, 8), (52, 8), (-46, -11), (46, -11), (-14, -28.5), (14.5, -28.5)):
        T = Batch("dome_tree")
        MK.tree(T, x, y, 1.05, rng)
        S.occluder(T.build())
    for (x, y) in ((-19, -11), (19, -11), (-43, 11), (43, 11)):
        P = Batch("dome_lamp")
        P.box((x, y, 4), (.35, .35, 8), grey)
        P.box((x, y, 8.3), (1.3, 1.3, .7), MK.em("dome_lamp", "#fff2cf", 5) if on else grey)
        S.occluder(P.build())
