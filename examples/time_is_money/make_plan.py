"""Writes bounce/clips/time_is_money/plan.json ("In This Town, Time Is Money"). Run: python examples/time_is_money/make_plan.py

Sets (all night, neon): apartment (Mum and Leo's home, high up), neon_street (crowds, the clock skyscraper at the end,
bread stall, rent door, billboard), time_bank_front (the glass Time Bank), time_bank_vault (the empty vault).
Cast: Mum = mom, Leo = red, the Mayor = mayor. Everyone wears a glowing wrist timer (plan "timers"; extras get
glowing bands from "timer_bands"). Silent moments: plan "vo_gaps" adds silence to the voice before a beat
(bounce/tools/vo_gaps.py), beats with "lead" start before their first word, and {"text": ""} beats have no words.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "time_is_money", "plan.json")
PINK, CYAN, PURPLE, RED, AMBER, WHITE = "#ff3ea5", "#22e5ff", "#b45cff", "#ff2d55", "#ffb43a", "#ffffff"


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


LOOKS_AT_WRIST = {"larm.swing": 38, "larm.twist": -10, "head.nod": 16}          # lifts the wrist to read the timer
SHOW_WRIST = {"larm.swing": 62, "larm.raise": -8, "head.nod": 6}                # holds the wrist up to show it
TAP_WRIST = {"larm.swing": 55, "rarm.swing": 62, "rarm.twist": 38, "head.nod": 12}  # taps the timer with the other hand
REACH_DOWN = {"torso.pitch": 34, "head.nod": 16, "rarm.swing": 72, "larm.swing": 30}


def wrist(name, x, y, z=2.05, yaw=0):
    """Invisible framing box on someone's LEFT wrist (arm hanging), for wrist close-ups (shot on "prop:<name>")."""
    import math
    a = math.radians(yaw)
    dx, dy = -1.5, 0.55                         # the left arm sits 1.5 studs to the person's left, timer on its front
    return dict(name=name, pos=[x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a), z],
                size=[1.4, 0.5, 1.0])


# ============================================================ HOOK (apartment): the timer close-up, pull back to Mum
t = "In this town, my mum had four minutes left."
beat(t, set="apartment",
     place={"mum": [1.6, -5.4, 0]},
     frames=[wrist("mum wrist", 1.6, -5.4)],
     props=[{"prop": "hover_car", "name": "flying car", "pos": [-30, -16, 6],
             "path": [[0, -30, -16, 90, 6.0, 0], [2.6, 34, -16, 90, 7.5, 0]]}],
     timers={"mum": {"from": "00:04:12", "count": True, "color": CYAN}},
     do=[{"who": "mum", "do": "face", "face": "worried", "at": 0},
         {"who": "mum", "do": "pose", "pose": LOOKS_AT_WRIST, "at": W(t, "my", off=-0.1), "keep": True},
         {"who": "mum", "do": "face", "face": "sad", "at": W(t, "four")}],
     sfx=[["whoosh", 0.0, 0.5], ["ding", W(t, "four"), 0.35]],
     life=[0, 0],
     shots=[shot(0, "prop:mum wrist", 0.42, "chest", 0, amount=0.12),
            shot(W(t, "my", off=-0.12), "mum", "close", "chest", -15, move="pull", amount=0.45),
            shot(W(t, "four", off=-0.1), "mum", "medium", "chest", 20, move="pull", amount=0.2)])

# 1 "And it was my fault." Leo by the bed, his own timer full of her time
t = "And it was my fault."
beat(t, set="apartment",
     place={"mum": [2.2, -5.4, -20], "leo": [-3.0, -1.2, 25]},
     timers={"mum": {"from": "00:04:09", "count": True, "color": CYAN},
             "leo": {"from": "96:14:05", "count": True, "color": CYAN}},
     do=[{"who": "leo", "do": "face", "face": "sad", "at": 0},
         {"who": "leo", "do": "pose", "pose": LOOKS_AT_WRIST, "at": W(t, "was", off=0.05), "keep": True},
         {"who": "leo", "do": "face", "face": "teary", "at": W(t, "fault")},
         {"who": "mum", "do": "turn", "yaw": 35, "at": W(t, "my")}],
     life=[0, 0],
     shots=[shot(0, "leo", "close", "chest", 10, amount=0.18),
            shot(W(t, "fault", off=-0.1), ["leo", "mum"], "medium", "chest", -20, amount=0.15)])

# ============================================================ SETUP (neon street): everyone has a timer
t = "Everyone here has a timer."
beat(t, set="neon_street",
     place={"ben": [-3.6, 1.0, 15], "lily": [0.6, -1.2, -10], "dad": [4.6, 0.4, -20], "grandma": [-6.2, -4.6, 25],
            "kai": [5.6, -6.4, -30]},
     timers={"ben": {"from": "05:12:30", "count": True, "color": CYAN},
             "lily": {"from": "41:07:52", "count": True, "color": PINK},
             "dad": {"from": "200:10:00", "count": True, "color": PURPLE},
             "grandma": {"from": "12:44:09", "count": True, "color": CYAN},
             "kai": {"from": "08:30:15", "count": True, "color": PINK}},
     do=[{"who": "lily", "do": "walk", "to": [0.6, 2.4], "at": 0},
         {"who": "ben", "do": "walk", "to": [-3.6, 3.4], "at": 0},
         {"who": "dad", "do": "walk", "to": [4.6, 2.8], "at": 0.1},
         {"who": "ben", "do": "pose", "pose": SHOW_WRIST, "face": "neutral", "at": W(t, "here"), "keep": True},
         {"who": "lily", "do": "pose", "pose": SHOW_WRIST, "face": "happy", "at": W(t, "has"), "keep": True},
         {"who": "dad", "do": "pose", "pose": SHOW_WRIST, "face": "smug", "at": W(t, "timer", off=-0.1), "keep": True},
         {"who": "grandma", "do": "pose", "pose": LOOKS_AT_WRIST, "at": W(t, "a"), "keep": True}],
     sfx=[["whoosh", 0.0, 0.5], ["ding", W(t, "timer"), 0.4]],
     life=[5, 3],
     shots=[shot(0, ["ben", "lily", "dad"], "wide", "ground", 0, amount=0.2),
            shot(W(t, "has", off=-0.1), "lily", "close", "chest", -10, amount=0.15)])

