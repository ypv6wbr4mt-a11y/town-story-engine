"""Writes bounce/clips/moon_race_1/plan.json ("The 24-Hour Moon Race", part 1: scenes 1-3).

    python audio_tools/cast_voices.py bounce/clips/moon_race_1 examples/moon_race_1/voices.json     (voices + timings)
    python examples/moon_race_1/make_plan.py

Script: in-this-world/stories/moon-race.md. Sets: moon_surface, dome_city, moon_stadium, fan_hall, moon_garage,
dome_edge. Characters talk with their own voices, so whoever speaks moves their mouth (talk()).
"""
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "moon_race_1")
CYAN, AMBER, RED, GREEN, WHITE = "#4fe3ff", "#ffb84d", "#ff3b4e", "#3ddc84", "#ffffff"
SUIT = {"jax_s": "#2563eb", "mia_s": "#eab308", "zane_s": "#12806a", "kai_s": "#7df9ff"}
beats = []


def W(text, word, n=1, off=0.0):
    ws = [re.sub(r"[^a-z0-9'-]", "", w.lower()) for w in text.split()]
    k = [i for i, w in enumerate(ws) if w == word.lower()]
    return "w%d%s" % (k[n - 1], ("%+g" % off) if off else "")


def beat(text, **kw):
    kw.setdefault("life", [0, 0])
    beats.append(dict(text=text, **kw))


def shot(at, on, size="medium", height="chest", az=0, **kw):
    return dict(at=at, on=on, size=size, height=height, az=az, **kw)


def do(who, verb, at=0, **kw):
    return dict(who=who, do=verb, at=at, **kw)


def talk(who, text, base="neutral"):
    """Mouth opens on every word."""
    out = []
    for i in range(len(text.split())):
        out += [do(who, "face", "w%d" % i, face="talk"), do(who, "face", "w%d+0.13" % i, face=base)]
    return out


def box(name, x, y, z, w, d, h):
    return dict(name=name, pos=[x, y, z], size=[w, d, h])


def hop_path(t0, t1, x0, y0, x1, y1, h, yaw, z0=0.0, z1=0.0, n=14, tilt=16):
    """A slow Moon jump: a rover path in an arc, nose up then nose down."""
    out = []
    for i in range(n + 1):
        u = i / n
        out.append([round(t0 + (t1 - t0) * u, 3), x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, yaw,
                    round(z0 + (z1 - z0) * u + 4 * h * u * (1 - u), 3), round(tilt * (1 - 2 * u), 2)])
    return out


def drive(t0, t1, x0, y0, x1, y1, yaw, n=16, bump=0.12):
    out = []
    for i in range(n + 1):
        u = i / n
        out.append([round(t0 + (t1 - t0) * u, 3), x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, yaw,
                    round(abs(math.sin(i * 1.9)) * bump, 3), round(math.sin(i * 2.3) * 1.6, 2)])
    return out


def rover(kind, name, path):
    return {"prop": "rover_" + kind, "name": name, "pos": path[0][1:3] + [path[0][4]], "yaw": path[0][3], "path": path}


# =================================================================== SCENE 1: the city that can't lose
# HOOK: the rover is already flying over the crater, straight at us, the glass city behind it
t = "In this universe, everyone lives on the Moon."
p = hop_path(-0.45, 1.15, -1.5, -50, 0.4, -9, 8.5, 0) + drive(1.2, 1.7, 0.4, -7.5, 3.5, -1, -12, n=6)
p2 = hop_path(0.7, 2.1, -7, -52, -6.5, -14, 7.5, 0) + drive(2.15, 3.0, -6.5, -12, -7, -4, 0, n=6)
clean = lambda q: [[0.0] + q[0][1:]] * (q[0][0] > 0) + [k for k in q if k[0] >= 0] if q[0][0] >= 0 else [[0.0] + min(q, key=lambda k: abs(k[0]))[1:]] + [k for k in q if k[0] > 0.05]
beat(t, set="moon_surface", look={"domes": False}, place={},
     props=[rover("blue", "racing rover", clean(p)), rover("red", "red rover", clean(p2)),
            {"prop": "dome_city", "name": "moon city", "pos": [6, -170, -2], "scale": 1.35}],
     frames=[box("landing", 0, -13, 0, 9, 4, 9), box("crater", -3, -33, 0, 18, 6, 17)],
     sfx=[["whoosh", 0.0, 0.7], ["engine", 0.0, 0.6], ["thud", 1.12, 0.9], ["engine", 1.0, 0.5]],
     shots=[shot(0, "prop:landing", 0.42, "ground", 0, world_az=True, amount=0.12, kick=1.13),
            shot(1.3, "prop:crater", 0.5, "ground", 38, world_az=True, amount=0.12)])

t = "There are 12 enormous cities,"
beat(t, set="moon_surface", look={"domes": False}, place={},
     props=[{"prop": "dome_city", "name": "cities", "pos": [0, -95, -2]},
            {"prop": "dome_city", "name": "city2", "pos": [-82, -190, -2]}, {"prop": "dome_city", "name": "city3", "pos": [92, -215, -2]}],
     frames=[box("all cities", 0, -110, 0, 100, 60, 46)],
     sfx=[["whoosh", 0.0, 0.5]],
     shots=[shot(0, "prop:all cities", "wide", "high", 0, el=None or 20, world_az=True, move="push", amount=0.3)])

t = "millions of people"
beat(t, set="dome_city", place={"mum": [-5, 2, 10], "lily": [0, 1, 0], "gran": [5, 2, -10]},
     do=[do("mum", "walk", 0, to=[-5, 6]), do("lily", "walk", 0, to=[0, 5]), do("gran", "wave", 0.1)],
     props=[{"prop": "hover_pod", "name": "car", "pos": [-30, -12, 8], "path": [[0, -26, -12, -90, 9, 0], [2.2, 24, -12, -90, 10, 0]]}],
     life=[0, 1], shots=[shot(0, ["mum", "lily", "gran"], "wide", "chest", 0, world_az=True, amount=0.2)])

