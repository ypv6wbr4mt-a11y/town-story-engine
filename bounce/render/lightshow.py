"""Light shows (plan "lightshow", 2026-12-23): the set's lamps flicker, go off, or a red alarm pulses.

    {"kind": "flicker", "at", "until", "depth": 0.8}     power trouble: every lamp and the ambient light stutter
    {"kind": "off", "at", "until", "level": 0.2}         lights down
    {"kind": "alarm", "at", "until", "pos": [[x, y, z], ...], "energy": 5000, "rate": 1.6}   red lamps pulse
"""
import math
import random

import bpy

import sets as S


def build(shows, fps, n):
    lamps = [(l, l.energy) for l in bpy.data.lights if l.users]
    bg = next((q for q in bpy.context.scene.world.node_tree.nodes if q.type == "BACKGROUND" and not q.inputs["Color"].is_linked), None)
    amb = bg.inputs["Strength"].default_value if bg else 0.0
    rng = random.Random(9)
    dim = [1.0] * n
    for e in shows:
        f0, f1 = int(e["at"] * fps), min(n, int(e["until"] * fps) + 1)
        if e["kind"] == "flicker":
            v = 1.0
            for f in range(f0, f1):
                if (f - f0) % 2 == 0:
                    v = 1.0 - e.get("depth", .8) * rng.choice((0, 0, .4, .8, 1.0))
                dim[f] = v
        elif e["kind"] == "off":
            for f in range(f0, f1):
                dim[f] = e.get("level", .2)
        elif e["kind"] == "alarm":
            for k, p in enumerate(e.get("pos", [[0, 0, 12]])):
                ob = S.point(p, "#ff2a1a", 0.0, 2.0)
                ob.data.use_shadow = False
                for f in range(n):
                    on = f0 <= f < f1
                    ob.data.energy = e.get("energy", 5000) * (.12 + .88 * max(0, math.sin((f - f0) / fps * 2 * math.pi * e.get("rate", 1.6) + k * .5)) ** .7) if on else 0
                    ob.data.keyframe_insert("energy", frame=f + 1)
    if min(dim) < 1.0:
        for f in range(n):
            for l, w in lamps:
                l.energy = w * dim[f]
                l.keyframe_insert("energy", frame=f + 1)
            if bg:
                bg.inputs["Strength"].default_value = amb * (.45 + .55 * dim[f])
                bg.inputs["Strength"].keyframe_insert("default_value", frame=f + 1)
