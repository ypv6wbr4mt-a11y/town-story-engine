"""The academy uniform (In This Academy, 2026-12-23): black blazer with gold edging and crest, white shirt, black tie, polished
black shoes, put on any bundled character. Makes assets/avatars_classic/ac_<name> (hair, skin and face from <name>).

    python tools/academy_uniforms.py            all students + ac_hero + ac_principal
Body texture (R6, 2048x1024, principal's suit as the base): torso front = x 68..316 (hem -> collar), y 132..380.
"""
import json
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, SPECS = os.path.join(ROOT, "assets", "avatars_classic"), os.path.join(ROOT, "avatars_classic")
rgb = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
STUDENTS = "remy kai milo mia nora zoe rosa dex lily jax tess theo mom ben".split()
GOLD, GOLD2 = "#e8b53a", "#ffd970"


def front(tie, boss=False):
    """The blazer front, upright, 248 px square drawn at 4x."""
    k = 4
    im = Image.new("RGBA", (248 * k, 248 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = lambda *q: [(x * k, y * k) for x, y in q]
    cloth, lapel = ("#15161f", "#1d1f2b") if not boss else ("#0e0e13", "#17171f")
    d.rectangle([0, 0, 248 * k, 248 * k], fill=cloth)
    d.polygon(p((74, 0), (174, 0), (124, 128)), fill="#f7f7fb")                          # shirt
    if boss:                                                                             # a black waistcoat with a gold chain
        d.polygon(p((90, 52), (158, 52), (152, 160), (124, 190), (96, 160)), fill="#23232e")
        d.polygon(p((74, 0), (174, 0), (124, 100)), fill="#f7f7fb")
    d.polygon(p((112, 0), (136, 0), (131, 18), (117, 18)), fill=tie)                     # knot + tie
    d.polygon(p((117, 18), (131, 18), (139, 96), (124, 116), (109, 96)), fill=tie)
    if not boss:
        for y in (44, 66, 88):
            d.line(p((113, y + 8), (135, y - 4)), fill=GOLD, width=3 * k)
    for s in (-1, 1):
        x = lambda v: 124 + s * v
        d.polygon(p((x(52), 0), (x(84), 0), (x(74), 52), (x(58), 58), (x(66), 66), (x(3), 150), (x(0), 128)), fill=lapel)
        d.line(p((x(52), 0), (x(0), 128)), fill=GOLD, width=int(3.4 * k))
        d.line(p((x(84), 0), (x(74), 52), (x(58), 58), (x(66), 66), (x(3), 150)), fill=GOLD, width=int(2.6 * k))
        d.rectangle([min(x(48), x(98)) * k, 186 * k, max(x(48), x(98)) * k, 194 * k], fill=lapel, outline=GOLD, width=2 * k)
    d.line(p((124, 150), (124, 248)), fill="#050508", width=2 * k)
    for y in (164, 200, 232):
        d.ellipse([(130 - 6) * k, (y - 6) * k, (130 + 6) * k, (y + 6) * k], fill=GOLD2, outline="#8a6516", width=k)
    if boss:
        d.arc([84 * k, 112 * k, 164 * k, 172 * k], 10, 170, fill=GOLD2, width=3 * k)
    cx, cy = 194, 104                                                                    # crest: gold shield, two-colour gem
    d.polygon(p((cx - 19, cy - 21), (cx + 19, cy - 21), (cx + 19, cy + 5), (cx, cy + 27), (cx - 19, cy + 5)), fill=GOLD, outline="#7d5a12")
    d.polygon(p((cx - 13, cy - 15), (cx + 13, cy - 15), (cx + 13, cy + 3), (cx, cy + 18), (cx - 13, cy + 3)), fill="#2a1250")
    d.polygon(p((cx, cy - 11), (cx + 8, cy), (cx, cy + 11), (cx - 8, cy)), fill=GOLD2)
    d.line([(0, 245 * k), (248 * k, 245 * k)], fill=GOLD, width=4 * k)
    return im.resize((248, 248), Image.LANCZOS)


def make(new, src, skin=None, tie="#0b0b10", boss=False, height=None, role="academy student"):
    out = os.path.join(A, new)
    os.makedirs(out, exist_ok=True)
    spec, hspec = json.load(open(os.path.join(SPECS, "principal.json"))), json.load(open(os.path.join(SPECS, src + ".json")))
    skin = skin or hspec["body_colors"]["head"]
    old, newc = rgb(spec["body_colors"]["head"]), rgb(skin)
    im = np.array(Image.open(os.path.join(A, "principal", "body.png")).convert("RGBA")).astype(float)
    sk = np.clip(1 - (np.abs(im[..., :3] - old).max(-1) - 14) / 14, 0, 1)[..., None]
    lum = im[..., :3].mean(-1, keepdims=True)
    dark = np.clip(1 - (lum - 60) / 60, 0, 1)
    lift = im[..., :3] * 1.15 + (rgb("#12131c") if not boss else rgb("#0b0b10"))          # black cloth that still shows its folds
    im[..., :3] = np.where(sk > 0, im[..., :3] * (1 - sk) + newc * sk, im[..., :3] * (1 - dark) + lift * dark)
    pic = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    pic.paste(front(tie, boss).convert("RGB").rotate(-90, expand=True), (68, 132))
    d = ImageDraw.Draw(pic)
    for x0 in (468, 868):                                                                 # gold cuff bands
        d.rectangle([x0 + 34, 0, x0 + 40, 640], fill=GOLD)
        d.rectangle([x0 + 46, 0, x0 + 48, 640], fill=GOLD)
    for x0 in (1268, 1668):                                                               # polished shoes with a light sole
        d.rectangle([x0, 0, x0 + 54, 640], fill="#07070a")
        d.rectangle([x0, 0, x0 + 7, 640], fill="#3a3a46")
        d.rectangle([x0 + 40, 0, x0 + 44, 640], fill="#5a5a6c")
    pic.save(os.path.join(out, "body.png"))
    shutil.copyfile(os.path.join(A, src, "face.png"), os.path.join(out, "face.png"))
    body, hair = json.load(open(os.path.join(A, "principal", "avatar.json"))), json.load(open(os.path.join(A, src, "avatar.json")))
    for acc in hair["accessories"]:
        shutil.copyfile(os.path.join(A, src, acc["texture"]), os.path.join(out, acc["texture"]))
    height = height or 1.0
    body.update(name=new, height=height, accessories=hair["accessories"])
    body["parts"]["Head"]["color"] = [float(v) / 255 for v in newc]
    s = json.dumps(body)
    json.dump(json.loads(s.replace(spec["body_colors"]["head"], skin)), open(os.path.join(out, "avatar.json"), "w"))
    spec.update(name=new, role=role, height=height, accessories=hspec["accessories"], body_colors={k: skin for k in spec["body_colors"]})
    json.dump(spec, open(os.path.join(SPECS, new + ".json"), "w"), indent=2)


for n in STUDENTS:
    make("ac_" + n, n)
make("ac_hero", "doctor", skin="#EBBE9B", role="the mysterious new student with two powers (In This Academy)")
make("ac_principal", "principal", tie="#c9962a", boss=True, height=1.32, role="the academy principal")
print("made", len(STUDENTS) + 2)