t = "and one competition that decides which city gets to survive in luxury."
rows = [("blue", -5.8, 0.0, 6.2), ("gold", 1.6, 0.18, 8.0), ("red", 8.6, 0.34, 6.8)]
beat(t, set="moon_surface", place={},
     props=[rover(c, c + " rover", clean(hop_path(0.05 + d, 2.0 + d, x, -54, x, -13, h, 0) + drive(2.05 + d, 3.6 + d, x, -11, x * 1.1, 0, 0, n=8)))
            for c, x, d, h in rows],
     frames=[box("race", 1.4, -20, 0, 20, 8, 14)],
     sfx=[["engine", 0.0, 0.6], ["engine", 1.0, 0.6], ["thud", 2.02, 0.7], ["thud", 2.2, 0.6], ["thud", 2.36, 0.6]],
     shots=[shot(0, "prop:race", "wide", "ground", 28, world_az=True, amount=0.12),
            shot(W(t, "which", off=0.05), "prop:race", "wide", "ground", 0, world_az=True, amount=0.1, kick=2.1)])

t = "The winner gets unlimited power for a year."
beat(t, set="dome_city", look={"hall": True},
     place={"lily": [-5.0, 1.4, 4], "mum": [0, 2.4, 0], "gran": [5.2, 1.4, -4], "teach": [-9.4, -2, 10], "doc": [9.4, -2.4, -10]},
     do=[do(w, "pose", 0.05 + 0.05 * i, pose="both_arms_up", face="joy", keep=True) for i, w in enumerate(("lily", "mum", "gran", "teach", "doc"))]
        + [do(w, "hop", 0.3 + 0.2 * i) for i, w in enumerate(("lily", "gran", "mum", "doc"))],
     confetti=[{"at": 0.0, "area": [-9, -5, 9, 9], "z": 12, "n": 160, "dur": 3.0}],
     fireworks=[{"at": 0.2, "pos": [-10, -60, 60], "color": [CYAN, WHITE], "size": 11}, {"at": 0.9, "pos": [10, -60, 66], "color": [AMBER, "#ff6fb5"], "size": 12}],
     signs=[{"text": "POWER 100%", "pos": [0, -4, 11.4], "color": GREEN, "show": W(t, "unlimited"), "size": 1.05}],
     sfx=[["cheer", 0.0, 0.45, 1.8]], life=[0, 1],
     shots=[shot(0, ["lily", "mum", "gran"], "medium", "ground", 0, world_az=True, amount=0.12)])

t = "The loser gets switched off."
beat(t, set="moon_surface", look={"domes": False}, place={},
     props=[{"prop": "dome_city", "name": "loser city", "pos": [0, -90, -2], "hide": W(t, "switched")},
            {"prop": "dome_city_dark", "name": "dark city", "pos": [0, -90, -2], "show": W(t, "switched")}],
     frames=[box("whole city", 0, -90, -2, 84, 60, 44)],
     sfx=[["powerdown", W(t, "switched"), 0.9], ["thud", W(t, "switched"), 0.6]],
     shots=[shot(0, "prop:whole city", "wide", "chest", 0, world_az=True, amount=0.14, punch=W(t, "switched"))])

t = "There's no air on the Moon. None."
beat(t, set="moon_surface", place={"jax_s": [0, 0, 0]},
     do=[do("jax_s", "look", 0.05, turn=40), do("jax_s", "look", W(t, "on"), turn=-40), do("jax_s", "face", 0, face="worried"),
         do("jax_s", "pose", W(t, "none"), pose="shrug", face="shock", keep=True), do("jax_s", "look", W(t, "none"), turn=0)],
     shots=[shot(0, "jax_s", "wide", "high", 25, move="pull", amount=0.25), shot(W(t, "none", off=-0.06), "jax_s", "close", "chest", 5, amount=0.12)])

t = "So every city is built under a giant glass dome."
beat(t, set="moon_surface", look={"domes": False}, place={},
     props=[{"prop": "dome_city", "name": "glass dome", "pos": [0, -84, 0.6]}],
     frames=[box("dome top", 0, -84, 0, 48, 60, 44)],
     sfx=[["sparkle", W(t, "glass"), 0.35]],
     shots=[shot(0, "prop:dome top", 0.55, "chest", -26, world_az=True, amount=0.22)])

t = "Inside, you can breathe."
beat(t, set="dome_city", place={"boy": [-3.4, 3, 0], "dad": [0.2, 1.6, 0], "mum": [4, 2.6, 0]},
     do=[do("dad", "pose", 0.1, pose={"arms.raise": [62, 62], "torso.pitch": -9, "head.nod": -14}, face="happy", keep=True),
         do("boy", "pose", 0.3, pose={"arms.raise": [66, 66], "torso.pitch": -9, "head.nod": -14}, face="joy", keep=True),
         do("mum", "pose", 0.2, pose={"arms.raise": [40, 40], "torso.pitch": -7, "head.nod": -10}, face="happy", keep=True)],
     sfx=[["sparkle", W(t, "breathe"), 0.35]], life=[3, 4],
     shots=[shot(0, ["boy", "dad", "mum"], "medium", "chest", 0, world_az=True, amount=0.15)])

t = "There are schools, shopping centres"
beat(t, set="dome_city", place={"lily": [-25, -4.5, -20], "theo": [-34, -5, 20], "gran": [26, -5, 10], "mum": [34, -5, -20]},
     do=[do("lily", "walk", 0, to=[-26, 0]), do("theo", "wave", 0.1), do("gran", "hold", 0, item="lunch"), do("mum", "wave", W(t, "shopping"))],
     frames=[box("school", -30.5, -15, 0, 24, 2, 12), box("mall", 30.5, -15, 0, 24, 2, 12)],
     props=[{"prop": "hover_pod_teal", "name": "car", "pos": [10, -7, 6], "path": [[0, 48, -6, 90, 8, 0], [2.4, -4, -6, 90, 9, 0]]}],
     sfx=[["whoosh", W(t, "shopping"), 0.4]], life=[0, 0],
     shots=[shot(0, "prop:school", "wide", "chest", 12, world_az=True, amount=0.15),
            shot(W(t, "shopping", off=-0.05), "prop:mall", "wide", "chest", -12, world_az=True, amount=0.15)])

t = "and football stadiums."
beat(t, set="moon_stadium", place={"theo": [-2, -9, 160], "dex": [5, -12, 20]},
     do=[do("theo", "run", 0, to=[-1.4, -14]), do("dex", "wave", 0.1)],
     props=[{"prop": "soccer_ball", "name": "ball", "pos": [0, -16, 0]}], frames=[box("stadium", 0, -22, 0, 26, 4, 20)],
     sfx=[["cheer", 0.0, 0.5, 1.4]],
     shots=[shot(0, "prop:stadium", 0.62, "chest", 0, world_az=True, amount=0.2)])

