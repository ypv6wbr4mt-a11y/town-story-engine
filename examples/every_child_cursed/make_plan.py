"""Writes bounce/clips/every_child_cursed/plan.json ("In This Town, Every Child Is Born With a Curse", 6 minutes).
Run: python examples/every_child_cursed/make_plan.py        (story text: beats.txt, one line per story beat)

Places: raven_* sets (render/setlib). Magic: plan "fx" (render/curse_fx.py). Cameras: "cam" = flown by hand, else the
normal shots. One long beat of narration is often staged as several plan beats (new place = new plan beat).
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "every_child_cursed")
LINES = [x.strip() for x in open(os.path.join(HERE, "beats.txt"), encoding="utf8") if x.strip()]
PUR, PINK, RED, GOLD, BLUE, GREEN, ORA, WHITE = "#a855f7", "#ff4fd8", "#ff2d55", "#ffd23f", "#60a5fa", "#4ade80", "#ff7a3d", "#ffffff"
KIDS = ["ben", "zoe", "theo", "kai", "lily", "milo", "ivy", "dex", "rosa", "tess", "skye", "remy", "mia"]
beats, used = [], []


def clean(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


class Beat:
    """One plan beat: line = story line number, part = its first/last words (inclusive) or None for the whole line."""

    def __init__(self, line, set_, part=None, **kw):
        ws = LINES[line].split()
        if part:
            a, b = part
            nth = 1
            if isinstance(a, str) and "#" in a:
                a, nth = a.split("#")[0], int(a.split("#")[1])
            i = a if isinstance(a, int) else [k for k, w in enumerate(ws) if clean(w) == a][nth - 1]
            nth = 0
            if isinstance(b, str) and "#" in b:
                b, nth = b.split("#")[0], int(b.split("#")[1])
            j = b if isinstance(b, int) else [k for k, w in enumerate(ws) if clean(w) == b][nth - 1]
            ws = ws[i:j + 1]
        self.ws = ws
        self.d = dict(text=" ".join(ws), set="raven_" + set_, life=[0, 0], place={}, do=[], shots=[], fx=[], sfx=[], **kw)
        if set_ in ("square", "yard") and not kw.get("dry"):
            self.d["fx"].append(dict(kind="rain"))
        self.d.pop("dry", None)
        beats.append(self.d)
        used.append((line, " ".join(ws)))

    def w(self, word, off=None, n=1):
        """time of a word: 'w5+0.2'; numbers = seconds from the beat start"""
        if not isinstance(word, str):
            return word
        k = [i for i, x in enumerate(self.ws) if clean(x) == word]
        if len(k) < n:
            print("NO WORD", word, n, "|", self.d["text"][:70])
            return "w0"
        return "w%d" % k[n - 1] + (("%+g" % off) if off else "")

    def t(self, v):
        if isinstance(v, str) and not re.match(r"w\d", v):
            m = re.match(r"([a-z']+)(#\d)?([+-][\d.]+)?$", v)
            return self.w(m.group(1), float(m.group(3)) if m.group(3) else None, int(m.group(2)[1:]) if m.group(2) else 1)
        return v

    def put(self, **who):
        for k, v in who.items():
            self.d["place"][k] = list(v)
        return self

    def do(self, who, verb, at=0.0, **kw):
        for k in ("until",):
            if k in kw:
                kw[k] = self.t(kw[k])
        self.d["do"].append(dict(who=who, do=verb, at=self.t(at), **kw))
        return self

    def cam(self, at, *pts, **kw):
        self.d["shots"].append(dict(at=self.t(at), cam=[list(p) for p in pts], **kw))
        return self

    def face(self, at, who, d=(7, 5.5), az=(0, 0), h=4.9, lz=4.3, pos=None, **kw):
        """camera in front of somebody's face (az: degrees round them), pushing from d[0] to d[1]"""
        x, y, yaw = (pos or self.d["place"][who])[:3]
        pts = []
        for dd, a in zip(d, az):
            r = math.radians(yaw + a)
            pts.append([x - math.sin(r) * dd, y + math.cos(r) * dd, h, x, y, lz])
        return self.cam(at, *pts, **dict(dict(fov=45), **kw))

    def shot(self, at, on, size="medium", height="chest", az=0, **kw):
        self.d["shots"].append(dict(at=self.t(at), on=on, size=size, height=height, az=az, **kw))
        return self

    def fx(self, kind, **kw):
        for k in ("t", "t0", "show", "hide", "freeze", "move_at", "marks_show", "marks_hide"):
            if k in kw:
                kw[k] = self.t(kw[k])
        for k in ("path", "keys"):
            if k in kw:
                kw[k] = [[self.t(q[0])] + list(q[1:]) for q in kw[k]]
        self.d["fx"].append(dict(kind=kind, **kw))
        return self

    def snd(self, name, at=0.0, g=0.5, dur=None):
        self.d["sfx"].append([name, self.t(at), g] + ([dur] if dur else []))
        return self

    def bolt(self, t, x, y, h=150, **kw):
        return self.fx("bolt", t=t, pos=[x, y], h=h, sfx=[["thunder", 0.08, 0.55]], **kw)

    def text(self, s, pos, size=2, color=PUR, **kw):
        for k in ("show", "hide"):
            if k in kw:
                kw[k] = self.t(kw[k])
        self.d.setdefault("texts", []).append(dict(dict(text=s, pos=list(pos), size=size, color=color, emit=3.5), **kw))
        return self

    def rank(self, letter, label, x, y, color, z=8.6, show=0.0, s=1.0, **kw):
        self.text(letter, (x, y, z), 2.6 * s, color, show=show, **kw)
        self.text(label, (x, y, z - 1.25 * s), 0.85 * s, color, show=show, **kw)
        return self.snd("ui_pop", show, 0.4)

    def prop(self, prop_, pos, **kw):
        for k in ("show", "hide"):
            if k in kw:
                kw[k] = self.t(kw[k])
        if "path" in kw:
            kw["path"] = [[self.t(q[0])] + list(q[1:]) for q in kw["path"]]
        self.d.setdefault("props", []).append(dict(prop=prop_, pos=list(pos), **kw))
        return self

    def mob(self, area, n, **kw):
        return self.fx("mob", area=list(area), n=n, **kw)


B = Beat
MARK = dict(color="#c084fc", parts=["arms", "cheek"])

# =================================================================== 1. THE TOWN OF CURSES
b = B(0, "square", look={"wide": 1})
b.put(lily=(0, 6, 0), ben=(-6, -40, 0)).do("ben", "run", 0.0, to=[-6, -10], stop=True).do("lily", "pose", "born", pose={"larm.swing": 95, "rarm.swing": 95, "larm.raise": -6, "rarm.raise": -6}, face="shock", keep=True)
b.mob((-15, -10, 15, 2), 42, marks="#c084fc", face_to=[0, 40]).mob((-24, 12, -7, 44), 60, marks="#c084fc", face_to=[0, -22]).mob((7, 12, 24, 44), 60, marks="#c084fc", face_to=[0, -22], seed=4)
b.fx("marks", who="lily", **MARK)
b.bolt(0.12, 60, -270, 260).bolt("single", -50, -200, 220)
b.cam(0, (18, 72, 175, 0, -90, 50), (12, 66, 84, 0, -50, 22), (3, 58, 22, 0, -22, 9), dur=1.9, fov=55, ease="out")
b.cam("child-0.1", (2.4, 24, 2.2, 0, 0, 5.4), (1, 19, 3, 0, 4, 5), dur=1.6, fov=52)
b.face("born", "lily", (6.5, 5), (18, 8), lz=3.9)
b.snd("whoosh", 0, 0.5).snd("magic_hum", "born", 0.35)

b = B(1, "square")
b.put(kai=(0, 4, 0)).do("kai", "face", 0, face="happy").do("kai", "pose", 0.9, pose="ta-da", face="joy").do("kai", "shock", "entire")
b.do("kai", "face", "life", face="terror")
b.mob((-13, -8, 13, -0.5), 34, mood="cheer", hide="life", marks="#c084fc", face_to=[0, 6]).mob((-13, -8, 13, -0.5), 34, mood="run", show="life", move_at="life", speed=12, marks="#c084fc", yaw=160)
b.fx("marks", who="kai", **MARK).fx("eyes", who="kai", color=RED, show="life").fx("aura", who="kai", color=RED, show="life", n=22)
b.cam(0, (15, 34, 3, 0, -20, 11), (6, 24, 4, 0, -6, 7), dur=2.4, fov=55)
b.face("dangerous", "kai", (12, 8.5), (-22, -8), h=3, lz=4.6)
b.cam("entire", (4, 17, 2, 0, 2, 5.5), (2, 14, 2, 0, 2, 5.3), dur=1.6, fov=52, shake=0.05)
b.bolt("life", 22, -120, 170).snd("boom", "life", 0.55)

b = B(2, "corridor", look={"marks_on": 1})
b.put(shadow=(-0.4, -3, 60)).do("shadow", "run", "control", to=[-9.4, -0.8])
b.fx("aura", who="shadow", color=PUR, n=26, r=1.9).fx("eyes", who="shadow", color=PUR).fx("ring", t="control+0.35", pos=[-6.6, -0.6, 3], r=5)
b.fx("shards", t="control+0.35", pos=[-7, -0.6, 3], color=PUR, n=20)
b.face(0, "shadow", (7, 5.5), (-40, -25))
b.cam("ability", (2.4, 9.4, 5, -2.0, -2.4, 3.6), (1.2, 8.8, 4.6, -4.4, -1.4, 3.4), dur=1.4, fov=58)
b.snd("whoosh", "ability", 0.5).snd("magic_hum", 0, 0.4)

b = B(3, "square", look={"fountain": "both"})
b.put(stone=(8.2, -4.5, -70)).do("stone", "pose", "turn", pose="hold_forward", face="evil", keep=True)
b.fx("marks", who="stone", color="#cbd5e1").fx("swap", t="touch+0.15", off="rs_water", on="rs_black").fx("shards", t="touch+0.15", pos=[13, -5, 3.4], color="#a5b4fc", n=30)
b.cam(0, (21, 6, 7, 12, -6, 3.4), (18, 4.5, 6, 12, -6, 3.3), dur=1.5, fov=52)
b.cam("touch", (17.5, 4.6, 6.6, 11, -5.6, 3.4), (16, 3.6, 6.2, 10.6, -5.6, 3.4), dur=1.4, fov=52)
b.snd("stone", "touch+0.1", 0.8)

b = B(4, "square")
b.put(mind=(0, 5, 0)).do("mind", "pose", "control", pose={"rarm.swing": 165, "rarm.raise": -14, "larm.swing": 20}, face="evil", keep=True)
b.fx("eyes", who="mind", color=PINK).fx("marks", who="mind", color=PINK)
b.mob((-13, -11, 13, 1), 44, mood="idle", hide="minds", marks=PINK, marks_show="control", face_to=[0, 40]).mob((-13, -11, 13, 1), 44, mood="cheer", show="minds", marks=PINK, avatars=KIDS, face_to=[0, 40])
b.face(0, "mind", (8, 5.5), (20, 6))
b.cam("minds-0.15", (5, 21, 5, 0, 0, 4.6), (9, 24, 11, 0, -4, 4), dur=2, fov=55)
b.snd("magic_hum", "control", 0.5).snd("boom", "minds", 0.4)

b = B(5, "home")
b.put(ben=(-6, 2, -90)).do("ben", "sleep", 0, on="bed", dur=0.04)
b.fx("marks", who="ben", color=PUR, parts=["arms"], show="until").fx("light", keys=[[0, 0.7], ["ten", 0.7], ["ten+0.3", 0.45]])
b.cam(0, (1, 8, 9, -7, -3, 2.6), (-1, 5, 8, -7.6, -4, 2.6), dur=2.4, fov=50)
b.cam("until", (-4.6, 0, 7.2, -8.4, -5.6, 2.8), (-5.4, -1.4, 6.4, -8.5, -6, 2.8), dur=1.6, fov=48)
b.snd("magic_hum", "until", 0.35)

b = B(6, "home", look={"party": 1})
b.put(ben=(1, -4.4, 0), mother=(5, -5.2, 12), father=(-3, -5.4, -12)).prop("birthday_table", (1, -1.4), name="table")
b.prop("cake_lit", (1, -1.4, 2.7), name="cake", scale=0.42, hide="candles+0.35").prop("cake", (1, -1.4, 2.7), name="cake", scale=0.42, show="candles+0.35")
b.do("ben", "pose", "blow", pose={"torso.pitch": 14, "head.nod": 8}, face="happy").do("ben", "shock", "mark-0.1").do("ben", "face", "burns", face="pain").do("mother", "shock", "burns").do("father", "face", "burns", face="shock")
b.fx("marks", who="ben", color=PINK, show="glowing", strength=9).fx("light", keys=[[0, 0.9], ["lights", 0.9], ["lights+0.1", 0.15], ["lights+0.25", 0.9], ["flicker", 0.1], ["flicker+0.2", 0.7], ["flicker+0.3", 0.12], ["glowing", 0.3]])
b.cam(0, (4, 7.5, 5.8, 1, -3, 4), (2.6, 5.5, 5.2, 1, -3.4, 4), dur=2.4, fov=48)
b.cam("lights", (-3, 7.6, 7, 1, -4, 4.4), (-2, 7, 6.4, 1, -4, 4.4), dur=1.4, fov=55)
b.cam("glowing", (0, 3.4, 5.4, 1, -4.4, 3.8), (0.5, 1.8, 5.0, 1, -4.4, 3.9), dur=2.2, fov=46)
b.snd("whoosh", "candles+0.2", 0.3).snd("flame", "burns", 0.6).snd("ui_glitch", "flicker", 0.3)

