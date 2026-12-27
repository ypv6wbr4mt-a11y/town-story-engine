"""The cast of "The First Magic": Kael, the headmaster, the ancient wizard, his servant, students in bloodline capes,
street wizards and townsfolk. Built from bundled characters plus robes, capes, hats and beards made here (no Roblox needed).
Run: python examples/first_magic/make_cast.py"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "examples", "price_of_crime"))
import make_cast as MC  # noqa: E402
AV, SP, hx = MC.AV, MC.SP, MC.hx


def sheet(fn, nu, nv, col, part, name, two=True):
    """A bent sheet: fn(u, v) -> point (Roblox space: x right, y up, -z front), smooth normals."""
    P = np.array([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    fs = []
    for j in range(nv):
        for i in range(nu): a, b = j * (nu + 1) + i, j * (nu + 1) + i + 1; c, d = a + nu + 1, b + nu + 1; fs += [[a, b, d], [a, d, c]]
    V = P.reshape(-1, 3); return dict(id=1, name=name, part=part, texture=None, tint=(hx(col) / 255).tolist(), verts=V.tolist(), normals=N.reshape(-1, 3).tolist(), uvs=[[0, 0]] * len(V), faces=fs)


def cape(col, L=3.45, trim=None):
    def f(u, v): a = np.radians(-100 + 200 * u); w = 1 + .30 * v; r = .10 * np.sin(u * 22) * v; return [np.sin(a) * (1.10 * w + r), 1.02 - L * v, np.cos(a) * (.60 + .62 * v + r) + .02]
    out = [sheet(f, 40, 10, col, "Torso", "Cape")]
    out.append(sheet(lambda u, v: [np.sin(2 * np.pi * u) * (1.12 - .5 * v), .93 + .17 * v, np.cos(2 * np.pi * u) * (.66 - .1 * v)], 24, 2, trim or col, "Torso", "Collar"))
    if trim: out.append(sheet(lambda u, v: [q * k for q, k in zip(f(u, .945 + .055 * v), (1.012, 1, 1.012))], 40, 1, trim, "Torso", "Hem"))
    return out


def skirt(col, trim, L=1.86):
    def f(u, v): a = 2 * np.pi * u; w = 1 + .22 * v; s = lambda q: np.sign(q) * abs(q) ** .6; r = 1 + .05 * np.sin(a * 9) * v; return [s(np.sin(a)) * 1.06 * w * r, -.86 - L * v, s(np.cos(a)) * (.57 + .62 * v) * r]  # noqa: E702
    return [sheet(f, 60, 6, col, "Torso", "Robe"), sheet(lambda u, v: [q * k for q, k in zip(f(u, .93 + .07 * v), (1.015, 1, 1.015))], 60, 1, trim, "Torso", "Robe hem"),
            sheet(lambda u, v: [q * k for q, k in zip(f(u, 0), (1.03, 1, 1.05))][:1] + [-.80 - .22 * v] + [f(u, 0)[2] * 1.05], 60, 1, trim, "Torso", "Belt")]


def hat(col, band):
    bend = lambda v: (.10 * v + .62 * v ** 3, .95 * v ** 2 * .0)  # noqa: E731
    cone = lambda u, v: [np.sin(2 * np.pi * u) * .78 * (1 - v) ** .85, .42 + 2.0 * v - .35 * v ** 4, np.cos(2 * np.pi * u) * .78 * (1 - v) ** .85 + bend(v)[0]]  # noqa: E731
    return [sheet(cone, 24, 12, col, "Head", "Hat"), sheet(lambda u, v: [np.sin(2 * np.pi * u) * (.6 + .75 * v), .44 - .10 * v + .06 * np.sin(4 * np.pi * u) * v, np.cos(2 * np.pi * u) * (.6 + .75 * v)], 32, 3, col, "Head", "Brim"),
            sheet(lambda u, v: [np.sin(2 * np.pi * u) * (.80 - .05 * v), .46 + .22 * v, np.cos(2 * np.pi * u) * (.80 - .05 * v) + .01], 24, 1, band, "Head", "Band")]


def beard(col, L=1.7):
    f = lambda u, v: [(u - .5) * 1.24 * (1 - v) ** .55 * (1 + .1 * np.sin(v * 9)), -.20 - L * v + .10 * abs(u - .5), -.60 - .16 * np.sin(np.pi * u) - .10 * np.sin(np.pi * v) + .22 * (abs(u - .5) * 2) ** 2]  # noqa: E731
    out = [sheet(f, 14, 12, col, "Head", "Beard")]
    for s in (-1, 1): out.append(sheet(lambda u, v, s=s: [s * (.02 + .56 * u), -.13 - .16 * u ** 2 + (.09 * (1 - u)) * (1 - 2 * v), -.70 + .16 * u], 8, 2, col, "Head", "Moustache"))
    return out


def longhair(col):
    f = lambda u, v: [np.sin(np.radians(-118 + 236 * u)) * (.68 + .12 * v), .52 - 1.9 * v, np.cos(np.radians(-118 + 236 * u)) * (.68 + .12 * v)]  # noqa: E731
    return [sheet(f, 26, 8, col, "Head", "Long hair"), sheet(lambda u, v: [np.sin(2 * np.pi * u) * .69 * np.cos(v * 1.5), .50 + .24 * np.sin(v * 1.5), np.cos(2 * np.pi * u) * .69 * np.cos(v * 1.5)], 24, 5, col, "Head", "Hair top")]


def crown(col): return [sheet(lambda u, v: [np.sin(2 * np.pi * u) * .76, .42 + v * (.25 + .55 * (abs(((u * 9) % 1) - .5) * 2) ** 1.6), np.cos(2 * np.pi * u) * .76], 108, 2, col, "Head", "Crown")]


def scarf(col):
    ring = lambda u, v: [np.sin(2 * np.pi * u) * (.80 + .14 * np.sin(np.pi * v)), .80 + .27 * v, np.cos(2 * np.pi * u) * (.66 + .14 * np.sin(np.pi * v))]  # noqa: E731
    tail = lambda u, v: [.30 + .36 * u, 1.0 - 1.35 * v, -.60 - .05 * np.sin(np.pi * u) - .03 * v]  # noqa: E731
    return [sheet(ring, 24, 5, col, "Torso", "Scarf"), sheet(tail, 4, 6, col, "Torso", "Scarf tail"), sheet(lambda u, v: [.30 + .36 * u, -.22 - .10 * v, -.665 - .04 * np.sin(np.pi * u)], 4, 1, "#e8b53a", "Torso", "Scarf stripe")]


def dress(name, base, acc, role, keep=True, height=None):
    """A copy of a finished character with extra clothes on top."""
    d = os.path.join(AV, name); shutil.rmtree(d, ignore_errors=True); shutil.copytree(os.path.join(AV, base), d); j = json.load(open(os.path.join(d, "avatar.json"))); j["name"] = name
    if not keep: j["accessories"] = []
    j["accessories"] += acc; j["height"] = height or j["height"]; json.dump(j, open(os.path.join(d, "avatar.json"), "w"))
    s = json.load(open(os.path.join(SP, base + ".json"))); s.update(name=name, role=role, made_by="examples/first_magic/make_cast.py", copy_of=base); json.dump(s, open(os.path.join(SP, name + ".json"), "w"), indent=2); print("dressed", name)


def robe(name, skin, col, legs, trim, role, hair=None, tint=None, acc=(), sk=True, height=None):
    def paint(d): MC.fr(d, 0, 2, -.10, .10, trim); [MC.poly(d, [(s * .10, 2.0), (s * .42, 2.0), (s * .10, 1.25)], trim) for s in (-1, 1)]; MC.fr(d, 1.02, 1.30, -.14, .14, "#fff0b8")
    MC.make(name, "principal", hair, "#A9714B", skin, col, legs, role, paint=paint, tint=tint, height=height, lohi=(.6, 1.5)); p = os.path.join(AV, name, "avatar.json"); j = json.load(open(p))
    j["accessories"] += (skirt(col, trim) if sk else []) + list(acc); json.dump(j, open(p, "w"))


if __name__ == "__main__":
    dress("fm_kael", "ac_remy", scarf("#4b2a86"), "Kael, 13: messy black hair, dark uniform, violet scarf, a mark on his left wrist")
    dress("fm_pyro", "ac_tess", cape("#a81e12", trim="#ffb43a"), "Pyromancer student (rank A)")
    dress("fm_storm", "ac_jax", cape("#5b34c9", trim="#ffe066"), "Stormcaller student (rank S)")
    dress("fm_cryo", "ac_dex", cape("#1f8fd6", trim="#e8fbff"), "Cryomancer student (rank SS)")
    for n, b, c, t in (("fm_s1", "ac_kai", "#1f7a3a", "#d9ffb0"), ("fm_s2", "ac_mia", "#c98a12", "#fff3c0"), ("fm_s3", "ac_milo", "#a81e12", "#ffb43a"), ("fm_s4", "ac_nora", "#1f8fd6", "#e8fbff"), ("fm_s5", "ac_theo", "#5b34c9", "#ffe066"), ("fm_s6", "ac_zoe", "#b8288a", "#ffc8f0"), ("fm_s7", "ac_rosa", "#23202e", "#8a5cff"), ("fm_s8", "ac_ben", "#c98a12", "#fff3c0"), ("fm_s9", "ac_lily", "#1f7a3a", "#d9ffb0")):
        dress(n, b, cape(c, trim=t), "academy student in a bloodline cape")
    W = "#b4b9c8"
    robe("fm_head", "#E9BE98", "#26337e", "#141a44", "#e8b53a", "the headmaster of the Eldoria Grand Magic Academy", acc=cape("#1a2260", trim="#e8b53a") + hat("#26337e", "#e8b53a") + beard(W) + longhair(W), height=1.2)
    robe("fm_ancient", "#b9b3a6", "#17121c", "#0c0a10", "#6a1020", "the ancient wizard in the abandoned castle", acc=cape("#0c090f", trim="#6a1020") + crown("#8a7a3a") + beard("#c9c6cc", 2.1) + longhair("#c9c6cc"), height=1.25)
    robe("fm_servant", "#EAB892", "#4a3a2c", "#2a221a", "#6b5638", "the ancient wizard's servant", acc=[MC.hood_acc("#4a3a2c")])
    robe("fm_wizfire", "#EAB892", "#b3261a", "#4a1410", "#ffb43a", "street Pyromancer", acc=hat("#b3261a", "#ffb43a") + cape("#7a140c", trim="#ffb43a"), hair=[("nora", None)], tint="#5a2a16")
    robe("fm_wizstorm", "#C68A5E", "#5b34c9", "#221448", "#ffe066", "street Stormcaller", acc=hat("#5b34c9", "#ffe066") + cape("#3a1f8a", trim="#ffe066"), hair=[("rosa", None)])
    robe("fm_wizice", "#F5CDB0", "#2a9ad6", "#143a5a", "#ffffff", "street Cryomancer", acc=hat("#2a9ad6", "#ffffff") + cape("#1a6a9a", trim="#ffffff") + beard("#e9f4ff", 1.0))
    robe("fm_wizleaf", "#8D5A3B", "#2f8a3e", "#143a1c", "#d9e86a", "street Verdant", acc=hat("#2f8a3e", "#d9e86a") + cape("#1c5a28", trim="#d9e86a"), hair=[("milo", None)])
    cit = [("#F5CDB0", "#8a5a2c", "#d9c08a", "ben"), ("#EAB892", "#3f6a8a", "#e8dcc0", "nora"), ("#8D5A3B", "#9a3a3a", "#e8c46a", "milo"), ("#C68A5E", "#4f7a3c", "#e8dcc0", "rosa"), ("#F5CDB0", "#6a4a8a", "#e8c46a", "lily"), ("#EAB892", "#b0783a", "#f0e6cc", "jax"), ("#6B4430", "#2f7a7a", "#e8c46a", "kai"), ("#F5CDB0", "#a0506a", "#f0e6cc", "zoe"), ("#C68A5E", "#5a5a66", "#c9a24a", "gary"), ("#EAB892", "#7a3a24", "#e8dcc0", "grandma")]
    for i, (sk, c, t, h) in enumerate(cit): robe("fm_cit%d" % (i + 1), sk, c, "#3a2c20", t, "citizen of Eldoria", hair=[(h, None)], sk=i % 2 == 1 or i > 7, acc=[MC.hood_acc(c)] if i == 8 else [])
