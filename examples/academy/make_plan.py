"""Writes bounce/clips/academy/plan.json ("In This Academy: Every Student Has a Secret Power").
Run: python examples/academy/make_plan.py     then: python bounce/tools/vo_gaps.py bounce/clips/academy
Sets: academy_front, academy_hall, academy_arena, academy_library, academy_lab (render/setlib). +x = screen left; camera side = +y.
Free camera flights: "cam": [[t, x, y, z, look x, y, z, fov], ...]. The hero's powers: BLUE (left eye) and RED (right eye)."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "academy", "plan.json")
FRONT, HALL, ARENA, LIB, LAB = "academy_front", "academy_hall", "academy_arena", "academy_library", "academy_lab"
KIDS = ["ac_" + n for n in "remy kai milo mia nora zoe rosa dex lily jax tess theo mom ben".split()]
beats, gaps = [], {}


def W(text, word, off=0, n=1):
    ws = [re.sub(r"[^a-z0-9'-]", "", w.lower()) for w in text.split()]
    k = [i for i, w in enumerate(ws) if w == word]
    return "w%d%s" % (k[n - 1], ("%+g" % off) if off else "")


def beat(text, set, place, shots, gap=0.0, **kw):
    """gap: silent seconds before this beat's first word."""
    kw.setdefault("life", [0, 0])
    if gap:
        gaps[str(len(beats))] = gap
    beats.append(dict(text=text, set=set, place=place, shots=shots, **kw))


def fly(at, *keys, on=None, **kw):
    return dict(at=at, cam=[list(k) for k in keys], **({"on": on} if on else {}), **kw)


def shot(at, on, size="medium", height="chest", az=0, **kw):
    kw.setdefault("world_az", True)
    return dict(at=at, on=on, size=size, height=height, az=az, **kw)


def do(who, verb, at=0, **kw):
    return dict(who=who, do=verb, at=at, **kw)


def pose(who, p, at=0, face=None, **kw):
    return dict(who=who, do="pose", pose=p, at=at, keep=True, **({"face": face} if face else {}), **kw)


def face(who, f, at=0):
    return dict(who=who, do="face", face=f, at=at)


def fx(mode, el, on, at=0, until=None, size=1.0, **kw):
    d = dict(mode=mode, el=el, at=at, size=size, **{"from" if mode == "stream" else "on": on}, **kw)
    return dict(d, until=until) if until is not None else d


TOUCH = {"rarm.swing": 84, "rarm.raise": -4, "head.nod": 4}
CAST_ = {"rarm.swing": 96, "larm.swing": 96}
UP = {"rarm.swing": 160, "larm.swing": 160, "rarm.raise": 24, "larm.raise": 24, "head.nod": -10}
WIDE = {"rarm.raise": 62, "larm.raise": 62, "rarm.swing": 14, "larm.swing": 14, "head.nod": -6}
GRAB = {"rarm.swing": 70, "larm.swing": 70, "torso.pitch": -8}
MACH = [0, -8, 0]
LAMPS = [[0, -6, 34], [0, -26, 34], [0, 14, 34]]


def machine(core="pm_core_idle", spin=1.0, dur=8.0, cores=None):
    """The power machine; cores = [(core, show, hide)] changes its colour on words; two gyroscope rings spin."""
    ps = [dict(prop="power_machine", name="machine", pos=MACH)]
    for c, a, b in cores or [(core, None, None)]:
        ps.append(dict(prop=c, name="powers", pos=MACH, **({"show": a} if a is not None else {}), **({"hide": b} if b is not None else {})))
    n = max(2, int(dur * 6))
    ps.append(dict(prop="pm_ring", name="ring", pos=[0, -8, 6], path=[[dur * i / n, 0, -8, dur * i / n * 150 * spin, 6, 0] for i in range(n + 1)]))
    ps.append(dict(prop="pm_ring", name="ring2", pos=[0, -8, 6], scale=.86, path=[[dur * i / n, 0, -8, 40, 6, dur * i / n * 190 * spin] for i in range(n + 1)]))
    return ps