t = "Although with Moon gravity, a goal kick comes down after half-time."
kick = W(t, "gravity", off=-0.15)
ball = [[0, 0.5, 1.3, 0, 0, 0], [kick, 0.5, 1.3, 0, 0, 0]] + [["w3%+g" % (-0.15 + 0.3 * i), 0.5 + 0.2 * i, 1.3 - 0.45 * i, 40 * i, 1.0 + 25 * (1 - math.exp(-0.16 * i)), -60 * i] for i in range(1, 19)]
beat(t, set="moon_stadium", place={"theo": [0, -1.2, 0], "dex": [-5.5, -5.4, 0], "milo": [6, -5, 0]},
     do=[do("theo", "pose", W(t, "with"), pose={"rleg.swing": -45, "torso.pitch": 8}, keep=True),
         do("theo", "pose", kick, pose={"rleg.swing": 82, "torso.pitch": -14, "larm.swing": 60}, face="grin", hold=0.35),
         do("theo", "pose", W(t, "kick"), pose={"head.nod": -34, "torso.pitch": -8, "rarm.swing": 150, "rarm.raise": -10}, face="neutral", keep=True),
         do("dex", "pose", W(t, "goal"), pose={"head.nod": -34, "torso.pitch": -8}, face="shock", keep=True),
         do("milo", "pose", W(t, "goal", off=0.1), pose={"head.nod": -34, "torso.pitch": -8}, face="shock", keep=True)],
     props=[{"prop": "soccer_ball", "name": "ball", "pos": [0.5, 1.3, 0], "path": ball}],
     signs=[{"text": "HALF-TIME", "pos": [0, -7, 10.6], "color": AMBER, "show": W(t, "half-time"), "size": 1.1}],
     frames=[box("sky ball", 1.0, -2, 0, 13, 3, 20)],
     sfx=[["thud", kick, 0.7], ["rise", kick, 0.45], ["cheer", W(t, "half-time"), 0.35, 1.5]],
     shots=[shot(0, "theo", "medium", "ground", 6, amount=0.12), shot(W(t, "goal", off=-0.05), "prop:sky ball", 0.6, "ground", 0, world_az=True, move="pull", amount=0.12),
            shot(W(t, "half-time", off=-0.1), ["dex", "theo", "milo"], "wide", "ground", 0, world_az=True, move="pull", amount=0.2)])

t = "But step outside, and you need a helmet and a tank."
beat(t, set="moon_surface", look={"airlock": True, "domes": False}, place={"mia_s": [18, -10.5, 0]},
     do=[do("mia_s", "walk", 0, to=[18, 0.5]), do("mia_s", "pose", W(t, "helmet"), pose={"arms.swing": [148, 148], "arms.raise": [-8, -8]}, face="happy", hold=0.55),
         do("mia_s", "turn", W(t, "tank", off=-0.15), yaw=150)],
     sfx=[["door_open", 0.0, 0.7], ["ding", W(t, "helmet"), 0.35], ["ui_pop", W(t, "tank"), 0.4]],
     shots=[shot(0, "mia_s", "wide", "chest", 0, amount=0.25), shot(W(t, "helmet", off=-0.12), "mia_s", "close", "chest", 10, amount=0.15),
            shot(W(t, "tank", off=-0.02), {"x": 18, "y": 0.5, "yaw": 0}, "medium", "chest", 0, amount=0.12)])

t = "One tank lasts six hours."
beat(t, set="moon_surface", look={"airlock": True, "domes": False}, place={"mia_s": [18, 0.5, 0]},
     timers={"mia_s": {"from": "06:00:00", "count": True, "rate": 1, "color": GREEN, "size": 1.0}},
     do=[do("mia_s", "pose", 0.0, pose={"larm.swing": 66, "larm.raise": -8, "head.nod": 12}, keep=True), do("mia_s", "face", 0, face="neutral"),
         do("mia_s", "face", W(t, "six"), face="worried")],
     signs=[{"text": "AIR 6:00", "over": "mia_s", "color": GREEN, "show": W(t, "lasts"), "size": 0.8, "z": 7.6}],
     sfx=[["ui_toggle", W(t, "tank"), 0.4]],
     shots=[shot(0, "mia_s", "medium", "chest", -12, amount=0.2)])

FANS = [[-13, -13], [0, -13], [13, -13]]
t = "The air is made by giant fans."
beat(t, set="fan_hall", place={"doc": [-3.5, -1, 170]},
     do=[do("doc", "walk", 0, to=[-3.5, -3.5]), do("doc", "turn", 0.9, yaw=20)],
     props=[{"prop": "air_fan", "name": "fans", "pos": [x, y, 0], "spin": [[0, 420]]} for x, y in FANS],
     frames=[box("fan wall", 0, -13, 0, 17, 2, 14)], sfx=[["engine", 0.0, 0.3], ["engine", 0.9, 0.3]],
     shots=[shot(0, "prop:fan wall", 0.62, "chest", 14, world_az=True, amount=0.2)])

t = "The fans need electricity."
beat(t, set="fan_hall", place={"doc": [6.6, -4.5, -15]},
     do=[do("doc", "look", 0.1, turn=30, nod=-10), do("doc", "face", W(t, "electricity"), face="worried"), do("doc", "shock", W(t, "electricity", off=0.35))],
     props=[{"prop": "air_fan", "name": "fans", "pos": [x, y, 0], "spin": [[0, 420], [W(t, "need"), 420], [W(t, "electricity", off=0.6), 40]]} for x, y in FANS],
     frames=[box("one fan", 0, -13, 0, 12, 2, 13)], sfx=[["powerdown", W(t, "electricity"), 0.6]],
     shots=[shot(0, "prop:one fan", 0.66, "ground", -14, world_az=True, amount=0.2)])

t = "So when a city loses the race, everyone has to pack up and leave."
fam = [("dad", -2.6, -5, 0), ("mum", 1.4, -6, 0), ("lily", 5.0, -7.4, 0), ("gran", -6.6, -7.6, 0), ("teach", -0.6, -10.2, 0)]
beat(t, set="dome_city", look="dome_night", place={w: [x, y, a] for w, x, y, a in fam},
     do=[do(w, "walk", 0, to=[x * 1.05, y + 13], stop=False) for w, x, y, a in fam] + [do(w, "hold", 0, item="suitcase", arm="down") for w, *_ in fam]
        + [do(w, "face", 0, face="sad") for w, *_ in fam],
     signs=[{"text": "RACE LOST", "pos": [0, -9, 12.5], "color": RED, "show": 0.05, "hide": W(t, "everyone"), "size": 1.2, "sfx": "ui_error"}], power_off=True, life=[0, 0], sfx=[["thud", 0.0, 0.4]],
     shots=[shot(0, ["dad", "mum", "lily", "gran"], "wide", "chest", 0, world_az=True, move="hold"),
            shot(W(t, "everyone", off=-0.05), "dad", "medium", "chest", 15, follow=True, amount=0.12)])

