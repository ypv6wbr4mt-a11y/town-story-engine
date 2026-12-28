"""moon_stadium: a football stadium inside a Moon dome (saved set). Green pitch, the goal behind the stage at y -20
(posts x -7..7, bar z 7), packed stands on three sides, floodlights, the glass dome and stars above."""
import moon_kit as MK
import sets as S
import sets_school as K
from sets import Batch, plane


def build(rng, lk):
    plane("st_out", -170, -170, 170, 170, -.05, MK.m("st_out", "#9aa8bd", .6))
    G = Batch("st_pitch")
    for i in range(14):
        G.box((0, 34 - i * 5, 0), (64, 5, .04), MK.m("st_g%d" % (i % 2), ("#3fae4f", "#4bbf5a")[i % 2], .9))
    ln = MK.m("st_line", "#ffffff", .8)
    for (x, y, w, d) in ((0, -20, 64, .35), (0, -8, 30, .35), (-15, -14, .35, 12), (15, -14, .35, 12), (-32, 8, .35, 56), (32, 8, .35, 56)):
        G.box((x, y, .04), (w, d, .03), ln)
    G.build(shadows=False)
    Q = Batch("st_goal")
    for x in (-7, 7):
        Q.box((x, -20, 3.5), (.35, .35, 7), ln)
    Q.box((0, -20, 7), (14.35, .35, .35), ln)
    net = MK.m("st_net", "#c9d6e6", .9)
    for i in range(29):
        Q.box((-7 + i * .5, -23, 3.4), (.04, .04, 6.8), net)
    for i in range(14):
        Q.box((0, -23, .3 + i * .5), (14, .04, .04), net)
    Q.build()
    B, C = Batch("st_stand"), Batch("st_fans")
    step = MK.m("st_step", "#7f8da4", .7)
    cols = [MK.m("fan%d" % i, c, .7) for i, c in enumerate(("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#f472b6", "#f8fafc", "#a855f7", "#fb923c"))]
    skin = [MK.m("fsk%d" % i, c, .7) for i, c in enumerate(("#f2c9a0", "#c68a5e", "#8d5a3b", "#f5cdb0"))]
    for r in range(11):
        z, o = 2 + r * 1.9, r * 2.6
        B.box((0, -31 - o, z / 2), (96 + o, 2.6, z), step)
        for sx in (-1, 1):
            B.box((sx * (40 + o), 6, z / 2), (2.6, 78, z), step)
        for i in range(int((92 + o) / 1.9)):
            if rng.random() < .85:
                x = -(92 + o) / 2 + i * 1.9
                h = rng.choice((0, 0, .4, .9))
                C.box((x, -31 - o, z + .8 + h), (1.2, .7, 1.6), rng.choice(cols))
                C.box((x, -31 - o, z + 2.1 + h), (.8, .8, .8), rng.choice(skin))
        for sx in (-1, 1):
            for i in range(38):
                if rng.random() < .8:
                    y, h = -30 + i * 2.0, rng.choice((0, 0, .4, .9))
                    C.box((sx * (40 + o), y, z + .8 + h), (.7, 1.2, 1.6), rng.choice(cols))
                    C.box((sx * (40 + o), y, z + 2.1 + h), (.8, .8, .8), rng.choice(skin))
    B.build(); C.build(shadows=False)
    MK.dome_shell(0, 0, 130, squash=.62, ribs=22, rings=7, rib=.9, strength=1.0, a0=.02, a1=.16)
    MK.earth((80, -330, 190), 32)
    L = Batch("st_light")
    for x in (-46, 46):
        L.box((x, -58, 24), (1.2, 1.2, 48), step)
        L.box((x, -57, 47), (12, 1.2, 7), MK.em("st_flood", "#fff8e6", 6))
    L.build()
    MK.sign("DOME 12   0 : 0   DOME 4", (0, -62, 31), 3.0, "#ffd23f")
