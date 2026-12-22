"""Writes bounce/clips/one_key/plan.json ("In This Town, Everyone Gets One Key"). Run: python examples/one_key/make_plan.py

A metropolitan city: key_city (skyscraper street, golden hour, then a purple storm sky), apartment (Kai and Nia's
flat), key_tower (the Locksmith's penthouse with the cage), key_void (the last shot). Voice and music are the ones the
user approved (version 6): never re-time them.
Cast: Kai = kai, Nia = nia, the Locksmith = locksmith, baker = lunchlady, postman = fogg.
"""
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "one_key", "plan.json")


def W(text, word, n=1, off=0):
    ws = [re.sub(r"[^a-z0-9']", "", w.lower()).strip("'") for w in text.split()]
    k = [i for i, w in enumerate(ws) if w == word]
    return "w%d%s" % (k[n - 1], ("%+g" % off) if off else "")


beats = []
def beat(text, **kw): beats.append(dict(text=text, **kw))
def shot(at, on, size="medium", height="chest", az=0, **kw): return dict(at=at, on=on, size=size, height=height, az=az, **kw)


SEED4 = 3                                              # passers-by that miss the lamp posts
COAT = [{"item": "key_coat"}, {"item": "key_coat_l", "on": "Left Leg"}, {"item": "key_coat_r", "on": "Right Leg"}]
NECK4, NECK1 = {"item": "key_neck4", "scale": 0.8}, {"item": "key_neck1", "scale": 0.8}
DULL, PURPLE = {"item": "key_neck_dull", "scale": 0.7}, {"item": "key_neck_purple", "scale": 0.7}
CLUTCH = {"arms.raise": (13, 13), "arms.swing": (-8, -8), "head.nod": 12}      # shrinks back; no hand over the face or key
BARS = {"arms.swing": (92, 92), "arms.raise": (-4, -4), "head.nod": 4}
MENACE = {"rarm.swing": 95, "rarm.raise": -6, "head.nod": 6}
SHIELD = {"arms.raise": (84, 84), "head.nod": -4}      # in front of her, arms wide
SHUT, OPEN = 0, 100
def door(*keys): return {"prop": "cage_door", "name": "cage door", "pos": [-10, -3, 0.3], "path": [[t, -10, -3, yaw, 0.3, 0] for t, yaw in keys]}
CAGE = {"name": "cage", "pos": [-8, -6.5, 0.3], "size": [8.0, 7.0, 9.0]}
def key_lying(x, y, name="kai key", **kw): return dict(prop="key_multi", name=name, pos=[x, y, 0.15], scale=0.9, path=[[0, x, y, 25, 0.15, -84]], **kw)


# 0 HOOK: the key shakes on Kai's chest, alien shadows lunge and flash behind him
t = "In this town, you're either a hero or a villain."
beat(t, set="key_tower", place={"kai": [4.5, 3.0, 0]},
     wear={"kai": [dict(NECK4, shake=16)]},
     frames=[{"name": "chest key", "pos": [4.5, 3.6, 2.1], "size": [1.9, 0.3, 2.0]}],
     turkeys=[{"id": "s1", "style": "moss_bear:shadow", "scale": 1.15, "at": [9.5, -4.0, 0], "walk": [[0, 7.0, -1.6]], "speed": 9, "hide": W(t, "either")},
              {"id": "s2", "style": "storm_jelly:shadow", "scale": 1.0, "at": [-0.5, -4.5, 0], "walk": [[0.35, 1.2, -2.4]], "speed": 9, "show": 0.3, "hide": W(t, "hero")},
              {"id": "s3", "style": "magnet_giant:shadow", "scale": 1.05, "at": [8.6, -7.0, 0], "walk": [[W(t, "either"), 7.4, -4.6]], "speed": 9, "show": W(t, "either", off=0.2), "hide": W(t, "or")},
              {"id": "s4", "style": "glass_tiger:shadow", "scale": 1.4, "at": [-0.6, -6.5, 0], "walk": [[W(t, "hero"), -0.6, -3.0]], "speed": 10, "show": W(t, "hero")},
              {"id": "s5", "style": "paper_moth:shadow", "scale": 1.3, "at": [9.0, -3.5, 0], "hover": 0.4, "z": 1.5, "walk": [[W(t, "or"), 7.4, -0.8]], "speed": 7, "show": W(t, "or")}],
     do=[{"who": "kai", "do": "face", "face": "worried", "at": 0},
         {"who": "kai", "do": "shock", "at": W(t, "either")},
         {"who": "kai", "do": "look", "turn": 35, "at": W(t, "or")}],
     sfx=[["whoosh", 0, 0.7], ["rise", 0.05, 0.4], ["ui_glitch", 0.3, 0.4], ["ui_glitch", W(t, "either"), 0.4], ["thud", W(t, "hero"), 0.5], ["ui_glitch", W(t, "or"), 0.4]],
     shots=[shot(0, "prop:chest key", 0.5, "chest", 0, amount=0.2), shot(0.5, "kai", "medium", "chest", 0, move="pull", amount=0.3, punch=W(t, "hero"))])

