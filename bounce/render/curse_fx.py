"""Curse effects kit (Blender side), built for "Every Child Is Born With a Curse". plan.json beats carry an "fx" list
(plan_story.add_fx turns "wN" times into seconds); every item is drawn per frame by update(). Kinds:

    eyes    who, color                          glowing eyes on top of the face
    marks   who, color, parts=["arms","cheek"]  glowing curse marks (rune strokes) on the skin
    aura    who | pos, color, n, r              dark energy: black smoke balls + glowing shards swirling up
    stream  a, b (who or [x,y,z]), color        glowing beads flowing from a to b (a curse being pulled out)
    orb     path [[t,x,y,z(,scale)]], color, r  a fireball / ball of energy with a trail
    bolt    t, pos [x,y], h                     a lightning bolt (+ a light flash)
    cracks  plane "z"|"y"|"x", c, n, r, t0, dur glowing cracks racing out from a point on a wall / ceiling
    shards  t, pos, color, n                    glass / sparks bursting out and falling
    ring    t, pos, color, r, dur               a shockwave ring on the floor
    chains  who | pos, n, r, h, t0, dur         heavy chains shooting in from all around and holding someone
    rain    freeze                              rain round the camera ("freeze": time it stops in mid-air)
    mob     area [x0,y0,x1,y1], n, face_to [x,y] | yaw, mood idle|laugh|scared|cheer|run, marks, avatars, gap
                                                a big cheap crowd (each person is one object); "dir" for run
    light   keys [[t, level], ...]              dims / flashes every light in the set (linear between keys)
    candle  who | pos, z                        one little floating candle
    swap    t, off, on                          set pieces named off* are replaced by on* at t (water -> stone)
Every kind also takes "show" / "hide" times.
"""
import math
import os
import random

import bpy
from mathutils import Vector, Matrix

import sets as S

ITEMS = []
_M = {}
MOB = ["ben", "zoe", "theo", "nora", "kai", "lily", "milo", "ivy", "dex", "rosa", "tess", "skye", "remy", "mia"]


def em(color, strength=6.0, alpha=1.0):
    k = (color, strength, alpha)
    if k not in _M:
        _M[k] = S.emit_mat("fx_%s" % color.strip("#"), color, strength, alpha)
    return _M[k]


def flat(color, rough=0.9):
    k = ("flat", color)
    if k not in _M:
        _M[k] = S.mat("fxm_%s" % color.strip("#"), color, rough)
        _M[k]["no_haze"] = True
    return _M[k]


_MESH = {}


def ball(mat, smooth=True):
    if "ball" not in _MESH:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        o = bpy.context.object
        _MESH["ball"] = o.data
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(None)
        bpy.data.objects.remove(o)
    return _inst(_MESH["ball"], mat)


def cube(mat):
    if "cube" not in _MESH:
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.data.materials.append(None)
        _MESH["cube"] = o.data
        bpy.data.objects.remove(o)
    return _inst(_MESH["cube"], mat)


