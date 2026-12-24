"""Builds the "stolen_christmas" cast by repainting bundled characters (no Roblox install needed).

    python tools/christmas_cast.py      -> xmas_max, xmas_lily, xmas_mayor, mr_tock in assets/avatars_classic

All bundled bodies share one clothing layout, so parts can be mixed by their UV area. Mr. Tock's clock hat, brass
goggles, moustache and coat tails are original shapes made here.
"""
import json
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AV = os.path.join(ROOT, "assets", "avatars_classic")


def load(n):
    return json.load(open(os.path.join(AV, n, "avatar.json"))), np.array(
        Image.open(os.path.join(AV, n, "body.png")).convert("RGB")).astype(np.float32)


def raster(d, img_shape, parts):
    """For every texel of these parts: mask + its height on the part (y) and side coords (x, z)."""
    H, W = img_shape[:2]
    mask, pos = np.zeros((H, W), bool), np.zeros((H, W, 3), np.float32)
    for p in parts:
        g = d["parts"][p]
        v, u = np.array(g["verts"]), np.array(g["uvs"])
        for f in g["faces"]:
            for k in range(1, len(f) - 1):
                tri = [f[0], f[k], f[k + 1]]
                P = u[tri] * [W, H]
                x0, y0 = np.floor(P.min(0)).astype(int) - 1
                x1, y1 = np.ceil(P.max(0)).astype(int) + 1
                X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, W)), np.arange(max(y0, 0), min(y1, H)))
                den = (P[1, 1] - P[2, 1]) * (P[0, 0] - P[2, 0]) + (P[2, 0] - P[1, 0]) * (P[0, 1] - P[2, 1])
                if abs(den) < 1e-9 or not X.size:
                    continue
                a = ((P[1, 1] - P[2, 1]) * (X + .5 - P[2, 0]) + (P[2, 0] - P[1, 0]) * (Y + .5 - P[2, 1])) / den
                b = ((P[2, 1] - P[0, 1]) * (X + .5 - P[2, 0]) + (P[0, 0] - P[2, 0]) * (Y + .5 - P[2, 1])) / den
                c = 1 - a - b
                m = (a > -.06) & (b > -.06) & (c > -.06)
                mask[Y[m], X[m]] = True
                pos[Y[m], X[m]] = a[m, None] * v[tri[0]] + b[m, None] * v[tri[1]] + c[m, None] * v[tri[2]]
    return mask, pos


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def tint(img, m, color, keep=.75, mid=None):
    """Recolour, keeping the cloth folds (relative brightness)."""
    l = img[m].mean(1)
    r = l / (mid or max(np.median(l), 1))
    img[m] = np.clip(hexc(color) * (1 + (np.clip(r, .4, 1.5)[:, None] - 1) * keep), 0, 255)


def save(name, role, d, img, height, accs, files):
    out = os.path.join(AV, name)
    os.makedirs(out, exist_ok=True)
    d = dict(d, name=name, height=height, accessories=accs)
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(os.path.join(out, "body.png"))
    for src in files:
        shutil.copy(src, out)
    shutil.copy(os.path.join(AV, "red", "face.png"), out)
    json.dump(d, open(os.path.join(out, "avatar.json"), "w"))
    json.dump(dict(name=name, role=role, height=height, made_by="tools/christmas_cast.py", accessories=[],
                   body_colors={}, shirt=None, pants=None),
              open(os.path.join(ROOT, "avatars_classic", name + ".json"), "w"), indent=2)
    print("made", name)


LEGS, ARMS = ["Left Leg", "Right Leg"], ["Left Arm", "Right Arm"]


def boots(d, img, color, top=-.35, cuff=None):
    m, pos = raster(d, img.shape, LEGS)
    b = m & (pos[..., 1] < top)
    img[b] = hexc(color) * (.93 + .07 * np.clip((pos[..., 1][b] + 1) / .5, 0, 1))[:, None]
    img[m & (pos[..., 1] < -.82)] = hexc(color) * .72
    if cuff:
        img[m & (abs(pos[..., 1] - top) < .1)] = hexc(cuff)


# ---------------------------------------------------------------- Max: red jumper, brown hair, black trousers, white boots
d, img = load("red")
_, jax = load("jax")
m, pos = raster(d, img.shape, LEGS)
img[m] = jax[m]
tint(img, m, "#26262c", .6)
boots(d, img, "#f4f6fb", -.4, "#d5dbe8")
m, pos = raster(d, img.shape, ["Torso"])
y, x, z = pos[..., 1], pos[..., 0], pos[..., 2]
zig = m & (np.abs(y + .12 - .09 * np.abs(((x + z) * 5) % 2 - 1) * 2) < .055)     # knitted white zigzag + two rows of dots
img[zig] = hexc("#fff6ec")
for yy in (.22, -.42):
    img[m & (np.abs(y - yy) < .045) & (((x + z) * 5) % 1 < .5)] = hexc("#fff6ec")
