"""lava_tunnel: the secret tunnel under the Moon (saved set). A huge rock tube along y (radius 26), glowing crystals, floor
flat round the stage. Look keys: "symbols": true (alien writing glows on the walls), "exit": true (stars at the far end,
y -190), "crack": true (a bottomless crack across the floor, y -34..-14)."""
import moon_kit as MK
import sets as S
from sets import Batch


def build(rng, lk):
    crack = lk.get("crack")
    MK.tube(26, -200 if lk.get("exit") else -330, 70, seed=3, crack=(-36, -14) if crack else None)
    C = [("#4fe3ff", "lt_c1"), ("#b07bff", "lt_c2"), ("#ff7ac8", "lt_c3")]
    for i in range(34):
        sx = -1 if i % 2 else 1
        y = 14 - i * 6.4 + rng.uniform(-2, 2)
        x = sx * rng.uniform(15.5, 20.5)
        if crack and -40 < y < -10:
            continue
        col, nm = C[i % 3]
        B = Batch("lt_cryst")
        for j in range(5):
            h = rng.uniform(2.2, 7.5) * (1 if j else 1.3)
            B.cone((x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.6, 1.6), -.4), .8, .08, h, MK.em(nm, col, 1.7), sides=6)
        S.occluder(B.build(shadows=False)) if y > -4 else B.build(shadows=False)
    for (x, y, c) in ((-15, -4, "#4fe3ff"), (15, -20, "#b07bff"), (-14, -52, "#ff7ac8"), (15, -84, "#4fe3ff"), (-12, -124, "#b07bff"), (0, 16, "#eef2ff")):
        S.point((x, y, 9), c, 5200 if y < 10 else 9500, 3)
    if lk.get("symbols"):
        for i in range(9):
            for sx in (-1, 1):
                MK.glyph((sx * 21.2, 6 - i * 13, 11), 4.2, yaw=-sx * 90 * .8, seed=i * 2 + (sx > 0))
        MK.glyph((0, -30, 15), 7.5, yaw=0, seed=0) if lk.get("big") else None
    if lk.get("exit"):
        q = S.plane("lt_out", -60, -60, 60, 60, 0, S.emit_mat("lt_night", "#070a18", 1.0))
        q.rotation_euler = (1.5708, 0, 0)
        q.location = (0, -204, 10)
        D = Batch("lt_stars")
        for i in range(90):
            D.box((rng.uniform(-26, 26), -203, rng.uniform(0, 27)), (.35, .1, .35), MK.em("lt_star", "#ffffff", 6), yaw=0)
        D.build(shadows=False)
        S.point((0, -190, 10), "#cfe4ff", 30000, 6)
