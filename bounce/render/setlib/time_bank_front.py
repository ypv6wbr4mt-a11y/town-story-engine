"""time_bank_front: the plaza in front of the Time Bank at night (saved set; metadata in time_bank_front.json).
Built for "time is money".

A sleek glass skyscraper (x -20..20, front face y -24, 150 tall) with cyan mullions and floor bands, a bright glass
lobby at street level, sliding glass doors at x -3.4..3.4 (the plan props "glass_door" slide; the opening is
always lit behind them), and a big neon "TIME BANK" sign over the entrance (z 12). A glowing entrance mat with planters either side (y -24..-18),
two neon light poles, a wet plaza, neon city blocks left and right, neon strips over the side streets and the
city skyline behind. Actors stand on the plaza around the origin; the doors are 20 studs behind them.
"""
import math

import sets as S
import sets_school as K
import neon_kit as N
from sets import Batch

FRONT_Y = -24.0


def build(rng, lk):
    N.wet_ground(-600, -600, 600, 600, name="tb_plaza", tint="#22233a")
    G = Batch("tb_entry")
    G.box((0, FRONT_Y + 3.0, 0.03), (16, 6.0, 0.04), N.m("tb_mat", "#2c3050", 0.3))
    G.box((0, FRONT_Y + 6.0, 0.05), (16.4, 0.3, 0.06), N.em("tb_step_glow", N.NEON["cyan"], 3.0))
    for sx in (-1, 1):
        G.box((sx * 13.0, FRONT_Y + 2.5, 0.6), (10.0, 2.4, 1.2), N.m("tb_planter", "#1b1e33", 0.4))
        G.box((sx * 13.0, FRONT_Y + 2.5, 1.3), (9.6, 2.0, 0.3), N.m("tb_hedge", "#1f5f4a", 0.8))
        G.box((sx * 13.0, FRONT_Y + 3.75, 0.9), (10.0, 0.1, 0.2), N.em("tb_planter_glow", N.NEON["purple"], 3.0))
    G.build()

    # the tower: glass body + mullions + floor bands
    W0, W1, H, D = -20.0, 20.0, 150.0, 34.0
    glass = N.m("tb_glass", "#10294a", 0.08, spec=1.0)
    T = Batch("tb_tower")
    T.box((0, FRONT_Y - D / 2, H / 2), (W1 - W0, D, H), glass)
    T.box((0, FRONT_Y - D / 2, H + 1.5), (W1 - W0 - 4, D - 4, 3), N.m("tb_cap", "#0c1424", 0.4))
    T.build()
    L = Batch("tb_lines")
    mull = N.em("tb_mull", "#38d9ff", 2.4)
    band = N.em("tb_band", "#1f6fa8", 1.6)
    for x in range(-18, 20, 3):
        L.box((x, FRONT_Y + 0.08, H / 2 + 6), (0.18, 0.12, H - 12), mull)
    for z in range(16, int(H), 4):
        L.box((0, FRONT_Y + 0.1, z), (W1 - W0, 0.12, 0.16), band)
    for x in (W0, W1):                                       # bright corner edges
        L.box((x, FRONT_Y + 0.1, H / 2), (0.45, 0.45, H), N.em("tb_edge", N.NEON["cyan"], 6.0))
    # random lit offices behind the glass
    lit = [N.em("tb_office", "#7cc8ff", 1.3), N.em("tb_office2", "#ffe0a0", 1.2)]
    for z in range(16, int(H) - 4, 4):
        for x in range(-17, 18, 3):
            if rng.random() < 0.35:
                L.box((x + 1.5, FRONT_Y - 0.4, z + 2), (2.6, 0.1, 3.4), rng.choice(lit))
    L.build(shadows=False)

    # lobby: bright glass box z 0..10, the door opening x -3.4..3.4
    lob = Batch("tb_lobby")
    lobby = N.em("tb_lobby", "#bfe9ff", 1.5)
    lob.box((-11.5, FRONT_Y - 0.2, 5.5), (15.0, 0.2, 9.0), lobby)
    lob.box((11.5, FRONT_Y - 0.2, 5.5), (15.0, 0.2, 9.0), lobby)
    lob.box((0, FRONT_Y - 0.2, 9.0), (8.0, 0.2, 2.0), lobby)
    lob.box((0, FRONT_Y - 1.5, 4.0), (6.8, 0.2, 8.0), N.em("tb_inside", "#e6f7ff", 2.2))   # light through the doors
    lob.box((0, FRONT_Y + 0.15, 10.1), (40.0, 0.3, 0.3), N.em("tb_lobby_line", N.NEON["cyan"], 5.0))
    for x in (-3.6, 3.6):
        lob.box((x, FRONT_Y + 0.1, 4.0), (0.3, 0.3, 8.0), N.m("tb_door_frame", "#0c1424", 0.3))
    lob.box((0, FRONT_Y + 0.1, 8.1), (7.5, 0.3, 0.3), N.m("tb_door_frame", "#0c1424", 0.3))
    lob.build(shadows=False)
    # the sign
    N.sign("TIME BANK", (0, FRONT_Y + 0.5, 12.6), 2.6, N.NEON["pink"], panel="#0a0a18")
    S.box("tb_hourglass", (0, FRONT_Y + 0.4, 21.5), (3.0, 0.3, 0.3), N.em("tb_hg", N.NEON["amber"], 6.0), bevel=0)
    for (zz, ww) in ((19.0, 3.0), (24.0, 3.0)):
        S.box("tb_hg_bar", (0, FRONT_Y + 0.4, zz), (ww, 0.3, 0.3), N.em("tb_hg", N.NEON["amber"], 6.0), bevel=0)
    for sx in (-1, 1):
        S.box("tb_hg_side", (sx * 0.75, FRONT_Y + 0.4, 21.5), (0.3, 0.3, 5.0), N.em("tb_hg", N.NEON["amber"], 6.0),
              yaw=0).rotation_euler = (0, math.radians(sx * 32), 0)
    S.point((0.0, FRONT_Y + 6.0, 11.0), N.NEON["pink"], 2200.0, 3.0)
    S.point((0.0, FRONT_Y + 3.0, 4.0), "#bfe9ff", 1200.0, 2.0)
    S.point((-9.0, 4.0, 10.0), N.NEON["cyan"], 1600.0, 2.0)
    S.point((9.0, 2.0, 10.0), N.NEON["purple"], 1600.0, 2.0)
    N.glow_streak(0, FRONT_Y + 10, 14.0, 14.0, N.NEON["pink"], alpha=0.16)
    N.glow_streak(0, FRONT_Y + 7, 7.0, 10.0, "#bfe9ff", alpha=0.18)

    P = Batch("tb_poles")
    for x in (-12.0, 12.0):
        N.lamp_post(P, x, -10.0, N.NEON["cyan"], h=10.0)
        P.box((x, -10.0, 0.6), (2.6, 2.6, 1.2), N.m("tb_planter", "#1b1e33", 0.4))
        P.box((x, -10.0, 1.3), (2.2, 2.2, 0.3), N.m("tb_hedge", "#1f5f4a", 0.8))
    S.occluder(P.build())

    # neighbouring blocks left and right + side street strips
    B, Wn = Batch("tb_side_body"), Batch("tb_side_win")
    for sx in (-1, 1):
        N.tower(B, Wn, sx * 46, -30, 30, 40, rng.uniform(60, 90), rng, faces=("+y", "-x" if sx > 0 else "+x"),
                lit=0.55, crown=N.NEON["purple"])
        N.tower(B, Wn, sx * 50, 30, 30, 30, rng.uniform(40, 70), rng, faces=("+y", "-x" if sx > 0 else "+x", "-y"),
                lit=0.55, crown=N.NEON["pink"])
    B.build()
    Wn.build(shadows=False)
    for j, y in enumerate((-6, 6, 18)):
        for sx in (-1, 1):
            N.strip(sx * 31, y - 8, sx * 22, y + 8, 16.0, [N.NEON["pink"], N.NEON["cyan"], N.NEON["purple"]][j], sag=1.2)
    N.sign("OPEN 24H", (-31.0, -10.0, 7.0), 1.4, N.NEON["cyan"], yaw=0)
    N.sign("ARCADE", (33.0, -10.0, 7.0), 1.4, N.NEON["purple"], yaw=0)
    N.skyline(rng, -90, -260, -300, 300, hmin=60, hmax=170)
    N.skyline(rng, 110, 60, -300, 300, hmin=40, hmax=110, faces=("-y",))
