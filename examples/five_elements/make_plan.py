"""Writes bounce/clips/five_elements/plan.json ("In This Town, Everyone Has an Element").
Run: python examples/five_elements/make_plan.py        Element powers: bounce/render/elements.py ("fx", "wear").
Sets: element_village (the Stone is a prop at STONE), stone_cavern (Goro's secret cave), element_cell. +x = screen left."""
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "five_elements", "plan.json")
STONE = [0, -12, 0.1]
ROOTPOS = [0, -16.5, 9.4]
FIVE = ["fire", "water", "wind", "earth", "lightning"]
COL = dict(red="stone_red", crack="stone_cracked", two="stone_two", green="stone_green", blue="stone", broken="stone_broken")
V, CAVE, CELL = "element_village", "stone_cavern", "element_cell"
beats = []


def W(text, word, off=0, n=1):
    ws = [re.sub(r"[^a-z0-9'-]", "", w.lower()) for w in text.split()]
    k = [i for i, w in enumerate(ws) if w == word]
    return "w%d%s" % (k[n - 1], ("%+g" % off) if off else "")


def beat(text, set, place, shots, **kw):
    if any("stone heart" in str(x["on"]) for x in shots):
        kw["frames"] = kw.get("frames", []) + [HEART]
    kw.setdefault("life", [0, 0])
    beats.append(dict(text=text, set=set, place=place, shots=shots, **kw))


def shot(at, on, size="medium", height="chest", az=0, **kw):
    kw.setdefault("world_az", True)
    return dict(at=at, on=on, size=size, height=height, az=az, **kw)


def stone(kind="blue", show=None, hide=None):
    d = dict(prop=COL[kind], name="stone", pos=STONE)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def root(crack=True, **kw):
    return dict(prop="stone_root_cracked" if crack else "stone_root", name="stone", pos=ROOTPOS, **kw)


def do(who, verb, at=0, **kw):
    return dict(who=who, do=verb, at=at, **kw)


def pose(who, p, at=0, face=None):
    d = dict(who=who, do="pose", pose=p, at=at, keep=True)
    if face:
        d["face"] = face
    return d


def face(who, f, at=0):
    return dict(who=who, do="face", face=f, at=at)


def aura(el, on, at=0, until=None, size=1.2, **kw):
    d = dict(mode="aura", el=el, on=on, at=at, size=size, **kw)
    if until is not None:
        d["until"] = until
    return d


def stream(el, a, b, at=0, until=None, size=1.0, **kw):
    d = {"mode": "stream", "el": el, "from": a, "to": b, "at": at, "size": size, **kw}
    if until is not None:
        d["until"] = until
    return d


def orb(el, path, size=.8, **kw):
    return dict(mode="orb", el=el, path=path, size=size, **kw)


def masks(*g):
    return [dict(who=x, kind="mask") for x in g]


TOUCH = {"larm.swing": 96, "larm.raise": 14, "head.nod": -6, "head.turn": 14}
HEART = dict(name="stone heart", pos=[0, -8.9, 2.4], size=[3.4, 1, 5.6])          # frames the glowing middle of the Stone
FWD = {"rarm.swing": 90}
BOTH = {"rarm.swing": 92, "larm.swing": 92}
UP = {"rarm.swing": 168, "larm.swing": 168, "rarm.raise": 22, "larm.raise": 22, "head.nod": -10}
WIDE = {"rarm.raise": 82, "larm.raise": 82}
PALM = {"rarm.swing": 62, "head.nod": 18, "rarm.twist": 12}
BEHIND = {"rarm.swing": -42, "rarm.raise": 16, "head.turn": -28}
REST = {"rarm.swing": 0, "larm.swing": 0, "rarm.raise": 0, "larm.raise": 0, "head.nod": 0, "torso.pitch": 0}
OLD = {"torso.pitch": 26, "head.nod": 2, "rarm.swing": 34, "larm.swing": 18}

# 0 HOOK ---------------------------------------------------------------- baker, garden, wind kid
t = "In this town, everyone has an element."
beat(t, V, {"baker": [17.6, -5.6, -12], "nora": [-15.6, -4.6, 25], "jax": [9.5, 3.2, 90]},
     [shot(0, ["baker", "prop:oven"], "medium", "chest", 12, amount=.45),
      shot(W(t, "town", -.02), ["nora", "prop:flowers"], "medium", "chest", -15, amount=.3),
      shot(W(t, "has", -.1), "jax", "medium", "chest", 48, follow=True)],
     frames=[dict(name="oven", pos=[21.6, -7.6, 1.6], size=[2.6, .6, 3.0]), dict(name="flowers", pos=[-19.4, -5, .4], size=[3.4, 3, 1.8])],
     do=[pose("baker", {"rarm.raise": 80, "rarm.swing": 12, "head.turn": -40}, 0, "grin"),
         pose("nora", {"larm.raise": 76, "larm.swing": 10, "head.turn": 38, "head.nod": 8}, 0, "happy"),
         do("jax", "fly", 0, h=2.6, dur=.3), do("jax", "run", 0, to=[-12, 7.0], stop=False), pose("jax", {"rarm.raise": 70, "larm.raise": 70}, .05, "joy")],
     fx=[stream("fire", "baker.r", [22, -8.8, 2.7], 0, W(t, "town"), 1.0, hot=True), aura("fire", [22, -9.2, 2.0], .15, W(t, "town"), 1.9),
         stream("water", "nora.l", [-21, -5, 1.3], 0, W(t, "has"), .8, arc=1.0, hot=True),
         dict(mode="pillar", el="wind", on="jax.feet", off=[0, 0, -2.2], h=3.4, size=1.6, at=0)], life=[0, 2], seed=5)

