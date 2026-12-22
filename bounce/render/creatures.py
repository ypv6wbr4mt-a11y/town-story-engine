"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z")
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8)
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "moss_bear", "paper_moth", "glass_tiger",
          "storm_jelly", "magnet_giant")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    if isinstance(k, ShadowKit):                        # a silhouette: just two glowing slits
        for sx in (-1, 1):
            k.box((r * 2, 0.2, r), (sx * x0, y + 0.1, z), "#d05cff", rot=(0, sx * 18, 0), emit=9.0, bevel=0.03)
        return
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k):
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                         # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50"):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                         # snout
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                        # mouth
    k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                         # tongue
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


# ------------------------------------------------------------------ one key (2026-12-22): the aliens the keys unlock.
# Any of them with ":shadow" is a black silhouette with glowing purple eyes ("moss_bear:shadow").

class ShadowKit(proplib.Kit):
    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        eye = emit >= 4.0
        return super()._ob(bm, "#d05cff" if eye else "#07030f", loc, rot, 0.95, 9.0 if eye else 0.0, bevel, smooth)


def moss_bear(k):
    """A baker turned into a giant moss bear: shaggy green body, mushrooms and flowers, a tiny chef hat. About 7 tall."""
    g, g2, br = "#4c9a3a", "#6fbf4a", "#6b4a2f"
    for sx in (-1, 1):
        k.box((1.35, 1.5, 1.9), (sx * 0.95, 0, 0.95), g, bevel=0.3, rough=0.95)
        k.box((1.45, 1.9, 0.5), (sx * 0.95, 0.2, 0.25), br, bevel=0.15, rough=0.9)
        k.box((1.15, 1.25, 3.0), (sx * 2.15, 0.35, 3.3), g, rot=(-28, sx * -14, 0), bevel=0.3, rough=0.95)
        k.box((1.25, 1.35, 0.8), (sx * 2.45, 1.15, 2.0), br, bevel=0.2, rough=0.9)
        k.sphere(0.48, (sx * 0.95, 0.1, 7.0), g, scale=(1, 0.6, 1), rough=0.95)
        k.sphere(0.26, (sx * 0.95, 0.35, 7.0), "#d8a06a", scale=(1, 0.5, 1))
    k.box((3.6, 2.5, 3.2), (0, 0, 3.2), g, bevel=0.6, rough=0.95)
    k.box((2.1, 0.3, 2.0), (0, 1.22, 3.0), "#a6d676", bevel=0.2, rough=0.95)
    k.box((2.6, 2.2, 2.0), (0, 0.35, 5.75), g2, bevel=0.55, rough=0.95)
    k.box((1.2, 0.7, 0.8), (0, 1.6, 5.35), "#d8b98a", bevel=0.2)
    k.box((0.5, 0.25, 0.32), (0, 1.98, 5.6), "#1a1410", bevel=0.1)
    _eyes(k, 0.65, 1.42, 6.05, r=0.3)
    for (x, y, z) in ((-1.5, 0.9, 4.7), (1.4, 1.0, 4.4), (-1.0, 1.2, 2.2), (1.2, 1.2, 2.0), (0.2, 0.9, 4.8), (-0.8, -0.3, 6.8)):
        k.sphere(0.42, (x, y, z), g2, scale=(1.2, 0.8, 0.7), rough=1.0)
    for (x, y, z, c) in ((-1.7, 0.5, 4.95, "#ff6b6b"), (1.7, 0.4, 4.95, "#ffd23f"), (1.0, 1.35, 3.9, "#ff9ad5")):
        k.cyl(0.1, 0.4, (x, y, z), "#f4ead2")
        k.sphere(0.32, (x, y, z + 0.25), c, scale=(1, 1, 0.6), rough=0.5)
    k.cyl(0.55, 0.5, (0, 0.2, 6.95), "#ffffff")
    k.sphere(0.75, (0, 0.2, 7.4), "#ffffff", scale=(1, 1, 0.65), rough=0.8)


