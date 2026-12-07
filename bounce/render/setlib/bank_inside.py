"""bank_inside: inside the Pennyworth bank, after hours (saved set; metadata in bank_inside.json). Warm lamp light.

Marble checker floor with a purple carpet runner, dark wood panels, cream walls with gold trim. The Banker's big
desk sits left of centre (top x -7..1, y -6.6..-3.4, z 2.6: plan props "on": "bank_desk"), a green banker's lamp on
it. On the back wall (y -12): a framed portrait of the Banker and a gold "$" crest; the vault opening at x 4..11.2,
z 0..7.4, with the vault room behind it (gold piles, lit). The vault door itself is the plan prop "vault_door" at
[4.0, -11.6, 0] (yaw 0 shut, -100 open) and the lever is "vault_lever" at [12.6, -11.5, 2.6]. A side door on the left
wall (x -16) at y 2. Indoor: every wall and the ceiling are cutaways.
Built for "the case of the shrinking coins" (2026-12-06).
"""
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -16.0, 16.0, -12.0, 10.0, 12.0
    VX0, VX1, VZ = 4.0, 11.2, 7.4                               # vault opening in the back wall
    plane("bi_floor", X0 - 40, Y0 - 40, X1 + 40, Y1 + 40, 0.0, K.checker_mat("bi_marble", "#efe9dc", "#c9bfa8", 3.0))
    R = Batch("bi_rug")
    R.box((-3.0, 1.0, 0.05), (10.0, 14.0, 0.1), mat("bi_rug", "#6b21a8", 0.9))
    R.box((-3.0, 1.0, 0.06), (9.0, 13.0, 0.1), mat("bi_rug2", "#7e22ce", 0.9))
    R.build(shadows=False)
    wall, panel = mat("bi_wall", "#f3e8d0", 0.8), mat("bi_panel", "#5b3a1e", 0.6)
    gold, trim = mat("bi_gold", "#f5b81c", 0.3), mat("bi_trim", "#7a4a24", 0.6)

    def wall_group(name, center, size, p, n, extra=None, hole=None):
        B = Batch(name)
        cx, cy = center
        if hole:                                                # back wall around the vault opening
            for (a0, a1, z0, z1) in ((X0, VX0, 0, H), (VX1, X1, 0, H), (VX0, VX1, VZ, H)):
                B.box(((a0 + a1) / 2, cy, (z0 + z1) / 2), (a1 - a0, size[1], z1 - z0), wall)
            for (a0, a1) in ((X0, VX0 - 0.6), (VX1 + 0.6, X1)):
                B.box(((a0 + a1) / 2, cy + 0.3, 1.8), (a1 - a0, size[1], 3.6), panel)
        else:
            B.box((cx, cy, H / 2), (size[0], size[1], H), wall)
            B.box((cx, cy, 1.8), (size[0] + 0.02, size[1] + 0.3, 3.6), panel)
        if hole:                                                # gold rail stops at the vault opening
            for (a0, a1) in ((X0, VX0 - 0.7), (VX1 + 0.7, X1)):
                B.box(((a0 + a1) / 2, cy, 3.7), (a1 - a0, size[1] + 0.4, 0.25), gold)
        else:
            B.box((cx, cy, 3.7), (size[0] + 0.04, size[1] + 0.4, 0.25), gold)
        B.box((cx, cy, H - 0.4), (size[0] + 0.04, size[1] + 0.5, 0.6), trim)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        y = Y0 + 0.35
        B.box((-6.0, y, 7.6), (4.4, 0.25, 5.2), gold)                                  # portrait frame
        B.box((-6.0, y + 0.1, 7.6), (3.8, 0.1, 4.6), mat("bi_portrait", "#4c1d95", 0.7))
        B.box((-6.0, y + 0.18, 8.4), (1.5, 0.08, 1.5), mat("bi_face", "#f2c9a0", 0.7))     # the Banker's face
        B.box((-6.0, y + 0.18, 9.35), (1.6, 0.08, 0.5), mat("bi_hat", "#111827", 0.6))
        B.box((-6.0, y + 0.18, 6.4), (2.6, 0.08, 1.8), mat("bi_vest", "#7e22ce", 0.6))
        B.box((VX0 - 0.35, Y0 + 0.5, VZ / 2), (0.7, 1.2, VZ + 0.6), mat("bi_steel", "#6b7280", 0.3))   # vault frame
        B.box((VX1 + 0.35, Y0 + 0.5, VZ / 2), (0.7, 1.2, VZ + 0.6), mat("bi_steel", "#6b7280", 0.3))
        B.box(((VX0 + VX1) / 2, Y0 + 0.5, VZ + 0.3), (VX1 - VX0 + 1.4, 1.2, 0.6), mat("bi_steel", "#6b7280", 0.3))
        B.box(((VX0 + VX1) / 2, Y0 + 0.55, VZ + 1.6), (6.0, 0.3, 1.4), mat("bi_vsign", "#1e1b4b", 0.5))
        B.box((13.8, Y0 + 0.3, 2.6), (1.6, 0.2, 2.6), mat("bi_leverplate", "#374151", 0.4))   # behind the lever

    def left(B):                                                # side door at y 2
        B.box((X0 + 0.3, 2.0, 3.2), (0.3, 3.4, 6.4), trim)
        B.box((X0 + 0.4, 2.0, 3.1), (0.2, 2.8, 6.0), mat("bi_door", "#3f2a1a", 0.6))
        B.box((X0 + 0.55, 3.0, 3.0), (0.2, 0.2, 0.2), gold)
        B.box((X0 + 0.3, -6.0, 6.6), (0.25, 4.2, 4.6), trim)                          # night window
        B.box((X0 + 0.4, -6.0, 6.6), (0.15, 3.6, 4.0), emit_mat("bi_night", "#1e3a8a", 0.6))

    wall_group("bi_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back, hole=True)
    wall_group("bi_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("bi_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("bi_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    K.text("VAULT", ((VX0 + VX1) / 2, Y0 + 0.75, VZ + 1.6), 0.95, "#facc15")

    # the vault room behind the opening: steel walls, shelves of gold, coin heaps (lit warm)
    V = Batch("bi_vault")
    steel = mat("bi_vsteel", "#9ca3af", 0.35)
    V.box(((VX0 + VX1) / 2, Y0 - 8.5, VZ / 2 + 1), (VX1 - VX0 + 6, 0.5, VZ + 2), steel)
    for x in (VX0 - 3.2, VX1 + 3.2):
        V.box((x, Y0 - 4.5, VZ / 2 + 1), (0.5, 8.5, VZ + 2), steel)
    V.box(((VX0 + VX1) / 2, Y0 - 4.5, VZ + 2.2), (VX1 - VX0 + 7, 9, 0.4), steel)
    V.box(((VX0 + VX1) / 2, Y0 - 4.5, 0.03), (VX1 - VX0 + 6, 8.6, 0.06), mat("bi_vfloor", "#6b7280", 0.4))
    for z in (2.0, 4.2):
        V.box(((VX0 + VX1) / 2, Y0 - 8.0, z), (VX1 - VX0 + 4, 1.0, 0.2), steel)
        for k in range(7):
            V.box((VX0 - 1 + k * 1.3, Y0 - 8.0, z + 0.45), (1.1, 0.7, 0.7), gold)       # gold bars
    for (x, y, r) in ((5.5, Y0 - 5.0, 1.7), (9.5, Y0 - 6.0, 2.0), (7.6, Y0 - 3.2, 1.3)):
        V.cone((x, y, 0.0), r, 0.2, r * 0.9, gold, sides=10)                              # coin heaps
    V.build()
    S.point(((VX0 + VX1) / 2, Y0 - 4.0, 6.0), "#ffd27a", 260.0, 1.0)

    # the Banker's desk + green banker's lamp, money bags, a coin-counting scale
    D = Batch("bi_desk")
    wood, wood2 = mat("bi_wood", "#7a3e1d", 0.55), mat("bi_wood2", "#5b2d14", 0.6)
    D.box((-3.0, -5.0, 2.4), (8.4, 3.6, 0.4), wood)                                      # top at z 2.6
    D.box((-3.0, -5.0, 1.1), (8.0, 3.2, 2.2), wood2)
    D.box((-3.0, -3.38, 1.2), (6.8, 0.06, 1.6), mat("bi_desk_panel", "#6b3418", 0.6))
    D.box((-3.0, -3.33, 1.2), (1.0, 0.05, 0.4), gold)
    D.cone((-6.2, -6.0, 2.6), 0.35, 0.3, 1.4, gold, sides=10)                             # lamp
    D.box((-6.2, -5.7, 4.2), (2.0, 0.9, 0.5), emit_mat("bi_lampshade", "#16a34a", 1.2))
    for (x, y) in ((-12.0, -9.0), (-10.4, -9.6), (-13.4, -6.4), (-13.8, -4.6)):
        D.cone((x, y, 0.0), 0.9, 0.5, 1.6, mat("bi_bag", "#c8a26a", 0.9), sides=9)       # money bags
        D.cone((x, y, 1.6), 0.5, 0.15, 0.5, mat("bi_bag", "#c8a26a", 0.9), sides=9)
        D.box((x, y + 0.85, 0.9), (0.6, 0.05, 0.6), mat("bi_bagmark", "#166534", 0.7))
    D.build()
    S.point((-6.2, -5.0, 3.9), "#ffe2a8", 180.0, 0.6)                                    # lamp glow on his face

    C = Batch("bi_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 80, Y1 - Y0 + 80, 0.4), mat("bi_ceiling", "#efe4cc", 0.8))
    C.box((-2.0, -2.0, H - 0.3), (3.0, 3.0, 0.4), gold)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((-2.0, -2.0, H - 0.6), (8.0, 8.0), 520.0, "#ffe9c4", shadow=True, square=True)
    S.point((0, 6.0, 7.0), "#fff1dc", 140.0, 1.0)
