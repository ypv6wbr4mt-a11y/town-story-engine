"""Neon city kit (time_is_money, 2026-12-15): shared pieces for the night-city sets in render/setlib/
(neon_street, time_bank_front, time_bank_vault, apartment).

    N.wet_ground(x0, y0, x1, y1)                    dark glossy road / plaza (looks wet) + optional glow streaks
    N.glow_streak(x, y, w, l, color)                fake neon reflection on the wet ground (soft, see-through)
    N.tower(B, W, x, y, w, d, h, rng, faces)        a skyscraper: dark body + a grid of lit windows on `faces`
    N.strip(x0, y0, x1, y1, z, color, sag)          a neon light strip strung between two points (sagging)
    N.sign(text, loc, size, color, yaw, rim)        a neon text sign (yaw 0 faces +y, -90 faces +x, 90 faces -x)
    N.skyline(rng, y0, y1, x0, x1)                  rows of far towers with lit windows (backdrop)
    N.clock_tower(x, y, w, h, lk)                   the giant digital clock skyscraper ("clock": "off" = dark)
Colours: NEON["pink" | "cyan" | "purple" | "blue" | "amber"]. 1 unit = 1 stud, camera on the +y side.
"""
import math

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

NEON = {"pink": "#ff3ea5", "cyan": "#22e5ff", "purple": "#b45cff", "blue": "#4f7dff", "amber": "#ffb43a",
        "red": "#ff2d55", "green": "#3dffa8"}
_M = {}


def m(name, color, rough=0.6, emit=0.0, spec=0.35):
    key = (name, color, rough, emit)
    if key not in _M:
        _M[key] = mat(name, color, rough, emit, spec)
    return _M[key]


def em(name, color, strength=4.0, alpha=1.0):
    key = ("em", name, color, strength, alpha)
    if key not in _M:
        _M[key] = emit_mat(name, color, strength, alpha)
    return _M[key]


def wet_ground(x0, y0, x1, y1, z=0.0, name="wet_road", tint="#23243a"):
    g = S.tex_mat(name, "asphalt", tile=14.0, tint=tint, tint_mix=0.7, bright=0.45, rough=0.18, normal=0.4)
    return plane(name, x0, y0, x1, y1, z, g)


def glow_streak(x, y, w, l, color, alpha=0.32, z=0.03):
    """A soft coloured smear on the wet ground under a light (reads as a reflection from the +y camera)."""
    G = Batch("streak")
    G.box((x, y, z), (w, l, 0.01), em("streak_" + color.strip("#"), color, 1.6, alpha))
    for o in G.build(shadows=False):
        o.visible_shadow = False


BODY = "#161a2e"             # tower walls (key_city uses lighter blue glass so the skyscrapers read by day)


def tower(B, W, x, y, w, d, h, rng, faces=("+y",), body=None, lit=0.55, floor=2.8, col=2.4, crown=None):
    """Skyscraper body into batch B, windows into batch W (dict of materials chosen per window)."""
    body = body or m("nk_body", BODY, 0.55)
    B.box((x, y, h / 2), (w, d, h), body)
    B.box((x, y, h + 0.4), (w + 0.6, d + 0.6, 0.8), m("nk_cap", "#0d1020", 0.5))
    wins = [em("nk_win_warm", "#ffcf7a", 2.2), em("nk_win_cool", "#9fd8ff", 2.0), em("nk_win_pink", "#ff8ad8", 2.0),
            em("nk_win_dim", "#5b5f8a", 1.2)]
    weights = (0.45, 0.3, 0.07, 0.18)
    for f in faces:
        if f in ("+y", "-y"):
            span, fy = w, y + (d / 2 + 0.06) * (1 if f == "+y" else -1)
        else:
            span, fx = d, x + (w / 2 + 0.06) * (1 if f == "+x" else -1)
        ncol = max(1, int((span - 1.2) / col))
        nrow = max(1, int((h - 4.0) / floor))
        for r in range(nrow):
            zc = 3.2 + r * floor
            for c in range(ncol):
                if rng.random() > lit:
                    continue
                k = rng.choices(range(4), weights)[0]
                off = -span / 2 + 0.6 + (c + 0.5) * (span - 1.2) / ncol
                if f in ("+y", "-y"):
                    W.box((x + off, fy, zc), (col * 0.55, 0.12, floor * 0.5), wins[k])
                else:
                    W.box((fx, y + off, zc), (0.12, col * 0.55, floor * 0.5), wins[k])
    if crown:                                   # a neon line round the roof
        cc = em("nk_crown_" + crown.strip("#"), crown, 5.0)
        B.box((x, y + d / 2 + 0.1, h - 0.6), (w, 0.25, 0.35), cc)
        B.box((x + w / 2 + 0.1, y, h - 0.6), (0.25, d, 0.35), cc)
        B.box((x - w / 2 - 0.1, y, h - 0.6), (0.25, d, 0.35), cc)