# 3 bread at the stall: -1 HOUR
t = "Bread costs 1 hour."
beat(t, set="neon_street",
     place={"vendor": [-13.0, 1.6, -55], "ben": [-6.8, 5.4, 35]},
     timers={"ben": {"from": "05:12:27", "count": True, "color": CYAN, "keys": [[W(t, "hour"), "-3600"]]},
             "vendor": {"from": "77:20:41", "count": True, "color": AMBER}},
     do=[{"who": "vendor", "do": "hold", "item": "bread", "at": 0, "until": W(t, "costs", off=0.2)},
         {"who": "ben", "do": "hold", "item": "bread", "at": W(t, "costs", off=0.2)},
         {"who": "ben", "do": "face", "face": "worried", "at": W(t, "hour")},
         {"who": "vendor", "do": "face", "face": "grin", "at": W(t, "costs")}],
     signs=[{"text": "-1 HOUR", "over": "ben", "color": AMBER, "show": W(t, "hour"), "sfx": "ui_pop", "size": 0.8, "z": 7.0}],
     sfx=[["ding", W(t, "1"), 0.35]],
     life=[3, 1],
     shots=[shot(0, ["ben", "vendor"], "medium", "chest", 0, amount=0.15, world_az=True),
            shot(W(t, "1", off=-0.1), "ben", "close", "chest", -10, amount=0.2)])

# 4 rent at the door: -1 WEEK
t = "Rent costs 1 week."
beat(t, set="neon_street",
     place={"dad": [6.4, -3.6, -30], "landlord": [12.2, -6.0, 45]},
     timers={"dad": {"from": "200:09:58", "count": True, "color": PURPLE, "keys": [[W(t, "week"), "-604800"]]},
             "landlord": {"from": "900:00:00", "count": True, "color": AMBER}},
     do=[{"who": "dad", "do": "pose", "pose": SHOW_WRIST, "at": W(t, "costs"), "keep": True},
         {"who": "landlord", "do": "point", "xy": [6.4, -3.6], "face": "smug", "at": W(t, "rent", off=0.1)},
         {"who": "dad", "do": "shock", "at": W(t, "week")},
         {"who": "dad", "do": "face", "face": "terror", "at": W(t, "week", off=0.05)}],
     signs=[{"text": "-1 WEEK", "over": "dad", "color": CYAN, "show": W(t, "week"), "sfx": "ui_pop", "size": 1.0, "z": 7.4}],
     life=[3, 1],
     shots=[shot(0, ["dad", "landlord"], "medium", "chest", 0, amount=0.15, world_az=True),
            shot(W(t, "week", off=-0.12), "dad", "close", "chest", 15, punch=W(t, "week"))])

# 5 timer hits zero at the Time Bank: he vanishes (sparkles), only his timer is left on the ground
t = "When your timer hits zero, the Time Bank takes you away, and you're never seen again."
beat(t, set="time_bank_front",
     place={"gary": [0.8, -3.0, 0], "agent1": [-4.6, -14.0, 0], "agent2": [4.6, -14.0, 0]},
     timers={"gary": {"from": "00:00:03", "count": True, "rate": 3.3, "color": RED},
             "agent1": {"from": "999:00:00", "color": PURPLE}, "agent2": {"from": "999:00:00", "color": PURPLE}},
     frames=[{"name": "time bank", "pos": [0, -22, 1.5], "size": [18, 2, 14]},
             {"name": "empty spot", "pos": [0.8, -3.0, 0.4], "size": [3.2, 2.4, 1.6]}],
     props=[{"prop": "wrist_timer", "name": "timer left", "pos": [0.8, -2.6, 0], "yaw": 20, "show": W(t, "away")}],
     do=[{"who": "gary", "do": "pose", "pose": LOOKS_AT_WRIST, "face": "worried", "at": 0, "keep": True},
         {"who": "gary", "do": "shock", "at": W(t, "zero")},
         {"who": "gary", "do": "face", "face": "terror", "at": W(t, "zero", off=0.05)},
         {"who": "agent1", "do": "walk", "to": [-2.6, -6.0], "at": W(t, "the")},
         {"who": "agent2", "do": "walk", "to": [4.0, -6.2], "at": W(t, "the")},
         {"who": "gary", "do": "vanish", "at": W(t, "away")}],
     sfx=[["rise", W(t, "takes"), 0.4], ["sparkle", W(t, "away"), 0.6], ["thud", W(t, "zero"), 0.5]],
     life=[2, 1],
     shots=[shot(0, "gary", "close", "chest", 0, amount=0.2),
            shot(W(t, "the", off=-0.08), "prop:time bank", "wide", "chest", 0, amount=0.15),
            shot(W(t, "takes", off=-0.1), "gary", "medium", "chest", 20, amount=0.15),
            shot(W(t, "never", off=-0.1), "prop:empty spot", "medium", "chest", -20, amount=0.2)])

