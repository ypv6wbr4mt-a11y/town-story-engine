"""Element powers (five_elements, 2026-12-22): blocky glowing fire, water, wind, earth, lightning and the black flame.

Plan format (beat "fx", resolved by plan_story.add_fx; anim.Scene.bake turns anchors into per-frame positions):
    {"mode": "aura",   "el": "fire", "on": "renzo.r", "at": "w3", "until": "w9", "size": 1.0}      power round a hand
    {"mode": "stream", "el": "water", "from": "nora.r", "to": [x, y, z] | "goro.chest", ...}       a jet from a to b
    {"mode": "pillar", "el": "wind", "on": [x, y, 0], "h": 9, "size": 1.5}                         a tall column
    {"mode": "orb",    "el": "fire", "path": [["w2", x, y, z], ["w6", x, y, z]], "size": 0.5}      a flying light
    {"mode": "ring",   "els": [five], "on": "suki.chest", "radius": 2.4}                           lights circling
    {"mode": "burst",  "els": [...], "on": [x, y, z], "size": 8}                                   an explosion
    {"mode": "debris", "on": [x, y, z], "size": 6, "color": "#8b8f9c"}                              flying rubble
Anchors: [x, y, z] or "<who>.r" | ".l" (hands) | ".chest" | ".head" | ".feet". Elements: ELS below.
Beat "wear": [{"who": "guard1", "kind": "mask"}, {"who": "mayor", "kind": "beard", "show": "w2"},
              {"who": "mayor", "kind": "eyes", "show": "w1"}]   (eyes = glowing, cycling through the five colours)
    kind "eyes2" = one blue and one red eye ("only": "blue" | "red" = just that one). Every kind takes "hide".
    kind "stone": the person turns to stone from the feet up at "show" (no "show" = a statue from the start) and stands
    dead still, in the pose of that moment; at "hide" they turn back, from the head down. "dur": seconds it takes (0.7).
"""
import math
import random

import bpy
from mathutils import Vector

import sets as S

ELS = {"fire": "#ff7a1a", "water": "#2f9bff", "wind": "#b9ffe6", "earth": "#b98a4e", "lightning": "#ffe23d", "dark": "#7a2cff", "blue": "#2f9bff", "red": "#ff4326", "time": "#ffd24a"}
BOLT = {"lightning": ("#ffe23d", "#fffbd0"), "blue": ("#2f8dff", "#dff1ff"), "red": ("#ff3a1f", "#ffe0d4"), "time": ("#ffc93a", "#fff4cc")}   # crackling energy, any colour
FIVE = ("fire", "water", "wind", "earth", "lightning")
_M, _ME = {}, {}


def _em(color, k=1.35, alpha=1.0):
    key = (color, k, alpha)
    if key not in _M:
        _M[key] = S.emit_mat("fx_" + color.strip("#"), color, k, alpha)
    return _M[key]


def _solid(color, rough=0.8, emit=0.0):
    key = (color, rough, emit, "s")
    if key not in _M:
        _M[key] = S.mat("fxs_" + color.strip("#"), color, rough, emit)
    return _M[key]


def _mesh(kind):
    if kind in _ME:
        return _ME[kind]
    import bmesh
    bm = bmesh.new()
    if kind == "cube":
        bmesh.ops.create_cube(bm, size=1.0)
    elif kind == "ball":
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.5)
    elif kind.startswith("rock"):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.55)
        r = random.Random(kind)
        for v in bm.verts:
            v.co *= r.uniform(0.72, 1.2)
    elif kind == "arc":                                   # a flat tapered crescent, radius 1 (a gust of wind)
        n, rows = 16, []
        for i in range(n + 1):
            u = i / n
            a = u * math.radians(230)
            w = 0.13 * math.sin(math.pi * u) + 0.005
            rows.append([bm.verts.new((math.cos(a) * q, math.sin(a) * q, z)) for q, z in ((1 - w, 0), (1, w), (1 + w, 0), (1, -w))])
        for p, q in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((p[k], q[k], q[(k + 1) % 4], p[(k + 1) % 4]))
    me = bpy.data.meshes.new("fx_" + kind)
    bm.to_mesh(me)
    bm.free()
    if kind in ("ball", "arc"):
        for p in me.polygons:
            p.use_smooth = True
    _ME[kind] = me
    return me