b = B(7, "home", part=("some", "party"), look={"party": 1})
b.put(ben=(0, -2, 0), zoe=(4, -3.4, 10)).do("ben", "pose", 0, pose="ta-da", face="joy", keep=True).do("zoe", "hop", 0.2).do("zoe", "face", 0, face="joy")
b.fx("marks", who="ben", color=GOLD).mob((-9, -8, 9, -5), 9, mood="cheer", face_to=[0, 9])
b.d["confetti"] = [dict(at=0, area=[-6, -6, 7, 2], z=10, n=110, dur=2.4)]
b.cam(0, (-3, 8.2, 4, 1.4, -4, 4.6), (2, 8.4, 5, 1.4, -4, 4.6), dur=1.5, fov=56)
b = B(7, "home", part=("other", "door"))
b.put(ben=(3, 2, 0), father=(9.6, 2.4, 70), mother=(8.6, -2, 50)).do("ben", "face", 0, face="teary").do("father", "face", 0, face="terror").do("mother", "face", 0, face="worried").do("father", "pose", "lock", pose="hold_forward")
b.fx("marks", who="ben", color=RED).fx("light", keys=[[0, 0.55]])
b.cam(0, (-3.4, 8.8, 5.6, 6.2, 0.4, 3.8), (-2.2, 8.4, 5.2, 6.4, 0.4, 3.8), dur=1.6, fov=64)
b.snd("door_close", "lock", 0.9)

b = B(8, "square", look={"wide": 1})
b.put(remy=(-13, -6, -60)).do("remy", "look", 0, nod=-14)
b.cam(0, (22, 62, 44, 0, -22, 18), (14, 26, 20, 0, -22, 13), dur=2.2, fov=50)
b.cam("never", (2.4, -1.5, 2.6, 0, -18.8, 3.4), (0.8, -4, 3, 0, -18.8, 3.2), dur=2, fov=54)
b.bolt("forbidden", 45, -230, 240).snd("boom", "never", 0.4)
b.mob((-24, 2, 24, 30), 50, marks="#c084fc", face_to=[0, -22])

b = B(9, "square", part=("it's", "king#1"))
b.put(zoe=(-7, -13, 150), theo=(7, -13, -150)).do("zoe", "look", 0, nod=-10).do("theo", "look", 0, nod=-10)
b.cam(0, (-3, -4, 3.4, 0, -18.8, 3.4), (1.5, -5, 3.0, 0, -18.8, 3.2), dur=2.2, fov=54)
b.cam("under", (3, -8.5, 1.2, 0, -21, 8), (1, -7, 1.0, 0, -21, 13), dur=1.6, fov=62)
b = B(9, "square", part=("nobody", "afraid"))
b.put(theo=(18, 16, 20))
b.cam(0, (15, 6, 9, 0, -22, 13), (-6, 6, 8, 0, -22, 13.4), dur=2.8, fov=55)
b.cam("ever", (-1, -1, 13, 0, -22, 17), (0, -8.5, 16.4, 0, -22, 17.8), dur=2.6, fov=42, roll=[0, -6])
b.bolt("looks", -14, -90, 160).bolt("afraid", 16, -90, 160).snd("riser", "ever", 0.5)

b = B(10, "hall", look={"board": "ranks"})
b.put(principal=(12, -4, 20))
b.mob((-12, -9, 12, -2), 26, marks="#c084fc", face_to=[0, -19])
b.cam(0, (3, 15.5, 5, 0, -18, 12.4), (0, 14, 6.5, 0, -18, 13), dur=1.6, fov=58)
b.snd("boom", 0.05, 0.5)

# =================================================================== 2. THE RANKS
b = B(11, "class", look={"chalk": "E"})
b.put(nora=(0, 4.4, 0), ben=(-8, -4.5, 0), zoe=(-2.7, -4.5, 0), theo=(2.7, -4.5, 0), kai=(8, -4.5, 0))
for k, s in (("ben", 1), ("zoe", 2), ("theo", 3), ("kai", 4)):
    b.do(k, "sit", 0, on="seat%d" % s)
b.do("nora", "face", 0, face="happy").do("nora", "pose", "nora", pose={"rarm.swing": 80, "rarm.raise": -10}, face="happy", keep=True).do("nora", "pose", "that#2", pose="shrug", face="grin", keep=True)
b.fx("marks", who="nora", color="#cbd5e1").fx("candle", pos=[0, 0, 0], path=[[0, -1.7, 6.0, 3.0], ["float", -1.7, 6.2, 3.4], ["float+0.7", -1.2, 6.2, 5.6]], show="nora")
b.rank("E", "HARMLESS", 0, 0.5, "#e2e8f0", z=8.4, hide="nora", emit=2.2)
b.cam(0, (4, 16, 4.6, 0, 0, 5.4), (2, 15, 4.6, 0, 0, 5.4), dur=2, fov=50)
b.cam("nora", (2.4, 12, 5, -0.5, 4.8, 4.4), (1, 11, 5, -0.5, 4.8, 4.6), dur=2, fov=46)
b.cam("that", (-3.6, 13, 4.4, -0.2, 4, 4.6), (-2.6, 11.5, 4.6, -0.2, 4, 4.6), dur=2.0, fov=48)
b.snd("sparkle", "float", 0.35)

b = B(12, "class", look={"chalk": "D"})
b.put(ben=(0, 5, 0)).do("ben", "face", 0, face="dizzy").do("ben", "pose", "one", pose={"torso.pitch": -14, "head.nod": -18}, face="worried").do("ben", "pose", "sneezed", pose={"torso.pitch": 38, "head.nod": 22, "larm.swing": 60, "rarm.swing": 60}, face="pain").do("ben", "shock", "class")
b.fx("marks", who="ben", color=GREEN).fx("ring", t="sneezed+0.1", pos=[0, 6.5, 2], r=14, color=GREEN)
b.mob((0, 0, 1, 1), 1, spots=[[-8, -4.6], [-2.7, -4.6], [2.7, -4.6], [8, -4.6], [-5.4, -8.6], [0, -8.6], [5.4, -8.6]], mood="float", move_at="entire", h=4.6, face_to=[0, 30], marks=GREEN)
b.rank("D", "STRANGE", 0, 0.5, GREEN, z=8.4, hide="boy")
b.cam(0, (-4, 16, 4.6, 0, 0, 5.4), (-2, 15, 4.6, 0, 0, 5.4), dur=2, fov=50)
b.cam("one", (2, 12.4, 2.0, 0, 5, 4), (0.8, 11.2, 1.6, 0, 5, 3.8), dur=1.6, fov=48)
b.cam("entire-0.1", (3, 13.5, 2.0, 0, -4, 7), (-3, 14, 1.8, 0, -4, 8), dur=2.6, fov=64)
b.snd("hit_soft", "sneezed", 0.6).snd("riser", "entire-0.3", 0.5)

b = B(13, "class", look={"chalk": "CONTROL"})
b.put(rosa=(0, 5, 0), teacher=(6.5, 2, 20)).do("rosa", "pose", 0.2, pose="hold_forward", face="worried", keep=True).do("teacher", "pose", "trained", pose="hips", face="neutral")
b.do("rosa", "face", "because", face="angry").do("rosa", "pose", "every", pose="both_arms_up", face="furious", keep=True).do("teacher", "shock", "explodes")
b.fx("marks", who="rosa", color=BLUE).fx("orb", path=[[0, 0, 7.5, 3.3, 0.45], ["because", 0, 7.5, 3.3, 0.6], ["mood", 0, 7.5, 3.0, 1.0]], color=BLUE, r=0.6, hide="every", trail_n=4)
b.fx("eyes", who="rosa", color=BLUE, show="because").fx("light", keys=[[0, 1], ["mood", 1], ["mood+0.1", 1.5], ["mood+0.3", 0.7], ["every", 1.7], ["explodes", 2.2], ["explodes+0.12", 0.12], [60, 0.12]])
b.mob((0, 0, 1, 1), 1, spots=[[-8, -4.6], [-2.7, -4.6], [2.7, -4.6], [8, -4.6]], mood="idle", hide="every", face_to=[0, 30]).mob((0, 0, 1, 1), 1, spots=[[-8, -4.6], [-2.7, -4.6], [2.7, -4.6], [8, -4.6]], mood="scared", show="every", face_to=[0, 30])
for i, (x, y) in enumerate([(-8, -6), (0, -6), (8, -6), (-8, 2), (0, 2), (8, 2)]):
    b.fx("shards", t="explodes%+.2f" % (0.02 + 0.05 * i), pos=[x, y, 8.2], color="#ffe7b0", n=24, seed=i, speed=1.2)
b.rank("C", "DANGEROUS", 0, 0.5, BLUE, z=8.4, hide="because")
b.cam(0, (4, 17, 4.6, 0, 0, 5.4), (2, 15.6, 4.6, 0, 0, 5.4), dur=2, fov=50)
b.cam("control", (-3.5, 13, 4.6, 0, 5.6, 4.2), (-2, 11.6, 4.6, 0, 5.6, 4.2), dur=2, fov=46)
b.face("because", "rosa", (8.5, 5.6), (10, 0), h=5.2, lz=4.5)
b.cam("every", (2, 17, 2.4, 0, 0, 6), (0, 16.4, 2.2, 0, 0, 6), dur=2, fov=62, shake=0.10)
b.snd("magic_hum", "because", 0.5).snd("glass", "explodes", 0.9).snd("boom", "explodes", 0.6).snd("glass", "explodes+0.3", 0.6)

b = B(14, "corridor")
b.put(dex=(-10, -1.4, -90), lily=(2.6, 2, 10)).do("dex", "walk", "walk-0.5", to=[-2.6, -0.8]).do("dex", "turn", "never", yaw=0).do("dex", "face", "never", face="smug").do("lily", "look", "really", turn=40).do("lily", "face", "really", face="worried")
b.fx("marks", who="dex", color=PUR).fx("aura", who="dex", color=PUR, n=14, hide="so").fx("ring", t="walls-0.4", pos=[-6.6, -1.4, 3], r=4)
b.rank("B", "RARE", 0, -9, "#c084fc", z=9.4, hide="so")
b.cam(0, (3.5, 15.4, 4.8, -1.4, -4, 5.4), (2.6, 14.4, 4.8, -2, -3, 5.0), dur=2.6, fov=56)
b.cam("so", (5, 12.6, 4.4, 1, 0, 4.0), (4, 11, 4.4, 1, 0, 4.0), dur=1.8, fov=48)
b.cam("knew", (-2, 13, 6, 0.4, 0, 3.8), (-4.5, 13.5, 8, 0.4, 0, 3.6), dur=1.6, fov=52)
b.snd("whoosh", "walls-0.4", 0.5)

b = B(15, "square")
b.put(jax=(0, -4, 0)).do("jax", "walk", 0, to=[0, 3.5]).do("jax", "wave", "crowds").do("jax", "pose", "names", pose="ta-da", face="smug", keep=True).do("jax", "face", 0, face="grin")
b.fx("marks", who="jax", color=GOLD)
b.mob((-13, -10, -3.6, 9), 30, mood="cheer", yaw=-90, gap=2.5).mob((3.6, -10, 13, 9), 30, mood="cheer", yaw=90, gap=2.5, seed=8)
b.rank("A", "CELEBRITY", 0, -10, GOLD, z=10.4, s=1.2, hide="names").text("JAX", (0, -10, 10.4), 4.2, GOLD, show="names").text("A - RANK", (0, -10, 8.8), 1.3, WHITE, show="names", emit=1.4)
for i in range(9):
    b.fx("orb", path=[[0, (-1) ** i * (4.4 + i % 3), 4 - i, 4.6]], r=0.42, color=WHITE, trail_n=0, show="crowds%+.2f" % (i * 0.17), hide="crowds%+.2f" % (i * 0.17 + 0.09))
b.d["confetti"] = [dict(at=1.4, area=[-8, -8, 8, 8], z=15, n=130, dur=3)]
b.cam(0, (4, 20, 3, 0, -4, 6), (2, 18, 3, 0, -3, 6), dur=2, fov=54)
b.cam("crowds", (-2.6, 11.4, 3.0, 0, 1.5, 4.6), (-1.4, 10.4, 3.4, 0, 2.5, 4.6), dur=1.5, fov=48)
b.cam("names", (1.5, 15, 2.2, 0, -2, 7), (0, 17, 2.2, 0, -2, 7), dur=1.8, fov=56)
for i in range(4):
    b.snd("ui_toggle", "crowds%+.2f" % (i * 0.3), 0.35)

