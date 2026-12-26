"""THE PRICE OF CRIME: the whole film as data (times are film seconds). Run: python film.py -> bakes one json per part.

A part = one place: who stands where (place), what they do (do), the camera moves (shots) and the weather (web).
A shot: (start, pos A, look A, pos B, look B, fov A, fov B, options); it lasts until the next shot starts."""
import json, math, os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "price_of_crime"); sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
import plan_story as PS  # noqa: E402
FPS, END = 24, 120.0
TALK = dict(mad="madtalk", sly="slytalk", smug="slytalk", evil="slytalk", worry="worrytalk", worried="worrytalk", fear="feartalk", terror="feartalk", shock="feartalk")
# scene number -> start (the scene clips are cut here)
SCENE_T = [0.0, 12.0, 21.75, 31.25, 40.75, 51.25, 61.0, 71.5, 82.0, 91.5, 100.75, 110.0, END]
# line -> film time (who speaks)
LINES = {"n1a": (1.6, None), "n1b": (5.7, None), "n2a": (12.9, None), "n2b": (17.0, None), "v3": (26.9, "victor"),
         "j4": (36.4, "jay"), "r5": (42.95, "ryan"), "l5": (48.95, "lena"), "r6": (54.75, "ryan"), "n6": (57.7, None),
         "m7": (66.2, None), "v7": (69.1, "victor"), "n8": (76.0, None), "a9": (85.5, "aide"), "m9": (88.5, "mayor"),
         "r10": (98.9, "ryan"), "j11": (107.4, "jay"), "u12a": (111.3, None), "j12": (113.65, "jay"), "u12b": (114.65, None)}
CREW = ["victor", "jay", "mayor", "duo", "mayor_live", "crook1", "crook2", "c3", "c4", "c5", "c6", "c7", "c8"]
CAST = dict(victor="poc_victor", jay="poc_jay", ryan="poc_ryan", lena="poc_lena", mayor="mayor", aide="teacher", cop1="poc_cop1", cop2="poc_cop2",
            boss1="poc_crook1", boss2="poc_crook2", star1="tess", star2="principal", stranger="poc_shadow", shade="poc_crook1")
