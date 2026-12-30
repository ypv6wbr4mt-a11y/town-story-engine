"""Writes bounce/clips/moon_race/plan.json: the whole of "The 24-Hour Moon Race" in one video (6:23, Adam reads it all).

    python audio_tools/cast_voices.py bounce/clips/moon_race examples/moon_race/voices.json
    python examples/moon_race/make_plan.py

Scenes 1-3 come word for word from examples/moon_race_1/plan.json (their pictures are kept: the staging runs on the old word
times and captions.json holds Adam's real ones). Scenes 4-8 are staged here. Script: in-this-world/stories/moon-race.md.
"""
import json
import os
import shutil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.join(ROOT, "examples", "moon_race_1")
exec(open(os.path.join(P1, "make_plan.py"), encoding="utf8").read().split("# =================================================================== SCENE 1")[0])
CLIP = os.path.join(ROOT, "bounce", "clips", "moon_race")
old = json.load(open(os.path.join(P1, "plan.json"), encoding="utf8"))
beats.extend(old["beats"])
N1 = len(beats)
SUIT = dict(SUIT, vex="#f0b323")
NOD = {"domes": False}
clean = lambda q: [[0.0] + q[0][1:]] * (q[0][0] > 0) + [k for k in q if k[0] >= 0] if q[0][0] >= 0 else [[0.0] + min(q, key=lambda k: abs(k[0]))[1:]] + [k for k in q if k[0] > 0.05]


def sd(name, cx, cy, cz, w, d, h):
    return dict(name=name, pos=[cx, cy, cz], size=[w, d, h])


# ---------------------------------------------------------------- inside the rovers
SEAT = {"jax_s": ("cab_l", [-2.75, .2, 0]), "mia_s": ("cab_r", [2.75, .2, 0]), "zane_s": ("cab_mid", [0, -3.3, 0]), "kai_s": ("cab_one", [0, .2, 0]), "vex": ("cab_one", [0, .2, 0])}


def cabin(t, who, base="neutral", crew=("jax_s", "mia_s", "zane_s"), out="moon", alarm=False, speed=42, size="medium", acts=(), others="neutral", mute=False, **kw):
    crew = (who,) if who in ("kai_s", "vex") else crew
    lk = {"out": out, "trim": {"kai_s": "#2a3347", "vex": "#f0b323"}.get(who, "#2f6fed")}
    if who in ("kai_s", "vex"):
        lk["single"] = True
    if alarm:
        lk["alarm"] = True
    do_ = [do(w, "sit", 0, on=SEAT[w][0], already=True) for w in crew]
    do_ += [do(w, "face", 0, face=others) for w in crew if w != who]
    if who != "jax_s" and "jax_s" in crew or who in ("kai_s", "vex") or who == "jax_s":
        d = who if who in ("kai_s", "vex") else "jax_s"
        if not any(a["who"] == d and a["do"] in ("hold", "pose") for a in acts):
            do_.append(do(d, "pose", 0, pose={"arms.swing": [52, 52], "arms.raise": [-6, -6]}, keep=True))
    if not mute:
        do_ += talk(who, t, base)
    pr = kw.pop("props", [])
    y0 = 130
    pr = pr + [{"prop": "speed_tunnel" if out == "tunnel" else "speed_track", "name": "rushing past", "pos": [0, y0, -2], "path": [[0, 0, y0, 0, -2, 0], [6, 0, y0 - 6 * speed, 0, -2, 0]]}]
    sh = kw.pop("shots", None) or [shot(0, who, size, "chest", {"jax_s": 8, "mia_s": -8}.get(who, 5), amount=.18)]
    for q in sh:                                       # two or three people: a tight picture of the crew, not of the bonnet
        if isinstance(q["on"], list):
            q.update(on="prop:crew", size="wide")
    kw["frames"] = kw.get("frames", []) + [sd("crew", 0, -.5, 1.6, 8.6, 3, 6.6)]
    kw.setdefault("sfx", [["engine", 0.0, .3]])
    beat(t, set="rover_cabin", look=lk, place={w: SEAT[w][1] for w in crew}, do=do_ + list(acts), props=pr, shots=sh, **kw)


def line(names, y, dy=0, x0=-18.5, dx=7.4):
    return [(n, x0 + i * dx, y + dy) for i, n in enumerate(names)]


GRID = line(["green", "vex", "team", "kai", "red", "purple"], -17) + line(["white", "orange", "teal", "pink", "blue", "gold"], -32, x0=-16)
RACE = lambda k: "rover_" + k


def rv(k, path, name=None):
    return {"prop": RACE(k), "name": name or k + " rover", "pos": path[0][1:3] + [path[0][4]], "yaw": path[0][3], "path": path}


def park(k, x, y, yaw=0, name=None, z=0):
    return {"prop": RACE(k), "name": name or k + " rover", "pos": [x, y, z], "yaw": yaw}


def swap(name, seq, pos, **k):
    """[(prop, from), ...]: one prop after the other in the same spot."""
    out = []
    for i, (p, t0) in enumerate(seq):
        d = {"prop": p, "name": name, "pos": pos, **k}
        if t0:
            d["show"] = t0
        if i + 1 < len(seq):
            d["hide"] = seq[i + 1][1]
        out.append(d)
    return out


# =================================================================== SCENE 4: the race begins
t = "12 cities. 24 hours. One lap of the Moon."
L4 = 2.6
beat(t, set="moon_start", lead=L4, place={},
     props=[{"prop": "hall_door", "name": "airlock doors", "pos": [s * 11, -60, 0], "path": [[0, s * 11, -60, 0, 0, 0], [.25, s * 11, -60, 0, 0, 0], [1.7, s * 32.5, -60, 0, 0, 0]]} for s in (-1, 1)]
          + [rv(n, [[0, x, y - 49, 0, 0, 0]] + drive(.8 + .04 * i, 3.6 + .04 * i, x, y - 49, x, y, 0, n=14)) for i, (n, x, y) in enumerate(GRID)],
     signs=[{"text": "24 HOURS", "pos": [0, -11, 11.5], "color": AMBER, "show": W(t, "24", off=-.02), "size": 1.9}],
     frames=[sd("launch hall", 0, -56, 0, 25, 6, 24), sd("start line", 0, -20, 0, 34, 8, 20), sd("arch", 0, -16, 0, 17, 6, 17)],
     sfx=[["metal_heavy", .2, .9], ["engine", .8, .6], ["cheer", 1.0, .45, 3.0], ["thud", 1.7, .6]],
     shots=[shot(0, "prop:launch hall", "wide", "ground", 0, world_az=True, move="push", amount=.25),
            shot(1.75, "prop:start line", "wide", "high", 24, world_az=True, el=20, amount=.2),
            shot(L4 + .75, "prop:arch", "wide", "ground", 0, world_az=True, amount=.15)])

t = "And every six hours, an air station, where you refill your tank."
beat(t, set="moon_surface", look=NOD, lead=.1, place={"mia_s": [-1.2, -1, 25], "jax_s": [2.6, 0, -10]},
     props=[{"prop": "air_station", "name": "air station", "pos": [-9, -10, 0], "yaw": -10}, rv("team", drive(0, 1.3, 9, -44, 8, -8, -8, n=8), name="rover")],
     do=[do("mia_s", "face", 0, face="happy"), do("mia_s", "point", W(t, "air"), xy=[-9, -8]), do("jax_s", "face", 0, face="neutral"), do("mia_s", "look", W(t, "refill"), turn=-30), do("jax_s", "pose", W(t, "tank"), pose="thumbs_up" if False else "hips", keep=True)],
     signs=[{"text": "EVERY 6 HOURS", "pos": [-4.5, -5, 13.4], "color": GREEN, "show": W(t, "six"), "hide": W(t, "where", off=-.05), "size": 1.0}],
     frames=[sd("station view", -5, -6, 0, 20, 5, 14)], sfx=[["engine", 0, .4], ["ding", W(t, "tank"), .4]],
     shots=[shot(0, "prop:station view", "wide", "chest", 10, world_az=True, amount=.2), shot(W(t, "where", off=-.05), ["mia_s", "jax_s"], "medium", "chest", 0, world_az=True, amount=.15)])

t = "Miss one, and you're out."
beat(t, set="moon_surface", look=NOD, lead=.08, place={"dex": [-1.6, .5, 0]}, helmets={"dex": "#94a3b8"},
     props=[park("red", 3.6, -7, -20, name="stopped rover")], do=[do("dex", "face", 0, face="shock"), do("dex", "pose", W(t, "miss"), pose="hands_on_head", face="shock", keep=True)],
     frames=[sd("out view", 1.4, -2, 0, 9.5, 5, 11)], signs=[{"text": "OUT", "pos": [2.3, -3, 10.2], "color": RED, "show": W(t, "out", off=-.05), "size": 2.1, "sfx": "ui_error"}],
     shots=[shot(0, "prop:out view", "wide", "chest", 0, world_az=True, amount=.15)])

t = "That's Vex, from Dome One."
others = [q for q in GRID if q[0] not in ("vex",)]
beat(t, set="moon_start", lead=.8, place={}, not_shown={"dome": "the line only says where she is from; her gold rover is the picture"},
     props=[park(n, x, y) for n, x, y in others] + [rv("vex", drive(0, .8, -11.1, -44, -9.6, -8, 0, n=6) + drive(.9, 4, -9.6, -7, -9.6, -6.4, 0, n=5), name="vex")],
     frames=[sd("gold", -8.4, -7, 0, 11, 6, 9)], sfx=[["engine", 0, .8], ["cheer", .2, .3, 1.5]],
     shots=[shot(0, "prop:gold", "wide", "ground", 16, world_az=True, amount=.25)])

t = "She's won nine years in a row."
beat(t, set="moon_start", lead=.05, place={"vex": [-3, 1, 5]}, props=[park("vex", 4, -7, -14)] + [park(n, x, y - 6) for n, x, y in GRID[6:]],
     do=[do("vex", "pose", 0, pose="arms_crossed", face="smug", keep=True), do("vex", "look", W(t, "nine"), turn=12, nod=-6)],
     signs=[{"text": "9 WINS", "over": "vex", "color": AMBER, "show": W(t, "nine"), "size": 1.0, "z": 7.8}],
     shots=[shot(0, "vex", "medium", "ground", 10, amount=.2)])

t = "Enjoy the dark, Dome Twelve."
beat(t, set="moon_start", lead=.3, place={"vex": [-3, 1, 5]}, not_shown={"dome": "she is talking to the Dome Twelve team"}, props=[park("vex", 4, -7, -14)] + [park(n, x, y - 6) for n, x, y in GRID[6:]],
     do=[do("vex", "face", 0, face="smug"), do("vex", "pose", 0, pose="hips", keep=True)] + talk("vex", t, "smug") + [do("vex", "wave", W(t, "dome"), side="r")],
     shots=[shot(0, "vex", "close", "chest", -10, amount=.2)])

t = "3… 2… 1…"
beat(t, set="moon_start", lead=.7, place={}, props=[park(n, x, y) for n, x, y in GRID],
     signs=[{"text": n, "pos": [0, -10, 11.5], "color": c, "show": "w%d" % i, **({"hide": "w%d" % (i + 1)} if i < 2 else {}), "size": 4.4} for i, (n, c) in enumerate((("3", RED), ("2", AMBER), ("1", GREEN)))],
     frames=[sd("grid", 0, -18, 0, 30, 6, 26), sd("grid close", -3.7, -16, 0, 15, 5, 7), sd("grid full", 0, -15, 0, 17, 6, 17)],
     sfx=[["engine", 0, .5], ["engine", .9, .6], ["cheer", 0.0, .3, 2.0]],
     shots=[shot(0, "prop:grid full", "wide", "ground", 0, world_az=True, amount=.15)])