# 1 pull back: his sister in the cage
t = "And I was about to find out which one my sister was."
beat(t, set="key_tower", place={"kai": [-2.6, -1.4, 50], "nia": [-8.0, -4.9, 0]},
     wear={"kai": [dict(NECK4, shake=8)], "nia": [DULL]}, frames=[CAGE], props=[door((0, SHUT))],
     do=[{"who": "nia", "do": "pose", "pose": BARS, "face": "worried", "at": 0, "keep": True},
         {"who": "nia", "do": "look", "turn": -14, "at": W(t, "find")},
         {"who": "nia", "do": "face", "face": "teary", "at": W(t, "sister")}],
     sfx=[["metal_heavy", 0.02, 0.5], ["ding", W(t, "sister"), 0.3]],
     shots=[shot(0, "nia", 0.42, "chest", 0, move="pull", amount=0.3),
            shot(W(t, "find"), "prop:cage", 0.55, "chest", -12, move="pull", amount=0.25)])

# 2 SETUP: golden hour in the big city, glowing keys drop from the sky; the baker becomes a moss bear
t = "At ten, everyone gets a key that turns them into one alien."
kids = {"red": -4.4, "zoe": 0.0, "theo": 4.4}
REACH = {"rarm.swing": 165, "larm.swing": 20, "head.nod": -16}
fall = [dict(prop="key_gold", name="key", pos=[x, 3.6, 3], scale=1.1,
             path=[[0, x + 1.5, 1.4, 0, 17 + 2 * i, 0], [0.75 + 0.12 * i, x + 1.5, 1.4, 360, 5.6, 0], [2.7, x + 1.5, 1.4, 380, 5.5, 0]]) for i, x in enumerate(kids.values())]
beat(t, set="key_city", place=dict({k: [x, 1.0, 0] for k, x in kids.items()}, baker=[-3.4, 7.4, 0]),
     props=fall,
     frames=[{"name": "line", "pos": [0, 1.0, 0], "size": [10.4, 2, 7.0]}],
     turkeys=[{"id": "bear", "style": "moss_bear", "scale": 1.1}],
     wear={"baker": [NECK1]},
     do=[{"who": k, "do": "look", "nod": -22, "at": 0} for k in kids] +
        [{"who": k, "do": "pose", "pose": REACH, "face": "joy", "at": 0.5 + 0.12 * i, "keep": True} for i, k in enumerate(kids)] +
        [{"who": "baker", "do": "show", "at": W(t, "turns", off=-0.03)}, {"who": "baker", "do": "shock", "at": W(t, "turns")}, {"who": "baker", "do": "turkey", "id": "bear", "at": W(t, "into")}],
     sfx=[["whoosh", 0, 0.5], ["sparkle", 0.6, 0.6], ["sparkle", W(t, "key"), 0.4], ["thud", W(t, "one"), 0.6]],
     fireworks=[{"at": W(t, "into"), "pos": [-3.4, 7.0, 4.0], "color": ["#9dff6a", "#ffd23f"], "size": 5, "sfx": "none"}],
     life=[2, 2], seed=5,
     shots=[shot(0, "prop:line", 0.36, "ground", 0, amount=0.2), shot(W(t, "gets"), "zoe", "medium", "chest", 8, amount=0.2),
            shot(W(t, "turns", off=-0.05), {"x": -3.4, "y": 7.4, "yaw": 0}, 0.4, "chest", -8, move="pull", amount=0.25)])

# 3 the postman becomes a paper-winged moth
t = "One. Forever."
beat(t, set="key_city", place={"postman": [6.0, -3.0, 0]}, wear={"postman": [NECK1]},
     turkeys=[{"id": "moth", "style": "paper_moth", "scale": 1.1, "hover": 0.5, "z_keys": [[0.12, 0], ["w1+0.3", 3.2]]}],
     do=[{"who": "postman", "do": "face", "face": "shock", "at": 0}, {"who": "postman", "do": "turkey", "id": "moth", "at": 0.12}],
     fireworks=[{"at": 0.12, "pos": [6.0, -3.2, 4.0], "color": ["#fff4d0", "#6fa8ff"], "size": 5, "sfx": "none"}],
     sfx=[["whoosh", "w1", 0.5]], life=[4, 2], seed=8,
     shots=[shot(0, {"x": 6.0, "y": -3.0, "yaw": 0}, 0.4, "chest", 8, amount=0.12), shot("w1", {"x": 6.0, "y": -3.0, "yaw": 0}, 0.33, "ground", -18, move="pull", amount=0.2)])