def _inst(me, mat):
    ob = bpy.data.objects.new("fx", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.material_slots[0].link = "OBJECT"
    ob.material_slots[0].material = mat
    ob.visible_shadow = False
    ob.hide_render = True
    return ob


def seg_box(ob, a, b, w):
    """Stretch a unit cube between two points."""
    a, b = Vector(a), Vector(b)
    d = b - a
    ob.location = (a + b) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("X", "Z")
    ob.scale = (d.length, w, w)


def _bb(ob):
    vs = [Vector(c) for c in ob.bound_box]
    return Vector([min(v[i] for v in vs) for i in range(3)]), Vector([max(v[i] for v in vs) for i in range(3)])


def _uv_point(ob, u, v):
    """Point on a head mesh (object space) whose texture coordinate is (u, v), front faces only."""
    me = ob.data
    uvl = me.uv_layers[0].data
    best = None
    for p in me.polygons:
        if p.normal.y < 0.1:
            continue
        L = list(p.loop_indices)
        for k in range(1, len(L) - 1):
            tri = (L[0], L[k], L[k + 1])
            (x0, y0), (x1, y1), (x2, y2) = [uvl[i].uv for i in tri]
            d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(d) < 1e-9:
                continue
            a = ((y1 - y2) * (u - x2) + (x2 - x1) * (v - y2)) / d
            b = ((y2 - y0) * (u - x2) + (x0 - x2) * (v - y2)) / d
            c = 1 - a - b
            if min(a, b, c) > -0.02:
                q = [me.vertices[me.loops[i].vertex_index].co for i in tri]
                pt = q[0] * a + q[1] * b + q[2] * c
                if best is None or pt.y > best.y:
                    best = pt
    return best


# ------------------------------------------------------------------ builders

def _eyes(it, rigs):
    head = rigs[it["who"]]["parts"]["Head"]
    lo, hi = _bb(head)
    c = it.get("color", "#a855f7")
    obs = []
    for u in (0.3375, 0.6635):
        p = _uv_point(head, u, 1 - 0.47) or Vector(((u - 0.5) * 1.0, hi.y, (lo.z + hi.z) / 2))
        for (r, m, dy) in ((0.165, em(c, it.get("strength", 6.0)), 0.02), (0.085, em("#ffffff", it.get("strength", 6.0) * 0.8), 0.06)):
            o = ball(m)
            o.parent = head
            o.location = (p.x, p.y + dy, p.z)
            o.scale = (r * 0.72, 0.05, r * 1.25)
            obs.append(o)
    it["obs"] = obs


def _marks(it, rigs):
    rig = rigs[it["who"]]
    c = em(it.get("color", "#c084fc"), it.get("strength", 3.8))
    parts = it.get("parts", ["arms", "cheek"])
    obs = []

    def stroke(par, x, y, z, w, h, rot=0.0):
        o = cube(c)
        o.parent = par
        o.location = (x, y, z)
        o.rotation_euler = (0, math.radians(rot), 0)
        o.scale = (w, 0.05, h)
        obs.append(o)
    arms = {"arms": ["Left Arm", "Right Arm"], "left": ["Left Arm"], "right": ["Right Arm"]}
    for key, names in arms.items():
        if key not in parts:
            continue
        for n in names:
            a = rig["parts"][n]
            lo, hi = _bb(a)
            cx, y, z = (lo.x + hi.x) / 2, hi.y + 0.03, lo.z + (hi.z - lo.z) * 0.32
            for (dx, dz, w, h, r) in ((0, 0.42, 0.09, 0.5, 0), (-0.17, 0.2, 0.08, 0.42, 38), (0.17, 0.2, 0.08, 0.42, -38),
                                      (0, -0.12, 0.09, 0.3, 0), (0, -0.36, 0.42, 0.08, 0)):
                stroke(a, cx + dx, y, z + dz, w, h, r)
            for sx, x in ((-1, lo.x - 0.03), (1, hi.x + 0.03)):       # outside face, seen from the side
                o = cube(c)
                o.parent = a
                o.location = (x, 0, z + 0.1)
                o.scale = (0.05, 0.12, 0.8)
                obs.append(o)
    if "cheek" in parts:
        h = rig["parts"]["Head"]
        for (u, v, r) in ((0.2, 0.62, 25), (0.26, 0.70, 25)):
            p = _uv_point(h, u, 1 - v)
            if p is not None:
                stroke(h, p.x, p.y + 0.03, p.z, 0.07, 0.24, r)
    it["obs"] = obs


def _aura(it, rigs):
    rng = random.Random(it.get("seed", 5))
    c = it.get("color", "#a855f7")
    n = it.get("n", 26)
    P = []
    for k in range(n):
        dark = k % 5 < 2
        o = ball(em("#0d0518", 1.0, 0.5)) if dark else cube(em(c, 7.0))
        P.append((o, dark, rng.random(), rng.uniform(0, 6.283), rng.uniform(0.7, 1.25), rng.uniform(0.5, 1.0),
                  rng.uniform(0.7, 1.3)))
    it["P"] = P
    it["obs"] = [p[0] for p in P]


def _stream(it, rigs):
    c = it.get("color", "#a855f7")
    it["P"] = [(ball(em(c, 4.0)) if k % 4 else ball(em("#ffffff", 8.0)), k / it.get("n", 22)) for k in range(it.get("n", 22))]
    it["obs"] = [p[0] for p in it["P"]]


def _orb(it, rigs):
    c = it.get("color", "#a855f7")
    it["core"] = ball(em("#ffffff", 9.0))
    it["shell"] = ball(em(c, 7.0, 0.55))
    it["trail"] = [ball(em(c, 6.0)) for _ in range(it.get("trail_n", 9))]
    it["obs"] = [it["core"], it["shell"]] + it["trail"]


def _bolt(it, rigs):
    rng = random.Random(int(it["t"] * 100) + 3)
    x, y = it["pos"][:2]
    h = it.get("h", 90.0)
    m = em("#e9d5ff", 16.0)
    pts = [(x, y, it.get("z", 0.0))]
    n = 11
    for k in range(1, n + 1):
        pts.append((x + rng.uniform(-1, 1) * h * 0.05 * (1 + k * 0.12), y, it.get("z", 0.0) + h * k / n))
    obs = []
    for a, b in zip(pts, pts[1:]):
        o = cube(m)
        seg_box(o, a, b, it.get("w", h * 0.008))
        obs.append(o)
        if rng.random() < 0.45:
            o = cube(m)
            s = rng.choice((-1, 1))
            seg_box(o, b, (b[0] + s * h * rng.uniform(0.06, 0.14), b[1], b[2] - h * rng.uniform(0.05, 0.12)), it.get("w", h * 0.008) * 0.5)
            obs.append(o)
    it["obs"] = obs


def _cracks(it, rigs):
    rng = random.Random(it.get("seed", 9))
    m = em(it.get("color", "#b45cff"), it.get("strength", 8.0))
    c, R, w = it["c"], it.get("r", 12.0), it.get("w", 0.16)
    segs = []

    def to3(u, v):
        if it.get("plane", "z") == "z":
            return (c[0] + u, c[1] + v, c[2])
        if it["plane"] == "y":
            return (c[0] + u, c[1], c[2] + v)
        return (c[0], c[1] + u, c[2] + v)

    def grow(u, v, a, d, depth):
        L = R * rng.uniform(0.10, 0.2)
        while d < R:
            a += rng.uniform(-0.55, 0.55)
            u2, v2 = u + math.cos(a) * L, v + math.sin(a) * L
            segs.append((d / R, to3(u, v), to3(u2, v2), w * (1.15 - d / R) * (0.6 if depth else 1)))
            u, v, d = u2, v2, d + L
            if depth < 2 and rng.random() < 0.33:
                grow(u, v, a + rng.choice((-1, 1)) * rng.uniform(0.5, 1.0), d, depth + 1)
    n = it.get("n", 7)
    for k in range(n):
        grow(0, 0, 2 * math.pi * k / n + rng.uniform(-0.3, 0.3), 0.0, 0)
    P = []
    for (u, a, b, ww) in segs:
        o = cube(m)
        seg_box(o, a, b, ww)
        P.append((o, u))
    it["P"] = P
    it["obs"] = [p[0] for p in P]


def _shards(it, rigs):
    rng = random.Random(it.get("seed", 2) + int(it["t"] * 10))
    m = em(it.get("color", "#fff1c4"), it.get("strength", 6.0))
    P = []
    for k in range(it.get("n", 26)):
        a, s = rng.uniform(0, 6.283), rng.uniform(2.5, 9.0) * it.get("speed", 1.0)
        P.append((cube(m), Vector((math.cos(a) * s, math.sin(a) * s, rng.uniform(-1, 6.5))), rng.uniform(0.06, 0.2) * it.get("size", 1.0), rng.uniform(4, 14)))
    it["P"] = P
    it["obs"] = [p[0] for p in P]


def _ring(it, rigs):
    m = em(it.get("color", "#b45cff"), 7.0)
    obs = []
    for k in range(40):
        obs.append(cube(m))
    it["obs"] = obs


def _link_mesh():
    if "link" not in _MESH:
        bpy.ops.mesh.primitive_torus_add(major_segments=14, minor_segments=6, major_radius=0.42, minor_radius=0.13)
        o = bpy.context.object
        o.scale = (1.35, 0.8, 1.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(None)
        _MESH["link"] = o.data
        bpy.data.objects.remove(o)
    return _MESH["link"]


def chain_links(a, b, mat, size=1.0):
    """Static chain from a to b -> objects with their 0..1 position."""
    a, b = Vector(a), Vector(b)
    d = b - a
    step = 0.86 * size
    n = max(2, int(d.length / step))
    q = d.to_track_quat("X", "Z")
    out = []
    for k in range(n):
        u = (k + 0.5) / n
        o = _inst(_link_mesh(), mat)
        p = a + d * u
        o.location = (p.x, p.y, p.z - 0.05 * d.length * 4 * u * (1 - u) * 0.5)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = q @ Matrix.Rotation(math.radians(90 * (k % 2)), 3, "X").to_quaternion()
        o.scale = (size, size, size)
        out.append((o, u))
    return out


def _chains(it, rigs):
    rng = random.Random(it.get("seed", 4))
    m = S.mat("fx_chain", it.get("color", "#3a3550"), 0.35)
    m["no_haze"] = True
    x, y, z = (list(it["pos"]) + [0.0])[:3]
    R, n = it.get("r", 14.0), it.get("n", 10)
    s = it.get("size", 1.0)
    P = []
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.15, 0.15)
        if it.get("back_only") and math.sin(a) > 0.35:
            continue
        h = it.get("h", 9.0) * rng.uniform(0.25, 1.1)
        end = (x + math.cos(a) * 0.9 * s, y + math.sin(a) * 0.7 * s, z + rng.uniform(1.8, 4.4) * s)
        delay = rng.uniform(0, 0.35)
        for o, u in chain_links((x + math.cos(a) * R, y + math.sin(a) * R, h), end, m, it.get("link", 1.0)):
            P.append((o, delay + u * 0.65))
    it["P"] = P
    it["obs"] = [p[0] for p in P]


RAIN_H, RAIN_W = 26.0, 44.0


def _rain(it, rigs):
    rng = random.Random(8)
    vs, fs = [], []
    n = it.get("n", 520)
    for k in range(n):
        x, y = rng.uniform(-RAIN_W / 2, RAIN_W / 2), rng.uniform(-RAIN_W / 2, RAIN_W / 2)
        z = rng.uniform(0, RAIN_H)
        L, w = rng.uniform(0.7, 1.5), 0.022
        for zz in (z, z - RAIN_H):
            for (dx, dy) in ((w, 0), (0, w)):
                o = len(vs)
                vs += [(x - dx, y - dy, zz), (x + dx, y + dy, zz), (x + dx + 0.06, y + dy, zz + L), (x - dx + 0.06, y - dy, zz + L)]
                fs.append((o, o + 1, o + 2, o + 3))
    me = bpy.data.meshes.new("rain")
    me.from_pydata(vs, [], fs)
    me.materials.append(em("#b9b4ff", 1.1, 0.42))
    ob = bpy.data.objects.new("rain", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    it["obs"] = [ob]


def _template(av, pose, marks, face=None):
    """One person -> one joined mesh (posed), plus an optional glowing-marks mesh."""
    import rbx_import
    key = (av, pose, marks, face)
    if key in _MESH:
        return _MESH[key]
    rig = rbx_import.import_avatar(os.path.join(S.ROOT, "assets", "avatars_classic", av), "mob_" + av + pose)
    if face:
        import raven_kit
        for sl in rig["parts"]["Head"].material_slots:
            sl.material = sl.material.copy()
        raven_kit.face_swap(rig, face)
    J = rig["joints"]
    sw = dict(down=(4, -4, 0), up=(165, 165, 14), one=(8, 150, 0), point=(5, 88, 0), step=(-30, 30, 0), scared=(120, 120, -18))[pose]
    # limb euler order in this engine is XZY: swing about X (positive = forward / up)
    for part, a, side in (("Left Arm", sw[0], -1), ("Right Arm", sw[1], 1)):
        if part in J:
            J[part].rotation_euler = (math.radians(a), math.radians(side * sw[2]), 0)
    if pose == "step":
        J["Left Leg"].rotation_euler = (math.radians(32), 0, 0)
        J["Right Leg"].rotation_euler = (math.radians(-32), 0, 0)
    bpy.context.view_layer.update()

    def join(obs, name):
        vs, fs, mats, midx, uvs = [], [], [], [], []
        for o in obs:
            me, M = o.data, o.matrix_world
            base = len(vs)
            vs += [M @ v.co for v in me.vertices]
            mm = [s.material for s in o.material_slots]
            ul = me.uv_layers[0].data if me.uv_layers else None
            for p in me.polygons:
                fs.append([base + i for i in p.vertices])
                mt = mm[p.material_index] if mm else None
                if mt not in mats:
                    mats.append(mt)
                midx.append(mats.index(mt))
                uvs += [tuple(ul[i].uv) if ul else (0, 0) for i in p.loop_indices]
        nm = bpy.data.meshes.new(name)
        nm.from_pydata(vs, [], fs)
        for mt in mats:
            nm.materials.append(mt)
        nm.polygons.foreach_set("material_index", midx)
        u = nm.uv_layers.new(name="UVMap")
        u.data.foreach_set("uv", [c for q in uvs for c in q])
        nm.update()
        return nm
    meshes = [o for o in rig["collection"].objects if o.type == "MESH"]
    me = join(meshes, "mob_" + av)
    mk = None
    if marks:
        it = dict(who="x", color=marks, parts=["arms", "cheek"])
        _marks(it, {"x": rig})
        bpy.context.view_layer.update()
        mk = join(it["obs"], "mobmarks_" + av)
        for o in it["obs"]:
            bpy.data.objects.remove(o)
    for o in list(rig["collection"].objects):
        bpy.data.objects.remove(o)
    _MESH[key] = (me, mk)
    return _MESH[key]


def _mob(it, rigs):
    rng = random.Random(it.get("seed", 21))
    x0, y0, x1, y1 = it.get("area", (0, 0, 1, 1))
    n, gap = it.get("n", 24), it.get("gap", 2.7)
    av = it.get("avatars") or MOB
    mood = it.get("mood", "idle")
    poses = dict(idle=["down"], laugh=["down", "point", "down", "one"], scared=["scared", "down"], cheer=["up", "one", "up"],
                 run=["step"], float=["up", "scared"])[mood]
    faces = dict(idle=[None], laugh=["joy", "grin"], scared=["terror", "shock"], cheer=["joy", "happy"], run=["terror", "scream"],
                 float=["shock", "terror"])[mood]
    faces = [it["face"]] if it.get("face") else faces
    cells = []
    nx, ny = max(1, int((x1 - x0) / gap)), max(1, int((y1 - y0) / gap))
    for i in range(nx):
        for j in range(ny):
            cells.append((x0 + (i + 0.5) * (x1 - x0) / nx + rng.uniform(-0.3, 0.3), y0 + (j + 0.5) * (y1 - y0) / ny + rng.uniform(-0.3, 0.3)))
    rng.shuffle(cells)
    if it.get("spots"):                          # exact places instead of an area: [[x, y], ...]
        cells = [tuple(q) for q in it["spots"]]
        n = len(cells)
    P, obs = [], []
    for (x, y) in cells[:n]:
        a = rng.choice(av)
        me, mk = _template(a, rng.choice(poses), it.get("marks"), rng.choice(faces))
        if "face_to" in it:
            fx, fy = it["face_to"]
            yaw = math.atan2(-(fx - x), fy - y)
        else:
            yaw = math.radians(it.get("yaw", 0.0))
        yaw += math.radians(rng.uniform(-14, 14))
        o = bpy.data.objects.new("mob", me)
        bpy.context.scene.collection.objects.link(o)
        kids = [o]
        if mk:
            k = bpy.data.objects.new("mobmarks", mk)
            bpy.context.scene.collection.objects.link(k)
            k.parent = o
            kids.append(k)
        o.rotation_euler = (0, 0, yaw)
        s = rng.uniform(0.95, 1.05) * it.get("scale", 1.0)
        o.scale = (s, s, s)
        P.append((o, x, y, yaw, rng.uniform(0, 6.283), rng.uniform(0.85, 1.2), kids[1:] and kids[1]))
        obs += kids
        if BLOB:
            b = blob()
            b.parent = o
            b.location = (0, 0, 0.05)
            obs.append(b)
    it["P"], it["obs"] = P, obs


def _light(it, rigs):
    it["L"] = [(l, l.energy) for l in bpy.data.lights]
    it["W"] = []
    w = bpy.context.scene.world
    if w and w.use_nodes:
        it["W"] = [(n.inputs["Strength"], n.inputs["Strength"].default_value) for n in w.node_tree.nodes if n.type == "BACKGROUND"]
    it["E"] = []
    for m in bpy.data.materials:
        if m.name.startswith("rk_lamp") and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "EMISSION" and n.inputs["Strength"].default_value > 0 and "Mix" not in n.name:
                    it["E"].append((n.inputs["Strength"], n.inputs["Strength"].default_value))
    it["obs"] = []


def _swap(it, rigs):
    """At time t, set pieces whose object name starts with "off" vanish and those starting with "on" appear."""
    it["A"] = [o for o in bpy.data.objects if o.name.startswith(it["off"])]
    it["B"] = [o for o in bpy.data.objects if o.name.startswith(it["on"])]
    it["obs"] = []


def _candle(it, rigs):
    m = S.mat("fx_wax", "#efe6d2", 0.6)
    o1, o2, o3 = cube(m), ball(em("#ffb43a", 9.0)), ball(em("#ff7a1a", 3.0, 0.35))
    o1.scale, o2.scale, o3.scale = (0.24, 0.24, 0.8), (0.12, 0.12, 0.24), (0.32, 0.32, 0.45)
    it["obs"] = [o1, o2, o3]


# soft contact shadows (render quality "lite" turns the real, slow shadows off)
BLOB = False


def blob():
    if "blob" not in _MESH:
        me = bpy.data.meshes.new("blob")
        n, vs, fs = 20, [(0, 0, 0)], []
        for r in (0.55, 1.0):
            vs += [(1.75 * r * math.cos(2 * math.pi * k / n), 1.25 * r * math.sin(2 * math.pi * k / n), 0) for k in range(n)]
        for k in range(n):
            k2 = (k + 1) % n
            fs.append((0, 1 + k, 1 + k2))
            fs.append((1 + k, 1 + n + k, 1 + n + k2, 1 + k2))
        me.from_pydata(vs, [], fs)
        ca = me.color_attributes.new("a", "FLOAT_COLOR", "POINT")
        for i in range(len(vs)):
            v = 1.0 if i <= n else 0.0
            ca.data[i].color = (v, v, v, 1)
        m = bpy.data.materials.new("blob")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, tr = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfTransparent")
        e, mix = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
        at, mul = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMath")
        at.attribute_name = "a"
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 0.6
        e.inputs["Color"].default_value = (0.004, 0.002, 0.012, 1)
        nt.links.new(at.outputs["Fac"], mul.inputs[0])
        nt.links.new(mul.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(e.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
        m["no_haze"] = True
        me.materials.append(m)
        _MESH["blob"] = me
    o = bpy.data.objects.new("blob", _MESH["blob"])
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False
    return o


BLOBS = {}
BUILD = dict(eyes=_eyes, marks=_marks, aura=_aura, stream=_stream, orb=_orb, bolt=_bolt, cracks=_cracks, shards=_shards,
             ring=_ring, chains=_chains, rain=_rain, mob=_mob, light=_light, swap=_swap, candle=_candle)


def build(data, rigs, lite=False):
    global BLOB
    BLOB = lite
    if lite:
        for n in rigs:
            BLOBS[n] = blob()
    for it in data.get("fx") or []:
        it = dict(it)
        BUILD[it["kind"]](it, rigs)
        ITEMS.append(it)


# ------------------------------------------------------------------ per frame

def _lerp(keys, t):
    if t <= keys[0][0]:
        return list(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]
    return list(keys[-1][1:])


def _where(w, fr, h=3.0):
    if isinstance(w, str):
        st = fr["actors"].get(w)
        return Vector(st["loc"]) + Vector((0, 0, h))
    return Vector(w)


def update(t, fr, cam):
    for n, b in BLOBS.items():
        st = fr["actors"].get(n)
        z = st["loc"][2]
        b.hide_render = not st.get("vis", True) or z < -0.4 or z > 9
        k = max(0.35, 1 - max(0, z) * 0.07)
        b.location = (st["loc"][0], st["loc"][1], 0.05)
        b.scale = (k, k, 1)
        b.rotation_euler = (0, 0, st["yaw"])
    for it in ITEMS:
        on = it.get("show", 0.0) <= t + 1e-4 and t < it.get("hide", 1e9)
        k = it["kind"]
        if "who" in it and k in ("eyes", "marks", "aura", "candle"):
            on = on and fr["actors"][it["who"]].get("vis", True)
        if k == "eyes" and on:
            u = min(1.0, (t - it.get("show", 0.0)) / 0.25) if it.get("show", 0) > 0 else 1.0
            for j, o in enumerate(it["obs"]):
                r = (0.165 if j % 2 == 0 else 0.085) * (0.2 + 0.8 * u) * (1 + 0.06 * math.sin(t * 17))
                o.scale = (r * 0.72, 0.05, r * 1.25)
        if k == "aura" and on:
            c = _where(it.get("who") or it["pos"], fr, 0.0)
            R, g = it.get("r", 1.7), min(1.0, (t - it.get("show", 0.0)) / 0.5 + 0.15)
            for (o, dark, ph, a, rr, sz, sp) in it["P"]:
                u = (t * 0.55 * sp + ph) % 1.0
                ang = a + t * 2.2 * sp
                r = R * rr * (1.05 - 0.45 * u) * g
                o.location = c + Vector((math.cos(ang) * r, math.sin(ang) * r, u * it.get("h", 7.0)))
                s = sz * math.sin(math.pi * min(1, u * 1.1 + 0.05)) * g
                if dark:
                    o.scale = (s * 0.5, s * 0.5, s * 0.62)
                    d2 = Vector(cam["pos"]) - c       # the smoke stays behind the person: it never covers a face
                    d2.z = 0
                    if d2.length > 0.1:
                        d2.normalize()
                        off = o.location - c
                        o.location -= d2 * max(0.0, 2 * off.dot(d2)) + d2 * 0.7
                else:
                    o.scale = (0.07 * s, 0.07 * s, 0.6 * s)
                    o.rotation_euler = (ang * 0.7, ang, 0)
        elif k == "stream" and on:
            a, b = _where(it["a"], fr), _where(it["b"], fr)
            d = b - a
            side = Vector((-d.y, d.x, 0)).normalized() if d.length > 0.1 else Vector((1, 0, 0))
            for (o, ph) in it["P"]:
                u = (t * it.get("speed", 1.3) + ph) % 1.0
                w = math.sin(math.pi * u)
                o.location = a + d * u + Vector((0, 0, 1.4 * w)) + side * (0.55 * w * math.sin(9 * u + ph * 40 + t * 6))
                s = 0.10 + 0.13 * w
                o.scale = (s, s, s)
        elif k == "orb" and on:
            p = _lerp(it["path"], t)
            s = (p[3] if len(p) > 3 else 1.0) * it.get("r", 0.6)
            pu = 1 + 0.10 * math.sin(t * 23)
            it["core"].location = it["shell"].location = p[:3]
            it["core"].scale = (s * 0.62,) * 3
            it["shell"].scale = (s * 1.15 * pu,) * 3
            for j, o in enumerate(it["trail"]):
                q = _lerp(it["path"], max(it["path"][0][0], t - 0.035 * (j + 1)))
                w = 0.35 * s
                o.location = (q[0] + w * math.sin(t * 19 + j * 2.1), q[1] + w * math.cos(t * 17 + j * 1.7), q[2] + w * math.sin(t * 13 + j * 2.9) + 0.05 * j * s)
                o.scale = (s * 0.55 * (1 - j / (len(it["trail"]) + 1)),) * 3
        elif k == "bolt":
            on = 0 <= t - it["t"] < 0.09 or 0.13 <= t - it["t"] < 0.24
        elif k == "cracks":
            u = (t - it.get("t0", 0.0)) / max(0.01, it.get("dur", 1.0))
            for o, q in it["P"]:
                o.hide_render = not (on and q <= u)
            continue
        elif k == "shards":
            u = t - it["t"]
            on = 0 <= u < 1.1
            if on:
                for (o, v, s, sp) in it["P"]:
                    p = Vector(it["pos"]) + v * u + Vector((0, 0, -13 * u * u))
                    p.z = max(0.08, p.z)
                    o.location = p
                    o.rotation_euler = (sp * u, sp * 0.7 * u, sp * 1.3 * u)
                    o.scale = (s * (1.15 - u), s * 0.4, s * 1.8 * (1.15 - u))
        elif k == "ring":
            u = (t - it["t"]) / it.get("dur", 0.6)
            on = 0 <= u < 1
            if on:
                R = it.get("r", 12.0) * (1 - (1 - u) ** 2)
                n = len(it["obs"])
                for j, o in enumerate(it["obs"]):
                    a = 2 * math.pi * j / n
                    o.location = Vector(it["pos"]) + Vector((R * math.cos(a), R * math.sin(a), 0.25))
                    o.rotation_euler = (0, 0, a + math.pi / 2)
                    o.scale = (2 * math.pi * R / n * 1.05, 0.35 * (1 - u) + 0.03, 0.5 * (1 - u) + 0.02)
        elif k == "chains":
            u = (t - it.get("t0", 0.0)) / max(0.01, it.get("dur", 0.01)) if it.get("dur") else 9
            for o, q in it["P"]:
                o.hide_render = not (on and q <= u)
            continue
        elif k == "rain" and on:
            tt = t if t < it.get("freeze", 1e9) else it["freeze"]
            c, tg = Vector(cam["pos"]), Vector(cam["target"])
            f = (tg - c)
            f.z = 0
            f = f.normalized() if f.length > 0.01 else Vector((0, -1, 0))
            p = c + f * 28
            z = max(0.0, c.z - 11)
            it["obs"][0].location = (round(p.x / 6) * 6, round(p.y / 6) * 6, z + RAIN_H - (tt * 46.0) % RAIN_H)
        elif k == "mob" and on:
            mood = it.get("mood", "idle")
            t0 = it.get("move_at", 0.0)
            for (o, x, y, yaw, ph, sp, mk) in it["P"]:
                dz = dr = dx = dy = 0.0
                if mood == "idle":
                    dr = 0.05 * math.sin(t * 1.4 * sp + ph)
                    dz = 0.03 * abs(math.sin(t * 1.9 * sp + ph))
                elif mood in ("laugh", "cheer"):
                    dz = (0.22 if mood == "laugh" else 0.7) * abs(math.sin(t * (7.5 if mood == "laugh" else 6) * sp + ph))
                    dr = 0.09 * math.sin(t * 5 * sp + ph)
                elif mood == "scared":
                    dr = 0.05 * math.sin(t * 38 * sp + ph)
                    dx = 0.05 * math.sin(t * 43 * sp + ph)
                elif mood == "float":
                    dz = 0.3 + it.get("h", 6.5) * min(1, max(0, t - t0) / 0.7) * (0.8 + 0.2 * sp) + 0.3 * math.sin(t * 2.2 + ph)
                    dz = 0 if t < t0 else dz
                    dr = 0.5 * math.sin(t * 1.3 + ph)
                elif mood == "run" and t >= t0:
                    d = (t - t0) * it.get("speed", 13.0) * sp
                    if "dir" in it:
                        dx, dy = it["dir"][0] * d, it["dir"][1] * d
                    else:                        # scatter: everyone runs the way they face
                        dx, dy = -math.sin(yaw) * d, math.cos(yaw) * d
                    dz = 0.45 * abs(math.sin(t * 13 * sp + ph))
                    dr = 0.12 * math.sin(t * 13 * sp + ph)
                o.location = (x + dx, y + dy, dz)
                o.rotation_euler = (0.06 * math.sin(t * 13 + ph) if mood == "run" else 0, 0, yaw + dr)
                if mk:
                    mk.hide_render = not (on and it.get("marks_show", 0) <= t < it.get("marks_hide", 1e9))
            for o in it["obs"]:
                if o.name.startswith("mobmarks"):
                    continue
                o.hide_render = False
            continue
        elif k == "light":
            v = _lerp(it["keys"], t)[0]
            for l, e in it["L"]:
                l.energy = e * v
            for s, e in it["W"]:
                s.default_value = e * (0.25 + 0.75 * v if v < 1 else 1 + 0.35 * (v - 1))
            for s, e in it["E"]:
                s.default_value = e * max(0.02, min(v, 1.6))
            continue
        elif k == "swap":
            for o in it["A"]:
                o.hide_render = t >= it["t"]
            for o in it["B"]:
                o.hide_render = t < it["t"]
            continue
        elif k == "candle" and on:
            p = _where(it.get("who") or it["pos"], fr, 0.0)
            if "path" in it:
                p = Vector(_lerp(it["path"], t)[:3])
            else:
                yw = fr["actors"][it["who"]]["yaw"] if "who" in it else 0.0
                fw = it.get("fwd", 1.7)
                sd = it.get("side", 0.0)
                p = p + Vector((-math.sin(yw) * fw + math.cos(yw) * sd, math.cos(yw) * fw + math.sin(yw) * sd, it.get("z", 4.3)))
            p.z += 0.18 * math.sin(t * 3.1)
            a, f, g = it["obs"]
            a.location = p
            f.location = p + Vector((0, 0, 0.62))
            g.location = p + Vector((0, 0, 0.66))
            f.scale = (0.12, 0.12, 0.24 * (1 + 0.15 * math.sin(t * 21)))
        for o in it["obs"]:
            o.hide_render = not on
