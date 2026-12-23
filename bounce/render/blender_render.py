"""Blender side of the bounce engine: renders a baked scene (JSON from core/anim.py Scene.bake) to PNG frames.

    blender -b --python bounce/render/blender_render.py -- <bake.json> <outdir> [--res 540x960] [--samples 16]
            [--frames a-b] [--blur 0.5] [--dof 0] [--quality auto|preview|final] [--look day|night|interior]

Uses the project's R6 avatars (assets/avatars/<name>, real Roblox meshes) through blender/rbx_import.py.
EEVEE, Standard view transform, Roblox "Future"-like look (render/sets.py LOOKS): sun with a 2 deg penumbra,
blue-violet ambient, compositor bloom + saturation/contrast grade, distance haze, auto depth of field.

--dof   0 (default) = automatic from the look: background blur by shot size (framed height at the camera
          target): wides sharp, mediums ~3 px, close-ups ~6 px by day; night 5/8.5/11 px (at 540 wide).
        >0 = fixed physical f-stop (old behaviour), <0 = off.
--quality  preview (fast, ~0.2 s/frame at 540x960) | final (more shadow rays, raytraced GI, AO). auto = final
          when the width is >= 1080 or --samples >= 32.
--look  override the set's look. bake.json may also carry "look": "<name>" or {key: value} overrides.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BOUNCE = os.path.dirname(HERE)
ROOT = os.path.dirname(BOUNCE)
sys.path.insert(0, os.path.join(ROOT, "blender"))
sys.path.insert(0, HERE)
import rbx_import  # noqa: E402
import sets as bsets  # noqa: E402  (bounce/render/sets.py)

argv = sys.argv[sys.argv.index("--") + 1:]
bake_path, outdir = os.path.abspath(argv[0]), os.path.abspath(argv[1])


def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


RES = [int(v) for v in opt("--res", "540x960").split("x")]
SAMPLES = int(opt("--samples", 16))
BLUR = float(opt("--blur", 0.5))
DOF = float(opt("--dof", 0))          # 0 = auto from the look, >0 fixed f-stop, <0 off
FR = opt("--frames", None)
QUALITY = opt("--quality", "auto")
if QUALITY == "auto":
    QUALITY = "final" if (RES[0] >= 1080 or SAMPLES >= 32) else "preview"
FACES = os.path.join(ROOT, "assets", "generated", "faces")

data = json.load(open(bake_path))
frames = data["frames"]
if any(w.get("kind") == "stone" for w in data.get("wear") or []):
    import elements
    elements.freeze(data["wear"], frames, data["fps"])
# per-joint euler order (limbs "XZY" = Roblox CFrame.Angles(raise, twist, swing)); old bakes: all "XYZ"
JOINT_ORDER = data.get("joint_order", {})
SET_NAME = data.get("set", "baseplate")
LOOK = bsets.look_for(SET_NAME, opt("--look", None) or data.get("look"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.fps = data["fps"]
scene.frame_start, scene.frame_end = 1, len(frames)
if FR:
    a, b = FR.split("-")
    scene.frame_start, scene.frame_end = int(a), int(b)
scene.frame_step = max(1, int(os.environ.get("FRAME_STEP", "1")))   # >1: quick review, every Nth frame only
ee = scene.eevee
ee.taa_render_samples = SAMPLES
final = QUALITY == "final"
for attr, val in (("use_shadows", True), ("use_raytracing", final), ("shadow_ray_count", 3 if final else 1),
                  ("shadow_step_count", 12 if final else 6), ("use_fast_gi", True),
                  ("fast_gi_distance", 6.0), ("shadow_resolution_scale", 1.0 if final else 0.5),
                  ("bokeh_max_size", 60.0), ("gi_diffuse_bounces", 2)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
try:
    ee.ray_tracing_options.resolution_scale = "2"
except Exception:
    pass
for k_, v_ in json.loads(os.environ.get("EEVEE_TWEAK", "{}")).items():     # speed tests: {"use_fast_gi": false, ...}
    setattr(ee, k_, v_)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.render.use_motion_blur = BLUR > 0
if BLUR > 0:
    scene.render.motion_blur_shutter = BLUR
    try:
        ee.motion_blur_steps = 2
    except Exception:
        pass
scene.render.image_settings.file_format = "PNG"
try:
    bpy.context.preferences.system.anisotropic_filter = "FILTER_16"   # keeps the stud grid crisp to the horizon
except Exception:
    pass
scene.render.film_transparent = False

# ------------------------------------------------------------------ camera (first: billboards track it)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 24.0
cam.data.clip_start = 0.1
cam.data.clip_end = 5000
cam.rotation_mode = "QUATERNION"

# ------------------------------------------------------------------ set
SET = bsets.build(SET_NAME, scene, LOOK)
bpy.context.view_layer.update()
SET_OBJS = {o.name for o in scene.objects}      # the place itself (no props, no people): what feet stand on
for p in data.get("props", []):
    bsets.prop(p, data["fps"])
bsets.finish(LOOK)

# ------------------------------------------------------------------ actors
rigs = {}
for name, avatar in data["actors"].items():
    cdir = os.path.join(ROOT, "assets", "avatars_classic", avatar)      # real catalogue shirts/pants
    adir = cdir if os.path.isdir(cdir) and not os.environ.get("PAINTED") else os.path.join(ROOT, "assets", "avatars", avatar)
    rig = rbx_import.import_avatar(adir, name)
    rig["root"].rotation_mode = "XYZ"
    rigs[name] = rig
    for ob in rig["collection"].objects:
        if ob.type == "MESH":
            ob.visible_shadow = True

# hand props (phone / camera) on the right hand, shown in their windows; belly shell for heavy characters
HELD = {}
BELLY = {}


def _hand_item(kind, arm):
    import bmesh  # noqa
    def bx(name, size, loc, color, emit=0.0):
        me = bpy.data.meshes.new(name)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(bsets.emit_mat(name, color, emit) if emit else bsets.mat(name, color, 0.35))
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        ob.parent = arm
        ob.location = loc
        return ob
    if kind not in ("phone", "camera"):           # prop library item, gripped per core/propinfo.py
        import proplib
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
        import propinfo
        loc, rot = propinfo.grip(kind)
        root = proplib.build(kind, parent=arm)
        root.location = loc
        root.rotation_euler = tuple(math.radians(a) for a in rot)
        return [root] + list(root.children_recursive)
    if kind == "phone":       # held at the hand, screen toward the face
        return [bx("phone", (0.55, 0.12, 0.95), (0, 0.18, -1.2), "#15161a"),
                bx("phone_screen", (0.45, 0.03, 0.8), (0, 0.11, -1.2), "#7dd3fc", 1.2),
                bx("phone_case", (0.58, 0.06, 0.98), (0, 0.26, -1.2), "#f472b6")]
    return [bx("camera_body", (1.0, 0.6, 0.65), (-0.3, 0.45, -1.15), "#2b2d33"),
            bx("camera_lens", (0.45, 0.45, 0.45), (-0.3, 0.9, -1.15), "#111111"),
            bx("camera_ring", (0.5, 0.06, 0.5), (-0.3, 1.12, -1.15), "#c0c4cc"),
            bx("camera_flash", (0.3, 0.1, 0.18), (-0.55, 0.78, -0.8), "#f8fafc", 0.6)]


for aname, items in (data.get("held") or {}).items():
    arm = rigs[aname]["parts"].get("Right Arm")
    if arm is None:
        continue
    for kind, t0, t1 in items:
        HELD.setdefault(aname, []).append((_hand_item(kind, arm), t0, t1))

# worn items (plan "wear", one key): a prop fixed to the torso (a key on the chest, a coat), shown in its window.
# "shake": degrees of trembling. Neck keys hang on the chest; "at": [x, y, z] (torso space, front +y) overrides.
for aname, items in (data.get("worn") or {}).items():
    if aname not in rigs or rigs[aname]["parts"].get("Torso") is None:
        continue
    import proplib
    for it in items:
        root = proplib.build(it["item"], parent=rigs[aname]["parts"][it.get("on", "Torso")])     # "on": "Left Leg" (coat tails)
        sc = it.get("scale", 1.0)
        neck = not it["item"].startswith("key_coat")
        root.location = it.get("at") or ((0, 0.74, 0.88 - 2.42 * sc) if neck else (0, 0, 0))
        base_ = Vector(root.location)
        root.scale = (sc, sc, sc)
        if it.get("shake"):
            for f_ in range(1, len(frames) + 1):
                k_ = it["shake"]
                e_ = Euler((math.radians(0.35 * k_ * (1 + math.sin(f_ * 2.1))), math.radians(k_ * math.sin(f_ * 2.7)),
                            math.radians(0.12 * k_ * math.sin(f_ * 1.9 + 1))))
                root.rotation_euler = e_
                top_ = Vector((0, 0, 2.42 * sc))       # it hangs from the neck: the bottom swings out, never into the chest
                root.location = base_ + top_ - e_.to_matrix() @ top_
                root.keyframe_insert("location", frame=f_)
                root.keyframe_insert("rotation_euler", frame=f_)
        HELD.setdefault(aname, []).append(([root] + list(root.children_recursive), it["t0"], it["t1"]))

# glowing wrist timers (plan "timers", time_is_money): a band round the LEFT wrist + a face with the digits on the
# front of the arm; the digits swap per baked key, everything keyed on hide_render (constant).
def _key_vis(ob, spans):
    """spans: [(frame, visible)] -> hide_render keys."""
    ob.hide_render = not spans[0][1]
    ob.keyframe_insert("hide_render", frame=0)
    for f, v in spans:
        ob.hide_render = not v
        ob.keyframe_insert("hide_render", frame=f)


def _vis_at(vis, t):
    v = vis[0][1]
    for tt, vv in vis:
        if tt <= t + 1e-6:
            v = vv
    return v


def _timer_kit(aname, rig, tm, fps):
    import sets_school
    from mathutils import Vector as _V
    arm = rig["parts"].get("Left Arm")
    if arm is None:
        return
    bb = [_V(c) for c in arm.bound_box]
    lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
    hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    wx, wy = hi.x - lo.x, hi.y - lo.y
    z = lo.z + 0.62
    col = tm.get("color", "#22d3ee")
    glow = bsets.emit_mat("timer_glow_" + col.strip("#"), col, 4.0)
    dark = bsets.mat("timer_dark", "#05070d", 0.3)
    parts = []
    for (dx, dy, sx, sy) in ((0, wy / 2 + 0.06, wx + 0.24, 0.12), (0, -wy / 2 - 0.06, wx + 0.24, 0.12),
                             (wx / 2 + 0.06, 0, 0.12, wy + 0.24), (-wx / 2 - 0.06, 0, 0.12, wy + 0.24)):
        parts.append(bsets.box("timer_band", (cx + dx, cy + dy, z), (sx, sy, 0.42), glow, bevel=0.03))
    band_only = tm.get("band")
    if not band_only:
        parts.append(bsets.box("timer_face", (cx, hi.y + 0.1, z), (wx + 0.22, 0.06, 0.6), dark, bevel=0.02))
        parts.append(bsets.box("timer_rim", (cx, hi.y + 0.07, z), (wx + 0.36, 0.05, 0.72), glow, bevel=0.02))
    for o in parts:
        o.parent = arm
        o.matrix_parent_inverse.identity()
    keys, vis = tm["keys"], tm["vis"]
    spans = sorted({0.0} | {k[0] for k in keys} | {v[0] for v in vis})
    _key_vis_list = []
    for o in parts:
        _key_vis(o, [(int(round(t * fps)) + 1, _vis_at(vis, t)) for t in spans])
    if band_only:
        return
    texts = {}
    for k in keys:
        if k[1] and k[1] not in texts:
            n = len(k[1])
            size = min(0.4, (wx + 0.12) / (0.56 * max(4, n)))
            t = sets_school.text(k[1], (cx, hi.y + 0.14, z - 0.36 * size), size, col, emit=6.0, extrude=0.01)
            t.parent = arm
            t.matrix_parent_inverse.identity()
            texts[k[1]] = t
    for txt, ob in texts.items():
        sp = []
        for t in spans:
            cur = [k[1] for k in keys if k[0] <= t + 1e-6][-1]
            sp.append((int(round(t * fps)) + 1, _vis_at(vis, t) and cur == txt))
        _key_vis(ob, sp)


for aname, tm in (data.get("timers") or {}).items():
    if aname in rigs:
        _timer_kit(aname, rigs[aname], tm, data["fps"])

import elements  # noqa: E402  (element powers: plan "fx" and "wear")
if data.get("lightshow"):
    import lightshow
    lightshow.build(data["lightshow"], data["fps"], len(frames))      # before the effects add their own lights
elements.build(data.get("fx"), data["fps"], len(frames))
elements.wear(data.get("wear"), rigs, data["fps"], len(frames))

# glowing world texts (plan "texts": a giant clock face, a billboard caption)
for tx in data.get("texts") or []:
    import sets_school
    x, y, z = tx["pos"]
    r = (math.radians(90), 0, math.radians(180 + tx.get("yaw", 0.0)))
    ob = sets_school.text(tx["text"], (x, y, z), tx["size"], tx["color"], rot=r, emit=tx.get("emit", 6.0), extrude=0.05)
    obs = [ob]
    if tx.get("panel"):
        w = 0.72 * len(tx["text"]) * tx["size"] + tx["size"]
        pan = bsets.box("text_panel", (x, y - 0.15 * math.cos(math.radians(tx.get("yaw", 0))), z + 0.35 * tx["size"]),
                        (w, 0.2, 1.5 * tx["size"]), bsets.emit_mat("text_panel", tx["panel"], 1.0),
                        yaw=tx.get("yaw", 0.0), bevel=0.1)
        obs.append(pan)
    for o in obs:
        _key_vis(o, [(int(round(t * data["fps"])) + 1, v) for t, v in tx["vis"]])

for aname, rig in rigs.items():
    if any("girth" in fr["actors"].get(aname, {}) for fr in frames[:: max(1, len(frames) // 40)] + frames[-1:]):
        tor = rig["parts"]["Torso"]
        shell = bpy.data.objects.new(tor.name + "_belly", tor.data)      # same mesh + shirt texture, widened
        scene.collection.objects.link(shell)
        shell.parent = rig["joints"]["Torso"]
        shell.location = tor.location
        shell.rotation_euler = tor.rotation_euler
        shell.hide_render = True
        BELLY[aname] = shell
        rig["collection"].objects.link(shell) if shell.name not in rig["collection"].objects else None

# cooties bug kit (baked "bug" 0..3): green spots climb the body (0-1), antennae pop out (2), wings flap (3)
BUGS = {}


def _bug_kit(aname, rig):
    import bmesh
    import random as _r
    from mathutils import Vector as _V
    rng = _r.Random(sum(map(ord, aname)) * 7919)
    spot_m = bsets.mat("cootie_spot", "#5fd13f", 0.45)
    dark_m = bsets.mat("cootie_spot_dk", "#3c9a2a", 0.5)
    me = bpy.data.meshes.new("cootie_spot")                         # one shared flattened-sphere mesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(spot_m)
    spots = []
    plan = [("Left Arm", 0.00, 0.40, 8), ("Torso", 0.25, 0.70, 10), ("Right Arm", 0.40, 0.80, 7),
            ("Left Leg", 0.50, 0.85, 5), ("Right Leg", 0.55, 0.90, 5), ("Head", 0.70, 1.00, 6)]
    for part, u0, u1, n in plan:
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        bb = [_V(c) for c in ob.bound_box]
        lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        for k in range(n):
            fz = (k + rng.uniform(0.1, 0.9)) / n                    # bottom -> top, so they "climb"
            if part == "Head":
                fz = 0.25 + 0.5 * fz
            z = lo.z + (hi.z - lo.z) * (0.06 + 0.88 * fz)
            face = rng.choice(("front", "front", "left", "right", "back")) if part != "Head" else rng.choice(("left", "right", "back", "front_side"))
            fx, fy = rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85)
            x = lo.x + (hi.x - lo.x) * fx
            y = lo.y + (hi.y - lo.y) * fy
            r = rng.uniform(0.11, 0.2) * (0.8 if part == "Head" else 1.0)
            sc = [r, r, r]
            if face in ("front", "front_side"):
                y, sc[1] = hi.y + 0.01, r * 0.3
                if face == "front_side":
                    x = lo.x + (hi.x - lo.x) * rng.choice((0.12, 0.88))
            elif face == "back":
                y, sc[1] = lo.y - 0.01, r * 0.3
            elif face == "left":
                x, sc[0] = lo.x - 0.01, r * 0.3
            else:
                x, sc[0] = hi.x + 0.01, r * 0.3
            s = bpy.data.objects.new("%s_spot" % aname, me)
            s.data = me
            scene.collection.objects.link(s)
            s.parent = ob
            s.location = (x, y, z)
            s.scale = sc
            if rng.random() < 0.3:                                  # a few darker spots (per-object material)
                s.material_slots[0].link = "OBJECT"
                s.material_slots[0].material = dark_m
            s.hide_render = True
            spots.append((s, u0 + (u1 - u0) * fz))
    head = rig["parts"].get("Head")
    ant = []
    if head is not None:
        bb = [_V(c) for c in head.bound_box]
        top = max(c.z for c in bb)
        cy = (min(c.y for c in bb) + max(c.y for c in bb)) / 2
        stem_m, tip_m = bsets.mat("cootie_ant", "#1f2937", 0.5), bsets.mat("cootie_tip", "#5fd13f", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_antpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = head
            piv.location = (sx * 0.35, cy + 0.1, top - 0.15)
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 22), 0)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=1.5, location=(0, 0, 0.75))
            st = bpy.context.active_object
            st.data.materials.append(stem_m)
            st.parent = piv
            st.location = (0, 0, 0.75)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.2, location=(0, 0, 1.55))
            tp = bpy.context.active_object
            tp.data.materials.append(tip_m)
            tp.parent = piv
            tp.location = (0, 0, 1.55)
            for o in (st, tp):
                o.hide_render = True
            ant.append((piv, [st, tp]))
    tor = rig["parts"].get("Torso")
    wings = []
    if tor is not None:
        bb = [_V(c) for c in tor.bound_box]
        back = min(c.y for c in bb)
        ztop = max(c.z for c in bb)
        wing_m = bsets.emit_mat("cootie_wing", "#d9f7ff", 0.35)
        vein_m = bsets.mat("cootie_vein", "#7dd3fc", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_wingpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = tor
            piv.location = (sx * 0.25, back - 0.15, ztop - 0.35)
            parts = []
            for j, (L, Wd, dz) in enumerate(((2.6, 1.3, 0.35), (1.9, 0.9, -0.75))):   # big upper + small lower wing
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.5)   # oval wing
                w = bpy.context.active_object
                bpy.ops.object.shade_smooth()
                w.scale = (L, 0.05, Wd)
                w.location = (sx * (L / 2 + 0.1), 0, dz)
                w.rotation_euler = (0, math.radians(sx * (-18 if j == 0 else 15)), 0)
                w.data.materials.append(wing_m)
                w.parent = piv
                bpy.ops.mesh.primitive_cube_add(size=1.0)
                v = bpy.context.active_object
                v.scale = (L * 0.9, 0.07, 0.07)
                v.location = w.location
                v.rotation_euler = w.rotation_euler
                v.data.materials.append(vein_m)
                v.parent = piv
                parts += [w, v]
            for o in parts:
                o.hide_render = True
            wings.append((piv, parts, sx))
    BUGS[aname] = dict(spots=spots, ant=ant, wings=wings)


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("bug", 0) > 0 for fr in frames):
        _bug_kit(aname, rig)

# broken-promise scars (baked "scar" = how many show): pink lines with little stitch ticks, front-facing first
SCARS = {}


def _scar_kit(aname, rig, nmax):
    import random as _r
    from mathutils import Vector as _V
    rng = _r.Random(sum(map(ord, aname)) * 104729)
    line_m = bsets.mat("scar_line", "#c2416b", 0.55)
    tick_m = bsets.mat("scar_tick", "#7f1d3a", 0.6)
    order = ["Left Arm", "Right Arm", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg", "Torso",
             "Left Arm", "Right Arm", "Left Leg", "Right Leg"]
    scars = []
    for k in range(nmax):
        part = order[k % len(order)]
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        bb = [_V(c) for c in ob.bound_box]
        lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        w, h = hi.x - lo.x, hi.z - lo.z
        z = lo.z + h * rng.uniform(0.2, 0.8)
        x = lo.x + w * rng.uniform(0.3, 0.7)
        ang = rng.uniform(-35, 35)
        L = min(w, h) * rng.uniform(0.55, 0.8)
        objs = []
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        ln = bpy.context.active_object
        ln.name = "%s_scar" % aname
        ln.data.materials.append(line_m)
        ln.parent = ob
        ln.location = (x, hi.y + 0.03, z)
        ln.rotation_euler = (0, math.radians(ang), 0)
        ln.scale = (L, 0.06, 0.13)
        objs.append(ln)
        for j in (-0.3, 0.0, 0.3):                                     # stitch ticks across the line
            bpy.ops.mesh.primitive_cube_add(size=1.0)
            tk = bpy.context.active_object
            tk.data.materials.append(tick_m)
            tk.parent = ob
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            tk.location = (x + j * L * ca, hi.y + 0.05, z - j * L * sa)
            tk.rotation_euler = (0, math.radians(ang + 90), 0)
            tk.scale = (0.32, 0.05, 0.06)
            objs.append(tk)
        for o in objs:
            o.hide_render = True
            if o.name not in rig["collection"].objects:
                rig["collection"].objects.link(o)
        scars.append(objs)
    SCARS[aname] = scars


for aname, rig in rigs.items():
    _nm = max((fr["actors"].get(aname, {}).get("scar", 0) for fr in frames), default=0)
    if _nm > 0:
        _scar_kit(aname, rig, int(_nm))


def _bug_update(name, st, vis, t_now):
    k = BUGS[name]
    g = st.get("bug", 0.0)
    for s, thr in k["spots"]:
        s.hide_render = (not vis) or min(g, 1.0) < thr + 1e-3 or g <= 0.0
    a = max(0.0, min(1.0, (g - 1.4) / 0.5))                          # antennae grow out (with a little overshoot)
    for piv, objs in k["ant"]:
        sc = a * (1.0 + 0.25 * math.sin(math.pi * a)) if a < 1 else 1.0
        piv.scale = (1.0, 1.0, max(0.001, sc))
        for o in objs:
            o.hide_render = (not vis) or a <= 0.02
    w = max(0.0, min(1.0, (g - 2.4) / 0.5))
    for piv, objs, sx in k["wings"]:
        flap = 28.0 * math.sin(t_now * 2 * math.pi * 7.0)              # buzz
        piv.rotation_euler = (0, math.radians(sx * flap), math.radians(sx * 35))
        piv.scale = (max(0.001, w), 1.0, max(0.001, w))
        for o in objs:
            o.hide_render = (not vis) or w <= 0.02


# holes: anyone below the floor stands in a visible pit (dark hole + cracked rim chunks) that follows them
HOLES = {}


def _make_hole(aname):
    import random as _r
    rng = _r.Random(hash(aname) & 0xffff)
    root = bpy.data.objects.new(aname + "_hole", None)
    scene.collection.objects.link(root)
    pit = bpy.data.meshes.new("pit")
    n, R = 20, 1.0
    vs = [(0.0, 0.0, 0.0)] + [(R * math.cos(2 * math.pi * k / n) * rng.uniform(0.9, 1.1),
                                R * math.sin(2 * math.pi * k / n) * rng.uniform(0.9, 1.1), 0.0) for k in range(n)]
    fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    pit.from_pydata(vs, [], fs)
    pit.materials.append(bsets.mat("pit", "#1b1512", 0.95))
    po = bpy.data.objects.new("pit", pit)
    scene.collection.objects.link(po)
    po.parent = root
    po.location = (0, 0, 0.03)
    objs = [po]
    rim = [bsets.mat("rim_a", "#8a7f78", 0.85), bsets.mat("rim_b", "#5c534d", 0.85)]
    for k in range(14):                                   # broken floor chunks tilted around the edge
        a = 2 * math.pi * k / 14 + rng.uniform(-0.15, 0.15)
        me = bpy.data.meshes.new("chunk")
        sx, sy, sz = rng.uniform(0.18, 0.32), rng.uniform(0.12, 0.22), rng.uniform(0.06, 0.12)
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(rng.choice(rim))
        c = bpy.data.objects.new("chunk", me)
        scene.collection.objects.link(c)
        c.parent = root
        r = 1.05 + rng.uniform(-0.05, 0.12)
        c.location = (r * math.cos(a), r * math.sin(a), 0.07)
        c.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), a)
        objs.append(c)
    HOLES[aname] = (root, objs)


for aname in rigs:
    if any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -0.25 for fr in frames) and aname not in (data.get("no_hole") or []):      # kneeling is not a pit
        _make_hole(aname)

GROUND = {}      # (round x, round y) -> top of the floor there (sidewalks and paths sit above z = 0)


def _ground_z(x, y):
    """Height of the walkable surface around (x, y): rays straight down at the hole's rim (outside the body),
    ignoring characters; the highest floor hit below 0.6 wins. Cached per 0.25 stud."""
    key = (round(x * 4), round(y * 4))
    if key in GROUND:
        return GROUND[key]
    dg = bpy.context.evaluated_depsgraph_get()
    rig_objs = {o.name for r in rigs.values() for o in r["collection"].objects}
    best = 0.0
    for dx, dy in ((1.9, 0), (-1.9, 0), (0, 1.9), (0, -1.9)):
        ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, (x + dx, y + dy, 0.6), (0, 0, -1), distance=1.2)
        if ok and ob is not None and ob.name not in rig_objs and not ob.name.startswith(("pit", "chunk")):
            best = max(best, loc[2])
    GROUND[key] = best
    return best

# face swaps: one image node per head material, swapped by a frame handler
face_nodes = {}
for name, rig in rigs.items():
    head = rig["parts"]["Head"]
    for slot in head.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                face_nodes[name] = (n, n.image)
face_imgs = {}


def face_image(fname):
    if fname not in face_imgs:
        p = os.path.join(FACES, fname + ".png")
        face_imgs[fname] = bpy.data.images.load(p, check_existing=True) if os.path.exists(p) else None
    return face_imgs[fname]


# ------------------------------------------------------------------ compositor: bloom + grade


def build_compositor(lk):
    """Exposure -> bloom (glare) -> to sRGB -> saturation, contrast, lift -> back to linear.
    Grading in display space matches Roblox ColorCorrection (contrast pivots on mid grey)."""
    ng = bpy.data.node_groups.new("bounce_comp", "CompositorNodeTree")
    try:
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    except Exception:
        pass
    N, L = ng.nodes, ng.links.new
    rl = N.new("CompositorNodeRLayers")
    cur = rl.outputs["Image"]
    if lk.get("exposure"):
        ex = N.new("CompositorNodeExposure")
        ex.inputs["Exposure"].default_value = lk["exposure"]
        L(cur, ex.inputs["Image"])
        cur = ex.outputs["Image"]
    if lk.get("bloom"):
        g = N.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"
        try:
            g.inputs["Quality"].default_value = "High" if final else "Medium"
        except Exception:
            pass
        g.inputs["Threshold"].default_value = lk.get("bloom_threshold", 0.9)
        g.inputs["Smoothness"].default_value = 0.25
        g.inputs["Strength"].default_value = lk["bloom"]
        g.inputs["Size"].default_value = lk.get("bloom_size", 0.55)
        L(cur, g.inputs["Image"])
        cur = g.outputs["Image"]
    to = N.new("CompositorNodeConvertColorSpace")
    to.from_color_space, to.to_color_space = "Linear Rec.709", "sRGB"
    L(cur, to.inputs["Image"])
    cur = to.outputs["Image"]
    if abs(lk.get("sat", 1.0) - 1.0) > 1e-3:
        hs = N.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = lk["sat"]
        L(cur, hs.inputs["Image"])
        cur = hs.outputs["Image"]
    if abs(lk.get("contrast", 0.0)) > 1e-3:
        bc = N.new("CompositorNodeBrightContrast")
        bc.inputs["Contrast"].default_value = 100.0 * lk["contrast"]
        L(cur, bc.inputs["Image"])
        cur = bc.outputs["Image"]
    lift = lk.get("lift") or (0, 0, 0)
    if any(abs(v) > 1e-4 for v in lift):
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        mx.inputs[0].default_value = 1.0
        L(cur, mx.inputs[6])
        mx.inputs[7].default_value = (lift[0], lift[1], lift[2], 1.0)
        cur = mx.outputs[2]
    back = N.new("CompositorNodeConvertColorSpace")
    back.from_color_space, back.to_color_space = "sRGB", "Linear Rec.709"
    L(cur, back.inputs["Image"])
    out = N.new("NodeGroupOutput")
    L(back.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = ng
    try:
        scene.render.use_compositing = True
    except Exception:
        pass


build_compositor(LOOK)


# ------------------------------------------------------------------ DOF


def cam_quat(pos, target, roll):
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    return q


def _interp(table, h):
    """table: ((framed_height, px), ...) descending heights."""
    if h >= table[0][0]:
        return table[0][1]
    for (h0, p0), (h1, p1) in zip(table, table[1:]):
        if h >= h1:
            u = (h0 - h) / (h0 - h1)
            return p0 + (p1 - p0) * u
    return table[-1][1]


def auto_fstop(D, fov_deg, px540, behind=12.0):
    """f-stop that blurs a background `behind` studs past the focus plane by px540 px (at 540 wide)."""
    if px540 <= 0.05:
        return 0.0
    f = 12.0 / math.tan(math.radians(fov_deg) / 2)     # mm, 24 mm sensor height
    Dm, Db = D * 1000.0, (D + behind) * 1000.0
    coc_mm = px540 * (RES[0] / 540.0) / RES[1] * 24.0
    N = f * f * (Db - Dm) / (coc_mm * Db * max(Dm - f, 1.0))
    return max(0.02, min(64.0, N))


dof_table = LOOK.get("dof")
use_dof = DOF > 0 or (DOF == 0 and bool(dof_table))
cam.data.dof.use_dof = use_dof
if DOF > 0:
    cam.data.dof.aperture_fstop = DOF

# ------------------------------------------------------------------ raised floors: feet stand ON curbs, rugs and platforms
def _floor_under(x, y, dg):
    """Top of the floor (0..0.65) under a pair of feet at (x, y): the place only, not props or people."""
    best = 0.0
    for dx, dy in ((0, 0), (0.7, 0.3), (-0.7, 0.3), (0.7, -0.3), (-0.7, -0.3)):
        z = 0.7
        for _k in range(6):
            ok, loc, n_, _i, ob, _m = scene.ray_cast(dg, (x + dx, y + dy, z), (0, 0, -1), distance=z + 0.05)
            if not ok:
                break
            if ob is not None and ob.name in SET_OBJS and n_[2] > 0.5:
                best = max(best, loc[2])
                break
            z = loc[2] - 0.01
    return best


def _raise_feet():
    dg = bpy.context.evaluated_depsgraph_get()
    memo = {}
    for name in rigs:
        zs = [fr["actors"].get(name) for fr in frames]
        if name in HOLES or not any(z and abs(z["loc"][2]) < 0.6 for z in zs):
            continue
        off, last = [], None
        for st in zs:
            if st and st["loc"][2] < 0.9:
                k = (round(st["loc"][0] * 8), round(st["loc"][1] * 8))
                if k not in memo:
                    memo[k] = _floor_under(k[0] / 8, k[1] / 8, dg)
                last = memo[k]
            off.append(last)
        first = next((o for o in off if o is not None), 0.0)
        off = [first if o is None else o for o in off]
        if max(off) < 0.03:
            continue
        for i, st in enumerate(zs):
            if st:                                     # never below the step, eased over the two frames around it
                w = off[max(0, i - 1): i + 2]
                st["loc"] = [st["loc"][0], st["loc"][1], st["loc"][2] + max(off[i], sum(w) / len(w))]


_raise_feet()

# ------------------------------------------------------------------ keyframes (one per frame for everything)
dof_log = []
for i, fr in enumerate(frames):
    f = i + 1
    c = fr["cam"]
    cam.location = c["pos"]
    cam.rotation_quaternion = cam_quat(c["pos"], c["target"], c["roll"])
    cam.data.angle = math.radians(c["fov"])
    cam.data.shift_x, cam.data.shift_y = c["sx"], c["sy"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.keyframe_insert("shift_x", frame=f)
    cam.data.keyframe_insert("shift_y", frame=f)
    if use_dof:
        D = (Vector(c["pos"]) - Vector(c["target"])).length
        cam.data.dof.focus_distance = D
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        if DOF == 0:
            h = 2 * D * math.tan(math.radians(c["fov"]) / 2)
            px = _interp(dof_table, h)
            N = auto_fstop(D, c["fov"], px)
            cam.data.dof.aperture_fstop = N if N > 0 else 64.0
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
            dof_log.append((f, round(h, 1), round(px, 1), round(N, 2)))
    for name, st in fr["actors"].items():
        rig = rigs[name]
        r = rig["root"]
        r.location = st["loc"]
        r.rotation_euler = (0, 0, st["yaw"])
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
        r.hide_render = not st.get("vis", True)
        r.keyframe_insert("hide_render", frame=f)
        for part, e in st["joints"].items():
            j = rig["joints"][part]
            j.rotation_mode = JOINT_ORDER.get(part, "XYZ")
            j.rotation_euler = e
            j.keyframe_insert("rotation_euler", frame=f)
if dof_log:
    print("DOF (frame, framed h, px, f-stop):", dof_log[:: max(1, len(dof_log) // 8)])


# visibility of children follows root via a handler (hide_render does not inherit)
def _apply_frame(scn, *_):
    i = max(0, min(len(frames) - 1, scn.frame_current - 1))
    fr = frames[i]
    for name, st in fr["actors"].items():
        vis = st.get("vis", True)
        for ob in rigs[name]["collection"].objects:
            ob.hide_render = not vis
        t_now = (scn.frame_current - 1) / data["fps"]
        for objs, t0, t1 in HELD.get(name, []):
            show = vis and t0 <= t_now <= t1
            for o in objs:
                o.hide_render = not show
        if name in HOLES:
            root, objs = HOLES[name]
            depth = -st["loc"][2]
            show = vis and depth > 0.25   # a running bounce dips ~0.1: no pit for that
            for o in objs:
                o.hide_render = not show
            if show:
                rad = 1.35 + 0.25 * min(1.0, depth / 2.0) + 0.25 * st.get("girth", 0.0)
                root.location = (st["loc"][0], st["loc"][1], HOLE_Z.get((name, scn.frame_current), 0.0))
                root.scale = (rad, rad, 1.0)
        if name in BUGS:
            _bug_update(name, st, vis, t_now)
        if name in SCARS:
            _n = int(st.get("scar", 0))
            for _k, _objs in enumerate(SCARS[name]):
                for _o in _objs:
                    _o.hide_render = (not vis) or _k >= _n
        if name in BELLY:
            g = st.get("girth", 0.0)
            BELLY[name].hide_render = (not vis) or g < 0.03
            BELLY[name].scale = (1.0 + 0.22 * g, 1.0 + 1.25 * g, 0.92 - 0.05 * g)   # x wide, y = belly out
        fn = st.get("face")
        if name in face_nodes:
            node, orig = face_nodes[name]
            node.image = (face_image(fn) if fn else None) or orig   # None = the avatar's own face
    bsets.update_effects(scn.frame_current, data, fr)
    bsets.update_cutaways(fr["cam"]["pos"], fr["cam"].get("target"))
    bsets.apply_shot_hides(fr.get("cut", 0), (scn.frame_current - 1) / data["fps"])   # per shot, never mid-shot


bsets.build_effects(data)
bsets.precompute_shot_hides(frames, data["fps"])
HOLE_Z = {}                         # (actor, frame) -> floor height under that actor's hole
for _fi, _fr in enumerate(frames):
    for _n in HOLES:
        _st = _fr["actors"].get(_n)
        if _st and _st["loc"][2] < -0.08:
            HOLE_Z[(_n, _fi + 1)] = _ground_z(_st["loc"][0], _st["loc"][1])
bpy.app.handlers.frame_change_pre.append(_apply_frame)

# linear interpolation between the per-frame keys (motion blur samples between frames)
for ob in list(bpy.data.objects) + [cam.data]:
    ad = getattr(ob, "animation_data", None)
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                if fc.data_path == "hide_render":
                    continue
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except AttributeError:  # Blender 5 layered actions
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "hide_render":
                                for kp in fc.keyframe_points:
                                    kp.interpolation = "CONSTANT"
                                continue
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"

if os.environ.get("CLIP_CHECK"):                 # tools/clip_check.py: look for things going through things, draw nothing
    import clip_scan
    clip_scan.scan(scene, cam, rigs, HELD, data, os.environ["CLIP_CHECK"], int(os.environ.get("CLIP_STEP", "2")))
    print("RENDERED none (clip check)")
    sys.exit(0)

os.makedirs(outdir, exist_ok=True)
scene.render.filepath = os.path.join(outdir, "")
scene.render.use_file_extension = True
print("LOOK", LOOK["name"], "quality", QUALITY, "dof", "auto" if DOF == 0 else DOF)
MAX_MB = int(os.environ.get("RENDER_MAX_MB", "3900"))   # Linux: software drawing leaks memory every frame; stop cleanly at this
if MAX_MB and os.path.exists("/proc/self/status"):       # size and let run.py start a fresh process at the next frame


    def _mem_guard(sc_, *_):
        mb = int(next(l for l in open("/proc/self/status") if l.startswith("VmRSS")).split()[1]) / 1024
        maps = sum(1 for _ in open("/proc/self/maps"))       # Linux allows 65530 memory maps; software drawing leaks ~1700 a frame
        if (mb > MAX_MB or maps > 60000) and sc_.frame_current < sc_.frame_end:
            print("PART DONE at frame", sc_.frame_current, "%d MB" % mb, flush=True)
            os._exit(0)
    bpy.app.handlers.render_write.append(_mem_guard)
bpy.ops.render.render(animation=True)
print("RENDERED", scene.frame_start, scene.frame_end, "->", outdir)