# ============================================================ RISING ACTION (flashback, apartment)
t = "A month ago, I only had one day left."
beat(t, set="apartment", lead=0.6,
     place={"leo": [-5.6, -1.2, 0]},
     props=[{"prop": "hover_car", "name": "flying car", "pos": [34, -18, 7],
             "path": [[0, 34, -18, -90, 7.0, 0], [3.2, -30, -18, -90, 5.5, 0]]}],
     timers={"leo": {"from": "23:59:58", "count": True, "color": RED}},
     do=[{"who": "leo", "do": "sit", "on": "bed", "at": 0},
         {"who": "leo", "do": "face", "face": "worried", "at": 0.3},
         {"who": "leo", "do": "pose", "pose": LOOKS_AT_WRIST, "at": W(t, "only"), "keep": True},
         {"who": "leo", "do": "face", "face": "sad", "at": W(t, "day")}],
     signs=[{"text": "A MONTH AGO", "pos": [-2.0, -1.0, 7.6], "color": PURPLE, "show": 0.05, "sfx": "whoosh", "size": 0.9}],
     life=[0, 0],
     shots=[shot(0, "leo", "wide", "chest", -20, amount=0.15, pose_at=1.2),
            shot(W(t, "only", off=-0.1), "leo", "close", "chest", -10, amount=0.2, pose_at=W(t, "only", off=0.3))])

# 7 every night someone secretly added time: Leo asleep, a figure tiptoes in, his timer jumps up
t = "Then every night someone secretly added time to my wrist."
beat(t, set="apartment",
     place={"leo": [-6.0, -3.6, 0], "mum": [3.6, 4.6, 120]},
     timers={"leo": {"from": "23:59:41", "count": True, "color": RED,
                     "keys": [[W(t, "added", off=0.1), "+86400"], [W(t, "wrist"), "+86400"]]}},
     do=[{"who": "leo", "do": "sleep", "on": "bed", "at": 0, "dur": 0.04},
         {"who": "mum", "do": "walk", "to": [-4.2, -1.6], "at": W(t, "every")},
         {"who": "mum", "do": "pose", "pose": REACH_DOWN, "at": W(t, "secretly", off=0.1)},
         {"who": "mum", "do": "turn", "yaw": 95, "at": W(t, "secretly")}],
     signs=[{"text": "+1 DAY", "pos": [-8.6, -2.4, 6.0], "color": CYAN, "show": W(t, "added", off=0.1), "sfx": "sparkle", "size": 0.9,
             "hide": W(t, "wrist")},
            {"text": "+2 DAYS", "pos": [-8.6, -2.4, 6.0], "color": CYAN, "show": W(t, "wrist"), "sfx": "sparkle", "size": 0.9}],
     sfx=[["sparkle", W(t, "time"), 0.5]],
     life=[0, 0],
     shots=[shot(0, "leo", "medium", "high", -40, amount=0.12, pose_at=1.0),
            shot(W(t, "someone", off=-0.1), ["mum", "leo"], "medium", "chest", -60, amount=0.12),
            shot(W(t, "time", off=-0.1), "leo", "close", "high", -35, amount=0.2, pose_at=W(t, "time"))])

# 8 he wakes: 3 DAYS, a miracle
t = "I thought it was a miracle."
beat(t, set="apartment", lead=0.9,
     place={"leo": [-5.6, -1.4, 0]},
     timers={"leo": {"from": "72:00:00", "count": True, "color": CYAN}},
     do=[{"who": "leo", "do": "sit", "on": "bed", "at": 0, "face": "sleep"},
         {"who": "leo", "do": "face", "face": "shock", "at": 0.55},
         {"who": "leo", "do": "pose", "pose": LOOKS_AT_WRIST, "at": 0.5, "keep": True},
         {"who": "leo", "do": "stand", "at": W(t, "it", off=0.05), "face": "joy"},
         {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "miracle", off=-0.1), "keep": True},
         {"who": "leo", "do": "hop", "at": W(t, "miracle")}],
     signs=[{"text": "3 DAYS", "pos": [-2.6, -1.6, 7.4], "color": CYAN, "show": 0.55, "sfx": "sparkle", "size": 1.2}],
     life=[0, 0],
     shots=[shot(0, "leo", "medium", "chest", -20, amount=0.2, pose_at=1.0),
            shot(W(t, "was", off=-0.1), "leo", "medium", "chest", 10, amount=0.15, punch=W(t, "miracle"))])

# ============================================================ TWIST 1: Mum's sleeve slips: 00:04:12
t = "It wasn't a miracle."
beat(t, set="apartment", lead=0.5,
     place={"mum": [6.4, -2.2, -35], "leo": [-1.6, 0.6, 30]},
     timers={"mum": {"from": "00:04:13", "count": True, "color": CYAN, "show": W(t, "wasn't")},
             "leo": {"from": "96:13:20", "count": True, "color": CYAN}},
     do=[{"who": "mum", "do": "hold", "item": "mug", "at": 0},
         {"who": "mum", "do": "pose", "pose": LOOKS_AT_WRIST, "at": W(t, "wasn't", off=-0.25), "keep": True},
         {"who": "mum", "do": "face", "face": "worried", "at": W(t, "wasn't")},
         {"who": "leo", "do": "shock", "at": W(t, "miracle")},
         {"who": "leo", "do": "face", "face": "shock", "at": W(t, "miracle", off=0.05)}],
     sfx=[["ding", W(t, "wasn't"), 0.5]],
     life=[0, 0],
     shots=[shot(0, "mum", "medium", "chest", 10, amount=0.15),
            shot(W(t, "wasn't", off=0.05), "mum", "close", "chest", 20, amount=0.25),
            shot(W(t, "miracle", off=-0.1), "leo", "close", "chest", -15, punch=W(t, "miracle"))])

# 10 "It was Mum."
t = "It was Mum."
beat(t, set="apartment",
     place={"mum": [6.4, -2.2, -10], "leo": [-1.6, 0.6, 40]},
     timers={"mum": {"from": "00:04:12", "count": True, "color": CYAN}},
     do=[{"who": "mum", "do": "hold", "item": "mug", "at": 0},
         {"who": "mum", "do": "pose", "pose": SHOW_WRIST, "at": 0.05, "keep": True},
         {"who": "mum", "do": "face", "face": "teary", "at": W(t, "mum", off=-0.1)}],
     life=[0, 0],
     shots=[shot(0, "mum", "close", "chest", 0, amount=0.22, pose_at=0.4)])

