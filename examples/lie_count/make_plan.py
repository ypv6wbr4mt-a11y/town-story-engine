import json, re, sys
import os
CLIP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "bounce", "clips", "lie_count", "plan.json")
RED = "#ef4444"; GREEN = "#22c55e"; YEL = "#facc15"


def W(text, word, n=1):
    """'wN' for the n-th occurrence of word (case/punctuation ignored) in the beat text."""
    ws = [re.sub(r"[^a-z0-9'-]", "", w.lower()) for w in text.split()]
    k = [i for i, w in enumerate(ws) if w == word.lower()]
    return "w%d" % k[n - 1]


beats = []


def beat(text, **kw):
    b = dict(text=text, **kw)
    beats.append(b)
    return b


# 0 HOOK: a kid's counter hits 100 and he is slammed into the ground on frame 1; numbers float over everyone
t = "In this town, you can see how many times someone lied to you."
beat(t, set="school_front",
     place={"jax": [3.2, -1, -20], "me": [-0.95, -0.5, 20], "kai": [-4.9, -1.8, 25], "lily": [6.6, -2.0, -25]},
     signs=[{"text": "100", "over": "jax", "color": RED, "show": 0, "hide": W(t, "how")},
            {"text": "7", "over": "kai", "show": W(t, "see")},
            {"text": "23", "over": "lily", "show": W(t, "many")}],
     do=[{"who": "jax", "do": "sink", "to": 2.6, "slam": True, "at": 0.05},
         {"who": "jax", "do": "face", "face": "scream", "at": 0},
         {"who": "me", "do": "shock", "at": "w2"},
         {"who": "jax", "do": "sink", "to": 7, "at": W(t, "how"), "dur": 0.4},
         {"who": "me", "do": "point", "xy": [-4.9, -1.8], "at": W(t, "times"), "face": "sus"}],
     sfx=[["boing", 0.0, 0.7]],
     life=[3, 0],
     shots=[{"at": 0, "on": "jax", "size": "medium", "height": "chest", "az": -15, "punch": 0.08},
            {"at": W(t, "you"), "on": ["me", "jax"], "size": "medium", "height": "chest", "az": 0},
            {"at": W(t, "times"), "on": ["kai", "me"], "size": "medium", "height": "chest", "az": 0}])