# 1 five kids, five elements
t = "Fire, water, wind, earth or lightning."
ws = [W(t, "fire"), W(t, "water"), W(t, "wind"), W(t, "earth"), W(t, "lightning")]
kids = ["remy2", "nora", "jax", "theo", "mia"]
kids = ["ben", "nora", "jax", "theo", "mia"]
beat(t, V, {k: [6.4 - 3.2 * i, 0.4 * abs(i - 2), 0] for i, k in enumerate(kids)},
     [shot(0, kids[:3], "medium", "chest", 8, amount=.3), shot(W(t, "earth", -.08), kids[3:], "medium", "ground", -12, amount=.3)],
     do=[x for k, w in zip(kids, ws) for x in (pose(k, FWD, w + "-0.12", "joy"),)] ,
     fx=[aura(e, k + ".r", w + "-0.08", size=1.45) for e, k, w in zip(FIVE, kids, ws)], props=[stone()], life=[0, 2], seed=5)

# 2 Renzo hides a sparking hand
t = "But you're only allowed one."
beat(t, V, {"renzo": [2.0, 2.0, -8], "guard1": [-7.6, -3.4, 20]},
     [shot(0, "renzo", "medium", "chest", -68, amount=.4)], wear=masks("guard1"), props=[stone()],
     do=[face("renzo", "worried"), pose("renzo", BEHIND, .02), do("guard1", "walk", 0, to=[-2.6, -4.6], stop=False), face("renzo", "terror", W(t, "one"))],
     fx=[aura("lightning", "renzo.r", 0, size=.95)])

# 3 the Stone test
t = "When you turn ten, you touch the Stone, and it shows your element."
line = {"holly": [6.4, -5.8, 60], "ben": [9.2, -5.0, 60], "jax": [12.0, -4.2, 60]}
beat(t, V, {"mia": [2.2, -7.2, 80], **line},
     [shot(0, ["mia", "holly", "prop:stone heart"], "medium", "chest", 34, amount=.3),
      shot(W(t, "touch", -.1), "mia", "medium", "chest", 78, amount=.3),
      shot(W(t, "and", -.02), ["mia", "prop:stone heart"], "medium", "ground", 48, amount=.25)],
     do=[do("mia", "hop", .1), do("mia", "turn", W(t, "ten"), yaw=106), pose("mia", TOUCH, W(t, "touch", -.1), "happy"),
         face("mia", "joy", W(t, "shows")), do("holly", "hop", W(t, "shows")), do("ben", "alive", 0)],
     props=[stone("blue", hide=W(t, "shows")), stone("green", show=W(t, "shows"))],
     fx=[aura("earth", "mia.l", W(t, "shows"), size=1.5), dict(mode="burst", els=["earth"], on=[0, -9, 5.7], size=5, at=W(t, "shows"), sfx="sparkle")], life=[2, 2])

# 4 two elements = cursed
t = "If it shows two, Mayor Goro says you're cursed."
beat(t, V, {"boy": [2.2, -7.2, 106], "mayor": [9.5, 1.0, 0], "holly": [8.0, -5.4, 50]},
     [shot(0, ["boy", "prop:stone heart"], "medium", "ground", 48, amount=.3), shot(W(t, "mayor", -.08), "mayor", "close", "chest", -8, amount=.3),
      shot(W(t, "you're", -.05), "boy", "medium", "chest", 34, amount=.3, punch=W(t, "cursed"))],
     do=[pose("boy", TOUCH, 0, "happy"), face("boy", "shock", W(t, "two")), do("boy", "turn", W(t, "mayor", .1), yaw=40),
         pose("boy", {"rarm.raise": 62, "larm.raise": 62, "head.nod": 4}, W(t, "mayor", .15), "terror"),
         pose("mayor", {"larm.raise": 80, "larm.swing": 20}, W(t, "mayor", .05), "evil"), do("holly", "shock", W(t, "two", .1)), face("mayor", "evil")],
     props=[stone("blue", hide=W(t, "shows")), stone("two", show=W(t, "shows"))],
     fx=[aura("fire", "boy.r", W(t, "two", -.1), size=1.1), aura("water", "boy.l", W(t, "two", -.1), size=1.1),
         dict(mode="burst", els=["fire", "water"], on=[0, -9, 5.7], size=5, at=W(t, "shows"), sfx="sparkle")])

# 5 guards take him
t = "His guards take you away."
beat(t, V, {"boy": [0, -3.0, 0], "guard1": [2.9, -2.6, 0], "guard2": [-2.9, -2.6, 0], "holly": [6.6, -6.4, 0], "ben": [-6.6, -6.4, 0]},
     [shot(0, ["guard1", "boy", "guard2"], "medium", "chest", 14, follow=True, amount=.1), shot(W(t, "away", -.25), "boy", "close", "chest", -16, follow=True)],
     do=[x for g, x0 in (("guard1", 2.9), ("guard2", -2.9), ("boy", 0)) for x in (do(g, "walk", 0, to=[x0, 9], stop=False),)] +
        [face("boy", "cry"), pose("boy", {"rarm.raise": 55, "larm.raise": 55, "head.nod": -8}, .05), pose("guard1", {"larm.raise": 40, "larm.swing": 12}, .05), pose("guard2", {"rarm.raise": 40, "rarm.swing": 12}, .05),
         face("holly", "shock"), face("ben", "sad")],
     wear=masks("guard1", "guard2"), props=[stone("two")], contacts=[["guard1", "boy", 0, "end"], ["guard2", "boy", 0, "end"]])

# 6 the cell slams
t = "And you're never seen again."
beat(t, CELL, {"boy": [0, 0.4, 0]}, [shot(0, "boy", "medium", "chest", 14, amount=.35)],
     do=[face("boy", "cry"), pose("boy", {"rarm.swing": 78, "larm.swing": 78}, W(t, "seen")), do("boy", "walk", .1, to=[0, 1.7])],
     props=[dict(prop="cell_bars", name="bars", pos=[9.5, 4, 0], path=[[0, 9.5, 4, 0], [W(t, "never"), 0, 4, 0]])], sfx=[["metal_heavy", W(t, "never"), .45]])