rem, _ = load("remy")
hair = dict(rem["accessories"][0])
im = Image.open(os.path.join(AV, "remy", hair["texture"])).convert("RGB")
h = np.array(im).astype(np.float32)
tint(h, np.ones(h.shape[:2], bool), "#553019", .8)
tmp = os.path.join(AV, "xmas_max")
os.makedirs(tmp, exist_ok=True)
hair["texture"] = "acc_max_hair.png"
Image.fromarray(h.astype(np.uint8)).save(os.path.join(tmp, hair["texture"]))
save("xmas_max", "Max, 13: red Christmas jumper, black trousers, white boots, brown hair", d, img, 1.0, [hair], [])

# ---------------------------------------------------------------- Lily: pink winter coat, blonde hair, pink boots
d, img = load("lily")
_, zoe = load("zoe")
m, pos = raster(d, img.shape, ["Torso"] + ARMS)
img[m] = zoe[m]
tint(img, m, "#f277ad", .8)
am, ap = raster(d, img.shape, ARMS)
img[am & (ap[..., 1] < -.45)] = hexc("#fff3f8")
img[am & (ap[..., 1] < -.72)] = hexc("#d94f8e")                                   # mittens
tm, tp = raster(d, img.shape, ["Torso"])
front = tm & (tp[..., 2] < -.42)
img[tm & (tp[..., 1] < -.8)] = hexc("#fff3f8")
img[tm & (tp[..., 1] > .84)] = hexc("#fff3f8")
img[front & (np.abs(tp[..., 0]) < .09)] = hexc("#fff3f8")
for yy in (.45, .05, -.35):
    img[front & ((tp[..., 0] - .25) ** 2 + (tp[..., 1] - yy) ** 2 < .075 ** 2)] = hexc("#b8326f")
lm, _ = raster(d, img.shape, LEGS)
img[lm] = hexc("#f7e9f0")
boots(d, img, "#ee5d9d", -.25, "#fff3f8")
a = dict(d["accessories"][0])
save("xmas_lily", "Lily, Max's little sister: pink winter coat, blonde hair, pink boots", d, img, .86, [a],
     [os.path.join(AV, "lily", a["texture"])])

# ---------------------------------------------------------------- the Mayor: red formal suit, black top hat, gold details
d, img = load("mayor")
allm, _ = raster(d, img.shape, ["Torso"] + ARMS + LEGS)
r, g, b = img[..., 0], img[..., 1], img[..., 2]
purple = allm & (b > g * 1.35) & (b > r * 1.05) & (b > 28)
v = img[purple].max(1)
img[purple] = np.stack([v * 1.22, v * .1, v * .14], 1)
lm, lp = raster(d, img.shape, LEGS)
l = img[lm].max(1)
img[lm] = np.stack([60 + l * .75, l * .06 + 6, l * .08 + 10], 1)
img[lm & (lp[..., 1] < -.72)] = hexc("#1b1b20")
am, ap = raster(d, img.shape, ARMS)
img[am & (ap[..., 1] < -.3)] = hexc("#b5141c")
img[am & (np.abs(ap[..., 1] + .6) < .07)] = hexc("#f2c037")
img[am & (ap[..., 1] < -.67)] = hexc("#fff6ec")                                    # white gloves
tm, tp = raster(d, img.shape, ["Torso"])
front = tm & (tp[..., 2] < -.42)
for yy in (.3, 0, -.3, -.6):
    img[front & (tp[..., 0] ** 2 + (tp[..., 1] - yy) ** 2 < .06 ** 2)] = hexc("#ffd34d")
s = np.abs((tp[..., 0] * .8 + tp[..., 1] * .6) - .0)                               # gold sash
img[front & (s < .09)] = hexc("#f2c037")
a = dict(d["accessories"][0], texture="acc_mayor_hat.png")
h = np.array(Image.open(os.path.join(AV, "mayor", d["accessories"][0]["texture"])).convert("RGB")).astype(np.float32)
c = (h[..., 2] > 90) & (h[..., 1] > 90) & (h[..., 0] < h[..., 2] * .7)
h[c] = hexc("#f2c037")
os.makedirs(os.path.join(AV, "xmas_mayor"), exist_ok=True)
Image.fromarray(h.astype(np.uint8)).save(os.path.join(AV, "xmas_mayor", a["texture"]))
save("xmas_mayor", "the Mayor: red suit, black top hat, gold details", d, img, 1.18, [a], [])


