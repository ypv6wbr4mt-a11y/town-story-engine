"""THE FIRST MAGIC, episode 1: the whole film as data (times are film seconds). Run: python film.py [part ...]
Uses the camera and acting code of examples/price_of_crime/film.py; the places are in bounce/render/web/eldoria.js.
A shot: (start, pos A, look A, pos B, look B, fov A, fov B, options); it lasts until the next shot starts."""
import importlib.util, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); CLIP = os.path.join(ROOT, "bounce", "clips", "first_magic")
_s = importlib.util.spec_from_file_location("price_film", os.path.join(ROOT, "examples", "price_of_crime", "film.py")); PF = importlib.util.module_from_spec(_s); _s.loader.exec_module(PF)
FPS, END = 24, 122.5
BLACK = 120.15                                            # cut to black, then the title card
SCENE_T = [0.0, 25.9, 45.4, 65.6, 86.0, 106.7, END]
LINES = {"n1a": (.45, None), "n1b": (6.35, None), "n1c": (18.05, None), "n1d": (21.75, None), "h2": (28.55, "head"), "c2a": (33.0, None), "c2b": (36.95, None), "c2c": (41.3, None),
         "c3a": (54.55, None), "c3b": (56.25, None), "s3": (57.65, "bully"), "b4": (81.95, None), "c5a": (95.05, None), "c5b": (97.95, None), "n5a": (100.45, None), "n5b": (103.6, None),
         "v6": (110.6, "servant"), "a6a": (112.75, "ancient"), "a6b": (116.05, "ancient")}