V = lambda *a: list(a)  # noqa: E731
BB = V(0, -95, 40)                                        # the giant billboard
PARTS = [
 # ------------------------------------------------ 1: the dive
 dict(id="s01", set="city", t=(0, 12.0), web=dict(photos=[], clouds=1, c=dict(on=8.55), cars=14, people=420, fade=[[0, 0], [.42, 0], [.45, 1]],
        lightning=[[.45, 1], [2.3, .7], [4.25, .5], [8.5, .8], [10.7, .55]], near=[dict(n=16, area=[-18.2, -58, -13.4, -8], look=[0, -95], cheer=.5), dict(n=16, area=[13.4, -58, 18.2, -8], look=[0, -95], cheer=.5, seed=9)],
        helis=[dict(c=[0, -58, 74], r=17, ry=.8, aim=[0, -70, 0], v=.8, s=1.1), dict(c=[10, 60, 120], r=30, aim=[0, 0, 0], v=.5, ph=2, s=1.2), dict(c=[-6, -78, 96], r=22, ry=.4, aim=[0, -40, 0], v=-.7, ph=4)]),
      shots=[(0, V(-46, 330, 205), V(8, -60, 95), V(-30, 262, 192), V(6, -60, 92), 62, 58, dict(roll=(-3, 0), fog=.34)),
             (2.35, V(-14, 236, 232), V(0, -40, 40), V(-4, 150, 142), V(0, -70, 30), 66, 74, dict(roll=(9, -4), fog=.5, ease="in")),
             (4.25, V(7, 128, 118), V(-4, -40, 34), V(-3, 52, 40), V(0, -95, 26), 74, 70, dict(roll=(-13, 7), fog=.7)),
             (6.3, V(-2.0, 50, 13), V(0, -95, 20), V(0, 6, 3.4), V(0, -95, 24), 64, 60, dict(roll=(4, 0))),
             (8.35, V(0, -12, 24), BB, V(0, -40, 36), BB, 56, 56, dict(kick=1)),
             (10.1, V(-7.6, -27, 1.5), V(1, -95, 38), V(-5.6, -36, 2.0), V(0, -95, 40), 74, 68, dict(roll=(-6, -2)))]),
 # ------------------------------------------------ 2: the square
 dict(id="s02", set="square", t=(12.0, 21.75), web=dict(photos=[], c=dict(t0=1.15, step=.38), people=1900, cheer=.65, cash=dict(x=[-15, 15], y=[-46, -29], n=200, z=2), lightning=[[2.6, .5], [7.4, .7]],
        keep=[[0, 2, 9], [0, -34, 14.5], [-14, 12, 5], [5, -18, 7]], near=[dict(n=22, area=[-13, -17, 13, -5], look=[0, -36], cheer=.8, keep=[[5, -18, 6]], face=["joy", "happy", "scream"])],
        helis=[dict(c=[0, -34, 62], r=26, aim=[0, -34, 0], v=.6), dict(c=[-20, 0, 74], r=30, aim=[0, 0, 0], v=-.5, ph=3)]), lift=dict(victor=3.1, star1=3.1, star2=3.1), arms=[('victor', 17.0, 22, 160, 160), ('star1', 17.4, 22, None, 150), ('star2', 17.6, 22, 150, None)],
      place=dict(victor=[0, -34, 0], star1=[-4.2, -34.4, 10], star2=[4.2, -34.4, -10]),
      do=[("victor", "face", 12.0, dict(face="smug")), ("star1", "face", 12.0, dict(face="grin")), ("star2", "face", 12.0, dict(face="smug")), ("victor", "pose", 17.0, dict(pose={"rarm.swing": 165, "rarm.raise": -12}, face="smug")), ("victor", "pose", 18.3, dict(pose={"larm.swing": 165, "larm.raise": -12}, face="grin")), ("star1", "wave", 16.9, dict(face="happy")), ("star2", "wave", 17.2, dict(face="grin", side="l")), ("star1", "hop", 18.6, {}), ("star2", "hop", 18.9, {})],
      shots=[(12.0, V(-33, 44, 30), V(-2, -50, 22), V(-9, 26, 17), V(0, -50, 27), 60, 56, dict(roll=(-5, 0))),
             (14.3, V(-3, 12, 14), V(0, -50, 26), V(0, -1, 25), V(0, -50, 27.4), 58, 58, {}),
             (16.7, V(8.5, -20.5, 8.6), V(0, -34, 7.4), V(3.5, -20.8, 8.0), V(0, -34, 7.2), 46, 40, {}),
             (19.2, V(4, -15, 8.6), V(0, -34, 12), V(-4, 4, 15), V(0, -44, 21), 66, 62, dict(roll=(4, -2)))]),
 # ------------------------------------------------ 3: the penthouse
 dict(id="s03", set="penthouse", t=(21.75, 31.25), web=dict(photos=[], c=dict(t0=.15, d=1.3), lightning=[[2.55, .8], [6.9, .6]], helis=[dict(c=[0, -48, 14], r=26, ry=.3, aim=[0, -30, 0], v=.5, sw=6)]),
      place=dict(victor=[0, -5, 12]), do=[("victor", "face", 21.75, dict(face="smug")), ("victor", "look", 24.15, dict(turn=-25, nod=14)), ("victor", "phone", 25.35, dict(ring=24.2, until=31.2)), ("victor", "look", 25.5, dict(turn=0, nod=0)), ("victor", "face", 25.6, dict(face="sly")), ("victor", "face", 26.4, dict(face="mad")), ("victor", "look", 28.6, dict(turn=16, nod=-2)), ("victor", "face", 30.4, dict(face="evil"))],
      shots=[(21.75, V(8, 14, 5.5), V(0, -13, 9.0), V(3.4, 9.5, 6.2), V(0, -12, 8.6), 62, 58, dict(roll=(4, 0))),
             (23.95, V(-6.5, 5.5, 2.0), V(0, -6, 5.6), V(-4.6, 4.6, 2.6), V(0, -6, 5.4), 56, 50, {}),
             (26.0, V(5.4, 3.4, 4.6), V(.2, -5, 4.7), V(3.2, 2.6, 4.7), V(.2, -5, 4.7), 42, 38, dict(dof=.6)),
             (28.5, V(-3.4, 1.6, 4.4), V(0, -5, 4.7), V(-1.6, 1.0, 4.7), V(.1, -5, 4.8), 40, 34, dict(dof=.6))]),
 # ------------------------------------------------ 4: the poor district
 dict(id="s04", set="alley", t=(31.25, 40.75), web=dict(photos=["victor"], lightning=[[2.0, .6], [8.15, .9]], people=9),
      place=dict(jay=[0, -10, 0]), do=[("jay", "walk", 31.25, dict(to=[0, 2.4])), ("jay", "face", 31.25, dict(face="sad")), ("jay", "turn", 34.55, dict(yaw=172)), ("jay", "look", 35.0, dict(nod=-10)), ("jay", "face", 35.7, dict(face="neutral")), ("jay", "face", 39.1, dict(face="sly"))],
      shots=[(31.25, V(6, 30, 27), V(0, -60, 25), V(2.5, 21, 8), V(0, -40, 9), 58, 56, dict(roll=(5, 0))),
             (33.0, V(3.4, 9.5, 1.6), V(0, -3, 4.2), V(2.2, 10.2, 2.4), V(0, 1, 4.1), 50, 46, {}),
             (34.7, V(4.6, 11, 2.0), V(-.5, -30, 14), V(3.2, 9.5, 2.6), V(-.3, -40, 18), 62, 58, {}),
             (36.25, V(-3.2, -6.6, 3.9), V(0, 2.4, 4.6), V(-1.6, -5.4, 4.2), V(0, 2.4, 4.6), 42, 38, dict(dof=.5, az=30)),
             (39.0, V(2.4, -3.6, 4.0), V(0, 2.4, 4.7), V(1.2, -2.8, 4.3), V(0, 2.4, 4.75), 38, 32, dict(dof=.6, az=-30))]),
 # ------------------------------------------------ 5: police HQ
 dict(id="s05a", set="hqfront", t=(40.75, 42.9), web=dict(photos=[], lightning=[[.5, .8]], helis=[dict(c=[0, -34, 52], r=22, aim=[0, -20, 0], v=.7)]),
      shots=[(40.75, V(-15, 32, 3.0), V(0, -40, 26), V(-4, 21, 9), V(0, -40, 28), 66, 60, dict(roll=(-5, 0)))]),
 dict(id="s05b", set="hqroom", t=(42.9, 51.25), web=dict(photos=CREW, lightning=[[4.6, .5]]),
      place=dict(ryan=[-1.5, -5.2, 18], lena=[16, 1.0, 90]), do=[("ryan", "face", 42.9, dict(face="mad")), ("ryan", "point", 43.5, dict(xy=[-4, -13], face="mad")), ("ryan", "pose", 45.0, dict(pose={"rarm.swing": 0, "rarm.raise": 0, "head.turn": 0, "torso.twist": 0}, face="mad")), ("ryan", "look", 46.2, dict(turn=-14)), ("lena", "file", 42.9, {}), ("lena", "run", 47.35, dict(to=[3.3, -4.0], stop=True)), ("lena", "turn", 48.75, dict(yaw=28)), ("lena", "face", 47.3, dict(face="worried")), ("ryan", "turn", 48.95, dict(yaw=-24)), ("ryan", "face", 49.6, dict(face="shock"))],
      shots=[(42.9, V(-11, 11.5, 11), V(0, -13, 7.5), V(-6, 8, 7.6), V(0, -12, 7.5), 62, 56, dict(roll=(-3, 0))),
             (45.0, V(4.0, 2.4, 3.4), V(-1.5, -5.2, 4.7), V(2.0, 1.6, 4.0), V(-1.5, -5.2, 4.7), 44, 40, dict(dof=.35)),
             (46.95, V(-10.5, 1.5, 4.2), V(-8.5, -13, 7.6), V(-7.4, -1, 4.6), V(-3.5, -9, 5.8), 54, 50, {}),
             (48.55, V(2.4, 11.6, 3.8), V(.9, -4.4, 4.5), V(1.2, 9.2, 4.2), V(.9, -4.4, 4.5), 48, 46, {})]),
 # ------------------------------------------------ 6: the photo
 dict(id="s06", set="hqroom", t=(51.25, 61.0), web=dict(photos=CREW, evidence="duo", lightning=[[5.05, 1], [5.5, .8], [8.3, .6]], env=dict(expo=.95)),
      place=dict(ryan=[0, -.4, 0]), do=[("ryan", "look", 51.3, dict(nod=22)), ("ryan", "face", 51.25, dict(face="sus")), ("ryan", "pose", 53.0, dict(pose={"larm.swing": 40, "rarm.swing": 46}, face="sus")), ("ryan", "shock", 54.35, {}), ("ryan", "look", 54.6, dict(nod=0)), ("ryan", "pose", 56.0, dict(pose={"larm.swing": 12, "rarm.swing": 12, "larm.raise": 0, "rarm.raise": 0}, face="fear")), ("ryan", "look", 56.35, dict(turn=-38)), ("ryan", "face", 57.6, dict(face="worry")), ("ryan", "look", 59.0, dict(turn=0, nod=6))],
      shots=[(51.25, V(-1.2, 8.6, 9.6), V(0, 3.6, 3), V(.2, 6.9, 7.3), V(0, 3.8, 3), 46, 43, dict(roll=(-8, 3))),
             (53.15, V(-4.4, 9.4, 5.4), V(0, -.2, 4.3), V(-2.8, 8.4, 5.2), V(0, -.2, 4.5), 40, 36, dict(dof=.5)),
             (54.65, V(2.4, 7.6, 4.8), V(0, -.4, 4.7), V(1.0, 5.6, 4.8), V(0, -.4, 4.75), 38, 32, dict(dof=.6)),
             (56.2, V(-10.5, 10, 5.2), V(12, -5.2, 7.0), V(-8.5, 9.4, 5.6), V(12, -5.0, 7.2), 60, 57, dict(shake=(56.3, .5))),
             (58.6, V(-5.2, 9.6, 4.2), V(0, -4, 5.4), V(1.2, 11.4, 7.2), V(0, -5, 6.0), 48, 56, {})]),
 # ------------------------------------------------ 7: under the city
 dict(id="s07", set="chamber", t=(61.0, 71.5), web=dict(photos=["mayor_live"]), scale={},
      place=dict(victor=[0, -9.0, 0], boss1=[-7.9, -6.0, -55], boss2=[7.9, -6.0, 55], stranger=[-9.5, 2.2, -100], shade=[9.5, 2.2, 100]),
      do=[("victor", "face", 61.0, dict(face="smug")), ("victor", "look", 66.3, dict(turn=22, nod=-6)), ("victor", "face", 67.8, dict(face="mad")), ("victor", "look", 68.6, dict(turn=0, nod=0)), ("victor", "face", 70.6, dict(face="evil"))],
      shots=[(61.0, V(0, 2.5, 134), V(0, 0, 0), V(0, 3, 62), V(0, -1, 0), 74, 78, dict(roll=(0, 50), fog=.35, ease="in")),
             (62.9, V(5, 14, 52), V(0, -8, 4), V(11, 27, 17), V(0, -30, 14), 66, 60, dict(roll=(-8, 0), fog=.6)),
             (64.75, V(-12.6, 9.5, 6.6), V(0, -5, 5.2), V(-3.5, 14.5, 7.4), V(0, -9, 6.4), 52, 48, {}),
             (66.15, V(8, 5, 8.5), V(0, -38, 18), V(5.5, -2.5, 10.6), V(0, -38, 18.6), 54, 48, {}),
             (68.3, V(5.6, -2.0, 5.6), V(0, -9, 4.7), V(3.8, -2.6, 5.2), V(0, -9, 4.75), 44, 38, dict(dof=.4)),
             (70.4, V(-1.6, -3.7, 4.9), V(0, -9, 4.8), V(-.9, -4.2, 4.9), V(0, -9, 4.85), 40, 34, dict(dof=.5))]),
 # ------------------------------------------------ 8: 100 million
 dict(id="s08a", set="city", t=(71.5, 75.9), web=dict(photos=["victor"], board="hundred", side="hundred", c=dict(off=.95, on=2.35, pre="crimepays"), lc="#ff1a2c", cars=0, people=520, y1=40, face=[0, -95], glitch=[[.75, 0], [.95, 1], [1.0, 0], [2.3, 0], [2.35, .9], [2.6, 0]], lightning=[[2.35, .5]],
        parked=[[5, -30, 3.3, 1], [-5, -46, 0, 1], [-5.5, 6, .1, 0, "#5a1420"], [5, 22, 3.14, 0]], near=[dict(n=12, area=[-17, -26, -9.6, 6], look=[0, -95], up=1), dict(n=12, area=[9.6, -26, 17, 6], look=[0, -95], seed=8, up=1)], helis=[dict(c=[0, -58, 74], r=17, ry=.8, aim=[0, -70, 0], v=.5)]),
      shots=[(71.5, V(-1, 34, 6), V(0, -95, 32), V(0, 16, 12), V(0, -95, 34), 66, 62, dict(roll=(3, 0))),
             (73.75, V(0, -20, 31), BB, V(0, -36, 37), BB, 58, 54, dict(kick=1))]),
 dict(id="s08b", set="square", t=(75.9, 82.0), web=dict(photos=[], board="hundred", sides=1, c=dict(on=-3), lc="#ff1a2c", li=14, people=2300, search=0, env=dict(sky=[.20, .17, .28], fog="#4a2c3e"), lightning=[[3.6, .6]],
        keep=[[0, 2, 13], [0, 24, 8], [0, -14, 9]], near=[dict(n=26, area=[-14, -12, 14, 0], look=[0, -50], keep=[[0, -8, 6.6], [0, -13, 5], [0, 0, 4]], up=1, face=['shock', 'fear', 'worry']), dict(n=14, area=[-12, 1, 12, 12], look=[0, -50], keep=[[0, 2, 4.6], [0, 10, 3]], seed=8, up=1)], helis=[dict(c=[0, -34, 62], r=26, aim=[0, -10, 0], v=.6)]),
      place=dict(cop1=[-1.9, -4.6, 176], cop2=[1.9, -5.2, 184]), do=[("cop1", "face", 76, dict(face="shock")), ("cop2", "face", 76, dict(face="worry")), ("cop1", "look", 76, dict(nod=-12)), ("cop2", "look", 76, dict(nod=-12)), ("cop1", "look", 79.0, dict(turn=-30, nod=0)), ("cop2", "look", 79.2, dict(turn=30, nod=0)), ("cop2", "face", 79.2, dict(face="shock"))],
      shots=[(75.9, V(-7, 30, 9), V(0, -50, 25), V(3, 22, 15), V(0, -50, 25), 62, 58, dict(roll=(-3, 0))),
             (77.95, V(-1.8, -17.4, 3.4), V(0, -4.9, 4.7), V(1.0, -15.0, 3.8), V(0, -4.9, 4.8), 46, 44, dict(dof=.3)),
             (79.95, V(0, 5, 9), V(0, -50, 22), V(0, 50, 42), V(0, -50, 14), 60, 64, dict(ease="in"))]),
 # ------------------------------------------------ 9: the mayor
 dict(id="s09", set="office", t=(82.0, 91.5), web=dict(photos=[], lightning=[[.5, .7], [6.2, .5], [8.55, .9]]),
      place=dict(mayor=[0, -8.6, 0], aide=[7, 11, 180]), do=[("mayor", "face", 82, dict(face="neutral")), ("aide", "face", 82, dict(face="neutral")), ("aide", "walk", 82.6, dict(to=[5.4, 1.2])), ("aide", "turn", 85.0, dict(yaw=150)), ("mayor", "look", 85.2, dict(turn=-24)), ("mayor", "face", 87.2, dict(face="sly")), ("mayor", "look", 88.2, dict(turn=0)), ("mayor", "pose", 89.4, dict(pose={"larm.swing": 35, "rarm.swing": 35, "larm.raise": -14, "rarm.raise": -14}, face="evil"))],
      shots=[(82.0, V(-10, 14, 13), V(0, -14, 11), V(-5, 9, 7.5), V(0, -13, 8.5), 62, 58, dict(roll=(-3, 0))),
             (84.4, V(-3.6, -7.4, 6.4), V(5.4, 1.2, 4.4), V(-1.8, -6.4, 6.0), V(5.4, 1.2, 4.5), 48, 42, dict(dof=.3)),
             (86.7, V(-3.6, 3.4, 5.4), V(0, -8.6, 5.7), V(-1.6, 1.8, 5.5), V(0, -8.6, 5.7), 46, 42, dict(dof=.3)),
             (88.5, V(3.0, -.4, 5.6), V(0, -8.6, 5.3), V(1.0, -1.6, 5.4), V(0, -8.6, 5.4), 42, 36, dict(dof=.5))]),
 # ------------------------------------------------ 10: the file
 dict(id="s10", set="hqroom", t=(91.5, 100.75), web=dict(photos=CREW, evidence="files", flip=5.0, screen="map", env=dict(expo=.86), lightning=[[1.0, .7], [6.85, .3]]),
      place=dict(ryan=[0, -.4, 0]), do=[("ryan", "face", 91.5, dict(face="sus")), ("ryan", "look", 91.6, dict(nod=20)), ("ryan", "pose", 92.4, dict(pose={"larm.swing": 42, "rarm.swing": 50}, face="sus")), ("ryan", "face", 95.2, dict(face="worry")), ("ryan", "shock", 98.15, {}), ("ryan", "pose", 99.2, dict(pose={"larm.swing": 20, "rarm.swing": 20, "larm.raise": 0, "rarm.raise": 0}, face="fear")), ("ryan", "look", 98.6, dict(nod=4)), ("ryan", "face", 98.75, dict(face="fear"))],
      shots=[(91.5, V(-9.5, 10.5, 10), V(0, -2, 4.5), V(-5, 9.5, 6.6), V(0, -.4, 4.2), 54, 48, dict(roll=(4, 0))),
             (93.2, V(1.4, 9.2, 9.0), V(0, 3.6, 3), V(0, 6.7, 6.9), V(0, 3.75, 3), 46, 42, dict(roll=(7, -2))),
             (95.15, V(-3.2, 8.6, 4.9), V(0, -.3, 4.5), V(-2.2, 7.6, 4.9), V(0, -.3, 4.6), 40, 36, dict(dof=.5)),
             (96.35, V(0, 7.4, 7.9), V(0, 3.7, 3), V(-.1, 7.0, 7.4), V(0, 3.75, 3), 44, 40, dict(roll=(-3, 3))),
             (98.35, V(1.9, 6.4, 4.7), V(0, -.4, 4.7), V(.3, 4.7, 4.75), V(0, -.4, 4.8), 38, 30, dict(dof=.7))]),
 # ------------------------------------------------ 11: the target
 dict(id="s11", set="city", t=(100.75, 110.0), web=dict(photos=["victor", "jay"], board="jay", side="jay", c=dict(on=2.3), lc="#ff1a2c", cars=0, people=460, y1=40, glitch=[[2.0, 0], [2.3, 1], [2.55, 0]], lightning=[[2.35, .6], [7.9, .7]], parked=[[5.5, -34, 3.3, 1], [-5.5, -46, .2, 1], [-6.5, 24, .2, 0, "#5a1420"]],
        near=[dict(n=9, area=[-17.5, -22, -8, 12], look=[0, 4], gap=3.6), dict(n=9, area=[8, -22, 17.5, 12], look=[0, 4], seed=8, gap=3.6)], helis=[dict(c=[0, 0, 40], r=13, aim=[0, 4, 0], v=.9, sw=2, s=.9, bk=.045), dict(c=[0, 4, 52], r=17, aim=[0, 4, 0], v=-.8, ph=2.5, sw=2, bk=.045), dict(c=[0, -70, 74], r=18, aim=[0, -40, 0], v=.6, ph=1)]),
      place=dict(jay=[0, -12, 0]), do=[("jay", "walk", 100.75, dict(to=[0, 4])), ("jay", "face", 100.75, dict(face="neutral")), ("jay", "shock", 104.9, {}), ("jay", "pose", 105.9, dict(pose={"larm.swing": 0, "rarm.swing": 0, "larm.raise": 0, "rarm.raise": 0}, face="worry")), ("jay", "look", 106.0, dict(turn=30)), ("jay", "look", 106.7, dict(turn=-30)), ("jay", "face", 106.9, dict(face="worry")), ("jay", "look", 107.35, dict(turn=0)), ("jay", "face", 109.0, dict(face="fear")), ("jay", "look", 109.0, dict(nod=-16))],
      shots=[(100.75, V(4.2, 6, 2.4), V(0, -10, 4.4), V(2.8, 16, 3.4), V(0, 3, 4.4), 52, 48, {}),
             (102.75, V(-3, 20, 5), V(0, -95, 34), V(0, -30, 35), BB, 62, 56, dict(ease="out", kick=1)),
             (104.85, V(-3.6, 12.6, 3.2), V(0, 3, 4.6), V(-1.2, 10.2, 4.0), V(0, 3, 4.7), 50, 42, {}),
             (106.5, V(3.8, 11.0, 4.2), V(0, 4, 4.5), V(1.6, 10.2, 4.6), V(0, 4, 4.7), 40, 36, dict(dof=.45)),
             (108.85, V(4, 16, 9), V(0, 4, 5), V(8, 24, 33), V(0, 3, 2), 58, 62, dict(roll=(0, 14), ease="in"))]),
 # ------------------------------------------------ 12: the call
 dict(id="s12", set="alley", t=(110.0, END), web=dict(photos=["victor", "jay"], board="jay", c=dict(on=-3), lc="#ff1a2c", env=dict(fogD=.0115, expo=.92, lit=.2), lightning=[[.3, .5], [7.35, 1], [7.75, .9]], fade=[[0, 1], [8.3, 1], [8.31, 0]]),
      place=dict(jay=[0, 6, 0], stranger=[-2.2, -7, 0]), hide=dict(stranger=[(0, 114.55)]),
      do=[("jay", "phone", 110.95, dict(ring=109.7, until=116.2)), ("jay", "face", 110.0, dict(face="worry")), ("jay", "look", 110.02, dict(nod=16)), ("jay", "look", 111.0, dict(nod=0, turn=8)), ("jay", "face", 113.6, dict(face="worry")), ("jay", "face", 116.1, dict(face="fear")), ("jay", "slowturn", 116.0, dict(yaw=172, dur=1.3))],
      shots=[(110.0, V(2.3, 4.6, 8.4), V(1.5, 7.7, 4.6), V(2.0, 5.3, 7.3), V(1.5, 7.7, 4.6), 44, 38, dict(roll=(6, -3))),
             (110.95, V(-3.4, 14.8, 4.2), V(-.2, 6, 4.7), V(-2.4, 13.4, 4.5), V(-.1, 6, 4.8), 42, 38, dict(dof=.4)),
             (111.9, V(3.6, 13.4, 4.6), V(0, 6, 4.8), V(2.0, 12.2, 4.8), V(0, 6, 4.85), 40, 34, dict(dof=.6)),
             (113.55, V(-1.0, 12.4, 4.8), V(0, 6, 4.8), V(-.6, 11.8, 4.8), V(0, 6, 4.85), 36, 33, dict(dof=.6)),
             (114.55, V(.9, 13.6, 4.3), V(-.8, 0, 4.6), V(1.5, 16.6, 4.5), V(-1.0, -2, 4.6), 42, 40, {}),
             (116.35, V(-3.6, 13.4, 4.0), V(-.4, 0, 4.6), V(-3.2, 12.4, 4.2), V(-.7, -1, 4.6), 46, 43, {}),
             (117.3, V(-1.0, 1.0, 3.2), V(-2.2, -7, 4.9), V(-1.7, -1.0, 3.7), V(-2.2, -7, 5.0), 46, 40, dict(shake=(117.35, .35)))]),
]