# 4 Kai's key grows a tooth, then another; new aliens flicker behind him
t = "But mine never stopped unlocking new ones."
beat(t, set="key_city", place={"kai": [0.5, 2.0, 0]},
     wear={"kai": [dict(NECK1, hide=W(t, "never")), {"item": "key_neck2", "scale": 0.8, "show": W(t, "never"), "hide": W(t, "unlocking"), "shake": 8},
                   {"item": "key_neck3", "scale": 0.8, "show": W(t, "unlocking"), "hide": W(t, "new"), "shake": 10}, dict(NECK4, show=W(t, "new"), shake=12)]},
     frames=[{"name": "chest key", "pos": [0.5, 2.6, 2.0], "size": [1.9, 0.3, 2.0]}],
     turkeys=[{"id": "a1", "style": "glass_tiger", "scale": 1.1, "at": [-3.7, -0.8, 14], "show": W(t, "unlocking", off=0.12)},
              {"id": "a2", "style": "storm_jelly", "scale": 0.95, "at": [5.5, -2.4, -10], "hover": 0.4, "z": 0.6, "show": W(t, "new")},
              {"id": "a3", "style": "magnet_giant", "scale": 1.05, "at": [2.0, -9.5, 0], "show": W(t, "ones")}],
     do=[{"who": "kai", "do": "face", "face": "neutral", "at": 0}, {"who": "kai", "do": "look", "nod": 22, "at": 0}, {"who": "kai", "do": "face", "face": "shock", "at": W(t, "never")},
         {"who": "kai", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "new"), "keep": True}],
     sfx=[["ui_confirm", W(t, "never"), 0.5], ["ui_confirm", W(t, "unlocking"), 0.5], ["sparkle", W(t, "new"), 0.6], ["thud", W(t, "ones"), 0.6]],
     life=[2, 1], seed=SEED4,
     shots=[shot(0, "prop:chest key", 0.42, "chest", 0, amount=0.22),
            shot(W(t, "unlocking", off=0.1), "kai", 0.27, "chest", 0, move="pull", amount=0.3, punch=W(t, "ones"))])

# 5 Nia's grey key
t = "Nia said hers was broken."
beat(t, set="apartment", place={"nia": [1.6, -3.4, 0], "kai": [-3.2, -4.2, -30]}, wear={"nia": [DULL], "kai": [NECK4]},
     do=[{"who": "nia", "do": "face", "face": "neutral", "at": 0}, {"who": "nia", "do": "pose", "pose": "shrug", "face": "sad", "at": W(t, "said"), "keep": True},
         {"who": "nia", "do": "look", "nod": 14, "at": W(t, "hers")}, {"who": "kai", "do": "face", "face": "worried", "at": 0}],
     sfx=[["ui_error", W(t, "broken"), 0.35]], life=[0, 0],
     shots=[shot(0, ["nia", "kai"], "medium", "chest", 0, amount=0.3, world_az=True)])

# 6 the promise
t = "I promised I'd always protect her."
beat(t, set="apartment", place={"kai": [-0.6, -1.6, 0], "nia": [2.6, -4.6, -8]}, wear={"nia": [DULL], "kai": [NECK4]},
     do=[{"who": "kai", "do": "face", "face": "neutral", "at": 0}, {"who": "kai", "do": "pose", "pose": SHIELD, "face": "angry", "at": W(t, "always"), "keep": True},
         {"who": "nia", "do": "face", "face": "worried", "at": 0}, {"who": "nia", "do": "face", "face": "happy", "at": W(t, "protect")}],
     sfx=[["whoosh", W(t, "always"), 0.4]],
     life=[0, 0],
     shots=[shot(0, ["kai", "nia"], "medium", "chest", 0, amount=0.35, world_az=True, punch=W(t, "protect"))])

