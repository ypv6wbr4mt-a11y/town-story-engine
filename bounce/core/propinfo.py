"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "bike_old":     dict(size=(0.7, 4.6, 2.9)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # shrinking coins (2026-12-06)
    "coin":         dict(size=(0.84, 0.12, 0.84), hand=True),
    "ledger":       dict(size=(1.9, 0.5, 2.4), hand=True),
    "stink_bomb":   dict(size=(0.9, 0.9, 1.15), hand=True),
    "paintbrush":   dict(size=(0.42, 0.22, 2.3), hand=True),
    "donut":        dict(size=(0.96, 0.96, 0.8), hand=True),
    "donut_box":    dict(size=(2.2, 1.6, 0.6), hand=True),
    "broom":        dict(size=(1.5, 0.45, 5.4), hand=True, grip=(0.0, -2.6, -1.7)),
    "hammer":       dict(size=(0.9, 0.35, 1.75), hand=True),
    "mitten":       dict(size=(0.9, 0.5, 1.1), hand=True),
    "lunch":        dict(size=(1.4, 0.7, 1.25), hand=True),
    "coin_pile":    dict(size=(2.6, 2.6, 1.3)),
    "coin_burst":   dict(size=(3.6, 2.4, 3.4)),
    "coin_cart":    dict(size=(4.4, 4.2, 6.4)),
    "ledger_open":  dict(size=(5.0, 3.4, 0.7)),
    "stink_cloud":  dict(size=(8.0, 5.0, 5.6)),
    "trash_can":    dict(size=(2.0, 2.0, 2.9)),
    "statue":       dict(size=(4.4, 4.4, 9.9)),
    "statue_mustache": dict(size=(4.4, 4.4, 9.9)),
    "fence":        dict(size=(8.2, 0.6, 3.4)),
    "vault_door":   dict(size=(7.2, 1.2, 7.4)),
    "vault_lever":  dict(size=(1.0, 0.6, 2.3)),
    # time is money (2026-12-15)
    "bread":        dict(size=(1.5, 0.8, 0.7), hand=True),
    "wrist_timer":  dict(size=(1.3, 0.25, 0.8), hand=True),
    "glass_door":   dict(size=(3.4, 0.3, 7.8)),
    "hover_car":    dict(size=(2.6, 5.8, 2.4)),
    # the 24-hour Moon race (2026-12-28)
    "rover_team": dict(size=(6.4, 10.5, 5.6)),
    "rover_kai": dict(size=(6.4, 10.5, 5.6)),
    "rover_vex": dict(size=(6.4, 10.5, 5.6)),
    "rover_green": dict(size=(6.4, 10.5, 5.6)),
    "rover_white": dict(size=(6.4, 10.5, 5.6)),
    "rover_purple": dict(size=(6.4, 10.5, 5.6)),
    "rover_orange": dict(size=(6.4, 10.5, 5.6)),
    "rover_pink": dict(size=(6.4, 10.5, 5.6)),
    "rover_teal": dict(size=(6.4, 10.5, 5.6)),
    "rover_alien": dict(size=(7.0, 11.5, 5.6)),
    "alien_fleet": dict(size=(112.0, 9.0, 6.0)),
    "hall_door": dict(size=(22.0, 1.2, 16.0)),
    "speed_track": dict(size=(1.0, 1.0, 1.0)),
    "speed_tunnel": dict(size=(1.0, 1.0, 1.0)),
    "sandwich": dict(size=(0.95, 0.9, 0.65), hand=True),
    "track_barrier": dict(size=(12.0, 1.0, 3.6)),
    "barrier_bit": dict(size=(2.8, 0.5, 1.3)),
    "cliff": dict(size=(120.0, 30.0, 70.0)),
    "cliff_slab": dict(size=(22.0, 6.0, 46.0)),
    "alien_towers_0": dict(size=(180.0, 60.0, 120.0)),
    "alien_towers_1": dict(size=(180.0, 60.0, 120.0)),
    "alien_towers_2": dict(size=(180.0, 60.0, 120.0)),
    "alien_towers_3": dict(size=(180.0, 60.0, 120.0)),
    "alien_bubble": dict(size=(1.0, 1.0, 1.0)),
    "kai_statue": dict(size=(13.0, 13.0, 22.0)),
    "alien_screen_off": dict(size=(34.0, 2.0, 27.0)),
    "alien_screen_static": dict(size=(34.0, 2.0, 27.0)),
    "alien_screen_figure": dict(size=(34.0, 2.0, 27.0)),
    "alien_hand": dict(size=(4.0, 14.0, 3.0)),
    "dome_map_12": dict(size=(22.0, 1.5, 22.0)),
    "dome_map_9": dict(size=(22.0, 1.5, 22.0)),
    "dome_map_6": dict(size=(22.0, 1.5, 22.0)),
    "dome_map_3": dict(size=(22.0, 1.5, 22.0)),
    "dome_map_0": dict(size=(22.0, 1.5, 22.0)),
    "glyph_big": dict(size=(5.5, 1.0, 5.5)),
    "air_station": dict(size=(15.0, 8.0, 12.0)),
    "rover_blue":   dict(size=(6.4, 10.5, 5.6)),
    "rover_dark":   dict(size=(6.4, 10.5, 5.6)),
    "rover_blue_parked": dict(size=(6.4, 10.5, 5.6)),
    "rover_dark_parked": dict(size=(6.4, 10.5, 5.6)),
    "kai_helmet_side": dict(size=(2.0, 2.0, 1.95), hand=True, grip=(-0.1, 0.85, -2.35), hold_rot=(0.0, 0.0, 0.0)),
    "rover_gold":   dict(size=(6.4, 10.5, 5.6)),
    "rover_red":    dict(size=(6.4, 10.5, 5.6)),
    "rover_wheel":  dict(size=(1.3, 2.3, 2.3)),
    "dome_city":    dict(size=(84.0, 84.0, 42.0)),
    "dome_city_dark": dict(size=(84.0, 84.0, 42.0)),
    "air_fan":      dict(size=(11.5, 2.4, 12.0)),
    "spanner":      dict(size=(0.8, 0.2, 2.2), hand=True),
    "kai_helmet":   dict(size=(2.0, 2.0, 1.95), hand=True),
    "torch":        dict(size=(0.55, 1.4, 0.5), hand=True),
    "suitcase":     dict(size=(1.7, 0.75, 1.9), hand=True),
    "sofa":         dict(size=(7.6, 3.4, 3.0)),
    "sofa_blue":    dict(size=(7.6, 3.4, 3.0)),
    "steve":        dict(size=(5.6, 3.2, 3.6)),
    "holo_map":     dict(size=(3.0, 3.0, 5.8)),
    "hover_pod":    dict(size=(2.8, 5.6, 2.6)),
    "hover_pod_teal": dict(size=(2.8, 5.6, 2.6)),
    "hover_pod_white": dict(size=(2.8, 5.6, 2.6)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "bank_inside": {"bank_desk": (-7.0, -6.6, 1.0, -3.4, 2.6)},
    "apartment": {"counter": (8.4, -6.4, 10.8, 0.4, 3.2), "bed": (-10.6, -8.0, -6.6, 1.0, 2.6)},
    "neon_street": {"stall": (-11.8, 0.4, -8.8, 5.6, 3.15)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "apartment": {"bed": (-6.6, -2.6, -90.0, 2.5)},
    "rover_cabin": {"cab_l": (-2.75, 0.2, 0.0, 1.35), "cab_r": (2.75, 0.2, 0.0, 1.35), "cab_mid": (0.0, -3.3, 0.0, 2.9), "cab_one": (0.0, 0.2, 0.0, 1.35)},
    "dome_edge": {"ledge1": (-2.7, -4.9, 0.0, 1.4), "ledge2": (2.7, -4.9, 0.0, 1.4)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