beat("", dur=3.0, after=.12, set="moon_start", place={},                                              # GO: all twelve launch
     props=[rv(n, [[0, x, y, 0, 0, 0]] + hop_path(.05 + .04 * (i % 6) + .22 * (i // 6), 1.35 + .05 * (i % 5) + .25 * (i // 6), x, y, x * 1.05, y + 38, 6.0 + (i * 7) % 5, 0, tilt=13)
               + drive(1.5 + .3 * (i // 6), 2.6 + .3 * (i // 6), x * 1.05, y + 40, x * 1.15, y + 84, 0, n=5)) for i, (n, x, y) in enumerate(GRID)],
     signs=[{"text": "GO!", "pos": [0, -10, 12.5], "color": GREEN, "show": 0.0, "size": 4.0, "sfx": "ding"}],
     frames=[sd("launch", 0, -12, 0, 20, 6, 20), sd("launch side", 0, 4, 0, 26, 8, 14)], sfx=[["whoosh", 0, .9], ["rise", 0, .5], ["cheer", .1, .5, 2.4], ["engine", 1.2, .9], ["thud", 1.4, .8], ["thud", 1.65, .6]],
     shots=[shot(0, "prop:launch", "wide", "ground", 0, world_az=True, amount=.15, kick=.1), shot(1.05, "prop:launch side", "wide", "ground", 32, world_az=True, amount=.15, kick=1.4)])

t = "There's no sound on the Moon."
beat(t, set="moon_surface", place={}, props=[rv("team", drive(0, 3, -4, -30, 3, -5, 12, n=14), name="team rover"), rv("orange", drive(0, 3, 6, -52, 10, -19, 6, n=12)), rv("teal", drive(0, 3, -9, -66, -8, -28, 6, n=12))],
     frames=[sd("run", 0, -12, 0, 14, 8, 10)], sfx=[["whoosh", 0, .3]], shots=[shot(0, "prop:run", "wide", "ground", 18, world_az=True, amount=.15)])
t = "So the drivers talk by radio, and the only engine you hear is your own."
cabin(t, "jax_s", "smug", mute=True, others="happy", lead=.06, sfx=[["ui_toggle", W(t, "radio"), .5], ["engine", W(t, "only"), .7], ["engine", W(t, "your"), .7]],
      acts=[do("mia_s", "look", .3, turn=30), do("mia_s", "face", W(t, "drivers"), face="talk"), do("mia_s", "face", W(t, "talk"), face="happy"), do("zane_s", "look", W(t, "radio"), turn=-20), do("jax_s", "face", W(t, "engine"), face="grin")],
      shots=[shot(0, ["jax_s", "mia_s"], "medium", "chest", 0, world_az=True, amount=.2), shot(W(t, "only", off=-.05), "jax_s", "close", "chest", 10, amount=.2)])

t = "Things weigh six times less here. So when you jump, you really jump."
J = hop_path(1.35, 4.4, -4, -56, 2, -8, 15, 6, tilt=20, n=22)
beat(t, set="moon_surface", look=NOD, lead=.4, place={}, props=[rv("team", drive(0, 1.3, -5, -86, -4, -56, 6, n=8) + J, name="jump rover"), rv("green", drive(0, 1.6, 9, -98, 10, -66, 0, n=8) + hop_path(1.7, 4.4, 10, -66, 13, -14, 11, 0, tilt=16, n=18))],
     frames=[sd("air time", 1, -34, 0, 22, 10, 26)], sfx=[["engine", 0, .6], ["rise", 1.4, .6], ["whoosh", W(t, "jump"), .6]],
     shots=[shot(0, "prop:air time", "wide", "ground", 20, world_az=True, amount=.15), shot(W(t, "jump", 1, .1), "prop:air time", "wide", "ground", -30, world_az=True, move="pull", amount=.15)])

t = "I've got time for a sandwich."
cabin(t, "zane_s", "happy", lead=.75, speed=14, acts=[do("zane_s", "hold", 0, item="sandwich"), do("jax_s", "look", W(t, "time"), turn=-20), do("jax_s", "face", W(t, "sandwich"), face="sus")], others="happy",
      shots=[shot(0, "zane_s", "medium", "chest", 4, amount=.18), shot(W(t, "sandwich", off=-.08), ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.12)])

t = "They passed one team on a ridge,"
beat(t, set="moon_surface", look=NOD, lead=.7, place={}, props=[rv("team", drive(0, 2.2, 5, -46, 4, -3, 0, n=14), name="team rover"), rv("purple", drive(0, 2.2, -5, -28, -5.5, -14, 0, n=10))],
     signs=[{"text": "11TH", "pos": [0, -10, 11.5], "color": AMBER, "show": W(t, "passed"), "size": 1.9, "sfx": "ui_pop"}], frames=[sd("pass one", 0, -9, 0, 14, 8, 15)], sfx=[["whoosh", .3, .6], ["engine", .2, .6]],
     shots=[shot(0, "prop:pass one", "wide", "ground", -14, world_az=True, amount=.12)])
t = "two in a crater,"
beat(t, set="moon_surface", place={}, look=NOD, props=[rv("team", clean(hop_path(-.4, 1.25, -2, -58, 3, -8, 9, 4, n=12)), name="team rover"), rv("green", drive(0, 1.6, -7, -38, -8, -33, 0, z0 := 6) if False else [[0, -8, -36, 20, -5.6, 8], [1.5, -7, -31, 20, -5.4, 8]]), rv("white", [[0, 8, -37, -14, -5.6, 6], [1.5, 7, -32, -14, -5.5, 6]])] if False else
     [rv("team", [[k[0], *k[1:]] for k in hop_path(0, 1.2, -2, -52, 3, -8, 8, 4, n=12)], name="team rover"), rv("green", [[0, -8, -36, 20, -5.6, 8], [1.5, -7, -31, 20, -5.4, 8]]), rv("white", [[0, 8, -37, -14, -5.6, 6], [1.5, 7, -32, -14, -5.5, 6]])],
     signs=[{"text": "9TH", "pos": [0, -12, 16], "color": AMBER, "show": 0.05, "size": 1.9, "sfx": "ui_pop"}], frames=[sd("crater hop", 0, -24, -3, 20, 10, 22)], sfx=[["whoosh", 0, .7]],
     shots=[shot(0, "prop:crater hop", "wide", "high", 16, world_az=True, el=18, amount=.1)])
t = "and three in a cloud of dust."
beat(t, set="moon_surface", place={}, look=NOD, props=[rv("team", drive(0, 2, 0, -40, -.6, -3, 0, n=12), name="team rover")] + [rv(n, drive(0, 2, x * .8, -30, x * .8, -14 - i * 3, 0, n=9)) for i, (n, x) in enumerate((("orange", -9), ("pink", 8.5), ("teal", 15.5)))],
     confetti=[{"at": 0.0, "area": [-14, -26, 16, -8], "z": 5, "n": 260, "dur": 2.4, "colors": ["#c9ccd4", "#a9abb3", "#8d9099"]}],
     signs=[{"text": "2ND", "pos": [0, -10, 11.5], "color": GREEN, "show": W(t, "cloud"), "size": 1.9, "sfx": "ding"}], frames=[sd("dust pass", 0, -8, 0, 14.5, 8, 14)], sfx=[["engine", 0, .7], ["whoosh", .3, .6]],
     shots=[shot(0, "prop:dust pass", "wide", "ground", 10, world_az=True, amount=.12)])

t = "Left at Steve!"
cabin(t, "zane_s", "happy", lead=.35, others="happy", acts=[do("zane_s", "point", W(t, "left"), xy=[-6, 6])], not_shown={"steve": "Steve is the very next picture"})
beat("", dur=1.0, after=.08, set="moon_surface", look=NOD, place={}, props=[{"prop": "steve", "name": "steve", "pos": [3.6, -1, 0], "scale": 1.5},
     rv("team", [[0, 3, -30, 0, 0, 0], [.35, 0, -21, -24, .1, 0], [.65, -4, -11, -22, 0, 1], [1.0, -7, 2, 10, .1, 0]], name="team rover")],
     frames=[sd("round steve", 2.2, -3, 0, 15, 6, 10)], sfx=[["whoosh", 0, .8], ["engine", .1, .7], ["ding", .35, .5]], shots=[shot(0, "prop:round steve", "wide", "ground", 0, world_az=True, amount=.1)])

t = "By hour five, only one rover was still ahead of them. A gold one."
beat(t, set="moon_surface", place={}, props=[rv("vex", drive(0, 4.4, -4, -32, 3, -3, 8, n=20), name="gold rover"), rv("team", drive(0, 4.4, 5, -62, -6, -19, -6, n=20), name="team rover")],
     signs=[{"text": "HOUR 5", "pos": [0, -12, 15], "color": CYAN, "show": .05, "hide": W(t, "only"), "size": 1.8}],
     frames=[sd("chase", 0, -13, 0, 14, 8, 14), sd("gold lead", 1.6, -9, 0, 12, 6, 9)], sfx=[["engine", 0, .7], ["engine", 1.4, .7], ["rise", W(t, "gold"), .5]],
     shots=[shot(0, "prop:chase", "wide", "ground", 16, world_az=True, amount=.12), shot(W(t, "a", off=-.1), "prop:gold lead", "wide", "ground", -12, world_az=True, amount=.12)])

cabin("You're a long way from the back, little dome.", "vex", "smug", lead=.35, size="medium", not_shown={"dome": "she means the Dome Twelve team"}, acts=[do("vex", "look", .3, turn=28), do("vex", "pose", 0, pose={"larm.swing": 52, "rarm.swing": 46, "rarm.raise": 26}, keep=True)])
cabin("I got lost.", "jax_s", "smug", lead=.2, size="close", acts=[do("jax_s", "look", 0, turn=-26)])

t = "WE'RE IN FIRST PLACE!"
beat("", dur=.78, after=.06, set="moon_surface", place={}, props=[rv("vex", drive(0, 1.0, -4.0, -17, -4, -8, 0, n=6), name="gold rover"), rv("team", drive(0, 1.0, 3.6, -26, 3.8, 0, 0, n=8), name="team rover")],
     frames=[sd("overtake", 0, -8, 0, 13, 6, 11)], sfx=[["whoosh", 0, .9], ["engine", 0, .8]], shots=[shot(0, "prop:overtake", "wide", "ground", 8, world_az=True, amount=.1)])
cabin(t, "jax_s", "joy", lead=.15, others="joy", acts=[do("jax_s", "pose", .05, pose="both_arms_up", face="joy", keep=True), do("mia_s", "pose", .1, pose="both_arms_up", face="joy", keep=True), do("zane_s", "pose", .15, pose="both_arms_up", face="joy", keep=True)],
      signs=[{"text": "1ST", "pos": [0, -5, 10.7], "color": GREEN, "show": .1, "size": 1.3}], sfx=[["cheer", .1, .5, 1.4], ["engine", 0, .4]],
      shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)])

beat("", dur=.62, after=.06, set="moon_surface", place={}, props=[rv("team", [[0, 3.4, -13, 0, 0, 0], [.32, 3.2, -8, 0, .1, 0], [.62, 6.0, -3, -34, .4, -5]], name="team rover"), rv("vex", [[0, -5, -25, 4, 0, 0], [.32, -1.8, -17.6, -24, 0, 0], [.62, -3.5, -12, 6, 0, 0]], name="gold rover")],
     frames=[sd("nudge", .8, -8, 0, 11, 6, 9)], sfx=[["engine", 0, .7], ["metal_heavy", .32, 1.0], ["thud", .32, .9]], shots=[shot(0, "prop:nudge", "wide", "ground", -14, world_az=True, amount=.1, kick=.32)])
t = "LOOK OUT! THERE'S A CRATER!"
cabin(t, "mia_s", "shock", lead=.12, others="shock", alarm=True, not_shown={"crater": "they fall into it in the very next picture"}, acts=[do("mia_s", "point", W(t, "out"), xy=[1, 12]), do("zane_s", "pose", .1, pose="hands_on_head", face="scream", keep=True)], sfx=[["ui_error", 0, .5], ["engine", 0, .5]])
beat("", dur=3.0, after=.05, set="moon_surface", look=NOD, place={},                                  # the tumble: two bounces, lands on its wheels
     props=[rv("team", [[0, 3, -62, 0, 3, -8], [.35, 2.6, -57, 10, 7, 30], [.8, 2, -50, 30, 9.5, 120], [1.15, 1.2, -44, 50, 5, 215], [1.4, .8, -38, 60, 1.6, 270], [1.75, .4, -30, 80, 5.6, 330],
                        [2.05, 0, -22, 60, 2.6, 354], [2.2, 0, -18, 45, .2, 360], [2.35, 0, -16, 40, .9, 362], [2.5, 0, -14.6, 36, 0, 360], [3, 0, -14, 34, 0, 360]], name="tumbling rover"),
            {"prop": "rover_wheel", "name": "wheel", "pos": [1, -36, 2], "show": 1.42, "path": [[1.42, 1, -36, 20, 3, 0], [1.8, 5, -28, 30, 8, -200], [2.3, 8, -18, 40, 1.2, -400], [2.5, 8.6, -15.5, 44, 2.6, -470], [2.7, 9, -13, 50, 1.15, -560], [3, 9.4, -10, 60, 1.15, -650]]}],
     confetti=[{"at": 1.4, "area": [-8, -42, 10, -30], "z": 6, "n": 170, "dur": 1.8, "colors": ["#c9ccd4", "#a9abb3", "#8d9099"]}, {"at": 2.2, "area": [-10, -22, 10, -8], "z": 5, "n": 170, "dur": 1.6, "colors": ["#c9ccd4", "#a9abb3"]}],
     frames=[sd("tumble", 1.5, -40, 0, 14, 8, 15), sd("landing", 3, -15, 0, 15, 8, 10)], sfx=[["whoosh", 0, .8], ["metal_heavy", 1.4, 1.0], ["thud", 1.4, 1.0], ["whoosh", 1.5, .5], ["metal_heavy", 2.2, .8], ["thud", 2.2, 1.0]],
     shots=[shot(0, "prop:tumble", "wide", "ground", 20, world_az=True, amount=.1), shot(1.4, "prop:landing", "wide", "ground", 0, world_az=True, amount=.1, kick=2.2)])

WRECK = [park("team", -5.5, -7, 24, name="broken rover"), {"prop": "rover_wheel", "name": "back wheel", "pos": [6.0, -1.5, .7], "yaw": 60}]
t = "Is everybody okay?"
cabin(t, "zane_s", "worried", lead=.2, speed=0, alarm=True, others="dizzy", acts=[do("jax_s", "pose", .02, pose={"torso.roll": 14, "head.tilt": 16}, keep=True), do("mia_s", "pose", .02, pose={"torso.roll": -10, "head.tilt": -12}, keep=True)], shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)], sfx=[["ui_error", .1, .3]])
t = "We are. The back wheel isn't."
beat(t, set="moon_surface", look=NOD, lead=.25, place={"mia_s": [1.4, .6, 5], "jax_s": [-3.0, -.4, 0]}, props=WRECK,
     do=talk("mia_s", t, "worried") + [do("mia_s", "pose", 0, pose="hips", keep=True), do("mia_s", "point", W(t, "back"), xy=[6, 0]), do("jax_s", "face", 0, face="shock"), do("jax_s", "look", W(t, "wheel"), turn=-40, nod=10)],
     sfx=[["metal", W(t, "wheel"), .5]], shots=[shot(0, ["jax_s", "mia_s"], "medium", "chest", 0, world_az=True, amount=.12), shot(W(t, "back", off=-.05), "prop:back wheel", .24, "chest", 0, world_az=True, amount=.12)])

t = "One by one, eleven teams flew over their heads."
eleven = ["vex", "red", "green", "purple", "white", "orange", "teal", "pink", "blue", "gold", "kai"]
beat(t, set="moon_surface", look=NOD, lead=.45, not_shown={"flew": "the rovers fly over on their jumps"}, place={"mia_s": [0, -9, 0], "jax_s": [-4.0, -9, 0], "zane_s": [4.0, -9.6, 0]}, props=[park("team", -8.5, -17, 24, name="broken rover")]
     + [rv(n, [[0, (i % 5 - 2) * 7.5, -90, 0, -30, 0]] * (i > 0) + hop_path(.02 + .22 * i, 1.5 + .22 * i, (i % 5 - 2) * 7.5, -60, (i % 5 - 2) * 6.2, 34, 15 + (i * 5) % 7, 0, tilt=14, n=12), name="jumper") for i, n in enumerate(eleven[:10])],
     do=[do(w, "pose", .1 + .08 * i, pose={"head.nod": -30, "torso.pitch": -8}, face="shock", keep=True) for i, w in enumerate(("mia_s", "jax_s", "zane_s"))] + [do("jax_s", "look", W(t, "eleven"), turn=20, nod=-24)],
     frames=[sd("flyover", 0, -12, 0, 14, 5, 22)], sfx=[["whoosh", .3 + .3 * i, .6] for i in range(8)],
     shots=[shot(0, "prop:flyover", "wide", "ground", 0, world_az=True, amount=.12)])
t = "First place to last place, in nine seconds."
beat(t, set="moon_surface", look=NOD, place={"mia_s": [2.2, 1.4, 0], "jax_s": [-2.0, 1.4, 0], "zane_s": [6.0, .8, 0]}, props=[park("team", -7.5, -6, 24, name="broken rover")],
     do=[do(w, "face", 0, face="shock") for w in ("mia_s", "jax_s", "zane_s")] + [do("jax_s", "pose", W(t, "last"), pose="facepalm", face="sad", keep=True), do("zane_s", "pose", W(t, "last", off=.1), pose="hands_on_head", face="cry", keep=True), do("mia_s", "face", W(t, "last"), face="sad")],
     signs=[{"text": "1ST", "pos": [1, -2, 9.8], "color": GREEN, "show": 0.0, "hide": W(t, "last"), "size": 1.8}, {"text": "12TH", "pos": [1, -2, 9.8], "color": RED, "show": W(t, "last"), "size": 1.8, "sfx": "ui_error"}],
     shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.18)])

