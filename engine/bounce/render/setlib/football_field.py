"""football_field: the town's high-school football field (saved set 2026-12-10 for giant_crush; metadata in
football_field.json). Set "football_field_crowd" = the same field with the stands packed (4,000 people).

Layout (studs; x right, y away from the default camera):
- Playing field (turf, mown stripes, white yard lines every 10, numbers ticks, blue end zones): x -60..60, y -2..52.
  Centre spot (0, 25): the giant sits here. Goalposts at x = +-66.
- Home grandstand along the near long side: 12 rows of aluminium benches, front row y -8 (seat z 1.0), each row
  2.0 deeper (-y) and 1.25 higher; top row y -30, seat z 14.75; railing behind; concrete aisles (stairs) at x = -16
  and 16; press box on top in the middle. A kid standing on row r: place [x, -8 - 2r, yaw, 0, 1.0 + 1.25 r - 0.45].
- Running track (red) round the field, low chain fence, small visitor stands on the far side (y 60..68), four light
  towers, a scoreboard at the +x end, the town (houses, trees, water tower) beyond.
"""
import math

import realmats as R
import sets as S
from sets import Batch, mat, emit_mat, plane, grass_mat, concrete_mat

FX0, FX1, FY0, FY1 = -60.0, 60.0, -2.0, 52.0
ROWS, ROW_Y0, ROW_D, ROW_Z0, ROW_H = 12, -8.0, 2.0, 1.0, 1.25
STAND_X = 46.0
SKINS = ("#f4d3b5", "#e0ac86", "#c68642", "#8d5524", "#f4f4f4", "#ffcc99", "#5a3a22")
SHIRTS = ("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#f97316", "#a855f7", "#ec4899", "#f8fafc", "#111827",
          "#14b8a6", "#1e3a8a", "#b91c1c")
PANTS = ("#1f2937", "#1e3a8a", "#374151", "#6b4f2a", "#111827")


def row_seat(r):
    """(y, z) of the bench top on row r (0 = front)."""
    return ROW_Y0 - ROW_D * r, ROW_Z0 + ROW_H * r


def _person(B, ms, rng, x, y, z, seated=True, yaw=0.0, s=1.0):
    """A low-poly blocky spectator (R6 proportions) facing +y. z = bench top (seated) or ground (standing)."""
    skin, shirt, pants = ms["skin"][rng.randrange(len(SKINS))], ms["shirt"][rng.randrange(len(SHIRTS))], \
        ms["pants"][rng.randrange(len(PANTS))]
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def at(dx, dy):
        return x + dx * c - dy * sn, y + dx * sn + dy * c
    if seated:
        hip = z
        for dx in (-0.5, 0.5):
            px, py = at(dx, 0.5)
            B.box((px, py, hip + 0.5), (0.95, 2.0, 1.0), pants, yaw)          # thighs forward
            px, py = at(dx, 1.4)
            B.box((px, py, hip - 0.5), (0.95, 1.0, 1.4), pants, yaw)          # shins down
    else:
        hip = z + 2.0
        for dx in (-0.5, 0.5):
            px, py = at(dx, 0)
            B.box((px, py, z + 1.0), (0.95, 1.0, 2.0), pants, yaw)
    px, py = at(0, 0)
    B.box((px, py, hip + 1.0), (2.0, 1.0, 2.0), shirt, yaw)                  # torso
    for dx in (-1.5, 1.5):
        ax, ay = at(dx, 0.15)
        B.box((ax, ay, hip + 1.0), (0.95, 1.0, 2.0), shirt if rng.random() < 0.6 else skin, yaw)
    B.box((px, py, hip + 2.6), (1.2, 1.2, 1.2), skin, yaw)                  # head