b = B(16, "square")
b.put(theo=(0, -13, 0)).do("theo", "walk", "when", to=[0, 1]).do("theo", "face", 0, face="evil")
b.fx("marks", who="theo", color=RED).fx("eyes", who="theo", color=RED).fx("aura", who="theo", color=RED, n=40, r=2.1)
b.mob((-13, -4, -5, 12), 28, hide="whole", mood="scared", yaw=-140).mob((5, -4, 13, 12), 28, hide="whole", mood="scared", yaw=140, seed=3)
b.mob((-13, -4, -5, 12), 28, show="whole", mood="run", move_at="whole", yaw=8, speed=17).mob((5, -4, 13, 12), 28, show="whole", mood="run", move_at="whole", yaw=-8, speed=17, seed=3)
b.rank("S", "FEARED", 0, -19, ORA, z=11, s=1.3, hide="when")
b.cam(0, (3, 9, 2.6, 0, -13, 6.4), (1.4, 5, 2.6, 0, -13, 6.4), dur=2.4, fov=54)
b.shot("when", "theo", "medium", "ground", 12, follow=True)
b.cam("whole", (3, 25, 2.6, 0, 0, 4.6), (1, 23, 2.4, 0, 0, 4.6), dur=2, fov=58, shake=0.08)
b.bolt("whole", 12, -110, 150).snd("heartbeat", "when", 0.6).snd("heartbeat", "walked", 0.6).snd("boom", 0.05, 0.4)

b = B(17, "square")
b.put(remy=(0, 0, 0), zoe=(-7.5, -5, -35), ben=(7.5, -5, 35)).do("remy", "face", 0, face="terror").do("remy", "look", "disappear", nod=-10).do("remy", "hide", "disappear+0.35").do("zoe", "shock", "disappear+0.4").do("ben", "shock", "before")
b.fx("marks", who="remy", color=RED).fx("aura", who="remy", color=RED, n=34).fx("ring", t="disappear+0.35", pos=[0, 0, 0], r=12, color=RED).fx("shards", t="disappear+0.35", pos=[0, 0, 3], color=RED, n=40)
b.rank("X", "FORBIDDEN", 0, -19, RED, z=11, s=1.3, show="rank")
b.cam(0, (4, 19, 3, 0, -4, 6.6), (2, 16, 3, 0, -4, 6.6), dur=2.0, fov=52)
b.face("they", "remy", (9, 7), (-14, 0), h=5)
b.cam("before", (2, 14, 4, 0, -4, 4.6), (0, 17, 6, 0, -4, 5), dur=2, fov=54)
b.snd("riser", "received", 0.5).snd("boom", "disappear+0.35", 0.8)

b = B(18, "class", look={"chalk": " "})
b.put(kai=(0, 1.5, 0)).prop("school_desk", (0, 3.5), name="desk", hide="tuesday").do("kai", "sit", 0, on="seat7").do("kai", "hide", "tuesday").do("kai", "face", 0, face="happy")
b.text("MONDAY", (0, -12.1, 6.2), 2.2, "#e9e4ff", hide="tuesday").text("TUESDAY", (0, -12.1, 6.2), 2.2, RED, show="tuesday")
b.fx("light", keys=[[0, 1], ["tuesday-0.12", 1], ["tuesday-0.1", 0.05], ["tuesday+0.1", 0.55]]).fx("aura", pos=[0, 2, 0], color=RED, show="tuesday", hide="wasn't", n=20)
b.cam(0, (2.6, 13, 5.4, 0, -1, 4.4), (1.4, 11.8, 5.2, 0, -1, 4.4), dur=2, fov=52)
b.cam("tuesday", (0, 13, 5.2, 0, -1, 4.2), (0, 9.4, 4.4, 0, -1, 4.0), dur=2, fov=52)
b.snd("ui_glitch", "tuesday", 0.5).snd("boom", "tuesday", 0.5)

# =================================================================== 3. KAEL
b = B(19, "yard")
b.put(kael=(0, -7, 0)).do("kael", "walk", 0, to=[0, 1.5]).do("kael", "face", 0, face="sad")
b.mob((-14, -14, -3.6, 8), 34, marks="#c084fc", face_to=[0, 30]).mob((3.6, -14, 14, 8), 34, marks="#c084fc", face_to=[0, 30], seed=6)
b.cam(0, (9, 26, 13, 0, -4, 3), (5, 21, 9, 0, -3, 3.6), dur=2.6, fov=48)
b = B(20, "yard")
b.put(kael=(0, 1.5, 0)).do("kael", "face", 0, face="neutral")
b.mob((-14, -14, -3.6, -2), 20, face_to=[0, 30], marks="#c084fc").mob((3.6, -14, 14, -2), 20, face_to=[0, 30], seed=6, marks="#c084fc")
b.face(0, "kael", (8, 4.6), (10, 0), dur=1.2, ease="out").bolt(0.15, 12, -80, 110).snd("boom", 0, 0.6)
b = B(21, "square")
b.put(kael=(0, 2, 0)).do("kael", "pose", 0, pose={"larm.swing": 75, "rarm.swing": 75, "head.nod": 20}, face="sad", keep=True).do("kael", "look", "discover", nod=10)
b.cam(0, (-6, 14, 9, 0, 0, 4), (-3, 11, 6.5, 0, 1, 3.8), dur=2.0, fov=50)
b.cam("discover", (1.6, 6.8, 6.4, 0, 3, 3.4), (0.8, 6.0, 6.0, 0, 3, 3.5), dur=1.2, fov=50)

b = B(22, "home", part=("on", "mark"), look={"party": 1})
b.put(kael=(1, -4.4, 0), mother=(5.4, -5, 14)).prop("birthday_table", (1, -1.4), name="table").prop("cake_lit", (1, -1.4, 2.7), name="cake", scale=0.42, hide="candles+0.35").prop("cake", (1, -1.4, 2.7), name="cake", scale=0.42, show="candles+0.35")
b.do("kael", "face", 0, face="happy").do("kael", "pose", "blew", pose={"torso.pitch": 14, "head.nod": 8}, face="happy").do("kael", "pose", "happened-0.2", pose={"larm.swing": 80, "head.nod": 16}, face="sad", keep=True).do("mother", "face", 0, face="happy").do("mother", "face", "nothing", face="worried")
b.text("10", (1, -8, 7.4), 2.4, GOLD)
b.cam(0, (4.5, 8, 5.8, 2, -3, 4.8), (3, 6.6, 5.4, 2, -3.2, 4.6), dur=2, fov=52)
b.cam("candles", (-1.4, 5.4, 5.6, 1, -3.6, 4), (-0.8, 4.6, 5.4, 1, -3.6, 4), dur=1.5, fov=48)
b.cam("nothing", (3.6, 3.8, 5.6, 1, -4.4, 4.0), (2.6, 3, 5.2, 1, -4.4, 4.0), dur=2.6, fov=46)
b.snd("whoosh", "candles+0.2", 0.3).snd("sad", "nothing", 0.4)
b = B(22, "home", part=("when", "nothing#2"))
b.put(kael=(1, -4.4, 0), mother=(5.4, -5, 14)).prop("birthday_table", (1, -1.4), name="table").prop("cake", (1, -1.4, 2.7), name="cake", scale=0.42)
b.do("kael", "pose", 0, pose="arms_crossed", face="sad", keep=True).do("mother", "face", 0, face="worried")
b.text("11", (1, -8, 8.2), 2.4, BLUE).cam(0, (3.4, 7.4, 5.4, 2, -3.4, 4.8), (2.6, 6.6, 5.2, 2, -3.4, 4.8), dur=2, fov=52)
b = B(22, "home", part=("twelve", "nothing"))
b.put(kael=(1, -4.4, 0)).prop("birthday_table", (1, -1.4), name="table").prop("cake", (1, -1.4, 2.7), name="cake", scale=0.42).do("kael", "face", 0, face="sob").do("kael", "pose", 0, pose="hands_on_face", face="sob", keep=True)
b.fx("light", keys=[[0, 0.55]]).text("12", (1, -8, 8.2), 2.4, RED).cam(0, (-1.4, 7.4, 5.4, 1, -3.4, 5), (-0.6, 6, 5.2, 1, -3.4, 4.8), dur=2, fov=50)

b = B(23, "yard")
b.put(kael=(0, 3, 0)).do("kael", "pose", 0, pose={"head.nod": 22, "torso.pitch": 6}, face="sad", keep=True)
b.mob((-12, -9, 12, 0), 34, mood="laugh", face_to=[0, 6], marks="#c084fc")
b.cam(0, (2, 14, 4.6, 0, 1, 4.4), (0.6, 11, 4.6, 0, 1.4, 4.4), dur=1.6, fov=50)

b = B(24, "yard")
b.put(jax=(0, 0, 0), zoe=(-6, -4, -20), dex=(6, -4, 20)).do("jax", "pose", 0.1, pose="arms_crossed", face="smug").do("jax", "pose", "throw-0.2", pose="both_arms_up", face="evil", keep=True).do("jax", "pose", "never", pose="point", face="grin").do("zoe", "shock", "fire").do("dex", "face", "fire", face="shock")
b.fx("marks", who="jax", color=GOLD).fx("orb", path=[["throw-0.2", 0, 0.8, 8.0, 0.4], ["purple", 0, 0.8, 8.2, 1.4], ["from", 0, 6, 9, 1.4], ["hands", 0, 14, 11, 1.8]], r=0.8, color=PUR, show="throw-0.2", hide="hands+0.1")
b.fx("orb", path=[[0, -1.9, 1, 4.2, 0.8]], r=0.45, color=PUR, show="never")
b.cam(0, (-4, 13, 3, 0, -1, 5.4), (-2, 12, 3, 0, -1, 5.2), dur=2.6, fov=54)
b.cam("could", (3, 12, 2.4, 0, 0, 6.4), (2, 12.6, 2.4, 0, 0, 6.6), dur=2.0, fov=60)
b.face("never", "jax", (8, 6), (-10, 0))
b.snd("flame", "throw", 0.8).snd("whoosh", "from", 0.6)

b = B(25, "yard")
b.put(jax=(3.2, -1, 25), kael=(-3.4, 3.4, -10)).do("jax", "pose", 0, pose="point", face="grin", keep=True).do("jax", "face", "bore", face="joy").do("kael", "face", 0, face="sad").do("kael", "pose", "bore", pose={"head.nod": 20, "head.turn": 14}, face="sad", keep=True)
b.fx("marks", who="jax", color=GOLD).mob((-10, -13, 12, -5), 26, mood="laugh", face_to=[-2, 8], marks="#c084fc")
b.face(0, "jax", (8.6, 7), (-26, -18)).cam("bore-0.2", (0.4, 17, 4.6, -0.2, 0, 4.2), (-0.6, 15.6, 4.6, -0.4, 1, 4.2), dur=1.8, fov=60)

b = B(26, "class", part=("his", "ordinary"), look={"chalk": "KAEL = ZERO"})
b.put(teacher=(3.4, 4.6, 14), doctor=(-1.6, 3.6, -12)).do("teacher", "pose", 0, pose="arms_crossed", face="neutral", keep=True).do("doctor", "look", "believed", turn=-20).do("doctor", "nod", "ordinary").do("doctor", "face", 0, face="worried")
b.cam(0, (2.2, 17.4, 5, 0.9, 0, 4.9), (1.2, 16.4, 5, 0.9, 0, 4.9), dur=1.6, fov=60)
b = B(26, "home", part=("and", "hope"))
b.put(mother=(-1.4, 0, -12), father=(3, -1, 14)).do("mother", "pose", "family", pose="hands_on_face", face="sob", keep=True).do("father", "pose", "own", pose={"head.nod": 16}, face="sad", keep=True)
b.fx("light", keys=[[0, 0.65]]).cam(0, (2.4, 11.4, 5.4, 0.8, -1, 4.4), (1.4, 10.6, 5.2, 0.8, -1, 4.4), dur=2, fov=58)

b = B(27, "corridor", part=("so", "down"))
b.put(kael=(0, -10, 0), zoe=(-4.6, -5, -40), ben=(4.6, -7, 40), kai=(4.7, -2, 50)).do("kael", "walk", 0, to=[0, 1]).do("kael", "face", 0, face="sad").do("kael", "pose", 0.1, pose={"head.nod": 20}, keep=True).do("zoe", "face", 0, face="joy").do("ben", "face", 0, face="grin").do("kai", "face", 0, face="joy")
b.shot(0, "kael", "medium", "chest", 8, follow=True)
b = B(27, "class", part=("he", "alone"), look={"chalk": "LUNCH"})
b.d["text"] = "He ate lunch alone."
b.ws = b.d["text"].split()
used[-1] = (27, b.d["text"])
b.put(kael=(8, -4.5, 0)).do("kael", "sit", 0, on="seat4").do("kael", "hold", 0.05, item="lunch").do("kael", "face", 0, face="sad")
b.cam(0, (2, 9.4, 7, 6, -4, 3.4), (3, 7.4, 6, 7, -4, 3.4), dur=1.6, fov=52)
b = B(27, "square", part=(12, "different"))
b.put(kael=(0, -12, 0)).do("kael", "walk", 0, to=[0, 4]).do("kael", "face", 0, face="sad")
b.cam(0, (-7, 13, 12, 0, -8, 3), (-3, 12, 7, 0, -4, 3.6), dur=1.8, fov=48)
b.shot("he#2", "kael", "close", "chest", -10, follow=True)