# back home: the lights flicker (three quick pictures of the same street, power on / off / on)
HOME = {"boy": [-2.2, 3, -12], "dad": [2.4, 2.6, 12]}
OFF = {"power": "off", "exposure": 0.2, "sun": {"energy": 1.3, "color": "#aebcff"}, "ambient": {"color": "#5f74c8", "strength": 0.55}}
S12 = [{"text": "12TH PLACE", "pos": [0, -4, 11.4], "color": RED, "show": 0.0, "size": .95, "sfx": "ui_error"}]
HS = lambda **k: [shot(0, ["boy", "dad"], "medium", "chest", 0, world_az=True, amount=.06, **k)]
beat("Dad... why", set="dome_city", lead=.6, place=HOME, do=talk("boy", "Dad... why", "worried") + [do("boy", "look", .3, turn=0, nod=-22), do("dad", "face", 0, face="worried"), do("dad", "look", .3, nod=-18)], signs=S12, life=[0, 0], shots=HS())
beat("are the", set="dome_city", look=OFF, place=HOME, do=talk("boy", "are the", "shock") + [do("boy", "look", 0, nod=-22), do("dad", "face", 0, face="shock"), do("dad", "look", 0, nod=-18)], sfx=[["powerdown", 0, .6]], shots=HS())
beat("lights", set="dome_city", place=HOME, do=talk("boy", "lights", "shock") + [do("boy", "look", 0, nod=-22), do("dad", "face", 0, face="shock"), do("dad", "look", 0, nod=-18)], sfx=[["ui_toggle", 0, .7]], shots=HS())
beat("flickering?", set="dome_city", look=OFF, place=HOME, do=talk("boy", "flickering?", "shock") + [do("boy", "look", 0, turn=-26), do("dad", "face", 0, face="worried")], sfx=[["powerdown", 0, .6]], shots=HS())
t = "Because we're in last place, son. Hold my hand."
beat(t, set="dome_city", lead=.12, place={"boy": [-2.1, 3, -8], "dad": [2.1, 2.8, 8]}, signs=[{"text": "12TH PLACE", "pos": [0, -4, 11.4], "color": RED, "show": "w6", "size": .95}],
     do=talk("dad", t, "sad") + [do("dad", "look", 0, turn=22, nod=10), do("dad", "pose", W(t, "hold"), pose={"rarm.swing": 10, "larm.raise": 26, "larm.swing": 12}, keep=True), do("boy", "pose", W(t, "my"), pose={"rarm.raise": 40, "rarm.swing": 14}, keep=True), do("boy", "face", 0, face="sad"), do("boy", "face", W(t, "hand"), face="teary")],
     life=[0, 1], shots=[shot(0, "dad", "close", "chest", -8, amount=.15), shot(W(t, "hold", off=-.06), ["boy", "dad"], "medium", "chest", 0, world_az=True, move="pull", amount=.15)])

t = "Fixed! But we'll never catch them now."
beat(t, set="moon_surface", look=NOD, lead=.45, place={"mia_s": [.8, .8, 0], "jax_s": [4.8, 0, 14]}, props=[park("team", -6.2, -6, 24, name="blue rover")],
     do=[do("mia_s", "hold", 0, item="spanner")] + talk("mia_s", t, "worried") + [do("mia_s", "hop", .3), do("mia_s", "look", W(t, "never"), turn=30, nod=-6), do("jax_s", "face", 0, face="happy"), do("jax_s", "face", W(t, "never"), face="sad")],
     sfx=[["metal", .1, .8], ["metal", .35, .6]], shots=[shot(0, "mia_s", "medium", "chest", 10, amount=.15), shot(W(t, "never", off=-.05), ["mia_s", "jax_s"], "medium", "chest", 0, world_az=True, amount=.15)])

beat("", dur=1.75, after=.12, set="moon_surface", look=NOD, place={},                                  # Kai smashes through the barrier
     props=[rv("kai", drive(0, .6, -9, -38, -2, -16, -22, n=6) + drive(.66, 1.75, -1.2, -13, 11, 10, -30, n=8), name="kai's rover"),
            {"prop": "track_barrier", "name": "barrier", "pos": [1.5, -8, 0], "yaw": -25, "hide": .72}]
     + [{"prop": "barrier_bit", "name": "bits", "pos": [1.5 + dx, -8, 2], "show": .72, "path": [[.72, 1.5 + dx, -8, -25, 2, 0], [1.0, 1.5 + dx * 2.2, -4 + dy, 30 * dx, 7 + abs(dx), 160], [1.45, 1.5 + dx * 3.6, 1 + dy, 70 * dx, 4, 420], [1.75, 1.5 + dx * 4.2, 3 + dy, 90 * dx, .6, 540]]} for dx, dy in ((-2.6, 0), (-1, 2), (1.2, -1), (2.8, 1))],
     frames=[sd("smash", 1.5, -8, 0, 15, 6, 11)], sfx=[["engine", 0, .9], ["metal_heavy", .7, 1.0], ["thud", .7, .9], ["metal", 1.1, .5]],
     shots=[shot(0, "prop:smash", "wide", "ground", 10, world_az=True, amount=.1, kick=.72)])
cabin("KAI! WHERE ARE YOU GOING?", "zane_s", "angry", others="shock", speed=20, lead=.1, acts=[do("zane_s", "pose", .05, pose="both_arms_up", keep=True), do("mia_s", "look", .2, turn=-24)])
cabin("To win.", "kai_s", "smug", lead=.35, size="close")

# =================================================================== SCENE 5: off the map
t = "Jax had one second to choose."
cabin(t, "jax_s", "worried", mute=True, lead=.9, speed=24, others="worried", acts=[do("jax_s", "face", 0, face="worried"), do("jax_s", "look", .3, turn=22), do("jax_s", "look", W(t, "one"), turn=-22)], shots=[shot(0, "jax_s", "close", "chest", 4, amount=.3)], sfx=[["rise", 0, .4]])
t = "Follow the rules and finish last."
beat(t, set="moon_surface", place={}, props=[rv(n, drive(0, 2.4, 6 + i * 2.2, -30 - i * 16, 9 + i * 2, -6 - i * 14, 0, n=8)) for i, n in enumerate(("red", "white", "green"))] + [rv("team", drive(0, 2.4, 0, -92, 4, -66, 0, n=8), name="team rover")],
     signs=[{"text": "LAST", "pos": [1, -10, 14.4], "color": RED, "show": W(t, "last", off=-.1), "size": 2.0, "sfx": "ui_error"}], frames=[sd("track", 3, -20, 0, 18, 8, 15)], shots=[shot(0, "prop:track", "wide", "chest", 0, world_az=True, amount=.15)], sfx=[["engine", 0, .4]])
