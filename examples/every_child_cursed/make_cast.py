"""New characters for "Every Child Is Born With a Curse", recoloured from the bundled cast (no Roblox needed).
    python examples/every_child_cursed/make_cast.py
kael (dark hoodie, black trousers, messy black hair) | original (the figure in the painting: Kael's own hair, black
robe) | sleeper (the thing under Ravenwood) | king_stone (the statue) | stone_kid | shadow_kid | ghost_kid (extras in uniform come from the
bundled cast)."""
import json, os, shutil
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AV = os.path.join(ROOT, "assets", "avatars_classic")
SPEC = os.path.join(ROOT, "avatars_classic")


def load(n):
    return json.load(open(os.path.join(AV, n, "avatar.json")))


def recolor(src, dst, fn):
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255
    a[..., :3] = np.clip(fn(a[..., :3].copy()), 0, 1)
    Image.fromarray((a * 255).astype(np.uint8)).save(dst)


def make(name, body, hair=(), fn=None, hair_fn=None, skin=None, height=1.0, role="", like=None):
    d = load(body)
    out = os.path.join(AV, name)
    os.makedirs(out, exist_ok=True)
    recolor(os.path.join(AV, body, "body.png"), os.path.join(out, "body.png"), fn or (lambda a: a))
    shutil.copy(os.path.join(AV, body, "face.png"), os.path.join(out, "face.png"))
    acc = []
    for h, idx in hair:
        a = load(h)["accessories"][idx]
        if a.get("texture"):
            t = "acc_%s_%s" % (h, a["texture"][4:])
            recolor(os.path.join(AV, h, a["texture"]), os.path.join(out, t), hair_fn or (lambda x: x))
            a["texture"] = t
        elif hair_fn:
            a["tint"] = [float(v) for v in hair_fn(np.array([[a["tint"]]], np.float32))[0, 0]]
        acc.append(a)
    d.update(name=name, height=height, accessories=acc)
    if skin is not None:
        d["parts"]["Head"]["color"] = [float(v) for v in skin]
    json.dump(d, open(os.path.join(out, "avatar.json"), "w"))
    json.dump(dict(name=name, role=role, height=height, recoloured_from=body,
                   made_by="examples/every_child_cursed/make_cast.py"), open(os.path.join(SPEC, name + ".json"), "w"), indent=2)
    print("made", name)


lum = lambda a: a @ np.array([0.3, 0.59, 0.11], np.float32)
SKIN = np.array([0xF5, 0xCD, 0xB0], np.float32) / 255


def blue_to(dark, light):
    """jax's blue hoodie -> a dark one; skin and trousers keep their colours."""
    def f(a):
        b = np.clip((a[..., 2] - a[..., 0]) * 2.2, 0, 1)[..., None]
        v = np.clip(a[..., 2], 0, 1)[..., None] ** 1.3
        c = np.array(dark, np.float32) * (1 - v) + np.array(light, np.float32) * v
        return a * (1 - b) + c * b
    return f


def tone(dark, light, gamma=1.0):
    def f(a):
        v = lum(a)[..., None] ** gamma
        return np.array(dark, np.float32) * (1 - v) + np.array(light, np.float32) * v
    return f


def black_pants(f):
    def g(a):
        o = f(a)
        grey = (np.abs(a.max(-1) - a.min(-1)) < 0.04) & (a.max(-1) < 0.3)
        o[grey] *= 0.55
        return o
    return g


stone = tone((0.16, 0.16, 0.20), (0.66, 0.66, 0.74))
make("kael", "jax", [("doctor", 0)], black_pants(blue_to((0.03, 0.03, 0.05), (0.23, 0.22, 0.30))),
     tone((0.015, 0.015, 0.025), (0.22, 0.21, 0.28)), SKIN, role="Kael: messy black hair, dark hoodie, black trousers")
make("original", "jax", [("doctor", 0)], tone((0.01, 0.005, 0.02), (0.13, 0.07, 0.20)), tone((0.01, 0.01, 0.02), (0.16, 0.13, 0.22)),
     (0.62, 0.56, 0.68), 1.0, "the first person ever cursed (Kael's own hair...)")
make("sleeper", "mayor", [("gary", 0)], tone((0.02, 0.015, 0.03), (0.24, 0.20, 0.30)), tone((0.35, 0.34, 0.42), (0.95, 0.93, 1.0)),
     (0.50, 0.47, 0.58), 1.2, "the thing that slept under Ravenwood")
make("king_stone", "mayor", [("gary", 0)], stone, stone, (0.47, 0.47, 0.54), 1.2, "statue of the old king")
make("stone_kid", "ben", [("ben", 0)], stone, stone, (0.47, 0.47, 0.54), role="a kid turned to stone")
make("shadow_kid", "ben", [("remy", 0)], tone((0.0, 0.0, 0.0), (0.07, 0.03, 0.12)), tone((0, 0, 0), (0.05, 0.02, 0.09)),
     (0.03, 0.015, 0.05), role="a living shadow")
