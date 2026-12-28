"""Moon kit (moon_race, 2026-12-28): shared pieces for the Moon sets in render/setlib/ (moon_surface, dome_city,
moon_stadium, fan_hall, moon_garage, dome_edge) and for the Moon props in proplib.

    MK.ground(flat, craters, size)          grey, bumpy, cratered Moon ground (real 3D mesh), flat around the stage
    MK.earth(loc, r)                        the Earth hanging in the sky
    MK.dome_shell(cx, cy, r, ...)           a see-through glass dome with glowing ribs (big one you stand inside, or far away)
    MK.city(cx, cy, r, rng, lit)            a whole dome city seen from outside (returns its objects)
    MK.tower(B, W, ...)                     a clean white Moon building with rows of teal windows (lit or dark)
    MK.glass(name, color, a0, a1)           glass: clear in the middle (a0), brighter at the edges (a1)
1 unit = 1 stud, camera on the +y side.
"""
import math
import random

import bpy

import sets as S
import sets_school as K
from sets import Batch, hexcol

CYAN, AMBER, WHITE, RED = "#4fe3ff", "#ffb84d", "#f1f5fb", "#ff3b4e"
_M = {}


def m(name, color, rough=0.6, emit=0.0, spec=0.35):
    if name not in _M:
        _M[name] = S.mat(name, color, rough, emit, spec)
    return _M[name]


def em(name, color, strength=3.0, alpha=1.0):
    if name not in _M:
        _M[name] = S.emit_mat(name, color, strength, alpha)
    return _M[name]


def glass(name, color="#bff3ff", a0=0.05, a1=0.5, strength=1.0):
    """Cheap glass: transparent facing the camera, a glowing tint at grazing angles."""
    if name in _M:
        return _M[name]
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = hexcol(color)
    e.inputs["Strength"].default_value = strength
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = a0, a1
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], mix.inputs[0])
    nt.links.new(t.outputs[0], mix.inputs[1])
    nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        mt.surface_render_method = "BLENDED"
        mt.use_transparency_overlap = False
    except Exception:
        pass
    mt["no_haze"] = True
    _M[name] = mt
    return mt


def ground_mat(name="moon_dust", c1="#a9abb3", c2="#85888f"):
    if name not in _M:
        _M[name] = S._noise_mat(name, c1, c2, scale=9.0, rough=0.95)
    return _M[name]


def _h(x, y, craters, flat, bumps):
    z = 0.0
    r = math.hypot(x, max(0.0, y - 75) if y > 0 else y)          # flat runway toward the camera (+y)
    k = min(1.0, max(0.0, (r - flat) / 30.0))
    for (a, b, c, d) in bumps:
        z += d * math.sin(x * a + c) * math.cos(y * b - c)
    z = (z + 0.6) * k
    for (cx, cy, cr, dep) in craters:
        q = math.hypot(x - cx, y - cy) / cr
        if q < 1.0:
            z += -dep * (1 - q * q) + dep * 0.28 * q ** 6
        elif q < 1.7:
            z += dep * 0.28 * (1 - (q - 1) / 0.7) ** 2
    return z


def ground(flat=30.0, craters=(), size=420.0, n=150, seed=4, amp=1.0):
    rng = random.Random(seed)
    bumps = [(rng.uniform(.02, .09), rng.uniform(.02, .09), rng.uniform(0, 6), rng.uniform(.3, .9) * amp) for _ in range(6)]
    cr = list(craters)
    for _ in range(60):
        a, d, r = rng.uniform(0, 6.28), rng.uniform(flat + 14, size * .9), rng.uniform(3, 15)
        if math.sin(a) * d > -5 and abs(math.cos(a) * d) < 50 + r and math.sin(a) * d < 95 + r:
            continue                                                # none where the camera stands
        cr.append((math.cos(a) * d, math.sin(a) * d, r, r * .28))
    # finer cells near the middle: x = s * |u|^1.5
    ax = [math.copysign(abs(u) ** 1.6 * size, u) for u in [(-1 + 2 * i / n) for i in range(n + 1)]]
    vs = [(x, y, _h(x, y, cr, flat, bumps)) for y in ax for x in ax]
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new("moon_ground")
    me.from_pydata(vs, [], fs)
    me.materials.append(ground_mat())
    for p in me.polygons:
        p.use_smooth = True
    S._link(bpy.data.objects.new("moon_ground", me))
    B = Batch("moon_rocks")                                   # chunky rocks
    rock = [m("moon_rock1", "#7b7e88", .95), m("moon_rock2", "#5f626c", .95)]
    for _ in range(170):
        a, d = rng.uniform(0, 6.28), rng.uniform(flat * .75, flat + 150)
        x, y, s = math.cos(a) * d, math.sin(a) * d, rng.choice((.5, .8, 1.2, 2.2, 3.4)) * rng.uniform(.7, 1.2)
        if (abs(x) < 11 and y > -90) or (8 < x < 30 and -20 < y < 14) or (abs(x) < 40 and 4 < y < 95):      # keep the race lane and the airlock clear
            continue
        if d < flat + 8:
            s = min(s, .8)
        B.box((x, y, _h(x, y, cr, flat, bumps) + s * .25), (s * 1.3, s, s * .9), rng.choice(rock), yaw=rng.uniform(0, 90))
    B.build()