# 7 RISING ACTION: the sky turns purple, the Locksmith lands, every key in town flies to him
t = "Then the Locksmith came to steal every key in town."
run = {"red": [-6, 2.5, -12, 12], "zoe": [6, 3.0, 12, 12]}
beat(t, set="key_city", look="purple_storm", place=dict({"locksmith": [0.0, -4.0, 0]}, **{k: [v[0], v[1], 0] for k, v in run.items()}),
     wear={"locksmith": COAT, "red": [dict(NECK1, hide=W(t, "steal"))], "zoe": [dict(NECK1, hide=W(t, "steal"))]},
     flying={"locksmith": 14},
     props=[{"prop": "key_swarm", "name": "stolen keys", "pos": [-9, 4, 3], "scale": 0.6, "show": W(t, "steal"), "path": [[W(t, "steal"), -6, 0, 0, 1.0, 0], [W(t, "town"), -2.3, -2.6, 50, 4.4, 0]]},
            {"prop": "key_swarm", "name": "stolen keys 2", "pos": [9, 4, 3], "scale": 0.6, "show": W(t, "steal", off=0.15), "path": [[W(t, "steal", off=0.15), 6, 0, 0, 2.0, 0], [W(t, "town", off=0.1), 2.3, -2.6, -50, 4.6, 0]]}],
     do=[{"who": "locksmith", "do": "face", "face": "smug", "at": 0}, {"who": "locksmith", "do": "land", "at": 0.05, "dur": 0.4},
         {"who": "locksmith", "do": "kneel", "at": 0.35, "until": 0.7, "sfx": "metal_heavy"},
         {"who": "locksmith", "do": "pose", "pose": {"arms.swing": (60, 60), "arms.raise": (58, 58), "head.nod": -6}, "face": "grin", "at": W(t, "steal", off=-0.1), "keep": True}] +
        [{"who": k, "do": "run", "to": [v[2], v[3]], "at": 0.35} for k, v in run.items()] + [{"who": k, "do": "face", "face": "terror", "at": 0} for k in run],
     sfx=[["whoosh", 0, 0.7], ["thud", 0.4, 1.0], ["coins", W(t, "steal"), 0.5], ["whoosh", W(t, "every"), 0.6], ["coins", W(t, "town"), 0.4]],
     life=[0, 3],
     shots=[shot(0, "locksmith", 0.36, "ground", 0, amount=0.2, kick=0.42, pose_at=0.75), shot(W(t, "steal", off=-0.1), "locksmith", 0.4, "chest", 0, move="pull", amount=0.25)])

# 8 hiding behind the bin; he drops in right behind
t = "Wherever I hid, he found me."
beat(t, set="key_city", look="purple_storm", place={"kai": [1.0, 2.6, 0], "locksmith": [4.6, -1.8, 20]}, flying={"locksmith": 15},
     wear={"kai": [dict(NECK4, shake=9, scale=0.56)], "locksmith": COAT},
     props=[{"prop": "trash_can", "name": "bin", "pos": [-1.9, 4.2, 0]}],
     do=[{"who": "kai", "do": "kneel", "at": 0, "depth": 1.1}, {"who": "kai", "do": "face", "face": "worried", "at": 0},
         {"who": "kai", "do": "look", "turn": 40, "at": W(t, "i")}, {"who": "kai", "do": "look", "turn": -35, "at": W(t, "hid", off=0.05)},
         {"who": "locksmith", "do": "land", "at": W(t, "he", off=-0.25), "dur": 0.3}, {"who": "locksmith", "do": "face", "face": "grin", "at": 0},
         {"who": "locksmith", "do": "pose", "pose": MENACE, "at": W(t, "found"), "keep": True},
         {"who": "kai", "do": "face", "face": "terror", "at": W(t, "found")}, {"who": "kai", "do": "look", "turn": 0, "nod": -8, "at": W(t, "found")}],
     sfx=[["cloth", 0, 0.5], ["thud", W(t, "he", off=0.05), 0.9]], life=[0, 1],
     shots=[shot(0, "kai", 0.6, "chest", 0, amount=0.2), shot(W(t, "he", off=-0.12), ["kai", "locksmith"], "medium", "ground", 0, amount=0.2, kick=W(t, "he", off=0.05), pose_at=W(t, "found"))])