b = B(28, "home", part=("but", "listened"))
b.put(kael=(-6, 2, -90), mother=(-2.0, 1.4, 40)).do("kael", "sleep", 0, on="bed", dur=0.04).do("mother", "face", 0, face="worried").do("mother", "look", "listened-0.2", nod=16)
b.fx("light", keys=[[0, 0.55]])
b.face(0, "mother", (8, 6), (-12, -30), h=5.2)
b.cam("every", (-5, 13.4, 8.6, -4.6, -0.6, 3.2), (-4.8, 12.6, 7.8, -4.6, -0.6, 3.3), dur=2.4, fov=58)
b.cam("stood", (-7.4, 7.8, 5.6, -2.4, 0, 4.0), (-6.8, 7, 5.4, -2.2, 0, 4.1), dur=2, fov=50)
b.snd("heartbeat", "listened", 0.5)
b = B(28, "home", part=("because", "saying"))
b.put(kael=(-6, 2, -90), mother=(-1.8, -1.6, 60)).do("kael", "sleep", 0, on="bed", dur=0.04).do("mother", "face", 0, face="terror")
b.fx("light", keys=[[0, 0.4]]).fx("aura", pos=[-8.6, -6.6, 2.8], color=PUR, n=26, r=1.2, h=5, show=0.0)
b.cam(0, (-3.8, -0.6, 7.6, -8.5, -6, 3), (-5, -2, 6.6, -8.6, -6.4, 3), dur=1.8, fov=50)
b.cam("and", (-7, 4, 6.4, -3, -1.6, 4.2), (-6, 3.4, 5.6, -2.4, -1.6, 4.4), dur=1.6, fov=46)
b.snd("magic_hum", 0, 0.6)
b = B(28, "past", part=("hadn't", "years"))
b.put(original=(0, -8, 0)).do("original", "face", 0, face="neutral")
b.fx("chains", pos=[0, -8, 0], r=15, n=11, h=9).fx("eyes", who="original", color=PUR).fx("aura", who="original", color=PUR, n=34, r=2.4)
b.cam(0, (3, 14, 2, 0, -8, 5), (0.6, 5, 3, 0, -8, 4.6), dur=2.4, fov=48).snd("boom", 0, 0.7).snd("chain", 0.3, 0.4)

b = B(29, "corridor", look={"marks_on": 1})
b.put(nora=(-3.0, 4, -20), kael=(1.6, -16, 0)).do("kael", "walk", "every", to=[1.6, -1]).do("kael", "face", 0, face="sad").do("nora", "face", 0, face="worried").do("nora", "shock", "marks").do("nora", "look", "every", turn=60)
b.fx("marks", who="nora", color="#cbd5e1", hide="dark")
for i, (y, w_) in enumerate(((-10, "past"), (-5, "everybody"), (-0.5, "marks"))):
    b.mob((0, 0, 1, 1), 1, spots=[[-5.0, y], [5.2, y - 1.5], [5.3, y + 1.4]], marks="#c084fc", marks_hide=w_, face_to=[0, 20], seed=30 + i)
b.fx("light", keys=[[0, 1], ["past", 1], ["dark", 0.5]])
b.face(0, "nora", (8, 6.4), (14, 24))
b.cam("every", (2.8, 12.5, 5, 0.4, -6, 4), (2.2, 12, 5, 0.6, -4, 4), dur=2.4, fov=54)
b.cam("marks", (-1, 14.4, 6.4, 0, -4, 4.2), (0, 15, 7, 0, -4, 4.2), dur=1.8, fov=56)
b.snd("ui_glitch", "went", 0.5).snd("heartbeat", "past", 0.5)

b = B(30, "yard")
b.put(principal=(0, -20, 0), kael=(0, 4, 0)).do("principal", "pose", "called", pose={"rarm.swing": 100, "rarm.raise": -8}, face="angry", keep=True).do("kael", "shock", "kael").do("kael", "face", "curse", face="worried")
b.mob((-15, -14, -3, 1), 40, face_to=[0, -20], hide="kael").mob((3, -14, 15, 1), 40, face_to=[0, -20], seed=6, hide="kael")
b.mob((-15, -14, -3, 1), 40, face_to=[0, 5], show="kael").mob((3, -14, 15, 1), 40, face_to=[0, 5], seed=6, show="kael")
b.cam(0, (22, 34, 20, 0, -16, 12), (8, 22, 11, 0, -20, 9), dur=2.4, fov=54)
b.cam("headmaster", (2.4, -10, 4, 0, -20, 4.6), (1, -12, 4.2, 0, -20, 4.6), dur=2, fov=48)
b.cam("kael", (2, 15, 4.2, 0, 1, 4.6), (0.6, 11.5, 4.6, 0, 2, 4.5), dur=2, fov=48)
b.bolt(0.25, 14, -100, 150).snd("boom", "kael", 0.5)

b = B(31, "yard")
b.put(mother=(0, -14, 0)).do("mother", "run", 0, to=[0, 3.4], stop=True).do("mother", "pose", "begging", pose="hold_forward", face="cry", keep=True).do("mother", "face", 0, face="terror").do("mother", "face", "locked", face="sob")
b.prop("iron_gate", (0, 6.4), name="gates")
b.cam(0, (2.6, 13.5, 4.6, 0, -13, 4), (2.6, 14.2, 4.6, 0, -4, 4), (2.4, 15.5, 4.6, 0.2, 3, 4.2), dur=1.25, fov=58)
b.cam("begging-0.2", (3, 17, 5, 0, 4, 4.6), (1.4, 14.6, 4.8, 0, 4, 4.4), dur=2, fov=50)
b.cam("but", (-1.0, 11.6, 5, 0, 4, 4.2), (-0.5, 10.4, 4.8, 0, 4, 4.2), dur=1.8, fov=44)
b.bolt("but", -14, -90, 130).snd("metal_heavy", "locked", 0.8)
b = B(32, "yard")
b.put(mother=(0, 3.4, 0)).do("mother", "pose", 0, pose={"larm.swing": 95, "rarm.swing": 95, "head.nod": 6}, face="sob", keep=True).do("mother", "look", "discover", nod=-16)
b.prop("iron_gate", (0, 6.4), name="gates")
b.cam(0, (0.5, 9.6, 4.8, 0, 3.4, 4.4), (0.2, 8.6, 4.8, 0, 3.4, 4.5), dur=1.4, fov=46)
b.cam("they", (-10, 24, 16, 0, -10, 6), (-7, 27, 20, 0, -14, 9), dur=2.4, fov=52)
b.bolt("terrifying", 12, -80, 130).snd("riser", "about", 0.4)

b = B(33, "corridor")
b.put(kael=(0, -30, 0)).do("kael", "walk", 0, to=[0, -8]).do("kael", "face", 0, face="worried").do("kael", "look", "counted", turn=30)
b.do("kael", "shock", "never")
b.cam(0, (0, 6, 9, 0, -30, 4), (0, -4, 6, 0, -26, 4), dur=2.2, fov=52)
b.shot("counted", "kael", "medium", "chest", -14, follow=True)
b.shot("and", "kael", "close", "chest", 8, follow=True, move="push", amount=0.5)
for w_ in ("walking", "corridor", "doors", "already", "were"):
    b.snd("heartbeat", w_, 0.4)
b.snd("magic_hum", "never", 0.4)

b = B(34, "hall")
b.put(principal=(7, -5, 20)).prop("crystal_clear", (0, -7), name="crystal")
b.mob((-20, -16, -7.6, 7), 60, face_to=[0, -7], marks="#c084fc").mob((9.4, -16, 21, 7), 50, face_to=[0, -7], marks="#c084fc", seed=5)
b.cam(0, (0, 17, 20, 0, -12, 11), (0, 16, 8, 0, -10, 9), dur=2.4, fov=62)
b.cam("middle", (5, 6, 2, 0, -7, 5), (-3, 6, 2.4, 0, -7, 5), dur=2.4, fov=54)
b.snd("magic_hum", "crystal", 0.5)

b = B(35, "hall")
b.put(lily=(-4.4, -3.4, -50), dex=(4.4, -3.4, 50), principal=(10, -5, 30))
b.prop("crystal_clear", (0, -7), name="crystal", hide="blue").prop("crystal_blue", (0, -7), name="crystal", show="blue", hide="red").prop("crystal_red", (0, -7), name="crystal", show="red", hide="and#2").prop("crystal_clear", (0, -7), name="crystal", show="and#2")
b.do("lily", "pose", 0.3, pose={"rarm.swing": 92, "rarm.twist": -50}, face="happy", keep=True).do("lily", "face", "harmless", face="joy").do("dex", "pose", "red-0.3", pose={"larm.swing": 92, "larm.twist": -50}, face="worried", keep=True).do("dex", "shock", "dangerous")
b.mob((-22, -14, -10, 10), 44, face_to=[0, -7]).mob((13, -14, 22, 10), 36, face_to=[0, -7], seed=5)
b.fx("ring", t="blue", pos=[0, -7, 1], r=12, color=BLUE).fx("ring", t="red", pos=[0, -7, 1], r=12, color=RED)
b.cam(0, (-6, 9.6, 5, -2, -5.6, 4.4), (-3.6, 9, 5, -2, -5.6, 4.4), dur=2.6, fov=54)
b.cam("blue", (-2, 9.6, 3, -1.9, -6, 4.8), (-3, 8.8, 3, -1.9, -6, 4.8), dur=1.6, fov=56)
b.cam("red", (2, 9.6, 3, 1.9, -6, 4.8), (3, 8.8, 3, 1.9, -6, 4.8), dur=1.6, fov=56)
b.cam("and#2", (0, 14, 7, 0, -8, 6), (0, 4, 5, 0, -7, 5), dur=2.8, fov=50)
b.snd("sparkle", "blue", 0.4).snd("boom", "red", 0.5)

b = B(36, "hall")
b.put(kael=(0, 14, 180), nora=(4.0, -1.5, 25), principal=(9, -6, 20)).prop("crystal_clear", (0, -7), name="crystal")
b.d["place"]["kael"] = [-4, 12, 160]
b.do("kael", "walk", 0, to=[-3.9, -3.2]).do("kael", "turn", "his", yaw=-40).do("kael", "face", 0, face="worried").do("kael", "pose", "hands", pose={"larm.swing": 60, "rarm.swing": 60, "head.nod": 16}, face="terror").do("nora", "pose", "nora", pose={"rarm.swing": 20}, face="happy").do("nora", "nod", "got").do("kael", "pose", "reached-0.1", pose={"rarm.swing": 92, "rarm.twist": -40}, face="worried", keep=True)
b.fx("marks", who="nora", color="#cbd5e1")
b.mob((-22, -14, -9, 14), 60, face_to=[-3, 0]).mob((11, -14, 22, 14), 44, face_to=[-3, 0], seed=5)
b.cam(0, (-3, -14.6, 9.6, -7, 6, 4), (-4.6, -14, 7, -6, 2, 4), dur=2.2, fov=64)
b.cam("his", (0.4, 4, 5.4, -3.9, -3.2, 3.8), (-0.4, 3, 5.2, -3.9, -3.2, 3.8), dur=1.6, fov=46)
b.face("nora", "nora", (7.6, 6), (8, 0))
b.cam("and", (-1, 8.6, 4.6, -2.5, -5, 4.6), (-1.4, 7.2, 4.4, -2.5, -5, 4.4), dur=1.5, fov=54)
b.snd("heartbeat", "his", 0.6).snd("heartbeat", "were", 0.6).snd("heartbeat", "and", 0.7)

b = B(37, "hall")
b.put(kael=(-3.7, -3.6, -40), zoe=(8, 3, 15), ben=(11.6, 2, 20)).prop("crystal_clear", (0, -7), name="crystal")
b.do("zoe", "pose", 0, pose="arms_crossed", face="sus", keep=True).do("ben", "face", 0, face="sleep").do("kael", "pose", "moment", pose={"rarm.swing": 92, "rarm.twist": -40}, face="worried", keep=True).do("kael", "shock", "changed-0.05")
b.mob((-22, -14, -9, 14), 60, face_to=[0, -7]).mob((13, -14, 22, 0), 24, face_to=[0, -7], seed=5)
b.fx("ring", t="touched", pos=[-1.5, -6, 0.2], r=16, color="#e9d5ff").fx("orb", path=[["touched", -2.2, -4.8, 4.2, 0.3], ["everything", -2.2, -4.8, 4.2, 1.4]], r=0.7, color="#e9d5ff", show="touched", hide="changed", trail_n=0)
b.fx("light", keys=[[0, 1], ["touched", 1], ["touched+0.1", 1.8], ["touched+0.6", 0.7], ["changed", 0.35]])
b.cam(0, (11, 13.6, 4.6, 9.8, 1, 4.6), (10.4, 12.6, 4.6, 9.8, 1, 4.6), dur=1.4, fov=56)
b.cam("but", (-5, 4.6, 4.4, -2.4, -5, 4.2), (-3.4, 2.6, 4.4, -2.4, -5, 4.2), dur=1.8, fov=44)
b.cam("everything", (2, 13, 3, 0, -7, 6), (0, 15, 3, 0, -7, 6), dur=1.8, fov=60, shake=0.05)
b.snd("ding", "touched", 0.4).snd("boom", "everything", 0.7).snd("riser", "but", 0.4)

b = B(38, "hall")
b.put(kael=(-3.7, -3.6, -30), jax=(9, 4, 20), zoe=(14.4, 3, 25)).prop("crystal_clear", (0, -7), name="crystal")
b.do("kael", "pose", 0, pose={"rarm.swing": 92, "rarm.twist": -40}, face="worried", keep=True).do("kael", "face", "laughing", face="teary").do("jax", "face", 0, face="neutral").do("jax", "pose", "giggled", pose="hands_on_face", face="grin").do("jax", "pose", "entire", pose="point", face="joy", keep=True).do("zoe", "face", "giggled", face="grin").do("zoe", "hop", "entire")
b.mob((-22, -14, -9, 12), 56, face_to=[-3, -3], hide="entire").mob((-22, -14, -9, 12), 56, face_to=[-3, 2], show="entire", mood="laugh").mob((13, -14, 22, -1), 24, face_to=[-3, -3], seed=5)
b.cam(0, (0, 16, 14, -2, -6, 5), (0, 15, 12, -2, -6, 5), dur=2, fov=56)
b.face("two", "kael", (8, 6), (-8, 0))
b.cam("somebody", (11.8, 15.4, 4.4, 11.6, 3, 4.6), (11.7, 14, 4.4, 11.6, 3, 4.6), dur=1.4, fov=58)
b.cam("entire", (4, 11, 3.6, -9, -3, 4.6), (5, 10, 5, -8, -3, 4.6), dur=2.2, fov=58)
for w_ in ("one", "two", "three"):
    b.snd("ui_toggle", w_, 0.5)