t = "Last year, it was Dome Nine."
beat(t, set="moon_surface", look={"domes": False}, place={"gran": [-1.9, 0, 0], "teach": [1.9, 0.4, 0]}, helmets={"gran": "#94a3b8", "teach": "#94a3b8"},
     props=[{"prop": "dome_city_dark", "name": "dome nine", "pos": [0, -88, -2]}],
     do=[do("gran", "face", 0, face="sad"), do("teach", "face", 0, face="cry")],
     signs=[{"text": "DOME 9", "pos": [0, -5, 11], "color": RED, "show": W(t, "dome"), "size": 1.3, "sfx": "ui_error"}],
     shots=[shot(0, ["gran", "teach"], "wide", "chest", 0, world_az=True, amount=0.15)])

t = "A whole city slept on other people's sofas."
sl = [("dad", -4.2, 3), ("lily", 4.2, 3), ("mum", -4.2, -3), ("teach", 4.2, -3), ("doc", -4.2, -9), ("zoe", 4.2, -9)]
beat(t, set="dome_city", look="dome_night", place=dict({w: [x, y, 0] for w, x, y in sl}, gran=[9.8, 5.4, 35]),
     do=[do(w, "sleep", 0, x=x + 1.4, y=y + 0.1, z=1.75, yaw=90, already=True) for w, x, y in sl]
        + [do("gran", "hold", 0, item="mug"), do("gran", "face", 0, face="angry"), do("gran", "look", W(t, "other"), turn=-22), do("gran", "nod", W(t, "sofas"))],
     props=[{"prop": "sofa" if i % 3 else "sofa_blue", "name": "sofas", "pos": [x, y, 0], "yaw": 0} for i, (w, x, y) in enumerate(sl)],
     frames=[box("all sofas", 0, -2, 0, 17, 12, 4)],
     sfx=[["whoosh", 0.0, 0.4], ["cloth", 0.2, 0.5]],
     shots=[shot(0, "prop:all sofas", "wide", "high", 0, world_az=True, amount=0.2), shot(W(t, "other", off=-0.05), "gran", "medium", "chest", 5, amount=0.15)])

t = "Citizens! The annual Moon Race begins tomorrow!"
crowd = [("dad", 2.4, 5), ("boy", -2.4, 4.6), ("mum", 7.2, 5), ("lily", -7.2, 5), ("teach", -4.8, 10.4), ("doc", 4.8, 10.4), ("gran", 0, 10.4), ("zoe", 9.6, 10.4), ("theo", -9.6, 10.4)]
beat(t, set="dome_city", place=dict({w: [x, y, 180] for w, x, y in crowd}, mayor=[0, -21.9, 0, -9.0]),
     do=talk("mayor", t, "happy") + [do("mayor", "pose", 0.05, pose="both_arms_up", hold=0.8), do("mayor", "point", W(t, "annual"), xy=[0, 10]),
         do("mayor", "pose", W(t, "tomorrow"), pose="both_arms_up", keep=True)]
        + [do(w, "pose", W(t, "tomorrow", off=0.35 + 0.03 * i), pose="both_arms_up", keep=True) for i, (w, *_) in enumerate(crowd)]
        + [do(w, "hop", W(t, "tomorrow", off=0.55 + 0.11 * i)) for i, (w, *_) in enumerate(crowd)],
     frames=[box("cheering crowd", 0, 7, 0, 13, 7, 7)],
     signs=[{"text": "MOON RACE", "pos": [0, -19.2, 9.75], "color": AMBER, "show": 0.0, "size": 0.6}],
     confetti=[{"at": W(t, "tomorrow", off=0.3), "area": [-10, -4, 10, 14], "z": 15, "n": 170, "dur": 2.6}],
     sfx=[["ding", 0.0, 0.3], ["cheer", W(t, "tomorrow", off=0.25), 0.7, 2.0]], life=[0, 0],
     shots=[shot(0, "mayor", "medium", "chest", 0, amount=0.15), shot(W(t, "moon", off=-0.05), "mayor", "close", "chest", 12, amount=0.12),
            shot(W(t, "tomorrow", off=0.12), "prop:cheering crowd", 0.5, "high", 180, world_az=True, el=20, move="pull", amount=0.14)])

t = "Dad, we're actually going to win this year, right?"
beat(t, set="dome_city", place={"boy": [-2.3, 3, -20], "dad": [2.5, 3, 20]}, lead=0.12,
     do=talk("boy", t, "happy") + [do("boy", "look", 0, nod=-12), do("boy", "hop", W(t, "actually")), do("boy", "pose", W(t, "win"), pose="both_arms_up", hold=0.8)],
     life=[0, 1], shots=[shot(0, ["boy", "dad"], "medium", "chest", 0, world_az=True, amount=0.1), shot(W(t, "win", off=-0.08), "boy", "close", "chest", 18, amount=0.15)])

t = "We haven't won in 40 years, son."
beat(t, set="dome_city", place={"boy": [-2.3, 3, -20], "dad": [2.5, 3, 15]}, lead=0.1,
     do=talk("dad", t, "sad") + [do("dad", "nod", 0.1), do("boy", "face", 0, face="happy"), do("boy", "face", W(t, "40"), face="sad"),
         do("boy", "pose", W(t, "years"), pose={"head.nod": 24, "torso.pitch": 8}, keep=True)],
     life=[0, 1], shots=[shot(0, "dad", "close", "chest", -8, amount=0.12), shot(W(t, "years", off=-0.06), ["boy", "dad"], "medium", "chest", 0, world_az=True, move="pull", amount=0.15)])

t = "This is Dome Twelve."
beat(t, set="moon_surface", look={"airlock": True, "domes": False}, place={}, lead=0.1, frames=[box("dome twelve", 20, -40, 0, 46, 20, 34)],
     sfx=[["whoosh", 0.0, 0.5]], shots=[shot(0, "prop:dome twelve", "wide", "chest", 10, world_az=True, amount=0.2)])