def strip(x0, y0, x1, y1, z, color, sag=1.4, n=10, thick=0.32, name="strip"):
    """A neon tube strung from (x0, y0, z) to (x1, y1, z), sagging `sag` in the middle (thin glowing segments)."""
    B = Batch(name)
    cm = em("nk_strip_" + color.strip("#"), color, 7.0)
    wire = m("nk_wire", "#0b0b12", 0.6)
    L = math.hypot(x1 - x0, y1 - y0)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        um = (u0 + u1) / 2
        zz = z - sag * 4 * um * (1 - um)
        B.box((x0 + (x1 - x0) * um, y0 + (y1 - y0) * um, zz), (L / n + 0.08, thick, thick), cm, yaw=yaw)
        B.box((x0 + (x1 - x0) * um, y0 + (y1 - y0) * um, zz + 0.35), (L / n + 0.08, 0.06, 0.06), wire, yaw=yaw)
    for o in B.build(shadows=False):
        o.visible_shadow = False


def sign(text, loc, size, color, yaw=0.0, rim=True, panel="#0a0a16", emit=7.0):
    """Neon letters on a dark backing with a glowing rim. yaw 0 faces +y; -90 faces +x; 90 faces -x."""
    x, y, z = loc
    a = math.radians(yaw)
    fx, fy = -math.sin(a), math.cos(a)                 # facing direction
    w = 0.72 * len(text) * size + size * 0.9
    h = size * 1.55
    if panel:
        S.box("nk_sign_panel", (x - fx * 0.18, y - fy * 0.18, z + 0.36 * size), (w, 0.25, h),
              m("nk_panel", panel, 0.5), yaw=yaw, bevel=0.12)
    if rim:
        S.box("nk_sign_rim", (x - fx * 0.3, y - fy * 0.3, z + 0.36 * size), (w + 0.35, 0.12, h + 0.35),
              em("nk_rim_" + color.strip("#"), color, 4.0), yaw=yaw, bevel=0.12)
    return K.text(text, (x + fx * 0.02, y + fy * 0.02, z), size, color,
                  rot=(math.radians(90), 0, math.radians(180 + yaw)), emit=emit, extrude=0.04)


def skyline(rng, y0, y1, x0, x1, hmin=40, hmax=140, step=(14, 26), faces=("+y",)):
    """Far towers with lit windows between y0..y1 (rows), x0..x1."""
    B, W = Batch("nk_sky_body"), Batch("nk_sky_win")
    y = y0
    while y > y1:
        x = x0 + rng.uniform(0, 8)
        while x < x1:
            w = rng.uniform(*step)
            h = rng.uniform(hmin, hmax)
            tower(B, W, x + w / 2, y, w - 2, rng.uniform(14, 22), h, rng, faces=faces, lit=0.4, floor=3.6, col=3.2,
                  crown=rng.choice([None, None, NEON["pink"], NEON["cyan"], NEON["purple"]]))
            x += w + rng.uniform(2, 8)
        y -= rng.uniform(30, 45)
    B.build()
    W.build(shadows=False)


def clock_tower(x, y, w, h, lk, d=30.0, digits="23:59:41"):
    """The giant digital clock skyscraper: the clock face fills the top floors and faces +y.
    lk["clock"] == "off": the face is dark (plan "texts" can still put live digits on it, z = h - 13)."""
    import random
    rng = random.Random(5)
    B, W = Batch("nk_clock_body"), Batch("nk_clock_win")
    tower(B, W, x, y, w, d, h - 26, rng, faces=("+y", "+x", "-x"), lit=0.5, floor=3.4, col=3.0)
    top = m("nk_clock_top", "#1b1f38", 0.45)
    B.box((x, y, h - 13), (w - 2, d - 2, 26), top)
    B.box((x, y, h + 4), (w * 0.5, d * 0.5, 8), top)
    B.box((x, y, h + 14), (1.2, 1.2, 12), m("nk_spire", "#2a2f52", 0.4))
    B.build()
    W.build(shadows=False)
    face_y = y + (d - 2) / 2 + 0.1
    S.box("nk_clock_face", (x, face_y, h - 13), (w - 5, 0.3, 17), m("nk_clock_screen", "#05060c", 0.35), bevel=0.3)
    on = lk.get("clock", "on") != "off"
    S.box("nk_clock_rim", (x, face_y - 0.1, h - 13), (w - 3.6, 0.2, 18.4),
          em("nk_clock_rim", NEON["red"] if on else "#2a1020", 5.0 if on else 0.6), bevel=0.3)
    S.box("nk_spire_tip", (x, y, h + 20.4), (1.6, 1.6, 1.0), em("nk_tip", NEON["red"], 8.0))
    if on:
        K.text(digits, (x, face_y + 0.35, h - 17.5), 9.0, NEON["red"], emit=9.0, extrude=0.1)
    return dict(face=(x, face_y + 0.35, h - 17.5), size=9.0)


def lamp_post(B, x, y, color, h=9.0):
    pole = m("nk_pole", "#1a1c2c", 0.4)
    B.box((x, y, h / 2), (0.35, 0.35, h), pole)
    B.box((x, y, h + 0.2), (1.6, 0.5, 0.35), pole)
    B.box((x, y, h - 0.05), (1.3, 0.4, 0.15), em("nk_lamp_" + color.strip("#"), color, 6.0))