CAST = dict(kael="fm_kael", head="fm_head", tess="fm_pyro", jax="fm_storm", dex="fm_cryo", bully="fm_s5", pyro="fm_wizfire", storm="fm_wizstorm", ice="fm_wizice", leaf="fm_wizleaf", kid="fm_cit3", mum="fm_cit2", dad="fm_cit9", ancient="fm_ancient", servant="fm_servant")
SCALE = dict(head=1.2, ancient=1.25, kid=.74)
PF.CLIP, PF.CAST, PF.LINES, PF.END = CLIP, CAST, LINES, END; envelope = PF.envelope
V = lambda *a: list(a)  # noqa: E731
f = lambda who, t, face: (who, "face", t, dict(face=face))  # noqa: E731
pose = lambda who, t, face=None, **p: (who, "pose", t, dict(pose={k.replace("_", "."): v for k, v in p.items()}, face=face, keep=True))  # noqa: E731
look = lambda who, t, turn=0, nod=0: (who, "look", t, dict(turn=turn, nod=nod))  # noqa: E731
turn = lambda who, t, yaw: (who, "turn", t, dict(yaw=yaw))  # noqa: E731
walk = lambda who, t, x, y: (who, "walk", t, dict(to=[x, y]))  # noqa: E731
CR = V(0, -26, 10)                                        # the crystal
ROWS = [[s * x + (.7 if j % 2 else -.7), -2 + 3 * j] for j in range(5) for x in (4.6, 9.0, 13.4) for s in (-1, 1)]   # the students at the front
PARTS = [
 # ================================================= SCENE 1: Eldoria
 dict(id="s1a", set="kingdom", t=(0, 6.3), web=dict(dive=[250, 400, 100, 230], escort=[dict(body="#8a2030", wing="#d8522a", belly="#ffc070", s=1.7, path=[[0, [-15, 402, 178]], [2.3, [-6, 262, 112]], [3.0, [10, 200, 100]]]), dict(body="#2a5a9a", wing="#5ab0e8", belly="#e0f0ff", s=1.3, path=[[0, [2, 380, 186]], [2.3, [16, 236, 134]], [3.0, [40, 200, 130]]])]),
      shots=[(0, V(-32, 424, 190), V(-6, 300, 128), V(-14, 306, 134), V(0, 40, 48), 62, 66, dict(roll=(12, -5), ease="in")),
             (2.2, V(4, 352, 30), V(0, 0, 58), V(-1, 178, 29), V(0, -70, 74), 66, 62, dict(roll=(-5, 2))),
             (4.3, V(96, 34, 104), V(4, -80, 118), V(52, 62, 152), V(0, -84, 130), 60, 54, dict(roll=(6, -3)))]),
 dict(id="s1b", set="market", t=(6.3, 14.7), web=dict(tricks=[["pyro", "fire"], ["storm", "storm"], ["ice", "ice"], ["leaf", "leaf"]],
        near=[dict(cast="cit", at=[[13.0, 11.5], [13.0, -2]], look=[0, 6], face=["happy", "grin"], seed=3), dict(cast="cit", n=5, area=[-7.4, 42, 7.4, 58], gap=3.6, keep=[[0, 40, 3.4]], walk=[0, -1.6], face=["happy", "neutral", "grin"]), dict(cast="cit", n=8, area=[-7.6, -4, 7.6, 26], gap=3.4, keep=[[-1.2, 22, 4.6], [-1.2, 17, 4.6], [3.4, 21, 5], [3, 15, 4.5], [0, 8, 3.6], [0, 2, 3.4], [-6, 8, 2.6], [6, 12, 5], [5, 5, 5], [5, 0, 5]], face=["happy", "joy", "grin", None], look=[-1, 22]), dict(cast="cit", n=6, area=[-7.6, -52, 7.6, -26], gap=3.6, keep=[[1, -22, 5], [0, -40, 2.6], [6, -30, 5], [6, -24, 5], [6, -38, 5]], look=[1, -20], face=["joy", "happy", "shock"], seed=9)]),
      place=dict(pyro=[-1.2, 17, 0], storm=[1.2, -22, 0], ice=[-5.0, 3, -40], leaf=[-4.4, -9, -40]),
      do=[f("pyro", 6.3, "smug"), walk("pyro", 6.3, -1.2, 24), f("storm", 6.3, "neutral"), f("storm", 8.6, "grin"), look("storm", 8.5, 0, -8), f("ice", 6.3, "happy"), f("leaf", 6.3, "happy")],
      arms=[("pyro", 6.2, 11, 74, 74), ("storm", 6.2, 11.2, 78, 78), ("ice", 6.2, 15, 70, 70), ("leaf", 6.2, 15, 70, 70)],
      shots=[(6.3, V(4.6, 30, 3.4), V(-1.0, 19, 5.4), V(2.2, 32.4, 4.4), V(-1.2, 22, 5.6), 54, 48, dict(roll=(-3, 0))),
             (8.45, V(-3.0, -11.5, 4.2), V(1.2, -22, 6.0), V(-.4, -13.2, 5.0), V(1.2, -22, 6.4), 50, 44, {}),
             (10.6, V(0, 58, 13), V(0, 0, 8), V(1.0, 4, 8.4), V(0, -80, 14), 68, 64, dict(roll=(6, -4), ease="in")),
             (12.75, V(3.4, 21, 5.2), V(11, 9, 4.4), V(2.6, 8.5, 5.0), V(11, -4.5, 4.4), 62, 60, dict(roll=(-4, 3)))]),
 dict(id="s1c", set="kingdom", t=(14.7, 18.0), web=dict(sign=16.05, clouds=30),
      shots=[(14.7, V(62, 24, 40), V(20, -180, 90), V(34, -92, 222), V(0, -330, 230), 66, 60, dict(roll=(8, 0), ease="lin")),
             (16.0, V(0, -72, 206), V(0, -300, 214), V(0, -92, 207), V(0, -300, 212), 58, 54, dict(kick=1))]),
 dict(id="s1d", set="market", t=(18.0, 21.45), web=dict(sigils=[[2, "kid", .62, 1.25]], wrist=[[18.0, 0], [18.9, 0], [19.2, 1]], wristo=dict(who="kid", k=2, ink="#2a1060", stops=["rgba(255,250,200,1)", "rgba(150,110,255,.95)", "rgba(90,40,255,0)"], hs=2.0),
        near=[dict(cast="cit", n=8, area=[-8, 2, 8, 15], gap=3.6, keep=[[0, 20, 5]], look=[0, 21], face=["joy", "happy", "grin"], cheer=[[19.2, 0], [19.6, 1]])]), scale=SCALE,
      place=dict(kid=[0, 21, 0], mum=[-3.0, 19.8, -22], dad=[3.0, 19.8, 22]),
      do=[f("kid", 18, "neutral"), look("kid", 18.6, 22, 0), f("kid", 19.2, "joy"), f("mum", 18, "happy"), f("mum", 19.4, "joy"), f("dad", 18, "happy"), f("dad", 19.4, "grin"), look("mum", 18.2, -18, 12), look("dad", 18.2, 18, 12), ("mum", "pose", 19.5, dict(pose={"larm.swing": 40, "rarm.swing": 60}, face="joy"))],
      arms=[("kid", 18.6, 22, 118, None)],
      shots=[(18.0, V(3.2, 31, 4.4), V(-.2, 20.5, 4.3), V(1.2, 29.2, 4.4), V(-.2, 20.5, 4.5), 46, 42, dict(roll=(-2, 1))),
             (19.9, V(-3.8, 26.4, 4.4), V(-.6, 21.4, 4.1), V(-2.6, 25.8, 4.6), V(-.6, 21.4, 4.4), 42, 38, {})]),
 dict(id="s1e", set="kingdom", t=(21.45, 25.9), web=dict(climb=1, seven=23.55, clouds=30, cheer=.2, vert=1),
      shots=[(21.45, V(40, -120, 62), V(0, -262, 150), V(16, -150, 120), V(0, -300, 190), 62, 60, dict(roll=(-5, 2))),
             (23.45, V(-10, -96, 212), V(0, -350, 262), V(0, -52, 232), V(0, -360, 352), 62, 68, dict(ease="out"))]),
 # ================================================= SCENE 2: the Awakening
 dict(id="s2", set="hall", t=(25.9, 45.4), scale=SCALE, lift=dict(head=2.1, tess=2.1, jax=2.1, dex=2.1), held=[("head", "staff")],
      web=dict(crystal=[[25.9, None, .6], [28.9, None, 1.5], [30.8, None, .7], [31.95, "#ff5a14", 1.1], [35.1, None, .6], [35.95, "#9a7bff", 1.0], [39.1, None, .6], [39.9, "#38c4ff", 1.0]], used=[[31.9, 35.2, 0], [35.9, 39.2, 2], [39.9, 45.4, 1]],
        fire=32.0, fireEnd=35.25, storm=[36.0, 39.1], ice=39.95, dpath=[[39.95, [0, -30, 8, 0, 0, .2]], [41.1, [0, -27, 25, 0, -.12, 2.6]], [43.35, [0, -25, 26, 0, -.12, 2.8]], [43.4, [6, -34, 26, .0, -.05, 2.8]], [45.4, [-4, 26, 25, .12, .05, 2.8]]],
        staff=[[25.9, .4], [28.6, .4], [29.0, 1.8], [30.6, 1.4], [31.2, .5]], cheer=[[25.9, 0], [33.6, 0], [34.0, .8], [35.2, 0], [37.7, 0], [38.1, .8], [39.2, 0], [42.4, 0], [42.9, 1]],
        hud=[dict(kind="rank", k=0, rank="A", t=[32.95, 35.25], d=.85), dict(kind="rank", k=2, rank="S", t=[36.9, 39.15], d=.95), dict(kind="rank", k=1, rank="SS", t=[41.25, 43.45], d=.95, y=.63)],
        near=[dict(at=ROWS, look=[0, -24], flinch=[[32.0, 0], [32.1, 1], [33.0, .8], [33.6, 0], [36.0, 0], [36.1, 1], [37.2, .6], [37.7, 0], [39.95, 0], [40.1, .8], [41.4, .8], [42.2, 0]], cheer=[[25.9, 0], [33.6, 0], [34.0, .9], [35.2, 0], [37.7, 0], [38.1, .9], [39.2, 0], [42.4, 0], [42.9, 1]])], keep=[[0, 0, 14], [-5, 18, 4], [4.5, 23, 4.5], [2, 27, 4], [0, 17, 6]]),
      place=dict(head=[-8.2, -17.4, -18], tess=[0, -19.4, 180], jax=[0, -19.4, 180], dex=[0, -19.4, 180]), hide=dict(tess=[(0, 30.7), (35.25, 99)], jax=[(0, 35.2), (39.15, 99)], dex=[(0, 39.1)]),
      do=[f("head", 25.9, "neutral"), pose("head", 28.5, "angry", rarm_swing=150, rarm_raise=6, larm_swing=40, larm_raise=24), pose("head", 31.0, "neutral", rarm_swing=30, rarm_raise=0, larm_swing=0, larm_raise=0),
          f("tess", 30.7, "neutral"), pose("tess", 31.4, None, rarm_swing=86), turn("tess", 33.1, 0), pose("tess", 33.5, "smug", rarm_swing=0), pose("tess", 34.1, "grin", rarm_swing=165, rarm_raise=-10),
          f("jax", 35.2, "neutral"), pose("jax", 35.55, None, rarm_swing=86), turn("jax", 37.1, 0), pose("jax", 37.5, "joy", rarm_swing=140, larm_swing=140, rarm_raise=30, larm_raise=30),
          f("dex", 39.1, "neutral"), pose("dex", 39.5, None, rarm_swing=86), turn("dex", 41.1, 0), pose("dex", 41.5, "smug", rarm_swing=60, larm_swing=60, rarm_raise=40, larm_raise=40)],
      shots=[(25.9, V(-9, 74, 27), V(0, -26, 17), V(0, 26, 15), V(0, -26, 13), 62, 60, dict(roll=(-5, 0), ease="out")),
             (28.2, V(-3.4, -5.4, 4.4), V(-8.0, -17.4, 8.6), V(-5.4, -7.6, 5.0), V(-8.2, -17.4, 9.2), 56, 50, dict(kick=1)),
             (30.75, V(7.2, -25.0, 7.8), V(.2, -20.4, 6.7), V(6.0, -24.8, 7.4), V(.2, -20.4, 6.7), 48, 44, {}),
             (31.98, V(0, 12, 8), V(0, -26, 13), V(0, 20, 9.5), V(0, -26, 15), 60, 66, dict(kick=1, shake=(32.0, 1.1))),
             (33.6, V(2.0, -9.4, 5.0), V(0, -20, 9.4), V(.6, -8.2, 5.2), V(0, -20, 10.2), 54, 58, {}),
             (35.25, V(-7.0, -25.0, 6.4), V(-.4, -20.4, 6.8), V(-5.8, -24.8, 6.6), V(-.4, -20.4, 6.8), 50, 46, {}),
             (35.98, V(-.6, 13, 7.2), V(0, -26, 21), V(.4, 18, 8.0), V(0, -24, 23), 68, 72, dict(kick=1, shake=(36.0, .9), roll=(-5, 2))),
             (37.7, V(-1.8, -9.2, 5.0), V(0, -20, 9.6), V(-.4, -8.0, 5.2), V(0, -20, 10.4), 54, 58, {}),
             (39.15, V(7.0, -25.4, 6.2), V(.2, -20.4, 6.8), V(5.8, -25.0, 6.4), V(.2, -20.4, 6.8), 48, 44, {}),
             (39.93, V(1.2, 21, 7.6), V(0, -26, 14), V(0, 25, 9.4), V(0, -26, 20), 60, 66, dict(shake=(39.95, .8))),
             (41.6, V(3.4, 1.5, 6.6), V(0, -23, 16.4), V(1.6, 4.0, 7.0), V(0, -23, 17.0), 64, 66, {}),
             (43.43, V(-3, -8.6, 8), V(1, 14, 4.6), V(3, -10, 9.5), V(0, 20, 9), 64, 66, dict(roll=(4, -3)))]),
 # ================================================= SCENE 3: the boy who had no magic
 dict(id="s3a", set="hall", t=(45.4, 50.1), web=dict(crystal=[[45, None, .8]], hud=[dict(kind="name", text="KAEL", t=[46.0, 47.85])], wrist=[[45, .0]],
        near=[dict(at=[[-5.6, 27], [5.4, 26], [-5.2, 22.6], [5.8, 21.4], [-5.8, 18], [5.4, 16.6], [-5.4, 13], [5.6, 11.6], [-5.6, 8], [5.4, 6.4], [-9, 24], [9, 23.5], [-9, 19.6], [9, 18.4], [-5.4, 3], [5.6, 1.6]], look=[0, 12], face=["sus", "neutral", "smug", None])], keep=[[0, 15, 15]], aisle=4.6),
      place=dict(kael=[0, 27, 180]), do=[f("kael", 45.4, "worried"), walk("kael", 45.4, 0, 4), look("kael", 47.0, 0, 4)],
      shots=[(45.4, V(-2.4, 18.8, 4.4), V(0, 26.8, 4.5), V(-2.2, 5.6, 4.4), V(0, 13.4, 4.5), 46, 44, dict(ease="lin")),
             (47.9, V(2.4, 22.5, 6.2), V(0, -26, 9.4), V(1.6, 15.5, 5.4), V(0, -26, 10.6), 56, 54, dict(roll=(3, 0)))]),
 dict(id="s3b", set="hall", t=(50.1, 63.4), scale=SCALE, lift=dict(head=2.1), held=[("head", "staff")],
      web=dict(crystal=[[50, None, .75], [51.6, None, .9], [52.3, None, .02]], dead=52.4, staff=[[50, .3]], laugh=[[50, 0], [57.2, 0], [57.5, 1], [60.2, 1], [61.5, .7]], hud=[dict(kind="none", t=[54.35, 57.45])], wrist=[[50, 0]],
        near=[dict(at=[[-6.4, 2.6], [6.0, 3.2], [9.2, 1.8], [-9.6, 1.6], [-3.4, 6.2], [3.2, 7], [7.4, 7.2], [-7.4, 7.0], [-11.2, 6], [11.4, 6.2], [0.2, 10.5], [-4.6, 11.2], [5, 11.4]], look=[0, -18], laugh=[[50, 0], [57.2, 0], [57.5, 1], [60.2, 1], [61.5, .7]], face=["sus", "neutral", "worried"])], keep=[[0, 6, 14]]),
      place=dict(kael=[0, -19.4, 180], head=[-8.2, -17.4, -40], bully=[-.6, 2.2, 180]), dais=1, hide=dict(bully=[(61.05, 99)]),
      do=[f("kael", 50.1, "worried"), pose("kael", 51.0, "worried", rarm_swing=88), look("kael", 53.2, 24, 0), f("kael", 53.2, "fear"), pose("kael", 54.9, "sad", rarm_swing=0), look("kael", 55.0, 0, 10), ("kael", "turn", 57.6, dict(yaw=0)), look("kael", 58.0, 0, 18), walk("kael", 60.9, 0, -4), f("kael", 57.6, "sad"),
          f("bully", 50.1, "neutral"), ("bully", "point", 57.45, dict(xy=[0, -19], face="grin")), f("bully", 57.5, "grin"), f("head", 50.1, "neutral"), look("head", 52.6, -40, 6), f("head", 59.6, "worried"), look("head", 59.8, -34, 10)],
      arms=[("bully", 57.35, 60, None, 92)],
      shots=[(50.1, V(7.6, -25.0, 7.4), V(.2, -20.4, 6.7), V(6.2, -24.8, 7.0), V(.2, -20.4, 6.7), 50, 45, {}),
             (52.15, V(-3.2, -23.8, 7.2), V(.2, -18.8, 6.6), V(-2.7, -23.4, 7.0), V(.2, -18.8, 6.7), 46, 42, {}),
             (54.2, V(0, 3, 14), V(0, -26, 10), V(0, -3, 11), V(0, -26, 9.6), 54, 48, {}),
             (57.2, V(-3.2, -9, 5.4), V(-.4, 3.4, 4.8), V(-1.8, -6.6, 5.0), V(-.4, 3.4, 4.7), 48, 42, {}),
             (59.55, V(-3.6, -8.2, 8.0), V(-8.2, -17.4, 7.9), V(-4.8, -9.8, 8.0), V(-8.2, -17.4, 8.0), 44, 38, {}),
             (61.1, V(1.6, -1.6, 4.0), V(0, -16, 5.6), V(.8, 2.4, 3.8), V(0, -6, 4.4), 48, 44, {})]),
 dict(id="s3c", set="hall", t=(63.4, 65.6), web=dict(crystal=[[50, None, .02]], dead=40, wrist=[[63.4, 0], [63.9, 0], [64.3, 1.2], [64.6, .7], [65.0, 1.3]], wristo=dict(hs=3.4, li=4),
        near=[dict(at=[[-6, 8], [6, 7], [-3.4, 4], [3.6, 3], [-8, 3], [8, 2]], look=[0, -10], laugh=[[50, .8]], face=["smug", "grin"])], keep=[[0, 8, 9]]),
      place=dict(kael=[0, 16, 0]), do=[f("kael", 63.4, "sad"), look("kael", 63.4, 20, 12), f("kael", 64.1, "shock")], arms=[("kael", 63.3, 66, 84, None)],
      shots=[(63.4, V(-3.4, 21.8, 5.9), V(-.7, 16.8, 4.4), V(-2.8, 21.0, 5.5), V(-.8, 16.9, 4.3), 46, 40, dict(dof=.2))]),
 # ================================================= SCENE 4: the forbidden library
 dict(id="s4a", set="kingdom", t=(65.6, 67.5), web=dict(night=1, clouds=36),
      shots=[(65.6, V(-74, -70, 214), V(0, -330, 214), V(-40, -128, 186), V(0, -330, 206), 58, 54, dict(roll=(-4, 0)))]),
 dict(id="s4b", set="cellar", t=(67.5, 73.2), web=dict(open=70.6, rune=69.5, mark=[[67, .7], [69.4, .7], [69.8, 1.4], [73, 1.2]]),
      place=dict(kael=[0, 16, 180]), do=[f("kael", 67.5, "worried"), walk("kael", 67.5, 0, 3), look("kael", 68.2, 18, 0), look("kael", 69.4, 0, -6), f("kael", 69.7, "shock"), f("kael", 72.0, "shock")], arms=[("kael", 67.4, 70.4, 58, None)],
      shots=[(67.5, V(2.4, 8.0, 4.4), V(-.3, 15.6, 4.5), V(2.0, -2.0, 4.6), V(-.3, 5.6, 4.5), 48, 46, dict(ease="lin")),
             (69.45, V(3.0, 13.5, 6.4), V(0, -18, 6.2), V(2.2, 10.5, 6.0), V(0, -18, 6.4), 56, 54, dict(shake=(70.7, .22))),
             (71.75, V(-1.6, -7.0, 4.0), V(0, 3, 4.6), V(-.8, -5.2, 4.2), V(0, 3, 4.7), 46, 40, {})]),
 dict(id="s4c", set="library", t=(73.2, 77.7), web=dict(mark=[[70, .8]]), place=dict(kael=[0, 30, 180]), do=[f("kael", 73.2, "shock"), walk("kael", 73.2, 0, 16), look("kael", 73.6, 0, -18), look("kael", 75.0, 26, -14)],
      shots=[(73.2, V(3.4, 38.5, 5.4), V(0, -20, 11), V(0, 35, 37), V(0, -24, 40), 66, 74, dict(ease="in")),
             (75.6, V(-14, -4, 13), V(-29.0, -19.2, 14.6), V(-19.5, -9.5, 14.6), V(-29.4, -19.5, 15.0), 54, 46, dict(roll=(-5, 2)))]),
 dict(id="s4d", set="library", t=(77.7, 86.0), web=dict(touch=80.65, open=80.95, mark=[[70, .8], [80.6, .8], [80.8, 1.5]]), klift=[(77, 1.05)],
      place=dict(kael=[0, -1.75, 180]), do=[f("kael", 77.7, "neutral"), look("kael", 77.7, 0, 5), f("kael", 79.4, "shock"), pose("kael", 79.9, None, rarm_swing=70), pose("kael", 81.3, "fear", rarm_swing=20, larm_swing=20), look("kael", 81.4, 30, -14), look("kael", 82.6, -30, -10), ("kael", "turn", 83.0, dict(yaw=0)), look("kael", 83.6, 18, -6), look("kael", 84.8, -14, -4), f("kael", 83.3, "fear")],
      shots=[(77.7, V(.5, -2.4, 11.2), V(0, -5.0, 4.9), V(0, -3.0, 9.8), V(0, -5.0, 4.9), 44, 40, dict(roll=(-6, 0))),
             (79.55, V(-6.0, -9.0, 6.6), V(0, -3.0, 5.4), V(-5.0, -8.6, 6.4), V(0, -2.8, 5.5), 46, 42, {}),
             (80.93, V(4, 26, 4), V(0, -14, 24), V(2, 22, 5), V(0, -14, 34), 72, 78, dict(kick=1, shake=(80.95, .7), roll=(-4, 3))),
             (83.2, V(3.2, 6.6, 5.6), V(0, -1.75, 5.6), V(1.4, 5.0, 5.7), V(0, -1.75, 5.7), 44, 40, dict(dof=.3))]),
 # ================================================= SCENE 5: the first magic
 dict(id="s5a", set="library", t=(86.0, 94.6), web=dict(touch=80.65, open=80.95, mark=[[85, 1.2], [86.5, 2.0]], magic=86.3, kp=[0, 8, 0], swirl=88.1, rise=[[86, 0], [88.4, 0], [91.5, 3.2], [95, 4.4]]), rise=[[86, 0], [88.4, 0], [91.5, 3.2], [95, 4.4]],
      place=dict(kael=[0, 8, 0]), do=[f("kael", 86, "shock"), look("kael", 86.0, 20, 14), look("kael", 87.4, 0, 0), pose("kael", 88.4, "fear", rarm_swing=20, larm_swing=20, rarm_raise=55, larm_raise=55), pose("kael", 90.9, "angry", rarm_swing=24, larm_swing=24, rarm_raise=80, larm_raise=80), look("kael", 92.2, 0, -14)], arms=[("kael", 85.9, 87.2, 84, None)],
      shots=[(86.0, V(-3.4, 13.4, 6.8), V(-.8, 8.8, 4.2), V(-3.0, 14.6, 6.4), V(-.5, 8.4, 4.4), 46, 48, {}),
             (87.3, V(3, 22, 34), V(0, 7, 2), V(-2, 25, 30), V(0, 7, 3), 62, 60, dict(roll=(-10, 8), shake=(87.35, .3))),
             (89.5, V(15, 21, 6), V(0, 8, 5.6), V(-11, 24, 6.5), V(0, 8, 7), 58, 56, dict(roll=(4, -4), ease="lin")),
             (92.0, V(2.0, 17.5, 3.0), V(0, 8, 8.4), V(-.8, 20.0, 3.2), V(0, 8, 10.4), 56, 64, dict(shake=(92.1, .35)))]),
 dict(id="s5b", set="kingdom", t=(94.6, 97.55), web=dict(night=1, burst=94.7, clouds=36, hud=[dict(kind="warn", t=[94.75, 97.55])]),
      shots=[(94.6, V(30, -84, 196), V(0, -330, 252), V(10, -40, 236), V(0, -330, 300), 62, 68, dict(shake=(94.7, 2.5), ease="out"))]),
 dict(id="s5c", set="hall", t=(97.55, 100.3), scale=SCALE, held=[("head", "staff")], web=dict(crystal=[[97, None, .4], [97.7, "#ffc24a", 1.1]], staff=[[97, .8]], hud=[dict(kind="first", t=[97.75, 100.3])], keep=[[0, 8, 13], [0, 22, 7]], env=dict(sky=[.34, .28, .44]),
        near=[dict(at=[[-5.6, 9], [5.4, 9.4], [-3.0, 6.0], [3.4, 5.8], [-8.4, 6.2], [8.6, 5.6], [-6, 2.4], [6.2, 2.0], [-10.6, 2.6], [10.6, 2.2]], look=[0, 40], up=1, flinch=[[97.5, .5], [98, .9], [99.4, .4]], face=["shock", "fear", "worried"])]),
      place=dict(head=[0, 11.5, 0]), do=[f("head", 97.55, "shock"), look("head", 97.6, 0, -16)],
      shots=[(97.55, V(-2.4, 24, 3.2), V(0, 6, 7.8), V(.6, 21.5, 3.6), V(0, 6, 7.6), 56, 52, dict(shake=(97.6, .4), roll=(-3, 2)))]),
 dict(id="s5d", set="hall", t=(100.3, 104.95), web=dict(crystal=[[97, None, .7], [103.75, "#ffc24a", .9]], people=0, keep=[[0, 10, 40]], eighth=103.75, near=[]),
      shots=[(100.3, V(-12, 14, 8), V(0, -26, 15), V(-3, 4, 11), V(0, -26, 16.5), 60, 56, dict(roll=(-4, 0))),
             (103.1, V(3, 10, 13), V(0, -22, 18), V(0, 3, 15), V(0, -22, 19.4), 56, 50, dict(ease="in"))]),
 dict(id="s5e", set="library", t=(104.95, 106.7), web=dict(touch=80.65, open=80.95, mark=[[85, 2]], magic=86.3, kp=[0, 8, 0], swirl=88.1, rise=[[86, 5]]), rise=[[86, 5]],
      place=dict(kael=[0, 8, 0]), do=[f("kael", 104.95, "angry"), pose("kael", 104.95, "angry", rarm_swing=24, larm_swing=24, rarm_raise=80, larm_raise=80)],
      shots=[(104.95, V(3.4, 17.6, 8.2), V(0, 8, 9.7), V(1.6, 14.6, 9.2), V(0, 8, 9.8), 50, 42, dict(ease="in"))]),
 # ================================================= SCENE 6: the cliffhanger
 dict(id="s6a", set="ruin", t=(106.7, 108.75), web=dict(lightning=[[.12, 1], [1.45, .8]]),
      shots=[(106.7, V(-34, 62, 58), V(0, -120, 104), V(-12, 22, 74), V(0, -120, 108), 60, 56, dict(roll=(-5, 0)))]),
 dict(id="s6b", set="throne", t=(108.75, BLACK), scale=SCALE, held=[("ancient", "darkstaff")], sit=("ancient", 112.45, 113.5, -30.0),
      web=dict(eyes=[109.35], staff=[[108, .12], [112.9, .15], [113.9, 1.2], [116, 1.0], [118.4, 2.0]], aura=[113.7], lightning=[[.6, .35]]),
      place=dict(ancient=[0, -32.4, 0], servant=[1.6, 34, 180]), klift=[], do=[f("ancient", 108.75, "sleep"), f("ancient", 109.35, "evil"), look("ancient", 108.75, 0, 14), look("ancient", 109.3, 0, 0), ("servant", "run", 109.4, dict(to=[1.6, -10], stop=True)), f("servant", 108.75, "fear"), pose("servant", 112.0, "fear", torso_pitch=16, rarm_swing=40, larm_swing=40), ("ancient", "turn", 114.35, dict(yaw=72)), f("ancient", 116.0, "evil"), look("ancient", 117.9, 0, 6)],
      arms=[("ancient", 108.6, 112.6, 38, 62), ("ancient", 112.9, 125, 8, 58)],
      shots=[(108.75, V(1.4, -23.6, 7.4), V(0, -32.4, 7.9), V(.5, -26.4, 7.8), V(0, -32.4, 8.0), 44, 34, dict(dof=.25)),
             (110.35, V(-1.6, -17.6, 5.4), V(1.6, 2, 3.8), V(-1.0, -18.6, 5.0), V(1.6, -10, 4.0), 54, 44, {}),
             (112.4, V(4.6, -19.4, 3.6), V(0, -31.4, 8.0), V(3.0, -18.0, 3.4), V(0, -30.6, 9.0), 52, 50, dict(roll=(3, 0))),
             (114.4, V(9.4, -33.0, 10.7), V(-24, -22.6, 12.4), V(7.6, -32.4, 10.8), V(-24, -22.2, 12.9), 52, 46, {}),
             (116.0, V(-9.2, -26.6, 7.8), V(0, -30, 8.6), V(-6.6, -28.2, 8.4), V(0, -30, 8.7), 44, 38, dict(dof=.2, az=30)),
             (118.2, V(-5.6, -30.6, 8.3), V(0, -30, 8.8), V(-4.4, -30.4, 8.5), V(0, -30, 8.85), 40, 30, dict(dof=.3, az=-30))]),
]