t = "Last year, they avoided last place by four seconds."
fin = W(t, "avoided")
beat(t, set="moon_surface", place={},
     props=[{"prop": "finish_ribbon", "name": "finish", "pos": [-3.8, -9, 0], "scale": 2.0},
            rover("blue", "blue rover", drive(0, 1.5, -4.4, -52, -4.2, -7, 0) + drive(1.55, 3.4, -4.2, -5, -6, 22, 0, n=8)),
            rover("red", "red rover", drive(0, 2.3, 5.5, -74, -0.5, -8, 5) + drive(2.35, 3.6, -0.5, -7, 2, 16, 0, n=6))],
     signs=[{"text": "+4 SEC", "pos": [-1, -7, 13], "color": AMBER, "show": W(t, "four"), "size": 2.2}],
     frames=[box("finish line", -3.8, -9, 0, 17, 3, 12)], sfx=[["engine", 0.0, 0.6], ["cheer", 1.2, 0.35, 1.4], ["engine", 1.3, 0.5]],
     shots=[shot(0, "prop:finish line", "wide", "ground", 0, world_az=True, amount=0.12), shot(W(t, "place", off=0.0), "prop:finish line", "wide", "chest", 26, world_az=True, amount=0.12)])

t = "This year, their batteries are empty."
beat(t, set="fan_hall", look={"power": "off"}, place={"mayor": [-2, -3, -10], "doc": [2.4, -3.4, 20]},
     props=[{"prop": "air_fan", "name": "fans", "pos": [x, y, 0], "spin": [[0, 50]]} for x, y in FANS],
     do=[do("mayor", "pose", W(t, "batteries"), pose="hands_on_head", face="shock", keep=True), do("doc", "pose", W(t, "empty"), pose="shrug", face="worried", keep=True)],
     signs=[{"text": "BATTERY 0%", "pos": [0, -6, 9.4], "color": RED, "show": W(t, "batteries"), "size": 0.95, "sfx": "ui_error"}],
     shots=[shot(0, ["mayor", "doc"], "medium", "chest", 0, world_az=True, amount=0.15)])

t = "If they come last, Dome Twelve goes dark for good."
beat(t, set="moon_surface", look={"domes": False}, place={},
     props=[{"prop": "dome_city", "name": "home city", "pos": [0, -86, -2], "hide": W(t, "dark")}, {"prop": "dome_city_dark", "name": "home dark", "pos": [0, -86, -2], "show": W(t, "dark")}],
     signs=[{"text": "DOME 12", "pos": [0, -36, 40], "color": CYAN, "show": W(t, "dome", off=-0.05), "size": 5.5, "hide": W(t, "dark")}],
     frames=[box("whole city", 0, -86, -2, 84, 60, 44)], sfx=[["powerdown", W(t, "dark"), 0.9]],
     shots=[shot(0, "prop:whole city", "wide", "chest", 14, world_az=True, amount=0.1), shot(W(t, "twelve", off=0.25), "prop:whole city", "wide", "chest", 0, world_az=True, move="pull", amount=0.1)])

# =================================================================== SCENE 2: the team
R1 = {"prop": "rover_blue_parked", "name": "vehicle", "pos": [-12, -7.5, 0], "yaw": -18}
R2 = {"prop": "rover_dark_parked", "name": "dark rover", "pos": [12, -7.5, 0], "yaw": 18}
t = "Their only hope was four teenagers."
hero = [("jax_s", -2.0, 0), ("mia_s", 2.0, 0), ("zane_s", -5.8, -1.6), ("kai_s", 5.8, -1.6)]
beat(t, set="moon_surface", look={"domes": False}, lead=0.35, place={w: [x, y - 6, 0] for w, x, y in hero},
     props=[{"prop": "dome_city", "name": "home", "pos": [0, -105, -2]}],
     do=[do(w, "walk", 0, to=[x, y + 1], stop=False) for w, x, y in hero] + [do(w, "face", 0, face="smug") for w, *_ in hero],
     sfx=[["whoosh", 0.0, 0.5], ["rise", 0.1, 0.4]],
     shots=[shot(0, [w for w, *_ in hero], "medium", "ground", 0, world_az=True, move="hold", pose_at=1.4)])

t = "Jax, the fastest driver."
beat(t, set="moon_garage", place={"jax": [-3.2, 0.6, -10]}, props=[R1, R2],
     do=[do("jax", "jump", 0.0, dy=1.6, height=2.2), do("jax", "pose", W(t, "fastest"), pose="flex_r", face="grin", keep=True)],
     signs=[{"text": "JAX", "over": "jax", "color": "#3b82f6", "show": 0.12, "size": 1.0, "z": 7.8}], sfx=[["whoosh", 0, 0.5]],
     shots=[shot(0, "jax", "medium", "ground", 14, amount=0.2)])

t = "Nobody can beat me on the lunar track."
beat(t, set="moon_garage", place={"jax": [-3.2, 2.2, -10], "mia": [3.6, 0.6, 30]}, props=[R1, R2], lead=0.1,
     do=talk("jax", t, "smug") + [do("jax", "pose", 0.05, pose="hips", keep=True), do("jax", "point", W(t, "me"), xy=[-3, 12]), do("mia", "pose", 0, pose="arms_crossed", face="sus", keep=True)],
     shots=[shot(0, "jax", "close", "chest", 8, amount=0.15)])

t = "Mia, the engineer."
beat(t, set="moon_garage", place={"mia": [3.6, 0.6, 5]}, props=[R1, R2],
     do=[do("mia", "hold", 0, item="spanner"), do("mia", "hop", 0.05), do("mia", "face", 0, face="grin")],
     signs=[{"text": "MIA", "over": "mia", "color": "#eab308", "show": 0.12, "size": 1.0, "z": 7.8}], sfx=[["whoosh", 0, 0.5], ["metal", W(t, "engineer"), 0.5]],
     shots=[shot(0, "mia", "medium", "ground", -14, amount=0.2)])

t = "Your vehicle broke down three times yesterday."
beat(t, set="moon_garage", place={"mia": [3.0, 2.4, 40], "jax": [-3.0, 2.2, -30]}, props=[R1, R2], lead=0.1,
     do=talk("mia", t, "sus") + [do("mia", "hold", 0, item="spanner", arm="down"), do("mia", "pose", W(t, "vehicle"), pose={"larm.swing": 80, "head.tilt": 6}, hold=0.7),
         do("jax", "face", 0, face="smug"), do("jax", "face", W(t, "broke"), face="worried")],
     signs=[{"text": "x3", "over": "mia", "color": RED, "show": W(t, "three"), "size": 1.2, "z": 7.4}],
     shots=[shot(0, "mia", "close", "chest", -18, amount=0.12), shot(W(t, "vehicle"), "prop:vehicle", "medium", "chest", 25, world_az=True, amount=0.12), shot(W(t, "three", off=-0.05), ["jax", "mia"], "medium", "chest", 0, world_az=True, amount=0.12)])

