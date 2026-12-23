"""Shared pieces of the luxury academy (In This Academy, 2026-12-23): marble, gold, arched windows, columns, chandeliers,
bookshelves, hedges, tiny far-away students. Used by render/setlib/academy_*.py and by proplib. Everything goes into
Batches (one mesh per material), so a whole castle costs a handful of objects."""
import math
import random

import bpy

import sets as S
from sets import Batch, mat, emit_mat, plane  # noqa: F401

GOLD, GOLD_D, CREAM, IVORY = "#f0b93a", "#c98f22", "#f3e9d6", "#fffaf0"
_C = {}


def M(key, color, rough=0.5, emit=0.0, spec=0.5, metal=0.0):
    k = (key, color, rough, emit, metal)
    if k not in _C:
        m = mat("ac_" + key, color, rough, emit, spec)
        if metal:
            m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal
        _C[k] = m
    return _C[k]


def gold(e=0.16):
    return M("gold", GOLD, 0.28, e, 0.8, 0.35)


def gold_d():
    return M("gold_d", GOLD_D, 0.35, 0.08, 0.7, 0.3)


def glow(color, k=1.4, name="glow"):
    key = (name, color, k)
    if key not in _C:
        _C[key] = emit_mat("ac_" + name, color, k)
    return _C[key]


