"""stone_cavern: the secret cave under the Stone (saved set; metadata in stone_cavern.json).

x -17..17, y -20..15, 17 high: dark blue rock, five thick glowing pipes (fire, water, wind, earth, lightning) run
along the back wall and the floor edges into Mayor Goro's giant chair, which stands at (0, -15) (prop built in, seat
"throne", h 2.6). The Stone's root is a PLAN PROP: "stone_root" / "stone_root_cracked" at [0, -16.5, 10.4]... hang
it at z 9.4. Tunnel mouth on the left wall (x 17, y 0..7). Indoor: walls and roof are cutaways.
Built for "everyone has an element" (2026-12-22).
"""
import math

import bpy

import proplib
import sets as S
import sets_school as K
from sets import Batch, plane, mat, cutaway

FIVE = ("#ff7a1a", "#2f9bff", "#8ff0d0", "#d99a45", "#ffd52e")


def tube(name, pts, r, m, sides=10):
    """A round pipe through pts with small ball joints."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def rounded(pts, rad=1.0, n=4):
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        def to(p, q):
            L = math.dist(p, q)
            k = min(rad, L * .45) / L
            return tuple(p[i] + (q[i] - p[i]) * k for i in range(3))
        p0, p1 = to(b, a), to(b, c)
        for i in range(n + 1):
            u = i / n
            out.append(tuple((1 - u) ** 2 * p0[j] + 2 * u * (1 - u) * b[j] + u * u * p1[j] for j in range(3)))
    return out + [pts[-1]]


def build(rng, lk):
    X, Y0, Y1, H = 17.0, -20.0, 24.0, 17.0
    rocks = [mat("sc_rock%d" % i, c, 0.95) for i, c in enumerate(("#59608c", "#4b527c", "#666d9c", "#424970"))]
    plane("sc_floor", -70, -70, 70, 70, 0.0, mat("sc_floor", "#4a5078", 0.75))
    F = Batch("sc_slabs")
    for _ in range(130):
        x, y = rng.uniform(-17, 17), rng.uniform(-19, 22)
        F.cone((x, y, 0), rng.uniform(.8, 2.0), rng.uniform(.7, 1.6), rng.uniform(.03, .09), rng.choice(rocks[:3]), sides=6, rot=rng.random() * 3)
    F.build(shadows=False)

    def rockwall(name, p, n, along):
        B = Batch(name)
        for z in range(0, int(H) + 2, 2):
            u, end = (-18.0, 18.0) if along == "x" else (-21.0, 25.0)
            while u < end:
                w = rng.uniform(2.6, 5)
                out = rng.uniform(.4, 1.7) + (1.2 if z < 2 else 0) + max(0, z - 11) * .22
                c = [p[0], p[1]]
                c[0 if along == "x" else 1] = u + w / 2
                if name == "sc_left" and -1 < u + w / 2 < 8 and z < 9:         # tunnel mouth
                    u += w
                    continue
                cx, cy = c[0] + n[0] * out / 2, c[1] + n[1] * out / 2
                sz = (w * 1.12, out + 1.2, 2.5) if along == "x" else (out + 1.2, w * 1.12, 2.5)
                B.box((cx, cy, z + 1), sz, rng.choice(rocks), yaw=rng.uniform(-7, 7))
                u += w
        cutaway(B.build(), (p[0], p[1], 0), n, margin=2.8)
    rockwall("sc_back", (0, Y0), (0, 1, 0), "x")
    rockwall("sc_front", (0, Y1), (0, -1, 0), "x")
    rockwall("sc_left", (X, 0), (-1, 0, 0), "y")
    rockwall("sc_right", (-X, 0), (1, 0, 0), "y")
    M = Batch("sc_mouth")
    M.box((X + 9, 3.5, 5), (.5, 14, 14), mat("sc_dark", "#0b0e22", 1))
    M.build()
    C = Batch("sc_roof")
    C.box((0, 0, H + 1), (60, 60, 2), rocks[3])
    for _ in range(46):
        x, y = rng.uniform(-16, 16), rng.uniform(-19, 14)
        if math.hypot(x, y + 16) < 5:
            continue
        h = rng.uniform(1, 4)
        for i in range(3):
            C.box((x, y, H - h * (i + .5) / 3), (1.5 - i * .45, 1.5 - i * .45, h / 3 + .05), rng.choice(rocks), yaw=rng.uniform(0, 90))
    cutaway(C.build(), (0, 0, H - 1), (0, 0, -1))
    # floor crystals
    Q = Batch("sc_crystals")
    for x, y in ((-14, -14), (14, -13), (-14.5, 5), (14, 11), (-13, 12), (12.5, -7), (-12.5, -5)):
        for j in range(4):
            Q.cone((x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), 0), rng.uniform(.3, .6), 0, rng.uniform(1.2, 3), S.emit_mat("sc_cry%d" % (j % 2), "#5f7bff" if j % 2 else "#9a6bff", 1.0), sides=5)
    Q.build(shadows=False)
    # the throne and the five pipes
    t = proplib.build("goro_throne")
    t.location = (0, -15.0, 0)
    metal = mat("sc_metal", "#8d93b5", 0.35, spec=0.8)
    joints = Batch("sc_joints")
    for i, c in enumerate(FIVE):
        glow = S.emit_mat("sc_pipe%d" % i, c, 1.3)
        s = -1 if i < 2 else 1
        zz = 1.0 + 1.35 * (i if i < 2 else i - 2)
        zc = 4.0 + 1.1 * i
        side = [(s * (X - 2.6), 13.0, zz), (s * (X - 2.6), Y0 + 2.6 + .2 * i, zz), (s * (4.6 + .9 * (i % 3)), Y0 + 2.6 + .2 * i, zz),
                (s * (4.6 + .9 * (i % 3)), Y0 + 2.6 + .2 * i, zc), (s * 1.0, Y0 + 2.9, zc)]
        tube("sc_pipe%d" % i, rounded(side, 1.4), .4, glow)
        up = [(-1.6 + .8 * i, Y0 + 3.3, 13.5), (-1.6 + .8 * i, Y0 + 3.3, 8.6)]
        tube("sc_pipeup%d" % i, up, .28, glow)
        for y in (-12, -6, 0, 6, 12):
            joints.box((s * (X - 2.6), y, zz), (1.15, .5, 1.15), metal)
        S.point((s * (X - 4.5), (-12, 2, -12, -4, 6)[i], zz + 1.5), c, 420.0, 1.5)
    joints.build()
    S.point((0, -10.5, 9.5), "#8fe0ff", 900.0, 1.5)
    S.point((0, 9.0, 9.0), "#fff0dc", 2600.0, 3.0)                 # soft fill from the camera side: faces read
    S.point((0, -11.0, 2.0), "#b06bff", 300.0, 1.0)