t = "Technical difficulties!"
beat(t, set="moon_garage", place={"mia": [4.6, 3.0, 40], "jax": [-1.2, 3.2, -10]}, lead=0.1,
     props=[dict(R1, pos=[-9.5, -7.0, 0]), R2,
            {"prop": "rover_wheel", "name": "wheel", "pos": [-6.6, -4.2, 0], "yaw": -18, "show": W(t, "difficulties", off=0.75),
             "path": [[W(t, "difficulties", off=0.75), -6.4, -4.0, -24, 2.75, 0], [W(t, "difficulties", off=0.95), -5.8, -2.6, -28, 1.15, -60],
                      [W(t, "difficulties", off=1.15), -5.2, -1.2, -34, 1.85, -110], [W(t, "difficulties", off=1.35), -4.4, 0.4, -40, 1.15, -170],
                      [W(t, "difficulties", off=2.3), 4.6, 8.0, -52, 1.15, -640]]}],
     do=talk("jax", t, "worried") + [do("jax", "pose", 0.05, pose="shrug", keep=True), do("jax", "look", W(t, "difficulties", off=0.95), turn=70),
         do("jax", "face", W(t, "difficulties", off=1.2), face="shock"), do("mia", "pose", W(t, "difficulties", off=1.2), pose="facepalm", face="sad", keep=True)],
     sfx=[["metal_heavy", W(t, "difficulties", off=0.75), 0.8], ["thud", W(t, "difficulties", off=0.95), 0.7], ["boing", W(t, "difficulties", off=1.15), 0.4], ["metal", W(t, "difficulties", off=1.35), 0.5]],
     frames=[box("wheel scene", -4.6, -1, 0, 12, 6, 7)],
     shots=[shot(0, "jax", "close", "chest", 6, amount=0.15), shot(W(t, "difficulties", off=0.6), "prop:wheel scene", 0.34, "chest", 0, world_az=True, amount=0.12)])

t = "Zane, the strategist, who had a map of every rock on the Moon."
MAP = {"prop": "holo_map", "name": "map", "pos": [3.6, 1.6, 0]}
beat(t, set="moon_garage", place={"zane": [0.0, 1.2, -25]}, props=[R1, R2, MAP], lead=0.12,
     do=[do("zane", "hop", 0.05), do("zane", "face", 0, face="smug"), do("zane", "pose", W(t, "strategist"), pose="hips", hold=0.9),
         do("zane", "pose", W(t, "map"), pose={"rarm.swing": 20, "rarm.raise": 74, "larm.swing": 0, "head.turn": 14}, face="happy", keep=True)],
     signs=[{"text": "ZANE", "over": "zane", "color": "#22c55e", "show": 0.15, "size": 1.0, "z": 7.8}], sfx=[["whoosh", 0, 0.5], ["sparkle", W(t, "map"), 0.4]],
     shots=[shot(0, "zane", "medium", "ground", 14, amount=0.15), shot(W(t, "map", off=-0.1), ["zane", "prop:map"], "medium", "chest", 0, world_az=True, amount=0.2)])

t = "Every rock."
beat(t, set="moon_garage", place={"zane": [0.0, 1.8, -20]}, props=[R1, R2, MAP], lead=0.08,
     do=talk("zane", t, "smug") + [do("zane", "nod", 0.1)], shots=[shot(0, "zane", "close", "chest", 6, amount=0.12)])

t = "I named that one Steve."
beat(t, set="moon_surface", place={"zane_s": [-5.4, 0.6, -20]},
     props=[{"prop": "steve", "name": "steve", "pos": [0.6, 0, 0], "yaw": 0}],
     do=talk("zane_s", t, "happy") + [do("zane_s", "point", W(t, "that"), xy=[0.6, 1.5]), do("zane_s", "wave", W(t, "steve", off=0.1), side="l")],
     sfx=[["ding", W(t, "steve"), 0.5]],
     shots=[shot(0, ["zane_s", "prop:steve"], "medium", "chest", 0, world_az=True, amount=0.15), shot(W(t, "steve", off=-0.05), "prop:steve", 0.3, "chest", 0, world_az=True, amount=0.12)])

t = "And then there was Kai. He'd arrived three days ago. Nobody knew from where."
beat(t, set="moon_garage", lead=0.45, look={"exposure": -0.35}, place={"kai": [9.4, -9.6, 40], "zane": [-7.4, 5.6, -120], "jax": [-2.4, 6.2, -150]}, props=[R1],
     do=[do("kai", "walk", 0.1, to=[2.0, -1.2]), do("kai", "hold", 0, item="kai_helmet_side", arm="down"), do("kai", "face", 0, face="blank"), do("kai", "turn", W(t, "arrived"), yaw=5),
         do("zane", "face", 0, face="sus"), do("jax", "face", 0, face="sus"), do("zane", "turn", W(t, "nobody", off=-0.2), yaw=-25), do("jax", "turn", W(t, "nobody", off=-0.15), yaw=25),
         do("jax", "pose", W(t, "knew"), pose="shrug", keep=True), do("zane", "pose", W(t, "knew", off=0.1), pose="shrug", keep=True)],
     sfx=[["whoosh", 0, 0.4], ["sparkle", W(t, "kai"), 0.4]],
     shots=[shot(0, "kai", "wide", "ground", 0, world_az=True, amount=0.2, follow=True), shot(W(t, "kai", off=0.3), "kai", "medium", "chest", 12, world_az=True, amount=0.2),
            shot(W(t, "nobody", off=-0.05), ["zane", "jax"], "medium", "chest", 0, world_az=True, amount=0.12)])

team = {"jax": [-5.6, 0.2, -50], "mia": [-3.4, 4.0, -70], "zane": [-7.6, 4.0, -65]}
t = "I know a shortcut nobody else knows."
beat(t, set="moon_garage", place={"kai": [2.0, 1.2, 10], "zane": [-3.2, 1.6, -40]}, props=[R1, R2], lead=0.45,
     do=[do("kai", "hold", 0, item="kai_helmet_side", arm="down"), do("zane", "face", 0, face="sus")] + talk("kai", t, "smug") + [do("kai", "pose", W(t, "shortcut"), pose={"larm.swing": 40, "larm.raise": 30, "head.tilt": 8}, hold=0.9)],
     shots=[shot(0, "kai", "medium", "chest", -8, amount=0.2), shot(W(t, "shortcut", off=-0.05), "kai", "close", "chest", 10, amount=0.15)])

