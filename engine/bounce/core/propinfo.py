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
    # pigs fly (2026-12-04)
    "tomato_bed":   dict(size=(6.0, 3.0, 3.4)),
    "tomato_splat": dict(size=(7.0, 4.6, 1.0)),
    "leaf_blower":  dict(size=(0.9, 3.2, 0.9), hand=True),
    "mail_crate":   dict(size=(2.9, 2.9, 2.6)),
    "hot_air_balloon": dict(size=(11.0, 11.0, 21.0)),
    "pig_balloon":  dict(size=(6.0, 6.0, 3.0)),        # basket only: the envelope floats far overhead
    "pig_balloon_empty": dict(size=(6.0, 6.0, 3.0)),
    "wear_helmets": dict(size=(1.8, 1.8, 1.6), hand=True),       # worn on the head (blender_render: wear_*)
    "wear_goggles": dict(size=(1.4, 1.4, 0.5), hand=True),
    "news_mic":     dict(size=(0.7, 0.7, 1.9), hand=True),
    # frog pond (2026-12-04)
    "wear_tiara":   dict(size=(1.4, 1.4, 0.9), hand=True),
    "wear_crown":   dict(size=(1.4, 1.4, 1.0), hand=True),
    "wear_knight_helm": dict(size=(1.6, 1.6, 2.0), hand=True),
    "wear_shades":  dict(size=(1.4, 1.4, 0.4), hand=True),
    # The Hush (2026-12-11)
    "balloons":     dict(size=(3.4, 3.4, 9.2)),
    "party_banner": dict(size=(12.4, 0.2, 9.1)),
    "cake":         dict(size=(2.2, 2.2, 1.4)),
    "party_table":  dict(size=(6.0, 3.0, 3.0)),
    "stroller":     dict(size=(2.6, 4.6, 4.2)),
    "bread_loaf":   dict(size=(1.0, 2.2, 0.9), hand=True),
    "calendar_wall": dict(size=(2.4, 0.2, 2.8)),
    "cricket":      dict(size=(0.5, 1.0, 0.6)),
    "windowsill":   dict(size=(4.0, 0.4, 6.9)),
    "kitchen_counter": dict(size=(10.2, 2.6, 3.3)),
    "wear_clown_nose": dict(size=(0.4, 0.4, 0.4), hand=True),
    "wear_clown_hair": dict(size=(3.0, 1.2, 1.2), hand=True),
    "hush": dict(size=(5.8, 4.6, 15.4)),
    "brass_bell": dict(size=(1.1, 1.1, 1.6), hand=True),
    "black_book": dict(size=(1.3, 0.2, 0.9), hand=True),
    "notice_page": dict(size=(1.6, 0.2, 2.1)),
    "notice_page_scribbled": dict(size=(1.6, 0.2, 2.1)),
    "bathtub": dict(size=(7.0, 3.6, 3.4)),
    "blanket_pile": dict(size=(6.0, 3.4, 4.6)),
    "pillow": dict(size=(2.0, 0.6, 1.3), hand=True),
    "flashlight": dict(size=(0.6, 0.6, 1.5), hand=True),
    "photo_frame": dict(size=(1.5, 0.2, 1.9), hand=True),
    "hammer": dict(size=(1.0, 0.3, 1.9), hand=True),
    "clock_tower": dict(size=(7.6, 7.6, 34.6)),
    "tv_set": dict(size=(3.6, 2.4, 5.0)),
    "wisp_gold": dict(size=(1.0, 1.6, 1.3)),
    "wisp_blue": dict(size=(0.9, 1.4, 1.1)),
    "tally_1": dict(size=(0.8, 0.2, 0.7), hand=True),
    "tally_2": dict(size=(0.8, 0.2, 0.7), hand=True),
    "tally_3": dict(size=(0.8, 0.2, 0.7), hand=True),
    "tally_many": dict(size=(0.9, 0.2, 1.5), hand=True),
    "hush_lean": dict(size=(5.8, 4.6, 15.0)),
    "hush_reach": dict(size=(5.8, 4.6, 15.0)),
    "hush_look_up": dict(size=(5.8, 4.6, 15.4)),
    "hush_sit": dict(size=(5.8, 4.6, 10.0)),
    "hush_open": dict(size=(5.8, 4.6, 15.4)),
    "hush_flashback": dict(size=(5.8, 4.6, 15.4)),
    "umbrella":     dict(size=(6.6, 6.6, 5.6), hand=True, grip=(0.0, -0.3, -1.7)),       # juno_shadow 2026-12-07
    "umbrella_broken": dict(size=(5.0, 3.0, 5.0), hand=True, grip=(0.0, -0.3, -1.7)),
    "stage_light":  dict(size=(3.4, 3.4, 4.6)),
    "stage_light_base": dict(size=(3.4, 3.4, 4.6)),             # same light, origin at the bottom
    "stage_light_smashed": dict(size=(5.0, 5.0, 2.5)),
    "fountain":     dict(size=(5.4, 5.4, 8.3)),       # the tiered centre (r 2.7, to z 8.3); the basin (r 6.3) is only 1.9 high
    "dodgeball":    dict(size=(1.5, 1.5, 1.5), hand=True),
    "wear_hoodie":  dict(size=(2.0, 2.0, 2.0), hand=True),
    "wear_cape":    dict(size=(3.2, 1.6, 4.0), hand=True),       # magician's cape (worn, hangs from the neck)
    "shadow_tendril": dict(size=(1.4, 11.5, 3.6)),
    "magic_wand":   dict(size=(0.2, 0.2, 2.0), hand=True),
    "smoke_bomb":   dict(size=(0.9, 0.9, 1.3), hand=True),
    "receipt":      dict(size=(0.8, 0.1, 1.5), hand=True),
    "folding_chair": dict(size=(1.2, 0.3, 2.2), hand=True),
    "pond_net":     dict(size=(1.2, 5.8, 0.6), hand=True, grip=(0.0, 0.0, -1.7)),
    "chair_rows":   dict(size=(23.0, 9.0, 3.0)),
    "armor_empty":  dict(size=(3.8, 1.6, 5.8)),
    "pond_frogs":   dict(size=(14.0, 10.0, 0.8)),
    "pet_van":      dict(size=(13.5, 6.8, 5.2)),
    "pet_box":      dict(size=(2.3, 2.3, 1.8)),
    "pet_box_open": dict(size=(2.6, 2.6, 2.4)),
    "tv_rig":       dict(size=(1.6, 2.4, 4.7)),
    "stage_spot":   dict(size=(8.0, 5.0, 0.8)),
    # frozen minute (2026-12-05)
    "lunch_table":  dict(size=(10.0, 6.2, 3.1)),     # bench behind it at y -2.4; place it at (0, -0.5) in cafeteria
    "fries":        dict(size=(0.62, 0.42, 1.0), hand=True),
    "clock_classic": dict(size=(2.4, 0.5, 2.4)),      # wall clocks: back on the wall, face toward +y
    "clock_roblox":  dict(size=(2.7, 0.5, 2.7)),
    "clock_wood":    dict(size=(2.4, 0.5, 2.4)),
    "clock_digital": dict(size=(3.4, 0.5, 1.5)),
    # sticky notes (2026-12-07)
    **{"wear_notes%d" % n: dict(size=(1.6, 1.6, 0.6), hand=True) for n in range(43, 48)},
    "wear_note_yellow": dict(size=(0.4, 0.1, 0.4), hand=True),
    "wear_note_yellow_me": dict(size=(0.4, 0.1, 0.4), hand=True),
    "wear_cap_back": dict(size=(1.5, 2.2, 0.9), hand=True),
    "wear_beanie":  dict(size=(1.6, 1.6, 1.2), hand=True),
    "ruler":        dict(size=(0.32, 3.2, 0.05), hand=True),
    "report_card":  dict(size=(1.0, 0.1, 1.3), hand=True),
    "book_open":    dict(size=(1.3, 0.3, 0.9), hand=True),             # cursed_chair 2026-12-08
    "book_closed":  dict(size=(0.7, 0.25, 0.9), hand=True),
    "football":     dict(size=(0.55, 0.85, 0.55), hand=True),
    "clipboard":    dict(size=(0.9, 0.1, 1.2), hand=True),
    # giant_crush (10 Dec 2026)
    "wear_witch_hat": dict(size=(2.7, 2.7, 2.6), hand=True),
    "wear_army_helmet": dict(size=(1.9, 1.9, 1.0), hand=True),
    "megaphone":    dict(size=(1.3, 2.0, 1.3), hand=True),
    "scroll_curse": dict(size=(1.9, 0.3, 2.2), hand=True),
    "net_roll":     dict(size=(2.4, 0.9, 0.9), hand=True),
    "net_big":      dict(size=(16.5, 16.5, 1.3)),
    "news_heli":    dict(size=(11.0, 12.0, 5.2)),
    "goalpost":     dict(size=(9.4, 2.0, 14.5)),
    "note_window":  dict(size=(1.05, 0.1, 1.05), hand=True),
    "note_cake":    dict(size=(1.05, 0.1, 1.05), hand=True),
    "note_hamster": dict(size=(1.05, 0.1, 1.05), hand=True),
    "note_dontlike": dict(size=(1.05, 0.1, 1.05), hand=True),
    "note_me":      dict(size=(1.05, 0.1, 1.05), hand=True),
    "yellow_notes": dict(size=(1.0, 0.6, 0.9), hand=True),
    "desk_notes":   dict(size=(3.2, 2.2, 1.9)),
    "glass_shards": dict(size=(10.0, 6.5, 1.0)),
    "case_broken":  dict(size=(8.0, 0.2, 2.0)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1),
                  "lunch_table": (-4.8, -1.9, 4.8, 0.9, 3.1)},     # the lunch_table prop placed at (0, -0.5)
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "cafeteria": {"lunch%d" % (i + 1): (x, -2.9, 0.0, 1.6) for i, x in enumerate((-3.0, -1.0, 1.0, 3.0))},  # lunch_table bench
    "gym": dict({"front%d" % (i + 1): (-12.0 + 3 * i, -9.4, 180.0, 1.6) for i in range(9)},       # juno_shadow
                **{"row2_%d" % (i + 1): (-12.0 + 3 * i, -6.4, 180.0, 1.6) for i in range(9)}),
    "classroom": {"desk%d" % (j * 4 + i + 1): (x, y, 0.0, 1.55)                    # juno_shadow 2026-12-07
                  for j, y in enumerate((-1.5, -7.5)) for i, x in enumerate((-9.0, -3.0, 3.0, 9.0))},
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
    if set_name not in SEATS and set_name.endswith("_night"):
        set_name = set_name[:-6]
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
    if set_name not in SURFACES and set_name.endswith("_night"):
        set_name = set_name[:-6]
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