# 7 Kai is taken
t = "The day before my turn, they took my best friend, Kai."
beat(t, V, {"renzo": [2.3, 0, -12], "kai": [-2.3, 0, 12], "guard1": [-4.4, -7.5, -40], "guard2": [-9.8, -1.4, -60]},
     [shot(0, ["renzo", "kai"], "medium", "chest", 0, amount=.3), shot(W(t, "they", -.05), ["kai", "guard1", "guard2"], "medium", "chest", 14, amount=.2),
      shot(W(t, "best", -.1), "renzo", "close", "chest", 22, amount=.35)],
     do=[face("renzo", "happy"), face("kai", "happy"), pose("kai", FWD, .15), face("renzo", "joy", W(t, "before")),
         do("guard1", "walk", .1, to=[-.0, -2.7]), do("guard2", "walk", .1, to=[-5.4, -.9]), face("kai", "shock", W(t, "turn")),
         do("guard1", "turn", W(t, "they", -.1), yaw=0), do("guard2", "turn", W(t, "they", -.1), yaw=-10), do("kai", "shock", W(t, "they")),
         do("kai", "backwards", W(t, "took"), dist=5, dur=1.3), do("guard1", "backwards", W(t, "took"), dist=4, dur=1.3), do("guard2", "backwards", W(t, "took"), dist=5, dur=1.3),
         pose("renzo", {"rarm.swing": 88, "larm.swing": 70}, W(t, "best"), "teary"), do("renzo", "turn", W(t, "took"), yaw=18), face("renzo", "sad", W(t, "kai"))],
     fx=[aura("fire", "kai.r", .25, W(t, "took"), .9)], wear=masks("guard1", "guard2"), props=[stone()], life=[1, 1],
     contacts=[["guard1", "kai", 0, "end"], ["guard2", "kai", 0, "end"]])

# 8-9 Renzo's turn: fire, then the crack
R = {"renzo": [2.2, -7.2, 106]}
t = "I got fire."
beat(t, V, R, [shot(0, ["renzo", "prop:stone heart"], "medium", "chest", 46, amount=.35)], do=[pose("renzo", TOUCH, 0, "happy"), face("renzo", "joy", W(t, "fire"))],
     props=[stone("blue", hide=W(t, "got")), stone("red", show=W(t, "got"))], fx=[aura("fire", "renzo.l", W(t, "got"), size=1.4)])
t = "But when I touched it, the Stone cracked."
beat(t, V, {**R, "mayor": [-7.4, -4.0, 20]}, [shot(0, "renzo", "medium", "chest", 42, amount=.4), shot(W(t, "the", -.05), "prop:stone", "medium", "ground", 14, kick=W(t, "cracked"), amount=.2)],
     do=[pose("renzo", TOUCH, 0, "worried"), face("renzo", "shock", W(t, "cracked")), face("mayor", "furious")],
     props=[stone("red", hide=W(t, "cracked")), stone("crack", show=W(t, "cracked"))],
     fx=[aura("fire", "renzo.l", 0, W(t, "cracked"), 1.2), dict(mode="burst", els=FIVE, on=[0, -8.8, 6.2], size=5, at=W(t, "cracked"))], sfx=[["metal_heavy", W(t, "cracked"), .45]])

# 10-11 the secret
t = "That night, lightning came out of my hand."
beat(t, V, {"renzo": [-10.5, -3.0, 10]}, [shot(0, "renzo", "medium", "chest", -18, amount=.3), shot(W(t, "out", -.1), "renzo", "close", "chest", -14, amount=.3)], look="night",
     do=[pose("renzo", PALM, 0, "neutral"), face("renzo", "shock", W(t, "lightning")), pose("renzo", {"rarm.swing": 74, "rarm.raise": 26, "head.nod": 10}, W(t, "came"), "shock"), face("renzo", "terror", W(t, "hand"))],
     fx=[aura("lightning", "renzo.r", W(t, "lightning", -.05), size=.85)])
t = "I never told anyone."
beat(t, V, {"renzo": [-10.0, -2.2, 25], "suki": [-14.2, -1.0, -45]}, [shot(0, ["renzo", "suki"], "medium", "chest", -14, amount=.35)], look="night",
     do=[pose("renzo", BEHIND, 0, "worried"), face("suki", "happy"), do("suki", "wave", .1), face("renzo", "grin", W(t, "told"))], fx=[aura("lightning", "renzo.r", 0, W(t, "told", .1), .7)])

# 12-15 the tower
TW = [10.5, -13.5, 0.05]


def tower(keys, **kw):
    return dict(prop="watch_tower", name="tower", pos=TW, path=[[k, TW[0], TW[1], 0, TW[2], a] for k, a in keys], **kw)


t = "Then a tower fell on my sister, Suki."
beat(t, V, {"suki": [10.5, 1.2, 0], "renzo": [0.5, 2.0, -60]},
     [shot(0, ["suki", "prop:falling"], "medium", "ground", 16, amount=.2), shot(W(t, "sister", -.08), ["suki", "prop:overhead"], "medium", "ground", -22, amount=.35)], look="dusk", frames=[dict(name="falling", pos=[10.5, -8, 2], size=[4, 4, 9.5]), dict(name="overhead", pos=[10.5, 0, 1], size=[4, 3, 8.5])],
     do=[face("suki", "happy"), do("suki", "walk", 0, to=[10.5, 2.4]), do("suki", "turn", W(t, "fell"), yaw=25), pose("suki", UP, W(t, "sister"), "scream"), face("renzo", "shock", W(t, "fell"))],
     props=[tower([(0, 0), (W(t, "tower"), -3), (W(t, "fell", .15), -14), (W(t, "sister"), -24), (W(t, "suki", .2), -38)]), stone("crack")], sfx=[["metal_heavy", W(t, "fell"), .4]])