def lamps(on=True, blink=None):
    if not blink:
        return [dict(prop="ac_chandelier" if on else "ac_chandelier_off", name="chandelier", pos=p, scale=1.5) for p in LAMPS]
    out = []
    for i, p in enumerate(LAMPS):
        ks = [[t + .03 * i, bool(k % 2 == 0)] for k, t in enumerate(blink)]
        out.append(dict(prop="ac_chandelier", name="chandelier", pos=p, scale=1.5, vis=[[0, True]] + [[t, v] for t, v in ks][1:]))
        out.append(dict(prop="ac_chandelier_off", name="chandelier off", pos=p, scale=1.5, vis=[[0, False]] + [[t, not v] for t, v in ks][1:]))
    return out


CROWD = [[-9.5, -10, 40], [-7.6, -14.5, 25], [-13.4, -6.2, 60], [9.5, -10, -40], [7.6, -14.5, -25], [13.4, -6.2, -60], [-13.4, -0.6, 80], [13.4, -0.6, -80], [-12.8, -14.2, 45], [12.8, -14.2, -45]]

# 0 HOOK: a drone dives over the golden gates while flying students shoot past ----------------------------------------------
t = "In my academy, every student is born with a special power…"
c1 = 1.72
beat(t, FRONT, {"zoe": [0, 0, 0], "jax": [0, 0, 0], "mia": [0, 0, 0], "remy": [0, 0, 0]},
     [fly(0, [0, 58, 118, 60, 0, -66, 34, 58], [.85, 30, 82, 36, 0, -70, 30, 60], [c1, 9, 56, 19, 0, -72, 27, 62]),
      fly(c1, [c1, -3.4, 38, 11.5, 0, -50, 16, 64], [2.6, -2.4, 14, 12, 0, -60, 18, 62], [3.5, 0, -8, 19, 0, -86, 22, 60])],
     do=[do("zoe", "glide", 0, path=[[0, 36, 78, 46], [.55, 37, 86, 45], [1.05, 48, 114, 50]], face="joy"),
         do("jax", "glide", 0, path=[[0, 24, 60, 38], [1.05, 26, 104, 38]], face="grin", larm=20),
         do("mia", "glide", 0, path=[[0, 4, -10, 46], [.8, 6, 24, 30], [1.8, -2, 66, 16]], face="joy"),
         do("remy", "glide", 0, path=[[0, 8, -76, 36], [c1, 5.5, -50, 26], [2.75, -7.5, 16, 10], [3.5, -12, 50, 9]], face="joy", larm=20)],
     fx=[fx("aura", "blue", "zoe.feet", 0, .7, 1.2), fx("aura", "fire", "jax.feet", 0, 1.0, 1.3), fx("aura", "time", "mia.feet", 0, 1.8, 1.3), fx("aura", "fire", "remy.feet", c1, 3.4, 1.3)],
     props=[dict(prop="student_group", name="students", pos=[0, 20, 0], path=[[0, 0, 22, 180], [3.6, 0, 8, 180]]),
            dict(prop="student_group", name="students", pos=[0, -8, 0], path=[[0, 0, 4, 180], [3.6, 0, -10, 180]])],
     sfx=[["whoosh", 0, .6], ["ac_boom", 0, .8], ["whoosh", c1 - .05, .5], ["whoosh", 2.4, .5]])

# 1 the mysterious new student ---------------------------------------------------------------------------------------------
t = "but nobody knows what happens when someone has two."
beat(t, FRONT, {"hero": [0, 2.5, 0], "zoe": [6.4, 1, 40], "ben": [-6.4, -1, -30], "theo": [-6.8, 7.0, -20]},
     [fly(0, [0, 2.6, 17, 1.5, 0, 2, 5.6, 52], [2.1, 1.4, 20, 1.5, 0, 9, 5.6, 46], on="hero"),
      fly(W(t, "someone", -.12), [W(t, "someone", -.12), .5, 18.6, 4.8, 0, 11.5, 4.7, 40], [W(t, "two"), .15, 16.0, 4.75, 0, 11.6, 4.66, 28], [W(t, "two", 1.4), 0, 15.1, 4.72, 0, 11.6, 4.64, 23], on="hero")],
     do=[face("hero", "blank"), do("hero", "walk", 0, to=[0, 11.6]), do("zoe", "look", .5, turn=-30), do("ben", "look", .4, turn=30), face("zoe", "shock", W(t, "happens")), face("ben", "worried"), face("theo", "shock"),
         do("hero", "look", W(t, "two", .15), turn=0)],
     wear=[dict(who="hero", kind="eyes2", show=W(t, "two"))], seed=4,
     sfx=[["ac_energy", W(t, "has"), .55], ["ac_boom", W(t, "two"), .9]])