b = B(39, "hall")
b.put(kael=(-3.7, -3.6, -30)).prop("crystal_clear", (0, -7), name="crystal").do("kael", "pose", 0, pose={"rarm.swing": 92, "rarm.twist": -40, "head.nod": 14}, face="pain", keep=True).do("kael", "pose", "pull", pose={"rarm.swing": 98, "rarm.twist": -40, "torso.pitch": -16, "larm.swing": -30}, face="pain", keep=True).do("kael", "face", "wouldn't", face="terror")
b.mob((-22, -14, -9, 12), 50, face_to=[-3, 2], mood="laugh").mob((9, -14, 22, 8), 40, face_to=[-3, 2], mood="laugh", seed=5)
b.fx("stream", a=[-1.4, -5.6, 4.4], b=[-3.4, -3.4, 4.0], color=PUR, show="wouldn't").fx("aura", pos=[-1.8, -5.0, 2.6], color=PUR, n=18, h=3.4, r=1.0, show="crystal")
b.face(0, "kael", (7, 5.4), (6, 0)).cam("but", (3, 8.4, 5, -1, -6, 4.3), (2, 6.4, 4.8, -1, -6, 4.3), dur=1.8, fov=46, shake=0.03)
b.snd("magic_hum", "but", 0.7).snd("riser", "crystal", 0.6)
b = B(40, "hall")
b.put(kael=(-3.7, -3.6, -30)).prop("crystal_clear", (0, -7), name="crystal").do("kael", "pose", 0, pose={"rarm.swing": 92, "rarm.twist": -40}, face="terror", keep=True)
b.mob((-22, -14, -9, 12), 50, face_to=[-3, 2], mood="scared").mob((9, -14, 22, 8), 40, face_to=[-3, 2], mood="scared", seed=5)
b.fx("light", keys=[[0, 1], ["out", 1], ["out+0.08", 0.1]]).cam(0, (3, 16, 5, 0, -8, 7), (2, 15.6, 5, 0, -8, 7), dur=2, fov=60, shake=0.22)
b.fx("shards", t=1.0, pos=[4, 0, 18], n=26, color="#6d6488", strength=0.6, size=2).snd("boom", "out", 0.9).snd("stone", 0.9, 0.7).snd("glass", 0.1, 0.4)

b = B(41, "hall")
b.put(kael=(-3.7, -3.6, -30), principal=(4.8, -2, 20), teacher=(9, -1, 25), doctor=(13, -2, 30))
b.prop("crystal_clear", (0, -7), name="crystal", hide="black-0.1").prop("crystal_black", (0, -7), name="crystal", show="black-0.1")
b.do("kael", "pose", 0, pose={"rarm.swing": 92, "rarm.twist": -40}, face="terror", keep=True)
for k in ("principal", "teacher", "doctor"):
    b.do(k, "face", 0, face="terror").do(k, "backwards", "big", dist=3.2, dur=0.6)
b.fx("aura", pos=[0, -7, 0.6], color=PUR, n=44, r=3.0, h=9, show="black").fx("cracks", c=[0, -7, 23.4], plane="z", r=30, n=10, t0="purple", dur=1.3, w=0.3).fx("light", keys=[[0, 0.45]])
b.mob((-22, -14, -9, 12), 50, face_to=[-3, 2], mood="scared")
b.cam(0, (1.4, 9, 3, -0.6, -7, 5), (0.8, 5.6, 3.4, -0.6, -7, 5), dur=2.4, fov=54, shake=0.04)
b.cam("purple", (2, 12, 2, 0, -4, 17), (-2, 10, 2, 0, -8, 21), dur=2, fov=72, roll=[0, 8])
b.cam("teacher", (8, 14, 4.4, 8.9, -2, 4.6), (8.4, 13, 4.4, 8.9, -2, 4.6), dur=1.8, fov=62)
b.snd("stone", "cracks", 0.8).snd("stone", "raced", 0.6).snd("glass", "purple", 0.4).snd("step_tile", "big", 0.9)

b = B(42, "hall")
b.put(kael=(-3.7, -3.6, 140), principal=(9, 0, 160)).prop("crystal_black", (0, -7), name="crystal")
b.fx("light", keys=[[0, 0.5]]).fx("aura", pos=[0, -7, 0.6], color=PUR, n=30, r=3, h=9)
for (L, c), a, z in zip((("E", "#e2e8f0"), ("C", BLUE), ("A", GOLD), ("S", ORA)), ("e", "c", "a", "s"), ("c", "a", "s", "climbing")):
    b.text(L, (0, -18.7, 11.4), 7.4, c, show=a, hide=z).snd("ui_glitch", a, 0.6)
b.text("# ? ! 7", (0, -18.7, 12), 4.6, GREEN, hide="e").text("? ? ?", (0, -18.7, 12), 5, RED, show="climbing")
b.cam(0, (3, 14, 6, 0, -18, 13), (1.6, 12.6, 6, 0, -18, 13), dur=1.4, fov=58, shake=0.06)
b.cam("e", (0, 9, 9, 0, -19, 13.4), (0, -1, 11, 0, -19, 13.6), dur=2.2, fov=52, shake=0.05)
b.snd("riser", "e", 0.7)

b = B(43, "hall")
b.put(principal=(5, 2, 10), teacher=(9, 1, 20), nora=(-6, 3, -14)).prop("crystal_black", (0, -7), name="crystal")
b.do("principal", "face", 0, face="terror").do("teacher", "face", 0, face="terror").do("nora", "pose", 0.2, pose="hands_on_head", face="shock", keep=True)
b.fx("light", keys=[[0, 0.45], ["forbidden", 0.45], ["appeared", 0.2]]).fx("aura", pos=[0, -7, 0.6], color=PUR, n=30, r=3, h=9)
b.mob((-22, -14, -10, 0), 40, face_to=[0, 20], mood="scared").mob((13, -14, 22, 0), 34, face_to=[0, 20], mood="scared", seed=5)
b.cam(0, (-5, 13, 4.6, -5, 2, 4.8), (-5.4, 11, 4.6, -5.8, 2, 4.8), dur=1.6, fov=48).cam("hundred", (6, 14, 4.4, 7, 1, 4.8), (6.4, 12, 4.4, 7, 1, 4.8), dur=1.8, fov=58)
b.snd("heartbeat", "five", 0.7).snd("heartbeat", "years", 0.7).snd("riser", "forbidden", 0.8)

b = B(44, "hall", lead=0.5)
b.put(kael=(-3.7, -3.6, -20)).prop("crystal_black", (0, -7), name="crystal").do("kael", "face", 0, face="terror")
b.text("RANK X", (0, -18.7, 13.8), 4.6, RED, show="rank").text("THE ORIGINAL CURSE", (0, -18.7, 11), 1.45, "#ff6b86", show="the")
b.fx("light", keys=[[0, 0.12], ["rank", 0.12], ["rank+0.1", 1.0], ["x", 0.4]]).fx("aura", pos=[0, -7, 0.6], color=RED, n=40, r=3, h=9)
b.fx("ring", t="rank", pos=[0, -7, 1], r=26, color=RED)
b.cam(0, (0, 15, 5, 0, -18, 12), (0, 13.6, 5, 0, -18, 12.4), dur=1.6, fov=60, shake=0.06)
b.cam("the", (0, 7, 10, 0, -19, 12.8), (0, 5, 10.6, 0, -19, 12.8), dur=1.8, fov=64, shake=0.04)
b.snd("boom", "rank", 1.0).snd("thunder", "rank+0.1", 0.6).snd("boom", "the", 0.6)

b = B(45, "hall")
b.put(principal=(3, 4, 8), kael=(-4.4, -3, -20)).prop("crystal_black", (0, -7), name="crystal").do("principal", "shock", 0.1).do("principal", "pose", "because", pose={"head.nod": -8, "larm.swing": 30, "rarm.swing": 30}, face="terror", keep=True).do("kael", "face", 0, face="terror")
b.fx("light", keys=[[0, 0.55]]).fx("aura", pos=[0, -7, 0.6], color=PUR, n=30, r=3, h=9)
b.text("RANK X", (0, -18.7, 13.8), 4.6, RED)
b.face(0, "principal", (8, 5.8), (-10, -2)).cam("because", (4, 16, 4, 0, -4, 6.4), (2.6, 14, 4.2, 0, -4, 6.4), dur=2.2, fov=56)
b.snd("heartbeat", 0.3, 0.6).snd("boom", "returned", 0.6)

b = B(46, "corridor")
b.put(teacher=(-1.2, -14, 0), doctor=(2.4, -16.5, 0), principal=(0.6, -21, 0))
b.do("teacher", "run", 0, to=[-2.2, 2.4], stop=True).do("doctor", "run", 0, to=[2.6, 0.6], stop=True).do("principal", "run", 0, to=[0.4, -5], stop=True)
for k in ("teacher", "doctor", "principal"):
    b.do(k, "face", 0, face="terror")
b.do("teacher", "pose", "locked", pose="both_arms_up", face="terror", keep=True).do("doctor", "shock", "nobody")
b.fx("light", keys=[[0, 0.5]]).cam(0, (1, 14.5, 3, 0, -8, 4), (0, 14, 3.4, 0, -4, 4), dur=2, fov=56, shake=0.05)
b.cam("the#2", (2.4, 14, 4.6, 0, 1, 4.6), (1.4, 13, 4.6, 0, 1, 4.6), dur=1.7, fov=62)
b.cam("and", (-3, 14.6, 5.4, 0.1, 0, 4.6), (-1.6, 13, 5, 0.1, 0.6, 4.6), dur=1.8, fov=60)
b.snd("wood_knock", "locked", 0.8).snd("metal_heavy", "locked", 0.5)

# =================================================================== 4. THE ORIGINAL CURSE
b = B(47, "study", part=("behind", "see"))
b.put(principal=(7.2, -3, 30)).do("principal", "pose", "pulled", pose={"larm.swing": 120, "larm.raise": 20, "rarm.swing": 30}, face="worried").do("principal", "face", 0, face="worried")
b.prop("dust_sheet", (0, -10.0, 1.7), name="cover", path=[[0, 0, -10.0, 0, 1.7], ["cover-0.15", 0, -10.0, 0, 1.7], ["cover+0.55", -1.5, -9.4, 0, -12.5]])
b.cam(0, (5, 9.4, 5, 4, -6, 5), (3.6, 8.4, 5, 3.4, -6, 5.2), dur=2, fov=56)
b.cam("pulled-0.2", (-3, 9.2, 4, 1, -9, 7), (-1.6, 8.6, 4, 0.6, -10, 7.4), dur=2.2, fov=60)
b.cam("student", (0, 8, 6, 0, -10.6, 7.4), (0, 4.4, 6.6, 0, -10.6, 7.6), dur=2, fov=58)
b.snd("cloth", "cover", 0.9).snd("whoosh", "cover", 0.5).snd("boom", "cover+0.4", 0.6)
b = B(47, "study", part=("a#3", "chains"))
b.put(principal=(8.4, -4, 40)).do("principal", "face", 0, face="terror")
b.cam(0, (2.6, 1, 4, 0, -10.6, 7), (0.8, -1.4, 6.4, 0, -10.6, 8.6), dur=1.5, fov=58)
b.cam("wrapped", (0, 0.6, 9, 0, -10.6, 9.4), (0, -5.4, 9.9, 0, -10.6, 10.0), dur=2, fov=44)
b.snd("chain", "wrapped", 0.7).snd("heartbeat", 0.1, 0.6)

b = B(48, "past")
b.put(original=(0, -6, 0)).do("original", "walk", 0, to=[0, 0]).do("original", "face", 0, face="neutral")
b.fx("eyes", who="original", color=PUR).fx("aura", who="original", color=PUR, n=40, r=2.2)
b.mob((-13, -16, -5, -4), 14, face_to=[0, -2], mood="scared").mob((5, -16, 13, -4), 14, face_to=[0, -2], mood="scared", seed=9)
b.cam(0, (18, 26, 14, 0, -10, 8), (9, 19, 7, 0, -6, 6), dur=2.2, fov=54)
b.shot("receive", "original", "medium", "ground", -12, follow=True)
b.snd("boom", 0, 0.6).snd("magic_hum", "ability", 0.5)

b = B(49, "past")
b.put(original=(0, 0, 0), skye=(-7, -2.5, -70), rosa=(7, -2.5, 70), kai=(0, -10, 0))
b.do("original", "pose", "absorb", pose="both_arms_up", face="neutral", keep=True)
for k in ("skye", "rosa", "kai"):
    b.do(k, "pose", "absorb", pose={"larm.swing": 60, "rarm.swing": 60, "head.nod": -14}, face="pain", keep=True)
