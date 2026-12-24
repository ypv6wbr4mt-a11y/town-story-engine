"""Writes bounce/clips/academy2/plan.json ("In This Academy, Part 2: The Final Test").
Run: python examples/academy2/make_plan.py     then: python bounce/tools/vo_gaps.py bounce/clips/academy2
Sets: academy_lab (look academy_lab_open = the round door has rolled away), academy_vault, academy_hall. +x = screen left; camera = +y.
People turn to stone and back with wear kind "stone" (render/elements.py)."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "academy2", "plan.json")
HALL, LAB, VAULT = "academy_hall", "academy_lab", "academy_vault"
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


def do(who, verb, at=0, **kw):
    return dict(who=who, do=verb, at=at, **kw)


def pose(who, p, at=0, face=None, **kw):
    return dict(who=who, do="pose", pose=p, at=at, keep=True, **({"face": face} if face else {}), **kw)


def face(who, f, at=0):
    return dict(who=who, do="face", face=f, at=at)


def fx(mode, el, on, at=0, until=None, size=1.0, **kw):
    d = dict(mode=mode, el=el, at=at, size=size, **{"from" if mode == "stream" else "on": on}, **kw)
    return dict(d, until=until) if until is not None else d


UP = {"rarm.swing": 160, "larm.swing": 160, "rarm.raise": 24, "larm.raise": 24, "head.nod": -10}
WIDE = {"rarm.raise": 62, "larm.raise": 62, "rarm.swing": 14, "larm.swing": 14, "head.nod": -6}
GRAB = {"rarm.swing": 70, "larm.swing": 70, "torso.pitch": -8}
REACH = {"rarm.swing": 92, "rarm.raise": -4}
SHIELD = {"rarm.swing": 118, "larm.swing": 104, "rarm.raise": -10, "larm.raise": -10, "head.turn": 14, "torso.pitch": -6}
RUNP = {"rarm.swing": 62, "larm.swing": -52, "rleg.swing": -30, "lleg.swing": 30, "torso.pitch": 8}
BEG = {"rarm.swing": 78, "rarm.raise": 6, "larm.raise": 24, "head.nod": -8}
LAMPS = [[0, -6, 34], [0, -26, 34], [0, 14, 34]]


def lamps(on=True, blink=None):
    if not blink:
        return [dict(prop="ac_chandelier" if on else "ac_chandelier_off", name="chandelier", pos=p, scale=1.5) for p in LAMPS]
    out = []
    for i, p in enumerate(LAMPS):
        ks = [[t + .03 * i, bool(k % 2 == 0)] for k, t in enumerate(blink)]
        out.append(dict(prop="ac_chandelier", name="chandelier", pos=p, scale=1.5, vis=[[0, True]] + [[t, v] for t, v in ks][1:]))
        out.append(dict(prop="ac_chandelier_off", name="chandelier off", pos=p, scale=1.5, vis=[[0, False]] + [[t, not v] for t, v in ks][1:]))
    return out


MIST = [dict(prop="twin_crystal", name="crystal", pos=[0, -25, 0])]
# the four who failed, where they stand in the chamber: name -> (place, pose, face)
STONES = {"skye": ([3.8, -7, 10], SHIELD, "scream"), "finn": ([-3.8, -7, -10], RUNP, "scream"), "nia": ([8.8, -14, 16], BEG, "worried"), "gabe": ([-8.8, -14, -16], dict(WIDE, **{"rarm.raise": 40, "larm.raise": 40}), "scream")}


def stones(*names, **hide):
    """place, do and wear for the stone students (hide: name -> the moment they wake up)."""
    names = names or tuple(STONES)
    return ({n: STONES[n][0] for n in names}, [pose(n, STONES[n][1], 0, STONES[n][2], pre=True) for n in names],
            [dict(who=n, kind="stone", **({"hide": hide[n]} if n in hide else {})) for n in names])


# 0 HOOK: a student runs for the door... and turns to stone in the middle of a step -------------------------------------------
t = "In my academy, nobody with two powers had ever survived the final test…"
pl, d, w = stones("skye")
beat(t, VAULT, {"finn": [9.5, -17, 84], "skye": [-9, -4, -24]},
     [fly(0, [0, -16, -9, 2.4, 4, -17, 5.4, 52], [1.0, -17, -9.5, 2.2, -8, -15, 5.2, 56], on="finn", shake=.04),
      fly(1.0, [1.0, 18, -4, 2.2, -6, -14.5, 5.4, 46], [2.0, 17, -3.5, 2.2, 7, -10.2, 5.2, 54], on="finn", shake=.04),
      fly(2.0, [2.0, -2.4, 14.5, 2.0, 7, -9.5, 5.4, 54], [3.0, -2.8, 17.0, 2.4, .5, 2, 5.0, 54], [3.4, -3.0, 16.4, 2.6, -.6, 4.4, 4.8, 50], on="finn", shake=.04),
      fly(W(t, "final", -.06), [W(t, "final", -.06), -1.0, 12.6, 4.6, -.8, 5.0, 5.0, 46], [W(t, "test", .7), -3.2, 11.0, 4.8, -.8, 5.0, 5.0, 38], on="finn")],
     do=d + [face("finn", "scream"), do("finn", "run", 0, to=[-8, -15], stop=False), do("finn", "run", 1.0, to=[8, -10], stop=False), do("finn", "run", 2.05, to=[-1.3, 5.6], stop=False)],
     wear=w + [dict(who="finn", kind="stone", show=W(t, "survived", -.1), dur=.75), dict(who="finn", kind="eyes2", hide=W(t, "survived", .25))], props=MIST,
     fx=[fx("aura", "blue", "finn.l", 0, W(t, "survived"), 1.1), fx("aura", "red", "finn.r", 0, W(t, "survived"), 1.1),
         fx("pillar", "blue", [6, -13, 0], .25, 2.6, h=14, size=1.3), fx("pillar", "red", [-6, -13, 0], .6, 2.6, h=14, size=1.3),
         dict(mode="burst", els=["blue", "red"], on=[0, -21, 9], size=8, at=0), dict(mode="burst", els=["blue", "red"], on=[-.7, 4.6, 4], size=4, at=W(t, "survived", .1))],
     sfx=[["whoosh", 0, .8], ["ac_boom", 0, .9], ["ac_petrify", W(t, "survived", -.1), 1.0], ["ac_boom", W(t, "survived", .4), .6]])

# 1 my turn ---------------------------------------------------------------------------------------------------------------------
t = "and now, it was my turn."
beat(t, LAB, {"hero": [0, -9, 0], "principal": [6.2, -15, 14]},
     [fly(0, [0, -2.8, 6.5, 2.2, .6, -6, 5.8, 56], [1.1, -1.2, 5.6, 3.6, .3, -4.4, 5.2, 46], [2.0, -.5, 4.2, 4.6, .1, -4, 4.8, 36], on="hero")],
     do=[face("hero", "worried"), do("hero", "walk", 0, to=[0, -4]), face("principal", "smug"), face("hero", "blank", W(t, "turn", -.1))],
     wear=[dict(who="hero", kind="eyes2", show=W(t, "turn"))], sfx=[["ac_boom", 0, .6], ["ac_energy", W(t, "turn", -.2), .5]])

# 2 the door --------------------------------------------------------------------------------------------------------------------
t = "The principal opened the secret door."
OPEN = W(t, "opened", .1)
DOOR = dict(prop="final_door", name="secret door", pos=[0, -33.9, 9.5], path=[[0, 0, -33.9, 0, 9.5, 0, 1, 0], [OPEN, 0, -33.9, 0, 9.5, 0, 1, 0], [W(t, "secret"), 0, -32.6, 0, 9.5, 0, 1, 0], [W(t, "door", .9), 17.2, -32.6, 0, 9.5, 0, 1, 118]])
beat(t, LAB, {"principal": [-6.4, -13.6, -34], "hero": [5.6, -14.5, 52]},
     [fly(0, [0, .8, -3.4, 3.6, -5.4, -13.6, 6.0, 52], [1.0, .2, -4.0, 3.6, -5.2, -14.6, 6.2, 54], on="principal"),
      fly(W(t, "secret", -.05), [W(t, "secret", -.05), 1.5, 12, 4.2, 0, -30, 9.0, 60], [W(t, "door", 1.5), .3, 7.5, 4.6, 0, -30, 8.6, 60], on=["principal", "hero"], shake=.05)],
     gap=.15, look="academy_lab_open", props=[DOOR], do=[face("principal", "smug"), pose("principal", {"larm.raise": 86, "larm.swing": 18}, OPEN), face("hero", "shock"), pose("hero", {"rarm.swing": 96, "head.turn": 8}, W(t, "door", .25))],
     sfx=[["ac_stone_door", OPEN, 1.0], ["ac_boom", W(t, "door", .5), .7]])

# 3 turned to stone ---------------------------------------------------------------------------------------------------------------
t = "Behind it stood every student who had ever failed… turned to stone."
pl, d, w = stones()
beat(t, VAULT, {**pl},
     [fly(0, [0, 8.0, 17, 8.5, 0, -11, 5.2, 58], [1.6, 2.0, 15.0, 6.0, 0, -10, 5.2, 60], [2.35, 0, 13.0, 5.4, 0, -10, 5.2, 62], on=["skye", "finn"]),
      fly(W(t, "turned", -.06), [W(t, "turned", -.06), 1.6, 3.2, 4.2, 3.8, -7, 5.2, 46], [W(t, "stone", 1.1), 2.2, 1.0, 4.6, 3.8, -7, 5.2, 36], on="skye")],
     gap=1.25, do=d, wear=w, props=MIST, sfx=[["ac_boom", 0, .8], ["ac_eerie", W(t, "turned", -.1), .6]])

# 4 the photograph of 1921 ----------------------------------------------------------------------------------------------------------
t = "Then I saw the oldest photograph. 1921… and it was him."
PH = dict(prop="portrait_principal", name="oldest photograph", pos=[22.35, -24.0, 7.6], yaw=90)
beat(t, LAB, {"hero": [14.4, -25.6, -76], "principal": [8, -8, 0]},
     [fly(0, [0, 21.2, -29.2, 5.0, 14.4, -25.6, 5.2, 50], [1.0, 20.4, -28.6, 4.9, 14.4, -25.6, 5.0, 42], on="hero"),
      fly(W(t, "photograph", -.1), [W(t, "photograph", -.1), 10.6, -26.6, 6.4, 22, -24, 6.7, 50], [W(t, "and", -.1), 14.4, -25.4, 6.9, 22, -24, 7.3, 46], on="prop:oldest photograph"),
      fly(W(t, "and"), [W(t, "and"), 8.4, 2.0, 4.6, 8, -8, 5.0, 44], [W(t, "him", .6), 8.1, -1.4, 4.7, 8, -8, 4.9, 34], on="principal")],
     gap=.55, props=[PH], do=[face("hero", "shock"), do("hero", "look", .1, turn=8), do("hero", "hide", W(t, "photograph", -.1)), face("principal", "blank"), face("principal", "evil", W(t, "him", -.05))],
     sfx=[["ac_eerie", W(t, "1921", -.1), .6], ["ac_boom", W(t, "him", -.05), 1.0]])

# 5 he has two powers too --------------------------------------------------------------------------------------------------------------
t = "He had two powers too."
beat(t, LAB, {"principal": [0, -9, 0]}, [fly(0, [0, 4.6, 4.4, 1.8, 0, -9, 6.2, 54], [2.0, 1.2, 3.2, 2.2, 0, -9, 6.4, 52], on="principal", shake=.03)],
     gap=.2, wear=[dict(who="principal", kind="eyes2", show=.12)], do=[face("principal", "evil"), pose("principal", WIDE, .1), do("principal", "fly", W(t, "two"), h=1.6, dur=.9)],
     fx=[fx("aura", "blue", "principal.l", .12, size=1.7), fx("aura", "red", "principal.r", W(t, "two", -.05), size=1.7), fx("pillar", "blue", [7.5, -13, 0], W(t, "two"), h=15, size=1.4), fx("pillar", "red", [-7.5, -13, 0], W(t, "powers"), h=15, size=1.4)],
     sfx=[["ac_energy", 0, .9], ["ac_boom", W(t, "two"), .7]])

# 6 a hundred years of stealing -----------------------------------------------------------------------------------------------------------
t = "And for over 100 years, he had been stealing ours to stay young."
ST = W(t, "stealing")
beat(t, VAULT, {"principal": [0, -13, 0], "nia": [4.8, -8.4, 58], "gabe": [-4.8, -8.4, -58]},
     [fly(0, [0, -5, 11, 7.0, 0, -9, 5.4, 60], [1.4, -2, 10.5, 5.4, 0, -9, 5.8, 60], [W(t, "stealing", .4), 0, 9.6, 4.8, 0, -9.5, 5.6, 60], on="principal"),
      fly(W(t, "ours", .1), [W(t, "ours", .1), 1.6, -5.2, 4.2, 0, -13, 5.6, 48], [W(t, "young", .6), .8, -6.8, 4.5, 0, -13, 5.4, 38], on="principal", shake=.03)],
     gap=.25, props=MIST, do=[face("principal", "smug"), pose("principal", WIDE, 0, pre=True), face("principal", "evil", ST), face("nia", "shock"), face("gabe", "shock"),
                     pose("nia", {"rarm.raise": 50, "larm.raise": 50, "head.nod": -14}, 0, pre=True), pose("gabe", {"rarm.raise": 50, "larm.raise": 50, "head.nod": -14}, 0, pre=True)],
     wear=[dict(who="principal", kind="eyes2"), dict(who="nia", kind="stone", show=ST), dict(who="gabe", kind="stone", show=W(t, "stealing", .15))],
     fx=[dict(fx("stream", "blue", "nia.chest", 0, W(t, "ours", .1), .9), to="principal.l"), dict(fx("stream", "red", "gabe.chest", .1, W(t, "ours", .1), .9), to="principal.r"),
         fx("aura", "blue", "principal.l", 0, size=1.4), fx("aura", "red", "principal.r", 0, size=1.4), dict(mode="ring", els=["blue", "red", "blue", "red"], on=[0, -13, 3.2], radius=3.6, size=.6, at=W(t, "ours"))],
     sfx=[["ac_drain", 0, .7], ["ac_petrify", ST, .9]])

# 7 my blue power is gone --------------------------------------------------------------------------------------------------------------------
t = "He raised his hand… and my blue power was gone."
GONE = W(t, "gone", -.1)
beat(t, VAULT, {"hero": [4.0, 1.0, 48], "principal": [-4.0, -2.0, -46]},
     [fly(0, [0, .6, 7.6, 3.0, -4.2, -2.0, 5.6, 52], [1.2, -.6, 8.4, 3.2, -3.9, -2.0, 5.6, 52], on="principal"),
      fly(W(t, "and", -.1), [W(t, "and", -.1), -.6, 19.5, 3.4, 0, 0, 5.0, 60], [W(t, "power", .2), -.2, 18.6, 3.6, 0, 0, 4.9, 60], on=["hero", "principal"], shake=.05),
      fly(W(t, "gone", -.22), [W(t, "gone", -.22), .6, 7.6, 4.4, 4.4, 1.0, 4.7, 44], [W(t, "gone", .6), 1.0, 6.8, 4.4, 4.4, 1.0, 4.6, 38], on="hero")],
     gap=.35, props=MIST, do=[face("principal", "smug"), pose("principal", REACH, W(t, "raised")), face("principal", "evil", W(t, "hand")), face("hero", "shock"), pose("hero", {"rarm.raise": 44, "larm.raise": 44, "head.nod": -12, "torso.pitch": -8}, W(t, "hand", .15), "shock"),
                     face("hero", "worried", GONE)],
     wear=[dict(who="hero", kind="eyes2", hide=GONE), dict(who="hero", kind="eyes2", only="red", show=GONE), dict(who="principal", kind="eyes2")],
     fx=[dict(fx("stream", "blue", "hero.chest", W(t, "hand", .1), GONE, 1.1), to="principal.r"), fx("aura", "blue", "principal.r", W(t, "hand"), size=1.5), fx("aura", "blue", "hero.l", 0, GONE, 1.0), fx("aura", "red", "hero.r", 0, size=.9)],
     sfx=[["ac_drain", W(t, "hand"), 1.0], ["ac_boom", GONE, .9]])

# 8 one mistake --------------------------------------------------------------------------------------------------------------------------------
t = "But he made one mistake."
beat(t, VAULT, {"hero": [0, 0, 0]}, [fly(0, [0, 2.0, 7.0, 3.4, 0, 0, 5.0, 42], [1.9, .3, 5.6, 4.4, 0, 0, 4.9, 34], on="hero")],
     gap=.5, props=MIST, do=[pose("hero", {"head.nod": 24, "rarm.raise": 8, "larm.raise": 8}, 0, "worried", pre=True), pose("hero", {"head.nod": 0, "rarm.raise": 16, "larm.raise": 16}, W(t, "one", -.1), "furious")],
     wear=[dict(who="hero", kind="eyes2", only="red")], fx=[fx("aura", "red", "hero.r", W(t, "one"), size=1.0)], sfx=[["ac_boom", W(t, "one"), .7]])

# 9 red gives back --------------------------------------------------------------------------------------------------------------------------------
t = "My red power didn't destroy things… it gave power back."
pl, d, w = stones("skye", "finn")
GIVE = W(t, "gave")
beat(t, VAULT, {"hero": [0, 2.5, 0], **pl},
     [fly(0, [0, -4.6, 9.6, 2.6, 0, 0, 5.6, 54], [2.2, -2.0, 11, 3.0, 0, 0, 5.6, 54], on="hero"),
      fly(W(t, "it", -.08), [W(t, "it", -.08), 1.8, 5.0, 4.8, 3.8, -7, 5.2, 46], [W(t, "back", .5), 2.2, 1.0, 4.9, 3.8, -7, 5.2, 34], on="skye")],
     gap=.15, props=MIST, not_shown={"gave": "the red beam brings light back into the statue's eyes"}, do=d + [face("hero", "furious"), pose("hero", {"rarm.swing": 128, "rarm.raise": 22, "larm.raise": 18}, W(t, "red", -.1), "grin"), do("hero", "hide", W(t, "it", -.08))],
     wear=w + [dict(who="hero", kind="eyes2", only="red"), dict(who="skye", kind="eyes2", show=W(t, "back", -.05))],
     fx=[fx("aura", "red", "hero.r", W(t, "red", -.1), W(t, "it", -.08), 1.9), dict(mode="ring", els=["red", "red", "red"], on=[0, 1.5, 3.2], radius=3.2, size=.5, at=W(t, "power"), until=W(t, "it", -.08)),
         dict(fx("stream", "red", [-1.5, 2.0, 5.0], GIVE, size=.9), to="skye.chest")],
     sfx=[["ac_energy", W(t, "red"), .8], ["ac_chime", W(t, "back"), .6]])

# 10 they wake up ------------------------------------------------------------------------------------------------------------------------------------
t = "So I touched the stone… and one by one, they woke up."
O1, O2 = W(t, "one"), W(t, "one", 0, 2)
pl, d, w = stones(skye=W(t, "stone"), finn=O1, nia=W(t, "by", .06), gabe=O2)
pl["skye"], pl["hero"] = [3.5, -4.3, 26], [-.6, -5.6, -72]
CH = {"rarm.swing": 150, "larm.swing": 150, "rarm.raise": 20, "larm.raise": 20}
beat(t, VAULT, pl,
     [fly(0, [0, 4.6, 6.2, 4.4, 2.0, -5.2, 5.0, 48], [1.5, 3.0, 6.6, 4.4, 2.2, -5.2, 5.0, 46], on=["hero", "skye"]),
      fly(W(t, "and"), [W(t, "and"), -1.6, 4.6, 4.4, -3.8, -7, 5.2, 44], [O1 + "+.42", -2.2, 3.4, 4.5, -3.8, -7, 5.2, 40], on="finn"),
      fly(O2 + "-.12", [O2 + "-.12", 0, 17, 6.6, 0, -8, 5.2, 62], [W(t, "up", .5), 0, 14.6, 5.4, 0, -8, 5.2, 62], on=["skye", "finn", "nia", "gabe"])],
     gap=.4, wear=w + [dict(who="hero", kind="eyes2", only="red")], props=MIST,
     do=d + [pose("hero", REACH, 0, "worried", pre=True), face("hero", "joy", W(t, "stone", .4))] +
        [x for n, a in (("skye", W(t, "stone", .5)), ("finn", O1 + "+.45"), ("nia", O2 + "+.1"), ("gabe", O2 + "+.5")) for x in (face(n, "shock", a), pose(n, CH, a + ("" if n == "finn" else ""), "joy"))],
     fx=[fx("aura", "red", "hero.r", 0, size=1.3), dict(mode="burst", els=["red", "blue"], on=[3.9, -3.4, 4], size=4, at=W(t, "stone")), dict(mode="burst", els=["red", "blue"], on=[-3.8, -6, 4], size=4, at=O1), dict(mode="burst", els=["red", "blue"], on=[-8.8, -13, 4], size=4, at=O2)],
     sfx=[["ac_wake", W(t, "stone"), .9], ["ac_wake", O1, .8], ["ac_wake", O2, .8]])

# 11 five against one -----------------------------------------------------------------------------------------------------------------------------------
t = "Five students. Ten powers. One principal."
FIVE = {"hero": [0, 0, 0], "skye": [3.6, -5, 8], "finn": [-3.6, -5, -8], "nia": [8.8, -12.5, 16], "gabe": [-8.8, -12.5, -16]}
EY = [dict(who=n, kind="eyes2") for n in FIVE]
TEN = W(t, "ten", -.06)
beat(t, VAULT, {**FIVE, "principal": [0, 24, 180]},
     [fly(0, [0, -.6, 18.8, 4.6, 0, -4, 5.0, 62], [1.3, -.2, 16.2, 4.2, 0, -4, 5.2, 60], on=list(FIVE)),
      fly(TEN, [TEN, 0, 13.6, 1.8, 0, -4, 7.4, 66], [W(t, "powers", .6), 0, 15.6, 2.0, 0, -4, 7.8, 66], on=["hero", "skye", "finn"], shake=.05),
      fly(W(t, "one", -.06), [W(t, "one", -.06), 2.4, 14.0, 5.4, 0, 24, 5.4, 48], [W(t, "principal", .8), 1.0, 16.4, 5.0, 0, 24, 5.1, 42], on="principal")],
     gap=.35, props=MIST, wear=EY + [dict(who="principal", kind="eyes2")],
     do=[face(n, f) for n, f in (("hero", "furious"), ("skye", "furious"), ("finn", "grin"), ("nia", "furious"), ("gabe", "smug"))] + [pose(n, UP, W(t, "ten", .05 * i)) for i, n in enumerate(FIVE)] +
        [face("principal", "shock"), pose("principal", GRAB, W(t, "one")), do("principal", "backwards", W(t, "principal"), dist=1.6, dur=1.0)],
     fx=[fx("aura", el, n + "." + h, W(t, "ten", .05 * i), size=1.3) for i, n in enumerate(FIVE) for h, el in (("l", "blue"), ("r", "red"))] + [fx("pillar", "blue", [7, -11, 0], W(t, "ten"), h=18, size=1.7), fx("pillar", "red", [-7, -11, 0], W(t, "powers"), h=18, size=1.7)],
     sfx=[["ac_boom", 0, .8], ["ac_energy", W(t, "ten"), .9], ["ac_boom", W(t, "ten"), .9], ["ac_boom", W(t, "one"), .6]])

# 12 he turns to stone himself (no words) ------------------------------------------------------------------------------------------------------------------
beat("", VAULT, {"principal": [0, 25.6, 180]}, [fly(0, [0, 2.4, 15.0, 2.6, 0, 25, 6.0, 56], [.75, 1.0, 15.8, 3.2, 0, 25, 5.8, 54], [1.8, 0, 18.6, 4.6, 0, 25, 5.3, 44], on="principal", shake=.05)],
     dur=1.85, after=.42, props=[], wear=[dict(who="principal", kind="eyes2", hide=1.0), dict(who="principal", kind="stone", show=.5, dur=.8)],
     do=[pose("principal", dict(SHIELD, **{"head.turn": 0}), 0, "scream", pre=True)],
     fx=[dict(fx("stream", el, [x, 20.5, z], .05 * i, 1.05, .6, gain=.2), to="principal.chest") for i, (x, z, el) in enumerate(((8, 3, "blue"), (-8, 3, "red"), (7, 10, "red"), (-7, 10, "blue")))] + [dict(mode="burst", els=["blue", "red"], on=[0, 24.4, 4.5], size=6, at=.95)],
     sfx=[["ac_drain", 0, .7], ["ac_petrify", .45, 1.0], ["ac_boom", .95, 1.0]])

# 13 the new statue --------------------------------------------------------------------------------------------------------------------------------------------
t = "Now, there's a new statue in the main hall…"
PLINTH = dict(prop="ac_plinth", name="pedestal", pos=[0, -9, 0])


def statue(y=-9.0, z=2.0):
    p = dict(SHIELD, **{"head.turn": 0})
    return [do("principal", "glide", 0, path=[[0, 0, y, z], [9, 0, y, z]], face_to=0, face="scream", pose=p)], [dict(who="principal", kind="stone")]


d, w = statue()
CROWD = [[s * x, y, -s * a] for x, y, a in ((11.6, -8, 60), (10.4, -14, 40), (13.4, -2.5, 80), (14.0, -12.6, 50), (6.0, -17.5, 20)) for s in (1, -1)]
beat(t, HALL, {"principal": [0, -9, 0], "hero": [3.9, -2.4, 14], "skye": [-3.9, -2.4, -14], "finn": [6.9, -7.4, 24], "nia": [-6.9, -7.4, -24]},
     [fly(0, [0, 6, 26, 15, 0, -14, 12, 62], [1.2, 2.5, 15, 7.5, 0, -9, 7.0, 58], [W(t, "hall", 1.0), .4, 15.0, 5.4, 0, -9, 6.0, 57], on=["principal", "hero", "skye"])],
     gap=2.55, lead=.12, spots=CROWD, life=[0, 10], life_faces=["happy", "joy", "grin"], seed=5, props=lamps() + [PLINTH], wear=w,
     do=d + [face("hero", "happy"), face("skye", "joy"), face("finn", "grin"), face("nia", "happy"), pose("finn", UP, .5, "joy"), pose("nia", {"larm.swing": 150, "larm.raise": 20}, .8, "joy")],
     confetti=[dict(at=.1, area=[-10, -12, 10, 6], z=17, n=110, dur=3)], sfx=[["ac_chime", 0, .7]])

# 14 free: out of the castle, into the sun --------------------------------------------------------------------------------------------------------------------------
FRONT = "academy_front"
t = "The stolen years were over… and everyone was finally free."
FR = W(t, "and", -.1)
beat(t, FRONT, {"skye": [2.9, -13, 0], "finn": [-2.9, -14, 0], "nia": [8.4, -15, 0], "gabe": [-8.4, -15.5, 0]},
     [fly(0, [0, 2.6, 13, 2.4, 0, -12, 6.6, 60], [FR, 1.2, 22, 2.8, 0, -2, 6.2, 58], on=["skye", "finn"]),
      fly(FR, [FR, -1.6, 27, 7.5, 0, 0, 6.2, 60], [W(t, "free", .9), 1.6, 29, 3.4, 0, 0, 7.6, 60], on=["skye", "finn", "nia", "gabe"])],
     gap=.35, seed=6, do=[x for n, a, b_ in (("skye", 2.9, 2.0), ("finn", -2.9, 1.0), ("nia", 8.4, -2.0), ("gabe", -8.4, -2.5))
                 for x in (face(n, "joy"), do(n, "run", 0, to=[a, b_], stop=True), pose(n, UP, W(t, "everyone", .1 if a > 0 else .22), "joy", hold=9))],
     fireworks=[dict(at=W(t, "everyone"), pos=[-15, -40, 40], color=["#4fc3ff", "#ffffff"], size=13), dict(at=W(t, "free"), pos=[15, -40, 44], color=["#ff5a3c", "#ffd24a"], size=14)],
     confetti=[dict(at=FR, area=[-11, -8, 11, 14], z=17, n=120, dur=3)], sfx=[["ac_chime", 0, .6], ["whoosh", 0, .4]])

# 15 the new rule -----------------------------------------------------------------------------------------------------------------------------------------------------
t = "And in my academy, having two powers isn't a curse anymore."
TW = W(t, "having", -.08)
beat(t, FRONT, {"hero": [0, -6, 0]},
     [fly(0, [0, 3.4, 18, 7.5, 0, -4, 8.5, 60], [TW, 2.4, 13.0, 4.2, 0, 1.4, 5.8, 52], on="hero"),
      fly(TW, [TW, -2.2, 9.6, 3.6, 0, 2, 5.0, 50], [W(t, "anymore", .6), .6, 8.2, 4.4, 0, 2, 5.0, 42], on="hero")],
     gap=.3, seed=6, do=[face("hero", "happy"), do("hero", "walk", 0, to=[0, 2]), pose("hero", {"rarm.raise": 38, "larm.raise": 38, "rarm.swing": 40, "larm.swing": 40}, W(t, "two", -.05), "grin", hold=9)],
     wear=[dict(who="hero", kind="eyes2", show=W(t, "two"))], fx=[fx("aura", "blue", "hero.l", W(t, "two"), size=1.1), fx("aura", "red", "hero.r", W(t, "powers"), size=1.1)],
     sfx=[["ac_energy", W(t, "two", -.1), .7]])

# 16 heroes -----------------------------------------------------------------------------------------------------------------------------------------------------------
t = "It's how heroes are made."
HE = W(t, "heroes", -.05)
beat(t, FRONT, {"hero": [0, 4, 0], "skye": [3.7, -1, 8], "finn": [-3.7, -1, -8], "nia": [8.0, -6.5, 14], "gabe": [-8.0, -6.5, -14]},
     [fly(0, [0, 0, 18.5, 2.2, 0, 0, 7.0, 62], [HE, 0, 20, 2.4, 0, 0, 7.6, 62], [W(t, "made", 1.3), 0, 28, 6.5, 0, -4, 12, 62], on=["hero", "skye", "finn"])],
     gap=.35, after=1.3, seed=6, wear=[dict(who=n, kind="eyes2") for n in FIVE], do=[x for i, n in enumerate(FIVE) for x in (face(n, "grin" if i % 2 else "joy"), pose(n, UP, HE + "+%.2f" % (.05 * i), "joy", hold=9))],
     fx=[fx("aura", el, n + "." + h, HE + "+%.2f" % (.05 * i), size=1.0) for i, n in enumerate(FIVE) for h, el in (("l", "blue"), ("r", "red"))]
     + [fx("pillar", "blue", [13, -10, 0], HE, h=26, size=1.8), fx("pillar", "red", [-13, -10, 0], HE, h=26, size=1.8)],
     fireworks=[dict(at=HE, pos=[0, -50, 52], color=["#ffd24a", "#ffffff"], size=17), dict(at=W(t, "made"), pos=[-17, -44, 40], color=["#ff5a3c", "#ffd24a"], size=13), dict(at=W(t, "made", .35), pos=[17, -44, 42], color=["#4fc3ff", "#ffffff"], size=13)],
     sfx=[["ac_boom", HE, .9], ["ac_energy", HE, .7]])

# 17 the end ----------------------------------------------------------------------------------------------------------------------------------------------------------
beat("", "key_void", {}, [fly(0, [0, 0, 16, 5.4, 0, 0, 5.4, 50], [2.0, 0, 14.2, 5.4, 0, 0, 5.4, 50])], dur=2.0, after=1.3, look="black",
     texts=[dict(text="THE END", pos=[0, 0, 5.2], size=1.75, color="#ffd24a", emit=1.6, show=.12)], sfx=[["ac_chime", .1, .7]])

for i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16):          # the usual caption height lands on a face here
    beats[i]["caption"] = "low"
plan = dict(cast={k: "ac_" + k for k in "hero principal skye finn nia gabe".split()}, extras=KIDS, vo_gaps=gaps, vo_tail=3.6, beats=beats)
json.dump(plan, open(CLIP, "w", encoding="utf8"), indent=1, ensure_ascii=False)
print(len(beats), "beats, gaps", gaps)