# 2 first day: the entrance hall ---------------------------------------------------------------------------------------------
t = "Every student must reveal their power on their first day."
tess = {"tess": [2.35, -4.6, 90], "principal": [6.6, -4.4, 40]}
beat(t, HALL, tess, [fly(0, [0, 2, 40, 27, 0, -24, 21, 66], [1.0, 1.5, 32, 15, 0, -20, 14, 64], [1.75, 3, 23, 7, 0, -10, 7.5, 60]),
                     fly(W(t, "power", -.1), [W(t, "power", -.1), -7.6, 4.0, 4.4, 2.0, -6, 5.0, 54], [W(t, "day", .5), -6.4, 3.2, 4.6, 2.2, -6, 5.0, 50], on="tess")],
     gap=.8, spots=CROWD, life=[0, 10], seed=3,
     do=[pose("tess", TOUCH, 0, "happy", pre=True), face("tess", "joy", W(t, "power")), face("principal", "neutral"), do("principal", "nod", W(t, "first"))],
     props=machine(cores=[("pm_core_idle", None, W(t, "power")), ("pm_core_blue", W(t, "power"), None)]) + lamps(),
     fx=[fx("aura", "water", "tess.l", W(t, "power"), size=1.2), dict(mode="burst", els=["water"], on=[0, -6.5, 6], size=4, at=W(t, "power"), sfx="sparkle")], sfx=[["ac_chime", 0, .5]])

# 3 the training arena -------------------------------------------------------------------------------------------------------
t = "Some can control fire,"
beat(t, ARENA, {"remy": [0, 1, -14]}, [fly(0, [0, 6.5, 13, 2.0, 0, 0, 6.5, 60], [2.0, 3.0, 14.5, 2.4, 0, 0, 7.5, 58], on="remy")], spots=[[-12, -7, 40], [12, -7, -40], [-9, -11, 25], [9, -11, -25]], life=[0, 4],
     do=[pose("remy", UP, 0, "grin", pre=True), face("remy", "joy", W(t, "fire"))],
     fx=[fx("aura", "fire", "remy.r", 0, size=1.5), fx("aura", "fire", "remy.l", 0, size=1.5), fx("pillar", "fire", [7, -7, 0], W(t, "control"), h=12, size=1.7), fx("pillar", "fire", [-7, -7, 0], W(t, "control", .12), h=12, size=1.7),
         fx("pillar", "fire", [0, -11, 0], W(t, "fire"), h=16, size=2.2)], sfx=[["whoosh", 0, .7], ["ac_boom", W(t, "fire"), .5]])
t = "others can fly,"
beat(t, ARENA, {"lily": [0, 0, 0], "milo": [0, 0, 0], "kai": [6, -2, 20], "nora": [-5, -3, -10]}, [fly(0, [0, 2, 15, 5, 0, -14, 11, 64], [1.6, -1, 13, 6.5, 0, -6, 11, 60])],
     do=[do("lily", "glide", 0, path=[[0, -9.6, -19, 11.0], [.45, -7.6, -8, 11.5], [1.5, 3.2, 10.5, 8.5]], face="joy"), do("milo", "glide", 0, path=[[0, 11.4, -30, 16.4], [.6, 10.4, -14, 15.6], [1.6, -1.5, 3, 12]], face="grin", larm=20),
         pose("kai", UP, .1, "joy"), do("nora", "point", .15, xy=[-3, 8], face="shock")],
     fx=[fx("aura", "wind", "lily.feet", 0, size=1.4), fx("aura", "blue", "milo.feet", 0, size=1.2)], sfx=[["whoosh", .5, .6]])
