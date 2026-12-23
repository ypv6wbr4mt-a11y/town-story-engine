"""Make a character on a computer without Roblox (cloud): reuse a bundled character's built body, swap the hair/hat
and recolour the skin and clothes. No key needed.

    python tools/mix_avatar.py <new> --body nora --hair rosa --skin "#8D5A3B" [--clothes-tint "#7a5cc8"] [--height 1.3]
"""
import argparse
import json
import os
import shutil

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "avatars_classic")
SPECS = os.path.join(ROOT, "avatars_classic")
rgb = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)

ap = argparse.ArgumentParser()
ap.add_argument("name"); ap.add_argument("--body", required=True); ap.add_argument("--hair", required=True)
ap.add_argument("--skin", required=True); ap.add_argument("--clothes-tint"); ap.add_argument("--height", type=float, default=1.0)
ap.add_argument("--role", default="")
a = ap.parse_args()
out = os.path.join(A, a.name)
os.makedirs(out, exist_ok=True)
body = json.load(open(os.path.join(A, a.body, "avatar.json")))
hair = json.load(open(os.path.join(A, a.hair, "avatar.json")))
spec = json.load(open(os.path.join(SPECS, a.body + ".json")))
hspec = json.load(open(os.path.join(SPECS, a.hair + ".json")))
old = rgb(spec["body_colors"]["torso"]); new = rgb(a.skin)
im = np.array(Image.open(os.path.join(A, a.body, "body.png")).convert("RGBA")).astype(float)
d = np.abs(im[..., :3] - old).max(-1)
skin = np.clip(1 - (d - 14) / 14, 0, 1)[..., None]
cloth = im[..., :3]
if a.clothes_tint:
    lum = cloth.mean(-1, keepdims=True) / 255
    cloth = np.clip((0.35 + 1.1 * lum) * rgb(a.clothes_tint), 0, 255) * 0.75 + cloth * 0.25
im[..., :3] = cloth * (1 - skin) + np.clip(im[..., :3] - old + new, 0, 255) * skin
Image.fromarray(im.astype(np.uint8)).save(os.path.join(out, "body.png"))
shutil.copyfile(os.path.join(A, a.body, "face.png"), os.path.join(out, "face.png"))
for acc in hair["accessories"]:
    shutil.copyfile(os.path.join(A, a.hair, acc["texture"]), os.path.join(out, acc["texture"]))
body.update(name=a.name, height=a.height, accessories=hair["accessories"])


def recolour(o):                     # any stored flat skin colour (hex or 0..1 rgb)
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("verts", "faces", "uvs", "normals"):
                continue
            if isinstance(v, str) and v.upper() == spec["body_colors"]["head"].upper():
                o[k] = a.skin
            elif isinstance(v, list) and len(v) == 3 and all(isinstance(q, (int, float)) for q in v) and \
                    np.abs(np.array(v) * 255 - old).max() < 3 and "color" in k.lower():
                o[k] = [float(q) for q in new / 255]
            else:
                recolour(v)
    elif isinstance(o, list) and len(o) < 40:
        for v in o:
            recolour(v)


recolour(body)
json.dump(body, open(os.path.join(out, "avatar.json"), "w"))
spec.update(name=a.name, role=a.role, height=a.height, accessories=hspec["accessories"],
            body_colors={k: a.skin for k in spec["body_colors"]})
json.dump(spec, open(os.path.join(SPECS, a.name + ".json"), "w"), indent=2)
print("made", a.name)