def earth(loc=(70, -300, 150), r=26.0):
    mt = bpy.data.materials.new("earth")
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    out, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    tc, no, no2 = (nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeTexNoise"))
    for q, sc in ((no, 1.9), (no2, 3.4)):
        q.inputs["Scale"].default_value = sc
        q.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], q.inputs["Vector"])

    def ramp(src, stops):
        rp = nt.nodes.new("ShaderNodeValToRGB")
        el = rp.color_ramp.elements
        while len(el) < len(stops):
            el.new(.5)
        for x, (p, c) in zip(el, stops):
            x.position, x.color = p, hexcol(c)
        nt.links.new(src, rp.inputs[0])
        return rp
    land = ramp(no.outputs[0], [(.0, "#0b4fae"), (.52, "#1d78dd"), (.54, "#3f9b4a"), (.66, "#b59a58")])
    cl = ramp(no2.outputs[0], [(.52, "#000000"), (.66, "#ffffff")])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(cl.outputs[0], mx.inputs[0])
    nt.links.new(land.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (1, 1, 1, 1)
    # day side / night side
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    sh = nt.nodes.new("ShaderNodeMapRange")
    sh.inputs["From Min"].default_value, sh.inputs["From Max"].default_value = -.35, .3
    sh.inputs["To Min"].default_value, sh.inputs["To Max"].default_value = .07, 1.05
    nt.links.new(sep.outputs["Z"], sh.inputs["Value"])
    nt.links.new(mx.outputs[2], e.inputs["Color"])
    nt.links.new(sh.outputs[0], e.inputs["Strength"])
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    mt["no_haze"] = True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=loc)
    ob = bpy.context.object
    bpy.ops.object.shade_smooth()
    ob.scale = (r, r, r)
    ob.rotation_euler = (math.radians(20), math.radians(35), 0)
    ob.data.materials.append(mt)
    ob.visible_shadow = False
    return ob


def dome_shell(cx, cy, r, squash=1.0, ribs=14, rings=5, rib=0.5, glow="#7fdcff", strength=0.9, z=0.0, a0=.03, a1=.38, shell=True):
    """Glass dome: curved ribs + rings (thin glowing bars) and the glass itself. Returns the objects."""
    B = Batch("dome_ribs")
    rm = em("dome_rib_%s_%s" % (glow.strip("#"), strength), glow, strength)
    obs = []
    N = 9
    P = lambda a, e: (cx + r * math.cos(e) * math.cos(a), cy + r * math.cos(e) * math.sin(a), z + r * squash * math.sin(e))
    verts, faces = [], []

    def bar(p, q, w):
        d = [q[i] - p[i] for i in range(3)]
        L = math.sqrt(sum(v * v for v in d)) or 1e-6
        d = [v / L for v in d]
        u = (-d[1], d[0], 0) if abs(d[2]) < .99 else (1, 0, 0)
        ul = math.sqrt(sum(v * v for v in u)) or 1
        u = [v / ul * w / 2 for v in u]
        n = [(d[1] * u[2] - d[2] * u[1]), (d[2] * u[0] - d[0] * u[2]), (d[0] * u[1] - d[1] * u[0])]
        o = len(verts)
        for c in (p, q):
            for (su, sn) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                verts.append(tuple(c[i] + su * u[i] + sn * n[i] for i in range(3)))
        faces.extend([(o, o + 1, o + 5, o + 4), (o + 1, o + 2, o + 6, o + 5), (o + 2, o + 3, o + 7, o + 6), (o + 3, o, o + 4, o + 7)])
    for i in range(ribs):
        a = 2 * math.pi * i / ribs + .1
        for j in range(N):
            bar(P(a, math.pi / 2 * j / N), P(a, math.pi / 2 * (j + 1) / N), rib)
    for j in range(1, rings + 1):
        e = math.pi / 2 * j / (rings + 1)
        for i in range(ribs * 2):
            bar(P(2 * math.pi * i / ribs / 2 + .1, e), P(2 * math.pi * (i + 1) / ribs / 2 + .1, e), rib * .7)
    me = bpy.data.meshes.new("dome_ribs")
    me.from_pydata(verts, [], faces)
    me.materials.append(rm)
    ob = S._link(bpy.data.objects.new("dome_ribs", me))
    ob.visible_shadow = False
    obs.append(ob)
    if shell:
        vs, fs, A, E = [], [], 48, 16
        for j in range(E + 1):
            for i in range(A):
                vs.append(P(2 * math.pi * i / A, math.pi / 2 * j / E))
        for j in range(E):
            for i in range(A):
                fs.append((j * A + i, j * A + (i + 1) % A, (j + 1) * A + (i + 1) % A, (j + 1) * A + i))
        me = bpy.data.meshes.new("dome_glass")
        me.from_pydata(vs, [], fs)
        me.materials.append(glass("dome_glass_%s_%s" % (a0, a1), "#9fe6ff", a0, a1, 1.0))
        for p in me.polygons:
            p.use_smooth = True
        ob = S._link(bpy.data.objects.new("dome_glass", me))
        ob.visible_shadow = False
        obs.append(ob)
    return obs