t = "and some can even control time."
n = 16
beat(t, ARENA, {"dex": [3.0, 1.5, -28], "ben": [-3.6, -1.6, 24]},
     [fly(0, [0, 3.5, 15, 4.2, 0, -1, 5.6, 58], [1.4, 1.6, 13.6, 4.4, 0, -1, 5.8, 56], on=["dex", "ben"]), fly(W(t, "time", -.05), [W(t, "time", -.05), 6.8, 10.2, 3.2, 2.3, 0, 5.6, 54], [W(t, "time", 1.3), 5.6, 9.4, 3.3, 2.4, 0, 5.6, 50], on="dex")],
     do=[pose("dex", {"rarm.swing": 98, "rarm.raise": 4, "larm.raise": 20}, 0, "smug", pre=True), do("ben", "glide", 0, path=[[0, -3.6, -1.6, 2.6], [3.2, -3.6, -1.5, 2.9]], face_to=24, face="shock", pose={"rarm.swing": 120, "larm.swing": -40, "lleg.swing": 48, "rleg.swing": -42, "torso.pitch": 8})],
     props=[dict(prop="time_clock", name="time", pos=[0, -7, 7.5]),
            dict(prop="floor_glow", name="glow", pos=[-3.6, -1.6, .03])] +
           [dict(prop=h, name="clock", pos=[0, -6.8, 7.5], path=[[3.4 * i / n, 0, -6.8, 0, 7.5, 0] for i in range(2)]) for h in ("clock_hand_short",)] +
           [dict(prop="clock_hand_long", name="clock", pos=[0, -6.35, 7.5], spin=-260)] +
           [dict(prop="soccer_ball", name="ball", pos=[-6.4, 1.2, 4.0], path=[[0, -6.4, 1.2, 0, 4.2], [W(t, "time"), -6.2, 1.2, 8, 4.25], [W(t, "time", .7), -7.6, .4, 220, 1.0]]), dict(prop="ledger", name="book", pos=[-1.0, .6, 7.0], yaw=40, path=[[0, -.6, .4, 40, 8.3], [3.4, -.6, .4, 60, 8.5]]),
            dict(prop="ledger", name="book", pos=[-6.6, -3, 6.6], yaw=-20, path=[[0, -6.6, -3, -20, 6.4], [3.4, -6.6, -3, -44, 6.7]])],
     fx=[fx("aura", "time", "dex.r", 0, size=1.1)], sfx=[["ac_ticking", 0, .8]])

# 4 his turn ------------------------------------------------------------------------------------------------------------------
t = "But when it was my turn…"
rows = [[s * 4.3, y, -s * 48] for y in (-5, -9.5, -14, -18.5) for s in (1, -1)] + [[s * 8.0, y, -s * 45] for y in (-8, -13, -18) for s in (1, -1)]
beat(t, HALL, {"hero": [0, -1, 0]}, [fly(0, [0, 1.2, 13, 1.6, 0, -1, 5.4, 56], [2.8, .5, 19.5, 2.0, 0, 7.6, 5.0, 50], on="hero")], gap=.65, lead=.55, spots=rows, life=[0, 14], seed=9,
     do=[do("hero", "walk", 0, to=[0, 9.5], stop=False), face("hero", "blank"), do("hero", "look", "w2", turn=-18)], props=lamps(), sfx=[["ac_boom", 0, .45]])
