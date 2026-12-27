"""THE FIRST MAGIC, PART 2: the whole film as data (times are film seconds). Run: python film.py [part ...]
Uses the acting and camera code of part 1 (examples/first_magic/film.py); the new places are in bounce/render/web/eldoria2.js.
A shot: (start, pos A, look A, pos B, look B, fov A, fov B, options); it lasts until the next shot starts."""
import importlib.util, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); CLIP = os.path.join(ROOT, "bounce", "clips", "first_magic_2")
_s = importlib.util.spec_from_file_location("film_part1", os.path.join(ROOT, "examples", "first_magic", "film.py")); F1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(F1)
PF = F1.PF; V, f, pose, look, turn, walk = F1.V, F1.f, F1.pose, F1.look, F1.turn, F1.walk
FPS, END, BLACK, PI = 24, 114.4, 111.25, math.pi          # BLACK = cut to black, then the end card
SCENE_T = [0.0, 17.75, 32.7, 51.0, 67.6, 92.2, END]
LINES = {"n1a": (.3, None), "n1b": (2.85, None), "n1c": (8.5, None), "n2a": (16.35, None), "n2b": (17.88, None), "o2a": (24.72, "orion"), "k2": (27.45, "kael"), "o2b": (30.85, "orion"),
         "n3a": (32.85, None), "n3b": (36.15, None), "n3c": (37.75, None), "o3a": (41.0, "orion"), "o3b": (49.55, "orion"), "n4a": (51.12, None), "n4b": (55.55, None), "o4": (65.8, "orion"),
         "n5a": (67.7, None), "n5b": (69.3, None), "k5": (86.35, "kael"), "n6a": (91.55, None), "n6b": (94.8, None), "m6a": (96.5, "mordren"), "m6b": (101.2, "mordren"), "n6c": (107.3, None)}
