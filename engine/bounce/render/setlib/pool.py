"""pool: the school's outdoor swimming pool (saved set 2026-12-08 for cursed_chair; metadata in pool.json).

Pool basin x -13..13, y -17..-3 (water surface z -0.45, floor -4.5): someone standing IN the water at (x, -9) should
be sunk ~2.6 (plan "belly": false). The deck (concrete) is everything else at z 0; actors stand on it at y > -2.
The red-brick school wall with windows is behind the pool (y = -30), a chain fence around, a lifeguard chair at
screen-right, a diving board at the far end, lane ropes on the water. Daytime look cine_day.
"""
import math

import realmats as R
import sets as S
from sets import Batch, mat, emit_mat, plane, grass_mat, concrete_mat, _brick_mat

PX0, PX1, PY0, PY1 = -13.0, 13.0, -17.0, -3.0
WATER_Z, FLOOR_Z = -0.45, -4.5


def build(rng, lk):
    S.REAL = True
    lawn = grass_mat("pl_lawn")                                  # four pieces: no lawn over the pool hole
    plane("pl_lawn_l", -900, -900, PX0, 900, -0.02, lawn)
    plane("pl_lawn_r", PX1, -900, 900, 900, -0.02, lawn)
    plane("pl_lawn_n", PX0, PY1, PX1, 900, -0.02, lawn)
    plane("pl_lawn_f", PX0, -900, PX1, PY0, -0.02, lawn)
    deck = concrete_mat("pl_deck")
    D = Batch("pl_deck")
    W = 22.0                                                     # deck margin around the pool
    D.box(((PX0 - W + PX0) / 2, (PY0 + PY1) / 2, -0.1), (W, PY1 - PY0 + 2 * W, 0.2), deck)
    D.box(((PX1 + W + PX1) / 2, (PY0 + PY1) / 2, -0.1), (W, PY1 - PY0 + 2 * W, 0.2), deck)
    D.box((0, (PY1 + PY1 + W) / 2, -0.1), (PX1 - PX0, W, 0.2), deck)
    D.box((0, (PY0 - W + PY0) / 2, -0.1), (PX1 - PX0, W, 0.2), deck)
    D.build()
    # basin: glossy light-blue tiles, white coping round the edge, dark lane lines on the floor
    tiles = R.wall_tiles("pl_tiles", "#7cc6e8", "#e6f4fb", tile=(0.8, 0.8))
    cope = mat("pl_coping", "#f4f1ea", 0.35)
    T = Batch("pl_basin")
    depth = -FLOOR_Z
    T.box((0, (PY0 + PY1) / 2, FLOOR_Z - 0.1), (PX1 - PX0, PY1 - PY0, 0.2), tiles)
    T.box((PX0 - 0.1, (PY0 + PY1) / 2, FLOOR_Z / 2), (0.2, PY1 - PY0, depth), tiles)
    T.box((PX1 + 0.1, (PY0 + PY1) / 2, FLOOR_Z / 2), (0.2, PY1 - PY0, depth), tiles)
    T.box((0, PY0 - 0.1, FLOOR_Z / 2), (PX1 - PX0, 0.2, depth), tiles)
    T.box((0, PY1 + 0.1, FLOOR_Z / 2), (PX1 - PX0, 0.2, depth), tiles)
    for (cx, cy, sx, sy) in ((0, PY1 + 0.5, PX1 - PX0 + 2, 1.0), (0, PY0 - 0.5, PX1 - PX0 + 2, 1.0),
                             (PX0 - 0.5, (PY0 + PY1) / 2, 1.0, PY1 - PY0), (PX1 + 0.5, (PY0 + PY1) / 2, 1.0, PY1 - PY0)):
        T.box((cx, cy, 0.05), (sx, sy, 0.3), cope)
    lane = mat("pl_lane", "#1e3a8a", 0.3)
    for x in (-8.0, -2.7, 2.7, 8.0):
        T.box((x, (PY0 + PY1) / 2, FLOOR_Z + 0.02), (0.5, PY1 - PY0 - 3, 0.02), lane)
    T.build()
    water = R.pool_water("pl_water")                             # realistic: clear, reflective, real waves
    R.ocean_surface("pl_water", PX0 + 0.05, PY0 + 0.05, PX1 - 0.05, PY1 - 0.05, WATER_Z, water)
    # lane ropes: red/white floats
    L = Batch("pl_ropes")
    red, white = mat("pl_float_r", "#dc2626", 0.4), mat("pl_float_w", "#f8fafc", 0.4)
    for x in (-5.35, 0.0, 5.35):
        y = PY0 + 0.6
        k = 0
        while y < PY1 - 0.6:
            L.box((x, y, WATER_Z + 0.05), (0.32, 0.5, 0.32), red if (k // 3) % 2 == 0 else white)
            y += 0.55
            k += 1
    L.build(shadows=False)
    # ladder (screen-left near corner), diving board (far end), lifeguard chair (screen-right)
    steel = mat("pl_steel", "#d4d4d8", 0.15)
    G = Batch("pl_gear")
    for dx in (-0.6, 0.6):
        G.box((PX0 + 2.0 + dx, PY1 + 0.6, 1.2), (0.15, 0.15, 2.4), steel)
        G.box((PX0 + 2.0 + dx, PY1 - 0.1, -1.2), (0.15, 0.15, 2.6), steel)
    board = mat("pl_board", "#2563eb", 0.4)
    G.box((0.0, PY0 - 2.5, 1.6), (1.6, 1.0, 3.2), mat("pl_board_base", "#e5e7eb", 0.6))
    G.box((0.0, PY0 + 0.6, 3.25), (1.4, 7.0, 0.22), board)
    wood = R.photo("pl_chair_wood", "desk", tile=2.0, tint="#f4efe4", tint_mix=0.7, rough=0.6)
    cx, cy = PX1 + 4.5, -8.0
    for sx in (-1.3, 1.3):
        for sy in (-1.0, 1.0):
            G.box((cx + sx, cy + sy, 3.0), (0.3, 0.3, 6.0), wood)
    G.box((cx, cy, 6.1), (3.0, 2.4, 0.3), wood)
    G.box((cx, cy - 1.1, 7.4), (3.0, 0.25, 2.4), wood)
    G.box((cx, cy, 6.6), (1.6, 1.4, 0.15), mat("pl_cush", "#dc2626", 0.5))
    G.build()
    # loungers on the near deck (screen-right) and a stack of towels
    Lg = Batch("pl_loungers")
    for k, x in enumerate((18.0, 22.5)):
        c = ("#f97316", "#22c55e")[k]
        Lg.box((x, 1.5, 0.7), (2.4, 6.0, 0.25), mat("pl_lounger_" + str(k), c, 0.5))
        Lg.box((x, -1.4, 1.5), (2.4, 0.25, 1.8), mat("pl_lounger_b" + str(k), c, 0.5), -20)
        for sx in (-1.0, 1.0):
            for sy in (-2.6, 2.6):
                Lg.box((x + sx, 1.5 + sy, 0.3), (0.15, 0.15, 0.6), steel)
    Lg.build()
    # chain-link-ish fence (posts + rails) round the pool area
    F = Batch("pl_fence")
    post = mat("pl_post", "#9ca3af", 0.3)
    for k in range(-14, 15):
        F.box((k * 2.8, -24.0, 2.5), (0.2, 0.2, 5.0), post)
    F.box((0, -24.0, 4.9), (80.0, 0.15, 0.15), post)
    F.box((0, -24.0, 2.5), (80.0, 0.06, 4.8), mat("pl_mesh", "#a8b0ba", 0.5, spec=0.2))
    F.build()
    # school wall behind: red brick, two rows of windows (one row of them where kids came flying out of)
    brick = _brick_mat("pl_brick", "#c4523f", "#b14634", "#efe2da", scale=1.4)
    glass = emit_mat("pl_glass", "#bfe3ff", 1.1)
    frame = mat("pl_frame", "#f4f4f4", 0.5)
    Y0 = -32.0
    Bd = Batch("pl_school")
    Bd.box((0, Y0 - 12.0, 12.0), (160.0, 24.0, 24.0), brick)
    Bd.box((0, Y0 + 0.1, 24.6), (161.0, 1.2, 1.2), frame)
    for z in (6.0, 17.6):
        for k in range(-11, 12):
            x = k * 6.4
            Bd.box((x, Y0 + 0.08, z), (4.4, 0.25, 4.6), frame)
            Bd.box((x, Y0 + 0.2, z), (3.8, 0.1, 4.0), glass)
    Bd.build()
    # trees around
    from sets_school import _round_tree
    Tr = Batch("pl_trees")
    leaf, leaf2 = mat("pl_leaf", "#3fa548", 0.8), mat("pl_leaf2", "#5cc24a", 0.8)
    trunk = mat("pl_trunk", "#7a4a2c", 0.9)
    for (x, y) in ((-46.0, -20.0), (46.0, -18.0), (-40.0, 20.0), (44.0, 24.0), (-70.0, 2.0), (72.0, -2.0)):
        _round_tree(Tr, x, y, rng.uniform(1.2, 1.6), rng.choice((leaf, leaf2)), trunk, rng)
    for i in range(80):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(110, 300)
        _round_tree(Tr, math.cos(a) * r, math.sin(a) * r, rng.uniform(1.8, 3.0), rng.choice((leaf, leaf2)), trunk, rng)
    Tr.build()