t = "something happened that had never happened before."
beat(t, HALL, {"hero": [3.2, -4.4, 62], "principal": [7.5, -2.9, 5]}, [fly(0, [0, -5.5, 11, 5.6, 3.6, -6, 5.6, 60], [1.3, -3.6, 12.0, 5.2, 3.8, -6, 5.5, 58], on=["principal", "hero"]), fly(W(t, "never", -.1), [W(t, "never", -.1), 2.6, 4.0, 4.7, 3.1, -4.4, 4.6, 44], [W(t, "before", .5), 2.8, 2.8, 4.7, 3.1, -4.4, 4.62, 36], on="hero")],
     spots=CROWD, life=[0, 10], seed=3, do=[face("hero", "worried"), face("principal", "sus"), do("principal", "look", .1, turn=30), pose("principal", {"rarm.raise": 58, "rarm.swing": 30}, .7), do("hero", "turn", W(t, "never", -.2), yaw=8), do("hero", "look", W(t, "happened", 0, 2), turn=16)],
     props=machine() + lamps())

# 5 two powers ----------------------------------------------------------------------------------------------------------------
t = "The machine showed two powers."
beat(t, HALL, {"hero": [2.35, -4.6, 90], "principal": [6.6, -4.4, 50]}, [fly(0, [0, -7.4, 4.6, 3.8, 1.8, -6.2, 5.4, 58], [2.2, -4.6, 7.6, 4.4, 1.6, -7, 6.2, 58], on="hero")], spots=CROWD, life=[0, 10], seed=3,
     do=[pose("hero", TOUCH, 0, "worried", pre=True), face("hero", "shock", W(t, "two")), face("principal", "sus"), face("principal", "shock", W(t, "two", .1))],
     props=machine(cores=[("pm_core_blue", None, W(t, "two")), ("pm_core_two", W(t, "two"), None)], spin=1.8) + lamps(),
     texts=[dict(text="1", pos=[0, -7.4, 11.4], size=2.4, color="#7cc4ff", panel="#0b1030", emit=2.5, hide=W(t, "two")), dict(text="2", pos=[0, -7.4, 11.4], size=2.4, color="#ff8a5c", panel="#0b1030", emit=2.5, show=W(t, "two"))],
     fx=[fx("aura", "blue", "hero.r", 0, size=.9), fx("aura", "red", "hero.l", W(t, "two"), size=.9), dict(mode="burst", els=["blue", "red"], on=[0, -6.6, 6], size=5, at=W(t, "two"), sfx="metal_heavy")], sfx=[["ac_machine", 0, .4]])

# 6-7 it goes crazy -----------------------------------------------------------------------------------------------------------
t = "But then… it started going crazy."
BL = [0, .5, .62, .85, .95, 1.2, 1.28, 1.5, 1.7, 1.85, 1.95, 2.2, 2.32]
beat(t, HALL, {"hero": [3.5, -3.2, 50]}, [fly(0, [0, -5.0, 8.6, 2.8, 2.5, -8, 6.8, 62], [W(t, "started"), -3.8, 7.8, 3.0, 2.6, -8, 6.8, 61], on="hero", shake=.05), fly(W(t, "started"), [W(t, "started"), 5, 15, 3.0, 0, -10, 20, 66], [W(t, "crazy", .7), 2, 12, 3.4, 0, -10, 18, 62], shake=.09)],
     spots=CROWD, life=[0, 10], seed=3, do=[face("hero", "terror"), pose("hero", {"rarm.swing": 70, "larm.swing": 70, "rarm.raise": 26, "larm.raise": 26}, .1), do("hero", "backwards", .2, dist=1.6, dur=1.6)],
     props=machine("pm_core_crazy", spin=5) + lamps(blink=BL), lightshow=[dict(kind="flicker", at=.4)],
     fx=[fx("pillar", "blue", [2.6, -8.4, 6], .3, h=12, size=.8), fx("pillar", "red", [-2.6, -8.4, 6], .3, h=12, size=.8), fx("aura", "blue", [5, -8, 9.3], 0, size=1.2), fx("aura", "red", [-5, -8, 9.3], 0, size=1.2),
         dict(mode="burst", els=["blue", "red"], on=[0, -6.6, 6], size=7, at=W(t, "crazy"))], sfx=[["ac_machine", 0, .9], ["ac_energy", W(t, "started"), .5]])