# 9 the door is off its hinges: he carries Nia away; her bracelet is on the floor
LX, LY, LYAW = 3.4, 0.6, 115                           # he holds her out at arm's length, both seen from the side
NX, NY = LX - 2.9 * math.sin(math.radians(LYAW)), LY + 2.9 * math.cos(math.radians(LYAW))
t = "So he took Nia instead."
beat(t, set="apartment", place={"locksmith": [LX, LY, LYAW], "nia": [NX, NY, 180], "kai": [-3.6, -3.4, -160]},
     wear={"locksmith": COAT, "nia": [DULL], "kai": [dict(NECK4, scale=0.56)]},
     props=[{"prop": "broken_door", "name": "broken door", "pos": [6.0, 7.3, 0], "yaw": 180},
            {"prop": "bracelet", "name": "bracelet", "pos": [-2.9, -6.6, 0]}],
     contacts=[["locksmith", "nia", 0, "end"]],
     do=[{"who": "nia", "do": "face", "face": "terror", "at": 0}, {"who": "locksmith", "do": "pose", "pose": {"arms.swing": (70, 70), "head.turn": 52}, "at": 0,  "keep": True}, {"who": "nia", "do": "fly", "h": 1.5, "dur": 0.35, "at": 0.08},
         {"who": "nia", "do": "pose", "pose": {"arms.swing": (172, 160), "arms.raise": (12, 12), "lleg.swing": 30, "rleg.swing": 4}, "at": 0, "keep": True}, {"who": "locksmith", "do": "face", "face": "grin", "at": 0},
         {"who": "locksmith", "do": "hide", "at": W(t, "instead", off=-0.12)}, {"who": "nia", "do": "hide", "at": W(t, "instead", off=-0.12)},
         {"who": "kai", "do": "kneel", "at": W(t, "instead", off=-0.1)}, {"who": "kai", "do": "face", "face": "teary", "at": W(t, "nia")},
         {"who": "kai", "do": "look", "nod": 24, "at": W(t, "instead", off=-0.1)}],
     sfx=[["wood_knock", 0, 0.8], ["thud", 0.05, 0.6], ["ding", W(t, "instead"), 0.4]], life=[0, 0],
     shots=[shot(0, ["locksmith", "nia"], "medium", "chest", 180, amount=0.2, world_az=True),
            shot(W(t, "instead", off=-0.12), "prop:bracelet", 0.16, "high", 160, amount=0.3, world_az=True)])

# 10 CLIMAX: tiger, jellyfish, magnet giant; the Locksmith drops to one knee
t = "I was winning. Until he said,"
beat(t, set="key_tower", place={"locksmith": [6.5, -3.0, 35], "nia": [-8.0, -5.4, 0]}, wear={"locksmith": COAT, "nia": [DULL]}, props=[door((0, SHUT))],
     turkeys=[{"id": "tiger", "style": "glass_tiger", "scale": 1.15, "at": [1.4, 1.2, -115], "walk": [[0.05, 2.2, -0.4]], "speed": 14, "hide": W(t, "winning", off=0.1)},
              {"id": "jelly", "style": "storm_jelly", "scale": 0.95, "at": [2.0, -2.0, -70], "hover": 0.4, "z": 0.8, "show": W(t, "winning", off=0.1), "hide": W(t, "until", off=0.1)},
              {"id": "giant", "style": "magnet_giant", "scale": 1.15, "at": [-0.4, -1.0, -75], "walk": [[W(t, "until", off=0.1), 0.9, -1.2]], "speed": 8, "show": W(t, "until", off=0.1)}],
     do=[{"who": "locksmith", "do": "face", "face": "shock", "at": 0}, {"who": "locksmith", "do": "pose", "pose": "cover", "at": 0.15, "keep": True},
         {"who": "locksmith", "do": "backwards", "dist": 1.6, "dur": 0.3, "at": 0.28},
         {"who": "locksmith", "do": "pose", "pose": "both_arms_up", "at": W(t, "winning", off=0.2), "keep": True},
         {"who": "locksmith", "do": "kneel", "at": W(t, "until", off=0.2), "sfx": "metal_heavy"},
         {"who": "locksmith", "do": "pose", "pose": {"arms.swing": (25, 25), "head.nod": 22}, "face": "sad", "at": W(t, "until", off=0.2), "keep": True}],
     fireworks=[{"at": 0.3, "pos": [5.4, -1.6, 3.6], "color": ["#8fe9ff", "#ffffff"], "size": 5, "sfx": "none"},
                {"at": W(t, "winning", off=0.18), "pos": [5.6, -2.4, 4.2], "color": ["#fff04a", "#9f8bff"], "size": 6, "sfx": "none"},
                {"at": W(t, "until", off=0.22), "pos": [5.6, -2.4, 3.0], "color": ["#ff5a6a", "#e9eef7"], "size": 6, "sfx": "none"}],
     sfx=[["whoosh", 0, 0.8], ["punch", 0.3, 1.0], ["fire_alarm", W(t, "winning", off=0.15), 0.05, 0.25], ["punch", W(t, "winning", off=0.2), 0.9],
          ["whoosh", W(t, "until"), 0.6], ["metal_heavy", W(t, "until", off=0.22), 1.0]],
     shots=[shot(0, {"x": 3.2, "y": -0.8, "yaw": 0}, 0.36, "chest", 12, amount=0.25),
            shot(W(t, "winning", off=0.1), {"x": 4.3, "y": -2.4, "yaw": 0}, 0.33, "chest", -18, amount=0.25),
            shot(W(t, "until", off=0.1), {"x": 4.2, "y": -2.2, "yaw": 0}, 0.31, "ground", 14, amount=0.2)])