# ---------------------------------------------------------------- Mr. Tock (original): purple coat, brass clock hat, goggles
class Geo:
    """Shapes around the head (Roblox space: y up, -z front), coloured from a small palette + the clock picture."""

    def __init__(self):
        self.v, self.n, self.uv, self.f = [], [], [], []

    def quad(self, ps, uvs):
        ps = [np.array(p, float) for p in ps]
        n = np.cross(ps[1] - ps[0], ps[-1] - ps[0])
        n /= np.linalg.norm(n) + 1e-9
        o = len(self.v)
        self.v += [list(map(float, p)) for p in ps]
        self.n += [list(map(float, n))] * len(ps)
        self.uv += [list(map(float, u)) for u in uvs]
        self.f.append(list(range(o, o + len(ps))))

    def tube(self, c, r0, r1, L, axis, col, caps=True, seg=28, face=None):
        """Frustum centred on c along the axis ("y" or "z"); face = the clock picture on its -z end."""
        c = np.array(c, float)

        def pt(a, r, t):
            x, y = r * math.cos(a), r * math.sin(a)
            return c + (np.array([x, t, -y]) if axis == "y" else np.array([x, y, t]))
        for k in range(seg):
            a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
            self.quad([pt(a, r0, -L / 2), pt(b, r0, -L / 2), pt(b, r1, L / 2), pt(a, r1, L / 2)], [PAL[col]] * 4)
        if caps:
            A = [2 * math.pi * k / seg for k in range(seg)]
            uv0 = [(.25 - .235 * math.cos(a), .5 - .47 * math.sin(a)) for a in A] if face else [PAL[col]] * seg
            self.quad([pt(a, r0, -L / 2) for a in reversed(A)], list(reversed(uv0)))
            self.quad([pt(a, r1, L / 2) for a in A], [PAL[col]] * seg)

    def ring(self, c, R, r, col, seg=28, sub=8):
        for i in range(seg):
            for j in range(sub):
                P = []
                for (ii, jj) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    a, b = 2 * math.pi * ii / seg, 2 * math.pi * jj / sub
                    P.append((c[0] + (R + r * math.cos(b)) * math.cos(a), c[1] + (R + r * math.cos(b)) * math.sin(a),
                              c[2] + r * math.sin(b)))
                self.quad(P, [PAL[col]] * 4)

    def box(self, c, s, col, rot=0.0):
        x, y, z = (k / 2 for k in s)
        co, si = math.cos(rot), math.sin(rot)
        V = [(a * x * co - b * y * si + c[0], a * x * si + b * y * co + c[1], e * z + c[2]) for (a, b, e) in
             ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.quad([V[i] for i in q], [PAL[col]] * 4)

    def acc(self, name, part, tex):
        return dict(id=name, name=name, part=part, texture=tex, tint=[1.0, 1.0, 1.0], verts=self.v, normals=self.n,
                    uvs=self.uv, faces=self.f)


COLS = dict(brass="#d9a033", dark="#8a5a1c", gold="#ffd766", silver="#dfe3ee", purple="#5b2a9c", black="#201a2b")
PAL = {k: (.5 + (i % 4 + .5) / 8, (i // 4 + .5) / 2) for i, k in enumerate(COLS)}
atlas = Image.new("RGB", (1024, 512), "#d9a033")
dr = ImageDraw.Draw(atlas)
for k, (u, w) in PAL.items():
    dr.rectangle([u * 1024 - 64, w * 512 - 128, u * 1024 + 63, w * 512 + 127], fill=COLS[k])
dr.ellipse([8, 8, 504, 504], fill="#8a5a1c")
dr.ellipse([34, 34, 478, 478], fill="#fff4d2")
for k in range(12):
    a = math.pi * k / 6
    r0 = 160 if k % 3 == 0 else 178
    dr.line([256 + r0 * math.sin(a), 256 - r0 * math.cos(a), 256 + 208 * math.sin(a), 256 - 208 * math.cos(a)],
            fill="#3b2140", width=30 if k % 3 == 0 else 16)
for ang, ln, w in ((-3, 165, 22), (-30, 110, 30)):                                 # nearly midnight
    a = math.radians(ang)
    dr.line([256, 256, 256 + ln * math.sin(a), 256 - ln * math.cos(a)], fill="#3b2140", width=w)
dr.ellipse([232, 232, 280, 280], fill="#d9a033")

d, img = load("mayor")
tm, tp = raster(d, img.shape, ["Torso"])
am, ap = raster(d, img.shape, ARMS)
lm, lp = raster(d, img.shape, LEGS)
for mk, pp in ((tm, tp), (am, ap), (lm, lp)):
    shade = 1 + .06 * np.sin(pp[..., 0] * 9 + pp[..., 2] * 7) + .08 * pp[..., 1]
    img[mk] = (hexc("#5f2da3") * shade[..., None])[mk]
front = tm & (tp[..., 2] < -.42)
img[front & (np.abs(tp[..., 0]) < .06)] = hexc("#d9a033")
for yy in (.5, .1, -.3, -.7):
    for sx in (-1, 1):
        img[front & ((tp[..., 0] - sx * .3) ** 2 + (tp[..., 1] - yy) ** 2 < .085 ** 2)] = hexc("#ffd766")
img[front & (tp[..., 1] > .45) & (np.abs(tp[..., 0]) < (tp[..., 1] - .45) * .7)] = hexc("#fff4d2")
img[am & (np.abs(ap[..., 1] + .5) < .09)] = hexc("#d9a033")
img[am & (ap[..., 1] < -.6)] = hexc("#201a2b")                                    # dark gloves
img[lm & (lp[..., 1] < -.55)] = hexc("#201a2b")
G = Geo()
G.tube((0, .60, 0), .80, .78, .12, "y", "dark")                                    # brim
G.tube((0, .72, 0), .60, .56, .16, "y", "brass")
G.tube((0, 1.42, 0), .74, .74, .62, "z", "brass", face=True)                       # the clock itself, standing on the brim
G.ring((0, 1.42, -.31), .72, .07, "dark")
G.ring((0, 1.42, .31), .72, .07, "dark")
for sx in (-1, 1):                                                                 # alarm bells
    G.tube((sx * .48, 2.13, 0), .27, .10, .22, "y", "gold")
G.box((0, 2.2, 0), (.10, .30, .10), "dark")
for sx in (-1, 1):                                                                 # brass goggles round his eyes
    G.ring((sx * .21, .13, -.60), .175, .042, "gold")
G.box((0, .13, -.62), (.09, .05, .05), "gold")
for sx in (-1, 1):                                                                 # curly silver moustache + eyebrows
    G.box((sx * .15, -.13, -.63), (.30, .11, .10), "silver", -sx * .25)
    G.box((sx * .34, -.11, -.61), (.16, .09, .09), "silver", sx * .75)
    G.box((sx * .24, .42, -.62), (.32, .09, .09), "silver", sx * .28)
T = Geo()                                                                          # long coat skirt to the shins
for (sx, z0) in ((-1, 0), (1, 0)):
    T.box((sx * .56, -1.62, 0.0), (1.06, 1.36, 1.16), "purple")
    T.box((sx * .56, -2.26, 0.0), (1.09, .12, 1.19), "brass")
T.box((0, -.98, 0), (2.1, .16, 1.12), "black")
T.box((0, -.98, -.57), (.36, .24, .06), "gold")
for g in d["parts"]:
    pass
d["parts"]["Head"]["color"] = [.90, .82, .86]
os.makedirs(os.path.join(AV, "mr_tock"), exist_ok=True)
atlas.save(os.path.join(AV, "mr_tock", "acc_tock.png"))
save("mr_tock", "Mr. Tock, the clock keeper (original): long purple coat, brass clock hat, goggles, moustache", d, img, 1.28,
     [G.acc("tock_hat", "Head", "acc_tock.png"), T.acc("tock_coat", "Torso", "acc_tock.png")], [])

# ---------------------------------------------------------------- the stranger: the same coat, but an hourglass for a hat
s = Image.fromarray(img.clip(0, 255).astype(np.uint8))
H = Geo()
H.tube((0, .60, 0), .80, .78, .12, "y", "black")
H.tube((0, .78, 0), .52, .52, .12, "y", "silver")
H.tube((0, 1.16, 0), .46, .08, .62, "y", "gold")
H.tube((0, 1.78, 0), .08, .46, .62, "y", "silver")
H.tube((0, 2.15, 0), .52, .52, .12, "y", "silver")
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    H.tube((.46 * math.cos(a), 1.46, .46 * math.sin(a)), .05, .05, 1.3, "y", "black", seg=8)
for sx in (-1, 1):
    H.ring((sx * .21, .13, -.60), .175, .042, "silver")
H.box((0, .13, -.62), (.09, .05, .05), "silver")
os.makedirs(os.path.join(AV, "tock_stranger"), exist_ok=True)
atlas.save(os.path.join(AV, "tock_stranger", "acc_tock.png"))
d["parts"]["Head"]["color"] = [.42, .36, .52]
save("tock_stranger", "the stranger (original): the same purple coat, an hourglass hat, face in shadow", d, img, 1.28,
     [H.acc("hourglass_hat", "Head", "acc_tock.png"), T.acc("tock_coat", "Torso", "acc_tock.png")], [])