t = "Fire couldn't stop it."
beat(t, V, {"suki": [10.5, 2.4, 30], "renzo": [3.6, 1.4, -48]}, [shot(0, ["renzo", "suki"], "medium", "chest", -14, amount=.3)], look="dusk",
     do=[pose("renzo", {"rarm.swing": 128, "larm.swing": 128}, 0, "scream"), pose("suki", UP, 0, "scream")],
     props=[tower([(0, -38), (1.0, -47)]), stone("crack")], fx=[stream("fire", "renzo.r", [10.0, -5.0, 11], 0, size=1.3)])
t = "I saved her with lightning."
beat(t, V, {"suki": [10.5, 2.4, 30], "renzo": [3.6, 1.4, -48]},
     [shot(0, "renzo", "close", "ground", -24, amount=.3), shot(W(t, "with", -.05), ["renzo", "suki", "prop:blast"], "medium", "chest", -10, kick=W(t, "lightning"), amount=.15)], look="dusk",
     frames=[dict(name="blast", pos=[9.0, -4, 6], size=[4, 4, 7])],
     do=[pose("renzo", {"rarm.swing": 128, "larm.swing": 128}, 0, "furious"), pose("suki", UP, 0, "scream"), face("suki", "shock", W(t, "lightning"))],
     props=[tower([(0, -47), (.7, -52)], hide=W(t, "lightning", .1)), stone("crack")],
     fx=[aura("lightning", "renzo.r", 0, W(t, "with"), 1.4), stream("lightning", "renzo.r", [10.0, -4.0, 10], W(t, "with"), size=1.5),
         dict(mode="debris", on=[10.5, -5.5, 9.5], size=6, color="#9a95a6", at=W(t, "lightning", .1)), dict(mode="burst", els=["lightning"], on=[10.5, -4.5, 10], size=8, at=W(t, "lightning", .1))])
t = "And the whole town saw."
crowd = {"baker": [7.6, -4.4, 0], "nora": [3.8, -5.4, 0], "mia": [0, -4.6, 0], "ben": [-3.8, -5.4, 0], "theo": [-8.6, -4.4, 0]}
beat(t, V, {**crowd, "renzo": [12.5, 2.4, 150]}, [shot(0, "renzo", "close", "chest", 170, amount=.3), shot(W(t, "whole", -.05), ["nora", "mia", "ben"], "medium", "chest", -10, move="pull", amount=.3)], look="dusk",
     do=[face("renzo", "terror"), pose("renzo", PALM, 0)] + [do(k, "shock", "w%d%+g" % (2, .06 * i)) for i, k in enumerate(crowd) if k not in ("mia", "ben")] + [pose("mia", FWD, W(t, "saw"), "shock"), pose("ben", FWD, W(t, "saw", .05), "shock")],
     fx=[aura("lightning", "renzo.r", 0, size=1.0)], props=[stone("crack")], life=[0, 0])

# 16-19 surrounded, all five
G4 = {"guard1": [4.4, -5.4, 0], "guard2": [-4.4, -5.4, 0], "guard3": [7.8, .8, 30], "guard4": [-7.8, .8, -30]}
G4["guard1"][2], G4["guard2"][2] = 15, -15
t = "The guards surrounded me."
beat(t, V, {"renzo": [0, 0, 0], **{g: [p[0] * 1.6, p[1] * 1.6 - (3.0 if p[1] < -2 else -1), p[2]] for g, p in G4.items()}}, [shot(0, ["renzo", "guard1", "guard2", "prop:ringed"], "medium", "high", 6, amount=.35)], look="dusk",
     do=[do(g, "run", 0, to=[p[0] * .85, p[1] * .85]) for g, p in G4.items()] + [do(g, "turn", .55, yaw=p[2] * .7) for g, p in G4.items()] + [pose("renzo", {"rarm.raise": 40, "larm.raise": 40}, .1, "terror"), do("renzo", "look", W(t, "surrounded"), turn=40)],
     wear=masks(*G4), frames=[dict(name="ringed", pos=[0, 0, 0], size=[10, 1, 5])], props=[stone("crack")])
G5 = {g: [p[0] * .85, p[1] * .85, p[2]] for g, p in G4.items()}
t = "Then water, wind and earth burst out too."
beat(t, V, {"renzo": [0, 0, 0], **G5}, [shot(0, "renzo", "medium", "ground", -14, amount=.3), shot(W(t, "wind", -.1), ["renzo", "prop:powers"], "medium", "chest", 6, amount=.2), shot(W(t, "burst", -.05), ["guard3", "guard4", "renzo", "prop:powers"], "medium", "high", 0, kick=W(t, "burst"), amount=.2)], look="dusk",
     frames=[dict(name="powers", pos=[0, -2, 0], size=[8, 1, 9])],
     do=[face("renzo", "terror"), pose("renzo", WIDE, W(t, "water", -.1), "shock"), face("renzo", "scream", W(t, "burst"))] + [do(g, "backwards", W(t, "burst"), dist=3.5, dur=.6) for g in G5],
     fx=[dict(mode="pillar", el="water", on=[3.6, -2.0, 0], h=9, size=1.5, at=W(t, "water", -.05)), dict(mode="pillar", el="wind", on=[-3.6, -2.0, 0], h=9, size=1.7, at=W(t, "wind", -.05)),
         dict(mode="pillar", el="earth", on=[0, -4.6, 0], h=15, size=2.4, at=W(t, "earth", -.05))], wear=masks(*G4), props=[stone("crack")])