def tower(B, W, x, y, w, d, h, rng, faces=("+y",), lit=True, body=None, share=.7, floor=2.6, col=2.2, cap=True):
    body = body or m("mk_white", "#e8edf5", .45)
    B.box((x, y, h / 2), (w, d, h), body)
    if cap:
        B.box((x, y, h + .35), (w * .86, d * .86, .7), m("mk_cap", "#aeb9ca", .5))
        B.box((x, y, h * .5), (w + .16, d + .16, .35), em("mk_band_on", CYAN, 2.2) if lit else m("mk_band_off", "#5b6779", .5))
    on = [em("mk_win1", "#fff0c0", 1.5), em("mk_win2", "#9deaff", 1.4), em("mk_win3", "#ffd59a", 1.5)]
    off = m("mk_win_off", "#1a2233", .15, spec=.8)
    for f in faces:
        span = w if f[1] == "y" else d
        s = 1 if f[0] == "+" else -1
        nc, nr = max(1, int((span - 1) / col)), max(1, int((h - 3) / floor))
        for r in range(nr):
            for c in range(nc):
                mt = rng.choice(on) if lit and rng.random() < share else off
                o, zc = -span / 2 + .5 + (c + .5) * (span - 1) / nc, 2.6 + r * floor
                if f[1] == "y":
                    W.box((x + o, y + s * (d / 2 + .05), zc), (col * .6, .1, floor * .55), mt)
                else:
                    W.box((x + s * (w / 2 + .05), y + o, zc), (.1, col * .6, floor * .55), mt)


def city(cx, cy, r, rng, lit=True, z=0.0):
    """Dome city from outside: a round base, white towers inside, the glass dome. lit=False: everything dark."""
    B, W = Batch("dc_body"), Batch("dc_win")
    B.cone((cx, cy, z - 1), r * 1.04, r * 1.0, 2.4, m("dc_base", "#c3ccd9", .5), sides=40)
    ring = em("dc_ring_on", CYAN, 3.5) if lit else m("dc_ring_off", "#3b4354", .5)
    B.cone((cx, cy, z + 1.3), r * 1.012, r * 1.012, .5, ring, sides=40)
    k = r / 40.0
    for i in range(46):
        a, d = rng.uniform(0, 6.28), rng.uniform(0, .8) ** .8 * r
        h = max(4, (1 - (d / r) ** 2) * r * rng.uniform(.35, .82))
        w = rng.uniform(4, 8) * k
        T = Batch("t")
        T.parts = B.parts
        Q = Batch("q")
        Q.parts = W.parts
        body = m("dc_white", "#e8edf5", .5) if lit else m("dc_dark", "#3a4150", .7)
        tower(T, Q, cx + math.cos(a) * d, cy + math.sin(a) * d, w, w, h, rng, faces=("+y", "+x", "-x"), lit=lit, body=body,
              floor=3 * k + .8, col=2.4 * k + .6)
    obs = B.build() + W.build(shadows=False)
    obs += dome_shell(cx, cy, r, ribs=16, rings=5, rib=.35 * k + .12, glow="#8fe6ff" if lit else "#33405a",
                      strength=1.1 if lit else .5, z=z + 1.4, a0=.06 if lit else .03, a1=.55 if lit else .25)
    if lit:
        g = S.point((cx, cy + r * .2, z + r * .5), "#a8e8ff", 9000 * k * k, 4)
        obs.append(g)
    return obs


def tree(B, x, y, s=1.0, rng=random):
    """A round, friendly bubble tree in a white planter."""
    B.cone((x, y, 0), 1.5 * s, 1.7 * s, 1.1 * s, m("mk_pot", "#f4f7fb", .5), 14)
    B.box((x, y, 2.4 * s), (.5 * s, .5 * s, 3 * s), m("mk_trunk", "#7a5136", .9))
    for (dx, dy, dz, w) in ((0, 0, 4.8, 3.4), (.9, .3, 4.1, 2.2), (-.9, -.2, 4.2, 2.2), (0, 0, 6.3, 2.2)):
        B.box((x + dx * s, y + dy * s, dz * s), (w * s, w * s, w * .7 * s), m("mk_leaf", "#3fae62", .85), yaw=rng.uniform(0, 40))


def sign(text, loc, size, color=CYAN, yaw=0.0, lit=True, panel="#16223a"):
    x, y, z = loc
    a = math.radians(yaw)
    fx, fy = -math.sin(a), math.cos(a)
    S.box("mk_sign", (x - fx * .15, y - fy * .15, z), (.74 * len(text) * size + size, .25, size * 1.6), m("mk_panel_" + panel.strip("#"), panel, .5),
          yaw=yaw, bevel=.12)
    return K.text(text, (x + fx * .02, y + fy * .02, z), size, color if lit else "#4b5568", rot=(math.radians(90), 0, math.radians(180 + yaw)),
                  emit=4.0 if lit else 0, extrude=.04)
