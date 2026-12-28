"""Ravenwood kit: gothic storm-city pieces for the raven_* sets in render/setlib/ ("Every Child Is Born With a Curse").
Purple street lamps, towers with spires and lit pointed windows, the castle, the statue of the old king, stone rooms
with stained glass and torches. Materials called rk_lamp* dim with the plan's fx "light". 1 unit = 1 stud, camera +y."""
import math
import os
import random

import bpy

import neon_kit as N
import sets as S
import sets_school as K
from sets import Batch, cutaway, plane

PURPLE, AMBER, BLUE, RED, WHITE = "#a855f7", "#ffb45a", "#5ab8ff", "#ff3355", "#efe7ff"
m = N.m


def lamp_mat(color, strength):
    return N.em("rk_lamp_" + color.strip("#"), color, strength)


def ground(name="rk_ground", tint="#2a2840"):
    g = S.tex_mat(name, "asphalt", tile=14.0, tint=tint, tint_mix=0.8, bright=0.95, rough=0.34, normal=0.5)
    plane(name, -700, -700, 700, 700, 0.0, g)


def spire(B, x, y, z, r, h, mt, sides=4):
    B.cone((x, y, z), r, 0.0, h, mt, sides=sides, rot=math.pi / 4 if sides == 4 else 0)


def pointed_window(W, x, y, z, w, h, mt, axis="y"):
    """Tall gothic window: a pane with a stepped point on top."""
    for (ww, zz, hh) in ((w, z, h), (w * 0.66, z + h / 2 + w * 0.16, w * 0.34), (w * 0.3, z + h / 2 + w * 0.48, w * 0.32)):
        W.box((x, y, zz), (ww, 0.14, hh) if axis == "y" else (0.14, ww, hh), mt)


def tower(B, W, x, y, w, d, h, rng, faces=("+y",), tall=1.0, lit=0.5, body=None):
    """A gothic skyscraper: stone body, corner buttresses, setback, spire + four little pinnacles, lit windows."""
    st = body or rng.choice((m("rk_st1", "#2b2744", 0.75), m("rk_st2", "#231f3a", 0.75), m("rk_st3", "#322b4a", 0.75)))
    dk, roof = m("rk_dark", "#17142a", 0.7), m("rk_roof", "#1b1733", 0.5)
    h1 = h * 0.72
    B.box((x, y, h1 / 2), (w, d, h1), st)
    B.box((x, y, h1 + (h - h1) / 2), (w * 0.68, d * 0.68, h - h1), st)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * w / 2, y + sy * d / 2, h1 / 2 + 1), (w * 0.12, w * 0.12, h1 + 2), dk)
            spire(B, x + sx * w / 2, y + sy * d / 2, h1 + 2, w * 0.10, w * 0.5, roof)
    B.box((x, y, h1 + 0.4), (w * 1.05, d * 1.05, 0.8), dk)
    B.box((x, y, h + 0.4), (w * 0.76, d * 0.76, 0.8), dk)
    spire(B, x, y, h + 0.8, w * 0.5, w * 1.5 * tall, roof)
    ws = (N.em("rk_win_a", "#ffb861", 1.9), N.em("rk_win_p", "#b26bff", 2.2), N.em("rk_win_d", "#5a4a86", 0.9))
    for f in faces:
        span = w if f[1] == "y" else d
        nc, nr = max(1, int(span / 4.2)), max(1, int((h1 - 8) / 7.0))
        for r in range(nr):
            for c in range(nc):
                if rng.random() > lit:
                    continue
                off = -span / 2 + (c + 0.5) * span / nc
                z = 7.5 + r * 7.0
                mt = rng.choices(ws, (0.42, 0.33, 0.25))[0]
                s = 1 if f[0] == "+" else -1
                if f[1] == "y":
                    pointed_window(W, x + off, y + s * (d / 2 + 0.08), z, 1.4, 3.2, mt)
                else:
                    pointed_window(W, x + s * (w / 2 + 0.08), y + off, z, 1.4, 3.2, mt, "x")