def envelope(name):
    p = os.path.join(CLIP, "audio", "lines", name + ".wav"); w = wave.open(p); d = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; sr = w.getframerate()
    n = int(sr / 12); r = np.array([np.sqrt(np.mean(d[i:i + n] ** 2) + 1e-12) for i in range(0, len(d), n)]); return len(d) / sr, r / r.max()


ease = dict(lin=lambda u: u + .12 * math.sin(2 * math.pi * u) * -.5, **{"in": lambda u: .45 * u + .55 * u * u, "out": lambda u: 1 - (1 - u) ** 3})


def camera(part, f, ft):
    sh = part["shots"]; i = max(k for k in range(len(sh)) if sh[k][0] <= ft + 1e-6); s = sh[i]; t0 = s[0]; t1 = sh[i + 1][0] if i + 1 < len(sh) else part["t"][1]
    u = (ft - t0) / (t1 - t0); o = s[7]; e = ease[o.get("ease", "lin")](u); mix = lambda a, b: [x + (y - x) * e for x, y in zip(a, b)]; p, g = mix(s[1], s[3]), mix(s[2], s[4])
    d = math.dist(p, g); a = min(.0035 * d, .10); w = ft + i * 9.7                      # a hand-held breath in every shot
    g = [g[0] + a * math.sin(w * 1.7) + a * .4 * math.sin(w * 4.1), g[1], g[2] + a * .8 * math.sin(w * 2.1 + 1)]
    roll = o["roll"][0] + (o["roll"][1] - o["roll"][0]) * e if "roll" in o else 0.0
    if "shake" in o and 0 <= ft - o["shake"][0] < 1.2: q = o["shake"][1] * math.exp(-(ft - o["shake"][0]) * 4.5); g[0] += q * math.sin(ft * 71); g[2] += q * math.sin(ft * 83 + 1); roll += 2 * q * math.sin(ft * 60)
    fov = s[5] + (s[6] - s[5]) * e
    if o.get("kick"): fov *= 1 + .10 * math.exp(-max(0, ft - t0) * 9)
    c = dict(pos=[round(x, 4) for x in p], target=[round(x, 4) for x in g], fov=round(fov, 3), roll=round(roll, 3), sx=0, sy=o.get("sy", 0))
    for k, q in (("dof", "dof"), ("fog", "fog"), ("az", "keyAz")):
        if k in o: c[q] = o[k]
    return i, c


