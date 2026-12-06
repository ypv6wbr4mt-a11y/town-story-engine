"""Writes bounce/clips/shrinking_coins/plan.json ("The Case of the Shrinking Coins"). Run: python examples/shrinking_coins/make_plan.py

Sets: main_street (Pennyworth: bakery, bank, town hall), park, bedroom, bank_inside. Cast: the Banker = mayor
(purple vest, top hat) and banker_plain at the end; Mina = tess; Theo = theo.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "shrinking_coins", "plan.json")
GOLD, RED, GREEN, WHITE = "#facc15", "#ef4444", "#22c55e", "#ffffff"


def W(text, word, n=1, off=None):
    """'wN' for the n-th occurrence of word (case/punctuation ignored) in the beat text (+ optional offset)."""
    ws = [re.sub(r"[^a-z0-9'-]", "", w.lower()) for w in text.split()]
    word = re.sub(r"[^a-z0-9'-]", "", word.lower())
    k = [i for i, w in enumerate(ws) if w == word]
    s = "w%d" % k[n - 1]
    if off:
        s += ("+%g" % off) if off > 0 else ("%g" % off)
    return s


beats = []


def beat(text, **kw):
    beats.append(dict(text=text, **kw))


def shot(at, on, size="medium", height="chest", az=0, **kw):
    return dict(at=at, on=on, size=size, height=height, az=az, **kw)


# 0 HOOK: a kid boots a trash can across the sidewalk and coins rain down on him (paid for being bad)
t = "In this town everyone gets paid for doing something bad."
beat(t, set="main_street",
     place={"jax": [-8.5, 1.0, -90], "kai": [7.5, -3.2, 30]},
     props=[{"prop": "trash_can", "name": "trash can", "pos": [2.6, 0.8, 0],
             "path": [[0, 2.6, 0.8, 0, 0, 0], [0.62, 2.6, 0.8, 0, 0, 0], [0.9, 6.0, 0.4, 70, 1.6, -60],
                      [1.15, 8.6, -0.2, 140, 0.4, -90], [1.5, 10.2, -0.6, 170, 0.0, -90]]},
            {"prop": "coin_burst", "name": "coins", "pos": [0.9, 1.0, 9.0], "show": W(t, "paid", off=-0.15),
             "path": [[W(t, "paid", off=-0.15), 0.9, 1.0, 0, 9.0, 0], [W(t, "paid", off=0.3), 0.9, 1.0, 40, -3.6, 0]]},
            {"prop": "coin_pile", "name": "coin pile", "pos": [1.8, 2.4, 0], "show": W(t, "paid", off=0.25)}],
     do=[{"who": "jax", "do": "run", "to": [1.0, 1.0], "at": 0},
         {"who": "jax", "do": "face", "face": "evil", "at": 0},
         {"who": "kai", "do": "shock", "at": W(t, "everyone")},
         {"who": "jax", "do": "turn", "yaw": 0, "at": W(t, "everyone")},
         {"who": "jax", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "paid"), "keep": True},
         {"who": "jax", "do": "hop", "at": W(t, "something")}],
     signs=[{"text": "+10", "over": "jax", "color": GOLD, "show": W(t, "paid"), "sfx": "coins", "size": 1.2}],
     sfx=[["whoosh", 0.0, 0.6], ["metal_heavy", 0.62, 0.8], ["coins", W(t, "paid"), 0.9]],
     life=[3, 1],
     shots=[shot(0, "jax", "medium", "chest", 35, follow=True, amount=0.5),
            shot(0.6, "prop:trash can", "medium", "ground", 0, punch=0.08),
            shot(W(t, "paid", off=-0.2), "jax", "medium", "chest", 10, punch=W(t, "paid"))])

# 1 cutting the bakery line: +5
t = "Skip the line at the bakery? Five coins."
beat(t, set="main_street",
     place={"grandma": [-19.6, -4.2, 55], "ben": [-16.0, -3.8, 60], "lily": [-12.4, -4.0, 55],
            "zoe": [-8.8, -3.8, 60], "dex": [-12.5, 2.4, 90]},
     do=[{"who": "dex", "do": "scurry", "to": [-23.6, -1.8], "at": 0},
         {"who": "dex", "do": "turn", "yaw": 15, "at": W(t, "bakery", off=-0.2)},
         {"who": "dex", "do": "face", "face": "smug", "at": W(t, "bakery")},
         {"who": "grandma", "do": "shock", "at": W(t, "at")},
         {"who": "ben", "do": "face", "face": "angry", "at": W(t, "the", 2)},
         {"who": "lily", "do": "pose", "pose": "hips", "face": "angry", "at": W(t, "bakery")},
         {"who": "dex", "do": "hold", "item": "coin", "at": W(t, "five")},
         {"who": "dex", "do": "pose", "pose": "wave", "face": "joy", "at": W(t, "five", off=0.05), "keep": True}],
     signs=[{"text": "+5", "over": "dex", "color": GOLD, "show": W(t, "five"), "sfx": "coins", "size": 1.2}],
     life=[2, 0],
     shots=[shot(0, "dex", "medium", "chest", -45, follow=True),
            shot(W(t, "bakery", off=-0.15), "dex", "medium", "high", -30),
            shot(W(t, "five", off=-0.1), ["dex", "grandma"], "medium", "chest", 0, punch=W(t, "five"))])

# 2 the mustache on the park statue: +25
t = "Paint a mustache on the park statue? Twenty-five."
beat(t, set="park",
     place={"milo": [2.3, -4.6, 75]},
     props=[{"prop": "statue", "name": "statue", "pos": [0.0, -6.0, 0], "scale": 0.72, "hide": W(t, "mustache", off=0.2)},
            {"prop": "statue_mustache", "name": "mustache statue", "pos": [0.0, -6.0, 0], "scale": 0.72,
             "show": W(t, "mustache", off=0.2)}],
     do=[{"who": "milo", "do": "hold", "item": "paintbrush", "at": 0},
         {"who": "milo", "do": "pose", "pose": "wave", "face": "evil", "at": 0.05, "keep": True},
         {"who": "milo", "do": "loop", "kind": "scrub", "at": W(t, "a"), "until": W(t, "mustache", off=0.25)},
         {"who": "milo", "do": "turn", "yaw": 20, "at": W(t, "statue")},
         {"who": "milo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "twenty-five"), "keep": True}],
     signs=[{"text": "+25", "over": "milo", "color": GOLD, "show": W(t, "twenty-five"), "sfx": "coins", "size": 1.3}],
     sfx=[["ui_scratch", W(t, "a"), 0.5]],
     life=[2, 1],
     shots=[shot(0, ["milo", "prop:statue"], "medium", "chest", -55),
            shot(W(t, "park", off=-0.1), "prop:mustache statue", "medium", "chest", 0, punch=0.06),
            shot(W(t, "twenty-five", off=-0.05), "milo", "medium", "chest", -15)])

# 3 the Banker rolls his coin cart down Main Street handing out coins
t = ("Every morning, the Banker, a smiling man in a shiny purple vest, rolled his cart down Main Street handing out "
     "coins.")
beat(t, set="main_street",
     place={"banker": [-13.0, 2.2, -90], "kai": [15.6, -0.6, 60], "lily": [19.8, -1.6, 45], "ben": [23.6, -0.8, 35]},
     props=[{"prop": "coin_cart", "name": "cart", "trail": "banker", "ahead": -4.2, "yaw": 180}],
     do=[{"who": "banker", "do": "walk", "to": [13.0, 2.2], "at": 0},
         {"who": "banker", "do": "give", "to": "kai", "item": "coin", "at": W(t, "handing")},
         {"who": "banker", "do": "face", "face": "grin", "at": W(t, "smiling")},
         {"who": "kai", "do": "wave", "at": W(t, "banker")},
         {"who": "kai", "do": "face", "face": "joy", "at": W(t, "handing")},
         {"who": "lily", "do": "hold", "item": "coin", "at": W(t, "out")},
         {"who": "lily", "do": "hop", "at": W(t, "out", off=0.05)},
         {"who": "ben", "do": "wave", "at": W(t, "street")}],
     sfx=[["coins", W(t, "handing"), 0.6], ["coins", W(t, "coins"), 0.6]],
     life=[0, 2],
     shots=[shot(0, "banker", "medium", "chest", 30, follow=True),
            shot(W(t, "shiny", off=-0.2), "banker", "close", "chest", 15, follow=True),
            shot(W(t, "rolled", off=-0.1), "banker", "medium", "chest", 60, follow=True),
            shot(W(t, "handing", off=-0.1), "banker", "medium", "chest", -10)],
     contacts=[["banker", "kai", W(t, "handing", off=-0.8), W(t, "coins", off=0.5)]])

# 4 "Excellent mischief, Pennyworth!" outside the town hall
t = "\"Excellent mischief, Pennyworth!\" he'd sing."
beat(t, set="main_street",
     place={"banker": [22.0, 0.4, 0], "kai": [16.8, -1.2, 30], "lily": [27.4, -1.4, -30], "dex": [31.6, 2.0, -45]},
     props=[{"prop": "coin_cart", "name": "cart", "pos": [10.5, 2.0, 0], "yaw": -70}],
     do=[{"who": "banker", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0, "keep": True},
         {"who": "kai", "do": "hop", "at": W(t, "pennyworth!\"")},
         {"who": "lily", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "pennyworth!\""), "keep": True},
         {"who": "dex", "do": "hop", "at": W(t, "he'd")},
         {"who": "banker", "do": "nod", "at": W(t, "sing")}],
     sfx=[["sparkle", W(t, "pennyworth!\""), 0.5]],
     life=[2, 1],
     shots=[shot(0, "banker", "medium", "ground", 0, punch=0.08),
            shot(W(t, "pennyworth!\"", off=-0.05), ["banker", "kai", "lily"], "wide", "chest", 5)])

# 5 everyone loved him, except Mina (11, loves numbers)
t = "Everyone loved him, except Mina, age eleven, who loved numbers more."
beat(t, set="main_street",
     place={"kai": [-5.0, -2.4, -20], "lily": [0.8, -3.0, -10], "ben": [-9.6, -1.8, -30],
            "banker": [-12.5, 2.2, 20], "mina": [5.5, 1.0, -20]},
     props=[{"prop": "coin_cart", "name": "cart", "pos": [-16.6, 2.6, 0], "yaw": 20}],
     do=[{"who": "kai", "do": "wave", "at": 0, "face": "joy"},
         {"who": "lily", "do": "pose", "pose": "both_arms_up", "face": "love", "at": 0.1, "keep": True},
         {"who": "ben", "do": "wave", "at": 0.25, "face": "joy"},
         {"who": "banker", "do": "wave", "at": W(t, "him"), "face": "grin"},
         {"who": "mina", "do": "hold", "item": "homework", "at": 0},
         {"who": "mina", "do": "face", "face": "sus", "at": W(t, "except")},
         {"who": "mina", "do": "look", "turn": -15, "nod": 8, "at": W(t, "numbers")}],
     signs=[{"text": "11", "over": "mina", "color": WHITE, "show": W(t, "eleven"), "hide": W(t, "who"), "size": 1.0},
            {"text": "1+1=2", "over": "mina", "color": GOLD, "show": W(t, "numbers"), "size": 0.8, "sfx": "pop"}],
     life=[2, 1],
     shots=[shot(0, ["kai", "lily", "banker"], "wide", "chest", 15),
            shot(W(t, "except", off=-0.1), "mina", "medium", "chest", -10, punch=W(t, "mina")),
            shot(W(t, "who", off=-0.05), "mina", "close", "chest", 10)])

# 6 One Tuesday: she circles something in her notebook (bedroom desk)
t = "One Tuesday, she circled something in her notebook."
beat(t, set="dining_room",
     place={"mina": [-4.0, -10.0, 0]},
     props=[{"prop": "homework", "name": "notebook", "on": "dining_table", "x": -4.0, "y": -7.4}],
     do=[{"who": "mina", "do": "sit", "on": "chair2", "at": 0},
         {"who": "mina", "do": "face", "face": "sus", "at": 0},
         {"who": "mina", "do": "draw", "at": W(t, "circled", off=-0.1), "until": W(t, "notebook")},
         {"who": "mina", "do": "face", "face": "shock", "at": W(t, "notebook")}],
     signs=[{"text": "40?", "pos": [-4.0, -7.0, 7.6], "color": RED, "show": W(t, "something"), "size": 0.7}],
     life=[0, 0],
     shots=[shot(0, "mina", "medium", "high", 0),
            shot(W(t, "something", off=-0.05), ["mina", "prop:notebook"], "medium", "high", 20)])

# 7 the stink bomb in the town hall used to pay 50; now 40
t = "The stink bomb in the town hall used to pay 50 coins. Now it paid 40."
beat(t, set="main_street",
     place={"kai": [19.0, 2.2, 25], "principal": [24.5, -4.4, -20], "teacher": [29.2, -4.0, 10]},
     props=[{"prop": "stink_bomb", "name": "stink bomb", "pos": [20.0, 1.0, 4.0], "show": W(t, "bomb", off=0.3),
             "hide": W(t, "hall", off=0.05),
             "path": [[W(t, "bomb", off=0.3), 19.6, 1.4, 0, 4.2, 0], [W(t, "hall"), 23.6, -5.0, 0, 2.5, 180]]},
            {"prop": "stink_cloud", "name": "stink cloud", "pos": [24.0, -3.6, 0], "show": W(t, "hall"),
             "path": [[W(t, "hall"), 24.0, -3.6, 0, 0.0, 0, 0.3], [W(t, "used"), 24.0, -3.2, 0, 0.0, 0, 1.0],
                      [W(t, "coins"), 23.6, -3.0, 10, 0.2, 0, 1.15]]}],
     do=[{"who": "kai", "do": "hold", "item": "stink_bomb", "at": 0, "until": W(t, "bomb", off=0.3)},
         {"who": "kai", "do": "face", "face": "evil", "at": 0},
         {"who": "kai", "do": "pose", "pose": "wave", "at": W(t, "bomb", off=0.15)},
         {"who": "principal", "do": "pose", "pose": "cover", "face": "pain", "at": W(t, "town")},
         {"who": "principal", "do": "run", "to": [12.0, -1.5], "at": W(t, "used")},
         {"who": "teacher", "do": "pose", "pose": "hands_on_face", "face": "sob", "at": W(t, "hall")},
         {"who": "teacher", "do": "run", "to": [33.0, 4.0], "at": W(t, "to")},
         {"who": "kai", "do": "turn", "yaw": 0, "at": W(t, "50")},
         {"who": "kai", "do": "face", "face": "joy", "at": W(t, "50")},
         {"who": "kai", "do": "shock", "at": W(t, "40")}],
     signs=[{"text": "50", "over": "kai", "color": GOLD, "show": W(t, "50"), "hide": W(t, "now"), "size": 1.2,
             "sfx": "coins"},
            {"text": "40", "over": "kai", "color": RED, "show": W(t, "40"), "size": 1.4, "sfx": "fall"}],
     sfx=[["whoosh", W(t, "bomb", off=0.3), 0.4], ["plate", W(t, "hall"), 0.6]],
     life=[2, 0],
     shots=[shot(0, "kai", "medium", "chest", 25),
            shot(W(t, "town", off=-0.1), "prop:stink cloud", "medium", "chest", 0),
            shot(W(t, "pay", off=-0.15), "kai", "medium", "chest", 0),
            shot(W(t, "paid", off=-0.1), "kai", "close", "chest", 10, punch=W(t, "40"))])

# 8 "Money doesn't just vanish," she tells Theo (who is munching a jelly donut)
t = "\"Money doesn't just vanish,\" she told her best friend Theo. \"It goes somewhere.\""
beat(t, set="park",
     place={"mina": [-1.8, 0.4, 30], "theo": [1.8, 0.4, -30]},
     do=[{"who": "mina", "do": "hold", "item": "homework", "at": 0},
         {"who": "mina", "do": "face", "face": "sus", "at": 0},
         {"who": "theo", "do": "hold", "item": "donut", "at": 0},
         {"who": "theo", "do": "eat", "item": "donut", "at": 0.1, "until": W(t, "theo")},
         {"who": "theo", "do": "face", "face": "worried", "at": W(t, "theo")},
         {"who": "mina", "do": "point", "xy": [-30, -30], "at": W(t, "goes"), "face": "angry"}],
     signs=[{"text": "-10?", "over": "mina", "color": RED, "show": W(t, "vanish"), "size": 1.0, "sfx": "fall"}],
     life=[2, 1],
     shots=[shot(0, "mina", "medium", "chest", -10),
            shot(W(t, "she", off=-0.05), ["theo", "mina"], "medium", "chest", 5),
            shot(W(t, "\"it", off=-0.05), "mina", "close", "chest", 10, punch=W(t, "somewhere"))])

# 9 that night she creeps to the bank and peeks through the glowing window
t = "That night, she crept to the bank and peeked through a window."
beat(t, set="main_street", look="night",
     place={"mina": [-22.0, -1.0, -110]},
     do=[{"who": "mina", "do": "scurry", "to": [-10.6, -4.9], "at": 0.1},
         {"who": "mina", "do": "face", "face": "sus", "at": 0},
         {"who": "mina", "do": "turn", "yaw": -60, "at": W(t, "peeked", off=-0.15)},
         {"who": "mina", "do": "pose", "pose": {"torso.roll": -14, "torso.twist": -20, "head.turn": -35},
          "at": W(t, "peeked"), "keep": True},
         {"who": "mina", "do": "face", "face": "shock", "at": W(t, "window")}],
     life=[0, 0],
     shots=[shot(0, "mina", "medium", "chest", 30, follow=True),
            shot(W(t, "bank", off=-0.1), "mina", "close", "chest", 20, follow=True),
            shot(W(t, "peeked", off=0.05), "mina", "medium", "chest", 0)])

# 10 inside: the Banker chuckles over the giant ledger
t = "The Banker was chuckling over a giant ledger. \"Every bad deed pays me in the end,\" he said."
beat(t, set="bank_inside",
     place={"banker": [-3.0, -7.6, 0]},
     props=[{"prop": "ledger_open", "name": "giant ledger", "on": "bank_desk", "x": -3.2, "y": -5.0},
            {"prop": "coin_pile", "name": "coins", "on": "bank_desk", "x": 0.2, "y": -5.2}],
     do=[{"who": "banker", "do": "face", "face": "evil", "at": 0},
         {"who": "banker", "do": "nod", "at": W(t, "chuckling")},
         {"who": "banker", "do": "nod", "at": W(t, "giant")},
         {"who": "banker", "do": "pose", "pose": "scrub", "face": "evil", "at": W(t, "\"every"), "keep": True},
         {"who": "banker", "do": "pose", "pose": "hips", "face": "smug", "at": W(t, "he"), "keep": True}],
     sfx=[["coins", W(t, "pays"), 0.4]],
     life=[0, 0],
     shots=[shot(0, ["banker", "prop:giant ledger"], "medium", "chest", 15),
            shot(W(t, "\"every", off=-0.05), "banker", "close", "high", -10),
            shot(W(t, "end", off=-0.1), "banker", "medium", "high", 25, punch=W(t, "he"))])

# 11 Mina gasps; a floorboard squeaks
t = "Mina gasped. A floorboard squeaked."
beat(t, set="bank_inside",
     place={"mina": [-11.0, 2.0, -50], "banker": [-3.0, -7.6, 0]},
     props=[{"prop": "ledger_open", "name": "giant ledger", "on": "bank_desk", "x": -3.2, "y": -5.0},
            {"prop": "coin_pile", "name": "coins", "on": "bank_desk", "x": 0.2, "y": -5.2}],
     do=[{"who": "mina", "do": "shock", "at": 0},
         {"who": "mina", "do": "pose", "pose": "hands_on_head", "face": "terror", "at": W(t, "gasped"), "keep": True},
         {"who": "banker", "do": "pose", "pose": "hips", "face": "smug", "at": 0, "keep": True},
         {"who": "mina", "do": "face", "face": "scream", "at": W(t, "squeaked")}],
     sfx=[["squeak", W(t, "floorboard"), 1.0]],
     life=[0, 0],
     shots=[shot(0, "mina", "medium", "chest", 0, punch=0.1),
            shot(W(t, "floorboard", off=-0.05), "mina", "medium", "ground", 25)])

# 12 the Banker spins round: Theo is standing right beside him
t = "The Banker spun around, and Theo was standing right beside him."
beat(t, set="bank_inside",
     place={"banker": [-2.6, -1.4, -70], "theo": [1.4, -1.8, -20], "mina": [-11.0, 2.0, -50]},
     props=[{"prop": "ledger_open", "name": "giant ledger", "on": "bank_desk", "x": -3.2, "y": -5.0}],
     do=[{"who": "banker", "do": "turn", "yaw": 40, "at": W(t, "spun", off=-0.05)},
         {"who": "banker", "do": "face", "face": "angry", "at": W(t, "around")},
         {"who": "theo", "do": "hold", "item": "donut_box", "at": 0},
         {"who": "theo", "do": "face", "face": "worried", "at": 0},
         {"who": "mina", "do": "shock", "at": W(t, "theo", off=0.05)},
         {"who": "mina", "do": "face", "face": "terror", "at": W(t, "theo", off=0.05)}],
     sfx=[["whoosh", W(t, "spun"), 0.5]],
     life=[0, 0],
     shots=[shot(0, "banker", "medium", "chest", 50),
            shot(W(t, "theo", off=-0.1), ["theo", "banker"], "medium", "chest", 0, punch=W(t, "theo")),
            shot(W(t, "beside", off=-0.05), "mina", "close", "chest", 0)])

# 13 "He promised me free jelly donuts," Theo whispers
t = "\"He promised me free jelly donuts,\" Theo whispered. \"I didn't think it would hurt anyone.\""
beat(t, set="bank_inside",
     place={"theo": [1.0, -2.0, -30], "banker": [-3.0, -7.6, 20], "mina": [-2.8, 0.8, -55]},
     props=[{"prop": "ledger_open", "name": "giant ledger", "on": "bank_desk", "x": -3.2, "y": -5.0}],
     do=[{"who": "theo", "do": "hold", "item": "donut_box", "at": 0},
         {"who": "theo", "do": "face", "face": "teary", "at": 0},
         {"who": "theo", "do": "look", "nod": 18, "at": W(t, "whispered")},
         {"who": "banker", "do": "face", "face": "smug", "at": 0},
         {"who": "mina", "do": "face", "face": "sad", "at": W(t, "\"i")},
         {"who": "theo", "do": "face", "face": "sob", "at": W(t, "hurt")}],
     life=[0, 0],
     shots=[shot(0, "theo", "medium", "chest", -10),
            shot(W(t, "donuts,\"", off=-0.1), "theo", "medium", "chest", 15),
            shot(W(t, "\"i", off=-0.05), ["theo", "mina"], "medium", "chest", -20)])

# 14 "It's hurting everyone!" - the Banker backs away into his open vault
t = "\"It's hurting everyone!\" Mina said. \"We don't trust each other anymore!\""
beat(t, set="bank_inside",
     place={"mina": [-3.6, 0.6, -40], "theo": [1.6, -1.8, -20], "banker": [9.4, -8.2, 10]},
     props=[{"prop": "vault_door", "name": "vault", "pos": [4.0, -11.6, 0], "yaw": 100},
            {"prop": "vault_lever", "name": "lever", "pos": [11.9, -8.0, 2.6]},
            {"pos": [11.9, -8.0, 0], "size": [0.9, 0.9, 2.6], "color": "#4b5563"}],
     do=[{"who": "mina", "do": "point", "xy": [9.4, -8.2], "at": 0, "face": "furious"},
         {"who": "banker", "do": "face", "face": "worried", "at": W(t, "mina")},
         {"who": "banker", "do": "backwards", "dist": 6.5, "dur": 1.2, "at": W(t, "\"we")},
         {"who": "theo", "do": "face", "face": "sad", "at": 0},
         {"who": "mina", "do": "pose", "pose": "hips", "face": "angry", "at": W(t, "\"we"), "keep": True}],
     life=[0, 0],
     shots=[shot(0, "mina", "medium", "chest", -15, punch=0.08),
            shot(W(t, "\"we", off=-0.05), ["banker", "prop:vault"], "wide", "chest", -30),
            shot(W(t, "other", off=-0.05), "mina", "close", "chest", 10)])

# 15 Theo's face falls; he yanks the vault lever and the door slams on the Banker
t = ("Theo's face fell. Then he grabbed the vault lever and slammed the door shut with the Banker inside.")
beat(t, set="bank_inside",
     place={"theo": [13.6, -8.6, 15], "banker": [9.4, -14.7, 0], "mina": [-2.0, 0.6, -40]},
     not_shown={"fell": "'his face fell' means he looks sad (sad face and a hung head), not a fall"},
     props=[{"prop": "vault_door", "name": "vault door", "pos": [4.0, -11.6, 0], "yaw": 100,
             "path": [[0, 4.0, -11.6, 100, 0, 0], [W(t, "slammed"), 4.0, -11.6, 100, 0, 0],
                      [W(t, "slammed", off=0.3), 4.0, -11.6, 0, 0, 0]]},
            {"prop": "vault_lever", "name": "vault lever", "pos": [11.9, -8.0, 2.6],
             "path": [[0, 11.9, -8.0, 0, 2.6, 0], [W(t, "lever"), 11.9, -8.0, 0, 2.6, 0],
                      [W(t, "lever", off=0.2), 11.9, -8.0, 0, 2.6, -70]]},
            {"pos": [11.9, -8.0, 0], "size": [0.9, 0.9, 2.6], "color": "#4b5563"}],
     do=[{"who": "theo", "do": "face", "face": "sad", "at": 0},
         {"who": "theo", "do": "look", "nod": 25, "at": W(t, "face")},
         {"who": "theo", "do": "face", "face": "angry", "at": W(t, "then")},
         {"who": "theo", "do": "look", "turn": 35, "at": W(t, "then")},
         {"who": "theo", "do": "pose", "pose": {"rarm.raise": 75, "rarm.swing": 20, "torso.roll": -6},
          "at": W(t, "grabbed")},
         {"who": "theo", "do": "pose", "pose": {"rarm.raise": 20, "rarm.swing": 25, "torso.roll": 6, "torso.pitch": 8},
          "at": W(t, "lever"), "keep": True},
         {"who": "banker", "do": "face", "face": "terror", "at": 0},
         {"who": "banker", "do": "pose", "pose": "hands_on_head", "at": W(t, "door"), "keep": True},
         {"who": "mina", "do": "shock", "at": W(t, "slammed")}],
     sfx=[["metal", W(t, "lever"), 0.6], ["metal_heavy", W(t, "slammed", off=0.3), 1.0]],
     life=[0, 0],
     shots=[shot(0, "theo", "close", "chest", 0),
            shot(W(t, "then", off=-0.05), ["theo", "prop:vault lever"], "medium", "chest", 15),
            shot(W(t, "and", off=-0.05), ["banker", "prop:vault door"], "wide", "chest", 0),
            shot(W(t, "shut", off=-0.05), "prop:vault door", "medium", "chest", 0, punch=W(t, "shut")),
            shot(W(t, "banker", off=-0.1), "theo", "medium", "chest", -20)])

# 16 by morning the whole town gathers; Mina holds up the ledger
t = ("By morning, the whole town gathered as Mina held up the ledger. \"He took a cut of every coin. He wanted us to "
     "be bad.\"")
beat(t, set="main_street",
     place={"mina": [24.0, -1.8, 0], "theo": [19.6, -1.4, 15],
            "kai": [13.5, -0.5, -60], "lily": [15.5, 3.5, -50], "grandma": [11.5, 3.0, -55], "ben": [16.0, -3.6, -70],
            "zoe": [33.0, 1.8, 60], "dex": [34.5, -4.6, 40], "milo": [36.0, -1.0, 60], "jax": [31.0, -2.0, 70]},
     do=[{"who": "mina", "do": "hold", "item": "ledger", "at": 0},
         {"who": "mina", "do": "pose", "pose": "wave", "face": "angry", "at": W(t, "held", off=0.1), "keep": True},
         {"who": "theo", "do": "nod", "at": W(t, "\"he")},
         {"who": "grandma", "do": "shock", "at": W(t, "cut")},
         {"who": "jax", "do": "shock", "at": W(t, "cut")},
         {"who": "kai", "do": "face", "face": "shock", "at": W(t, "cut")},
         {"who": "zoe", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": W(t, "every"), "keep": True},
         {"who": "jax", "do": "face", "face": "angry", "at": W(t, "wanted")},
         {"who": "ben", "do": "pose", "pose": "arms_crossed", "face": "angry", "at": W(t, "wanted"), "keep": True}],
     props=[{"prop": "coin_pile", "name": "coins", "pos": [26.6, -3.6, 0]}],
     life=[0, 3],
     shots=[shot(0, ["mina", "kai", "zoe"], "wide", "high", 0),
            shot(W(t, "mina", off=-0.1), "mina", "medium", "chest", -10, punch=W(t, "up")),
            shot(W(t, "cut", off=-0.15), ["zoe", "jax"], "medium", "chest", 0),
            shot(W(t, "wanted", off=-0.1), "mina", "close", "chest", 10)])

# 17 Pennyworth votes on a new rule: coins for helping
t = "Pennyworth voted on a new rule: coins would now be paid for helping,"
beat(t, set="main_street",
     place={"kai": [15.2, 0.6, -25], "lily": [19.4, 0.2, -10], "grandma": [23.6, 0.6, 0], "ben": [27.8, 0.2, 10],
            "zoe": [32.0, 0.8, 25], "mina": [21.5, -4.4, 0]},
     do=[{"who": "lily", "do": "pose", "pose": "wave", "face": "happy", "at": W(t, "voted"), "keep": True},
         {"who": "kai", "do": "pose", "pose": "wave", "face": "happy", "at": W(t, "voted", off=0.08), "keep": True},
         {"who": "grandma", "do": "pose", "pose": "wave", "face": "happy", "at": W(t, "voted", off=0.16), "keep": True},
         {"who": "ben", "do": "pose", "pose": "wave", "face": "happy", "at": W(t, "voted", off=0.24), "keep": True},
         {"who": "zoe", "do": "pose", "pose": "wave", "face": "happy", "at": W(t, "voted", off=0.32), "keep": True},
         {"who": "mina", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "helping"), "keep": True}],
     signs=[{"text": "NEW RULE", "pos": [23.5, -3.6, 9.0], "color": WHITE, "show": W(t, "new"), "size": 1.0},
            {"text": "HELPING = COINS", "pos": [23.5, -3.6, 7.6], "color": GREEN, "show": W(t, "helping"),
             "size": 0.9, "sfx": "sparkle"}],
     life=[0, 2],
     shots=[shot(0, ["lily", "kai", "grandma"], "medium", "chest", 0),
            shot(W(t, "rule:", off=-0.1), ["grandma", "lily", "ben"], "wide", "chest", 0),
            shot(W(t, "paid", off=-0.1), "mina", "medium", "high", 0, punch=W(t, "helping"))])

# 18 fixing fences, sharing lunch, returning lost mittens (all in the park)
t = "like fixing fences, sharing lunch, or returning lost mittens."
beat(t, set="park",
     place={"remy": [-13.7, -6.8, 0], "ivy": [-0.4, -0.6, -60], "zoe": [2.6, -3.4, 47],
            "skye": [9.6, -0.6, -60], "ben": [12.6, -3.4, 47]},
     props=[{"prop": "fence", "name": "fence", "pos": [-14.0, -5.4, 0]}],
     do=[{"who": "remy", "do": "hold", "item": "hammer", "at": 0},
         {"who": "remy", "do": "loop", "kind": "swat", "at": 0.05, "until": W(t, "lunch")},
         {"who": "remy", "do": "face", "face": "happy", "at": 0},
         {"who": "ivy", "do": "give", "to": "zoe", "item": "lunch", "at": W(t, "sharing")},
         {"who": "zoe", "do": "face", "face": "joy", "at": W(t, "lunch")},
         {"who": "skye", "do": "give", "to": "ben", "item": "mitten", "at": W(t, "returning")},
         {"who": "ben", "do": "face", "face": "joy", "at": W(t, "mittens")}],
     signs=[{"text": "+5", "over": "remy", "color": GOLD, "show": W(t, "fences"), "size": 1.0, "sfx": "coins"},
            {"text": "+5", "over": "ivy", "color": GOLD, "show": W(t, "lunch"), "size": 1.0, "sfx": "coins"},
            {"text": "+5", "over": "skye", "color": GOLD, "show": W(t, "mittens"), "size": 1.0, "sfx": "coins"}],
     sfx=[["wood_knock", 0.1, 0.5], ["wood_knock", W(t, "fences"), 0.5]],
     life=[0, 1],
     shots=[shot(0, "remy", "medium", "chest", 0),
            shot(W(t, "sharing", off=-0.08), "zoe", "medium", "chest", -47),
            shot(W(t, "returning", off=-0.08), "ben", "medium", "chest", -47)])

# 19 the Banker gets a broom and a plain gray vest
t = "The Banker got a broom and a plain gray vest."
beat(t, set="main_street",
     place={"banker2": [-3.0, -2.6, 20]},
     do=[{"who": "banker2", "do": "hold", "item": "broom", "arm": "down", "at": 0},
         {"who": "banker2", "do": "loop", "kind": "scrub", "at": 0.1},
         {"who": "banker2", "do": "face", "face": "sad", "at": 0},
         {"who": "banker2", "do": "face", "face": "worried", "at": W(t, "plain")}],
     sfx=[["sad", W(t, "vest"), 0.4]],
     life=[0, 2],
     shots=[shot(0, "banker2", "medium", "chest", 15),
            shot(W(t, "plain", off=-0.1), "banker2", "close", "chest", -15)])

# 20 Mina and Theo roll the cart down Main Street: "Excellent kindness, Pennyworth!"
t = "And every morning, Mina and Theo rolled the cart down Main Street, singing: \"Excellent kindness, Pennyworth!\""
beat(t, set="main_street",
     place={"mina": [-16.0, 4.6, -90], "theo": [-16.0, -1.4, -90], "kai": [9.0, -4.6, -20], "lily": [14.4, -4.4, -30],
            "grandma": [19.6, -4.4, -35]},
     props=[{"prop": "coin_cart", "name": "cart", "trail": "mina", "ahead": -4.4, "side": -3.0, "yaw": 180}],
     do=[{"who": "mina", "do": "walk", "to": [17.0, 4.6], "at": 0},
         {"who": "theo", "do": "walk", "to": [17.0, -1.4], "at": 0},
         {"who": "mina", "do": "face", "face": "joy", "at": 0},
         {"who": "theo", "do": "face", "face": "joy", "at": 0},
         {"who": "kai", "do": "wave", "at": W(t, "street,")},
         {"who": "mina", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "\"excellent"), "keep": True},
         {"who": "theo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "\"excellent", off=0.08),
          "keep": True},
         {"who": "lily", "do": "hop", "at": W(t, "kindness,")},
         {"who": "grandma", "do": "wave", "at": W(t, "kindness,"), "face": "joy"}],
     sfx=[["sparkle", W(t, "\"excellent"), 0.6], ["coins", W(t, "pennyworth!\""), 0.7]],
     life=[0, 2],
     shots=[shot(0, ["mina", "theo"], "medium", "chest", 25, follow=True),
            shot(W(t, "rolled", off=-0.1), ["mina", "prop:cart"], "wide", "chest", 35, follow=True),
            shot(W(t, "singing:", off=-0.1), ["mina", "theo"], "medium", "chest", 10, follow=True),
            shot(W(t, "kindness,", off=-0.05), ["mina", "theo", "kai"], "wide", "high", 15)])

plan = {"cast": {"banker": "mayor", "banker2": "banker_plain", "mina": "tess", "theo": "theo", "jax": "jax",
                 "kai": "kai", "dex": "dex", "milo": "milo", "lily": "lily", "ben": "ben", "zoe": "zoe",
                 "grandma": "grandma", "principal": "principal", "teacher": "teacher", "remy": "remy", "ivy": "ivy",
                 "skye": "skye"},
        "beats": beats}
script = open(os.path.join(os.path.dirname(CLIP), "script.txt"), encoding="utf8").read().split()
mine = " ".join(b["text"] for b in beats).split()
assert mine == script, [(a, b) for a, b in zip(mine, script) if a != b][:3]
json.dump(plan, open(CLIP, "w", encoding="utf8"), indent=1, ensure_ascii=False)
print("wrote", CLIP, len(beats), "beats")