t = "And why should we trust you?"
beat(t, set="moon_garage", place={"zane": [-2.6, 2.0, -15], "kai": [3.4, 2.4, 40]}, props=[R1, R2], lead=0.12,
     do=talk("zane", t, "sus") + [do("zane", "pose", 0.05, pose="arms_crossed", keep=True), do("kai", "face", 0, face="blank")],
     shots=[shot(0, "zane", "close", "chest", -8, amount=0.15)])

t = "Because I've already won this race."
beat(t, set="moon_garage", place={"kai": [2.0, 1.6, 0]}, props=[R1, R2], lead=0.35,
     do=[do("kai", "hold", 0, item="kai_helmet_side", arm="down")] + talk("kai", t, "smug") + [do("kai", "look", 0.05, turn=-10, nod=8), do("kai", "look", W(t, "already"), turn=0, nod=-3)],
     sfx=[["rise", 0.0, 0.3]],
     shots=[shot(0, "kai", "close", "chest", 6, amount=0.45), shot(W(t, "won", off=-0.05), "kai", "xclose", "chest", 0, amount=0.12)])

# everyone goes silent; a spanner floats down... clink
beat("", dur=1.95, after=0.2, set="moon_garage", place={"jax": [-3.6, 1.0, 0], "mia": [0, 1.8, 0], "zane": [3.6, 1.0, 0]},
     props=[R1, R2, {"prop": "spanner", "name": "spanner", "pos": [1.9, 5.0, 0],
                     "path": [[0, 1.75, 4.6, 0, 5.4, 10], [0.5, 1.85, 4.7, 30, 3.9, 40], [1.0, 1.9, 4.8, 60, 2.2, 65], [1.35, 1.95, 4.9, 80, 0.5, 85], [1.42, 1.95, 4.9, 84, 0.1, 90],
                              [1.52, 2.0, 5.0, 96, 0.5, 88], [1.62, 2.05, 5.0, 104, 0.1, 90]]}],
     do=[do(w, "face", 0, face="shock") for w in ("jax", "mia", "zane")] + [do("mia", "look", 0.5, nod=16), do("jax", "look", 0.7, turn=-30), do("zane", "look", 0.75, turn=30)],
     sfx=[["metal", 1.42, 0.8], ["metal", 1.62, 0.4]],
     shots=[shot(0, ["jax", "mia", "zane"], "medium", "chest", 0, world_az=True, amount=0.2)])

t = "I've got a list of every winner ever. You're not on it."
beat(t, set="moon_garage", place={"zane": [-2.4, 1.8, -12], "kai": [3.6, 1.8, 30]}, props=[R1, R2], lead=0.12,
     do=[do("zane", "hold", 0, item="homework")] + talk("zane", t, "sus") + [do("zane", "look", W(t, "list"), nod=10), do("zane", "look", W(t, "you're"), turn=-28), do("kai", "hold", 0, item="kai_helmet_side", arm="down"), do("kai", "face", 0, face="smug")],
     signs=[{"text": "ALL WINNERS", "over": "zane", "color": AMBER, "show": W(t, "list"), "hide": W(t, "you're", off=-0.05), "size": 0.42, "z": 7.0}],
     sfx=[["cloth", 0.05, 0.6], ["ui_error", W(t, "not"), 0.35]],
     shots=[shot(0, "zane", "medium", "chest", 8, amount=0.15), shot(W(t, "you're", off=-0.05), ["zane", "kai"], "medium", "chest", 0, world_az=True, amount=0.12)])

t = "Then you need an older list."
beat(t, set="moon_garage", place={"kai": [2.0, 1.6, 0]}, props=[R1, R2], lead=0.2,
     do=[do("kai", "hold", 0, item="kai_helmet_side", arm="down")] + talk("kai", t, "smug") + [do("kai", "look", W(t, "older"), turn=14)],
     shots=[shot(0, "kai", "close", "chest", -8, amount=0.2)])

t = "This isn't from any dome I know. Where did you get it?"
beat(t, set="moon_garage", not_shown={"dome": "she only mentions other domes; the strange helmet is the picture"}, place={"mia": [-1.8, 2.0, -15], "kai": [3.0, 1.4, 35]}, props=[R1, R2], lead=0.55,
     do=[do("mia", "hold", 0, item="kai_helmet_side", arm="down"), do("mia", "pose", 0.03, pose={"rarm.swing": 34, "rarm.raise": 6}, keep=True)] + talk("mia", t, "worried") + [do("mia", "look", 0, nod=14), do("mia", "look", W(t, "where"), turn=-35), do("kai", "face", 0, face="blank")],
     sfx=[["sparkle", 0.1, 0.45]],
     shots=[shot(0, "mia", "medium", "chest", 4, amount=0.25), shot(W(t, "from", off=0.1), "mia", 0.72, "chest", 10, amount=0.15),
            shot(W(t, "where", off=-0.05), ["mia", "kai"], "medium", "chest", 0, world_az=True, amount=0.12)])

t = "It was first prize."
beat(t, set="moon_garage", place={"kai": [2.0, 1.6, 5]}, props=[R1, R2], lead=0.3,
     do=talk("kai", t, "smug"), shots=[shot(0, "kai", "close", "chest", 0, amount=0.35)])

t = "Nobody trusted him. But the race needs four drivers, and they only had three."
beat(t, set="moon_garage", place={"jax": [-5.4, 1.0, -8], "zane": [-0.8, 1.6, 0], "mia": [3.8, 1.0, 8], "kai": [11.2, 1.0, 10]}, props=[R1, R2], lead=0.35,
     do=[do("jax", "pose", 0, pose="arms_crossed", face="sus", keep=True), do("zane", "pose", 0.05, pose="hips", face="sus", keep=True), do("mia", "pose", 0.1, pose="arms_crossed", face="sus", keep=True),
         do("kai", "face", 0, face="blank"), do("kai", "hold", 0, item="kai_helmet_side", arm="down"), do("jax", "look", 0.2, turn=-28), do("zane", "look", 0.25, turn=-28), do("mia", "look", 0.3, turn=-28),
         do("kai", "face", W(t, "only"), face="smug")]
        + [do(w, "look", W(t, "race"), turn=0) for w in ("jax", "zane", "mia")] + [do(w, "face", W(t, "four"), face="worried") for w in ("jax", "zane", "mia")],
     signs=[{"text": n, "over": w, "color": CYAN, "show": W(t, "four", off=0.12 * i), "size": 0.9, "z": 7.2, "sfx": "ui_pop"} for i, (w, n) in enumerate((("jax", "1"), ("zane", "2"), ("mia", "3")))]
           + [{"text": "4?", "over": "kai", "color": AMBER, "show": W(t, "three", off=-0.15), "size": 0.9, "z": 7.2, "sfx": "ding"}],
     shots=[shot(0, ["jax", "zane", "mia"], "medium", "chest", 0, world_az=True, amount=0.12), shot(W(t, "race", off=-0.1), ["jax", "zane", "mia"], "medium", "ground", 0, world_az=True, amount=0.12),
            shot(W(t, "only", off=-0.05), "kai", "medium", "chest", 0, amount=0.2)])