# 11 the threat
t = "'Give me the key, or you'll never see her again.'"
beat(t, set="key_tower", not_shown={"give": "he only demands it here; Kai gives it up two lines later"}, place={"locksmith": [2.6, -1.6, 10], "kai": [6.6, 1.4, 95], "nia": [-8.0, -4.9, 0]},
     wear={"locksmith": COAT, "kai": [NECK4], "nia": [DULL]}, frames=[CAGE], props=[door((0, SHUT))],
     do=[{"who": "locksmith", "do": "kneel", "at": 0, "already": True, "until": W(t, "or", off=0.1), "sfx": "cloth"},
         {"who": "locksmith", "do": "pose", "pose": MENACE, "face": "angry", "at": 0.02, "keep": True},
         {"who": "locksmith", "do": "face", "face": "smug", "at": W(t, "key")},
         {"who": "nia", "do": "pose", "pose": BARS, "face": "cry", "at": 0, "keep": True}, {"who": "kai", "do": "face", "face": "shock", "at": 0}],
     sfx=[["metal", W(t, "never"), 0.5]],
     shots=[shot(0, "locksmith", "medium", "chest", 0, amount=0.3), shot(W(t, "never", off=-0.08), "nia", "close", "chest", 6, amount=0.25)])

# 12 he has to give it up himself
t = "Nobody can take a key. You have to give it up."
beat(t, set="key_tower", place={"kai": [3.4, 1.4, 35], "locksmith": [-1.0, 0.2, -35]}, wear={"kai": [dict(NECK4, hide=W(t, "have"))], "locksmith": COAT},
     do=[{"who": "locksmith", "do": "pose", "pose": MENACE, "face": "smug", "at": 0, "keep": True},
         {"who": "kai", "do": "face", "face": "sad", "at": 0}, {"who": "kai", "do": "pose", "pose": CLUTCH, "at": W(t, "take"), "keep": True},
         {"who": "kai", "do": "hold", "item": "key_multi", "at": W(t, "have")}, {"who": "kai", "do": "face", "face": "teary", "at": W(t, "give")},
         {"who": "kai", "do": "look", "nod": 16, "at": W(t, "give")}],
     sfx=[["metal", W(t, "have"), 0.4]],
     not_shown={"give": "he holds the key out here and drops it on the very next line"},
     shots=[shot(0, ["kai", "locksmith"], "medium", "chest", 0, amount=0.2, world_az=True), shot(W(t, "you", off=-0.08), "kai", "medium", "chest", 12, amount=0.25)])

# 13 clink
t = "So I did."
beat(t, set="key_tower", place={"kai": [3.4, 1.0, 0]},
     props=[dict(prop="key_multi", name="falling key", pos=[2.6, 3.4, 0.15], scale=0.95,
                 path=[[0, 2.6, 3.4, 0, 2.0, 0], [0.24, 2.6, 3.4, 60, 0.35, -50], [0.33, 2.6, 3.3, 110, 1.2, -66], [0.45, 2.6, 3.2, 150, 0.17, -86]])],
     frames=[{"name": "floor", "pos": [2.6, 3.4, 0], "size": [2.6, 2.0, 2.6]}],
     do=[{"who": "kai", "do": "face", "face": "sad", "at": 0}],
     sfx=[["metal", 0.24, 0.9], ["metal", 0.45, 0.4]],
     shots=[shot(0, "prop:floor", 0.42, "chest", 0, amount=0.2)])

# 14 TWIST: she stops crying and just pushes the door open
t = "The cage was never locked."
beat(t, set="key_tower", place={"nia": [-8.0, -5.9, 0]}, wear={"nia": [DULL]}, frames=[CAGE],
     props=[door((0, SHUT), (W(t, "was"), SHUT), (W(t, "never", off=0.15), OPEN))],
     do=[{"who": "nia", "do": "face", "face": "sad", "at": 0}, {"who": "nia", "do": "face", "face": "neutral", "at": 0.25},
         {"who": "nia", "do": "pose", "pose": {"rarm.swing": 92}, "at": W(t, "was", off=-0.15)},
         {"who": "nia", "do": "walk", "to": [-8.0, -0.2], "at": W(t, "never", off=0.08)}, {"who": "nia", "do": "face", "face": "smug", "at": W(t, "never")}],
     sfx=[["door_open", W(t, "was"), 0.9], ["metal", W(t, "was"), 0.5]],
     touch_ok={"nia~cage": "the doorway is just as wide as she is: her sleeves brush it on the way out"},
     shots=[shot(0, "nia", "medium", "chest", 0, amount=0.2), shot(W(t, "was", off=-0.05), "prop:cage", 0.55, "chest", -10, amount=0.3)])

