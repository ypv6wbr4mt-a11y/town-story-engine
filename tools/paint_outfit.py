"""Make a new character from one you already have, with clothes painted by code. Works without Roblox installed.

    python tools/paint_outfit.py                    builds every character in OUTFITS below

Each outfit: (base character for body shape + face, character for the hair, skin source, paint function, height).
The paint function gets (part, face, u, v) -> hex colour: face = front/back/left/right/top/bottom, u 0..1 across,
v 0..1 bottom to top. body.png is filled through the body's own texture coordinates.
"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "avatars_classic")
SPEC = os.path.join(ROOT, "avatars_classic")


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def paint(av, fn, size=(2048, 1024)):
    W, H = size
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = 128
    for part, p in av["parts"].items():
        if p["texture"] != "body.png":
            continue
        V, T, N = np.array(p["verts"]), np.array(p["uvs"]), np.array(p["normals"])
        lo, hi = V.min(0), V.max(0)
        for f in p["faces"]:
            n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
            if np.dot(n, N[f[0]]) < 0:
                n = -n
            ax = int(np.abs(n).argmax())
            face = [("left", "right"), ("bottom", "top"), ("front", "back")][ax][int(n[ax] > 0)]
            P = T[list(f)] * [W, H]
            x0, y0 = np.floor(P.min(0)).astype(int) - 2
            x1, y1 = np.ceil(P.max(0)).astype(int) + 2
            d = (P[1, 0] - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[2, 0] - P[0, 0]) * (P[1, 1] - P[0, 1])
            if abs(d) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(max(0, x0), min(W, x1)) + .5, np.arange(max(0, y0), min(H, y1)) + .5)
            w1 = ((gx - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[2, 0] - P[0, 0]) * (gy - P[0, 1])) / d
            w2 = ((P[1, 0] - P[0, 0]) * (gy - P[0, 1]) - (gx - P[0, 0]) * (P[1, 1] - P[0, 1])) / d
            w0 = 1 - w1 - w2
            e = -2.0 / max(1.0, abs(d) ** .5)
            for yy, xx in zip(*np.nonzero((w0 >= e) & (w1 >= e) & (w2 >= e))):
                q = (w0[yy, xx] * V[f[0]] + w1[yy, xx] * V[f[1]] + w2[yy, xx] * V[f[2]] - lo) / (hi - lo)
                u = q[0] if face in ("front", "back", "top", "bottom") else q[2]
                img[int(gy[yy, xx]), int(gx[yy, xx])] = rgb(fn(part, face, float(u), float(q[1] if face not in ("top", "bottom") else q[2])))
    return Image.fromarray(img).convert("RGBA")


def suit(main, trim):
    def fn(part, face, u, v):
        if part == "Torso":
            if face == "front":
                if .34 < u < .66 and .42 < v < .72:                       # chest box: lights and a gauge
                    if .38 < u < .62 and .59 < v < .68: return "#22e5ff"
                    if .46 < v < .53 and int(u * 25) % 2: return ("#ef4444", "#facc15", "#22c55e")[int(u * 25) % 3]
                    return "#334155"
                if abs(u - .5) < .015 or v < .1: return "#94a3b8"
            if v > .88: return "#64748b"
            if .2 < v < .28: return trim
            return main
        if "Arm" in part:
            if v < .17: return "#475569"                                  # glove
            if .17 < v < .23 or .74 < v < .84: return trim
            return main
        if v < .2: return "#475569"                                       # boot
        if .2 < v < .26 or .55 < v < .6: return trim
        return main
    return fn


def jacket(skin):
    def fn(part, face, u, v):
        if part == "Torso":
            if v < .08: return "#0b0f19"
            if face == "front":
                if abs(u - .5) < .02: return "#cbd5e1"
                if abs(u - .5) < .1 and v > .78 - 0 and abs(u - .5) < (v - .76): return "#e5e7eb"
                r = ((u - .76) ** 2 + (v - .62) ** 2) ** .5                # the ring symbol
                if .055 < r < .085 or r < .025: return "#7df9ff"
            if .3 < v < .335: return "#7df9ff"
            return "#1c2333"
        if "Arm" in part:
            if v < .17: return skin
            if .17 < v < .24 or .62 < v < .655: return "#7df9ff" if v > .3 else "#0b0f19"
            return "#1c2333"
        if v < .16: return "#e2e8f0"
        return "#2b3448"
    return fn


def vest(skin):
    def fn(part, face, u, v):
        if part == "Torso":
            if v < .08: return "#1f2937"
            if face == "front":
                w = abs(u - .5)
                if w < .05 and v > .35: return "#f97316"                   # tie
                if w < .06 + max(0, v - .45) * .45: return "#f8fafc"
                if .25 < v < .4 and .64 < u < .86: return "#0d5c4b"
                if v > .4 and v < .43 and .64 < u < .86: return "#f97316"  # pens
            return "#12806a"
        if "Arm" in part:
            return skin if v < .17 else ("#dbe3ea" if v < .23 else "#f8fafc")
        if v < .14: return "#7c4a21"
        return "#374151"
    return fn


def alien(part, face, u, v):
    if part == "Torso":
        if v < .07 or v > .93: return "#5a6390"
        if abs(u - .5) > .36 and face in ("front", "back"): return "#8f9ac0"
        return "#b9c2da"
    if "Arm" in part: return "#7df9ff" if .72 < v < .76 else "#b9c2da"
    if "Leg" in part: return "#5a6390" if v < .2 else ("#7df9ff" if .5 < v < .53 else "#a3adca")
    return "#b9c2da"


def make(name, base, hair, fn, height, role, body=None):
    av = json.load(open(os.path.join(A, base, "avatar.json")))
    bald = hair is None
    hair = hair or base
    hv = json.load(open(os.path.join(A, hair, "avatar.json")))
    sp, hs = (json.load(open(os.path.join(SPEC, n + ".json"))) for n in (base, hair))
    if bald:
        hv["accessories"], hs["accessories"] = [], []
    out = os.path.join(A, name)
    os.makedirs(out, exist_ok=True)
    av.update(name=name, height=height, accessories=hv["accessories"])
    if fn:
        paint(av, fn).save(os.path.join(out, "body.png"))
    else:
        shutil.copyfile(os.path.join(A, body or base, "body.png"), os.path.join(out, "body.png"))
    shutil.copyfile(os.path.join(A, base, "face.png"), os.path.join(out, "face.png"))
    for ac in hv["accessories"]:
        if ac.get("texture"):
            shutil.copyfile(os.path.join(A, hair, ac["texture"]), os.path.join(out, ac["texture"]))
    if height < 1:
        av["body_scale"] = height                       # drawn smaller (blender_render reads this)
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    json.dump(dict(sp, name=name, role=role, height=height, accessories=hs["accessories"], painted="tools/paint_outfit.py"),
              open(os.path.join(SPEC, name + ".json"), "w"), indent=2)
    print("made", name)


def main():
    skin = lambda n: json.load(open(os.path.join(SPEC, n + ".json")))["body_colors"]["head"]
    todo = [
        ("zane", "ben", "ben", vest(skin("ben")), 1.0, "Zane, the strategist (Moon Race)"),
        ("kai_moon", "kai", "kai", jacket(skin("kai")), 1.0, "Kai in his dark Moon jacket (Moon Race)"),
        ("moon_boy", "red", "red", None, 0.82, "Jax's little brother (Moon Race)"),
        ("jax_suit", "jax", "jax", suit("#eef2f7", "#2563eb"), 1.0, "Jax in his space suit"),
        ("mia_suit", "mia", "mia", suit("#eef2f7", "#eab308"), 1.0, "Mia in her space suit"),
        ("zane_suit", "ben", "ben", suit("#eef2f7", "#12806a"), 1.0, "Zane in his space suit"),
        ("kai_suit", "kai", "kai", suit("#293247", "#7df9ff"), 1.0, "Kai in his old dark space suit"),
        ("vex_suit", "tess", "tess", suit("#2a2116", "#f0b323"), 1.0, "Vex, champion of Dome One, in black and gold"),
        ("alien", "kai", None, alien, 1.0, "The silver alien (needs the plan's helmets: {role: \"alien\"})"),
    ]
    for t in todo:
        if len(sys.argv) < 2 or t[0] in sys.argv[1:]:
            make(*t)


if __name__ == "__main__":
    main()
