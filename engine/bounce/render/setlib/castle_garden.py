"""castle_garden: the princess's garden behind the castle (saved set 2026-12-04; metadata in castle_garden.json).

Actors on the lawn around the origin. The royal frog pond sits right behind them: an oval stone-rimmed pond centred
at (0, -11) (water level z = 0.45, inner radius 8 x 6 studs). The castle rises behind the pond (front wall at y = -34):
pale stone, round towers with blue cone roofs, pink banners, a big arched door. Hedges with roses frame the garden;
the iron BACK GATE is on screen-left in the side hedge (gate centre (-24, -6), opening along y). A gravel path runs from
the camera side to the castle door, round the pond. Lamp posts, benches, flower beds, pines and hills far away.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, grass_mat

POND = (0.0, -11.0)
POND_RX, POND_RY = 8.0, 6.0


def _oval(B, cx, cy, rx, ry, z0, h, m, n=40):
    """Flat oval slab (prism) from z0 to z0 + h, built as n wedge boxes would be blocky: use a cone frustum scaled."""
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for k in range(n):
        a = 2 * math.pi * k / n
        vs.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z0))
    for k in range(n):
        a = 2 * math.pi * k / n
        vs.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z0 + h))
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((o + k, o + k2, o + n + k2, o + n + k))
    fs.append(tuple(o + n + k for k in range(n)))
    fs.append(tuple(o + k for k in reversed(range(n))))


def _ring(B, cx, cy, rxo, ryo, rxi, ryi, z0, h, m, n=48):
    """Flat oval ring (rim) from z0 to z0 + h: outer wall, inner wall, top and bottom."""
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for (rx, ry) in ((rxo, ryo), (rxi, ryi)):
        for z in (z0, z0 + h):
            for k in range(n):
                a = 2 * math.pi * k / n
                vs.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
    ob, ot, ib, it = o, o + n, o + 2 * n, o + 3 * n
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((ob + k, ob + k2, ot + k2, ot + k))          # outer wall
        fs.append((ib + k2, ib + k, it + k, it + k2))          # inner wall
        fs.append((ot + k, ot + k2, it + k2, it + k))          # top
        fs.append((ob + k2, ob + k, ib + k, ib + k2))          # bottom


def _tower(B, x, y, r, h, stone, roof, sides=16):
    B.cone((x, y, 0), r, r, h, stone, sides=sides)
    B.cone((x, y, h), r + 0.6, r + 0.6, 1.0, stone, sides=sides)
    B.cone((x, y, h + 1.0), r + 1.0, 0.0, r * 2.2, roof, sides=sides)


def build(rng, lk):
    import realmats as R                                                  # realistic surfaces (2026-12-05)
    S.REAL = True
    grass = R.photo("cg_grass", "grass", tile=4.5, tint="#5f8f34", tint_mix=0.18, bright=0.98, normal=1.2)
    plane("cg_lawn", -900, -900, 900, 900, 0.0, grass)
    gravel = R.gravel("cg_gravel")
    stone = R.stone_blocks("cg_stone")
    stone_dk = R.stone_blocks("cg_stone_dk", "#a99f8b", "#958b77", "#7a705e", block=(1.4, 0.7))
    roof = R.slate_roof("cg_roof")
    pink = R.fabric("cg_banner", "#e8559e")
    gold = R.metal("cg_gold", "#e0ac3c", 0.28)
    wood = R.wood("cg_wood")
    glass = R.glass("cg_glass")
    water = R.water("cg_water")
    water_dk = R.stone_blocks("cg_water_deep", "#2a3a2e", "#223026", "#18221b", block=(1.2, 0.6), dirt=False)
    iron = R.metal("cg_iron", "#2a2d31", 0.45)
    hedge = R.photo("cg_hedge", "grass", tile=1.6, tint="#2c7a2a", tint_mix=0.55, bright=0.95, tri=True, normal=1.0)
    hedge2 = R.photo("cg_hedge2", "grass", tile=1.5, tint="#3a8c33", tint_mix=0.55, bright=1.0, tri=True, normal=1.0)
    rose = mat("cg_rose", "#c8143c", 0.55)
    rose2 = mat("cg_rose2", "#f2a0c8", 0.55)

    G = Batch("cg_ground")
    G.box((0, 14.0, 0.03), (6.0, 30.0, 0.06), gravel)                    # path from the camera side
    _oval(G, POND[0], POND[1], POND_RX + 3.2, POND_RY + 3.0, 0.0, 0.06, gravel)   # gravel ring round the pond
    G.box((0, -27.5, 0.03), (8.0, 12.0, 0.06), gravel)                   # path to the castle door
    G.build()

    P = Batch("cg_pond")
    _ring(P, POND[0], POND[1], POND_RX + 0.9, POND_RY + 0.9, POND_RX + 0.45, POND_RY + 0.45, 0.0, 0.62, stone_dk)
    _ring(P, POND[0], POND[1], POND_RX + 0.5, POND_RY + 0.5, POND_RX - 0.05, POND_RY - 0.05, 0.0, 0.72, stone)
    _oval(P, POND[0], POND[1], POND_RX, POND_RY, -0.6, 0.62, water_dk)              # pond bed, under the water
    P.build()
    W = Batch("cg_water")
    _oval(W, POND[0], POND[1], POND_RX - 0.05, POND_RY - 0.05, 0.45, 0.03, water)
    W.build(shadows=False)
    L = Batch("cg_pads")                                                 # a few big lily pads near the rim
    pad = R.photo("cg_pad", "grass", tile=1.5, tint="#2f8a3c", tint_mix=0.6, bright=0.9, rough=0.5, normal=0.4)
    for (x, y, r) in ((-6.0, -8.5, 1.0), (5.8, -7.8, 0.9), (-3.0, -15.2, 1.1), (4.0, -15.6, 0.8)):
        _oval(L, x, y, r, r, 0.48, 0.04, pad, n=16)
    L.build()

    # ---- the castle (behind the pond)
    Y0 = -34.0
    C = Batch("castle")
    C.box((0, Y0 - 8, 9.0), (64.0, 16.0, 18.0), stone)                  # main keep wall
    for x in range(-31, 32, 3):                                           # battlements
        C.box((x, Y0 - 0.6, 18.8), (1.6, 1.4, 1.6), stone)
    C.box((0, Y0 - 8, 24.0), (20.0, 12.0, 12.0), stone)                  # central hall block
    for x in range(-9, 10, 3):
        C.box((x, Y0 - 2.4, 30.8), (1.6, 1.4, 1.6), stone)
    C.box((0, Y0 + 0.2, 5.5), (10.0, 0.6, 11.0), stone_dk)                # door surround
    C.box((0, Y0 + 0.45, 4.8), (7.6, 0.3, 9.6), wood)                     # big door
    C.box((0, Y0 + 0.65, 4.8), (0.25, 0.2, 9.6), iron)
    for x in (-24, -16, -8, 8, 16, 24):                                   # windows (two rows)
        for z in (7.0, 13.5):
            C.box((x, Y0 + 0.15, z), (2.6, 0.3, 3.6), stone_dk)
            C.box((x, Y0 + 0.3, z), (2.0, 0.2, 3.0), glass)
    for x in (-5, 5):
        C.box((x, Y0 - 1.9, 25.0), (2.2, 0.3, 3.6), glass)
    _tower(C, -32.0, Y0 - 2.0, 5.0, 26.0, stone, roof)
    _tower(C, 32.0, Y0 - 2.0, 5.0, 26.0, stone, roof)
    _tower(C, -12.0, Y0 - 4.0, 3.6, 34.0, stone, roof)
    _tower(C, 12.0, Y0 - 4.0, 3.6, 34.0, stone, roof)
    _tower(C, 0.0, Y0 - 12.0, 4.2, 42.0, stone, roof)
    C.build()
    BN = Batch("cg_banners")
    for x in (-20.0, -4.0, 4.0, 20.0):                                    # pink banners with a gold crown band
        BN.box((x, Y0 + 0.3, 13.0), (3.0, 0.2, 8.0), pink)
        BN.box((x, Y0 + 0.42, 15.0), (1.6, 0.1, 1.0), gold)
    for (x, y, h) in ((-32.0, Y0 - 2.0, 26.0 + 1.0 + 11.0), (32.0, Y0 - 2.0, 38.0), (0.0, Y0 - 12.0, 52.2),
                      (-12.0, Y0 - 4.0, 42.9), (12.0, Y0 - 4.0, 42.9)):
        BN.box((x, y, h + 2.0), (0.2, 0.2, 4.0), iron)                    # flag poles + pink pennants
        BN.box((x + 1.3, y, h + 3.3), (2.4, 0.1, 1.3), pink)
    BN.build()

    # ---- hedges (side walls) with the back gate on screen-left
    H = Batch("cg_hedges")
    for side in (-1, 1):
        x = side * 26.0
        for y0, y1 in ((-30.0, -9.0), (-3.0, 14.0)) if side < 0 else ((-30.0, 14.0),):
            H.box((x, (y0 + y1) / 2, 2.6), (3.0, y1 - y0, 5.2), hedge)
            H.box((x, (y0 + y1) / 2, 5.4), (3.2, y1 - y0 + 0.2, 0.6), hedge2)
    H.box((-13.0, -31.0, 2.6), (24.0, 3.0, 5.2), hedge)                  # back hedges by the castle
    H.box((13.0, -31.0, 2.6), (24.0, 3.0, 5.2), hedge)
    H.build()
    RS = Batch("cg_roses")
    for side in (-1, 1):
        for y in range(-29, 14, 2):
            if side < 0 and -9.5 < y < -2.5:
                continue
            RS.box((side * 24.4, y + rng.uniform(-0.4, 0.4), rng.uniform(1.5, 4.5)), (0.5, 0.5, 0.5),
                   rose if rng.random() < 0.6 else rose2)
    RS.build()
    GT = Batch("cg_gate")                                                 # the back gate: stone posts, iron bars
    for y in (-9.4, -2.6):
        GT.box((-26.0, y, 3.6), (2.0, 1.2, 7.2), stone)
        GT.box((-26.0, y, 7.5), (2.4, 1.6, 0.6), stone_dk)
    for i in range(11):
        y = -8.4 + i * 0.6
        hgt = 5.6 + 0.9 * math.sin(math.pi * i / 10)
        GT.box((-26.0, y, hgt / 2), (0.16, 0.16, hgt), iron)
    for z in (1.0, 4.6):
        GT.box((-26.0, -6.0, z), (0.2, 6.6, 0.2), iron)
    GT.box((-26.0, -6.0, 7.4), (0.3, 1.0, 0.8), gold)
    GT.box((-26.0, -6.0, 9.0), (0.3, 5.4, 1.4), stone_dk)               # sign board: one readable name per side
    GT.build()
    K.text("BACK GATE", (-26.2, -6.0, 8.7), 0.9, "#f6c43e", rot=(math.radians(90), 0, math.radians(-90)))  # outside
    K.text("BACK GATE", (-25.8, -6.0, 8.7), 0.9, "#f6c43e", rot=(math.radians(90), 0, math.radians(90)))   # inside

    # ---- props (free-standing ones hide when they would block the subject)
    for x in (-14.0, 14.0):
        K.place("lamp", (x, 6.0, 0.05), yaw=180, scale=0.9, occ=True)
        K.place("park_bench", (x * 1.25, -4.0, 0.0), yaw=180 if x > 0 else 180, occ=True)
    for (x, y) in ((-18.0, -20.0), (18.0, -20.0), (-20.0, 8.0), (20.0, 8.0)):
        K.place("flowers", (x, y, 0.05), yaw=rng.uniform(0, 360), scale=0.9, occ=True)
    for (x, y) in ((-22.0, -26.0), (22.0, -26.0), (-21.0, 12.0), (21.0, 12.0)):
        K.place("bush", (x, y, 0.05), yaw=rng.uniform(0, 360), scale=0.5, occ=True)
    leaf = R.photo("cg_leaf", "grass", tile=2.0, tint="#24602c", tint_mix=0.4, bright=0.8, tri=True)
    trunk = R.wood("cg_trunk", "#5a3a22", "#3b2615")
    T = Batch("cg_trees")
    for i in range(80):                                                   # low-poly pines all around, off the lens
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(55, 170)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > 0 and abs(x) < 30 + 0.35 * y:
            continue
        if -60 < y < -20 and abs(x) < 44:
            continue
        S.lowpoly_pine(T, x, y, rng.uniform(2.2, 3.8), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()
    hill = R.photo("cg_hill", "grass", tile=14.0, tint="#5a8a3a", tint_mix=0.3, bright=0.95, normal=0.5)
    HL = Batch("cg_hills")
    for (x, y, r, h) in ((-120.0, -190.0, 70.0, 40.0), (60.0, -210.0, 90.0, 55.0), (180.0, -160.0, 60.0, 35.0),
                         (-200.0, -120.0, 50.0, 30.0)):
        HL.cone((x, y, 0), r, r * 0.35, h, hill, sides=18)
    HL.build(shadows=False)
    if lk.get("grass_blades"):                                            # cine looks: real blades on the lawn
        def skip(x, y):
            if abs(x) < 3.3 and -1.0 < y < 30.0:                          # path from the camera side
                return True
            if ((x - POND[0]) / (POND_RX + 3.4)) ** 2 + ((y - POND[1]) / (POND_RY + 3.2)) ** 2 < 1.0:
                return True
            return abs(x) < 4.3 and y < -20.0                             # path to the castle door
        S.grass_blades((-30.0, -26.0, 30.0, 30.0), skip, density=75.0)