# 15 she picks up his key; hers lights up purple
t = "And her key was never broken."
beat(t, set="key_tower", place={"nia": [-1.0, 1.0, 0]}, wear={"nia": [dict(DULL, hide=W(t, "never")), dict(PURPLE, show=W(t, "never"), shake=5)]},
     frames=[{"name": "nia key", "pos": [-1.0, 1.6, 2.1], "size": [1.9, 0.3, 2.0]}],
     do=[{"who": "nia", "do": "hold", "item": "key_multi", "at": 0}, {"who": "nia", "do": "face", "face": "smug", "at": 0},
         {"who": "nia", "do": "face", "face": "grin", "at": W(t, "broken")}],
     fireworks=[{"at": W(t, "never"), "pos": [-1.0, 0.2, 2.6], "color": ["#c65cff", "#ffffff"], "size": 2.6, "sfx": "none"}],
     sfx=[["metal", 0, 0.4], ["rise", W(t, "never", off=-0.1), 0.6], ["sparkle", W(t, "never"), 0.7]],
     shots=[shot(0, "nia", "medium", "chest", 18, amount=0.2), shot(W(t, "never", off=-0.1), "prop:nia key", 0.36, "chest", 0, move="pull", amount=0.25)])

# 16 it led the Locksmith to him
t = "It was leading him to me."
beat(t, set="key_tower", place={"nia": [0.6, 1.8, 0], "locksmith": [5.4, -0.4, 0], "kai": [-6.4, 0.6, -70]},
     wear={"nia": [dict(PURPLE, shake=5)], "locksmith": COAT},
     do=[{"who": "locksmith", "do": "walk", "to": [5.5, 1.2], "at": 0}, {"who": "locksmith", "do": "face", "face": "grin", "at": 0},
         {"who": "nia", "do": "face", "face": "smug", "at": 0}, {"who": "nia", "do": "pose", "pose": "hips", "at": W(t, "leading"), "keep": True},
         {"who": "kai", "do": "face", "face": "shock", "at": 0}, {"who": "kai", "do": "shock", "at": W(t, "me", off=-0.1)}],
     sfx=[["thud", W(t, "me"), 0.7]],
     shots=[shot(0, ["nia", "locksmith"], "medium", "chest", 0, amount=0.2), shot(W(t, "to", off=-0.08), "kai", "close", "chest", 25, amount=0.25)])

# 17-19 Nia, face to face; Kai ran into the cage to save her
IN = [-8.0, -5.6, 0]
t = "You got every alien, Kai."
beat(t, set="key_tower", place={"nia": [-1.6, 1.4, 22], "kai": IN}, wear={"nia": [PURPLE]}, props=[door((0, OPEN))], frames=[CAGE],
     turkeys=[{"id": x, "style": y + ":shadow", "scale": 0.95, "at": [px, py, 0], "show": W(t, "every", off=0.09 * i)} for i, (x, y, px, py) in
              enumerate((("g1", "moss_bear", 8.4, -5.5), ("g2", "glass_tiger", -1.9, -5.6), ("g3", "magnet_giant", 2.2, -10.0)))],
     do=[{"who": "nia", "do": "hold", "item": "key_multi", "at": 0}, {"who": "nia", "do": "face", "face": "angry", "at": 0}, {"who": "kai", "do": "face", "face": "sad", "at": 0}],
     sfx=[["ui_glitch", W(t, "every"), 0.4]],
     shots=[shot(0, "nia", 0.42, "chest", 12, amount=0.3)])
t = "I got one."
beat(t, set="key_tower", place={"nia": [-1.6, 1.4, 0]}, wear={"nia": [dict(PURPLE, shake=4)]},
     do=[{"who": "nia", "do": "pose", "pose": CLUTCH, "face": "teary", "at": 0, "keep": True}],
     shots=[shot(0, "nia", "close", "chest", -8, amount=0.2)])