def skyline(rng, rows, faces=("+y",), hmin=45, hmax=150):
    """rows: [(y, x0, x1)] of far towers."""
    B, W = Batch("rk_sky"), Batch("rk_skyw")
    for (y, x0, x1) in rows:
        x = x0
        while x < x1:
            w = rng.uniform(14, 24)
            tower(B, W, x + w / 2, y + rng.uniform(-5, 5), w - 2, 16, rng.uniform(hmin, hmax), rng, faces, lit=0.42)
            x += w + rng.uniform(1, 9)
    B.build()
    W.build(shadows=False)


def castle(x, y, s=1.0, base=30.0):
    """The gigantic castle on its rock, looking over the whole town."""
    B, W = Batch("rk_castle"), Batch("rk_castlew")
    st, dk, roof = m("rk_cast", "#3a3158", 0.8), m("rk_dark", "#17142a", 0.7), m("rk_croof", "#241a44", 0.5)
    glow = N.em("rk_cwin", "#c084fc", 3.4)
    B.cone((x, y, -2), 95 * s, 62 * s, base + 2, m("rk_rock", "#1d1930", 0.9), sides=11)
    for (dx, dy, w, h, sp) in ((0, 0, 44, 60, 0), (-32, 6, 16, 78, 34), (32, 6, 16, 78, 34), (0, -8, 24, 104, 46), (-15, 14, 11, 88, 28),
                               (15, 14, 11, 88, 28), (-50, 0, 13, 50, 26), (50, 0, 13, 50, 26)):
        B.box((x + dx * s, y + dy * s, base + h * s / 2), (w * s, w * 0.8 * s, h * s), st)
        B.box((x + dx * s, y + dy * s, base + h * s), (w * 1.12 * s, w * 0.92 * s, 2.4 * s), dk)
        if sp:
            spire(B, x + dx * s, y + dy * s, base + h * s + 1, w * 0.72 * s, sp * s, roof, sides=6)
        fy = y + dy * s + w * 0.4 * s + 0.3
        for r in range(int(h / 17)):
            for c in range(max(1, int(w / 9))):
                n = max(1, int(w / 9))
                pointed_window(W, x + (dx + (c + 0.5 - n / 2) * 8.0) * s, fy, base + (12 + r * 16) * s, 2.3 * s, 6.0 * s, glow)
    B.box((x, y + 18.5 * s, base + 9 * s), (12 * s, 1, 18 * s), dk)
    W.box((x, y + 19.2 * s, base + 8 * s), (8 * s, 0.4, 14 * s), N.em("rk_cgate", "#7c3aed", 3.0))
    B.build()
    W.build(shadows=False)


def lamp(x, y, color=PURPLE, h=9.5, light=0):
    B = Batch("rk_lamp")
    iron = m("rk_iron", "#15131f", 0.4)
    B.box((x, y, 0.4), (1.2, 1.2, 0.8), iron)
    B.box((x, y, h / 2), (0.32, 0.32, h), iron)
    B.box((x, y, h), (1.5, 1.5, 0.2), iron)
    B.box((x, y, h + 0.95), (1.0, 1.0, 1.6), lamp_mat(color, 7.0))
    B.cone((x, y, h + 1.75), 1.15, 0.0, 1.5, iron, sides=4, rot=math.pi / 4)
    S.occluder(B.build())
    N.glow_streak(x, y + 3, 3.0, 5.0, color, alpha=0.10)
    if light:
        S.point((x, y, h), color, light, 1.0)


def face_swap(rig, face):
    p = os.path.join(S.ROOT, "assets", "generated", "faces", face + ".png")
    for sl in rig["parts"]["Head"].material_slots:
        for n in sl.material.node_tree.nodes:
            if n.type == "TEX_IMAGE" and os.path.exists(p):
                n.image = bpy.data.images.load(p, check_existing=True)


def figure(avatar, x, y, z, yaw=0.0, scale=1.0, face=None, pose=None, name="rk_fig"):
    """A still person (statue, painting figure). pose: {part: (x, y, z) degrees}."""
    import rbx_import
    rig = rbx_import.import_avatar(os.path.join(S.ROOT, "assets", "avatars_classic", avatar), name)
    r = rig["root"]
    r.location, r.rotation_euler, r.scale = (x, y, z), (0, 0, math.radians(yaw)), (scale,) * 3
    for part, e in (pose or {}).items():
        if part in rig["joints"]:
            rig["joints"][part].rotation_euler = tuple(math.radians(v) for v in e)
    if face:
        face_swap(rig, face)
    return rig