BL2 = [0, .2, .3, .55, .7, .9, 1.05, 1.3, 1.4]
beat("", HALL, {"tess": [2.2, 3.5, 0], "ben": [-2.4, 3.2, 10], "zoe": [0, 1.4, 0], "principal": [6.2, -3.0, -10]}, [fly(0, [0, .6, 13.6, 4.3, 0, 2, 5.0, 54], [.9, -.2, 12.6, 4.3, 0, 2, 5.0, 52], on=["tess", "ben", "zoe"], shake=.05), fly(.78, [.78, 7.0, 5.6, 4.9, 6.2, -3, 5.1, 46], [1.7, 6.8, 3.9, 4.8, 6.2, -3, 4.9, 38], on="principal", shake=.03)],
     dur=1.65, after=.42, spots=CROWD, life=[0, 10], seed=3, do=[face("tess", "terror"), face("ben", "shock"), face("zoe", "worried"), do("tess", "look", .1, turn=40, nod=-14), do("ben", "look", .05, turn=-42, nod=-10), do("zoe", "look", .15, turn=30, nod=-20), pose("tess", {"rarm.swing": 70, "larm.swing": 60}, .3), face("principal", "terror"), pose("principal", GRAB, .85)],
     props=machine("pm_core_crazy", spin=5) + lamps(blink=BL2), lightshow=[dict(kind="flicker", at=0)], sfx=[["ac_boom", .78, .7]])

# 8 the secret ----------------------------------------------------------------------------------------------------------------
t = "Apparently, the academy had been hiding a secret"
beat(t, LIB, {"principal": [-4.2, -19.0, -14]}, [fly(0, [0, 4, 9, 11, -.6, -20, 8.6, 62], [1.5, 2.6, 0, 7, -1.4, -22, 6.8, 58], on="principal"), fly(W(t, "hiding", -.1), [W(t, "hiding", -.1), 3.2, -2.5, 3.2, -2.0, -26, 5.6, 60], [W(t, "secret", .5), 2.0, -4.0, 3.6, -2.0, -26, 5.0, 59], on="principal")], gap=2.35, lead=.2, not_shown={"hiding": "the sliding bookcase is the hiding place"},
     do=[pose("principal", {"larm.raise": 84, "larm.swing": 24}, .1, "sus"), do("principal", "turn", W(t, "secret", -.3), yaw=-60), do("principal", "look", W(t, "secret"), turn=20)],
     props=[dict(prop="secret_shelf", name="secret", pos=[0, -24.2, 0], path=[[0, 0, -24.2, 0], [W(t, "the", .05), 0, -24.2, 0], [W(t, "academy", .2), 0, -26.3, 0], [W(t, "secret", .1), 9.3, -26.3, 0]])], sfx=[["ac_stone_door", W(t, "the"), 1.0]])
t = "for over 100 years…"
beat(t, LAB, {"principal": [-4.6, -13, 34], "hero": [4.4, -11, -30]}, [fly(0, [0, 9, 25, 17, 0, -30, 9, 66], [1.4, 4, 16, 10, 0, -32, 9, 62], [2.6, 0, 8, 6.4, 0, -34, 9, 60], on=["hero", "principal"])],
     do=[face("principal", "sus"), face("hero", "shock"), do("hero", "look", .2, turn=30, nod=-14), do("principal", "look", .4, turn=-24)], sfx=[["ac_boom", 0, .8]])
# 9 nobody survived ------------------------------------------------------------------------------------------------------------
t = "and nobody with two powers had ever survived"
ys = (-24.0, -16.0, -8.0, 0.0, 8.0)
off = {8.0: "w2", 0.0: W(t, "two"), -8.0: W(t, "had"), -16.0: W(t, "survived"), -24.0: None}
beat(t, LAB, {"hero": [6, -30, 40]}, [fly(0, [0, 8, 7.5, 6.6, 24, 3, 7.4, 60], [1.5, 8.2, -5, 6.8, 24, -9, 7.4, 60], [2.5, 7.5, -11, 6.0, 22, -19.5, 6.6, 60])], gap=1.0, lead=.08,
     do=[face("hero", "terror"), do("hero", "look", .8, turn=-20)], props=[dict(prop="portrait_eyes", name="powers", pos=[22.02, y, 8.3], yaw=90, **({"hide": off[y]} if off[y] else {})) for y in ys],
     sfx=[["ui_glitch", o, .6] for o in off.values() if o])