def build(rng, lk, crowd=False):
    S.REAL = True
    # ---- ground: lawn everywhere, turf field with mown stripes, track
    plane("ff_lawn", -900, -900, 900, 900, -0.03, grass_mat("ff_lawn"))
    turf_a = R.photo("ff_turf_a", "grass", tile=6.0, tint="#4f9a2e", tint_mix=0.55, bright=1.05, normal=0.6)
    turf_b = R.photo("ff_turf_b", "grass", tile=6.0, tint="#62b13a", tint_mix=0.55, bright=1.12, normal=0.6)
    T = Batch("ff_turf")
    k = 0
    x = FX0 - 10
    while x < FX1 + 10:
        T.box((x + 3.0, (FY0 + FY1) / 2, -0.01), (6.0, FY1 - FY0 + 8, 0.02), turf_a if k % 2 == 0 else turf_b)
        x += 6.0
        k += 1
    T.build()
    white = mat("ff_line", "#f8fafc", 0.6)
    L = Batch("ff_lines")
    for i in range(13):                                              # yard lines every 10 studs
        lx = FX0 + 10 * i
        L.box((lx, (FY0 + FY1) / 2, 0.012), (0.35, FY1 - FY0, 0.02), white)
        for yy in (FY0 + 12, FY1 - 12):                              # hash marks
            for j in range(1, 5):
                L.box((lx + 2 * j, yy, 0.012), (0.18, 1.0, 0.02), white)
    for yy in (FY0, FY1):                                            # sidelines
        L.box((0, yy, 0.012), (FX1 - FX0 + 20, 0.4, 0.02), white)
    for xx in (FX0 - 10, FX1 + 10):
        L.box((xx, (FY0 + FY1) / 2, 0.012), (0.4, FY1 - FY0, 0.02), white)
    L.box((0, (FY0 + FY1) / 2, 0.013), (3.0, 3.0, 0.02), mat("ff_logo", "#facc15", 0.6))   # centre logo
    L.build(shadows=False)
    ez = mat("ff_endzone", "#1d4ed8", 0.8)
    E = Batch("ff_endzones")
    for cx in (FX0 - 5, FX1 + 5):
        E.box((cx, (FY0 + FY1) / 2, 0.008), (9.6, FY1 - FY0 - 0.4, 0.02), ez)
    E.build(shadows=False)
    track = R.photo("ff_track", "asphalt", tile=8.0, tint="#b4472f", tint_mix=0.75, bright=1.15, rough=0.9)
    Tr = Batch("ff_track")
    Tr.box((0, FY0 - 4.0, -0.005), (FX1 - FX0 + 44, 6.0, 0.02), track)
    Tr.box((0, FY1 + 4.0, -0.005), (FX1 - FX0 + 44, 6.0, 0.02), track)
    Tr.box((FX0 - 19.0, (FY0 + FY1) / 2, -0.005), (6.0, FY1 - FY0 + 14, 0.02), track)
    Tr.box((FX1 + 19.0, (FY0 + FY1) / 2, -0.005), (6.0, FY1 - FY0 + 14, 0.02), track)
    Tr.build()
    # real grass blades round the centre (the giant sits here), where the camera gets close
    S.grass_blades((-34.0, 2.0, 34.0, 48.0), density=22.0, h=(0.15, 0.45), seed=5, name="ff_blades",
                   base="#2f6a1c", tip="#8fd04a")
    # ---- home grandstand
    alu = R.metal("ff_alu", "#c9ced6", rough=0.32)
    riser = concrete_mat("ff_riser", tint="#b8b4ad")
    steel = R.metal("ff_steel", "#6b7280", rough=0.45)
    G = Batch("ff_stand")
    for r in range(ROWS):
        y, z = row_seat(r)
        G.box((0, y, z - 0.6), (2 * STAND_X, ROW_D, 1.2 if r == 0 else ROW_H + 0.1), riser)
        for x0, x1 in ((-STAND_X, -17.5), (-14.5, 14.5), (17.5, STAND_X)):
            G.box(((x0 + x1) / 2, y + 0.2, z + 0.1), (x1 - x0, 1.1, 0.16), alu)          # bench plank
            G.box(((x0 + x1) / 2, y - 0.7, z - 0.2), (x1 - x0, 0.5, 0.1), alu)          # foot board
    # solid concrete under the rows (no see-through gaps), back wall
    ytop, ztop = row_seat(ROWS - 1)
    for r in range(ROWS):
        y, z = row_seat(r)
        G.box((0, y, (z - 0.6) / 2), (2 * STAND_X, ROW_D, max(0.1, z - 0.6)), riser)
    G.box((0, ytop - 1.4, ztop / 2 + 1.0), (2 * STAND_X + 1, 0.8, ztop + 2.0), riser)
    # stairs in the aisles (half-height steps), hand rails
    for ax in (-16.0, 16.0):
        for r in range(ROWS):
            y, z = row_seat(r)
            G.box((ax, y + 0.5, z - 0.62 - ROW_H / 2 + 0.3), (3.0, 1.0, 0.25), riser)
        G.box((ax - 1.6, (ROW_Y0 + ytop) / 2, (ROW_Z0 + ztop) / 2 + 2.6), (0.12, 0.12, 0.12), steel)
    G.build()
    R_ = Batch("ff_rails")
    ang = math.degrees(math.atan2(ROW_H, ROW_D))
    for ax in (-16.0, 16.0):
        for dx in (-1.6, 1.6):
            L_ = math.hypot(ytop - ROW_Y0, ztop - ROW_Z0)
            # sloped rail approximated by short segments
            n = 12
            for i in range(n):
                y0 = ROW_Y0 - (ROW_Y0 - ytop) * i / n
                z0 = ROW_Z0 + (ztop - ROW_Z0) * i / n
                R_.box((ax + dx, y0 - (ROW_Y0 - ytop) / n / 2, z0 + 2.6), (0.12, (ROW_Y0 - ytop) / n + 0.05, 0.12),
                       steel)
                R_.box((ax + dx, y0, z0 + 1.3), (0.1, 0.1, 2.6), steel)
    for x in range(-46, 47, 4):                                    # top railing
        R_.box((x, ytop - 1.0, ztop + 3.0), (0.12, 0.12, 2.0), steel)
    R_.box((0, ytop - 1.0, ztop + 4.0), (2 * STAND_X, 0.12, 0.12), steel)
    R_.box((0, ROW_Y0 + 1.4, 1.6), (2 * STAND_X, 0.1, 0.1), steel)          # front rail
    for x in range(-46, 47, 4):
        R_.box((x, ROW_Y0 + 1.4, 0.8), (0.1, 0.1, 1.6), steel)
    R_.build()
    # press box on top (middle)
    pb = mat("ff_pressbox", "#e5e7eb", 0.6)
    glass = R.glass("ff_glass", "#1e3348")
    P = Batch("ff_press")
    P.box((0, ytop - 3.0, ztop + 4.5), (22.0, 5.0, 7.0), pb)
    P.box((0, ytop - 0.45, ztop + 5.0), (19.0, 0.2, 3.2), glass)
    P.box((0, ytop - 3.0, ztop + 8.3), (23.0, 6.0, 0.6), mat("ff_pressroof", "#1e3a8a", 0.5))
    P.box((0, ytop - 0.4, ztop + 7.2), (12.0, 0.3, 1.4), mat("ff_sign", "#1d4ed8", 0.5))
    P.box((0, ytop - 0.2, ztop + 7.2), (10.0, 0.1, 0.8), emit_mat("ff_signtxt", "#facc15", 0.8))
    P.build()
    # ---- goalposts (yellow) and benches
    import proplib
    for gx, yaw in ((FX1 + 6.0, 90),):          # only the +x end: the -x one blocked shots of the giant (she faces -x)
        g = proplib.build("goalpost")
        g.location = (gx, (FY0 + FY1) / 2, 0.0)
        g.rotation_euler = (0, 0, math.radians(yaw))
    Bn = Batch("ff_benches")
    for bx in (-24.0, 24.0):
        Bn.box((bx, FY1 + 9.0, 0.9), (14.0, 1.2, 0.2), mat("ff_bench", "#1d4ed8", 0.5))
        for dx in (-6, 0, 6):
            Bn.box((bx + dx, FY1 + 9.0, 0.45), (0.2, 1.0, 0.9), steel)
    Bn.build()
    # ---- low fence round the track
    F = Batch("ff_fence")
    post = R.metal("ff_post", "#9ca3af", rough=0.4)
    for x in range(-86, 87, 4):
        for yy in (FY0 - 7.6, FY1 + 7.6):
            if yy < 0 and abs(x) < 47:
                continue
            F.box((x, yy, 1.2), (0.15, 0.15, 2.4), post)
    F.box((0, FY1 + 7.6, 2.3), (172.0, 0.1, 0.1), post)
    F.box((0, FY1 + 7.6, 1.2), (172.0, 0.04, 2.2), mat("ff_mesh", "#a8b0ba", 0.5, spec=0.2))
    F.build()
    # ---- visitor stands (far side), light towers, scoreboard
    V = Batch("ff_visitor")
    for r in range(6):
        y, z = FY1 + 14.0 + 1.8 * r, 0.8 + 1.0 * r
        V.box((0, y, z / 2), (70.0, 1.8, z), riser)
        V.box((0, y - 0.2, z + 0.08), (70.0, 1.0, 0.16), alu)
    V.build()
    LT = Batch("ff_lights")
    lamp = emit_mat("ff_lamp", "#fff7e0", 0.5)
    for lx, ly in ((-75.0, -16.0), (75.0, -16.0), (-75.0, 72.0), (75.0, 72.0)):
        LT.box((lx, ly, 18.0), (0.9, 0.9, 36.0), steel)
        LT.box((lx, ly, 37.5), (9.0, 1.0, 5.0), mat("ff_lampframe", "#374151", 0.5))
        for i in range(4):
            for j in range(2):
                LT.box((lx - 3.3 + 2.2 * i, ly + (0.55 if ly < 0 else -0.55), 36.3 + 2.4 * j), (1.6, 0.2, 1.6), lamp)
    LT.build()
    SB = Batch("ff_score")
    SB.box((96.0, 25.0, 10.0), (0.8, 0.8, 20.0), steel)
    SB.box((95.2, 25.0, 22.0), (0.8, 22.0, 9.0), mat("ff_scorebox", "#111827", 0.4))
    SB.box((94.7, 25.0, 25.0), (0.2, 18.0, 1.6), emit_mat("ff_scoretxt", "#f8fafc", 0.7))
    for dy in (-6.0, 6.0):
        SB.box((94.7, 25.0 + dy, 21.0), (0.2, 5.0, 3.0), emit_mat("ff_digits", "#f59e0b", 1.4))
    SB.build()
    # ---- the town beyond: houses, trees, water tower
    from maze_kit import houses
    H = Batch("ff_houses")
    spots = []
    for i in range(14):
        spots.append((-130 + 20 * i, 110.0 + rng.uniform(-4, 6), 180, rng.uniform(0.9, 1.2)))
        spots.append((-130 + 20 * i, -75.0 + rng.uniform(-6, 4), 0, rng.uniform(0.9, 1.2)))
    for j in range(6):
        spots.append((-130.0, -50 + 28 * j, 90, 1.0))
        spots.append((130.0, -50 + 28 * j, 270, 1.0))
    houses(H, {"wood": mat("ff_door", "#7a4a2c", 0.7)}, rng, spots)
    H.build()
    from sets_school import _round_tree
    TT = Batch("ff_trees")
    leaf, leaf2 = mat("ff_leaf", "#3fa548", 0.8), mat("ff_leaf2", "#5cc24a", 0.8)
    trunk = mat("ff_trunk", "#7a4a2c", 0.9)
    for i in range(60):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(100, 260)
        x, y = math.cos(a) * r * 1.2, math.sin(a) * r
        if abs(y) < 80 and abs(x) < 110:
            continue
        _round_tree(TT, x, y, rng.uniform(1.8, 3.0), rng.choice((leaf, leaf2)), trunk, rng)
    for x in range(-110, 111, 16):
        _round_tree(TT, x + rng.uniform(-3, 3), 92.0 + rng.uniform(-3, 3), rng.uniform(1.4, 2.0),
                    rng.choice((leaf, leaf2)), trunk, rng)
    TT.build()
    W = Batch("ff_tower")
    tank = R.metal("ff_tank", "#dbe4ee", rough=0.35)
    for dx, dy in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        W.box((-70 + dx, 150 + dy, 14.0), (0.6, 0.6, 28.0), steel)
    W.cone((-70.0, 150.0, 28.0), 8.0, 8.0, 7.0, tank, sides=24)
    W.cone((-70.0, 150.0, 35.0), 8.0, 0.8, 3.0, tank, sides=24)
    W.build()
    # ---- people
    ms = dict(skin=[mat("ff_skin%d" % i, c, 0.6) for i, c in enumerate(SKINS)],
              shirt=[mat("ff_shirt%d" % i, c, 0.7) for i, c in enumerate(SHIRTS)],
              pants=[mat("ff_pants%d" % i, c, 0.7) for i, c in enumerate(PANTS)])
    C = Batch("ff_crowd")
    if crowd:
        for r in range(ROWS):
            y, z = row_seat(r)
            x = -STAND_X + 1.0 + rng.uniform(0, 0.6)
            while x < STAND_X - 1.0:
                keep_free = (r <= 2 and -13.5 < x < 8.5) or (r >= 9 and -18.5 < x < -8.0)   # named kids + Capboy
                if abs(abs(x) - 16.0) > 1.9 and not keep_free and rng.random() < 0.93:
                    _person(C, ms, rng, x, y + 0.2, z + 0.18, True, rng.uniform(-12, 12))
                x += rng.uniform(2.3, 2.9)
        for r in range(6):                                          # visitor stands, facing the field (-y)
            y, z = FY1 + 14.0 + 1.8 * r, 0.8 + 1.0 * r
            x = -34.0
            while x < 34.0:
                if rng.random() < 0.9:
                    _person(C, ms, rng, x, y - 0.2, z + 0.16, True, 180 + rng.uniform(-12, 12))
                x += rng.uniform(2.3, 3.0)
        for i in range(140):                                        # standing crowd round the track
            side = rng.random()
            if side < 0.5:
                x, y, yaw = rng.uniform(-80, 80), FY1 + rng.uniform(5, 7), 180
            elif side < 0.75:
                x, y, yaw = rng.uniform(-82, -72), rng.uniform(-4, 56), -90
            else:
                x, y, yaw = rng.uniform(72, 82), rng.uniform(-4, 56), 90
            _person(C, ms, rng, x, y, 0.0, False, yaw + rng.uniform(-25, 25))
    else:
        for i in range(10):                                         # a few scared people far away by the fence
            x, y = rng.choice((-1, 1)) * rng.uniform(70, 84), rng.uniform(-10, 60)
            _person(C, ms, rng, x, y, 0.0, False, rng.uniform(0, 360))
    if C.parts:
        C.build()