def crown(x, y, z, r, mt, parent=None):
    B = Batch("rk_crown")
    n = 10
    for k in range(n):
        a = 2 * math.pi * k / n
        B.box((r * math.cos(a), r * math.sin(a), 0.25 * r), (r * 0.66, r * 0.16, r * 0.5), mt, yaw=math.degrees(a) + 90)
        if k % 2 == 0:
            B.cone((r * math.cos(a), r * math.sin(a), 0.5 * r), r * 0.22, 0, r * 0.6, mt, sides=4)
    obs = B.build()
    for o in obs:
        o.location = (x, y, z)
    return obs


def statue(x=0.0, y=-17.0, s=2.6, plinth=6.0, text=True):
    """The old king, five hundred years of rain on him: arms up as if something huge were coming."""
    B = Batch("rk_plinth")
    a, b = m("rk_pl1", "#55506e", 0.7), m("rk_pl2", "#3b3654", 0.7)
    B.box((x, y, 0.4), (13, 11, 0.8), b)
    B.box((x, y, 1.1), (11, 9, 0.7), a)
    B.box((x, y, plinth / 2 + 0.7), (8.4, 6.4, plinth - 1.4), b)
    B.box((x, y, plinth - 0.3), (9.6, 7.4, 0.7), a)
    B.build()
    figure("king_stone", x, y, plinth, 0, s, "terror", {"Left Arm": (105, 18, 0), "Right Arm": (128, -14, 0), "Torso": (-5, 0, 0),
                                                        "Left Leg": (-14, 0, 0), "Right Leg": (12, 0, 0)}, "rk_king")
    crown(x, y - 0.42 * s, plinth + 5.05 * s, 0.62 * s, m("rk_crownst", "#8f8aa8", 0.5))
    if text:
        N_ = N.em("rk_rune", "#c084fc", 5.0)
        for i, (t, zz) in enumerate((("NEVER AWAKEN", 3.75), ("A FORBIDDEN", 2.75), ("CURSE", 1.75))):
            K.text(t, (x, y + 3.28, zz), 0.86, "#d8b4fe", emit=5.0, extrude=0.03)
        P = Batch("rk_plq")
        P.box((x, y + 3.18, 2.8), (7.4, 0.12, 3.4), m("rk_plq", "#1c1830", 0.6))
        P.build()


def fountain(x, y, stone=False):
    B = Batch("rk_fount")
    a, b = m("rk_pl1", "#55506e", 0.7), m("rk_pl2", "#3b3654", 0.7)
    B.cone((x, y, 0), 4.4, 4.4, 1.7, b, sides=16)
    B.cone((x, y, 1.7), 4.7, 4.7, 0.35, a, sides=16)
    B.cone((x, y, 0), 0.7, 0.6, 5.0, a, sides=10)
    B.cone((x, y, 4.6), 0.5, 2.0, 0.7, b, sides=14)
    B.build()


# ------------------------------------------------------------------ stone rooms

def stone(name="rk_wall", c1="#3b3556", c2="#322c4b"):
    k = ("noise", name)
    if k not in N._M:
        N._M[k] = S._brick_mat(name, c1, c2, mortar="#211c36", scale=0.55)
    return N._M[k]