b.fx("eyes", who="original", color=PUR).fx("aura", who="original", color=PUR, n=30, r=2.0)
for k, c in (("skye", BLUE), ("rosa", RED), ("kai", GREEN)):
    b.fx("marks", who=k, color=c, hide="combine").fx("stream", a=k, b="original", color=c, show="absorb", hide="and")
b.fx("orb", path=[["combine", -5, 0.5, 9, 0.8], ["create", 0, 0.5, 9.4, 1.0]], color=BLUE, r=0.8, show="combine", hide="create").fx("orb", path=[["combine", 5, 0.5, 9, 0.8], ["create", 0, 0.5, 9.4, 1.0]], color=RED, r=0.8, show="combine", hide="create")
b.fx("orb", path=[["create", 0, 0.5, 9.4, 1.0], ["before", 0, 0.5, 9.6, 2.6]], color=PINK, r=0.9, show="create").fx("ring", t="create", pos=[0, 0, 1], r=18, color=PINK)
b.cam(0, (3, 16, 4, 0, -2, 4.4), (1, 14.6, 4, 0, -2, 4.4), dur=2.4, fov=58)
b.cam("combine", (-5, 12, 2, 0, 0, 7), (0, 13, 2, 0, 0, 7.4), dur=2.0, fov=62)
b.cam("had", (2, 9, 2.4, 0, 0, 6.6), (0.6, 8, 2.4, 0, 0, 6.8), dur=1.8, fov=60)
b.snd("magic_hum", "absorb", 0.7).snd("whoosh", "combine", 0.6).snd("boom", "create", 0.7)

b = B(50, "past", part=("shadow", "walked"))
b.put(king1=(0, -16, 0), king2=(-8, -20, 0), king3=(8, -20, 0))
for k, y in (("king1", 1), ("king2", -5), ("king3", -5)):
    x = b.d["place"][k][0]
    b.do(k, "walk", "statues", to=[x * 0.7, y], stop=False).fx("eyes", who=k, color=PUR, show="statues-0.1")
b.fx("orb", path=[[0, -4, -8, 6, 1], ["and", 0, -12, 6, 1.2]], color=PUR, r=0.9, hide="and").fx("orb", path=[[0, 4, -8, 6, 1], ["and", 0, -12, 6, 1.2]], color="#cbd5e1", r=0.9, hide="and").fx("ring", t="and", pos=[0, -14, 1], r=16)
b.cam(0, (0, 10, 4, 0, -14, 5), (0, 8, 4, 0, -14, 5), dur=1.6, fov=54)
b.cam("statues", (5, 13, 1.6, 0, -6, 4.6), (2, 12.4, 1.6, 0, -4, 4.6), dur=2, fov=58, shake=0.06)
b.snd("stone", "statues", 0.8).snd("stone", "walked", 0.8).snd("boom", "walked", 0.5)
b = B(50, "past", part=("fire", "burned"))
b.put(original=(0, -4, 0)).do("original", "pose", 0.1, pose="both_arms_up", face="neutral", keep=True).fx("eyes", who="original", color=PUR).fx("aura", who="original", color=ORA, n=34, r=2.4)
for i in range(9):
    x = (-1) ** i * (6 + 5 * i)
    b.fx("orb", path=[["whole%+.2f" % (0.12 * i - 0.5), x + 14, -40 - 6 * i, 70, 2], ["whole%+.2f" % (0.12 * i + 0.5), x, -40 - 6 * i, 0, 3]], color=ORA, r=1.6, show="whole%+.2f" % (0.12 * i - 0.5), hide="whole%+.2f" % (0.12 * i + 0.5))
b.cam(0, (3, 9, 1.4, 0, -6, 6.6), (2, 7.6, 1.4, 0, -6, 7), dur=1.4, fov=58).cam("whole-0.2", (0, 20, 3, 0, -30, 15), (0, 18, 3, 0, -30, 18), dur=1.9, fov=66, shake=0.14)
b.bolt("thunder", -10, -60, 90).bolt("sky", 16, -70, 100).snd("flame", 0, 0.8).snd("boom", "burned", 0.8)

b = B(51, "past")
b.put(original=(0, -8, 0)).do("original", "face", 0, face="neutral").fx("eyes", who="original", color=PUR).fx("aura", who="original", color=PUR, n=44, r=2.6)
b.mob((-24, 3, 24, 13), 90, face_to=[0, -8], marks=GOLD, gap=2.4).mob((-24, -20, -8, -4), 40, face_to=[0, -8], marks=GOLD, seed=2).mob((8, -20, 24, -4), 40, face_to=[0, -8], marks=GOLD, seed=3)
b.cam(0, (0, 1, 2.6, 0, -8, 5), (0, -0.6, 2.8, 0, -8, 5), dur=1.6, fov=52).cam("entire", (0, 17, 12, 0, -8, 4), (12, 32, 24, 0, -8, 3), dur=2.4, fov=58)
b.snd("boom", "entire", 0.6)

b = B(52, "past", part=("it", "promise"))
b.put(original=(0, -8, 0)).do("original", "pose", "thousand#2", pose={"larm.raise": 70, "rarm.raise": 70, "head.nod": 14}, face="pain", keep=True).do("original", "pose", "smiled-0.1", pose={"larm.raise": 70, "rarm.raise": 70, "head.nod": -4}, face="evil", keep=True)
b.fx("eyes", who="original", color=PUR).fx("chains", pos=[0, -8, 0], r=16, n=20, h=10, back_only=True, t0="chains-0.3", dur=1.3)
b.mob((-24, -20, -9, 2), 60, face_to=[0, -8], marks=GOLD, seed=2).mob((9, -20, 24, 2), 60, face_to=[0, -8], marks=GOLD, seed=3)
b.cam(0, (14, 20, 14, 0, -8, 3), (8, 16, 9, 0, -8, 4), dur=2.0, fov=54).cam("chains", (-5, 6, 2, 0, -8, 5), (-2, 4, 2.4, 0, -8, 5), dur=1.6, fov=56, shake=0.06)
b.face("he", "original", (7, 4.8), (10, 0), h=4.8, lz=4.4)
b.snd("chain", "chains", 1.0).snd("chain", "chains+0.4", 0.9).snd("chain", "last", 0.9).snd("metal_heavy", "closed", 0.8)
b = B(52, "past", part=("i'll", "you"))
b.put(original=(0, -8, 0)).do("original", "pose", 0, pose={"larm.raise": 70, "rarm.raise": 70}, face="evil", keep=True).fx("eyes", who="original", color=PUR).fx("chains", pos=[0, -8, 0], r=16, n=20, h=10, back_only=True).fx("aura", who="original", color=PUR, n=30, r=2.4)
b.mob((-24, -20, -9, 2), 60, face_to=[0, -8], marks=GOLD, seed=2, mood="scared").mob((9, -20, 24, 2), 60, face_to=[0, -8], marks=GOLD, seed=3, mood="scared")
b.face(0, "original", (5.4, 4.0), (-8, 0), h=4.6, lz=4.5, roll=[0, 5]).cam("and", (0, 12, 5, 0, -8, 5), (0, 16, 8, 0, -8, 5), dur=1.8, fov=54)
b.snd("heartbeat", 0, 0.7).snd("heartbeat", "and", 0.7)

b = B(53, "crypt", part=("then", "deep"))
b.put(original=(0, -9.4, 0)).do("original", "face", 0, face="sleep").prop("stone_coffin", (0, -11), name="coffin").fx("chains", pos=[0, -9.4, 0], r=12, n=9, h=8, back_only=True)
b.cam(0, (4, 10, 14, 0, -10, 4), (2, 8, 9, 0, -10, 4.4), dur=2, fov=54).snd("stone", 0.3, 0.8)
b = B(53, "square", part=("that", "tall"), look={"wide": 1})
b.put(ben=(0, -8, 0))
b.cam(0, (0, 50, 4, 0, -80, 26), (2, 66, 80, 0, -90, 40), (0, 72, 190, 0, -90, 30), dur=2.6, fov=58).cam("that's", (-8, 38, 14, 12, -80, 52), (-10, 32, 16, 20, -80, 72), dur=2.6, fov=66)
b.mob((-20, -10, 20, 30), 60, face_to=[0, -22]).bolt("down", 60, -220, 240).snd("boom", "whole", 0.6)
b = B(53, "square", part=("they#3", "weights"))
b.put(ben=(2.0, 6, 0), tess=(-2.2, 5, -8)).do("ben", "face", 0, face="worried").do("tess", "face", 0, face="worried").do("ben", "shock", "weights").do("tess", "face", "weights", face="terror")
b.cam(0, (1.4, 17, 2.4, 0, 5, 6.4), (0.4, 18.4, 2.2, 0, 5, 7.0), dur=2.6, fov=60, shake=0.03).snd("boom", "weights", 0.9)

b = B(54, "study", part=("the", "page"))
b.put(principal=(0, -3.4, 0)).prop("old_book", (0, 0), name="book").do("principal", "pose", 0, pose={"larm.swing": 62, "rarm.swing": 62, "head.nod": 14}, face="worried", keep=True).do("principal", "face", "last", face="shock")
b.fx("aura", pos=[0, 0, 3.4], color=PUR, n=18, r=1.5, h=3, show="opened")
b.cam(0, (4, 8, 6, 0, -3, 4.4), (2.6, 7, 5.8, 0, -3, 4.4), dur=2, fov=50).cam("he", (-3, 7, 8, 0, -1, 3.8), (-1.6, 5, 7.6, 0, -1, 3.8), dur=2, fov=50)
b.cam("and", (0, 4.4, 5.6, 0, -3.4, 4.4), (0, 3.4, 5.4, 0, -3.4, 4.5), dur=1.8, fov=46)
b.snd("wood_knock", "opened", 0.4).snd("magic_hum", "opened", 0.4)
b = B(54, "study", part=("when", "master"))
b.put(principal=(0, -3.4, 0)).prop("old_book", (0, 0), name="book").do("principal", "pose", 0, pose={"larm.swing": 62, "rarm.swing": 62, "head.nod": 14}, face="terror", keep=True).do("principal", "shock", "master")
b.fx("aura", pos=[0, 0, 3.4], color=PUR, n=30, r=1.6, h=5).fx("light", keys=[[0, 0.8], ["black", 0.35]])
b.text("BLACK CRYSTAL", (0, -1.2, 7.0), 0.52, "#c084fc", show="crystal", hide="every").text("EVERY CURSE", (0, -1.2, 7.4), 0.55, "#c084fc", show="every").text("GOES HOME", (0, -1.2, 6.6), 0.55, "#c084fc", show="goes")
b.cam(0, (0.6, 9.4, 5.6, 0, -1.4, 5.0), (0.2, 7.8, 5.4, 0, -1.4, 5.2), dur=2.4, fov=50).cam("goes", (-2, 7.4, 5, 0, -2, 5.4), (-1, 5.8, 5, 0, -2, 5.2), dur=2, fov=52)
b.snd("boom", "master", 0.7)

b = B(55, "square", look={"wide": 1})
b.put(lily=(0, 8, 0)).do("lily", "pose", "every", pose={"larm.swing": 90, "rarm.swing": 90, "head.nod": 12}, face="terror", keep=True)
b.fx("marks", who="lily", color=PUR, show="every", strength=12)
for i, a in enumerate(((-24, -14, 24, 4), (-24, 12, -4, 40), (4, 12, 24, 40))):
    b.mob(a, 56, marks="#d8b4fe", marks_show="every%+.1f" % (0.2 * i), face_to=[0, 60], face="shock", seed=40 + i)
b.cam(0, (0, 60, 30, 0, -10, 6), (0, 48, 24, 0, -10, 6), dur=1.8, fov=54).cam("every", (3, 17.6, 4, 0, 6, 4.4), (1.6, 15.6, 4.4, 0, 6, 4.2), dur=1.0, fov=50).cam("began", (0, 50, 26, 0, -10, 4), (0, 80, 60, 0, -10, 4), dur=1.6, fov=54)
b.snd("magic_hum", "every", 0.8).snd("riser", 0.4, 0.5).bolt("glow", 40, -200, 200)

b = B(56, "hall")
b.put(kael=(0, 0, 0)).prop("crystal_black", (0, -8), name="crystal").do("kael", "face", 0, face="terror").do("kael", "look", 0.3, nod=-8)
b.fx("stream", a=[0, -7, 5], b="kael", color=PUR, n=40).fx("aura", who="kael", color=PUR, n=30, show="chosen").fx("light", keys=[[0, 0.45]])
b.cam(0, (3, 13, 2.6, 0, -2, 5), (0.6, 8.4, 3.4, 0, -1, 4.8), dur=2.2, fov=52, shake=0.04).snd("riser", 0, 0.7)
b = B(57, "hall")
b.put(kael=(0, 0, 0)).prop("crystal_black", (0, -8), name="crystal").do("kael", "face", 0, face="shock").do("kael", "pose", "black", pose={"larm.swing": 80, "rarm.swing": 80, "head.nod": 14}, face="terror").do("kael", "pose", "scared", pose="hands_on_head", face="terror").do("kael", "run", "he#2", to=[1.6, 7])
b.fx("eyes", who="kael", color=PUR, show="purple").fx("aura", who="kael", color=PUR, n=60, r=2.3, show="black").fx("light", keys=[[0, 0.5]]).fx("ring", t="purple", pos=[0, 0, 1], r=16)
b.mob((-22, -14, -9, 10), 50, face_to=[0, 2], mood="scared").mob((9, -14, 22, 10), 50, face_to=[0, 2], mood="scared", seed=5)
b.face(0, "kael", (6.4, 3.9), (0, 0), h=4.6, lz=4.5, fov=42, dur=1.5).cam("black", (6, 13, 3, 0, 0, 4.4), (-1, 13.6, 3, 0, 0, 4.6), dur=1.8, fov=54).face("and", "kael", (7, 5.4), (-14, -6))
b.cam("he#2", (3, 17.4, 2.4, 0.4, 0, 4.2), (4.5, 17.6, 2.4, 1.6, 8, 4.2), dur=1.4, fov=60)
b.snd("boom", "purple", 0.8).snd("flame", "black", 0.6).snd("whoosh", "ran", 0.6)