def paper_moth(k):
    """A postman turned into a moth with folded letter-paper wings, stamps and airmail stripes. About 5 tall, 9 wide."""
    k.box((1.2, 1.1, 2.6), (0, 0, 2.2), "#e9d9b6", bevel=0.35, rough=0.9)
    k.box((1.3, 1.2, 0.2), (0, 0, 1.7), "#c0392b", bevel=0.05)
    k.box((1.3, 1.2, 0.2), (0, 0, 2.3), "#2c5fb3", bevel=0.05)
    k.box((1.5, 1.3, 1.25), (0, 0.15, 4.0), "#f5ead0", bevel=0.35, rough=0.9)
    k.box((1.6, 1.0, 0.35), (0, 0.1, 4.75), "#2c5fb3", bevel=0.1)
    k.box((1.1, 0.6, 0.12), (0, 0.75, 4.6), "#1f447f", bevel=0.04)
    _eyes(k, 0.4, 0.82, 4.05, r=0.3)
    _antennae(k, 0.35, 0.3, 4.8, "#8a6b3d", "#ffd23f", length=1.0)
    for sx in (-1, 1):
        for (cx, cz, w, h, a, c) in ((2.35, 3.6, 3.4, 2.5, 18, "#fffaf0"), (1.95, 1.75, 2.5, 1.8, -20, "#f3e6c8")):
            k.box((w, 0.12, h), (sx * cx, -0.25, cz), c, rot=(0, sx * -a, sx * 14), emit=0.35, bevel=0.03, rough=0.95)
            for j in range(3):
                k.box((w * 0.66, 0.05, 0.09), (sx * cx, -0.12 - 0.02 * j, cz + 0.42 - j * 0.38), "#7f8fb5",
                      rot=(0, sx * -a, sx * 14), bevel=0)
        k.box((0.7, 0.08, 0.8), (sx * 3.4, 0.12, 4.4), "#e0475b", rot=(0, sx * -18, sx * 14), bevel=0.02)


def glass_tiger(k):
    """A see-through-looking glass tiger: icy facets, white stripes, burning eyes. About 6 long, 4 tall."""
    ice, deep, hot = "#8fe9ff", "#38b6e8", "#ffffff"
    k.box((1.9, 4.0, 1.7), (0, -0.3, 2.3), ice, emit=0.5, rough=0.04, bevel=0.3)
    k.box((1.8, 1.7, 1.6), (0, 2.2, 3.2), ice, emit=0.55, rough=0.04, bevel=0.35)
    k.box((1.1, 0.8, 0.7), (0, 3.2, 2.85), hot, emit=0.5, rough=0.05, bevel=0.15)
    k.box((0.4, 0.2, 0.25), (0, 3.62, 3.1), "#0b3550", bevel=0.06)
    for sx in (-1, 1):
        k.box((0.5, 0.25, 0.3), (sx * 0.5, 3.06, 3.5), "#ffb31f", rot=(0, sx * 16, 0), emit=8.0, bevel=0.05)
        k.cyl(0.36, 0.7, (sx * 0.62, 1.95, 4.25), deep, r2=0.05, sides=4, emit=0.5, bevel=0)
        k.cyl(0.1, 0.45, (sx * 0.32, 3.5, 2.35), hot, rot=(180, 0, 0), r2=0.02, sides=6, emit=1.2, bevel=0)
        for y in (1.1, -1.7):
            k.box((0.65, 0.75, 1.9), (sx * 0.72, y, 0.95), ice, emit=0.45, rough=0.05, bevel=0.15)
            k.box((0.75, 1.0, 0.35), (sx * 0.72, y + 0.15, 0.18), hot, emit=0.6, bevel=0.1)
        for y in (-1.8, -0.8, 0.2, 1.2):
            k.box((0.12, 0.3, 1.2), (sx * 0.97, y, 2.45), deep, rot=(18, 0, 0), emit=1.4, bevel=0.02)
    for y in (-1.8, -0.8, 0.2):
        k.box((1.5, 0.3, 0.12), (0, y, 3.18), deep, emit=1.4, bevel=0.02)
    for i in range(4):
        k.box((0.35, 0.9, 0.35), (0, -2.5 - i * 0.55, 2.7 + i * 0.5), ice if i % 2 else deep, rot=(-40, 0, 0), emit=0.7, bevel=0.1)