# 1 the consequence: hit 100 -> banished (a kid at 99 ticks to 100 and slams down through the floor)
t = "Hit one hundred, and they're banished forever."
beat(t, set="school_front",
     place={"ben": [0.5, -1, -10], "me": [-4.0, -0.5, 30]},
     signs=[{"text": "99", "over": "ben", "color": RED, "show": 0, "hide": W(t, "one")},
            {"text": "100", "over": "ben", "color": RED, "show": W(t, "one"), "hide": W(t, "banished")}],
     do=[{"who": "ben", "do": "face", "face": "worried", "at": 0},
         {"who": "ben", "do": "shock", "at": W(t, "hundred")},
         {"who": "ben", "do": "sink", "to": 7, "slam": True, "at": W(t, "banished"), "dur": 0.35},
         {"who": "me", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": W(t, "forever"), "keep": True}],
     life=[2, 0],
     shots=[{"at": 0, "on": "ben", "size": "medium", "height": "chest", "az": 0},
            {"at": W(t, "banished") + "-0.15", "on": ["ben", "me"], "size": "medium", "height": "chest", "az": -20,
             "pose_at": 0}])

# 2 teacher: two
t = "My teacher? Two."
beat(t, set="school_hall", place={"teacher": [0, 0.5, 0]},
     signs=[{"text": "2", "over": "teacher", "show": W(t, "two")}],
     do=[{"who": "teacher", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": 0, "keep": True},
         {"who": "teacher", "do": "nod", "at": W(t, "two")}],
     life=[3, 0],
     shots=[{"at": 0, "on": "teacher", "size": "medium", "height": "chest", "az": 15}])

# 3 the mayor: ninety-eight (two lies from banishment: nervous grin, sweating)
t = "The mayor? Ninety-eight."
beat(t, set="school_front", place={"mayor": [0, -1, 0]},
     signs=[{"text": "98", "over": "mayor", "color": RED, "show": W(t, "ninety-eight"), "size": 0.95, "z": 8.1}],
     do=[{"who": "mayor", "do": "wave", "at": 0, "face": "grin"},
         {"who": "mayor", "do": "face", "face": "worried", "at": W(t, "ninety-eight") + "+0.25"},
         {"who": "mayor", "do": "pose", "pose": "headscrub", "at": W(t, "ninety-eight") + "+0.3", "keep": True}],
     life=[3, 1],
     shots=[{"at": 0, "on": "mayor", "size": "medium", "height": "chest", "az": -15, "punch": W(t, "ninety-eight")}])

# 4 Nora: zero (green, sparkle, high five)
t = "My best friend Nora? Zero."
beat(t, set="school_hall", place={"nora": [2.3, 0.5, -30], "me": [-2.3, 0.5, 30]},
     signs=[{"text": "0", "over": "nora", "color": GREEN, "show": W(t, "zero"), "sfx": "sparkle", "size": 1.3}],
     do=[{"who": "nora", "do": "wave", "at": 0, "face": "joy"},
         {"who": "me", "do": "high_five", "to": "nora", "at": W(t, "zero")}],
     life=[0, 1],
     shots=[{"at": 0, "on": ["me", "nora"], "size": "medium", "height": "chest", "az": 0}])

# 5 the loophole, said like trivia (abstract baseplate explainer with a sign)
t = "But there's one weird rule. Lies to keep a surprise don't count."
beat(t, set="baseplate", place={"me": [0, 0, 0]},
     signs=[{"text": "SURPRISE LIES = 0", "pos": [0, -2, 7.0], "color": GREEN, "show": W(t, "surprise"), "size": 0.62}],
     do=[{"who": "me", "do": "pose", "pose": "arms_crossed", "face": "sus", "at": 0},
         {"who": "me", "do": "pose", "pose": "hips", "face": "grin", "at": W(t, "surprise"), "keep": True},
         {"who": "me", "do": "nod", "at": W(t, "count")}],
     life=[0, 0],
     shots=[{"at": 0, "on": "me", "size": "medium", "height": "chest", "az": -25, "pose_at": 0.4},
            {"at": W(t, "lies"), "on": "me", "size": "medium", "height": "chest", "az": 10}])

# 6 mom at 99, hiding something
t = "Today, my mom's number hit ninety-nine. She was hiding something."
beat(t, set="driveway", place={"mom": [2, 0.5, -20], "me": [-2.8, -0.3, 30]},
     signs=[{"text": "99", "over": "mom", "color": RED, "show": W(t, "ninety-nine"), "hide": W(t, "something")}],
     do=[{"who": "mom", "do": "hold", "item": "mailbag", "arm": "down", "at": 0},
         {"who": "me", "do": "shock", "at": W(t, "ninety-nine")},
         {"who": "mom", "do": "look", "turn": -35, "at": W(t, "hiding"), "face": "sus"},
         {"who": "mom", "do": "walk", "to": [9, -2], "at": W(t, "something")}],
     life=[0, 0],
     shots=[{"at": 0, "on": ["me", "mom"], "size": "medium", "height": "chest", "az": 0},
            {"at": W(t, "ninety-nine") + "-0.1", "on": ["me", "mom"], "size": "medium", "height": "chest", "az": -15,
             "punch": W(t, "ninety-nine")},
            {"at": W(t, "she"), "on": "mom", "size": "medium", "height": "chest", "az": -20, "follow": True}])

# 7 I followed her to the park; she whispers with Dad (I peek from behind a tree line)
t = "I followed her to the park. She was whispering with Dad."
beat(t, set="park", place={"me": [-12, 1, -90], "mom": [-4, 0.5, -90], "dad": [3.6, -2.4, 0]},
     do=[{"who": "mom", "do": "walk", "to": [2.0, 0.4], "at": 0},
         {"who": "me", "do": "scurry", "to": [-6, 2], "at": 0.1},
         {"who": "mom", "do": "turn", "yaw": -60, "at": W(t, "she")},
         {"who": "mom", "do": "look", "nod": 12, "turn": 10, "at": W(t, "whispering")},
         {"who": "dad", "do": "look", "nod": 14, "at": W(t, "whispering") + "+0.2"},
         {"who": "dad", "do": "face", "face": "grin", "at": W(t, "dad")},
         {"who": "me", "do": "face", "face": "sus", "at": W(t, "whispering")}],
     life=[0, 2],
     shots=[{"at": 0, "on": ["mom", "me"], "size": "medium", "height": "chest", "az": 30, "follow": True},
            {"at": W(t, "she"), "on": ["mom", "dad"], "size": "medium", "height": "chest", "az": -10, "pose_at": W(t, "whispering")},
            {"at": W(t, "dad"), "on": "me", "size": "close", "height": "chest", "az": 20}])

# 8 the confrontation: "Nothing, sweetie." -> 100
t = "Mom, are you hiding something? Nothing, sweetie. One hundred. I screamed."
beat(t, set="park", place={"me": [-2.0, 0.6, 35], "mom": [2.0, 0.5, -35], "dad": [6.5, -1.5, -40]},
     signs=[{"text": "99", "over": "mom", "color": RED, "show": 0, "hide": W(t, "one")},
            {"text": "100", "over": "mom", "color": RED, "show": W(t, "one"), "size": 1.3, "sfx": "rise"}],
     do=[{"who": "me", "do": "point", "xy": [2.0, 0.5], "at": 0, "face": "angry"},
         {"who": "mom", "do": "face", "face": "grin", "at": W(t, "nothing")},
         {"who": "mom", "do": "nod", "at": W(t, "sweetie")},
         {"who": "me", "do": "pose", "pose": "hands_on_head", "face": "scream", "at": W(t, "screamed") + "-0.1",
          "keep": True}],
     life=[0, 0],
     shots=[{"at": 0, "on": ["me", "mom"], "size": "medium", "height": "chest", "az": -30, "pose_at": "w1"},
            {"at": W(t, "nothing"), "on": "mom", "size": "medium", "height": "chest", "az": -25},
            {"at": W(t, "one") + "-0.05", "on": ["mom", "me"], "size": "medium", "height": "chest", "az": 30,
             "punch": W(t, "one")},
            {"at": W(t, "i"), "on": "me", "size": "close", "height": "chest", "az": 10, "punch": W(t, "screamed")}])

# 9 the whole park jumps out: surprise! happy birthday!
t = "Then the whole park jumped out. Surprise! Happy birthday!"
beat(t, set="park", place={"me": [0, 0.5, 0], "mom": [3.9, 0.3, -30], "dad": [-3.9, 0.3, 30],
                           "nora": [-14, -1, 60], "teacher": [14, -1, -60]},
     signs=[{"text": "HAPPY BIRTHDAY!", "pos": [0, -1.5, 8.0], "color": YEL, "show": W(t, "happy"), "size": 0.68,
             "sfx": "sparkle"}],
     followers=[{"leader": "me", "n": 12, "cols": 4, "gap": 3.9, "back": 5.5, "row": 3.6,
                 "appear": W(t, "jumped"), "appear_step": 0.02}],
     do=[{"who": "nora", "do": "jump", "dx": 6, "dy": 1.5, "height": 3, "at": W(t, "jumped")},
         {"who": "teacher", "do": "jump", "dx": -6, "dy": 1.5, "height": 3, "at": W(t, "jumped") + "+0.05"},
         {"who": "me", "do": "shock", "at": W(t, "out")},
         {"who": "mom", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "surprise"), "keep": True},
         {"who": "dad", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "surprise"), "keep": True},
         {"who": "nora", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "surprise") + "+0.1"},
         {"who": "me", "do": "face", "face": "joy", "at": W(t, "happy")}],
     life=[0, 0],
     shots=[{"at": 0, "on": "me", "size": "medium", "height": "chest", "az": 0},
            {"at": W(t, "jumped") + "-0.1", "on": "me", "size": "medium", "height": "chest", "az": -12},
            {"at": W(t, "happy"), "on": "me", "size": "medium", "height": "chest", "az": 15}])