def bake(p):
    G = PF.PS.W.P["gaits"]["walk"]; G.setdefault("_s", G["step"]); G["step"] = G["_s"] * 2          # a calm walk, not the usual hurry
    out = PF.bake(p); t0 = p["t"][0]; n = len(out["frames"]); out["kit"] = "./eldoria.js"; out["web"]["scale"] = p.get("scale", {})
    lerp = lambda K, x: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(K, K[1:]) if a[0] <= x < b[0]), K[0][1] if x < K[0][0] else K[-1][1])  # noqa: E731
    for k, fr in enumerate(out["frames"]):
        x = t0 + k / FPS
        if p.get("dais"):                                                                                # up and down the round steps
            l = list(fr["actors"]["kael"]["loc"]); st = lambda q: 2.1 if q < 14 else 1.4 if q < 17 else .7 if q < 20 else 0; q = math.hypot(l[0], l[1] + 26); l[2] += sum(st(q + e) for e in (-.6, -.3, 0, .3, .6)) / 5; fr["actors"]["kael"]["loc"] = l  # noqa: E731
        for key in ("klift", "rise"):
            if p.get(key): l = list(fr["actors"]["kael"]["loc"]); l[2] += lerp(p[key], x) + (.18 * math.sin(x * 2.2) if key == "rise" and lerp(p[key], x) > .3 else 0); fr["actors"]["kael"]["loc"] = l
        if p.get("rise") and lerp(p["rise"], x) > .3:                                  # floating: legs hang and drift
            J = fr["actors"]["kael"]["joints"]; J["Left Leg"] = [math.radians(-12 + 6 * math.sin(x * 2)), 0, 0]; J["Right Leg"] = [math.radians(10 + 6 * math.sin(x * 2 + 1)), 0, 0]
        if p.get("sit"):
            w, a, b, y1 = p["sit"]; u = min(1, max(0, (x - a) / (b - a))); u = u * u * (3 - 2 * u); A = fr["actors"][w]; J = A["joints"]
            A["loc"] = [A["loc"][0], A["loc"][1] + (y1 + 32.4) * u, A["loc"][2] + 2.15 + .25 * u]
            for leg in ("Left Leg", "Right Leg"): J[leg] = [J[leg][0] + (math.radians(86) - J[leg][0]) * (1 - u), J[leg][1], J[leg][2]]
    for fr in out["frames"]:                                                                              # his beard hides his mouth: one steady, angry face
        if "ancient" in fr["actors"] and fr["actors"]["ancient"]["face"] != "sleep": fr["actors"]["ancient"]["face"] = "slytalk"
    for who, kind in p.get("held", []): out["held"].setdefault(who, []).append([kind, 0, 999])
    json.dump(out, open(os.path.join(CLIP, "web", p["id"] + ".json"), "w")); return out