t = "the final test."
beat(t, LAB, {"hero": [2.8, -20, 28], "principal": [-2.5, -16.4, -12]}, [fly(0, [0, .8, -1.0, 2.2, 0, -30, 9.4, 66], [1.9, .3, -4.6, 2.6, 0, -30, 9.0, 66], on=["hero", "principal"])],
     do=[face("hero", "terror"), pose("hero", GRAB, W(t, "final")), face("principal", "sus"), pose("principal", {"larm.raise": 60, "larm.swing": -20}, .1)], fx=[fx("aura", "blue", [2.2, -33.8, 12], W(t, "final"), size=1.4), fx("aura", "red", [-2.2, -33.8, 7], W(t, "final"), size=1.4)], sfx=[["ac_boom", W(t, "final"), 1.0]])

# 10 the second power ----------------------------------------------------------------------------------------------------------
t = "But when I finally discovered what my second power was…"
beat(t, HALL, {"hero": [0, 0, 0]}, [fly(0, [0, 9, 9, 2.0, 0, 0, 5.4, 56], [1.5, 2.5, 12.5, 2.2, 0, 0, 5.8, 56], [1.8, 1.4, 12.8, 2.3, 0, 0, 5.9, 56], on="hero"), fly(W(t, "second", -.12), [W(t, "second", -.12), -5, 13, 3, 0, -1, 7.4, 60], [W(t, "was"), -1, 15.5, 4, 0, -1, 8.2, 62], [W(t, "was", 1.6), 1.5, 21, 7, 0, -2, 9, 64], on="hero")], gap=.75, lead=.3,
     spots=CROWD + [[-9, 3, 100], [9, 3, -100]], life=[0, 12], seed=3, wear=[dict(who="hero", kind="eyes2", show=W(t, "finally"))],
     do=[face("hero", "worried"), pose("hero", {"rarm.swing": 44, "larm.swing": 44, "rarm.raise": 22, "larm.raise": 22, "head.nod": 10}, .05), face("hero", "furious", W(t, "second")), pose("hero", WIDE, W(t, "second")), do("hero", "fly", W(t, "second"), h=2.6, dur=1.2)],
     fx=[fx("aura", "blue", "hero.l", W(t, "finally"), size=1.3), fx("aura", "red", "hero.r", W(t, "second"), size=1.3), fx("pillar", "blue", [4.6, -2.5, 0], W(t, "finally"), h=16, size=1.4), fx("pillar", "red", [-4.6, -2.5, 0], W(t, "second"), h=16, size=1.4),
         dict(mode="ring", els=["blue", "red", "blue", "red"], on=[0, 0, 3.4], radius=4.4, size=.7, at=W(t, "second")), dict(mode="burst", els=["blue", "red"], on=[0, 0, 5], size=8, at=W(t, "was", .1), dur=1.5)],
     props=lamps(), lightshow=[dict(kind="flicker", at=W(t, "second"), depth=.5)], sfx=[["ac_energy", 0, .9], ["ac_boom", W(t, "was", .1), 1.0]])