CAST = dict(kael="fm_kael", orion="fm_orion", mordren="fm_mordren", ancient="fm_mordren")
SCALE = dict(orion=1.2, mordren=1.25, ancient=1.25)
for M in (F1, PF): M.CLIP, M.CAST, M.LINES, M.END = CLIP, CAST, LINES, END
envelope = PF.envelope
OPEN = dict(touch=-5, open=-4.6)                          # the book is open and every spell book flies open
HELD = [("orion", "goldstaff")]
SAFE = dict(portals=-9, mark=[[0, 1.1]])                  # the courtyard with the portals already open
CROWD = lambda **k: dict(n=16, area=[-14, -40, 14, -21], gap=3.6, look=[0, 30], face=["fear", "shock", "worried", "scream"], seed=4, **k)  # noqa: E731
PARTS = [
 # ================================================= SCENE 1: the consequences
 dict(id="s1a", set="kingdom", t=(0, 2.75), web=dict(night=1, stormy=1, domes=99, clouds=30, lightning=[[.15, .9], [1.7, .7]], escort=[dict(body="#8a2030", wing="#e0522a", belly="#ffc070", s=2.0, path=[[0, [-14, 306, 196]], [2.75, [20, 40, 214]]]), dict(body="#2a5a9a", wing="#5ab0e8", belly="#e0f0ff", s=1.6, path=[[0, [14, 290, 214]], [2.75, [-34, 40, 250]]])]),
      shots=[(0, V(-20, 330, 204), V(0, -300, 196), V(-4, 190, 190), V(0, -330, 216), 66, 60, dict(roll=(9, -2), ease="lin"))]),
 dict(id="s1b", set="library", t=(2.75, 5.35), web=dict(OPEN, mark=[[0, 2.0]], magic=-1.0, kp=[0, 8, 0], swirl=.2, rise=[[0, 3.4], [6, 4.6]]), rise=[[0, 3.4], [6, 4.6]],
      place=dict(kael=[0, 8, 0]), do=[f("kael", 2.75, "shock"), pose("kael", 2.75, "shock", rarm_swing=24, larm_swing=24, rarm_raise=80, larm_raise=80), look("kael", 3.2, 0, -10)],
      shots=[(2.75, V(3.0, 20.5, 4.0), V(0, 8, 8.2), V(-1.6, 17.4, 7.2), V(0, 8, 8.8), 58, 50, dict(roll=(4, -3)))]),
 dict(id="s1c", set="kingdom", t=(5.35, 10.95), web=dict(night=1, stormy=1, domes=9.05, symbol=5.75, flicker=[5.3, 9.3], clouds=30, lightning=[[.25, 1], [2.2, .8], [3.75, 1], [4.6, .6]]),
      shots=[(5.35, V(-34, -76, 168), V(0, -350, 300), V(-10, -84, 176), V(0, -380, 392), 64, 70, dict(roll=(-4, 2))),
             (7.35, V(96, 30, 92), V(6, -84, 72), V(66, 58, 104), V(0, -84, 84), 60, 58, dict(roll=(5, -2))),
             (8.55, V(40, 420, 262), V(0, -200, 190), V(10, 370, 286), V(0, -230, 210), 60, 62, dict(shake=(9.1, 2.0)))]),
 dict(id="s1d", set="prison", t=(10.95, 13.25), web=dict(open=11.25),
      shots=[(10.95, V(-7.5, 62, 7), V(5, 0, 10), V(-6.5, 57, 8), V(4, 0, 13), 60, 66, dict(roll=(-3, 3), shake=(11.5, .5)))]),
 dict(id="s1e", set="market", t=(13.25, 15.5), web=dict(night=1, stormy=1, crowdyaw=0, pops=[[13.3, -11, 25], [13.48, 11, 25], [13.66, -11, 11.5], [13.8, 11, 11.5], [13.95, -11, -2], [14.05, 11, -2]], lightning=[[.95, 1]], bolt=1,
        near=[dict(cast="cit", n=36, area=[-7.2, -34, 7.2, 27], gap=3.3, keep=[[0, 14.5, 8.5]], look=[0, 60], up=2, flinch=[[13.3, .1], [13.45, .6], [14.4, .35]], face=["shock", "fear", "worried", "shock"], seed=3)]),
      shots=[(13.25, V(.6, 48, 7.6), V(0, 0, 6.5), V(-.4, 42, 7.2), V(0, 0, 7.5), 64, 60, dict(kick=1)),
             (14.35, V(1.8, 18, 13.5), V(0, -6, 4.4), V(-.8, 15.5, 11.6), V(0, -8, 5.0), 56, 52, dict(roll=(-4, 2)))]),
 dict(id="s1f", set="library", t=(15.5, 17.75), web=dict(OPEN, mark=[[0, 1.4]], barrier=[15.7, 99]),
      place=dict(kael=[0, 8, 0]), do=[f("kael", 15.5, "worried"), look("kael", 15.6, 26, 0), f("kael", 15.8, "shock"), look("kael", 16.4, -22, -4), pose("kael", 15.9, "shock", rarm_raise=24, larm_raise=24)],
      shots=[(15.5, V(-4.2, 23, 5.2), V(0, 8, 4.4), V(2.4, 20, 5.0), V(0, 8, 4.6), 54, 48, dict(roll=(-3, 2)))]),
 # ================================================= SCENE 2: the headmaster arrives
 dict(id="s2a", set="hall", t=(17.75, 22.6), scale=SCALE, held=HELD, web=dict(crystal=[[0, "#ffc24a", .45]], staff=[[17.7, .3], [18.5, .3], [18.8, 2.0], [19.8, 1.0]], keep=[[0, 20, 60]], near=[], auras=[], env=dict(sky=[.22, .21, .34], expo=.82)),
      place=dict(orion=[0, 8, 0]), do=[f("orion", 17.75, "sleep"), look("orion", 17.75, 0, 12), f("orion", 18.55, "shock"), look("orion", 18.5, 0, 0), f("orion", 19.6, "angry"), walk("orion", 19.75, 0, 34)],
      shots=[(17.75, V(1.8, 16.6, 6.0), V(0, 8, 5.9), V(.7, 13.8, 6.0), V(0, 8, 6.1), 46, 38, dict(dof=.2)),
             (19.9, V(-3.2, 21.0, 2.6), V(0, 9, 5.6), V(-2.6, 32.0, 3.0), V(0, 20, 5.6), 58, 54, dict(ease="lin"))]),
 dict(id="s2b", set="library", t=(22.6, 32.7), scale=SCALE, held=HELD, web=dict(OPEN, mark=[[0, 1.2]], barrier=[-9, 29.6], doors=22.82, seven=29.75, staff=[[22, .8], [29.3, .8], [29.6, 2.2], [32, 1.6]], env=dict(key=[.56, .54, .60], rim=[.55, .52, .70])),
      place=dict(kael=[0, 8, 0], orion=[0, 40.7, 180]), do=[f("orion", 22.6, "angry"), walk("orion", 23.0, 0, 26), f("kael", 22.6, "worried"), look("orion", 25.6, 10, 0), look("kael", 27.5, 0, 12), look("kael", 28.4, 0, -4), pose("orion", 29.35, "angry", rarm_swing=148, rarm_raise=6), f("kael", 29.8, "shock"), look("kael", 30.0, 24, 14)],
      shots=[(22.6, V(3.0, 17.5, 4.2), V(0, 40, 9.0), V(1.6, 19.5, 4.6), V(0, 36, 6.6), 60, 54, dict(shake=(22.85, .8), kick=1)),
             (24.65, V(-2.6, 17.0, 5.0), V(0, 26, 5.9), V(-1.6, 18.6, 5.4), V(0, 26, 6.1), 46, 40, dict(az=200)),
             (27.3, V(3.0, 17.8, 4.4), V(0, 8, 4.4), V(1.6, 15.8, 4.6), V(0, 8, 4.6), 44, 38, {}),
             (29.4, V(-5, 32, 21), V(0, 9.0, 1.0), V(-3, 29, 18), V(0, 8.6, 1.6), 72, 68, dict(roll=(-4, 0))),
             (30.8, V(3.4, 14.4, 4.0), V(.6, 26, 7.4), V(2.2, 15.4, 4.4), V(.6, 26, 7.4), 54, 48, dict(az=200))]),
 # ================================================= SCENE 3: the hidden magic
 dict(id="s3a", set="arena", t=(32.7, 40.55), scale=SCALE, held=HELD, web=dict(staff=[[30, .8]], mark=[[0, 1.0]], source=[35.8, 38.35], sp=[0, -16, 21]),
      place=dict(orion=[-2.4, 2, -40], kael=[2.3, 2, 40]), do=[f("orion", 32.7, "neutral"), f("kael", 32.7, "worried"), pose("orion", 34.2, "neutral", larm_swing=62, larm_raise=-8), pose("orion", 35.7, None, larm_swing=0), look("kael", 36.4, 0, -14), f("kael", 36.4, "shock")],
      shots=[(32.7, V(9, 66, 38), V(0, -4, 9), V(2, 44, 20), V(0, -2, 8), 62, 56, dict(roll=(6, 0), ease="out")),
             (34.65, V(1.4, 21.5, 4.8), V(-.1, 2, 5.4), V(-.6, 19.4, 5.0), V(-.1, 2, 5.4), 48, 46, {}),
             (36.0, V(2.5, 25, 3.6), V(0, -14, 13.0), V(.6, 21, 3.4), V(0, -14, 14.0), 64, 64, dict(roll=(3, 0))),
             (38.0, V(-3.0, 8, 9), V(0, -16, 20.4), V(0, 3.5, 13), V(0, -16, 21), 62, 60, dict(roll=(-4, 2)))]),
 dict(id="s3b", set="arena", t=(40.55, 51.0), scale=SCALE, held=HELD, web=dict(staff=[[40, 1.8], [47.6, 1.8], [47.9, .2]], mark=[[0, 1.0], [47.4, 1.0], [47.8, 2.2]], orbs=dict(t0=40.7, t1=47.5, c=[0, -8])), slide=dict(orion=[[49.05, 0, 0], [49.7, 0, 3.0]]),
      place=dict(kael=[0, -8, 0], orion=[0, 9, 180]), do=[f("kael", 40.55, "shock"), look("kael", 41.0, 24, -4), look("kael", 44.9, -26, -6), pose("orion", 40.55, "neutral", rarm_swing=120), look("orion", 43.4, 8, 0), pose("orion", 47.9, "shock", rarm_swing=20), f("orion", 49.0, "shock"), look("kael", 46.5, 0, 0), f("kael", 46.6, "angry"), f("kael", 47.9, "shock")],
      arms=[("kael", 46.75, 51, None, 96)],
      shots=[(40.55, V(12.5, 9, 9.5), V(0, -7, 4.2), V(8.5, 9.5, 8.0), V(0, -7, 4.4), 56, 52, dict(roll=(4, 0))),
             (42.7, V(-3.0, .2, 4.6), V(0, 9, 5.9), V(-1.8, 1.0, 5.0), V(0, 9, 6.0), 48, 42, dict(az=200)),
             (44.75, V(2.4, 4.8, 4.4), V(0, -8, 4.6), V(-1.6, 3.6, 4.4), V(0, -8, 4.7), 50, 46, {}),
             (46.6, V(-6.0, 5.4, 3.2), V(0, -8, 4.6), V(-3.6, 3.4, 3.6), V(0, -8, 4.8), 56, 50, dict(shake=(47.75, .5))),
             (49.0, V(2.8, .4, 4.4), V(0, 10, 5.8), V(2.2, 1.6, 4.8), V(0, 11.6, 5.9), 48, 42, dict(az=200))]),
 # ================================================= SCENE 4: the first enemy
 dict(id="s4a", set="arena", t=(51.0, 52.9), web=dict(mark=[[0, 1.8]], ink=[51.1, 0, -8]), place=dict(kael=[0, -8, 0]), do=[f("kael", 51.0, "angry"), pose("kael", 51.0, "angry", rarm_swing=60, larm_swing=60, rarm_raise=30, larm_raise=30), look("kael", 51.2, 0, 6), f("kael", 52.1, "grin")],
      shots=[(51.0, V(5.6, 7.5, 9.5), V(0, -8, 3.4), V(2.4, 4.6, 6.4), V(0, -8, 4.0), 56, 50, dict(roll=(3, -2)))]),
 dict(id="s4b", set="kingdom", t=(52.9, 55.45), web=dict(night=1, stormy=1, dark=[52.6, 55.7], clouds=24, lightning=[[.5, .9], [1.8, .8]]),
      shots=[(52.9, V(-10, 124, 262), V(8, -60, 292), V(-24, 96, 276), V(0, -330, 262), 62, 54, dict(roll=(-6, 3)))]),
 dict(id="s4c", set="throne", t=(55.45, 58.05), scale=SCALE, held=[("ancient", "darkstaff")], sit=("ancient", 900, 901, -30.0), web=dict(staff=[[50, .2]], veyes=[56.35], vglow=1, glyphs=["ancient"]),
      place=dict(ancient=[0, -32.4, 0]), do=[f("ancient", 55.45, "neutral"), look("ancient", 55.45, 0, 16), look("ancient", 56.2, 0, 0)], arms=[("ancient", 50, 60, 38, 62)],
      shots=[(55.45, V(3.4, -18.6, 5.6), V(0, -32, 7.4), V(.8, -24.4, 7.2), V(0, -32.4, 7.8), 50, 40, dict(roll=(3, 0)))]),
 dict(id="s4d", set="hall", t=(58.05, 59.75), web=dict(crystal=[[0, "#ffc24a", .8]], smash=58.28, keep=[[0, 20, 70]], lightning=[[.2, 1]],
        near=[dict(at=[[-6.4, -3], [-1.6, -4.4], [3.4, -2.6], [8.2, -4], [-4.2, 1.6], [1.0, 1.0], [6.0, 2.0], [-9.4, 1.2]], walk=[0, 8], run=1, look=[0, 90], flinch=[[58.0, 0], [58.3, .4], [58.6, .9]], face=["scream", "shock", "fear"])]),
      shots=[(58.05, V(2.2, 27, 7.0), V(0, -52, 22), V(-1.0, 26, 6.0), V(0, -50, 21), 64, 68, dict(shake=(58.3, 1.3), kick=1))]),
 dict(id="s4e", set="court", t=(59.75, 65.5), scale=SCALE, web=dict(portals=61.35, spread=2.0, glyphs=["mordren"], eyes2=["mordren"], auras=[["mordren", 0, 17]], hud=[dict(kind="who", text="MORDREN", c="#b050ff", t=[60.05, 61.6])], lightning=[[.1, 1], [1.8, 1], [3.9, .8]], bolt=1,
        near=[dict(n=22, area=[-13, 12, 13, 46], gap=3.7, walk=[0, -11], run=1, face=["scream", "shock", "fear", "scream"], flinch=[[59, .5]], seed=6)]), lift=dict(mordren=24), hover=["mordren"],
      place=dict(mordren=[0, 34, 180]), do=[f("mordren", 59.75, "neutral"), look("mordren", 59.75, 0, 10)], arms=[("mordren", 60.7, 99, 20, 168)],
      shots=[(59.75, V(-.9, 17.6, 21), V(0, 34, 29.0), V(.5, 21.2, 24), V(0, 34, 30.2), 58, 54, dict(roll=(-4, 2), az=200)),
             (61.6, V(1.5, -42, 9), V(0, 36, 33), V(0, -36, 10), V(0, 36, 34), 62, 62, dict(roll=(2, -2))),
             (63.7, V(3.2, -58, 5.0), V(0, -20, 6.4), V(1.8, -61, 5.6), V(0, -30, 6.2), 56, 56, {})]),
 dict(id="s4f", set="court", t=(65.5, 67.6), scale=SCALE, held=HELD, web=dict(SAFE, staff=[[60, .8], [65.7, .8], [65.95, 2.2]], guard=[65.7, 0, -12], near=[CROWD(flinch=[[60, .7]])]),
      place=dict(orion=[0, -8, 0], kael=[4.4, -15, 0]), do=[f("orion", 65.5, "angry"), f("kael", 65.5, "fear"), pose("orion", 65.55, "angry", rarm_swing=96, larm_raise=70, larm_swing=10)],
      shots=[(65.5, V(-3.6, 4.6, 3.6), V(.3, -9, 5.8), V(-2.0, 3.0, 3.6), V(.3, -9, 6.0), 54, 48, dict(kick=1))]),
 # ================================================= SCENE 5: the magic battle
 dict(id="s5a", set="court", t=(67.6, 71.8), scale=SCALE, web=dict(SAFE, glyphs=["mordren"], eyes2=["mordren"], auras=[["mordren", 0]], hud=[dict(kind="ex", t=[69.5, 71.8])], lightning=[[.1, .9], [1.95, 1], [3.2, .6]]), lift=dict(mordren=24), hover=["mordren"],
      place=dict(mordren=[0, 34, 180]), do=[f("mordren", 67.6, "neutral"), look("mordren", 67.6, 12, 6), look("mordren", 69.4, 0, 8)], arms=[("mordren", 69.3, 99, 78, 78)],
      shots=[(67.6, V(3.0, 25.4, 29.0), V(0, 34, 30.2), V(1.4, 27.0, 29.8), V(0, 34, 30.6), 46, 40, dict(az=200)),
             (69.4, V(-1.0, 16.6, 23), V(0, 34, 31.6), V(.6, 18.8, 24), V(0, 34, 32.0), 56, 52, dict(roll=(-3, 2), az=200, kick=1))]),
 dict(id="s5b", set="kingdom", t=(71.8, 74.5), web=dict(night=1, stormy=1, doom=72.1, clouds=20, lightning=[[.3, 1], [1.4, .8]]),
      shots=[(71.8, V(70, 330, 176), V(0, -60, 66), V(26, 292, 156), V(0, -60, 84), 58, 60, dict(shake=(72.15, 3.0), roll=(4, -2)))]),
 dict(id="s5c", set="court", t=(74.5, 78.3), scale=SCALE, held=HELD, web=dict(portals=-9, staff=[[60, .8], [74.6, .8], [74.9, 2.4]], glyphs=["mordren"], eyes2=["mordren"], auras=[["mordren", 0]], near=[CROWD(flinch=[[60, .3]])],
        gold=dict(t0=74.95, ring=[0, -46, .4], rr=9, path=[[74.9, [0, -46, 8, 0, .7, 1.0]], [76.2, [0, -40, 31, 0, .15, 3.0]], [78.3, [0, -36, 34, 0, .1, 3.2]]]), nsh=60, beast=dict(t0=76.65, ring=[0, 58, .5], rr=13, path=[[76.6, [0, 58, 12, PI, 0, .8]], [77.7, [0, 54, 47, PI, .1, 2.9]], [78.4, [0, 50, 48, PI, .1, 3.0]]]), lightning=[[2.1, 1]]), lift=dict(mordren=24), hover=["mordren"],
      place=dict(orion=[0, -8, 0], mordren=[0, 34, 180]), do=[f("orion", 74.5, "angry"), pose("orion", 74.55, "angry", rarm_swing=165, larm_raise=60), f("mordren", 74.5, "neutral")], arms=[("mordren", 76.4, 99, 160, 160)],
      shots=[(74.5, V(3.4, 8.5, 2.6), V(0, -14, 10), V(1.0, 11.5, 2.4), V(0, -30, 23), 64, 68, dict(shake=(75.0, .8))),
             (76.35, V(-7.0, -2, 9), V(0, 46, 27), V(-4.0, -9, 9), V(0, 46, 40), 62, 68, dict(shake=(76.7, .8), az=200))]),
 dict(id="s5d", set="kingdom", t=(78.3, 82.7), web=dict(night=1, stormy=1, clouds=16, swarm=1, lightning=[[.95, 1], [2.1, .7], [3.4, 1]], gold=dict(t0=-9, li=9, lr=110, ps=4, path=[[78.2, [-110, -292, 440, -PI / 2, 0, 3.8]], [79.15, [-34, -280, 440, -PI / 2, .1, 3.8]], [79.7, [-56, -292, 448, -PI / 2 + .3, .1, 3.8]], [80.5, [-30, -280, 436, -PI / 2, .1, 3.8]], [81.2, [-50, -270, 454, -PI / 2 - .3, -.1, 3.8]], [82.0, [-31, -280, 442, -PI / 2, .1, 3.8]], [82.8, [-44, -282, 448, -PI / 2, .1, 3.8]]]),
        beast=dict(t0=-9, li=9, lr=110, ps=4, path=[[78.2, [104, -292, 448, PI / 2, 0, 4.4]], [79.15, [28, -280, 448, PI / 2, -.1, 4.4]], [79.7, [46, -292, 452, PI / 2, .1, 4.4]], [80.5, [25, -280, 444, PI / 2, -.1, 4.4]], [81.2, [44, -288, 450, PI / 2 + .3, .1, 4.4]], [82.0, [26, -280, 446, PI / 2, -.1, 4.4]], [82.8, [38, -280, 448, PI / 2, 0, 4.4]]]), booms=[[79.15, 0, -276, 450, 46, 1], [79.55, 14, -270, 418, 26, 0], [80.5, -2, -274, 444, 40, 0], [80.95, -20, -266, 474, 24, 1], [81.45, 26, -270, 470, 24, 0], [82.0, 0, -274, 448, 44, 1]]),
      shots=[(78.3, V(16, -70, 392), V(0, -282, 444), V(-4, -96, 398), V(0, -280, 446), 66, 62, dict(shake=(79.15, 3.2), roll=(4, -3))),
             (80.3, V(-128, -140, 470), V(0, -280, 444), V(100, -112, 396), V(0, -280, 446), 62, 62, dict(shake=(80.5, 2.6), roll=(-7, 6), ease="lin"))]),
 dict(id="s5e", set="court", t=(82.7, 90.3), web=dict(SAFE, mark=[[80, 1], [85.6, 1], [86.0, 2.4]], ink=[86.0, 0, -10], nsh=70, stop=89.4, hunter={"from": [-3, 46, 13], "to": [0, 1.2, .9], "t0": 83.6, "t1": 86.0, "freeze": 86.05, "gone": 89.35, "s": 1.4}, lightning=[[.2, .9], [1.4, .7]]),
      place=dict(kael=[0, -10, 0]), do=[f("kael", 82.7, "shock"), look("kael", 82.7, 14, -22), look("kael", 83.5, -8, -14), f("kael", 83.9, "fear"), look("kael", 85.6, 0, 0), f("kael", 85.9, "angry")], arms=[("kael", 85.75, 90.5, None, 92)],
      shots=[(82.7, V(-3.2, -.6, 2.8), V(0, -10, 5.0), V(-2.2, -2.4, 3.2), V(0, -10, 5.1), 50, 44, dict(roll=(-2, 1))),
             (84.2, V(1.6, -8.4, 4.4), V(-1.5, 26, 8.6), V(1.4, -9.2, 4.4), V(0, 10, 4.6), 46, 56, {}),
             (85.75, V(15.5, 12, 6.4), V(0, -3.2, 3.4), V(14.5, 11.2, 6.0), V(0, -3.4, 3.6), 64, 62, dict(shake=(86.05, .5), roll=(3, 0))),
             (87.95, V(-4.8, -4.4, 3.8), V(0, -10, 4.7), V(-4.0, -5.2, 4.2), V(0, -10, 4.75), 44, 36, {}),
             (89.25, V(14.5, 11.2, 5.8), V(0, -3.4, 3.6), V(15.5, 12, 6.2), V(0, -3.4, 3.8), 62, 63, dict(kick=1, shake=(89.35, .5)))]),
 dict(id="s5f", set="court", t=(90.3, 92.2), scale=SCALE, web=dict(SAFE, stop=80, glyphs=["mordren"], eyes2=["mordren"], auras=[["mordren", 0]], gold=dict(t0=-9, path=[[78, [-14, 30, 53, -1.2, .1, 1.5]], [99, [-14, 30, 53, -1.2, .1, 1.5]]]), beast=dict(t0=-9, path=[[78, [15, 34, 52, 1.9, 0, 1.7]], [99, [15, 34, 52, 1.9, 0, 1.7]]])), lift=dict(mordren=24), hover=["mordren"],
      place=dict(mordren=[0, 34, 180]), do=[f("mordren", 90.3, "neutral"), look("mordren", 91.3, 0, 14)], arms=[("mordren", 80, 91.5, 150, 150)],
      shots=[(90.3, V(0, -40, 8), V(0, 30, 38), V(0, -36, 9), V(0, 30, 39), 72, 70, {}),
             (91.35, V(2.2, 25.6, 28.2), V(0, 34, 30.0), V(1.6, 26.6, 28.8), V(0, 34, 30.2), 48, 46, dict(az=200))]),
 # ================================================= SCENE 6: the biggest cliffhanger
 dict(id="s6a", set="court", t=(92.2, 105.3), scale=SCALE, held=HELD, web=dict(SAFE, stop=80, staff=[[60, .7]], glyphs=["mordren"], eyes2=["mordren"], auras=[["mordren", 0]], mark=[[90, 1.4]], near=[CROWD(flinch=[[90, .15]])], lightning=[[1.4, .6], [8.9, .8]]),
      path=dict(mordren=[[92.2, 0, 24], [92.9, 0, 24], [95.9, -29, .9], [200, -29, .9]]), hover=["mordren"],
      place=dict(kael=[0, -10, 0], orion=[-4.7, -17, -8], mordren=[0, 34, 180]), do=[f("kael", 92.2, "worried"), look("kael", 92.4, 0, -14), look("kael", 95.0, 0, -4), f("orion", 92.2, "angry"), f("kael", 98.6, "shock"), f("kael", 103.2, "fear"), f("mordren", 92.2, "neutral"), look("mordren", 96.4, 0, 6), look("mordren", 101.2, 8, 8)], arms=[("kael", 80, 93.0, None, 92), ("mordren", 80, 93.6, 40, 110), ("mordren", 96.6, 100.6, None, 74)],
      shots=[(92.2, V(2.8, .2, 3.8), V(-.6, -10.5, 4.9), V(1.8, -1.4, 4.0), V(-.4, -10.5, 4.9), 48, 44, {}),
             (93.7, V(4.6, -9.6, 3.0), V(0, 28, 25), V(3.4, -8.6, 3.6), V(0, 5, 7.0), 58, 52, dict(az=200)),
             (96.3, V(-2.6, -4.6, 5.6), V(0, 5, 7.0), V(-1.6, -3.0, 6.2), V(0, 5, 7.2), 46, 42, dict(az=200)),
             (98.9, V(-2.0, -1.8, 4.2), V(0, -10, 4.7), V(-1.0, -4.4, 4.5), V(0, -10, 4.8), 42, 36, dict(dof=.15)),
             (101.0, V(1.8, -2.6, 6.2), V(0, 5, 7.2), V(.9, -.8, 6.8), V(0, 5, 7.35), 40, 32, dict(az=200)),
             (103.3, V(1.4, -3.8, 4.3), V(0, -10, 4.75), V(.6, -5.8, 4.6), V(0, -10, 4.8), 38, 30, dict(dof=.2))]),
 dict(id="s6b", set="kingdom", t=(105.3, 109.9), web=dict(night=1, stormy=1, gate=105.45, shape=107.35, clouds=18, lightning=[[.15, .35], [1.2, .9], [2.6, .8], [3.7, .6]]),
      shots=[(105.3, V(-46, 170, 150), V(0, -380, 330), V(-20, 110, 160), V(0, -410, 430), 64, 68, dict(shake=(105.6, 2.5), roll=(-4, 2))),
             (107.55, V(10, 30, 226), V(0, -436, 520), V(0, -50, 260), V(0, -436, 530), 60, 48, dict(ease="in"))]),
 dict(id="s6c", set="court", t=(109.9, BLACK), scale=SCALE, web=dict(SAFE, stop=80, gate2=90, glyphs=["mordren"], eyes2=["mordren"], auras=[["mordren", 0]], env=dict(sky=[.34, .26, .52])), lift=dict(mordren=.9), hover=["mordren"],
      place=dict(mordren=[0, 5, 180]), do=[f("mordren", 109.9, "neutral"), look("mordren", 109.9, 0, -18)],
      shots=[(109.9, V(3.0, -4.6, 3.0), V(0, 5, 6.8), V(1.6, -2.4, 3.2), V(0, 5, 7.2), 52, 42, dict(az=200, ease="in"))]),
]