t = "They thought I had two elements."
beat(t, V, {"renzo": [0, 0, 0], "guard1": [3.7, -3.0, 0], "guard2": [-3.7, -3.0, 0]}, [shot(0, ["renzo", "guard1", "guard2"], "medium", "chest", 0, amount=.4)], look="dusk",
     do=[pose("renzo", {"rarm.raise": 62, "larm.raise": 62}, 0, "worried"), do("guard1", "look", .1, turn=-35), do("guard2", "look", .1, turn=35)],
     fx=[aura("fire", "renzo.r", 0, size=1.3), aura("lightning", "renzo.l", 0, size=1.3)], wear=masks("guard1", "guard2"), props=[stone("crack")])
t = "I had all five."
beat(t, V, {"renzo": [0, 0, 0]}, [shot(0, "renzo", "medium", "ground", 10, amount=.35)], look="dusk", do=[pose("renzo", UP, 0, "furious")],
     fx=[dict(mode="ring", on="renzo.chest", radius=2.9, size=1.1, spin=6, at=0, off=[0, 0, -.9]), dict(mode="burst", on=[0, -5, 6], size=8, at=.05)] , props=[stone("crack")])

# 20-23 under the Stone
t = "I hid under the Stone."
beat(t, CAVE, {"renzo": [12.0, -4.4, 60]}, [shot(0, "renzo", "medium", "chest", 30, follow=True, amount=.1), shot(W(t, "under", -.02), ["renzo", "prop:stone heart"], "medium", "ground", 14, amount=.2)],
     do=[do("renzo", "run", 0, to=[3.4, 0.6]), face("renzo", "worried"), do("renzo", "turn", W(t, "the"), yaw=25), do("renzo", "look", W(t, "stone"), turn=20, nod=-18)], props=[root()], frames=[dict(name="overhead", pos=[1.5, -4, 0], size=[4, 1, 9])])
t = "That's where I found the pipes."
beat(t, CAVE, {"renzo": [-9.6, 1.2, 60]}, [shot(0, "renzo", "close", "chest", 32, amount=.3), shot(W(t, "found", -.05), ["renzo", "prop:pipes"], "medium", "chest", 38, move="pull", amount=.35)],
     frames=[dict(name="pipes", pos=[-14.2, 1.2, .5], size=[1, 7, 3.5])], do=[face("renzo", "shock"), do("renzo", "look", .1, turn=-30), pose("renzo", {"larm.raise": 60, "larm.swing": 40}, W(t, "found"), "shock")],
     fx=[orb(e, [[0, -14.0, 12, z], [1.3, -14.0, -14, z]], .9, stay=True, gain=0) for e, z in (("fire", 1.6), ("water", 3.0))], props=[root()])
t = "And Mayor Goro."
SIT = {"rarm.swing": 62, "larm.swing": 62, "rarm.raise": 20, "larm.raise": 20}
beat(t, CAVE, {"mayor": [0, -12.6, 0]}, [shot(0, "mayor", "medium", "chest", 8, amount=.45)], do=[do("mayor", "sit", 0, on="throne", face="smug"), face("mayor", "evil", W(t, "goro"))],
     wear=[dict(who="mayor", kind="eyes", show=0)], props=[root()], sfx=[["rise", 0, .3]])
t = "Every pipe led to his chair."
beat(t, CAVE, {"mayor": [0, -12.6, 0], "renzo": [7.0, -2.5, 160]}, [shot(0, ["mayor", "prop:pipewall"], "medium", "chest", -10, amount=.35), shot(W(t, "his", -.05), "mayor", "close", "ground", 14, amount=.3)],
     frames=[dict(name="pipewall", pos=[0, -15, 0], size=[7, 1, 8])], do=[do("mayor", "sit", 0, on="throne", face="evil"), face("renzo", "shock")],
     fx=[orb(e, [[0, s * 13, -15.5, z], [.45, s * 5.4, -15.6, z], [.8, s * 5.4, -15.6, z + 2.4], [1.2, s * 1.2, -14.4, z + 2.4]], 1.0) for e, s, z in (("fire", -1, 1.2), ("water", -1, 2.6), ("wind", 1, 1.2), ("earth", 1, 2.6), ("lightning", 1, 3.9))],
     wear=[dict(who="mayor", kind="eyes", show=0)], props=[root()])

# 24-27 the lie of the Stone
t = "The Stone never showed us our element."
beat(t, V, {"holly": [2.2, -7.2, 106], "ben": [6.4, -5.4, 80], "jax": [9.4, -4.6, 80]}, [shot(0, ["holly", "prop:stone heart"], "medium", "chest", 46, amount=.3), shot(W(t, "us", -.05), "holly", "medium", "chest", 76, amount=.3)],
     do=[pose("holly", TOUCH, 0, "happy"), face("holly", "worried", W(t, "showed"))], fx=[aura("water", "holly.l", W(t, "showed"), size=1.3)], props=[stone()])
t = "We're all born with five."
beat(t, V, {"suki": [0, 0, 0]}, [shot(0, "suki", "medium", "chest", -8, amount=.35)], do=[face("suki", "happy"), pose("suki", {"rarm.raise": 60, "larm.raise": 60}, .1, "joy"), do("suki", "hop", W(t, "five"))],
     fx=[dict(mode="ring", on="suki.chest", off=[0, 0, -.9], radius=2.8, size=1.05, spin=3.5, at=0, sfx="sparkle")], props=[stone()])