# 11 she'd been giving him her time, one night at a time: Mum sits on the edge of his bed while he sleeps,
#    her timer drops as his rises. Cameras stay inside the room (the bed is part of the left wall).
t = "She'd been giving me her time, one night at a time."
beat(t, set="apartment",
     place={"leo": [-8.6, -3.6, 0], "mum": [-4.8, -6.6, -60]},
     timers={"mum": {"from": "26:00:05", "count": True, "color": CYAN,
                     "keys": [[W(t, "giving", off=0.1), "-86400"]]},
             "leo": {"from": "23:59:50", "count": True, "color": CYAN,
                     "keys": [[W(t, "giving", off=0.1), "+86400"]]}},
     do=[{"who": "leo", "do": "sleep", "on": "bed", "at": 0, "dur": 0.04},
         {"who": "mum", "do": "face", "face": "sad", "at": 0},
         {"who": "mum", "do": "pose", "pose": SHOW_WRIST, "at": W(t, "giving", off=-0.2), "keep": True},
         {"who": "mum", "do": "face", "face": "happy", "at": W(t, "night", off=0.1)}],
     signs=[{"text": "-1 DAY", "pos": [-3.6, -6.0, 8.4], "color": RED, "show": W(t, "giving", off=0.1), "sfx": "sparkle", "size": 0.9},
            {"text": "+1 DAY", "pos": [-8.6, -4.6, 6.4], "color": CYAN, "show": W(t, "giving", off=0.2), "size": 0.9}],
     sfx=[["sparkle", W(t, "time"), 0.5]],
     life=[0, 0],
     shots=[shot(0, "leo", "medium", "high", -45, amount=0.12, world_az=True),
            shot(0.8, ["mum", "leo"], "medium", "chest", -40, amount=0.12, world_az=True, pose_at=1.2),
            shot(W(t, "her", off=-0.1), "mum", "close", "chest", -55, amount=0.2, world_az=True),
            shot(W(t, "one", off=-0.1), ["mum", "leo"], "medium", "high", -35, amount=0.15, world_az=True)])

# ============================================================ CLIMAX: Leo runs under the neon strips to the Time Bank
t = "With four minutes left,"
beat(t, set="neon_street", lead=0.4,
     place={"leo": [0.0, -26.0, 0]},
     timers={"leo": {"from": "96:12:58", "count": True, "color": CYAN}},
     do=[{"who": "leo", "do": "run", "to": [-1.0, 6.0], "at": 0},
         {"who": "leo", "do": "face", "face": "worried", "at": 0}],
     signs=[{"text": "MUM 00:04:00", "pos": [-1.0, -6.0, 9.0], "color": RED, "show": W(t, "four"), "sfx": "ding", "size": 0.9}],
     life=[4, 2],
     shots=[shot(0, "leo", "medium", "chest", 0, follow=True, amount=0.15),
            shot(W(t, "minutes", off=-0.1), "leo", "wide", "ground", 25, follow=True, amount=0.1)])

t = "I broke into the Time Bank to get her more."
beat(t, set="time_bank_front",
     place={"leo": [-6.0, 6.0, -167]},
     timers={"leo": {"from": "96:12:56", "count": True, "color": CYAN}},
     frames=[{"name": "time bank", "pos": [0, -22, 1.5], "size": [18, 2, 14]}],
     props=[{"prop": "glass_door", "name": "door left", "pos": [-1.7, -23.7, 0],
             "path": [[W(t, "broke", off=-0.1), -1.7, -23.7, 0, 0.0, 0], [W(t, "into", off=0.2), -5.0, -23.7, 0, 0.0, 0]]},
            {"prop": "glass_door", "name": "door right", "pos": [1.7, -23.7, 0],
             "path": [[W(t, "broke", off=-0.1), 1.7, -23.7, 0, 0.0, 0], [W(t, "into", off=0.2), 5.0, -23.7, 0, 0.0, 0]]}],
     do=[{"who": "leo", "do": "run", "to": [0.0, -21.0], "at": 0},
         {"who": "leo", "do": "face", "face": "angry", "at": 0},
         {"who": "leo", "do": "hide", "at": W(t, "more", off=0.1)}],
     sfx=[["fire_alarm", W(t, "broke"), 0.1, 2.0], ["whoosh", W(t, "into"), 0.5]],
     life=[2, 1],
     shots=[shot(0, "leo", "medium", "chest", 30, follow=True, amount=0.12),
            shot(W(t, "the", off=-0.1), "prop:time bank", "wide", "chest", 0, amount=0.2)])

# ============================================================ the vault: empty. The Mayor turns around: 00:00:00
t = "The Mayor's timer was at zero, and he was standing right there."
beat(t, set="time_bank_vault", lead=2.8,
     place={"leo": [3.6, 6.0, 170], "mayor": [-7.8, -7.2, 180]},
     frames=[{"name": "empty vault", "pos": [0, -15.0, 0.5], "size": [10, 4, 9]},
             wrist("mayor wrist", -7.8, -7.2)],
     timers={"leo": {"from": "96:12:50", "count": True, "color": CYAN},
             "mayor": {"from": "00:00:00", "color": RED}},
     do=[{"who": "leo", "do": "walk", "to": [2.6, -1.0], "at": 0.9},
         {"who": "leo", "do": "turn", "yaw": 20, "at": 1.5},
         {"who": "leo", "do": "face", "face": "shock", "at": 1.5},
         {"who": "mayor", "do": "turn", "yaw": 10, "at": 2.1},
         {"who": "mayor", "do": "face", "face": "smug", "at": 2.2},
         {"who": "leo", "do": "shock", "at": W(t, "zero")},
         {"who": "leo", "do": "face", "face": "terror", "at": W(t, "zero", off=0.05)}],
     sfx=[["whoosh", 0.0, 0.4], ["thud", 2.2, 0.5], ["ding", W(t, "zero"), 0.5]],
     life=[0, 0],
     shots=[shot(0, "prop:empty vault", "medium", "chest", -20, amount=0.15),
            shot(1.62, "leo", "close", "chest", 10, amount=0.2, pose_at=1.95),
            shot(1.95, "prop:empty vault", "wide", "chest", -10, amount=0.1),
            shot(2.7, "mayor", "medium", "chest", 0, amount=0.2, pose_at=2.8),
            shot(W(t, "zero", off=-0.25), "prop:mayor wrist", 0.42, "chest", 0, amount=0.15),
            shot(W(t, "and", off=-0.05), ["mayor", "leo"], "medium", "chest", 20, amount=0.15)])