t = "Or follow Kai."
beat(t, set="moon_surface", look={"domes": False, "exposure": -.25}, place={}, props=[rv("kai", drive(0, 2.2, 0, -10, -5, -52, 176, n=10), name="kai's rover")], frames=[sd("into the dark", -1, -18, 0, 14, 8, 13)],
     sfx=[["engine", 0, .5]], shots=[shot(0, "prop:into the dark", "wide", "ground", 0, world_az=True, amount=.2)])
t = "Hold on to something."
cabin(t, "jax_s", "grin", lead=1.05, others="shock", acts=[do("jax_s", "hold", 0, item="torch", until=W(t, "hold", off=-.1)), do("jax_s", "face", 0, face="neutral"), do("jax_s", "look", .05, nod=16), do("jax_s", "look", W(t, "hold", off=-.1), nod=0),
      do("jax_s", "pose", W(t, "hold"), pose={"arms.swing": [58, 58], "arms.raise": [-6, 18], "torso.roll": 12}, keep=True), do("mia_s", "pose", W(t, "something"), pose="hands_on_head", face="scream", keep=True)],
      sfx=[["sparkle", .1, .4], ["engine", 1.0, .9], ["whoosh", W(t, "something"), .7]], shots=[shot(0, "jax_s", "close", "chest", 6, amount=.2), shot(W(t, "hold", off=-.06), ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.12)])
t = "There are no air stations out here! We have forty minutes left!"
beat("There are no air stations out here!", set="moon_surface", lead=.75, look=dict(NOD, exposure=-.1), place={}, not_shown={"stations": "there are none: that is the point"}, props=[rv("kai", drive(0, 3, -6, -42, 1, -6, 8, n=12), name="kai's rover"), rv("team", drive(0, 3, 7, -72, 7, -26, 0, n=12), name="team rover")],
     frames=[sd("alone", 1, -18, 0, 26, 8, 22)], sfx=[["whoosh", 0, .4], ["engine", 0, .4]], shots=[shot(0, "prop:alone", "wide", "high", 10, world_az=True, el=16, move="pull", amount=.15)])
cabin("We have forty minutes left!", "zane_s", "scream", alarm=True, others="worried", acts=[do("zane_s", "pose", 0, pose="hands_on_head", keep=True)], signs=[{"text": "AIR 0:40", "pos": [0, -5, 9.7], "color": AMBER, "show": .05, "size": .9, "sfx": "ui_error"}])
t = "Dad? Where did Jax go?"
beat(t, set="dome_city", lead=1.0, look=OFF, place=HOME, signs=[{"text": "JAX: ON TRACK", "pos": [0, -4, 11.4], "color": CYAN, "show": 0.0, "hide": .55, "size": .8}, {"text": "SIGNAL LOST", "pos": [-1.7, -4, 10.6], "color": RED, "show": .55, "size": .66, "sfx": "ui_error"}],
     do=[do("boy", "turn", 0, yaw=170), do("dad", "turn", 0, yaw=-170)] * 0 + talk("boy", t, "teary") + [do("boy", "face", 0, face="happy"), do("boy", "face", .6, face="shock"), do("dad", "face", 0, face="neutral"), do("dad", "face", .65, face="shock"), do("boy", "look", W(t, "where"), turn=-26), do("dad", "pose", W(t, "jax"), pose="hands_on_head", keep=True)],
     shots=[shot(0, ["boy", "dad"], "medium", "ground", 0, world_az=True, amount=.1), shot(W(t, "where", off=-.05), "boy", "close", "chest", 8, amount=.15)])

CL = [0, -120, -3]
slab = lambda a, b, t0, t1: [{"prop": "cliff_slab", "name": "rock wall", "pos": [s * 10.7, -114, -3], "path": [[0, s * a, -114, 0, -3, 0], [t0, s * a, -114, 0, -3, 0], [t1, s * b, -114, 0, -3, 0]]} for s in (-1, 1)]
t = "Kai, that's a wall."
beat(t, set="moon_surface", look=NOD, lead=.45, place={}, props=[{"prop": "cliff", "name": "wall", "pos": CL}] + slab(10.7, 10.7, 1, 2) + [rv("kai", drive(0, 2.6, 2, -12, 0, -62, 180, n=12), name="kai's rover")],
     frames=[sd("cliff view", 0, -70, 0, 60, 10, 58)], sfx=[["engine", 0, .7], ["rise", 0, .6]], shots=[shot(0, "prop:cliff view", "wide", "ground", 0, world_az=True, amount=.25)])
cabin("Kai, that's a wall!", "mia_s", "scream", alarm=True, others="scream", acts=[do("mia_s", "pose", .1, pose="both_arms_up", keep=True), do("zane_s", "pose", .15, pose="hands_on_head", keep=True)], sfx=[["ui_error", 0, .5], ["engine", 0, .8]],
      not_shown={"wall": "the cliff was the picture just before"}, shots=[shot(0, ["mia_s", "jax_s", "zane_s"], "medium", "chest", 0, world_az=True, move="push", amount=.3)])
beat("", dur=2.45, after=.06, set="moon_surface", look=NOD, place={},                                  # the hidden tunnel opens at the last second
     props=[{"prop": "cliff", "name": "wall", "pos": CL}] + slab(10.7, 33, .1, .95) + [rv("kai", drive(0, 1.35, -3, -46, 0, -138, 180, n=10), name="kai's rover"), rv("team", drive(0, 2.1, 5, -10, 0, -138, 180, n=14), name="team rover")],
     frames=[sd("tunnel mouth", 0, -90, 0, 44, 10, 46), sd("tunnel mouth near", 0, -104, -3, 34, 8, 36)], sfx=[["metal_heavy", .1, 1.0], ["thud", .1, 1.0], ["engine", .3, .9], ["whoosh", 1.0, .9], ["whoosh", 1.8, .9]],
     shots=[shot(0, "prop:tunnel mouth", "wide", "ground", 0, world_az=True, amount=.15), shot(1.25, "prop:tunnel mouth near", "wide", "ground", -12, world_az=True, amount=.15)])

BOTH = lambda T, y0, y1, x=6: [rv("kai", drive(0, T, -x, y0, -x + 1, y1, 0, n=int(T * 5)), name="kai's rover"), rv("team", drive(0, T, x, y0 - 18, x - .5, y1 - 14, 0, n=int(T * 5)), name="team rover")]
t = "Long ago, rivers of lava carved tunnels under the Moon."
beat(t, set="lava_tunnel", lead=.15, place={}, props=BOTH(3.2, -110, -10), frames=[sd("tunnel run", 0, -26, 0, 24, 8, 21)], sfx=[["engine", 0, .7], ["whoosh", 0, .6], ["sparkle", .6, .4]],
     shots=[shot(0, "prop:tunnel run", "wide", "ground", 0, world_az=True, amount=.25)])
t = "This one wasn't on any map."
beat(t, set="lava_tunnel", place={"zane_s": [0, 1, 8]}, props=[{"prop": "holo_map", "name": "map", "pos": [4.2, 1, 0]}, park("team", -7, -9, 14, name="team rover")],
     do=[do("zane_s", "face", 0, face="sus"), do("zane_s", "look", .1, turn=-30, nod=6), do("zane_s", "pose", W(t, "wasn't"), pose="shrug", face="shock", keep=True)], signs=[{"text": "???", "pos": [4.2, 1, 7.6], "color": RED, "show": W(t, "wasn't"), "size": .9, "sfx": "ui_error"}],
     shots=[shot(0, ["zane_s", "prop:map"], "medium", "chest", 0, world_az=True, amount=.18)])