class P: pass  # noqa: E701


def bake(part):
    t0, t1 = part["t"]; b = dict(text="x", set="baseplate", life=[0, 0], place=part.get("place", {}), do=[], shots=[dict(at=0.0, on=list(part["place"])[0], size="wide")] if part.get("place") else [], _t0=t0, _t1=t1, _wt=[t0])
    slow, phones, files = [], [], []
    for who, verb, at, o in part.get("do", []):
        if verb == "slowturn": slow.append((who, at, o)); continue
        if verb == "phone":
            r = o.get("ring", at); phones.append((who, "ring", r, at)); phones.append((who, "phone", at + .06, o["until"])); b["do"] += [dict(who=who, do="pose", at=r - t0, pose={"rarm.swing": 82, "rarm.raise": -4}), dict(who=who, do="pose", at=at - t0, pose={"rarm.swing": 136, "rarm.raise": -3}), dict(who=who, do="pose", at=o["until"] - t0, pose={"rarm.swing": 0, "rarm.raise": 0})]; continue
        if verb == "file": files.append((who, at)); continue
        b["do"].append(dict(who=who, do=verb, at=max(0.0, at - t0), **o))
    n = PS.frames_of(t0, t1); n = n[1] - n[0]
    if part.get("place"):
        plan = P(); plan.p = dict(beats=[b], cast=CAST); S = PS.build_beat(plan, 0); d = S.bake(FPS)
    else: d = dict(frames=[dict(actors={}) for _ in range(n)], actors={}, joint_order={}, effects=[], events=[], held={})
    assert len(d["frames"]) == n, (part["id"], len(d["frames"]), n)
    for k, fr in enumerate(d["frames"]):
        ft = t0 + k / FPS; fr["t"] = k / FPS; fr["cut"], fr["cam"] = camera(part, fr, ft)
        for nm, a in fr["actors"].items(): a["face"] = a["face"] or ("neutral" if nm != "stranger" else None)      # the stranger has no face
        for w, z in part.get("lift", {}).items(): l = list(fr["actors"][w]["loc"]); l[2] += z; fr["actors"][w]["loc"] = l
        for w, at, o in slow:
            u = min(1, max(0, (ft - at) / o["dur"])); u = u * u * (3 - 2 * u); fr["actors"][w]["yaw"] += math.radians(o["yaw"]) * u; j = fr["actors"][w]["joints"]; j["Head"] = [j["Head"][0], j["Head"][1], j["Head"][2] + .5 * math.sin(math.pi * u)]
        for w, spans in part.get("hide", {}).items():
            if any(a <= ft < z for a, z in spans): fr["actors"][w]["vis"] = False
    for name, (at, who) in LINES.items():                                # mouths move with the voice
        if who in d["actors"] and t0 <= at < t1:
            L, env = envelope(name)
            for k, fr in enumerate(d["frames"]):
                u = t0 + k / FPS - at
                if 0 <= u < L and env[min(int(u * 12), len(env) - 1)] > .33 and int(u * 7) % 3 != 2: fr["actors"][who]["face"] = TALK.get(fr["actors"][who]["face"], "talk")
    arms = part.get("arms", []) + [(w, q, z, None, dict(ring=80, phone=134)[k]) for w, k, q, z in phones]     # arms held in place
    for w, q, z, la, ra in arms:
        for k, fr in enumerate(d["frames"]):
            ft = t0 + k / FPS; e = min(1, max(0, (ft - q + .04) / .2), 1) * min(1, max(0, (z + .2 - ft) / .2)); e = e * e * (3 - 2 * e); J = fr["actors"][w]["joints"]
            for nm, deg in (("Left Arm", la), ("Right Arm", ra)):
                if deg is not None and e > 0: J[nm] = [x + (y - x) * e for x, y in zip(J[nm], [math.radians(deg + 4 * math.sin(ft * 5)), 0, 0])]
    d["held"] = {}
    for who, kind, a, z in phones: d["held"].setdefault(who, []).append([kind, a - t0, z - t0])
    for who, a in files: d["held"].setdefault(who, []).append(["file", a - t0, t1])
    out = dict(fps=FPS, set=part["set"], web=part["web"], frames=d["frames"], actors=d["actors"], joint_order=d["joint_order"], held=d["held"], effects=d["effects"], events=d["events"], t0=t0)
    os.makedirs(os.path.join(CLIP, "web"), exist_ok=True); json.dump(out, open(os.path.join(CLIP, "web", part["id"] + ".json"), "w")); return out