t = "He'd been at zero for 40 years."
beat(t, set="time_bank_vault",
     place={"leo": [2.6, -1.0, 40], "mayor": [-5.6, -7.2, 10]},
     timers={"leo": {"from": "96:12:44", "count": True, "color": CYAN}, "mayor": {"from": "00:00:00", "color": RED}},
     do=[{"who": "mayor", "do": "pose", "pose": "shrug", "face": "smug", "at": W(t, "for"), "keep": True}],
     signs=[{"text": "40 YEARS", "over": "mayor", "color": RED, "show": W(t, "40"), "sfx": "ding", "size": 1.0, "z": 9.6}],
     life=[0, 0],
     shots=[shot(0, "mayor", "close", "chest", 15, amount=0.2),
            shot(W(t, "40", off=-0.1), "mayor", "medium", "chest", -10, amount=0.15)])

t = "The timers were fake."
beat(t, set="time_bank_vault",
     place={"leo": [2.6, -1.0, 40], "mayor": [-5.6, -7.2, 10]},
     timers={"leo": {"from": "96:12:42", "count": True, "color": CYAN}, "mayor": {"from": "00:00:00", "color": RED}},
     do=[{"who": "mayor", "do": "pose", "pose": TAP_WRIST, "face": "grin", "at": W(t, "timers"), "keep": True},
         {"who": "leo", "do": "shock", "at": W(t, "fake")}],
     signs=[{"text": "FAKE", "over": "mayor", "color": PINK, "show": W(t, "fake"), "sfx": "ui_pop", "size": 1.2, "z": 9.6}],
     life=[0, 0],
     shots=[shot(0, "mayor", "close", "chest", 20, amount=0.2, pose_at=W(t, "timers", off=0.3)),
            shot(W(t, "fake", off=-0.05), "leo", "close", "chest", -10, punch=W(t, "fake"))])

t = "They never did anything."
beat(t, set="time_bank_vault",
     place={"leo": [2.6, -1.0, 40], "mayor": [-5.6, -7.2, 10]},
     timers={"leo": {"from": "96:12:40", "count": True, "color": CYAN}, "mayor": {"from": "00:00:00", "color": RED}},
     do=[{"who": "leo", "do": "pose", "pose": LOOKS_AT_WRIST, "face": "worried", "at": W(t, "never"), "keep": True},
         {"who": "leo", "do": "face", "face": "angry", "at": W(t, "anything")},
         {"who": "mayor", "do": "pose", "pose": "shrug", "face": "smug", "at": W(t, "did")}],
     life=[0, 0],
     shots=[shot(0, ["leo", "mayor"], "medium", "chest", 30, amount=0.15),
            shot(W(t, "anything", off=-0.15), "leo", "close", "chest", 15, amount=0.2)])

# NEW commentary: what the fake timers really were
t = "Nobody here ever ran out of time."
beat(t, set="time_bank_vault", not_shown={"ran": "figure of speech: 'ran out of time', nobody runs"},
     place={"leo": [2.6, -1.0, 40], "mayor": [-5.6, -7.2, 10]},
     timers={"leo": {"from": "96:12:38", "count": True, "color": CYAN}, "mayor": {"from": "00:00:00", "color": RED}},
     do=[{"who": "mayor", "do": "pose", "pose": SHOW_WRIST, "face": "grin", "at": W(t, "ever", off=-0.1), "keep": True},
         {"who": "leo", "do": "face", "face": "shock", "at": 0},
         {"who": "leo", "do": "face", "face": "angry", "at": W(t, "time", off=-0.05)}],
     sfx=[["ding", W(t, "time"), 0.3]],
     life=[0, 0],
     shots=[shot(0, "mayor", "close", "chest", 15, amount=0.2, pose_at=W(t, "ever", off=0.3)),
            shot(W(t, "out", off=-0.1), "leo", "close", "chest", -10, amount=0.2)])

t = "The countdown was just there to scare us into paying."
beat(t, set="neon_street",
     place={"vendor": [-13.0, 1.6, -30], "ben": [-6.8, 5.4, 35], "grandma": [-3.0, 2.6, 10]},
     timers={"ben": {"from": "05:11:58", "count": True, "color": CYAN, "rate": 6, "keys": [[W(t, "paying"), "-3600"]]},
             "grandma": {"from": "12:40:10", "count": True, "color": CYAN, "rate": 6},
             "vendor": {"from": "77:20:31", "count": True, "color": AMBER}},
     do=[{"who": "ben", "do": "pose", "pose": LOOKS_AT_WRIST, "face": "worried", "at": 0, "keep": True},
         {"who": "grandma", "do": "pose", "pose": LOOKS_AT_WRIST, "face": "worried", "at": 0.1, "keep": True},
         {"who": "ben", "do": "face", "face": "terror", "at": W(t, "scare")},
         {"who": "vendor", "do": "hold", "item": "bread", "at": 0},
         {"who": "vendor", "do": "face", "face": "grin", "at": W(t, "paying", off=-0.1)}],
     signs=[{"text": "-1 HOUR", "over": "ben", "color": AMBER, "show": W(t, "paying"), "sfx": "ui_pop", "size": 0.8, "z": 7.0}],
     sfx=[["whoosh", 0.0, 0.4]],
     life=[2, 0],
     shots=[shot(0, ["ben", "vendor"], "medium", "chest", 0, amount=0.15, world_az=True),
            shot(W(t, "scare", off=-0.1), "ben", "close", "chest", -10, amount=0.2, punch=W(t, "scare"))])