# 11 everybody out -------------------------------------------------------------------------------------------------------------
t = "the principal ordered everyone to leave the building."
AL = [dict(kind="alarm", at=0, pos=[[-16, 4, 14], [16, 4, 14], [0, -20, 18], [0, 16, 12]], energy=3600)]
run = {"zoe": [3.4, -9, 0], "ben": [-3.0, -12, 0], "tess": [6.4, -15, 0], "theo": [-6.6, -7, 0], "nora": [0.4, -17, 0], "kai": [-9.4, -14, 0], "mia": [11.2, -6, 0]}
beat(t, HALL, {"principal": [0, 0, 0], **run}, [fly(0, [0, -2.2, 8.6, 3.2, 0, 0, 5.4, 52], [1.25, -1.0, 7.4, 3.6, 0, 0, 5.3, 48], on="principal", shake=.03), fly(W(t, "everyone", -.1), [W(t, "everyone", -.1), 2, 24, 3.0, 0, -8, 8, 62], [W(t, "building", .7), 0, 30, 4.4, 0, 0, 8, 62], shake=.05)],
     gap=1.25, look="academy_alarm", lightshow=AL, props=lamps(False), life=[0, 0],
     do=[face("principal", "furious"), pose("principal", {"rarm.swing": 150, "rarm.raise": 14, "larm.raise": 20}, .15, "furious"), pose("principal", {"rarm.swing": 88, "rarm.raise": 4}, .55), do("principal", "hide", W(t, "everyone", -.1))] +
        [x for i, (k, (x0, y0, _)) in enumerate(run.items()) for x in (do(k, "run", W(t, "ordered", .06 * i), to=[x0 * 1.25, y0 + 48], stop=False), face(k, ("terror", "shock", "scream")[i % 3]))],
     sfx=[["ac_alarm", 0, .75]])

# 12 the one ---------------------------------------------------------------------------------------------------------------------
t = "He's the one we've been waiting for."
beat(t, HALL, {"principal": [2.4, 8.5, 0], "hero": [-3.6, -7, -8]}, [fly(0, [0, -2.6, 22, 4.9, 1.1, 2, 5.4, 55], [.95, -2.0, 21, 5.0, 1.1, 2, 5.4, 54], on=["principal", "hero"]), fly(.95, [.95, 1.4, 15.6, 4.6, 2.3, 8.5, 4.9, 40], [2.9, 2.1, 13.6, 4.6, 2.35, 8.5, 4.75, 33], on="principal")],
     gap=1.0, lead=.85, look="academy_empty", lightshow=[dict(AL[0], rate=.8, energy=2400)], props=lamps(False), wear=[dict(who="hero", kind="eyes2")],
     do=[face("principal", "neutral"), do("principal", "look", 0, turn=-24), face("hero", "blank"), pose("hero", WIDE, 0, pre=True), do("principal", "look", .8, turn=0), face("principal", "evil", "w2")],
     fx=[fx("aura", "blue", "hero.l", 0, size=1.5), fx("aura", "red", "hero.r", 0, size=1.5), dict(mode="ring", els=["blue", "red"], on=[-3.6, -7, 2.4], radius=3.4, size=.6, at=0)], sfx=[["ac_alarm", 0, .22]])

# 13 cut to black -----------------------------------------------------------------------------------------------------------------
beat("", "key_void", {}, [fly(0, [0, 0, 16, 5.4, 0, 0, 5.4, 50], [2.2, 0, 13.8, 5.4, 0, 0, 5.4, 50])], dur=2.2, after=.28, look="black",
     props=[dict(prop="portrait_eyes", name="eyes", pos=[0, 0, 7.6], scale=1.9, show=.35)], texts=[dict(text="PART 2?", pos=[0, 0, 4.4], size=1.75, color="#ffd24a", emit=1.6, show=.35)], sfx=[["ac_boom", .35, 1.0]])

for i, fs in {2: ("happy", "neutral"), 3: ("happy", "neutral"), 6: ("neutral", "sus"), 7: ("neutral", "sus"), 8: ("shock", "worried"), 9: ("terror", "shock"), 10: ("terror", "shock", "worried"), 15: ("shock", "worried")}.items():
    beats[i]["life_faces"] = list(fs)
for i in (1, 5, 7, 14, 15, 16, 17):          # the usual caption height lands on a face here
    beats[i]["caption"] = "low"
plan = dict(cast={k: "ac_" + k for k in "zoe jax mia remy ben theo tess lily milo kai nora dex hero principal rosa".split()}, extras=KIDS, vo_gaps=gaps, vo_tail=2.75, beats=beats)
json.dump(plan, open(CLIP, "w", encoding="utf8"), indent=1, ensure_ascii=False)
print(len(beats), "beats, gaps", gaps)