def _ob(kind, mat):
    ob = bpy.data.objects.new("fx", _mesh(kind).copy() if not _mesh(kind).materials else _mesh(kind))
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    bpy.context.scene.collection.objects.link(ob)
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=0)
    return ob


class P:
    """One particle: put() it on the frames it lives, it hides itself on the others."""

    def __init__(self, kind, mat):
        self.o, self.on = _ob(kind, mat), False

    def put(self, f, pos, sc, rot=None):
        if sc is None or (isinstance(sc, (int, float)) and sc < 0.015):
            return self.off(f)
        o = self.o
        o.location = pos
        o.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)
        if rot is not None:
            o.rotation_euler = rot
            o.keyframe_insert("rotation_euler", frame=f)
        if not self.on:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f)
            self.on = True

    def off(self, f):
        if self.on:
            self.o.hide_render = True
            self.o.keyframe_insert("hide_render", frame=f)
            self.on = False


def _light(color, keys, radius=0.6):
    """keys [(frame, pos, watts)]"""
    L = bpy.data.lights.new("fx_light", "POINT")
    L.color = S.hexcol(color)[:3]
    L.shadow_soft_size = radius
    L.use_shadow = False
    ob = bpy.data.objects.new("fx_light", L)
    bpy.context.scene.collection.objects.link(ob)
    L.energy = 0
    L.keyframe_insert("energy", frame=0)
    if not keys:
        return
    L.keyframe_insert("energy", frame=max(0, keys[0][0] - 1))
    for f, pos, w in keys:
        ob.location = pos
        ob.keyframe_insert("location", frame=f)
        L.energy = w
        L.keyframe_insert("energy", frame=f)
    L.energy = 0
    L.keyframe_insert("energy", frame=keys[-1][0] + 1)