t = "All those nights, Mum was scared for nothing."
beat(t, set="apartment", lead=0.3,
     place={"mum": [1.6, -5.4, 0], "leo": [-8.6, -3.6, 0]},
     frames=[wrist("mum wrist", 1.6, -5.4)],
     timers={"mum": {"from": "00:05:40", "count": True, "rate": 12, "color": CYAN}},
     do=[{"who": "leo", "do": "sleep", "on": "bed", "at": 0, "dur": 0.04},
         {"who": "mum", "do": "pose", "pose": LOOKS_AT_WRIST, "face": "worried", "at": 0, "keep": True},
         {"who": "mum", "do": "face", "face": "teary", "at": W(t, "scared", off=-0.1)}],
     sfx=[["tick", 0.2, 0.25], ["tick", 0.7, 0.25], ["tick", 1.2, 0.25]],
     life=[0, 0],
     shots=[shot(0, "mum", "medium", "chest", 0, amount=0.15),
            shot(W(t, "mum", off=-0.1), "prop:mum wrist", 0.42, "chest", 0, amount=0.12),
            shot(W(t, "scared", off=-0.1), "mum", "close", "chest", -10, amount=0.2)])

# the Bank took away anyone who found out: two agents walk a man into the Time Bank (calm, nobody hurt)
t = "The Bank just took away anyone who found out the truth."
beat(t, set="time_bank_front", seed=18,
     place={"jax": [-0.8, 2.0, 178], "agent1": [-4.2, 2.4, 178], "agent2": [2.6, 2.4, 178]},
     timers={"jax": {"from": "31:02:10", "count": True, "color": PINK},
             "agent1": {"from": "999:00:00", "color": PURPLE}, "agent2": {"from": "999:00:00", "color": PURPLE}},
     frames=[{"name": "time bank", "pos": [0, -22, 1.5], "size": [18, 2, 14]}],
     props=[{"prop": "glass_door", "name": "door left", "pos": [-1.7, -23.7, 0],
             "path": [[1.2, -1.7, -23.7, 0, 0.0, 0], [1.6, -5.0, -23.7, 0, 0.0, 0]]},
            {"prop": "glass_door", "name": "door right", "pos": [1.7, -23.7, 0],
             "path": [[1.2, 1.7, -23.7, 0, 0.0, 0], [1.6, 5.0, -23.7, 0, 0.0, 0]]}],
     do=[{"who": "jax", "do": "walk", "to": [-0.4, -21.6], "at": 0},
         {"who": "agent1", "do": "walk", "to": [-4.0, -16.4], "at": 0},
         {"who": "agent2", "do": "walk", "to": [3.4, -16.4], "at": 0},
         {"who": "jax", "do": "face", "face": "worried", "at": 0},
         {"who": "jax", "do": "hide", "at": W(t, "truth", off=0.2)},
         {"who": "agent1", "do": "turn", "yaw": 20, "at": W(t, "truth")},
         {"who": "agent2", "do": "turn", "yaw": -20, "at": W(t, "truth")}],
     life=[2, 1],
     shots=[shot(0, "jax", "medium", "chest", 15, amount=0.12, follow=True),
            shot(W(t, "anyone", off=-0.1), "prop:time bank", "wide", "chest", 0, amount=0.15)])

# ============================================================ ENDING (silent): the billboard, the crowd pulls off timers
t = "So I made sure everyone found out."
beat(t, set="neon_street", lead=0.2, look={"billboard": "mayor"},
     place={"leo": [0.0, 2.0, 0], "ben": [-2.6, -2.0, 170], "lily": [2.4, -1.4, 190], "dad": [-5.6, -6.0, 180]},
     frames=[{"name": "billboard", "pos": [14.0, -95.6, 12.0], "size": [17, 1, 26]}],
     timers={"leo": {"from": "96:11:58", "count": True, "color": CYAN},
             "ben": {"from": "04:12:01", "count": True, "color": CYAN},
             "lily": {"from": "41:07:00", "count": True, "color": PINK},
             "dad": {"from": "32:09:30", "count": True, "color": PURPLE}},
     do=[{"who": "leo", "do": "hold", "item": "phone", "at": 0},
         {"who": "leo", "do": "pose", "pose": {"rarm.swing": 150, "rarm.raise": -10, "head.nod": -10}, "face": "angry",
          "at": 0.1, "keep": True},
         {"who": "ben", "do": "point", "xy": [14, -95], "face": "shock", "at": 1.6},
         {"who": "lily", "do": "shock", "at": 1.5},
         {"who": "dad", "do": "face", "face": "shock", "at": 1.4}],
     sfx=[["whoosh", 0.0, 0.5], ["ui_pop", 1.0, 0.5]],
     life=[4, 1],
     shots=[shot(0, "leo", "medium", "ground", 15, amount=0.15),
            shot(1.0, "prop:billboard", 0.8, "chest", 18, amount=0.12, top_y=0.1),
            shot(2.2, ["ben", "lily"], "medium", "chest", 0, amount=0.15)])

