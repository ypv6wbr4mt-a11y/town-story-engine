"""dome_edge: the quiet park at the edge of the dome at night (saved set). Dark grass, a low white wall to sit on
(seat "ledge1"/"ledge2", top z 1.5, y -5), then the tall glass wall of the dome (y -8) with the grey Moon outside, a big
blue Earth and stars. Small lamps."""
import random

import moon_kit as MK
import sets as S
from sets import Batch, plane


def build(rng, lk):
    plane("de_grass", -90, -7.6, 90, 80, 0, S._noise_mat("de_grass", "#3c8a55", "#2f7348", scale=60, rough=.95))
    MK.ground(flat=8.0, craters=[(-26, -52, 14, 5), (30, -80, 20, 6)], seed=9, amp=1.0)
    g = [o for o in S.bpy.data.objects if o.name.startswith("moon_ground")][0]
    g.location = (0, -30, -1.2)
    for o in S.bpy.data.objects:
        if o.name.startswith("moon_rocks"):
            o.location = (0, -80, -1.2)
    MK.earth((22, -200, 62), 24)
    MK.city(-105, -290, 30, random.Random(3))
    B = Batch("de_wall")
    w = MK.m("mk_white", "#e8edf5", .45)
    B.box((0, -5.2, .7), (120, 1.8, 1.4), w)
    B.box((0, -4.2, .25), (120, .1, .2), MK.em("de_glow", MK.CYAN, 3))
    B.box((0, -8, .6), (180, 1.0, 1.2), MK.m("mk_grey", "#9aa8bd", .5))
    for i in range(-6, 7):                                                # the leaning frame of the dome
        for j in range(8):
            B.box((i * 11, -8 + j * j * .16, 1.5 + j * 4.2), (.45, .5 + j * .1, 4.4), MK.m("de_frame", "#b9c7dc", .4))
    for j in (3, 6):
        B.box((0, -8 + j * j * .16, 1.5 + j * 4.2), (180, .4, .4), MK.m("de_frame", "#b9c7dc", .4))
    B.build()
    gl = S.plane("de_glass", -90, 0, 90, 34, 0, MK.glass("de_glassmat", "#8fdcff", .05, .16, .8))
    gl.rotation_euler = (1.5708 - .18, 0, 0)
    gl.location = (0, -8.2, 0)
    gl.visible_shadow = False
    for (x, y) in ((-17, 2), (16, 1), (-34, 4), (33, 5)):
        T = Batch("de_tree")
        MK.tree(T, x, y, 1.0, rng)
        S.occluder(T.build())
    for x in (-9.5, 10.5):
        P = Batch("de_lamp")
        P.box((x, -2.6, 1.5), (.3, .3, 3), MK.m("mk_grey", "#9aa8bd", .5))
        P.box((x, -2.6, 3.2), (.8, .8, .6), MK.em("de_lampglow", "#ffd9a0", 6))
        S.occluder(P.build())
        S.point((x * .8, 1.0, 4.2), "#ffcf95", 420, .8)
    S.point((0, -4, 7), "#9fd8ff", 500, 2)
    C, W = Batch("de_city"), Batch("de_citywin")                          # the city behind the camera
    for i in range(9):
        MK.tower(C, W, -72 + i * 18, 150 + (i % 2) * 8, 14, 12, 26 + (i * 31) % 34, rng, faces=("-y",), lit=True, share=.45)
    C.build(); W.build(shadows=False)