b = B(58, "corridor", part=("every", "cracked"), look={"doors": "open", "marks_on": 1})
b.put(kael=(0, -44, 0)).do("kael", "run", 0, to=[0, 12]).do("kael", "face", 0, face="terror")
b.fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=44, r=2.0).fx("light", keys=[[0, 0.8], ["window", 1.5], ["window+0.2", 0.6]])
for i, (w_, y) in enumerate((("door", -34), ("flew", -24), ("open", -14), ("window", -4), ("cracked", 2))):
    b.fx("shards", t=w_, pos=[(-1) ** i * 6, y, 6], color="#c4b5fd", n=30, seed=i).snd("door_open" if i < 3 else "glass", w_, 0.8)
b.cam(0, (2.6, -20, 3, 0, -44, 4.2), (2.2, -10, 3, 0, -28, 4.2), dur=1.5, fov=62, shake=0.06).shot("every#2", "kael", "medium", "chest", 12, follow=True)
b = B(58, "corridor", part=("and", "him"), look={"doors": "open", "marks_on": 1})
b.put(kael=(0, -42, 0)).do("kael", "run", 0, to=[0, 13]).do("kael", "face", 0, face="terror").do("kael", "look", "wall", turn=25)
b.fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=44, r=2.0).fx("light", keys=[[0, 0.8], ["mark", 0.8], ["wall", 1.5]])
b.cam(0, (-2.4, 10, 11, 6.2, -14, 9), (0, 14, 6, 0, -8, 5), dur=2.2, fov=62, shake=0.05).snd("magic_hum", 0, 0.7).snd("heartbeat", "wall", 0.7)

b = B(59, "yard")
b.put(kael=(0, -22, 0), jax=(1.2, 3.4, 170)).do("kael", "run", 0, to=[0, 0.4], stop=True).do("kael", "face", 0, face="terror").do("jax", "shock", "into").do("jax", "face", "jax", face="terror")
b.d["place"]["jax"] = [3.9, 2.4, 60]
b.fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=40, r=2.0).fx("marks", who="jax", color=GOLD)
b.mob((-15, -10, -6, 4), 18, face_to=[0, 0]).mob((7, -12, 15, -1), 18, face_to=[0, 0], seed=5)
b.shot(0, "kael", "medium", "chest", -12, follow=True).cam("straight", (3.6, 15, 4, 1.2, 0, 4.2), (2.4, 11.4, 4.2, 1.4, 1, 4.2), dur=1.8, fov=52)
b.snd("door_open", 0, 0.9).snd("hit_soft", "jax", 0.7).bolt("rain", -12, -80, 120)
KJ = dict(kael=(-2.8, 0, -50), jax=(3.0, 0, 50))
b = B(60, "yard")
b.put(**KJ).do("jax", "face", 0, face="terror").do("jax", "pose", "threw-0.25", pose={"rarm.swing": 150, "larm.swing": 40, "torso.pitch": -8}, face="scream").do("jax", "pose", "threw+0.1", pose={"rarm.swing": 92, "rarm.twist": 30, "torso.pitch": 10}, face="scream", keep=True).do("kael", "pose", "right", pose="cover", face="terror", keep=True)
b.fx("marks", who="jax", color=GOLD).fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=30).fx("orb", path=[["threw", 1.6, 1.2, 4.6, 0.45], ["face", -0.5, 1.4, 4.2, 0.7]], r=0.8, color=PUR, show="threw-0.2")
b.mob((-14, -14, 14, -6), 34, face_to=[0, 2], mood="scared")
b.face(0, "jax", (7.4, 6), (-24, -20)).cam("so", (4, 14, 4.4, 0.4, 0, 4.4), (3, 13.4, 4.4, 0.3, 0, 4.4), dur=1.8, fov=60).cam("threw-0.1", (1.4, 14, 3.6, 0.2, 0, 4.4), (-0.6, 13, 3.8, 0, 0, 4.4), dur=1.6, fov=60)
b.snd("flame", "threw", 1.0).snd("whoosh", "threw", 0.7)
b = B(61, "yard")
b.put(**KJ).do("jax", "pose", 0, pose={"rarm.swing": 92, "rarm.twist": 30}, face="shock", keep=True).do("kael", "pose", 0, pose="cover", face="terror").do("kael", "pose", "there", pose={"head.nod": 0}, face="shock").do("kael", "shock", "inside")
b.fx("marks", who="jax", color=GOLD, hide="inside").fx("eyes", who="kael", color=PUR).fx("orb", path=[[0, -0.5, 1.4, 4.2, 0.7], ["then", -0.5, 1.4, 4.2, 0.7], ["inside", -2.3, 0.6, 3.4, 0.35]], r=0.8, color=PUR, hide="inside+0.05").fx("ring", t="inside", pos=[-2.8, 0, 0.3], r=14).fx("aura", who="kael", color=PUR, n=50, r=2.2, show="inside")
b.mob((-14, -14, 14, -6), 34, face_to=[0, 2], mood="idle", face="shock")
b.cam(0, (1, 11.6, 4.4, -1.3, 0.4, 4.4), (0, 10.4, 4.4, -1.6, 0.4, 4.5), dur=2, fov=52).cam("then-0.1", (-1.6, 11, 4, -2, 0, 4.2), (-2, 9, 4, -2.6, 0, 4.0), dur=1.8, fov=50)
b.snd("magic_hum", 0, 0.6).snd("boom", "inside", 0.9)
b = B(62, "yard")
b.put(**KJ).do("jax", "pose", 0.2, pose={"larm.swing": 75, "rarm.swing": 75, "head.nod": 18}, face="shock", keep=True).do("kael", "pose", "brand", pose={"larm.swing": 85, "larm.raise": -8, "head.nod": 12}, face="shock", keep=True).do("kael", "face", "ate", face="terror")
b.fx("marks", who="jax", color=GOLD, hide="went").fx("marks", who="kael", color=GOLD, parts=["left"], show="brand", strength=11).fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=34)
b.mob((-14, -14, 14, -6), 34, face_to=[-3, 2], mood="scared")
b.face(0, "jax", (8, 6.4), (-22, -10), h=5.4, lz=3.8).face("and", "kael", (6.4, 5), (28, 16), h=5.4, lz=3.7).cam("he", (0, 14, 3, -0.4, 0, 4.4), (-1.2, 10.6, 3.4, -2.2, 0, 4.4), dur=1.8, fov=52)
b.snd("ui_drop", "went", 0.6).snd("ding", "brand", 0.4).snd("boom", "ate", 0.8)
b = B(63, "yard")
b.put(kael=(0, 1, 0), shadow=(-9, -7, -50), stone=(9, -7, 50), ben=(0, -13, 0))
b.do("kael", "pose", 0.2, pose="hands_on_head", face="pain").do("kael", "pose", "one", pose="both_arms_up", face="scream", keep=True)
for k, w_, c in (("shadow", "shadow", PUR), ("stone", "stone", "#e2e8f0"), ("ben", "kid", GREEN)):
    b.do(k, "shock", w_).do(k, "pose", "one", pose={"larm.swing": 60, "rarm.swing": 60, "head.nod": -16}, face="pain", keep=True).fx("marks", who=k, color=c, hide="into").fx("stream", a=k, b="kael", color=c, show="one", n=26)
b.fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=60, r=2.6).fx("marks", who="kael", color=PINK, parts=["arms", "cheek"], show="into")
for i, (x, y, c) in enumerate(((-14, 2, BLUE), (14, 2, RED), (-12, -16, GOLD), (12, -16, PINK))):
    b.fx("stream", a=[x, y, 4], b="kael", color=c, show="ripped", n=22)
b.mob((-19, -12, -11, 6), 22, face_to=[0, 0], mood="scared").mob((11, -12, 19, 6), 22, face_to=[0, 0], mood="scared", seed=5)
b.face(0, "kael", (6.6, 5.4), (8, 0)).face("shadow", "shadow", (7.6, 6.6), (24, 18), h=4.6).face("stone", "stone", (7.6, 6.6), (-24, -18), h=4.6).face("kid", "ben", (8, 7), (14, 10), h=4.6)
b.cam("one", (4, 21, 9, 0, -3, 4.6), (-3, 19, 6, 0, -3, 4.8), dur=2.2, fov=58).cam("across", (0, 12, 2, 0, 0, 5), (0, 9, 2.4, 0, 0, 5), dur=1.8, fov=58, shake=0.06)
b.snd("whoosh", "ripped", 0.8).snd("magic_hum", "one", 0.8).snd("boom", "into", 0.9).bolt("flew", 14, -80, 130)
b = B(64, "yard")
b.put(kael=(0, 1, 0)).do("kael", "pose", 0, pose="both_arms_up", face="teary").do("kael", "pose", "please", pose="hold_forward", face="cry").do("kael", "pose", "voice", pose="hands_on_face", face="pain").do("kael", "face", "wasn't", face="evil")
b.fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=60, r=2.4).fx("marks", who="kael", color=PINK)
b.mob((-18, -14, 18, -5), 40, face_to=[0, 2], mood="scared", hide="please").mob((-18, -14, 18, -5), 40, face_to=[0, -40], mood="run", show="please", move_at="please")
b.face(0, "kael", (9, 7.4), (-16, -8)).face("voice", "kael", (6, 4.0), (4, 0), h=4.6, lz=4.5, roll=[0, -7], shake=0.03)
b.snd("heartbeat", "voice", 0.8).snd("heartbeat", "mouth", 0.8).snd("riser", "voice", 0.5)

b = B(65, "yard", part=("everybody", "nora"))
b.put(kael=(0, -5, 0), nora=(4, 4, 20)).do("nora", "face", 0, face="worried").do("kael", "face", 0, face="evil")
b.fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=50, r=2.4)
b.mob((-16, -9, -4, 10), 34, mood="run", move_at=0, speed=15, yaw=14).mob((7, -9, 18, 10), 30, mood="run", move_at=0, speed=15, yaw=-14, seed=5)
b.cam(0, (1.6, 19, 3, 1.6, -2, 4.4), (1.8, 18, 3, 1.8, -2, 4.4), dur=1.6, fov=60, shake=0.08).face("except", "nora", (8, 6.4), (-8, 0))
b = B(65, "yard", part=("she", "you"))
b.put(kael=(-2.8, -2, -40), nora=(8.4, -9, 40)).do("nora", "walk", 0, to=[2.6, -0.4]).do("nora", "pose", "held", pose={"rarm.swing": 88, "rarm.raise": -4}, face="worried", keep=True).do("nora", "turn", "through", yaw=45).do("nora", "face", 0, face="worried").do("kael", "face", 0, face="pain").do("kael", "face", "you're", face="teary")
b.fx("candle", who="nora", z=4.0, fwd=2.4, side=0, show="held").fx("eyes", who="kael", color=PUR, hide="still").fx("aura", who="kael", color=PUR, n=40, r=2.2, hide="you").fx("marks", who="nora", color="#cbd5e1")
b.cam(0, (5, 15, 4, 3, -4, 4.2), (3, 14, 4, 0.8, -1, 4.2), dur=2.2, fov=60).cam("held", (2, 13.4, 4.4, 0, -1, 4.3), (1, 12, 4.4, 0, -1, 4.3), dur=2.2, fov=58)
b.face("kael", "kael", (6.4, 5), (8, 4), lz=4.4)
b.cam("you're", (4.4, 7.6, 4.8, 1.8, -0.6, 4.2), (3.8, 6.8, 4.8, 1.8, -0.6, 4.3), dur=1.6, fov=46)
b.snd("sparkle", "held", 0.35)

b = B(66, "yard")
b.d["fx"][0]["freeze"] = "stopped"
b.d["fx"][0]["freeze"] = b.t("stopped")
b.put(kael=(-2.8, -2, -40), nora=(2.6, -0.4, 45)).do("nora", "pose", 0, pose={"rarm.swing": 88, "rarm.raise": -4}, face="happy", keep=True).do("kael", "look", "stopped", nod=-14).do("kael", "face", 0, face="shock").do("nora", "look", "rain", nod=-14)
b.fx("candle", who="nora", z=4.0, fwd=2.4).fx("marks", who="nora", color="#cbd5e1").mob((-18, -16, 18, -7), 60, face_to=[0, 0], mood="idle", face="shock", marks="#c084fc", marks_show="student")
b.cam(0, (0, 14.4, 4, 0, -1, 4.4), (0, 13, 4.2, 0, -1, 4.4), dur=2, fov=58).cam("storm", (9, 14, 2, 0, -8, 9), (3, 15, 2.4, 0, -8, 9), dur=2.2, fov=62).cam("and#2", (-10, 10, 6, 4, -8, 4), (-4, 10, 6, 2, -8, 4), dur=2.2, fov=56)
b.snd("ui_maximize", "stopped", 0.3).snd("magic_hum", "froze", 0.35)