# 10 her number drops back to 99
t = "Her number dropped back to ninety-nine."
beat(t, set="park", place={"mom": [0, 0.5, 0], "me": [-5.5, 1.0, 30]},
     signs=[{"text": "100", "over": "mom", "color": RED, "show": 0, "hide": W(t, "dropped")},
            {"text": "99", "over": "mom", "color": RED, "show": W(t, "dropped") + "+0.1", "sfx": "ding"}],
     do=[{"who": "mom", "do": "face", "face": "joy", "at": 0},
         {"who": "me", "do": "face", "face": "happy", "at": W(t, "ninety-nine")}],
     life=[0, 2],
     shots=[{"at": 0, "on": "mom", "size": "medium", "height": "chest", "az": -10}])

# 11 the button: she loves my singing -> 100
t = "Then she said she loved my singing. One hundred."
beat(t, set="park", place={"mom": [1.65, 0.5, -20], "me": [-1.65, 0.5, 20]},
     signs=[{"text": "99", "over": "mom", "color": RED, "show": 0, "hide": W(t, "one")},
            {"text": "100", "over": "mom", "color": RED, "show": W(t, "one"), "size": 1.3, "sfx": "rise"}],
     do=[{"who": "mom", "do": "hug", "to": "me", "at": W(t, "she", 2)},
         {"who": "mom", "do": "face", "face": "love", "at": W(t, "loved")},
         {"who": "me", "do": "face", "face": "blank", "at": W(t, "one")},
         {"who": "mom", "do": "face", "face": "worried", "at": W(t, "hundred")}],
     life=[0, 2],
     shots=[{"at": 0, "on": ["me", "mom"], "size": "medium", "height": "chest", "az": -20},
            {"at": W(t, "she", 2), "on": ["mom", "me"], "size": "medium", "height": "chest", "az": -60, "pose_at": W(t, "loved")},
            {"at": W(t, "one") + "-0.05", "on": "mom", "size": "medium", "height": "chest", "az": -35,
             "pose_at": W(t, "one"), "punch": W(t, "one")}])

plan = {"cast": {"me": "red", "jax": "jax", "kai": "kai", "lily": "lily", "ben": "ben", "teacher": "teacher",
                 "mayor": "mayor", "nora": "nora", "mom": "mom", "dad": "dad"},
        "beats": beats}
json.dump(plan, open(CLIP, "w"), indent=1)
print(len(beats), "beats")