# =================================================================== SCENE 3: the night before
SEATED = {"boy": [-2.7, -4.9, 0], "jax": [2.7, -4.9, 0]}
SIT = [do("boy", "sit", 0, on="ledge1", already=True), do("jax", "sit", 0, on="ledge2", already=True)]
EARTH = [box("night window", 0, -6, 0, 12, 3, 14)]
t = "Jax? If we lose, where do we sleep?"
beat(t, set="dome_edge", lead=1.15, not_shown={"sleep": "a worried question; the sofas showed it in scene 1"}, place=SEATED, frames=EARTH,
     do=SIT + talk("boy", t, "sad") + [do("boy", "look", 1.0, turn=-34), do("boy", "look", W(t, "where"), nod=14), do("jax", "look", W(t, "lose"), turn=32), do("jax", "face", W(t, "lose"), face="worried")],
     sfx=[["whoosh", 0, 0.3]],
     shots=[shot(0, "prop:night window", 0.62, "chest", 0, world_az=True, amount=0.2), shot(W(t, "if", off=-0.05), "boy", "close", "chest", 10, amount=0.15)])

t = "We're not going to lose."
beat(t, set="dome_edge", lead=0.25, place=SEATED, do=SIT + talk("jax", t, "happy") + [do("jax", "look", 0, turn=30), do("boy", "face", 0, face="sad"), do("boy", "look", 0, turn=-20)],
     shots=[shot(0, ["boy", "jax"], "medium", "chest", 0, world_az=True, amount=0.15)])

t = "You came eleventh last year."
beat(t, set="dome_edge", lead=0.15, place=SEATED, do=SIT + talk("boy", t, "sus") + [do("boy", "look", 0, turn=-30), do("jax", "face", 0, face="happy")],
     shots=[shot(0, "boy", "close", "chest", 14, amount=0.15)])

t = "Eleventh is basically tenth."
beat(t, set="dome_edge", lead=0.15, place=SEATED, do=SIT + talk("jax", t, "grin") + [do("jax", "pose", W(t, "basically"), pose={"arms.raise": [48, 48], "head.tilt": 14}, hold=0.7), do("boy", "face", W(t, "tenth"), face="joy")],
     sfx=[["ui_confirm", W(t, "tenth"), 0.3]], shots=[shot(0, "jax", "close", "chest", -10, amount=0.15)])

t = "Take my torch. In case it gets dark out there."
beat(t, set="dome_edge", lead=0.7, place=SEATED,
     do=SIT + talk("boy", t, "happy") + [do("boy", "hold", 0.25, item="torch", until=W(t, "in", off=0.2)), do("boy", "look", 0.4, turn=-30), do("jax", "look", 0.5, turn=30),
         do("jax", "hold", W(t, "in", off=0.2), item="torch"), do("jax", "face", W(t, "in", off=0.1), face="happy"), do("jax", "look", W(t, "dark"), turn=0, nod=12)],
     sfx=[["ui_toggle", 0.3, 0.6], ["sparkle", 0.35, 0.35]],
     shots=[shot(0, "boy", "medium", "chest", -14, amount=0.15), shot(W(t, "in", off=-0.02), ["boy", "jax"], "medium", "chest", 0, world_az=True, amount=0.15)])

t = "It was the smallest light on the Moon. Remember it."
beat(t, set="dome_edge", lead=0.6, look={"exposure": -0.5}, place={"boy": SEATED["boy"], "jax": SEATED["jax"]},
     do=SIT + [do("jax", "hold", 0, item="torch"), do("jax", "face", 0, face="neutral"), do("jax", "look", 0.1, nod=12), do("boy", "look", 0.1, turn=-24), do("boy", "face", 0, face="happy"),
               do("jax", "look", W(t, "remember"), nod=-6)],
     frames=EARTH, sfx=[["sparkle", W(t, "remember", off=0.5), 0.45]],
     shots=[shot(0, "jax", 0.5, "chest", -16, amount=0.3), shot(W(t, "moon", off=0.1), ["boy", "jax"], "medium", "chest", 0, world_az=True, move="pull", amount=0.12),
            shot(W(t, "remember", off=0.75), "prop:night window", 0.62, "chest", 0, world_az=True, move="pull", amount=0.25)])

for b in beats:                                                        # city blackout beats keep their own look
    b.pop("followers", None) if not b.get("followers") else None
    if b.pop("power_off", None):
        b["look"] = {"power": "off", "title": "DOME NINE", "number": "9", "exposure": 0.12, "sun": {"energy": 1.3, "color": "#aebcff"}, "ambient": {"color": "#5f74c8", "strength": 0.5}}
    if b.get("look") == "dome_night":
        b["look"] = {"exposure": 0.4, "sun": {"az": -25.0, "energy": 1.9, "color": "#aebcff"}, "ambient": {"color": "#5f74c8", "strength": 0.55}}
plan = {
    "caption_base": 0.72,      # a little lower than usual: clear of the eyes in close-ups
    "cast": {"jax": "jax", "mia": "mia", "zane": "zane", "kai": "kai_moon", "boy": "moon_boy", "dad": "dad", "mayor": "mayor", "mum": "mom",
             "gran": "grandma", "lily": "lily", "teach": "teacher", "doc": "doctor", "theo": "theo", "dex": "dex", "milo": "milo", "zoe": "zoe",
             "jax_s": "jax_suit", "mia_s": "mia_suit", "zane_s": "zane_suit", "kai_s": "kai_suit",
             "_no_kai": "kai", "_no_ben": "ben", "_no_red": "red"},       # look-alikes stay out of the crowd
    "belly": False, "helmets": SUIT, "beats": beats,
}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), indent=1)
words = " ".join(b["text"] for b in beats).split()
script = open(os.path.join(CLIP, "script.txt"), encoding="utf8").read().split()
print(len(beats), "beats;", "words match the recording" if words == script else "WORDS DIFFER: %s" % [(a, b) for a, b in zip(words, script) if a != b][:4])