def _bolt(a, b, thick, rng, mat, jag=0.12, forks=1):
    """A jagged lightning bolt mesh from a to b (world coordinates)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = max(0.2, d.length)
    n = max(3, min(14, int(L / 0.7)))
    side = d.normalized().orthogonal()
    up = d.normalized().cross(side)
    vs, fs = [], []

    def tube(pts, th):
        for p, q in zip(pts, pts[1:]):
            dd = (q - p).normalized()
            s = dd.orthogonal() * th
            u = dd.cross(s)
            o = len(vs)
            vs.extend([tuple(p + s), tuple(p + u), tuple(p - s), tuple(p - u), tuple(q + s), tuple(q + u), tuple(q - s), tuple(q - u)])
            fs.extend([(o + k, o + (k + 1) % 4, o + 4 + (k + 1) % 4, o + 4 + k) for k in range(4)])
            fs.extend([(o + 3, o + 2, o + 1, o), (o + 4, o + 5, o + 6, o + 7)])
    pts = []
    for i in range(n + 1):
        u = i / n
        w = math.sin(math.pi * u) ** 0.5 * L * jag if 0 < i < n else 0.0
        pts.append(a + d * u + side * rng.uniform(-w, w) + up * rng.uniform(-w, w))
    tube(pts, thick)
    for _ in range(forks):
        i = rng.randrange(1, n)
        p = pts[i]
        q = p + (d.normalized() * 0.5 + side * rng.uniform(-1, 1) + up * rng.uniform(-1, 1)) * L * 0.22
        m = (p + q) / 2 + side * rng.uniform(-.1, .1) * L
        tube([p, m, q], thick * 0.6)
    me = bpy.data.meshes.new("bolt")
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    ob = bpy.data.objects.new("fx_bolt", me)
    ob.visible_shadow = False
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _blink(ob, f0, f1):
    for f, h in ((0, True), (f0, False), (f1, True)):
        ob.hide_render = h
        ob.keyframe_insert("hide_render", frame=f)


def _grow(i, n, fps, a=0.12, b=0.12):
    return min(1.0, (i + 1) / (a * fps)) * min(1.0, (n - i) / (b * fps))


FLAME = {"fire": ("#fff07a", "#ffb02e", "#ff7a1a", "#f03a12"), "dark": ("#050308", "#0b0612", "#6a20ff", "#b04dff")}


def flame(track, f0, fps, size, el, h, rng):
    """Blocky flames: cubes rise from the base and shrink, bright core low, darker tips."""
    n = len(track)
    N = int(26 + 10 * min(3, h)) * (2 if el == "dark" else 1)
    fine = .62 if el == "dark" else 1.0
    life = 0.55 + 0.12 * h
    cols = FLAME[el]
    parts = []
    for k in range(N):
        band = k % 4
        parts.append((P("cube", _em(cols[band], 1.0 if el == "dark" and band < 2 else 1.3)), band, rng.random(), rng.uniform(0, 6.28), rng.uniform(.4, 1)))
    for i, (x, y, z) in enumerate(track):
        g, f = _grow(i, n, fps, .12, .001 if el == "dark" else .12), f0 + i      # the black flame never dies down
        for p, band, ph, a, r in parts:
            u = (i / fps / (life * (1 - .09 * band)) + ph) % 1.0
            top = (0.65, 0.95, 1.25, 1.5)[band] * h
            rad = (0.14, 0.26, 0.4, 0.46)[band] * r * (1 - 0.75 * u) * (1 + .5 * math.sin(3.14 * u))
            s = (0.5, 0.52, 0.46, 0.34)[band] * (fine if band > 1 else (fine + 1) / 2) * (math.sin(math.pi * min(1, u * .8 + .2)) ** .8) * size * g
            fwd = 0.16 * size if el == "dark" and band < 2 else 0
            p.put(f, (x + math.cos(a + u * 2) * rad * size * 1.6, y + math.sin(a + u * 2) * rad * size * 1.6 + fwd,
                      z + (-0.1 + top * u * u ** .2) * size), s, (a + u * 3, u * 4, a))
        if i == n - 1:
            for q in parts:
                q[0].off(f + 1)
    _light(ELS[el], [(f0 + i, (x, y + .8 * size, z + .6 * size), 130 * size * size * _grow(i, n, fps) * (1 + .25 * math.sin(i * 1.9))) for i, (x, y, z) in enumerate(track)])


def aura(track, f0, fps, size, el, h, rng):
    n = len(track)
    if el in FLAME:
        return flame(track, f0, fps, size, el, 1.0 * (h or 1), rng)
    parts = []
    if el == "water":
        parts = [(P("ball", _em(c, 1.15)), r, rng.uniform(0, 6.28), rng.uniform(.6, 1.4), rng.uniform(-1, 1)) for c, r in [("#2f9bff", 0), ("#7fd0ff", .5)] + [(rng.choice(("#2f9bff", "#5cb8ff", "#d6f2ff")), rng.uniform(.7, 1.05)) for _ in range(13)]]
        for i, (x, y, z) in enumerate(track):
            g, t = _grow(i, n, fps) * size, i / fps
            for k, (p, r, a, w, inc) in enumerate(parts):
                th = a + t * 5.5 * w
                if k == 0:
                    p.put(f0 + i, (x, y, z), (g * (.95 + .08 * math.sin(t * 9)), g * (.95 + .08 * math.sin(t * 9 + 2)), g * (.95 + .08 * math.sin(t * 9 + 4))))
                else:
                    p.put(f0 + i, (x + math.cos(th) * r * g, y + math.sin(th) * r * g * .8 + (.25 * g if k == 1 else 0), z + math.sin(th + inc * 3) * r * g * .75), (.45 if k == 1 else .2) * g * (1 + .3 * math.sin(th * 2)))
    elif el == "wind":
        parts = [(P("arc", _em(rng.choice(("#ffffff", "#b9ffe6", "#8ff0d0")), 1.1, .8)), .45 + .13 * k, rng.uniform(0, 6.28), rng.uniform(-.7, .7), rng.uniform(-.7, .7), (1 if k % 3 else -1)) for k in range(7)]
        for i, (x, y, z) in enumerate(track):
            g, t = _grow(i, n, fps) * size, i / fps
            for p, r, a, rx, ry, w in parts:
                p.put(f0 + i, (x, y, z), r * g * 1.15, (rx + .3 * math.sin(t * 3 + a), ry + 1.1, a + t * 13 * w))
    elif el == "earth":
        parts = [(P("rock%d" % (k % 4), _solid(rng.choice(("#8a5f37", "#b98a4e", "#6f6a64", "#9a7446")))), rng.uniform(.5, 1.05), rng.uniform(0, 6.28), rng.uniform(.24, .5), rng.uniform(-.5, .5)) for k in range(12)]
        parts.append((P("ball", _em("#ffc56b", 1.2)), 0, 0, .3, 0))
        for i, (x, y, z) in enumerate(track):
            g, t = _grow(i, n, fps) * size, i / fps
            for p, r, a, s, dz in parts:
                th = a + t * 3.2
                p.put(f0 + i, (x + math.cos(th) * r * g, y + math.sin(th) * r * g, z + (dz + .12 * math.sin(t * 5 + a)) * g), s * g, (th, th * .7, a))
    elif el in BOLT:
        core = P("ball", _em(BOLT[el][1], 1.4))
        for i, c in enumerate(track):
            core.put(f0 + i, c, .34 * size * _grow(i, n, fps) * (1 + .35 * math.sin(i * 2.4)))
        core.off(f0 + n)
        for i in range(0, n, 2):
            for b in range(4):
                v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * rng.uniform(.8, 1.55) * size
                o = _bolt(track[i], Vector(track[i]) + v, .05 * size, rng, _em(BOLT[el][0 if b % 2 else 1], 1.4), .16, 1)
                _blink(o, f0 + i, f0 + min(n, i + 2))
    for q in parts:
        q[0].off(f0 + n)
    k = dict(water=90, wind=50, earth=50).get(el, 170)
    _light(ELS[el], [(f0 + i, (x, y + .7 * size, z), k * size * size * _grow(i, n, fps) * (1 if el not in BOLT else rng.uniform(.5, 1.5))) for i, (x, y, z) in enumerate(track)])


def stream(src, dst, f0, fps, size, el, rng, arc=0.0, hot=False):
    n = len(src)
    if el in BOLT:
        for i in range(0, n, 2):
            for th, c, j in ((.17, BOLT[el][0], .05), (.09, "#ffffff", .06), (.07, BOLT[el][0], .1)):
                _blink(_bolt(src[i], dst[i], th * size, rng, _em(c, 1.5), j, 2), f0 + i, f0 + min(n, i + 2))
        _light(ELS[el], [(f0 + i, dst[i], 500 * size * rng.uniform(.5, 1.4)) for i in range(n)])
        return
    kinds = {"fire": ("cube", FLAME["fire"]), "dark": ("cube", FLAME["dark"]), "water": ("ball", ("#2f9bff", "#5cb8ff", "#d6f2ff")), "wind": ("arc", ("#ffffff", "#b9ffe6")), "earth": ("rock1", None)}
    kind, cols = kinds[el]
    L = (Vector(dst[0]) - Vector(src[0])).length
    N = int((dict(fire=46, dark=46, water=44, wind=12, earth=16)[el]) * min(1.8, max(.7, L / 8)))
    T = max(.22, L / 34)                                                     # seconds from hand to target
    parts = []
    for k in range(N):
        m = _solid(rng.choice(("#8a5f37", "#b98a4e", "#6f6a64"))) if cols is None else _em(cols[k % len(cols)], 1.25, .8 if el == "wind" else 1.0)
        parts.append((P(kind if el != "earth" else "rock%d" % (k % 4), m), k / N, rng.uniform(0, 6.28), rng.random()))
    for i in range(n):
        a, b = Vector(src[i]), Vector(dst[i])
        d = (b - a).normalized()
        s1 = d.orthogonal()
        s2 = d.cross(s1)
        yaw, el_ = math.atan2(d.y, d.x), math.asin(max(-1, min(1, d.z)))
        for p, ph, an, r in parts:
            tt = i / fps / T + ph
            u = tt % 1.0
            if not hot and tt - u < 1.0 and u > i / fps / T:                            # the jet's front has not got here yet
                p.off(f0 + i)
                continue
            spread = (.12 + .5 * u) * size * (r ** .5) * (1.0 if el != "water" else .55)
            pos = a + (b - a) * u + (s1 * math.cos(an + u * 5) + s2 * math.sin(an + u * 5)) * spread + Vector((0, 0, arc * 4 * u * (1 - u)))
            sc = size * dict(fire=.5, dark=.5, water=.34, wind=.75, earth=.6)[el] * (.55 + .8 * u) * (1 - .45 * (u > .9)) * (.6 + .6 * r) * min(1, (n - i) / 3)
            p.put(f0 + i, pos, sc, (0, math.pi / 2 - el_, yaw) if el == "wind" else (an + u * 6, u * 5, an))
    for q in parts:
        q[0].off(f0 + n)
    _light(ELS[el], [(f0 + i, Vector(src[i]) * .3 + Vector(dst[i]) * .7 + Vector((0, 1, 1)), 260 * size) for i in range(n)])


def pillar(track, f0, fps, size, el, h, rng):
    n = len(track)
    if el in FLAME:
        return flame(track, f0, fps, size, el, h / max(.2, size), rng)
    parts = []
    if el in BOLT:
        for i in range(0, n, 2):
            x, y, z = track[i]
            for b in range(3):
                _blink(_bolt((x + rng.uniform(-1, 1) * size, y, z + h), (x + rng.uniform(-.4, .4) * size, y, z), (.16, .09, .07)[b] * size ** .5, rng, _em((BOLT[el][0], "#ffffff", BOLT[el][0])[b], 1.5), .07, 2), f0 + i, f0 + min(n, i + 2))
    elif el == "wind":
        parts = [(P("arc", _em(rng.choice(("#ffffff", "#b9ffe6", "#8ff0d0")), 1.1, .75)), k / 16, rng.uniform(0, 6.28)) for k in range(16)]
    elif el == "water":
        parts = [(P("ball", _em(rng.choice(("#2f9bff", "#2f9bff", "#5cb8ff", "#d6f2ff")), 1.15)), k / 60, k % 3 * 2.09 + rng.uniform(-.2, .2)) for k in range(60)]
    elif el == "earth":
        parts = [(P("rock%d" % (k % 4), _solid(rng.choice(("#8a5f37", "#b98a4e", "#6f6a64", "#9a7446")))), k / 22, rng.uniform(0, 6.28)) for k in range(22)]
    for i, (x, y, z) in enumerate(track):
        t, g = i / fps, _grow(i, n, fps, .3, .15)
        for p, v, a in parts:
            if el == "wind":
                r = size * (.45 + 1.0 * v) * g
                p.put(f0 + i, (x + .2 * math.sin(t * 5 + v * 6), y, z + v * h * g), r, (.12 * math.sin(a + t * 3), .12 * math.cos(a + t * 3), a + t * (15 - 5 * v)))
            elif el == "water":
                u = (v + t * .55) % 1
                th = a + u * 9 + t * 3
                p.put(f0 + i, (x + math.cos(th) * size * .75, y + math.sin(th) * size * .75, z + u * h * g), size * .55 * math.sin(math.pi * min(1, u + .12)) ** .5 * g)
            else:
                u = (v + t * .22) % 1
                th = a + t * 1.6
                p.put(f0 + i, (x + math.cos(th) * size * (.5 + .4 * math.sin(a * 3)), y + math.sin(th) * size * .6, z + u * h * g), size * (.75 - .35 * u) * min(1, 6 * u) * g, (th, a, th * .6))
    for q in parts:
        q[0].off(f0 + n)
    _light(ELS[el], [(f0 + i, (x, y + 2, z + h * .35), 420 * size * _grow(i, n, fps, .3, .15)) for i, (x, y, z) in enumerate(track)])


def orb(track, f0, fps, size, el):
    n = len(track)
    core, halo = P("ball", _em("#ffffff" if el != "dark" else "#050308", 1.2)), P("ball", _em(ELS[el], 1.5, .55))
    tail = [P("ball", _em(ELS[el], 1.4)) for _ in range(6)]
    for i, c in enumerate(track):
        g = _grow(i, n, fps, .08, .06) * size * (1 + .1 * math.sin(i * .9))
        core.put(f0 + i, c, .5 * g)
        halo.put(f0 + i, c, 1.05 * g)
        for k, p in enumerate(tail):
            j = i - 1 - k
            d = math.dist(track[max(0, j)], c)
            p.put(f0 + i, track[max(0, j)], (.55 - .08 * k) * g if j >= 0 and d > .25 * size else 0)
    for p in [core, halo] + tail:
        p.off(f0 + n)
    _light(ELS[el], [(f0 + i, c, 45 * size) for i, c in enumerate(track)])


def ring(track, f0, fps, size, els, radius, tilt=.25, spin=2.6):
    for k, el in enumerate(els):
        a = 2 * math.pi * k / len(els)
        orb([(x + math.cos(a + i / fps * spin) * radius, y + math.sin(a + i / fps * spin) * radius, z + math.sin(a + i / fps * spin) * radius * tilt) for i, (x, y, z) in enumerate(track)], f0, fps, size, el)


def burst(c, f0, fps, size, els, dur, rng, nfr):
    N = 70
    x, y, z = c
    shock = P("ball", _em(ELS["dark"] if tuple(els) == ("dark",) else "#ffffff", 1.2, .28))
    for i in range(int(.3 * fps)):
        shock.put(f0 + i, c, size * (.25 + 1.5 * (i / (.3 * fps)) ** .6) * (1 if i < .22 * fps else .5))
    shock.off(f0 + int(.3 * fps))
    parts = []
    for k in range(N):
        el = els[k % len(els)]
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(.35, .9))).normalized() * rng.uniform(.5, 1.25) * size
        parts.append((P(rng.choice(("cube", "ball")), _em(ELS[el], 1.4)), v, rng.uniform(.25, .75) * size / 8, rng.uniform(0, 6)))
    n = min(int(dur * fps), nfr - f0 + 1)
    for i in range(n):
        u = i / (dur * fps)
        e = 1 - (1 - u) ** 3
        for p, v, s, a in parts:
            p.put(f0 + i, (x + v.x * e, y + v.y * e, max(.2, z + v.z * e - 5 * u * u)), s * (1 - u) ** .7, (a + 7 * u, 5 * u, a))
    for q in parts:
        q[0].off(f0 + n)
    _light("#ffffff", [(f0 + i, (x, y + 2, z), min(4500, 90 * size * size) * (0.15 if tuple(els) == ("dark",) else 1) * (1 - i / n) ** 2) for i in range(n)])


def debris(c, f0, fps, size, color, dur, rng, nfr):
    x, y, z = c
    parts = []
    for k in range(34):
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(.3, .8))).normalized() * rng.uniform(.6, 1.5) * size
        parts.append((P(rng.choice(("cube", "rock0", "rock2")), _solid(color if k % 3 else "#6b4a2b")), v, rng.uniform(.25, .9) * size / 6, rng.uniform(0, 6), rng.uniform(-.5, .5) * size))
    n = min(int(dur * fps), nfr - f0 + 1)
    for i in range(n):
        t = i / fps
        for p, v, s, a, dz in parts:
            zz = z + dz + v.z * 1.9 * t - 15 * t * t
            k = min(1.0, .3 + t) if zz < .2 else 1.0
            p.put(f0 + i, (x + v.x * 1.9 * t * (1 if zz > .2 else .85), y + v.y * 1.9 * t * (1 if zz > .2 else .85), max(.18, zz)), s, (a + 6 * t * (zz > .2), 5 * t * (zz > .2), a))
    for q in parts:
        q[0].off(f0 + n)


def build(fx, fps, nframes):
    for k, e in enumerate(fx or []):
        rng = random.Random(1000 + k)
        f0, tr = e["f0"] + 1, e.get("track") or []
        m, el, sz = e["mode"], e.get("el", "fire"), e.get("size", 1.0)
        if m not in ("burst", "debris") and len(tr) < 2:
            continue
        if m == "aura":
            aura(tr, f0, fps, sz, el, e.get("h"), rng)
        elif m == "stream":
            stream(tr, e["track2"], f0, fps, sz, el, rng, e.get("arc", 0.0), e.get("hot", False))
        elif m == "pillar":
            pillar(tr, f0, fps, sz, el, e.get("h", 8.0), rng)
        elif m == "orb":
            orb(tr, f0, fps, sz, el)
        elif m == "ring":
            ring(tr, f0, fps, sz, e.get("els", FIVE), e.get("radius", 2.4), e.get("tilt", .25), e.get("spin", 2.6))
        elif m == "burst":
            burst(tr[0], f0, fps, sz, e.get("els", FIVE), e.get("dur", 1.2), rng, nframes)
        elif m == "debris":
            debris(tr[0], f0, fps, sz, e.get("color", "#8b8f9c"), e.get("dur", 1.6), rng, nframes)


def freeze(items, frames, fps):
    """Stone people do not move: hold the pose of the moment they turned (called before the poses are keyed)."""
    for w in items or []:
        if w["kind"] != "stone":
            continue
        a = min(len(frames) - 1, int(round((w["show"] + .45 * w.get("dur", .7)) * fps)) if w.get("show") else 0)
        b = int(round(w["hide"] * fps)) if "hide" in w else len(frames)
        src = frames[a or min(8, len(frames) - 1)]["actors"][w["who"]]      # stone from the start: the pose once it has settled
        for i in range(a, min(b, len(frames))):
            st = frames[i]["actors"][w["who"]]
            keep = {k: st[k] for k in ("vis",) if k in st}
            frames[i]["actors"][w["who"]] = dict(src, **keep)


def stone(w, rig, fps):
    """Mix every material of a rig towards grey rock below a height that climbs (or sinks again), with a glowing edge."""
    keys, d = [], w.get("dur", .7)
    lo, hi = -.6, w.get("top", 9.0)
    if w.get("show"):
        keys += [(w["show"], lo), (w["show"] + d, hi)]
    else:
        keys += [(0, hi)]
    if "hide" in w:
        keys += [(w["hide"], hi), (w["hide"] + d, lo)]
    done = set()
    for ob in rig["collection"].objects:
        if ob.type != "MESH":
            continue
        for m in ob.data.materials:
            if not m or not m.use_nodes or m.name in done:
                continue
            done.add(m.name)
            nt = m.node_tree
            N, L = nt.nodes.new, nt.links.new
            bs = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bs:
                continue
            inp = bs.inputs["Base Color"]

            def mth(op, a, b, clamp=False):
                n = N("ShaderNodeMath")
                n.operation, n.use_clamp = op, clamp
                for k, v in enumerate((a, b)):
                    if isinstance(v, (int, float)):
                        n.inputs[k].default_value = v
                    else:
                        L(v, n.inputs[k])
                return n.outputs[0]
            bw = N("ShaderNodeRGBToBW")
            col = N("ShaderNodeRGB")
            if inp.is_linked:
                src = inp.links[0].from_socket
            else:
                col.outputs[0].default_value = inp.default_value
                src = col.outputs[0]
            L(src, bw.inputs[0])
            tc, nz = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 2.6, 8.0
            L(tc.outputs["Object"], nz.inputs["Vector"])
            tone = mth("ADD", mth("ADD", mth("MULTIPLY", mth("POWER", bw.outputs[0], .55), .42), .13), mth("MULTIPLY", mth("SUBTRACT", nz.outputs["Fac"], .5), .34), True)
            grey = N("ShaderNodeCombineColor")
            for k, v in enumerate((.98, 1.0, 1.06)):
                L(mth("MULTIPLY", tone, v), grey.inputs[k])
            geo, sep, h = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValue")
            L(geo.outputs["Position"], sep.inputs[0])
            edge = mth("ADD", sep.outputs["Z"], mth("MULTIPLY", nz.outputs["Fac"], .9))
            fac = mth("MULTIPLY", mth("SUBTRACT", mth("ADD", h.outputs[0], .45), edge), 6.0, True)
            mix = N("ShaderNodeMix")
            mix.data_type = "RGBA"
            L(fac, mix.inputs[0])
            L(src, mix.inputs[6])
            L(grey.outputs[0], mix.inputs[7])
            L(mix.outputs[2], inp)
            glow = mth("SUBTRACT", 1.0, mth("ABSOLUTE", mth("MULTIPLY", mth("SUBTRACT", mth("ADD", h.outputs[0], .45), edge), 3.2), 0), True)
            bs.inputs["Emission Color"].default_value = (.55, .85, 1.0, 1)
            L(mth("MULTIPLY", glow, 1.6 if len(keys) > 1 else 0.0), bs.inputs["Emission Strength"])
            for t, v in keys:
                h.outputs[0].default_value = v
                h.outputs[0].keyframe_insert("default_value", frame=int(round(t * fps)) + 1)
            ac = nt.animation_data.action if nt.animation_data else None
            try:
                fcs = ac.fcurves
            except AttributeError:
                fcs = [c for la in ac.layers for st in la.strips for bg in st.channelbags for c in bg.fcurves]
            for c in fcs:
                for kp in c.keyframe_points:
                    kp.interpolation = "LINEAR"


def wear(items, rigs, fps, nframes):
    """Masks, the old man's beard and glowing eyes: small boxes parented to the head."""
    for w in items or []:
        if w["kind"] == "stone":
            stone(w, rigs[w["who"]], fps)
            continue
        head = rigs[w["who"]]["parts"]["Head"]
        bb = [Vector(c) for c in head.bound_box]
        lo = Vector([min(c[i] for c in bb) for i in range(3)])
        hi = Vector([max(c[i] for c in bb) for i in range(3)])
        cx, zc, W, H, y = (lo.x + hi.x) / 2, (lo.z + hi.z) / 2, hi.x - lo.x, hi.z - lo.z, hi.y
        W = min(W, 1.25)
        f0 = int(round(w.get("show", 0) * fps)) + 1

        def bx(dx, dz, sx, sz, col, dy=0.0, sy=.12, rot=0.0, emit=0.0, bevel=.04):
            o = S.box("wear", (cx + dx, y + dy, zc + dz), (sx, sy, sz), _em(col, emit) if emit else _solid(col, .5), bevel=bevel)
            o.rotation_euler = (0, math.radians(rot), 0)
            o.parent = head
            o.matrix_parent_inverse.identity()
            o.hide_render = f0 > 1
            o.keyframe_insert("hide_render", frame=0)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f0)
            if "hide" in w:
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=int(round(w["hide"] * fps)) + 1)
            return o
        if w["kind"] == "mask":
            bx(0, 0, W * 1.0, H * .92, "#eceff4", .03, .2, bevel=.1)
            for s in (-1, 1):
                bx(s * W * .23, H * .12, W * .27, H * .13, "#0b0d14", .15, .06, rot=s * 14)
                bx(s * W * .23, -H * .16, W * .07, H * .26, "#b91c1c", .15, .05)
            bx(0, H * .53, W * 1.12, H * .2, "#1a1c28", -.45, 1.3)
        elif w["kind"] == "beard":
            for dx, dz, sx, sz in ((0, -H * .48, W * .8, H * .3), (0, -H * .74, W * .6, H * .4), (0, -H * 1.04, W * .36, H * .4)):
                bx(dx, dz, sx, sz, "#f4f4f2", .06, .3, bevel=.1)
            for s in (-1, 1):
                bx(s * W * .2, -H * .17, W * .34, H * .1, "#f4f4f2", .1, .16, rot=-s * 12)
                bx(s * W * .24, H * .28, W * .3, H * .1, "#f4f4f2", .06, .14, rot=s * 14)
                bx(s * W * .5, -H * .15, W * .1, H * .6, "#f4f4f2", -.25, .4)
        elif w["kind"] == "eyes":
            for k, el in enumerate(FIVE):
                obs = [bx(s * W * .2, H * .02, W * .2, H * .16, ELS[el], .05, .1, emit=1.5, bevel=.03) for s in (-1, 1)]
                for f in range(max(1, f0), nframes + 1):
                    on = ((f - f0) // 4) % 5 == k
                    for o in obs:
                        o.hide_render = not on
                        o.keyframe_insert("hide_render", frame=f)
        elif w["kind"] == "eyes2":                       # two glowing eyes in two different colours (blue + red)
            for s_, el in ((-1, "red"), (1, "blue")):
                if w.get("only", el) != el:
                    continue
                bx(s_ * W * .16, H * .045, W * .21, H * .24, ELS[el], .03, .1, emit=1.6, bevel=.045)
                bx(s_ * W * .16, H * .055, W * .075, H * .1, "#ffffff", .1, .06, emit=1.5, bevel=.02)