AIR = lambda s, c=RED, z=9.7: [{"text": s, "pos": [0, -5, z], "color": c, "show": .05, "size": .9, "sfx": "ui_error"}]
cabin("Twenty minutes of air.", "mia_s", "worried", lead=.4, out="tunnel", others="worried", signs=AIR("AIR 0:20", AMBER), shots=[shot(0, ["mia_s", "jax_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.2)])

t = "And then the floor stopped."
beat(t, set="lava_tunnel", look={"crack": True}, lead=.45, place={}, props=[rv("kai", drive(0, 1.0, -7, -78, -6, -42, 0, n=8) + [[1.25, -6, -40.5, 0, 0, -4], [1.5, -6, -40.2, 0, 0, 0]], name="kai's rover"), rv("team", drive(0, 1.1, 7, -90, 6.5, -44, 0, n=8) + [[1.4, 6.5, -41.6, 0, 0, -4], [1.7, 6.5, -41.2, 0, 0, 0]], name="team rover")],
     frames=[sd("the crack", 0, -26, -3, 22, 10, 20)], sfx=[["engine", 0, .6], ["whoosh", .9, .8], ["thud", 1.25, .5]], shots=[shot(0, "prop:the crack", "wide", 17, 6, world_az=True, amount=.2)])
EDGE = {"jax_s": [-2.2, -11.2, 0], "zane_s": [2.2, -11.2, 0]}
t = "How deep is that?"
beat(t, set="lava_tunnel", look={"crack": True}, lead=.3, place=EDGE, props=[park("team", 8.5, -42, 10, name="team rover")], do=talk("jax_s", t, "worried") + [do("jax_s", "look", .1, nod=24), do("zane_s", "hold", 0, item="sandwich"), do("zane_s", "face", 0, face="worried"), do("zane_s", "look", .2, nod=20)],
     shots=[shot(0, ["jax_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)])
t = "I dropped my sandwich in. I'm still waiting for it to land."
beat(t, set="lava_tunnel", look={"crack": True}, lead=.2, place=EDGE, props=[park("team", 8.5, -42, 10, name="team rover"), {"prop": "sandwich", "name": "sandwich", "pos": [4.6, -15.5, 3], "scale": 1.3, "path": [[0, 4.6, -15.4, 0, 3.4, 0], [.35, 4.7, -15.8, 40, 3.0, 40], [1.0, 4.9, -16.4, 100, .6, 120], [1.6, 5, -17, 160, -6, 240], [2.0, 5, -17, 200, -14, 300]]}],
     do=talk("zane_s", t, "sad") + [do("zane_s", "point", W(t, "dropped"), xy=[5, -16]), do("zane_s", "look", W(t, "still"), nod=7), do("zane_s", "pose", W(t, "land"), pose="shrug", keep=True), do("jax_s", "face", 0, face="shock"), do("jax_s", "look", .2, turn=-30, nod=14)],
     sfx=[["whoosh", .2, .4]], shots=[shot(0, ["zane_s", "prop:sandwich"], "medium", "chest", 10, world_az=True, amount=.1), shot(W(t, "i'm", off=-.05), "zane_s", "close", "chest", -6, amount=.15)])
cabin("Hold on to something. Again.", "jax_s", "grin", lead=.35, out="tunnel", speed=22, others="scream", acts=[do("mia_s", "pose", W("Hold on to something. Again.", "something"), pose="hands_on_head", keep=True)], sfx=[["engine", .2, 1.0]],
      shots=[shot(0, "jax_s", "close", "chest", 8, amount=.2), shot(W("Hold on to something. Again.", "again", off=-.08), ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.12)])
beat("", dur=2.15, after=.06, set="lava_tunnel", look={"crack": True}, place={},                       # the big jump over the crack
     props=[rv("kai", clean(hop_path(-.15, 1.35, -6, -46, -6, -2, 7.5, 0, tilt=17)) + drive(1.4, 2.15, -6, -2, -6, 3, 0, n=4), name="kai's rover"), rv("team", [[0, 6.5, -62, 0, 0, 0]] + hop_path(.35, 1.95, 6.5, -48, 6, -3, 8.5, 0, tilt=17) + drive(2.0, 2.2, 6, -2, 6, 3, 0, n=2), name="team rover")],
     frames=[sd("leap", 0, -22, -3, 22, 10, 21)], sfx=[["engine", 0, .9], ["rise", 0, .7], ["whoosh", .4, .8], ["thud", 1.35, .9], ["thud", 1.95, 1.0]], shots=[shot(0, "prop:leap", "wide", 13, 8, world_az=True, amount=.12, kick=1.95)])

SYM = {"symbols": True, "big": True}
BACKR = [park("team", -9.5, -9, 16, name="team rover"), park("kai", 10.5, -9, -16, name="kai's rover")]
t = "Lava doesn't write."
beat(t, set="lava_tunnel", look=SYM, lead=.4, not_shown={"lava": "the lava tunnel is all around them"}, place={"zane_s": [-2.6, -9, 0], "jax_s": [3.0, -9.6, 0]}, props=[], do=talk("zane_s", t, "sus") + [do("zane_s", "look", 0, turn=20, nod=-16), do("zane_s", "pose", .15, pose={"larm.raise": 120}, keep=True), do("jax_s", "face", 0, face="shock"), do("jax_s", "look", .1, nod=-18)],
     sfx=[["sparkle", 0, .5]], frames=[sd("writing", 0, -13, 0, 12, 5, 19)], shots=[shot(0, "prop:writing", "wide", "ground", 0, world_az=True, amount=.2)])
t = "Kai. How did you know this was here?"
beat(t, set="lava_tunnel", look=SYM, lead=.55, place={"jax_s": [-2.6, 1.6, -18], "kai_s": [3.0, 1.2, 28]}, props=BACKR, do=talk("jax_s", t, "sus") + [do("jax_s", "look", 0, turn=-14), do("kai_s", "face", 0, face="blank"), do("jax_s", "pose", W(t, "how"), pose={"larm.raise": 34, "larm.swing": 30}, keep=True)],
     shots=[shot(0, ["jax_s", "kai_s"], "medium", "chest", 0, world_az=True, amount=.2)])
t = "I helped dig it."
beat(t, set="lava_tunnel", look=SYM, lead=.35, place={"kai_s": [3.0, 1.2, 8]}, props=BACKR[:1], do=talk("kai_s", t, "smug") + [do("kai_s", "look", 0, turn=16, nod=6), do("kai_s", "look", W(t, "helped"), turn=0)], shots=[shot(0, "kai_s", "close", "chest", 6, amount=.25)])
t = "Kai was fourteen. The tunnel was older than every city on the Moon."
beat(t, set="lava_tunnel", look=SYM, lead=.6, place={"kai_s": [0, .6, 0]}, props=[], do=[do("kai_s", "face", 0, face="blank"), do("kai_s", "look", W(t, "tunnel"), turn=24, nod=-14)],
     signs=[{"text": "14", "over": "kai_s", "color": CYAN, "show": W(t, "fourteen"), "hide": W(t, "tunnel", off=-.1), "size": 1.2, "z": 7.4}, {"text": "10,000", "pos": [0, -10, 13], "color": AMBER, "show": W(t, "older"), "size": 1.4}],
     frames=[sd("old tunnel", 0, -8, 0, 15, 5, 17)], sfx=[["rise", 0, .4]], shots=[shot(0, "kai_s", "medium", "chest", 0, amount=.15), shot(W(t, "the", off=-.05), "prop:old tunnel", "wide", "ground", 0, world_az=True, move="pull", amount=.2)])
t = "Ten minutes. Kai, if you're wrong, we can't get back."
cabin(t, "mia_s", "worried", lead=.45, out="tunnel", alarm=True, others="worried", signs=[dict(AIR("AIR 0:10")[0], hide=W(t, "if", off=-.05))], shots=[shot(0, ["mia_s", "jax_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15), shot(W(t, "if", off=-.05), "mia_s", "close", "chest", -8, amount=.2)])
cabin("I'm not wrong.", "kai_s", "neutral", lead=.25, out="tunnel", size="close")
cabin("Mia checked the tanks. Hers was nearly empty.", "mia_s", "worried", mute=True, lead=.4, out="tunnel", alarm=True, others="worried", acts=[do("mia_s", "face", 0, face="worried"), do("mia_s", "look", .2, turn=30), do("mia_s", "look", "w4", turn=0, nod=16), do("mia_s", "face", "w6", face="shock")],
      signs=[{"text": "MIA 0:09", "pos": [2.3, -4, 8.6], "color": RED, "show": "w4", "size": .7, "sfx": "ui_error"}], shots=[shot(0, "mia_s", "medium", "chest", -6, amount=.2)])
cabin("Kai's was still full.", "kai_s", "blank", mute=True, lead=.06, out="tunnel", acts=[do("kai_s", "face", 0, face="blank")], signs=[{"text": "KAI 6:00", "pos": [0, -4, 8.4], "color": GREEN, "show": .1, "size": .8, "sfx": "ding"}])
cabin("Kai, have you been holding your breath?", "mia_s", "sus", lead=.25, out="tunnel", alarm=True, others="sus", size="close")
cabin("Something like that.", "kai_s", "smug", lead=.35, out="tunnel", size="close", acts=[do("kai_s", "look", .2, turn=14)])
t = "Nine minutes. Six. Four."
cabin(t, "jax_s", "worried", mute=True, lead=.6, out="tunnel", alarm=True, others="scream", speed=70, acts=[do("jax_s", "face", 0, face="angry")],
      signs=[{"text": "AIR 0:0%d" % n, "pos": [0, -5, 9.7], "color": RED, "show": a, **({"hide": h} if h else {}), "size": 1.0, "sfx": "ui_error"} for n, a, h in ((9, 0.05, "w2"), (6, "w2", "w3"), (4, "w3", None))],
      sfx=[["engine", 0, 1.0], ["rise", .3, .8]], shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, move="push", amount=.35)])
t = "And then, at the end of the tunnel, stars."
beat(t, set="lava_tunnel", look={"exit": True}, place={}, props=[rv("kai", drive(0, 2.8, -5, -30, -3, -168, 180, n=14), name="kai's rover"), rv("team", drive(0, 3.2, 5, 2, 3, -150, 180, n=14), name="team rover")],
     frames=[sd("way out", 0, -60, 0, 24, 10, 25)], sfx=[["whoosh", 0, .8], ["engine", 0, .7], ["sparkle", W(t, "stars"), .7]], shots=[shot(0, "prop:way out", "wide", "ground", 0, world_az=True, amount=.35)])

# =================================================================== SCENE 6: the discovery
TW = lambda n: {"prop": "alien_towers_%d" % n, "name": "tall towers", "pos": [0, -78, 0]}
ALLV = {"jax_s": [-5.4, 1, 0], "mia_s": [-1.8, 1.6, 0], "zane_s": [1.8, 1.6, 0], "kai_s": [5.4, 1, 0]}
t = "Wait… this city isn't on the map."
beat(t, set="alien_city", lead=3.75, place={"mia_s": [-1.6, 4, 0], "zane_s": [3.2, 2.6, 0]}, props=[TW(0), rv("kai", drive(0, 1.6, -14, 40, -9.5, -4, 184, n=8), name="kai's rover"), rv("team", drive(.1, 2.0, 15, 52, 10.5, -3, 178, n=8), name="team rover")],
     do=[do("mia_s", "hide", 0), do("mia_s", "show", 3.4), do("zane_s", "hide", 0), do("zane_s", "show", 3.4)] + talk("mia_s", t, "shock") + [do("mia_s", "face", 0, face="shock"), do("mia_s", "look", 2.6, turn=30, nod=-14), do("mia_s", "look", W(t, "isn't"), turn=0), do("zane_s", "face", 0, face="shock"), do("zane_s", "look", 2.7, turn=-24, nod=-16)],
     not_shown={"map": "there is no map of it: that is the line"}, frames=[sd("dead city", 0, -60, 0, 120, 20, 108), sd("dead city near", 0, -50, 0, 74, 14, 74)], sfx=[["engine", 0, .5], ["rise", .3, .7], ["powerdown", 1.6, .4], ["thud", 1.7, .6]],
     shots=[shot(0, "prop:dead city", "wide", "ground", 0, world_az=True, move="push", amount=.2), shot(2.05, "prop:dead city near", "wide", "ground", 24, world_az=True, amount=.2), shot(W(t, "wait", off=-.2), "mia_s", "medium", "chest", -8, amount=.2)])
t = "That's because this is where the first Moon Race took place."
CITYR = [park("kai", -11, -6, 20, name="rover_dark"), park("team", 12, -6, -20, name="rover_blue")]
beat(t, set="alien_city", lead=.6, place={"kai_s": [0, 2.4, 0]}, props=[TW(0)] + CITYR, do=[do("kai_s", "walk", 0, to=[0, 4.4])] + talk("kai_s", t, "neutral") + [do("kai_s", "pose", W(t, "where"), pose={"larm.raise": 58, "rarm.raise": 58}, hold=1.2)],
     frames=[], shots=[shot(0, "kai_s", "medium", "ground", 10, amount=.2), shot(W(t, "first", off=-.05), "kai_s", "close", "chest", -8, amount=.2)])
t = "The first Moon Race was in Dome One. Everyone knows that."
beat(t, set="alien_city", lead=.25, not_shown={"dome": "he is only talking about it"}, place={"zane_s": [-1.4, 3, -8], "jax_s": [-5.2, 2, -20]}, props=[TW(0)] + CITYR, do=talk("zane_s", t, "sus") + [do("zane_s", "pose", 0, pose="arms_crossed", keep=True), do("jax_s", "face", 0, face="sus"), do("jax_s", "nod", W(t, "everyone"))],
     shots=[shot(0, "zane_s", "medium", "chest", 8, amount=.15), shot(W(t, "everyone", off=-.05), ["jax_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.12)])
t = "That was the first one with humans in it."
beat(t, set="alien_city", lead=.35, place={"kai_s": [0, 4.4, 0]}, props=[TW(0)] + CITYR, do=talk("kai_s", t, "smug") + [do("kai_s", "look", W(t, "humans"), turn=12, nod=4)], shots=[shot(0, "kai_s", "close", "chest", 4, amount=.35)])
beat("", dur=1.0, after=.15, set="alien_city", place={k: ALLV[k] for k in ("jax_s", "mia_s", "zane_s")}, props=[TW(0)] + CITYR[1:], do=[do(w, "face", 0, face="shock") for w in ("jax_s", "mia_s", "zane_s")] + [do("jax_s", "look", .3, turn=-24), do("zane_s", "look", .4, turn=24)],
     sfx=[["thud", .1, .3]], shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)])
t = "The doors were three times too tall."
beat(t, set="alien_city", look={"feature": "door"}, lead=.4, place={"jax_s": [-3.4, -11.4, 20], "mia_s": [3.2, -11.2, -10]}, props=[TW(0), {"prop": "steve", "name": "door", "pos": [0, 60, -20]}] if False else [TW(0)], do=[do("jax_s", "look", 0, nod=-24), do("mia_s", "face", 0, face="shock"), do("mia_s", "look", .1, nod=-20)],
     frames=[sd("doors", 0, -13, 0, 19, 4, 27)], sfx=[["whoosh", 0, .3]], shots=[shot(0, "prop:doors", "wide", "ground", 0, world_az=True, amount=.15)])
t = "The stairs were too big to climb."
beat(t, set="alien_city", look={"feature": "stairs"}, place={"zane_s": [-1.6, -7.4, 0], "jax_s": [3.6, -7.0, 0]}, props=[TW(0)], do=[do("zane_s", "hop", .1), do("zane_s", "hop", .85), do("zane_s", "face", 0, face="angry"), do("zane_s", "pose", W(t, "climb"), pose="shrug", face="sad", keep=True), do("jax_s", "face", 0, face="shock"), do("jax_s", "look", .2, turn=30)],
     frames=[sd("stairs", 0, -11, 0, 15, 5, 16)], shots=[shot(0, "prop:stairs", "wide", "ground", 8, world_az=True, amount=.15)])
t = "And every handle was shaped for a hand with three fingers."
beat(t, set="alien_city", look={"feature": "door", "power": True} if False else {"feature": "door"}, place={"mia_s": [-3.9, -10.6, 0]}, props=[TW(0)], do=[do("mia_s", "face", 0, face="worried"), do("mia_s", "look", .1, turn=-34, nod=-26), do("mia_s", "face", W(t, "three"), face="shock"), do("mia_s", "pose", W(t, "hand"), pose={"larm.swing": 20, "larm.raise": 120}, keep=True)],
     signs=[], frames=[sd("handle", 0, -13.4, 4, 9, 2, 10)], sfx=[["rise", W(t, "three"), .5]], shots=[shot(0, "prop:handle", "wide", "ground", 0, world_az=True, amount=.3)])
t = "Who used to live here?"
beat(t, set="alien_city", lead=.45, place={"jax_s": [-2.2, 3, -10], "kai_s": [3.4, 2.6, 24]}, props=[TW(0)] + CITYR, do=talk("jax_s", t, "worried") + [do("jax_s", "look", 0, turn=24, nod=-12), do("jax_s", "look", W(t, "live"), turn=-20), do("kai_s", "face", 0, face="blank")], shots=[shot(0, ["jax_s", "kai_s"], "medium", "chest", 0, world_az=True, amount=.15)])
beat("Used to?", set="alien_city", lead=.35, place={"kai_s": [0, 4.4, 0]}, props=[TW(0)] + CITYR, do=talk("kai_s", "Used to?", "smug") + [do("kai_s", "pose", 0, pose={"head.tilt": 9}, keep=True)], shots=[shot(0, "kai_s", "xclose", "chest", 0, amount=.2)])
t = "Two minutes of air."
beat(t, set="alien_city", lead=.6, place={"mia_s": [0, 3, 0], "zane_s": [4, 2, 14]}, props=[TW(0)] + CITYR, do=talk("mia_s", t, "worried") + [do("mia_s", "pose", 0, pose={"larm.swing": 66, "larm.raise": -8, "head.nod": 12}, keep=True), do("zane_s", "pose", .3, pose="hands_on_head", face="scream", keep=True)],
     signs=[{"text": "AIR 0:02", "pos": [2, 2, 8.0], "color": RED, "show": .1, "size": .95, "sfx": "ui_error"}], shots=[shot(0, ["mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.18)])
WALL = {"feature": "wall"}
t = "It was too dark to see. So Jax switched on his brother's tiny yellow torch."
beat(t, set="alien_city", not_shown={}, look=dict(WALL, exposure=-.3), lead=.4, place={"jax_s": [-1, -4.6, 10]}, props=[TW(0)], do=[do("jax_s", "face", 0, face="worried"), do("jax_s", "look", .2, turn=30), do("jax_s", "look", W(t, "dark"), turn=-30), do("jax_s", "look", W(t, "switched"), turn=0, nod=6), do("jax_s", "hold", W(t, "switched"), item="torch"), do("jax_s", "face", W(t, "torch"), face="happy")],
     sfx=[["ui_toggle", W(t, "switched"), .8], ["sparkle", W(t, "torch"), .5]], shots=[shot(0, "jax_s", "wide", "chest", 0, amount=.2), shot(W(t, "switched", off=-.06), "jax_s", "medium", "chest", -12, amount=.2), shot(W(t, "tiny", off=-.05), "jax_s", "medium", "chest", 10, amount=.3)])
t = "Guys? That symbol just blinked at me."
GL = lambda ts: [{"prop": "glyph_big", "name": "symbol", "pos": [0, -14.6, 8.6], "show": a, "hide": b} for a, b in ts]
beat(t, set="alien_city", look=dict(WALL, exposure=-.15), lead=.7, place={"jax_s": [-2.6, -7.0, -14]}, props=[TW(0)] + GL([(.25, .5), (W(t, "symbol"), W(t, "just")), (W(t, "blinked"), W(t, "at", off=.1)), (W(t, "me"), 9)]),
     do=talk("jax_s", t, "shock") + [do("jax_s", "hold", 0, item="torch"), do("jax_s", "look", 0, turn=-24, nod=-18), do("jax_s", "look", W(t, "just"), turn=10, nod=0)], frames=[sd("blink", -.4, -11, 0, 11, 5, 13)],
     sfx=[["sparkle", .25, .6], ["sparkle", W(t, "blinked"), .7]], shots=[shot(0, "prop:blink", "wide", "ground", 0, world_az=True, amount=.2), shot(W(t, "just", off=-.05), "jax_s", "medium", "chest", -14, amount=.12)])
t = "One window lit up. Then ten. Then ten thousand."
beat(t, set="alien_city", lead=.6, place={}, props=[dict(p, name="window") for p in swap("tall towers", [("alien_towers_0", 0), ("alien_towers_1", "w1"), ("alien_towers_2", "w4+0.05"), ("alien_towers_3", "w7")], [0, -78, 0])]
     + [{"prop": "alien_bubble", "name": "air bubble", "pos": [0, -70, -140], "show": "w8", "path": [["w8+0.35", 0, -70, 0, -150, 0], ["w8+1.7", 0, -70, 0, -2, 0]]}],
     frames=[sd("one window", 11, -72, 6, 34, 10, 40), sd("lit city", 0, -60, 0, 120, 20, 108)], sfx=[["ui_toggle", "w1", .8], ["ui_toggle", "w4", .8], ["ui_pop", "w4+0.15", .6], ["rise", "w5", .8], ["sparkle", "w7", .9], ["whoosh", "w8+0.4", .8], ["cheer", 0, 0.0]],
     shots=[shot(0, "prop:one window", "wide", "chest", 0, world_az=True, amount=.15), shot("w5-0.05", "prop:lit city", "wide", "ground", 0, world_az=True, move="pull", amount=.15), shot("w8-0.08", "prop:lit city", "wide", "ground", 20, world_az=True, amount=.15)])
ON = {"power": True}
L3 = [TW(3)]
t = "There's air. Somebody just turned on the air. For us."
beat(t, set="alien_city", look=ON, lead=.7, place={"mia_s": [-1.4, 3.4, 0], "zane_s": [3.0, 2.4, 14]}, props=L3 + CITYR, do=talk("mia_s", t, "shock") + [do("mia_s", "pose", 0, pose={"larm.swing": 66, "larm.raise": -8, "head.nod": 12}, hold=1.6), do("mia_s", "look", W(t, "somebody"), turn=30, nod=-10), do("zane_s", "face", 0, face="shock"), do("zane_s", "look", .3, turn=-20, nod=-16)],
     signs=[{"text": "AIR 0:01", "pos": [.8, 2, 8.0], "color": RED, "show": 0.0, "hide": .45, "size": .95}, {"text": "AIR OK", "pos": [.8, 2, 8.0], "color": GREEN, "show": .45, "hide": W(t, "for", off=-.05), "size": .95, "sfx": "ding"}],
     shots=[shot(0, ["mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15), shot(W(t, "for", off=-.05), "mia_s", "close", "chest", -8, amount=.15)])
t = "They took off their helmets, and breathed."
OPEN = {"jax_s": False, "mia_s": False, "zane_s": False, "kai_s": False}
beat(t, set="alien_city", look=ON, lead=.7, not_shown={"helmets": "they are off: that is the picture"}, helmets=OPEN, place={"jax_s": [-4.4, 1.4, 0], "mia_s": [0, 2, 0], "zane_s": [4.4, 1.4, 0]}, props=L3 + CITYR, do=[do(w, "pose", 0, pose={"arms.swing": [150, 150], "arms.raise": [-8, -8]}, face="worried", hold=.7) for w in ("jax_s", "mia_s", "zane_s")]
     + [do(w, "pose", W(t, "breathed", off=-.25 + .06 * i), pose={"arms.raise": [30, 30], "torso.pitch": -9, "head.nod": -14}, face="joy", keep=True) for i, w in enumerate(("jax_s", "mia_s", "zane_s"))], sfx=[["cloth", .1, .6], ["sparkle", W(t, "breathed"), .5]],
     shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.18)])
ST = [{"prop": "kai_statue", "name": "statue", "pos": [0, -13, 0]}]
t = "And right in front of them stood a giant golden statue of a winner."
beat(t, set="alien_city", look=ON, helmets=OPEN, place={"jax_s": [-5.2, -1, 172], "zane_s": [5.2, -1.4, -172]}, props=L3 + ST, do=[do("jax_s", "look", 0, nod=-20), do("zane_s", "look", 0, nod=-20)], frames=[sd("golden statue", 0, -13, 0, 13, 8, 24), sd("statue face", 0, -12, 13, 9, 4, 11)], sfx=[["rise", 0, .6], ["sparkle", W(t, "golden"), .8]],
     shots=[shot(0, "prop:golden statue", "wide", "ground", 14, world_az=True, amount=.2), shot(W(t, "golden", off=-.05), "prop:statue face", "wide", "ground", -8, world_az=True, move="pull", amount=.2), shot(W(t, "of", 2, -.05), "prop:golden statue", "wide", "ground", -16, world_az=True, amount=.12)])
t = "This statue is ten thousand years old."
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.35, place={"zane_s": [3.8, -2, 10], "mia_s": [-3.8, -2, -10]}, props=L3 + ST, do=talk("zane_s", t, "shock") + [do("zane_s", "look", 0, turn=24, nod=-16), do("mia_s", "face", 0, face="shock"), do("mia_s", "look", .2, turn=-24, nod=-18)], frames=[sd("statue and them", 0, -6, 0, 13, 6, 17)],
     shots=[shot(0, "prop:statue and them", "wide", "ground", 0, world_az=True, amount=.18)])
t = "Then why does it have Kai's face?"
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.3, place={"mia_s": [0, 2, 0]}, props=L3 + ST, do=talk("mia_s", t, "shock") + [do("mia_s", "look", W(t, "have"), turn=30, nod=-10)], frames=[sd("statue head", 0, -12, 13.4, 6, 3, 6.5)],
     sfx=[["rise", W(t, "kai's"), .7]], shots=[shot(0, "mia_s", "close", "chest", 8, amount=.15), shot(W(t, "have", off=-.03), "prop:statue head", "wide", "chest", 0, world_az=True, amount=.25)])
beat("", dur=1.1, after=.12, set="alien_city", look=ON, helmets=OPEN, place={k: ALLV[k] for k in ("jax_s", "mia_s", "zane_s")}, props=L3, do=[do("jax_s", "turn", .1, yaw=-50), do("mia_s", "turn", .2, yaw=-55), do("zane_s", "turn", .3, yaw=-60)] + [do(w, "face", 0, face="shock") for w in ("jax_s", "mia_s", "zane_s")], sfx=[["cloth", .1, .5]],
     shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)])
t = "I told you. I've already won this race."
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.6, place={"kai_s": [0, 3.4, 0]}, props=L3 + CITYR, do=[do("kai_s", "face", 0, face="blank")] + talk("kai_s", t, "smug") + [do("kai_s", "pose", 0, pose="arms_crossed", keep=True)], sfx=[["rise", 0, .4]],
     shots=[shot(0, "kai_s", "medium", "ground", 0, amount=.25), shot(W(t, "i've", off=-.08), "kai_s", "xclose", "chest", 0, amount=.2)])

# =================================================================== SCENE 7: the figure
SCR = [0, -15, 0]
t = "Congratulations. You've finally found us."
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=2.65, place={"jax_s": [-7.4, 2, 20], "kai_s": [7.4, 1, -20]}, props=L3 + swap("screen", [("alien_screen_off", 0), ("alien_screen_static", .6), ("alien_screen_figure", 1.65)], SCR), do=[do("jax_s", "look", .5, turn=26, nod=-12), do("jax_s", "face", .5, face="shock"), do("kai_s", "look", .6, turn=-26, nod=-10)],
     frames=[sd("big screen", 0, -14, 0, 20, 3, 28), sd("shadow", 0, -14, 3, 13, 3, 20)], sfx=[["thud", 0, 1.0], ["thud", .3, .9], ["ui_error", .6, .7], ["powerdown", 1.6, .5], ["rise", 1.7, .8]],
     shots=[shot(0, "prop:big screen", "wide", "ground", 0, world_az=True, amount=.15, kick=.3), shot(W(t, "congratulations", off=-.3), "prop:shadow", "wide", "ground", 0, world_az=True, amount=.3), shot(W(t, "you've", off=-.05), "jax_s", "close", "chest", 0, world_az=True, amount=.2)])
ALIEN = {"alien": "alien"}
A_ = dict(OPEN, **ALIEN)
beat("", dur=2.55, after=.1, set="alien_city", look=ON, helmets=A_, place={"alien": [0, -12.6, 0]}, props=L3 + swap("screen", [("alien_screen_figure", 0), ("alien_screen_static", 1.25)], SCR) + [{"prop": "alien_hand", "name": "silver hand", "pos": [2, -18, 9], "hide": 1.25, "path": [[0, 2, -22, 0, 9, 0], [.75, 2, -8.5, 6, 8.6, 4], [1.25, 2, -7.6, -5, 8.2, 6]]}],
     do=[do("alien", "hide", 0), do("alien", "show", 1.25), do("alien", "walk", 1.3, to=[0, -5.5])], frames=[sd("reach", .5, -11, 1, 11, 3, 15), sd("step out", 0, -8, 0, 10, 4, 11)], sfx=[["whoosh", .1, .7], ["rise", .1, .7], ["metal", 1.25, .5], ["thud", 1.7, .8], ["thud", 2.2, .8]],
     shots=[shot(0, "prop:reach", "wide", "ground", 14, world_az=True, amount=.15), shot(1.25, "prop:step out", "wide", "ground", 0, world_az=True, amount=.2)])
t = "That is not a person."
HIDE = {"jax_s": [0, 3.4, 0], "mia_s": [-2.5, 1.2, 0], "zane_s": [2.6, .4, 0]}
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.12, place=dict(HIDE, zane_s=[3.6, 2.2, 0], jax_s=[-1.6, 1.0, 0], mia_s=[-4.8, .6, 0]), props=L3, do=talk("zane_s", t, "shock") + [do("zane_s", "pose", 0, pose={"torso.pitch": 14, "arms.swing": [60, 60]}, keep=True), do("mia_s", "face", 0, face="shock"), do("jax_s", "face", 0, face="shock")], shots=[shot(0, "zane_s", "medium", "chest", 6, amount=.2)])
t = "That's an alien."
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.2, place=HIDE, props=L3, do=talk("jax_s", t, "shock") + [do("jax_s", "point", 0, xy=[0, 12]), do("mia_s", "face", 0, face="scream"), do("zane_s", "face", 0, face="scream")], shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)])


def al(t, lead=.3, place=None, acts=(), shots=None, **kw):
    """The alien talks: its silver head nods on the long words, its hands move."""
    ws = t.split()
    nods = [do("alien", "pose", "w%d" % i, pose={"head.nod": 9 if (i // 2) % 2 else -4, "head.tilt": (-5, 5)[i // 3 % 2]}, keep=True) for i in range(0, len(ws), 2)]
    lk = kw.pop("look", ON)
    pr = kw.pop("props", L3 + [{"prop": "alien_screen_static", "name": "screen", "pos": SCR}])
    beat(t, set="alien_city", look=lk, helmets=A_, lead=lead, place=dict({"alien": [0, -3.5, 0]}, **(place or {})), props=pr, do=nods + list(acts), shots=shots or [shot(0, "alien", "medium", "ground", 6, amount=.2)], **kw)


al("Welcome home, champion.", 1.05, not_shown={"home": "Kai's home is the alien city"}, place={"alien": [-3.2, -1.5, -30], "kai_s": [3.4, .6, 30]}, acts=[do("alien", "pose", .05, pose={"torso.pitch": 38, "head.nod": 16, "rarm.swing": 46}, hold=1.0), do("kai_s", "face", 0, face="neutral"), do("kai_s", "nod", W("Welcome home, champion.", "champion"))],
   shots=[shot(0, ["alien", "kai_s"], "medium", "chest", 0, world_az=True, amount=.2)])
t = "You live in our domes. You breathe our air."
al(t, .5, acts=[do("alien", "pose", W(t, "live"), pose={"arms.raise": [44, 44], "arms.swing": [20, 20]}, hold=1.2)], frames=[], props=L3 + [{"prop": "dome_city", "name": "domes", "pos": [0, -46, 9], "scale": .3}], shots=[shot(0, ["alien", "prop:domes"], "wide", "ground", 0, world_az=True, amount=.15), shot(W(t, "you", 2, -.05), "alien", "close", "chest", -8, amount=.2)])
t = "Did you never ask who built them?"
al(t, .05, acts=[do("alien", "point", W(t, "who"), xy=[0, 12])], shots=[shot(0, "alien", "medium", "ground", 10, amount=.2)])
MAP = lambda n: {"prop": "dome_map_%d" % n, "name": "moon map", "pos": [0, -13, 0]}
t = "The electricity. It all comes from here."
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.6, place={"mia_s": [-3.4, 0, -10], "zane_s": [4.2, -.6, 10]}, props=L3 + [MAP(12)], do=talk("mia_s", t, "shock") + [do("mia_s", "look", .1, turn=-30, nod=-14), do("mia_s", "point", W(t, "all"), xy=[0, -13]), do("zane_s", "face", 0, face="shock"), do("zane_s", "look", .2, turn=30, nod=-14)],
     frames=[sd("map view", 0, -8, 0, 16, 5, 24)], sfx=[["sparkle", .05, .6], ["powerdown", .1, .2]], shots=[shot(0, "prop:map view", "wide", "ground", 0, world_az=True, amount=.15), shot(W(t, "it", off=-.03), "mia_s", "close", "chest", -10, amount=.15)])
t = "Every year, we gave you a race. And every year, you drove round in a circle."
al("Every year, we gave you a race.", .4, acts=[do("alien", "pose", "w3", pose={"arms.raise": [50, 50], "arms.swing": [24, 24]}, hold=1.0)], not_shown={"race": "the race round the map is the next picture"})
t = "And every year, you drove round in a circle."
ring = [[round(.0 + 3.4 * i / 24, 2), 8.2 * math.sin(math.radians(i * 22)), -11.9, 0, 12.5 + 8.2 * math.cos(math.radians(i * 22)), 0] for i in range(25)]
beat(t, set="alien_city", look=ON, helmets=OPEN, not_shown={"circle": "the little rovers race round the map"}, place={}, props=L3 + [MAP(12)] + [dict(rv(n, [[k[0], ring[(j - 2 * q) % 25][1] if j >= 2 * q else ring[0][1], -10.9 + .3 * q, 0, ring[max(0, j - 2 * q)][4], 0] for j, k in enumerate(ring)], name="little rovers"), scale=.42) for q, n in enumerate(("gold", "red", "blue"))],
     frames=[sd("map ring", 0, -12, 2, 15, 3, 22)], sfx=[["whoosh", 0, .4], ["engine", .2, .3]], shots=[shot(0, "prop:map ring", "wide", "chest", 0, world_az=True, amount=.2)])
t = "We were waiting for one team brave enough to leave the track."
al(t, .08, acts=[do("alien", "point", W(t, "one"), xy=[1, 12])], shots=[shot(0, "alien", "medium", "chest", -8, amount=.15), shot(W(t, "brave", off=-.05), "alien", "close", "chest", 6, amount=.2)])
t = "But Vex has won nine years in a row!"
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.3, not_shown={}, place={"zane_s": [0, 3, 0]}, props=L3 + CITYR, do=talk("zane_s", t, "shock") + [do("zane_s", "pose", W(t, "nine"), pose="shrug", keep=True)], shots=[shot(0, "zane_s", "medium", "chest", 8, amount=.2)])
al("Nine years in a row, she missed the door.", .2, not_shown={"door": "the tunnel door she always drives past; it is a joke"}, acts=[do("alien", "pose", "w6", pose={"head.tilt": 16, "arms.raise": [36, 36]}, keep=True)], shots=[shot(0, "alien", "close", "chest", 8, amount=.2)])
t = "So... we won?"
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.4, place=dict(HIDE, jax_s=[0, 3.0, 0]), props=L3, do=talk("jax_s", t, "happy") + [do(w, "face", 0, face="happy") for w in ("mia_s", "zane_s")] + [do("jax_s", "pose", W(t, "won?") if False else "w2", pose="both_arms_up", keep=True)], shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)])
al("No. You qualified.", .3, shots=[shot(0, "alien", "close", "ground", 0, amount=.25)])
t = "Qualified for what?"
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.3, place={"mia_s": [0, 3, 0]}, props=L3 + CITYR, do=talk("mia_s", t, "worried"), shots=[shot(0, "mia_s", "close", "chest", -8, amount=.2)])

# =================================================================== SCENE 8: the real race
FLEET = {"prop": "alien_fleet", "name": "alien rovers", "pos": [0, -17, 0]}
t = "This race also lasts 24 hours."
beat("", dur=2.75, after=.1, set="alien_city", look=ON, helmets=A_, place={"alien": [0, -4, 0]}, props=L3 + [dict(FLEET, pos=[0, -17, -9], path=[[0, 0, -17, 0, -9, 0], [.35, 0, -17, 0, -8.6, 0], [1.7, 0, -17, 0, .6, 0], [1.95, 0, -17, 0, 0, 0]])], do=[do("alien", "pose", .1, pose="both_arms_up", keep=True)],
     frames=[sd("rising fleet", 0, -20, 0, 34, 8, 26), sd("fleet close", -7, -16, 0, 22, 6, 9)], sfx=[["metal_heavy", 0, 1.0], ["thud", 0, 1.0], ["rise", .2, .9], ["engine", 1.6, .9], ["engine", 2.0, .8]],
     shots=[shot(0, "prop:rising fleet", "wide", "high", 0, world_az=True, el=18, move="pull", amount=.2), shot(1.75, "prop:fleet close", "wide", "ground", 18, world_az=True, amount=.15)])
al(t, .2, props=L3 + [FLEET], place={"alien": [0, -4, 0]}, acts=[do("alien", "pose", "w1", pose={"arms.raise": [48, 48]}, keep=True)], signs=[{"text": "24 HOURS", "pos": [0, -9, 12], "color": AMBER, "show": "w4", "size": 1.3}], shots=[shot(0, "alien", "wide", "ground", 0, amount=.2)])
al("The winner keeps the Moon.", .06, props=L3 + [FLEET], place={"alien": [0, -4, 0]}, shots=[shot(0, "alien", "close", "ground", 8, amount=.2)])
t = "We already live on the Moon!"
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.15, place={"jax_s": [0, 3.4, 0], "mia_s": [-3.8, 2, 0], "zane_s": [3.8, 2, 0]}, props=L3 + CITYR, do=talk("jax_s", t, "angry") + [do("jax_s", "pose", .05, pose={"arms.raise": [40, 40], "arms.swing": [30, 30]}, keep=True)] + [do(w, "face", 0, face="angry") for w in ("mia_s", "zane_s")], shots=[shot(0, ["jax_s", "mia_s", "zane_s"], "medium", "chest", 0, world_az=True, amount=.15)])
al("You were borrowing it.", .2, props=L3 + [FLEET], place={"alien": [0, -4, 0]}, shots=[shot(0, "alien", "close", "chest", -6, amount=.25)])
t = "And the loser?"
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.25, place={"zane_s": [0, 3, 0]}, props=L3 + CITYR, do=talk("zane_s", t, "worried") + [do("zane_s", "pose", 0, pose={"head.nod": 8}, keep=True)], shots=[shot(0, "zane_s", "close", "chest", 6, amount=.2)])
beat("", dur=2.65, after=.1, set="alien_city", look=ON, helmets=A_, place={"alien": [-6.4, -1.5, -14]}, props=L3 + swap("moon map", [("dome_map_12", 0), ("dome_map_9", .7), ("dome_map_6", 1.05), ("dome_map_3", 1.4), ("dome_map_0", 1.85)], [2, -13, 0]),
     do=[do("alien", "pose", .1, pose={"larm.swing": 120, "larm.raise": 20, "head.nod": -8}, keep=True)], frames=[sd("lights out", -1, -8, 0, 18, 5, 24)], sfx=[["ui_toggle", .6, 1.0], ["thud", .7, .7], ["thud", 1.05, .7], ["thud", 1.4, .8], ["powerdown", 1.85, 1.0]],
     shots=[shot(0, "prop:lights out", "wide", "ground", 0, world_az=True, amount=.18)])
t = "Jax? The lights went out. All of them. The Mayor says we have air until tomorrow."
beat(t, set="dome_city", look=dict(OFF, exposure=.1), lead=.65, place={"boy": [-1.6, 4, 0], "mayor": [5.4, .6, 14], "dad": [-6.2, 1.2, -14]}, signs=[{"text": "AIR: 1 DAY", "pos": [-2.3, -4, 10.6], "color": RED, "show": W(t, "air"), "size": .7, "sfx": "ui_error"}],
     do=[do("boy", "hold", 0, item="phone")] + talk("boy", t, "sad") + [do("boy", "look", 0, nod=8), do("boy", "look", W(t, "all"), nod=-14, turn=16), do("mayor", "face", 0, face="sad"), do("dad", "face", 0, face="sad"), do("mayor", "pose", W(t, "mayor"), pose="shrug", face="worried", keep=True)],
     shots=[shot(0, "boy", "close", "chest", 6, amount=.2), shot(W(t, "all", off=-.05), ["boy", "mayor", "dad"], "medium", "chest", 0, world_az=True, amount=.18), shot(W(t, "mayor", off=-.05), "mayor", "medium", "chest", -8, amount=.12), shot(W(t, "until", off=-.05), "boy", "close", "chest", -8, amount=.15)])
t = "It was the smallest light on the Moon. And now it was the only one they had."
TC = {"power": True, "exposure": -.45}
beat(t, set="alien_city", look=TC, helmets=OPEN, lead=.7, place={"jax_s": [0, 3, 0]}, props=[TW(0)], do=[do("jax_s", "hold", 0, item="torch"), do("jax_s", "face", 0, face="sad"), do("jax_s", "look", 0, nod=16, turn=14), do("jax_s", "face", W(t, "only"), face="neutral"), do("jax_s", "look", W(t, "only"), nod=-2, turn=0)],
     sfx=[["sparkle", .2, .5]], shots=[shot(0, "jax_s", "medium", "chest", -12, amount=.3), shot(W(t, "and", off=-.05), "jax_s", "medium", "chest", 10, amount=.35)])
t = "Leave it with me."
beat(t, set="alien_city", look=ON, helmets=OPEN, lead=.35, place={"jax_s": [0, 3.4, 0]}, props=[TW(3), park("team", 7, -5, -18, name="team rover")], do=[do("jax_s", "hold", 0, item="torch")] + talk("jax_s", t, "smug"), shots=[shot(0, "jax_s", "close", "ground", 0, amount=.25)])
LINE = [park("team", -5.4, -9, 6, name="rover team"), park("kai", 5.4, -9, -6, name="rover kai")]
t = "Four teenagers. Two broken rovers. Millions of people holding their breath."
beat("Four teenagers. Two broken rovers.", set="alien_city", look=ON, lead=.45, place={"jax_s": [-5.2, -1, 0], "mia_s": [-1.8, -.2, 0], "zane_s": [1.8, -.2, 0], "kai_s": [5.2, -1, 0]}, props=L3 + LINE, do=[do(w, "walk", 0, to=[x, 3.4], stop=False) for w, x in (("jax_s", -5.2), ("mia_s", -1.8), ("zane_s", 1.8), ("kai_s", 5.2))] + [do(w, "face", 0, face="smug") for w in ("jax_s", "mia_s", "zane_s", "kai_s")],
     sfx=[["whoosh", 0, .4], ["thud", 0, .4]], frames=[sd("two rovers", 0, -8, 0, 17, 6, 10)], shots=[shot(0, ["jax_s", "mia_s", "zane_s", "kai_s"], "medium", "ground", 0, world_az=True, amount=.12, pose_at=.8), shot("w2-0.05", "prop:two rovers", "wide", "ground", -10, world_az=True, amount=.15)])
t = "Millions of people holding their breath."
beat(t, set="dome_city", look=OFF, place={"boy": [-2, 4, 0], "dad": [2, 3.4, 0], "mum": [6, 2.4, 6], "gran": [-6, 2.4, -6], "lily": [-9.4, -.4, -8], "teach": [9.4, -.4, 8]}, do=[do(w, "pose", 0, pose={"arms.swing": [128, 128], "arms.raise": [-24, -24], "head.nod": -8}, face="shock", keep=True) for w in ("boy", "gran", "teach")] + [do(w, "face", 0, face="worried") for w in ("dad", "mum", "lily")], life=[0, 3],
     shots=[shot(0, ["boy", "dad", "mum", "gran"], "medium", "chest", 0, world_az=True, amount=.18)])
t = "And drivers with three eyes, four arms, and ten thousand years of practice."
beat(t, set="alien_city", look=ON, helmets=dict(ALIEN, al2="alien", al3="alien"), place={"alien": [0, -2, 0], "al2": [-5.6, -4, -8], "al3": [5.6, -4, 8]}, props=L3 + [dict(FLEET, pos=[0, -20, 0])], do=[do("alien", "pose", W(t, "four"), pose={"arms.raise": [70, 70]}, keep=True), do("al2", "pose", W(t, "four", off=.1), pose={"arms.raise": [60, 60]}, keep=True), do("al3", "pose", W(t, "four", off=.15), pose={"arms.raise": [60, 60]}, keep=True)],
     frames=[sd("alien racers", 0, -18, 0, 26, 6, 13)], sfx=[["engine", 0, .5]], shots=[shot(0, "alien", "close", "chest", 0, amount=.15), shot(W(t, "four", off=-.08), ["alien", "al2", "al3"], "medium", "ground", 0, world_az=True, amount=.12), shot(W(t, "ten", off=-.02), "prop:alien racers", "wide", "ground", 14, world_az=True, amount=.15)])
PX = [TW(3)]
t = "Zane, do we have a map?"
cabin(t, "jax_s", "worried", lead=.4, speed=0, props=[], acts=[do("jax_s", "look", .1, turn=-18)], not_shown={"map": "they have none: that is the joke"})
cabin("No.", "zane_s", "blank", lead=.12, speed=0, size="close")
cabin("Mia, will the rovers hold?", "jax_s", "worried", lead=.18, speed=0, acts=[do("jax_s", "look", .05, turn=-34)], not_shown={"rovers": "they are sitting in one"})
cabin("No.", "mia_s", "blank", lead=.12, speed=0, size="close")
cabin("Kai, do you know a shortcut?", "jax_s", "happy", lead=.2, speed=0, size="close")
t = "I know all of them."
cabin(t, "kai_s", "smug", lead=.35, speed=0)
t = "Guys… I think we've just started another race."
beat(t, set="alien_city", look=ON, lead=1.0, helmets={"kai_s": "eyes:#7df9ff"}, place={"kai_s": [0, 1.2, 0]}, props=L3 + [dict(FLEET, pos=[0, -20, 0]), park("kai", 6.5, -7, -16, name="rover_dark")], do=[do("kai_s", "face", 0, face="blank")] + talk("kai_s", t, "smug") + [do("kai_s", "look", 0, nod=20), do("kai_s", "look", .55, nod=-2)], sfx=[["sparkle", .55, .7], ["rise", W(t, "just"), .7]],
     shots=[shot(0, "kai_s", "medium", "ground", 0, amount=.25), shot(W(t, "think", off=-.05), "kai_s", "xclose", "chest", 4, amount=.3)])
beat("", dur=1.15, after=.12, set="alien_city", look=ON, place={}, props=L3 + [dict(FLEET, pos=[0, -24, 0], path=[[0, 0, -24, 0, 0, 0], [.35, 0, -24, 0, .6, 6], [1.15, 0, 26, 0, 2, 4]])] + [rv(n, [[0, x, -9, 0, 0, 0], [.3, x, -9, 0, .3, 6], [1.15, x * 1.4, 34, 0, 1.5, 3]], name=n + " rover") for n, x in (("team", -5), ("kai", 5))],
     frames=[sd("everyone", 0, -14, 0, 24, 6, 14)], sfx=[["engine", 0, 1.0], ["engine", .1, 1.0], ["rise", 0, .8], ["whoosh", .35, 1.0], ["whoosh", .7, .9]], shots=[shot(0, "prop:everyone", "wide", "ground", 0, world_az=True, amount=.1, kick=.35)])
beat("", dur=2.9, after=1.3, set="black_card", place={}, frames=[sd("title", 0, 0, 0, 13, 1, 12)], texts=[{"text": x, "pos": [0, 0, z], "size": s, "color": c, "emit": 3.0, "show": sh} for x, z, s, c, sh in (("THE REAL", 8.6, 1.7, WHITE, .25), ("MOON RACE", 5.6, 1.7, AMBER, .25), ("BEGINS.", 2.6, 1.7, WHITE, .75))],
     sfx=[["thud", .25, 1.0], ["thud", .75, 1.0], ["powerdown", .0, .4]], shots=[shot(0, "prop:title", "wide", "chest", 0, world_az=True, amount=.12)])

# Words the checker cannot match to the new pictures by itself (the picture is there).
for start, word, why in (("Things weigh", "jump", "the rovers do the jumping: two of them fly right over the camera"), ("Kai, that's a wall.", "wall", "the huge cliff straight ahead"),
                         ("Every year, we gave", "gave", "he spreads his arms; the race map is the next picture"), ("This race also", "race", "the alien racers in their rows")):
    b = next(b for b in beats[N1:] if b["text"].startswith(start))
    b["not_shown"] = dict(b.get("not_shown") or {}, **{word: why})

# A frame box says what the picture should hold: size each shot so that the box fills the tall screen.
for b in beats[N1:]:
    fr = {f["name"]: f["size"] for f in b.get("frames", [])}
    for q in b["shots"]:
        n = q["on"][5:] if isinstance(q["on"], str) and q["on"].startswith("prop:") else None
        if n in fr and q["size"] == "wide":
            w, _, h = fr[n]
            q["size"] = round(min(.66, h / max(h * 1.25, w * 1.12 / .5625)), 3)

# =================================================================== write it
CAST = dict(old["cast"], vex="vex_suit", alien="alien", al2="alien", al3="alien", _no_vex="tess")
plan = {"caption_base": 0.72, "cast": CAST, "belly": False, "helmets": SUIT, "beats": beats}
v = json.load(open(os.path.join(CLIP, "timings.json")))                    # Adam's real word times
real = os.path.join(CLIP, "timings_voice.json")
if not v.get("staging"):
    json.dump(v, open(real, "w"))
v = json.load(open(real))
o = json.load(open(os.path.join(ROOT, "examples", "moon_race", "part1_times.json")))
n = len(o["words"])
assert o["words"] == v["words"][:n]
json.dump(dict(words=v["words"], times=v["times"]), open(os.path.join(CLIP, "captions.json"), "w"))
json.dump(dict(v, times=o["times"] + v["times"][n:], staging=True), open(os.path.join(CLIP, "timings.json"), "w"))
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), indent=1)
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w", encoding="utf8"), indent=1)
words = " ".join(b["text"] for b in beats).split()
print(len(beats), "beats;", "words match the recording" if words == v["words"] else "WORDS DIFFER: %s" % [(a, b) for a, b in zip(words, v["words"]) if a != b][:4])