t = "And you never even asked which."
beat(t, set="key_tower", place={"nia": [-3.4, 0.2, 140], "kai": [-8.0, -4.6, -10]}, wear={"nia": [PURPLE]}, props=[door((0, OPEN))], frames=[CAGE],
     do=[{"who": "kai", "do": "face", "face": "teary", "at": 0}, {"who": "kai", "do": "look", "nod": 18, "at": W(t, "asked")}],
     shots=[shot(0, "kai", "medium", "chest", 0, amount=0.35)])

# 20 ENDING: she stands beside the Locksmith and the door shuts on Kai
t = "In this town, you're either a hero or a villain."
beat(t, set="key_tower", place={"nia": [1.0, 1.8, 0], "locksmith": [6.0, 1.4, 0], "kai": [-8.0, -5.4, 0]},
     wear={"nia": [PURPLE], "locksmith": COAT}, frames=[CAGE],
     props=[door((0, OPEN), (W(t, "or", off=-0.1), OPEN), (W(t, "a", 2, off=0.12), SHUT))],
     do=[{"who": "nia", "do": "pose", "pose": "hips", "face": "smug", "at": 0, "keep": True}, {"who": "locksmith", "do": "face", "face": "grin", "at": 0},
         {"who": "locksmith", "do": "pose", "pose": "hips", "at": 0.1, "keep": True},
         {"who": "kai", "do": "face", "face": "shock", "at": 0}, {"who": "kai", "do": "walk", "to": [-8.0, -4.9], "at": W(t, "hero")},
         {"who": "kai", "do": "pose", "pose": BARS, "face": "terror", "at": W(t, "villain"), "keep": True}],
     sfx=[["metal_heavy", W(t, "a", 2, off=0.1), 1.0], ["thud", W(t, "a", 2, off=0.12), 0.7]],
     shots=[shot(0, ["nia", "locksmith"], "medium", "ground", 0, amount=0.2), shot(W(t, "hero", off=-0.05), "prop:cage", 0.55, "chest", 8, amount=0.3, kick=W(t, "a", 2, off=0.12))])

# 21 Kai behind the bars
t = "I spent so long protecting her, I never asked which one she was."
beat(t, set="key_tower", place={"kai": [-8.0, -4.9, 0], "nia": [-2.0, 3.4, 60]}, wear={"nia": [PURPLE]}, props=[door((0, SHUT))], frames=[CAGE],
     do=[{"who": "kai", "do": "pose", "pose": BARS, "face": "sad", "at": 0, "keep": True}, {"who": "kai", "do": "face", "face": "teary", "at": W(t, "never")},
         {"who": "kai", "do": "look", "nod": 20, "at": W(t, "which")}, {"who": "nia", "do": "face", "face": "smug", "at": 0},
         {"who": "nia", "do": "walk", "to": [4.0, 6.0], "at": W(t, "long")}],
     shots=[shot(0, "kai", "close", "chest", 0, amount=0.2), shot(W(t, "i", 2, off=-0.08), "prop:cage", 0.6, "chest", 0, move="pull", amount=0.35)],
     fade_out=1.0)

# 22 cut to black: a new key starts to glow
beat("", set="key_void", after=0.12, dur=1.4, fade_in=[0.15, 0.6], place={},
     props=[dict(prop="key_green", name="new key", pos=[0, 0, 1.0], scale=1.0, show=0.1, path=[[0, 0, 0, -50, 1.0, 0], [1.5, 0, 0, 20, 1.5, 0]])],
     frames=[{"name": "dark", "pos": [0, 0, 0.6], "size": [2.4, 1, 3.2]}],
     do=[{"do": "sfx", "name": "rise", "gain": 0.4, "at": 0.35}, {"do": "sfx", "name": "sparkle", "gain": 0.6, "at": 0.5}], life=[0, 0],
     shots=[shot(0, "prop:dark", 0.4, "chest", 0, amount=0.3)])

for b in beats:                                     # magic bursts: small fine sparks, never a white blob over a face
    for f in b.get("fireworks", []):
        f.update(spark=0.016, dur=0.7, n=34)

plan = dict(cast=dict(kai="kai", nia="nia", locksmith="locksmith", baker="lunchlady", postman="fogg", red="red", zoe="zoe", theo="theo"),
            belly=False, vo_gaps={}, vo_tail=1.5, beats=beats)
script = open(os.path.join(os.path.dirname(CLIP), "script.txt"), encoding="utf8").read().split()
assert " ".join(b["text"] for b in beats).split() == script, "the beats must be the script, word for word"
json.dump(plan, open(CLIP, "w", encoding="utf8"), indent=1)
print("wrote", CLIP, len(beats), "beats")