def storm_jelly(k):
    """A thundercloud jellyfish: glowing dome, lightning inside, long tentacles. About 8 tall (float it with "hover")."""
    k.sphere(2.3, (0, 0, 6.0), "#6a5cff", scale=(1, 1, 0.75), emit=0.9, rough=0.15)
    k.torus(2.1, 0.35, (0, 0, 5.4), "#a58bff", emit=1.2)
    for (x, y, z, r) in ((-1.2, 0.8, 7.2, 0.9), (0.9, 0.6, 7.5, 1.0), (0.0, -0.6, 7.9, 1.0)):
        k.sphere(r, (x, y, z), "#3b3566", scale=(1.2, 1, 0.7), rough=1.0)
    _eyes(k, 0.75, 2.02, 5.95, r=0.42)
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, y = 1.5 * math.cos(a), 1.5 * math.sin(a)
        for j in range(5):
            k.box((0.3, 0.3, 1.05), (x + 0.22 * math.sin(j * 1.7 + i), y, 4.8 - j * 0.9), "#9f8bff" if j % 2 else "#6fe3ff",
                  rot=(0, 16 * math.cos(j * 1.7 + i), 0), emit=1.6, bevel=0.08)
    for sx in (-1, 1):
        for (dx, z, a) in ((0, 5.0, 35), (0.35, 4.1, -35), (0.1, 3.2, 35), (0.5, 2.3, -35)):
            k.box((0.28, 0.2, 1.25), (sx * (2.5 + dx), 0.5, z), "#fff04a", rot=(0, sx * a, 0), emit=8.0, bevel=0.02)


def magnet_giant(k):
    """A steel giant with two huge red horseshoe magnets for fists. About 9 tall."""
    st, st2, red, tip = "#59627c", "#7e89a8", "#e3263a", "#e9eef7"
    for sx in (-1, 1):
        k.box((1.3, 1.5, 2.8), (sx * 1.0, 0, 1.4), st, bevel=0.15, rough=0.3)
        k.box((1.6, 2.2, 0.6), (sx * 1.0, 0.3, 0.3), st2, bevel=0.15, rough=0.3)
        k.box((1.0, 1.0, 2.2), (sx * 2.7, 0.5, 5.0), st2, rot=(-38, 0, 0), bevel=0.12, rough=0.3)
        k.box((2.0, 1.0, 0.9), (sx * 2.8, 1.7, 3.9), red, bevel=0.2, rough=0.3)               # horseshoe magnet
        for q in (-1, 1):
            k.box((0.65, 1.6, 0.9), (sx * 2.8 + q * 0.68, 2.7, 3.9), red, bevel=0.12, rough=0.3)
            k.box((0.67, 0.6, 0.92), (sx * 2.8 + q * 0.68, 3.75, 3.9), tip, bevel=0.06, rough=0.2, emit=0.4)
        k.sphere(0.85, (sx * 2.3, 0, 6.4), st, rough=0.3)
        k.box((0.55, 0.15, 0.32), (sx * 0.5, 1.12, 8.0), "#6fe3ff", emit=8.0, bevel=0.04)
    k.box((3.8, 2.2, 3.4), (0, 0, 4.6), st, bevel=0.3, rough=0.3)
    k.cyl(0.75, 0.3, (0, 1.15, 5.0), "#6fe3ff", rot=(90, 0, 0), emit=5.0)
    k.box((2.2, 2.0, 1.8), (0, 0.1, 7.8), st2, bevel=0.25, rough=0.3)
    k.box((1.3, 0.12, 0.25), (0, 1.12, 7.3), "#1b2030", bevel=0.03)
    for (x, z, a) in ((-1.6, 9.0, 30), (1.7, 8.9, -25), (3.9, 5.6, 50)):
        k.box((0.15, 0.15, 0.9), (x, 0.4, z), "#c9d2e6", rot=(0, a, 0), bevel=0.02)


ALIENS = dict(moss_bear=moss_bear, paper_moth=paper_moth, glass_tiger=glass_tiger, storm_jelly=storm_jelly,
              magnet_giant=magnet_giant)


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = (ShadowKit if arg == "shadow" else proplib.Kit)("bug_" + style)
    if style in ALIENS:
        ALIENS[style](k)
    elif style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":
        firefly(k)
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":
        dog(k)
    elif style == "gatekeeper":                      # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