t = "It steals the other four."
beat(t, V, {"suki": [2.6, -5.6, 70]}, [shot(0, ["suki", "prop:heart"], "medium", "chest", 50, amount=.3)], frames=[dict(name="heart", pos=[0, -8.8, 3.6], size=[3, 1, 4])],
     do=[pose("suki", {"rarm.swing": 88, "larm.swing": 40}, 0, "shock"), face("suki", "sad", W(t, "four"))],
     fx=[orb(e, [[.12 * i, 1.6, -5.6, 2.2 + .5 * (i % 2)], [.4 + .2 * i, 0, -8.6, 5.7]], 1.1) for i, e in enumerate(("water", "wind", "earth", "lightning"))] + [aura("fire", "suki.r", 0, size=.9)],
     props=[stone()], sfx=[["whoosh", .1, .35], ["whoosh", W(t, "other"), .35]])
t = "But it cracked before it could steal mine."
beat(t, V, R, [shot(0, ["renzo", "prop:stone heart"], "medium", "ground", 40, amount=.25, kick=W(t, "cracked")), shot(W(t, "could", -.05), "renzo", "medium", "chest", 66, amount=.3)],
     do=[pose("renzo", TOUCH, 0, "worried"), do("renzo", "turn", W(t, "before"), yaw=75), pose("renzo", PALM, W(t, "before", .1), "shock")], props=[stone("red", hide=W(t, "cracked")), stone("crack", show=W(t, "cracked"))],
     fx=[dict(mode="burst", on=[0, -8.8, 6], size=5, at=W(t, "cracked")), dict(mode="ring", on="renzo.chest", radius=2.4, size=.95, spin=3.5, off=[0, 0, -.9], at=W(t, "before"))], sfx=[["metal_heavy", W(t, "cracked"), .4]])

# 28-30 a hundred years
MG = {"mayor": [0, -9.0, 0]}
EY = [dict(who="mayor", kind="eyes", show=0)]
t = "Goro just smiled."
beat(t, CAVE, MG, [shot(0, "mayor", "close", "chest", -10, amount=.45)], do=[face("mayor", "smug"), face("mayor", "evil", W(t, "smiled")), do("mayor", "look", .1, nod=6)], wear=[dict(who="mayor", kind="eyes", show=W(t, "smiled"))], props=[root()], sfx=[["rise", 0, .3]])
t = "And I've been collecting them for 100 years."
beat(t, CAVE, MG, [shot(0, "mayor", "medium", "ground", 12, amount=.3), shot(W(t, "100", -.1), "mayor", "wide", "ground", -12, move="pull", amount=.25)],
     do=[pose("mayor", {"rarm.raise": 60, "larm.raise": 60}, .1, "evil"), pose("mayor", UP, W(t, "100"), "evil")],
     fx=[dict(mode="ring", on="mayor.chest", radius=3.0, size=1.15, spin=3, off=[0, 0, -.9], at=0), dict(mode="ring", on="mayor.chest", off=[0, 0, 3.4], radius=2.2, size=1.1, spin=-3.5, at=W(t, "100"))], wear=EY, props=[root()])
t = "That's how he stayed young."
beat(t, CAVE, MG, [shot(0, "mayor", "medium", "chest", -14, amount=.35)], do=[pose("mayor", {"rarm.swing": 70, "rarm.raise": -20, "head.nod": -4}, .1, "smug"), face("mayor", "grin", W(t, "young"))],
     fx=[orb(e, [[.13 * i, 4 * math.cos(i * 1.25), -8 + .3 * i, 4 + 3 * math.sin(i * 1.25)], [.45 + .14 * i, 0, -8.0, 2.5]], 1.0) for i, e in enumerate(FIVE)], wear=EY, props=[root()], sfx=[["sparkle", W(t, "young"), .35]])

# 31 every hidden kid
t = "And that's why he hid every kid who had two."
bars = dict(prop="cell_bars", name="bars", pos=[0, 4, 0])
CK = {"kai": [0.2, 0.6, 0], "boy": [3.2, -1.2, -10], "lily": [-3.0, -1.0, 10], "milo": [1.9, -4.4, 0], "rosa": [-1.6, -4.4, 0]}
beat(t, CELL, CK, [shot(0, ["kai", "boy", "lily"], "medium", "chest", 8, amount=.3), shot(W(t, "every", -.05), "kai", "close", "chest", -8, amount=.3)],
     do=[face(k, f) for k, f in zip(CK, ("sad", "teary", "cry", "worried", "sad"))] + [pose("kai", {"rarm.swing": 80, "larm.swing": 80}, .1, "sad"), do("boy", "look", .3, turn=25), pose("lily", FWD, W(t, "two", -.3))],
     fx=[aura("fire", "kai.r", W(t, "kid"), size=.7), aura("wind", "kai.l", W(t, "kid"), size=.7), aura("water", "lily.r", W(t, "two", -.3), size=.9)], props=[bars])

# 32-35 the fight
F1 = {"mayor": [5.6, -7.0, -60 - 0], "renzo": [-5.6, -1.4, -60]}
F1 = {"mayor": [5.4, -6.0, 60], "renzo": [-5.4, -1.0, -65]}
t = "He attacked me with every element."
beat(t, CAVE, F1, [shot(0, "mayor", "medium", "ground", 34, amount=.3), shot(W(t, "with", -.05), ["mayor", "renzo"], "medium", "chest", 4, kick=W(t, "every"), amount=.2)],
     do=[pose("mayor", BOTH, .05, "furious"), face("renzo", "terror"), do("renzo", "jump", W(t, "with", .1), dx=-2.6, dy=2.2, height=3.0), pose("renzo", {"rarm.raise": 60, "larm.raise": 60}, W(t, "with", .1), "scream")],
     fx=[aura(e, a, 0, W(t, "me"), 1.2) for e, a in (("fire", "mayor.r"), ("lightning", "mayor.l"))] +
        [stream(e, "mayor.r" if i % 2 else "mayor.l", [-5.4 + .8 * i, -1.6 - .5 * i, .8 + 1.0 * i], W(t, "me", .02 * i), size=.9) for i, e in enumerate(FIVE)], wear=EY, props=[root()], contacts=[])