beat("", set="neon_street", dur=2.6, after=1.6, seed=20,
     place={"ben": [-4.4, 1.0, 10], "lily": [0.4, 2.0, -5], "dad": [4.6, 0.2, -15], "grandma": [-5.8, -4.6, 25],
            "kai": [5.8, -5.0, -30], "zoe": [-0.6, -4.6, 0]},
     timers={"ben": {"from": "04:11:58", "count": True, "color": CYAN, "hide": 0.55},
             "lily": {"from": "41:06:57", "count": True, "color": PINK, "hide": 0.45},
             "dad": {"from": "32:09:27", "count": True, "color": PURPLE, "hide": 0.6},
             "grandma": {"from": "12:41:00", "count": True, "color": CYAN, "hide": 0.7},
             "kai": {"from": "08:27:12", "count": True, "color": PINK, "hide": 0.65},
             "zoe": {"from": "19:00:44", "count": True, "color": PURPLE, "hide": 0.5}},
     bands_off=0.5,
     do=[{"who": w, "do": "pose", "pose": TAP_WRIST, "face": "angry", "at": 0.05 + 0.05 * k}
         for k, w in enumerate(("ben", "lily", "dad", "grandma", "kai", "zoe"))]
        + [{"who": w, "do": "hold", "item": "wrist_timer", "at": 0.55 + 0.04 * k}
           for k, w in enumerate(("ben", "lily", "dad", "grandma", "kai", "zoe"))]
        + [{"who": w, "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 1.0 + 0.06 * k, "keep": True}
           for k, w in enumerate(("ben", "lily", "dad", "grandma", "kai", "zoe"))]
        + [{"who": "lily", "do": "hop", "at": 1.2}, {"who": "ben", "do": "hop", "at": 1.35}],
     sfx=[["ui_pop", 0.5, 0.5], ["sparkle", 1.0, 0.5], ["whoosh", 1.0, 0.4]],
     life=[4, 2],
     shots=[shot(0, ["ben", "lily"], "medium", "chest", 10, amount=0.15),
            shot(1.0, ["ben", "lily", "dad", "zoe"], "wide", "high", 0, amount=0.15)])

# ============================================================ at home: Mum's timer hits 00:00:00. Silence. Blink, smile.
t = "She was still here."
beat(t, set="apartment", lead=3.0, seed=21,
     place={"mum": [1.6, -5.4, 0], "leo": [-4.0, 4.2, 140]},
     frames=[wrist("mum wrist", 1.6, -5.4)],
     timers={"mum": {"from": "00:00:02", "count": True, "stop": 2.3, "color": CYAN}},
     do=[{"who": "mum", "do": "face", "face": "worried", "at": 0},
         {"who": "mum", "do": "face", "face": "sleep", "at": 2.4},
         {"who": "mum", "do": "face", "face": "neutral", "at": 2.6},
         {"who": "mum", "do": "face", "face": "sleep", "at": 2.72},
         {"who": "mum", "do": "face", "face": "happy", "at": 2.88},
         {"who": "leo", "do": "run", "to": [-3.0, -4.4], "at": 2.5},
         {"who": "leo", "do": "turn", "yaw": -35, "at": W(t, "she", off=-0.1)},
         {"who": "mum", "do": "turn", "yaw": 25, "at": W(t, "she")},
         {"who": "leo", "do": "hop", "at": W(t, "still")},
         {"who": "mum", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "still"), "keep": True},
         {"who": "leo", "do": "face", "face": "joy", "at": W(t, "was")}],
     sfx=[["ding", 2.0, 0.6]],
     life=[0, 0],
     shots=[shot(0, "prop:mum wrist", 0.42, "chest", 0, amount=0.12),
            shot(2.2, "mum", "close", "chest", -10, move="hold"),
            shot(W(t, "she", off=-0.05), ["mum", "leo"], "medium", "chest", 0, amount=0.15, world_az=True)])

# ============================================================ CELEBRATION: the Mayor is walked into his own Bank, the city parties
t = "That night, the Bank took the Mayor away instead."
beat(t, set="time_bank_front",
     place={"mayor": [0.0, -4.0, 180], "agent1": [-3.6, -3.6, 180], "agent2": [3.6, -3.6, 180],
            "leo": [-3.4, 5.0, 180], "mum": [2.8, 5.4, 180], "ben": [-9.2, 6.6, 195], "lily": [8.4, 6.8, 165],
            "dad": [-12.4, 2.4, 210], "zoe": [12.0, 2.6, 150]},
     timers={"mayor": {"from": "00:00:00", "color": RED},
             "agent1": {"from": "999:00:00", "color": PURPLE}, "agent2": {"from": "999:00:00", "color": PURPLE}},
     bands_off=0.0,
     props=[{"prop": "glass_door", "name": "door left", "pos": [-5.0, -23.7, 0]},
            {"prop": "glass_door", "name": "door right", "pos": [5.0, -23.7, 0]}],
     do=[{"who": "mayor", "do": "walk", "to": [0.0, -15.0], "at": 0},
         {"who": "agent1", "do": "walk", "to": [-3.6, -14.6], "at": 0},
         {"who": "agent2", "do": "walk", "to": [3.6, -14.6], "at": 0},
         {"who": "mayor", "do": "face", "face": "terror", "at": 0},
         {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "Mayor"), "keep": True},
         {"who": "mum", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "Mayor", off=0.08), "keep": True},
         {"who": "ben", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "away"), "keep": True},
         {"who": "lily", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "away", off=0.05), "keep": True},
         {"who": "dad", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "away", off=0.1), "keep": True},
         {"who": "zoe", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": W(t, "instead", off=-0.1), "keep": True},
         {"who": "leo", "do": "hop", "at": W(t, "instead")},
         {"who": "lily", "do": "hop", "at": W(t, "instead", off=0.1)}],
     sfx=[["whoosh", 0.0, 0.4], ["sparkle", W(t, "away"), 0.4]],
     life=[2, 2],
     shots=[shot(0, "mayor", "medium", "chest", 0, amount=0.12, follow=True),
            shot(W(t, "Mayor", off=-0.1), ["leo", "mum"], "medium", "chest", 0, amount=0.15)])