def check():
    prev = bad = 0
    for p in PARTS:
        assert abs(p["t"][0] - prev) < 1e-6, p["id"]; prev = p["t"][1]; ts = [s[0] for s in p["shots"]] + [p["t"][1]]; assert abs(ts[0] - p["t"][0]) < 1e-6, p["id"]
        for a, z in zip(ts, ts[1:]):
            if z - a > 3.02: print("LONG SHOT", p["id"], a, round(z - a, 2)); bad += 1
    L = sorted((v[0], v[0] + envelope(k)[0], k) for k, v in LINES.items())
    for a, z in zip(L, L[1:]):
        if a[1] > z[0]: print("VOICES OVERLAP", a, z); bad += 1
    for a, z, k in L:
        q = next(p for p in PARTS if p["t"][0] <= a < p["t"][1])
        if LINES[k][1] and z > q["t"][1] + .05: print("SPEAKER CUT OFF", k, a, z, q["id"]); bad += 1
    print("check:", bad, "problems,", sum(len(p["shots"]) for p in PARTS), "shots,", prev, "s"); return bad


if __name__ == "__main__":
    check()
    for p in PARTS:
        if len(sys.argv) < 2 or p["id"] in sys.argv[1:]: d = bake(p); print(p["id"], len(d["frames"]), "frames")