t = "I couldn't beat him."
beat(t, CAVE, {"mayor": [3.6, -6.0, 25], "renzo": [-2.0, 0.0, -15]}, [shot(0, ["renzo", "mayor"], "medium", "chest", 0, amount=.3)],
     do=[pose("renzo", {"torso.pitch": 24, "head.nod": -6, "rarm.swing": 25, "larm.swing": 25}, 0, "pain"), pose("mayor", WIDE, 0, "evil")], fx=[aura("fire", "mayor.r", 0, size=1.4), aura("water", "mayor.l", 0, size=1.4)], wear=EY, props=[root()])
t = "But the Stone already had a crack."
beat(t, CAVE, {"renzo": [2.4, -5.0, 30]}, [shot(0, "renzo", "close", "chest", 10, amount=.25), shot(W(t, "stone", -.02), "prop:stone", "medium", "chest", -10, amount=.4)],
     do=[face("renzo", "pain"), do("renzo", "look", .08, nod=-24, turn=-10), face("renzo", "shock", W(t, "stone"))], props=[root()], sfx=[["ding", W(t, "crack"), .3]])
t = "So I broke the Stone."
beat(t, CAVE, {"renzo": [3.0, -5.0, 55]}, [shot(0, "renzo", "medium", "ground", 24, amount=.3), shot(W(t, "broke", -.12), ["renzo", "prop:stone heart"], "medium", "ground", 20, kick=W(t, "stone"), amount=.15)],
     do=[pose("renzo", {"rarm.swing": 150, "larm.swing": 150, "head.nod": -14}, 0, "scream")], props=[root(hide=W(t, "stone", .08))],
     fx=[dict(mode="ring", on="renzo.chest", radius=2.4, size=1.2, spin=7, at=0, until=W(t, "broke"))] + [stream(e, "renzo.r" if i % 2 else "renzo.l", [-.8 + .4 * i, -15.4, 13], W(t, "broke", -.1), W(t, "stone", .25), .9) for i, e in enumerate(FIVE)] +
        [dict(mode="burst", on=[0, -15, 13], size=13, dur=1.5, at=W(t, "stone", .08)), dict(mode="debris", on=[0, -15, 13], size=7, color="#7fd8ff", at=W(t, "stone", .08))],
     frames=[dict(name="overhead", pos=[1.0, -8, 0], size=[7.5, 1, 11])])

# 36-39 everyone gets it back
t = "The light flew back to everyone."
C2 = {"baker": [5.7, -.6, 0], "mia": [1.9, .4, 0], "theo": [-1.9, .4, 0], "nora": [-5.7, -.6, 0]}
beat(t, V, C2, [shot(0, list(C2), "medium", "chest", -6, amount=.3)], do=[pose(k, UP, W(t, "back", .08 * i), "joy") for i, k in enumerate(C2)] + [face(k, "shock") for k in C2],
     fx=[orb(FIVE[(i + j) % 5], [[.05 * i + .1 * j, 0, -11, 7], [.4 + .06 * i + .1 * j, C2[k][0] * .7 + j - 1, -6, 10 - j], [.75 + .06 * i + .06 * j, C2[k][0] + (j - 1) * 1.3, C2[k][1] + .6, 7.6 - .5 * abs(j - 1)]], 1.3, stay=True) for i, k in enumerate(C2) for j in range(3)],
     props=[stone("broken")], sfx=[["whoosh", 0, .4], ["sparkle", W(t, "everyone"), .4]], life=[2, 2])
t = "Goro turned old and weak."
beat(t, CAVE, {"mayor": [0, -7.0, 0]}, [shot(0, "mayor", "medium", "chest", 12, amount=.35)], do=[face("mayor", "shock"), do("mayor", "shock", .05), pose("mayor", OLD, W(t, "old"), "sad"), face("mayor", "teary", W(t, "weak"))],
     fx=[orb(e, [[.05 * i, 0, -6, 3.4], [.4 + .06 * i, 6 * math.cos(.6 + i * .5), -6, 6 + 5 * math.sin(.6 + i * .5)]], 1.2) for i, e in enumerate(FIVE)], wear=[dict(who="mayor", kind="beard", show=W(t, "old"))], sfx=[["ui_pop", W(t, "old"), .4]])
t = "And the missing kids walked free."
beat(t, CELL, CK, [shot(0, ["kai", "boy", "lily"], "medium", "chest", -8, amount=.2)],
     do=[face(k, "joy") for k in CK] + [do(k, "walk", .35 + .05 * i, to=[p[0] * 1.15, p[1] + 7.2], stop=False) for i, (k, p) in enumerate(CK.items())],
     props=[dict(prop="cell_bars", name="bars", pos=[0, 4, 0], path=[[0, 0, 4, 0], [.42, -11.0, 4, 0]])], sfx=[["metal_heavy", 0, .3]], fx=[aura("wind", "kai.l", .3, size=.9)])
t = "Even Kai."
beat(t, V, {"kai": [1.3, 0, 25], "renzo": [-1.3, 0, -25]}, [shot(0, ["renzo", "kai"], "medium", "chest", 0, amount=.35)], do=[face("kai", "joy"), do("kai", "hop", 0), do("renzo", "hug", .3, to="kai", face="joy")], life=[2, 1], props=[stone("broken")])
# the pause: Suki opens her hand, five tiny lights
beats.append(dict(text="", after=.12, dur=1.0, set=V, place={"suki": [0, 0, 0]}, life=[0, 0], props=[stone("broken")], shots=[shot(0, "suki", "medium", "chest", -10, amount=.7)],
                  do=[pose("suki", {"rarm.swing": 78, "rarm.raise": -14, "larm.swing": 78, "larm.raise": -14, "head.nod": 12}, 0, "shock"), face("suki", "joy", .4)],
                  fx=[dict(mode="ring", on="suki.chest", off=[0, 2.5, -.1], radius=.7, size=.42, spin=3, at=.15, sfx="sparkle")]))