def marble(name="marble", base="#f8f2e8", vein="#ddd0b8", scale=0.13, rough=0.18, tile=None, base2=None):
    """Polished marble with soft veins; tile = checkerboard size in studs (base2 = the other tile colour)."""
    if name in _C:
        return _C[name]
    m = bpy.data.materials.new("ac_" + name)
    m.use_nodes = True
    nt = m.node_tree
    L, N = nt.links.new, nt.nodes.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.6
    tc = N("ShaderNodeTexCoord")
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = scale, 6.0, 1.6
    L(tc.outputs["Object"], nz.inputs["Vector"])
    r = N("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.485, S.hexcol(base)
    e[1].position, e[1].color = 0.515, S.hexcol(base)
    v = e.new(0.5)
    v.color = S.hexcol(vein)
    L(nz.outputs["Fac"], r.inputs[0])
    out = r.outputs[0]
    if tile:
        ck = N("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = 1.0 / tile / 2.0 * 2
        ck.inputs["Color1"].default_value, ck.inputs["Color2"].default_value = (1, 1, 1, 1), S.hexcol(base2 or "#d9c39a")
        L(tc.outputs["Object"], ck.inputs["Vector"])
        mx = N("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        L(out, mx.inputs[6])
        L(ck.outputs["Color"], mx.inputs[7])
        out = mx.outputs[2]
    L(out, b.inputs["Base Color"])
    _C[name] = m
    return m


# ------------------------------------------------------------------ pieces (B = Batch)

def poly(B, pts, material):
    """One flat face through 3D points."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    vs.extend(pts)
    fs.append(tuple(range(o, o + len(pts))))


def arch_window(B, u, w, z0, h, at, axis="x", out=1, glass=None, frame=None, bars=3):
    """A tall round-topped window lying in a wall. axis "x": the wall runs along x at y = at, facing out (+1 = +y);
    axis "y": the wall runs along y at x = at, facing out (+1 = +x). u = its centre along the wall."""
    glass, frame = glass or glow("#ffd68a", 1.15, "win"), frame or gold()
    P = (lambda a, d, z: (a, at + out * d, z)) if axis == "x" else (lambda a, d, z: (at + out * d, a, z))
    bx = (lambda a, d, z, sa, sd, sz, m: B.box(P(a, d, z), (sa, sd, sz) if axis == "x" else (sd, sa, sz), m))
    r, zc = w / 2, z0 + h - w / 2
    ring = [(u + r * math.cos(math.pi * i / 10), zc + r * math.sin(math.pi * i / 10)) for i in range(11)]
    pts = [(u - r, z0), (u + r, z0)] + ring
    poly(B, [P(a, .12, z) for a, z in pts], glass)
    t = max(.22, w * .07)
    for s in (-1, 1):
        bx(u + s * r, .25, z0 + (h - r) / 2, t, .5, h - r, frame)
    for (a0, q0), (a1, q1) in zip(ring, ring[1:]):                                      # the round top: short bars
        vs = []
        for a, z in ((a0, q0), (a1, q1)):
            ca, cz = (a - u) / r, (z - zc) / r
            vs.append([(u + ca * (r - t / 2), zc + cz * (r - t / 2)), (u + ca * (r + t / 2), zc + cz * (r + t / 2))])
        poly(B, [P(*(vs[0][0][0], .5, vs[0][0][1])), P(vs[0][1][0], .5, vs[0][1][1]), P(vs[1][1][0], .5, vs[1][1][1]), P(vs[1][0][0], .5, vs[1][0][1])], frame)
        poly(B, [P(vs[0][1][0], 0, vs[0][1][1]), P(vs[1][1][0], 0, vs[1][1][1]), P(vs[1][1][0], .5, vs[1][1][1]), P(vs[0][1][0], .5, vs[0][1][1])], frame)
    bx(u, .3, z0 - .15, w + 1.0, .9, .4, frame)
    for i in range(1, bars):
        bx(u - r + w * i / bars, .2, z0 + (h - r * .4) / 2, t * .5, .2, h - r * .4, frame)
    n = max(2, int(h / 4))
    for i in range(1, n):
        bx(u, .2, z0 + (h - r) * i / (n - 1) if n > 1 else z0 + h / 2, w, .2, t * .5, frame)


def column(B, x, y, h, r=1.1, shaft=None, sides=14):
    shaft = shaft or marble()
    g = gold()
    B.box((x, y, .35), (r * 3, r * 3, .7), shaft)
    B.cone((x, y, .7), r * 1.3, r * 1.15, .5, g, sides)
    B.cone((x, y, 1.2), r, r * .86, h - 3.2, shaft, sides)
    B.cone((x, y, h - 2.0), r * .9, r * 1.5, 1.1, g, sides)
    B.box((x, y, h - .45), (r * 3.2, r * 3.2, .9), shaft)


def chandelier(k, on=True):
    """Proplib Kit: a huge crystal chandelier hanging from its origin (top) down ~8 studs."""
    c = "#ffe9b0" if on else "#8c86a0"
    e = 2.4 if on else 0.0
    k.cyl(.12, 3.0, (0, 0, -1.5), GOLD, rough=.3)
    k.sphere(.6, (0, 0, -3.0), GOLD, rough=.25)
    for R, z, n in ((3.4, -5.0, 12), (2.1, -3.9, 8)):
        k.torus(R, .16, (0, 0, z), GOLD, rough=.25, seg=24, ring=6, emit=.15)
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = R * math.cos(a), R * math.sin(a)
            k.cyl(.14, .7, (x, y, z + .5), "#fffaf0", sides=8)
            k.cyl(.17, .55, (x, y, z + 1.1), c, r2=.02, sides=6, emit=e)
            k.cyl(.02, 1.0, (x, y, z - .7), "#e8f4ff" if on else "#9aa2b8", r2=.2, sides=5, emit=.8 if on else .05, rough=.1)
        for i in range(4):
            a = math.pi / 2 * i + .4
            k.box((R, .12, .12), (R / 2 * math.cos(a), R / 2 * math.sin(a), z + .2), GOLD, rot=(0, -14, math.degrees(a)))
    for i in range(7):
        k.cyl(.02, 1.1, (.55 * math.cos(i * .9), .55 * math.sin(i * .9), -5.4 - (i % 3) * .35), "#e8f4ff" if on else "#9aa2b8", r2=.24, sides=5, emit=.9 if on else .05, rough=.1)
    k.sphere(.45, (0, 0, -6.9), "#dff2ff" if on else "#9aa2b8", emit=1.2 if on else .05, rough=.1)


HAIR = ("#17151c", "#3a2417", "#6b4022", "#e9c87a", "#c9473a", "#f39ac0", "#3aa7e0", "#17151c", "#2a1a12")
SKIN = ("#f5cdb0", "#edbe98", "#c68a5e", "#8d5a3b")


def mini(B, x, y, z, yaw, rng, seated=False):
    """A far-away student made of a few blocks (uniform, hair): crowds of hundreds in the background."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    p = lambda dx, dy, dz: (x + dx * c - dy * s, y + dx * s + dy * c, z + dz)
    coat, g, sk, hr = M("coat", "#171925", .7), M("trim", GOLD, .5, .2), M("skin", rng.choice(SKIN), .7), M("hair", rng.choice(HAIR), .8)
    if seated:
        B.box(p(0, .8, .5), (1.9, 1.8, .9), coat, yaw)
        z0 = .2
    else:
        B.box(p(-.5, 0, 1), (.95, .95, 2), coat, yaw)
        B.box(p(.5, 0, 1), (.95, .95, 2), coat, yaw)
        z0 = 2.0
    B.box(p(0, 0, z0 + 1), (2, 1, 2), coat, yaw)
    B.box(p(0, .47, z0 + 1.55), (.6, .12, .9), M("shirt", "#ffffff", .7), yaw)
    B.box(p(0, .5, z0 + .12), (2.02, .1, .16), g, yaw)
    for q in (-1.5, 1.5):
        B.box(p(q, 0, z0 + 1.1), (.95, .95, 1.8), coat, yaw)
        B.box(p(q, 0, z0 + .1), (.95, .95, .3), sk, yaw)
    B.box(p(0, 0, z0 + 2.6), (1.2, 1.2, 1.2), sk, yaw)
    B.box(p(0, -.12, z0 + 3.2), (1.45, 1.4, .5), hr, yaw)
    B.box(p(0, -.55, z0 + 2.8), (1.45, .5, 1.1), hr, yaw)
    for q in (-.26, .26):
        B.box(p(q, .61, z0 + 2.7), (.13, .04, .24), M("eye", "#111111", .6), yaw)


def hedge(B, x, y, sx, sy, h=2.2):
    B.box((x, y, h / 2), (sx, sy, h), M("hedge", "#2f7a3a", .95))
    B.box((x, y, h + .12), (sx * .96, sy * .9 if sy < 4 else sy - .3, .3), M("hedge2", "#46a04c", .95))


def topiary(B, x, y, s=1.0):
    B.box((x, y, .7 * s), (2.2 * s, 2.2 * s, 1.4 * s), marble())
    B.box((x, y, 1.45 * s), (2.5 * s, 2.5 * s, .25 * s), gold())
    for i, (r, z) in enumerate(((1.7, 1.5), (1.35, 3.6), (.95, 5.4))):
        B.cone((x, y, z * s), r * s, r * .35 * s, 2.3 * s, M("hedge2" if i % 2 else "hedge", "#46a04c" if i % 2 else "#2f7a3a", .95), 9)


def flowers(B, rng, x0, y0, x1, y1, n):
    cols = ("#ff5a7a", "#ffd23f", "#ffffff", "#b56bff", "#ff9a3c")
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, .2), (x1 - x0, y1 - y0, .4), M("soil", "#3f7d38", .95))
    for _ in range(n):
        x, y, h = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(.6, 1.1)
        B.box((x, y, h), (.45, .45, .35), M("fl" , rng.choice(cols), .7, .12), rng.uniform(0, 90))


def lamp(B, x, y, h=9.0, light=True):
    B.cone((x, y, 0), .7, .5, .8, gold_d(), 8)
    B.cone((x, y, .8), .2, .16, h - 1.6, M("iron", "#20222e", .4), 8)
    B.cone((x, y, h - .8), .35, .75, .3, gold(), 6)
    B.cone((x, y, h - .5), .55, .7, 1.3, glow("#ffe2a0", 2.0, "lamp"), 6)
    B.cone((x, y, h + .8), .9, .05, .8, gold(), 6)


def bookcase(B, rng, u, w, z0, h, at, axis="x", out=1, depth=1.6, wood=None):
    """Shelves full of books in a wall (same u/at/axis/out meaning as arch_window)."""
    wood = wood or M("wood", "#5a2f1c", .55)
    cols = ("#8c2f2a", "#2e5a4a", "#2f3f7a", "#b98a34", "#5b2a63", "#7a4526", "#d9c9a3", "#1f2a3a", "#a14b2c")
    bx = (lambda a, d, z, sa, sd, sz, m: B.box((a, at + out * d, z) if axis == "x" else (at + out * d, a, z), (sa, sd, sz) if axis == "x" else (sd, sa, sz), m))
    bx(u, .1, z0 + h / 2, w, .2, h, M("wood_d", "#33190f", .7))
    for s in (-1, 1):
        bx(u + s * w / 2, depth / 2, z0 + h / 2, .4, depth, h, wood)
        bx(u + s * w / 2, depth + .05, z0 + h / 2, .16, .12, h, gold())
    n = max(2, round(h / 2.3))
    for i in range(n + 1):
        z = z0 + h * i / n
        bx(u, depth / 2, z, w, depth, .22, wood)
        if i == n:
            break
        a = u - w / 2 + .35
        while a < u + w / 2 - .6:
            t, hh = rng.uniform(.28, .62), rng.uniform(.62, .9) * (h / n - .3)
            if rng.random() < .93:
                c = rng.choice(cols)
                bx(a + t / 2, depth * .5, z + .12 + hh / 2, t * .92, depth * .72, hh, M("bk", c, .7))
                if rng.random() < .4:
                    bx(a + t / 2, depth * .5 + depth * .365, z + .12 + hh * .7, t * .7, .03, .1, gold())
            a += t


def seal(cx, cy, z, R, color=GOLD, points=8, rings=(1.0, .86, .5), em=0.35, name="seal"):
    """A round emblem inlaid in the floor: thin rings + a star."""
    B = Batch(name)
    m = M(name + "_m", color, .3, em, .7) if em < 1 else glow(color, em, name)
    n = 48
    for q in rings:
        for i in range(n):
            a0, a1, r0, r1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, R * q, R * q - R * .035
            poly(B, [(cx + r * math.cos(a), cy + r * math.sin(a), z) for r, a in ((r0, a0), (r0, a1), (r1, a1), (r1, a0))], m)
    for i in range(points):
        a, w = 2 * math.pi * i / points, math.pi / points
        L = R * (.84 if i % 2 == 0 else .62)
        poly(B, [(cx, cy, z), (cx + L * .28 * math.cos(a - w), cy + L * .28 * math.sin(a - w), z), (cx + L * math.cos(a), cy + L * math.sin(a), z),
                 (cx + L * .28 * math.cos(a + w), cy + L * .28 * math.sin(a + w), z)], m)
    return B.build(shadows=False)