t = "And the whole city partied all night long."
beat(t, set="neon_street",
     place={"leo": [-2.8, 2.0, 5], "mum": [3.2, 1.8, -10], "ben": [-8.4, 2.4, 15], "lily": [8.8, 2.2, -15],
            "dad": [-8.8, -4.4, 25], "grandma": [9.0, -4.8, -25], "kai": [-3.4, -6.6, 10], "zoe": [3.6, -7.0, -5]},
     bands_off=0.0,
     do=[{"who": w, "do": "pose", "pose": "both_arms_up", "face": "joy", "at": 0.05 + 0.04 * k, "keep": True}
         for k, w in enumerate(("leo", "mum", "ben", "lily", "dad", "grandma", "kai", "zoe"))]
        + [{"who": w, "do": "hop", "at": 0.3 + 0.27 * k} for k, w in enumerate(("ben", "lily", "kai", "zoe", "dad", "grandma"))]
        + [{"who": "leo", "do": "hop", "at": W(t, "partied")}, {"who": "mum", "do": "hop", "at": W(t, "partied", off=0.12)}],
     confetti=[{"at": 0.0, "area": [-9, -4, 9, 12], "z": 11, "n": 220, "dur": 4.0}],
     fireworks=[{"at": 0.1, "pos": [-6, -70, 46], "color": ["#ff4fd8", "#ffd23f"], "size": 9},
                {"at": 0.7, "pos": [6, -85, 56], "color": ["#22e5ff", "#ffffff"], "size": 10},
                {"at": 1.3, "pos": [-2, -100, 66], "color": ["#b56cff", "#ff4fd8"], "size": 11},
                {"at": 1.9, "pos": [7, -80, 70], "color": ["#7cff6b", "#ffd23f"], "size": 10},
                {"at": 2.5, "pos": [-7, -95, 60], "color": ["#22e5ff", "#ff4fd8"], "size": 10}],
     sfx=[["sparkle", 0.1, 0.4]],
     life=[4, 2],
     shots=[shot(0, ["leo", "mum"], "medium", "ground", 0, amount=0.15),
            shot(W(t, "partied", off=-0.1), "lily", "medium", "ground", -15, amount=0.15),
            shot(W(t, "all", off=-0.1), ["leo", "mum"], "medium", "ground", 10, move="pull", amount=0.2)])

# ============================================================ the skyline: the giant clock stops and goes dark
t = "In this town, nobody counts down anymore."
beat(t, set="neon_street", look={"clock": "off"},
     place={"leo": [-1.8, 2.4, 10], "mum": [1.8, 2.4, -10]},
     frames=[{"name": "skyline", "pos": [0, -150, 95], "size": [80, 2, 170]},
             {"name": "clock", "pos": [0, -215.5, 167.0], "size": [46, 2, 20]}],
     texts=[{"text": "23:59:41", "pos": [0.0, -215.55, 172.5], "size": 9.0, "color": RED, "emit": 9.0,
             "hide": W(t, "anymore", off=0.5)}],
     bands_off=0.0,
     do=[{"who": "leo", "do": "face", "face": "happy", "at": 0},
         {"who": "mum", "do": "face", "face": "happy", "at": 0}],
     sfx=[["thud", W(t, "anymore", off=0.5), 0.6]],
     confetti=[{"at": 0.0, "area": [-6, -3, 6, 6], "z": 13, "n": 110, "dur": 3.0}],
     fireworks=[{"at": 0.2, "pos": [-24, -120, 60], "color": ["#ff4fd8", "#ffd23f"], "size": 14},
                {"at": W(t, "counts"), "pos": [-60, -200, 130], "color": ["#22e5ff", "#ffffff"], "size": 24},
                {"at": W(t, "anymore", off=0.75), "pos": [-38, -215, 205], "color": ["#ff4fd8", "#ffd23f"], "size": 26},
                {"at": W(t, "anymore", off=1.15), "pos": [40, -215, 220], "color": ["#22e5ff", "#b56cff"], "size": 28},
                {"at": W(t, "anymore", off=1.6), "pos": [0, -230, 245], "color": ["#ffd23f", "#ffffff"], "size": 32},
                {"at": W(t, "anymore", off=2.1), "pos": [-70, -190, 170], "color": ["#7cff6b", "#ff4fd8"], "size": 24},
                {"at": W(t, "anymore", off=2.5), "pos": [65, -200, 180], "color": ["#ff4fd8", "#22e5ff"], "size": 26},
                {"at": W(t, "anymore", off=2.9), "pos": [10, -220, 230], "color": ["#b56cff", "#ffd23f"], "size": 30}],
     life=[5, 2],
     shots=[shot(0, ["leo", "mum"], "medium", "ground", 10, amount=0.15),
            shot(W(t, "counts", off=-0.1), "prop:skyline", "wide", "chest", 0, amount=0.1),
            shot(W(t, "anymore", off=-0.05), "prop:clock", "wide", "chest", 0, amount=0.08),
            shot(W(t, "anymore", off=0.85), "prop:skyline", "wide", "chest", 0, move="pull", amount=0.12),
            shot(W(t, "anymore", off=2.4), "prop:skyline", "wide", "chest", 8, move="push", amount=0.1)])

plan = {
    "cast": {"mum": "mom", "leo": "red", "mayor": "mayor", "ben": "ben", "lily": "lily", "dad": "dad",
             "grandma": "grandma", "kai": "kai", "zoe": "zoe", "jax": "jax", "vendor": "lunchlady",
             "landlord": "teacher", "gary": "gary", "agent1": "doctor_suit", "agent2": "principal"},
    "timer_bands": True,
    "vo_gaps": {"1": 0.35, "5": 0.4, "6": 0.8, "8": 1.0, "9": 0.6, "10": 0.3, "12": 0.5, "14": 3.0, "15": 0.4,
                "16": 0.5, "17": 0.3, "18": 0.3, "19": 0.3, "20": 0.6, "21": 0.4, "22": 0.205, "24": 7.255, "25": 0.015,
                "26": 0.3, "27": 0.4},
    "vo_tail": 3.4,
    "beats": beats,
}
os.makedirs(os.path.dirname(CLIP), exist_ok=True)
json.dump(plan, open(CLIP, "w", encoding="utf8"), indent=1)
print("wrote", CLIP, len(beats), "beats")