# 40 everyone has every element
t = "Now, in this town, everyone has every element."
C3 = {"renzo": [0, 2.6, 0], "suki": [3.6, 1.4, 0], "kai": [-3.6, 1.4, 0], "baker": [6.6, -2.4, 0], "nora": [-6.6, -2.4, 0], "jax": [3.0, -4.4, 0], "mia": [-3.0, -4.4, 0]}
beat(t, V, C3, [shot(0, ["suki", "renzo", "kai"], "medium", "chest", 6, amount=.3), shot(W(t, "everyone", -.08), ["suki", "renzo", "kai", "baker", "nora"], "medium", "chest", 0, move="pull", amount=.25)],
     do=[do(k, "hop", .1 + .12 * i) for i, k in enumerate(C3)] + [pose(k, UP, W(t, "everyone", .05 * i), "joy") for i, k in enumerate(C3)] + [face(k, "happy") for k in C3],
     fx=[aura(FIVE[(i + j) % 5], k + (".r" if j else ".l"), W(t, "town" if i < 3 else "everyone", .05 * i), size=.95, sfx=False) for i, k in enumerate(C3) for j in range(2)] +
        [dict(mode="ring", on="renzo.chest", off=[0, 0, 5.4], radius=2.2, size=1.4, spin=3, at=W(t, "everyone"), sfx="sparkle")], props=[stone("broken")], life=[0, 2],
     confetti=[dict(at=W(t, "everyone"), area=[-8, -6, 8, 3], z=13, n=120, dur=2.0)])

# 41-44 the sixth
t = "We locked Goro in a cell."
beat(t, CELL, {"mayor": [0, 0.6, 0]}, [shot(0, "mayor", "medium", "chest", 12, amount=.35)], do=[pose("mayor", OLD, 0, "angry"), face("mayor", "smug", W(t, "cell"))], wear=[dict(who="mayor", kind="beard")],
     props=[dict(prop="cell_bars", name="bars", pos=[9.5, 4, 0], path=[[0, 9.5, 4, 0], [W(t, "locked", .12), 0, 4, 0]])], sfx=[["metal_heavy", W(t, "locked", .12), .45]])
t = "But this morning, it was empty."
beat(t, CELL, {"renzo": [4.4, 8.2, 172]}, [shot(0, "renzo", "close", "chest", 200, amount=.3), shot(W(t, "it", -.05), "prop:cell", "wide", "chest", -6, amount=.35)],
     frames=[dict(name="cell", pos=[0, 0, 0], size=[8, 3, 6])], do=[face("renzo", "neutral"), face("renzo", "shock", W(t, "morning"))], props=[bars])
t = "And on the floor, a black flame was burning."
beat(t, CELL, {"renzo": [5.2, 1.2, 60]}, [shot(0, "renzo", "medium", "chest", 24, amount=.3), shot(W(t, "black", -.08), "prop:spot", "medium", "chest", 8, amount=.5)],
     frames=[dict(name="spot", pos=[0, -1, 0], size=[3.4, 2, 4.2])], do=[face("renzo", "terror"), do("renzo", "look", .1, turn=25, nod=22), do("renzo", "backwards", W(t, "floor"), dist=1.0, dur=.5)],
     fx=[aura("dark", [0, -1, .5], 0, size=1.7, h=1.5)])
t = "But there was never supposed to be a sixth element."
beat(t, CELL, {"renzo": [3.6, -1.2, 40]}, [shot(0, "renzo", "close", "chest", 8, amount=.3), shot(W(t, "supposed", -.05), ["renzo", "prop:spot"], "medium", "ground", 10, amount=.25), shot(W(t, "sixth", -.08), "prop:spot", "medium", "chest", -6, amount=.6)],
     frames=[dict(name="spot", pos=[-.6, 0, 0], size=[3.4, 2, 5.2])], do=[face("renzo", "worried"), do("renzo", "look", .3, turn=25, nod=10), face("renzo", "terror", W(t, "supposed")), do("renzo", "backwards", W(t, "supposed"), dist=1.6, dur=.7)],
     fx=[aura("dark", [-.6, 0, .5], 0, size=1.9, h=1.6), dict(mode="burst", els=["dark"], on=[-.6, 0, 2.6], size=5, at=W(t, "sixth"))], sfx=[["rise", W(t, "supposed"), .3]])

cast = {k: k for k in "nora jax theo mia ben holly milo rosa lily kai mayor".split()}
cast.update(renzo="remy", suki="zoe", baker="lunchlady", boy="milo", milo="dex", lily="lily", **{"guard%d" % i: "principal" for i in range(1, 5)})
for b in beats:                                                  # right face and pose already on the first frame
    seen = set()
    for d in list(b.get("do", [])):
        if d["at"] in (0, .02, .05) and d["do"] in ("pose", "sit"):
            d["pre"] = True
    first = {}
    for d in b.get("do", []):
        if d.get("face"):
            first.setdefault(d["who"], d["face"])
    has0 = {d["who"] for d in b.get("do", []) if d["do"] == "face" and d["at"] == 0}
    b.setdefault("do", []).extend(face(w, f) for w, f in first.items() if w not in has0 and any(d["who"] == w and d.get("pre") for d in b["do"]))
for b in beats:                                                  # a banner reads better than nothing: no sign clutter
    b.setdefault("props", [])
json.dump(dict(cast=cast, beats=beats), open(CLIP, "w"), indent=1)
print(len(beats), "beats ->", CLIP)