def keyed(K, x):
    for a, b in zip(K, K[1:]):
        if a[0] <= x < b[0]: u = (x - a[0]) / (b[0] - a[0]); u = u * u * (3 - 2 * u); return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]
    return K[0][1:] if x < K[0][0] else K[-1][1:]


def bake(p):
    sit = p.get("sit"); out = F1.bake(p); t0 = p["t"][0]; out["kit"] = "./eldoria2.js"
    for k, fr in enumerate(out["frames"]):
        x = t0 + k / FPS
        for w, K in p.get("slide", {}).items():                                  # a startled step backwards
            dx, dy = keyed(K, x); A = fr["actors"][w]; A["loc"] = [A["loc"][0] + dx, A["loc"][1] + dy, A["loc"][2]]; u = (x - K[0][0]) / (K[-1][0] - K[0][0])
            if 0 < u < 1: s = math.sin(u * 2 * math.pi) * .5; A["joints"]["Left Leg"] = [s, 0, 0]; A["joints"]["Right Leg"] = [-s, 0, 0]
        for w, K in p.get("path", {}).items(): dy, z = keyed(K, x); A = fr["actors"][w]; A["loc"] = [A["loc"][0], A["loc"][1] + dy, A["loc"][2] + z]
        for w in p.get("hover", []): A = fr["actors"][w]; A["loc"] = [A["loc"][0], A["loc"][1], A["loc"][2] + .25 * math.sin(x * 2.1)]; A["joints"]["Left Leg"] = [math.radians(-10 + 5 * math.sin(x * 2)), 0, 0]; A["joints"]["Right Leg"] = [math.radians(8 + 5 * math.sin(x * 2 + 1)), 0, 0]
    last = "neutral"
    for fr in out["frames"]:                                                     # Orion's beard hides his mouth: steady eyes, stern instead of startled
        if "orion" in fr["actors"]:
            A = fr["actors"]["orion"]; last = last if "talk" in A["face"] else A["face"]; A["face"] = {"angry": "slytalk"}.get(last, last)
    json.dump(out, open(os.path.join(CLIP, "web", p["id"] + ".json"), "w")); return out


F1.PARTS = PARTS; check = F1.check
if __name__ == "__main__":
    check()
    for p in PARTS:
        if len(sys.argv) < 2 or p["id"] in sys.argv[1:]: d = bake(p); print(p["id"], len(d["frames"]), end="  ")
    print()