def stained(W, B, x, y, z, w, h, axis="y", face=1, cols=("#7c3aed", "#a855f7", "#4f46e5", "#c026d3")):
    """Stained-glass window of small glowing panes in a dark frame."""
    fr = m("rk_frame", "#14111f", 0.6)
    off = 0.1 * face
    if axis == "y":
        B.box((x, y, z), (w + 0.8, 0.3, h + 0.8), fr)
    else:
        B.box((x, y, z), (0.3, w + 0.8, h + 0.8), fr)
    nx, nz = max(2, int(w / 1.3)), max(3, int(h / 1.7))
    for i in range(nx):
        for j in range(nz):
            u, v = -w / 2 + (i + 0.5) * w / nx, -h / 2 + (j + 0.5) * h / nz
            if abs(u) > w / 2 * (1.0 if v < h * 0.22 else 1.0 - (v - h * 0.22) / (h * 0.36)):
                continue
            mt = N.em("rk_glass_" + cols[(i * 3 + j * 5) % len(cols)].strip("#"), cols[(i * 3 + j * 5) % len(cols)], 1.5)
            sz = (w / nx * 0.86, 0.1, h / nz * 0.86)
            if axis == "y":
                W.box((x + u, y + off + 0.12 * face, z + v), sz, mt)
            else:
                W.box((x + off + 0.12 * face, y + u, z + v), (0.1, sz[0], sz[2]), mt)


def torch(x, y, z, color=PURPLE, B=None):
    B = B or Batch("rk_torch")
    iron = m("rk_iron", "#15131f", 0.4)
    B.box((x, y, z), (0.25, 0.25, 1.4), iron)
    B.cone((x, y, z + 0.6), 0.2, 0.5, 0.4, iron, sides=8)
    B.cone((x, y, z + 0.95), 0.36, 0.0, 1.3, lamp_mat(color, 8.0), sides=6)
    return B


def room(X0, X1, Y0, Y1, H, extra=None, floor="#2a2740", holes=None, arches=True, wall=None, ceiling=True):
    """Stone room: floor + 4 cutaway walls (extra = {"back"|"front"|"left"|"right": fn(B, W)}) + ribbed ceiling."""
    extra = extra or {}
    plane("rk_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0,
          K.checker_mat("rk_floor", floor, "#211e34", 3.2, rough=0.25))
    w = wall or stone()
    rib, trim = m("rk_rib", "#4a4468", 0.7), m("rk_trim", "#1a1729", 0.6)
    CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
    for nm, c, size, p, n in (("back", (CX, Y0 - 0.4), (X1 - X0 + 1.6, 0.8), (0, Y0, 0), (0, 1, 0)),
                              ("front", (CX, Y1 + 0.4), (X1 - X0 + 1.6, 0.8), (0, Y1, 0), (0, -1, 0)),
                              ("left", (X0 - 0.4, CY), (0.8, Y1 - Y0), (X0, 0, 0), (1, 0, 0)),
                              ("right", (X1 + 0.4, CY), (0.8, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))):
        B, W = Batch("rk_" + nm), Batch("rk_w" + nm)
        B.box((c[0], c[1], H / 2), (size[0], size[1], H), w)
        hz = nm in ("back", "front")
        s = 1 if nm in ("back", "left") else -1
        L0, L1 = (X0, X1) if hz else (Y0, Y1)
        nr = max(2, int((L1 - L0) / 9))
        if arches:
            for k in range(nr + 1):
                u = L0 + (L1 - L0) * k / nr
                if hz:
                    B.box((u, Y0 + 0.4 if s > 0 else Y1 - 0.4, H / 2), (1.0, 0.8, H), rib)
                else:
                    B.box((X0 + 0.4 if s > 0 else X1 - 0.4, u, H / 2), (0.8, 1.0, H), rib)
        if hz:
            B.box((CX, (Y0 + 0.12) if s > 0 else (Y1 - 0.12), 0.6), (X1 - X0, 0.24, 1.2), trim)
        else:
            B.box(((X0 + 0.12) if s > 0 else (X1 - 0.12), CY, 0.6), (0.24, Y1 - Y0, 1.2), trim)
        if nm in extra:
            extra[nm](B, W)
        cutaway(B.build() + W.build(shadows=False), p, n)
    if ceiling:
        C = Batch("rk_ceil")
        C.box((CX, CY, H + 0.2), (X1 - X0 + 40, Y1 - Y0 + 40, 0.4), m("rk_ceil", "#1b1730", 0.85))
        for k in range(1, 6):
            C.box((X0 + (X1 - X0) * k / 6, CY, H - 0.3), (0.7, Y1 - Y0, 0.6), rib)
        cutaway(C.build(), (0, 0, H), (0, 0, -1))