# =================================================================== 6. THE ENDING
b = B(67, "yard")
b.d["fx"] = [dict(kind="rain", freeze=0.0)]
b.put(kael=(-1.8, 0, -8), principal=(3, -14, 0)).do("principal", "walk", 0.2, to=[1.9, -1.9]).do("principal", "turn", "leaned", yaw=22).do("principal", "face", 0, face="worried").do("principal", "pose", "close", pose={"torso.pitch": 14, "head.turn": 24}, face="worried", keep=True).do("kael", "face", 0, face="worried").do("kael", "face", "choose", face="terror")
b.mob((-18, -20, -6, -4), 34, face_to=[0, 4], face="shock").mob((7, -20, 18, -4), 34, face_to=[0, 4], seed=5, face="shock")
b.fx("eyes", who="kael", color=PUR, show="don't")
b.shot(0, "principal", "medium", "chest", -14, follow=True).cam("leaned", (3, 12.4, 4.8, 0.1, -1, 4.4), (2, 11.4, 4.8, 0, -1, 4.4), dur=2, fov=54).cam("whatever", (0.8, 10, 4.9, 0.1, -0.6, 4.5), (0.2, 8.6, 4.9, 0, -0.6, 4.5), dur=2.2, fov=50).face("choose", "kael", (6, 4.4), (0, 0), h=4.6, lz=4.4, roll=[0, 4])
b.snd("heartbeat", "whatever", 0.5).snd("heartbeat", "don't", 0.6).snd("heartbeat", "next", 0.7)
b = B(68, "yard")
b.d["fx"] = [dict(kind="rain", freeze=0.0)]
b.put(kael=(-1.8, 0, -20), principal=(2.8, -1.4, 40)).do("kael", "look", 0, nod=-8).do("kael", "face", 0, face="worried").do("principal", "face", 0, face="terror").do("kael", "face", "next", face="terror").fx("eyes", who="kael", color=PUR, show="next")
b.cam(0, (0.4, 13, 4.8, 0.5, 0, 4.4), (0.4, 12, 4.8, 0.5, 0, 4.4), dur=1.6, fov=54).face("mean", "kael", (6.4, 4.2), (10, 0), h=4.7, lz=4.5)
b.snd("boom", "next", 0.5)
b = B(69, "void")
b.put(kael=(1.9, 2, 0), original=(-2.6, -4, 0)).do("kael", "face", 0, face="terror").do("kael", "pose", "inside", pose="hands_on_head", face="pain", keep=True).do("original", "hide", 0).do("original", "show", "inside").do("original", "pose", 0, pose={"larm.raise": 60, "rarm.raise": 60}, face="evil", keep=True)
b.d["do"] = [d for d in b.d["do"] if d["do"] != "hide"]
b.fx("eyes", who="kael", color=PUR).fx("eyes", who="original", color=RED, show="inside").fx("aura", who="original", color=RED, n=60, r=3.2, show="inside").fx("aura", who="kael", color=PUR, n=26)
b.text("WELCOME", (0, -3, 9.4), 2.0, RED, show="welcome").text("HOME", (0, -3, 7.4), 2.4, RED, show="home")
b.face(0, "kael", (7, 5.6), (-10, 0)).cam("inside", (1.6, 13, 4.6, 0, -2, 5), (0.6, 10.6, 4.4, 0, -2, 5), dur=2.0, fov=50).cam("welcome-0.2", (0, 13, 3, 0, -2, 6.2), (0, 11.4, 3, 0, -2, 6.4), dur=2, fov=56, shake=0.03)
b.snd("magic_hum", 0, 0.7).snd("boom", "welcome", 0.9).snd("boom", "home", 0.7)

b = B(70, "yard")
b.put(kael=(0, 1, 0)).do("kael", "face", 0, face="terror").do("kael", "pose", "hadn't", pose={"larm.swing": 80, "rarm.swing": 80, "head.nod": 18}, face="shock", keep=True)
b.fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=30).fx("marks", who="kael", color=PINK)
b.mob((-18, -16, 18, -5), 50, face_to=[0, 2], face="shock")
b.cam(0, (12, 18, 14, 0, -2, 4), (6, 14, 8, 0, -1, 4), dur=2, fov=52).face("hadn't", "kael", (7, 5.2), (-12, 0), h=5.2)
b = B(71, "yard")
b.put(kael=(0, 1, 0)).do("kael", "face", 0, face="neutral").fx("eyes", who="kael", color=PUR).fx("aura", who="kael", color=PUR, n=60, r=2.3).fx("light", keys=[[0, 1], ["creator", 1.4], ["creator+0.2", 0.5]])
b.face(0, "kael", (5, 3.6), (0, 0), h=4.5, lz=4.5, fov=40, dur=1.4).snd("boom", "creator", 1.0).bolt("creator", 11, -80, 120)
b = B(72, "home", part=("the", "sleep"))
b.put(kael=(-6, 2, -90)).do("kael", "sleep", 0, on="bed", dur=0.04).fx("light", keys=[[0, 0.4]]).fx("aura", pos=[-8.6, -6.6, 2.8], color=PUR, n=26, r=1.2, h=5)
b.cam(0, (-4.4, -0.6, 7.4, -8.5, -6, 3), (-5.2, -2, 6.6, -8.6, -6.4, 3), dur=1.4, fov=48)
b = B(72, "square", part=(5, "face"))
b.d["text"] = "The fear on the old king's face."; b.ws = b.d["text"].split(); used[-1] = (72, b.d["text"])
b.put(theo=(18, 16, 20)).cam(0, (1, -5, 15, 0, -22, 17.4), (0, -9.5, 16.6, 0, -22, 18), dur=1.4, fov=42).bolt(0.3, -14, -90, 160)
b = B(72, "study", part=(12, "him"), look={"painting": "kael"})
b.d["text"] = "And the figure in the painting… it was him. It was always him."; b.ws = b.d["text"].split(); used[-1] = (72, b.d["text"])
b.put(principal=(9.6, -3, 45)).do("principal", "face", 0, face="terror")
b.cam(0, (0, 6, 4, 0, -10.6, 6), (0, 3, 6, 0, -10.6, 7.6), dur=1.6, fov=56).cam("it", (0, 0, 9.4, 0, -10.6, 9.8), (0, -5.6, 10, 0, -10.6, 10.0), dur=2.4, fov=44)
b.snd("boom", "him", 0.9).snd("chain", 0.2, 0.4).snd("boom", "always", 0.7)

b = B(73, "home")
b.put(kael=(-6, 2, -90), mother=(-2.0, 1.4, 40)).do("kael", "sleep", 0, on="bed", dur=0.04).do("mother", "face", 0, face="cry").do("mother", "look", "never", nod=14).do("mother", "face", "remember", face="terror")
b.fx("light", keys=[[0, 0.5]]).fx("eyes", who="kael", color=PUR, show="remember-0.1")
b.cam(0, (-5, 13.4, 9, -4.6, -0.6, 3.2), (-4.8, 12.6, 8, -4.6, -0.6, 3.3), dur=2.2, fov=58).face("she", "mother", (7.6, 5.8), (-10, -26), h=5.2).cam("listening#2", (-5, 0.4, 7.6, -8.5, -6, 3), (-6.4, -2.6, 6.6, -8.6, -6.6, 2.9), dur=1.8, fov=46)
b.snd("heartbeat", "she", 0.5).snd("boom", "remember", 0.6)

b = B(74, "square", part=("and", "ravenwood"), look={"wide": 1})
b.put(ben=(0, -8, 0)).cam(0, (0, 70, 90, 0, -10, 0), (0, 10, 24, 0, -8, 0), dur=1.9, fov=54, ease="in", roll=[0, 25]).bolt(0.2, 60, -200, 220).snd("riser", 0, 0.7)
b = B(74, "crypt", part=("something", "awakened"))
b.put(sleeper=(0, -9.4, 0)).prop("stone_coffin", (0, -11), name="coffin").do("sleeper", "face", 0, face="sleep").do("sleeper", "look", "just", nod=-6)
b.fx("chains", pos=[0, -9.4, 0], r=12, n=9, h=8, back_only=True).fx("eyes", who="sleeper", color=RED, show="awakened-0.1").fx("aura", who="sleeper", color=RED, n=50, r=2.2, show="awakened-0.1")
b.fx("light", keys=[[0, 0.55], ["awakened-0.1", 0.55], ["awakened", 1.6], ["awakened+0.4", 0.35]]).fx("cracks", c=[0, -9, 0.08], plane="z", r=20, n=9, t0="awakened-0.1", dur=0.7, w=0.3, color=RED)
b.cam(0, (5, 11, 11, 0, -10, 4), (2, 6, 6, 0, -10, 4.6), dur=2.6, fov=54).cam("years", (0, 0.6, 4.8, 0, -9.4, 4.5), (0, -4.6, 4.6, 0, -9.4, 4.5), dur=2.2, fov=44)
b.snd("heartbeat", "sleeping", 0.7).snd("heartbeat", "five", 0.8).snd("heartbeat", "years", 0.9).snd("boom", "awakened", 1.0).snd("chain", "awakened", 0.7)

b = B(75, "void", lead=0.55)
b.put(kael=(0, 0, 0)).do("kael", "face", 0, face="neutral")
b.d["do"].append(dict(who="kael", do="show", at="w0"))
b.fx("eyes", who="kael", color=PUR, show="part").fx("aura", who="kael", color=PUR, n=40, r=2.2, show="part")
b.text("PART 2", (0, -2, 9.0), 2.6, WHITE, show="part", emit=1.4).text("COMING SOON", (0, -2, 7.2), 1.25, PUR, show="coming")
b.cam(0, (0, 17, 5, 0, 0, 5.4), (0, 15.4, 5, 0, 0, 5.4), dur=3, fov=46).cam("soon+0.7", (0, 14, 4.8, 0, 0, 5.4), (0, 12.4, 4.8, 0, 0, 5.4), dur=3, fov=52).cam("soon+3.2", (0, 13, 3, 0, 0, 5.8), (0, 14.6, 3, 0, 0, 5.8), dur=3, fov=54)
b.snd("boom", "part", 0.9).snd("boom", "coming", 0.6).snd("magic_hum", "soon", 0.4)

# =================================================================== write
full = " ".join(LINES)
got = " ".join(d["text"] for d in beats)
if got != full:
    import difflib
    for op in difflib.SequenceMatcher(None, full.split(), got.split()).get_opcodes():
        if op[0] != "equal":
            print("TEXT differs:", op[0], full.split()[op[1]:op[2]], got.split()[op[3]:op[4]])
cast = dict(kael="kael", nora="nora", jax="jax", mother="mom", father="dad", principal="principal", teacher="teacher", doctor="doctor",
            original="original", sleeper="sleeper", shadow="shadow_kid", stone="stone_kid", mind="skye", king1="king_stone", king2="king_stone",
            king3="king_stone", **{k: k for k in KIDS})
os.makedirs(CLIP, exist_ok=True)
for i in (72, 73, 75):          # fast runs close to the camera: draw every picture
    beats[i]["ones"] = True
json.dump(dict(title="In This Town, Every Child Is Born With a Curse", belly=False, cast=cast, beats=beats), open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
NS = {"He ate lunch": ("ate", "he sits alone holding his lunch"), "walked home": ("home", "he is on his way there, alone in the rain"), "goes home": ("home", "a figure of speech: the words glow over the book"),
      "flew open": ("flew", "the corridor doors are open and burst with sparks as he passes"), "He ate it": ("ate", "he absorbed the fire curse: it goes into him"),
      "welcome home": ("home", "the voice's words, written in red")}
for d in beats:
    for k, (w_, why) in NS.items():
        if k in d["text"]:
            d.setdefault("not_shown", {})[w_] = why
# ---- no shot longer than 2.9 s: long ones get a cut half-way, closer in
import sys  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
import plan_story as PS  # noqa: E402
P = PS.Plan(CLIP)
n_split = 0
for d, q in zip(beats, P.p["beats"]):
    T0, T1 = q["_t0"], q["_t1"]
    out = []
    ts = [PS._at(q, sh.get("at", 0.0), T0) for sh in d["shots"]] + [T1 - T0]
    for sh, a, z in zip(d["shots"], ts, ts[1:]):
        out.append(sh)
        k = math.ceil((z - a) / 2.9) if z - a > 2.95 else 1
        for i in range(1, k):
            s2 = dict(sh, at=round(a + (z - a) * i / k, 3))
            if "cam" in sh:
                f = 0.70 if i % 2 else 0.95
                s2["cam"] = [[c[3 + j] + (c[j] - c[3 + j]) * f + (0.9 * i if j == 0 else 0) for j in range(3)] + list(c[3:]) for c in sh["cam"]]
                s2["cam"].reverse()
            else:
                s2.update(size="close" if sh.get("size") != "close" else "medium", az=-sh.get("az", 0))
            out.append(s2)
            n_split += 1
    d["shots"] = out
json.dump(dict(title="In This Town, Every Child Is Born With a Curse", belly=False, cast=cast, beats=beats), open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
print("extra cuts:", n_split)
sp = os.path.join(CLIP, "story.py")
if not os.path.exists(sp):
    import sys
    sys.path.insert(0, ROOT)
    import make_video
    open(sp, "w").write(make_video.STUB)
print(len(beats), "beats,", sum(len(d["shots"]) for d in beats), "shots")