def check():
    prev = 0; bad = 0
    for p in PARTS:
        assert abs(p["t"][0] - prev) < 1e-6, p["id"]; prev = p["t"][1]; ts = [s[0] for s in p["shots"]] + [p["t"][1]]; assert ts[0] == p["t"][0]
        for a, z in zip(ts, ts[1:]):
            if z - a > 3.0: print("LONG SHOT", p["id"], a, z - a); bad += 1
    assert prev == END; L = sorted((v[0], v[0] + envelope(k)[0], k) for k, v in LINES.items())
    for a, z in zip(L, L[1:]):
        if a[1] > z[0]: print("VOICES OVERLAP", a, z); bad += 1
    for (a, z, k) in L:
        if not any(p["t"][0] <= a and z <= p["t"][1] for p in PARTS): print("LINE CROSSES A CUT", k, a, z); bad += 1
    print("check:", bad, "problems,", sum(len(p["shots"]) for p in PARTS), "shots")


if __name__ == "__main__":
    check()
    for p in PARTS:
        if len(sys.argv) < 2 or p["id"] in sys.argv[1:]:
            d = bake(p); A = d["frames"]; m = 99
            for fr in A[::4]:
                q = [a["loc"][:2] for a in fr["actors"].values() if a["vis"]]
                for i in range(len(q)):
                    for j in range(i): m = min(m, math.dist(q[i], q[j]))
            print(p["id"], len(A), "frames", "closest pair %.1f" % m if m < 99 else "")
