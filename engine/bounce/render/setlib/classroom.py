"""classroom: a math classroom (saved set 2026-12-07 for juno_shadow; metadata in classroom.json).

Students face the camera (+y). Two rows of desks: seats desk1-4 at y -1.5 (x -9, -3, 3, 9) and desk5-8 at y -7.5;
each desk top (3.0 high) is 1.7 studs in front (+y) of its seat. The whiteboard with the math problem is on the
FRONT wall (y = +12, behind the camera: reverse shots) and a cork board on the back wall; windows with daylight on
screen-left (x = -16), the door to the hallway on screen-right. Realistic surfaces (wood floor, plaster, tiles).
Indoor: every wall and the ceiling are cutaways.
"""
import math

import realmats as R
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

SEAT_XS = (-9.0, -3.0, 3.0, 9.0)
SEAT_YS = (-1.5, -7.5)


def build(rng, lk):
    S.REAL = True
    X0, X1, Y0, Y1, H = -16.0, 16.0, -13.0, 12.0, 11.0
    floor = R.photo("cl_floor", "laminate", tile=6.0, tint="#c49a6c", tint_mix=0.08, rough=0.28, normal=0.8, var=0.08)
    plane("cl_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wall = R.photo("cl_wall", "plaster", tile=8.0, tint="#efe3cf", tint_mix=0.55, rough=0.8, normal=0.6, var=0.06)
    low = R.wall_tiles("cl_low", "#6aa5c9", "#e8eef2", tile=(1.6, 0.8))
    trim = mat("cl_trim", "#f8fafc", 0.5)
    sky = emit_mat("cl_window", "#d9efff", 2.2)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.6), (size[0], size[1], 3.2), low)
        B.box((cx, cy, 3.2 + (H - 3.2) / 2), (size[0], size[1], H - 3.2), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def front(B):                                                     # whiteboard wall (+y, faces -y)
        B.box((0.0, Y1 - 0.3, 6.2), (14.0, 0.2, 5.2), mat("cl_board_frame", "#9ca3af", 0.3))
        B.box((0.0, Y1 - 0.42, 6.2), (13.4, 0.1, 4.7), mat("cl_board", "#f8fafc", 0.15))
        B.box((0.0, Y1 - 0.55, 3.5), (12.0, 0.5, 0.15), mat("cl_tray", "#9ca3af", 0.3))
        B.box((-12.0, Y1 - 0.3, 8.6), (2.2, 0.15, 2.2), mat("cl_clockface", "#ffffff", 0.4))

    def back(B):                                                      # cork board + posters (-y)
        B.box((-5.0, Y0 + 0.3, 6.0), (9.0, 0.2, 4.0), mat("cl_cork", "#b7865a", 0.9))
        for i, c in enumerate(("#f87171", "#60a5fa", "#fbbf24", "#34d399", "#c084fc")):
            B.box((-8.4 + i * 1.7, Y0 + 0.45, 6.3 + (0.5 if i % 2 else -0.4)), (1.3, 0.05, 1.6),
                  mat("cl_paper_" + c[1:], c, 0.7))
        B.box((7.0, Y0 + 0.3, 6.3), (5.5, 0.15, 3.5), mat("cl_poster", "#1e3a8a", 0.6))

    def left(B):                                                      # windows on x = X0
        for y in (-8.0, -1.0, 6.0):
            B.box((X0 + 0.3, y, 6.5), (0.2, 5.0, 4.6), trim)
            B.box((X0 + 0.42, y, 6.5), (0.1, 4.5, 4.1), sky)
            B.box((X0 + 0.5, y, 6.5), (0.1, 0.18, 4.1), trim)

    def right(B):                                                     # door to the hallway
        B.box((X1 - 0.3, 6.5, 3.6), (0.2, 4.0, 7.2), mat("cl_door", "#8b5a2b", 0.6))
        B.box((X1 - 0.45, 6.5, 5.2), (0.1, 1.2, 1.6), sky)
        B.box((X1 - 0.5, 5.1, 3.4), (0.2, 0.35, 0.35), mat("cl_knob", "#d4d4d8", 0.25))

    wall_group("cl_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("cl_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0), front)
    wall_group("cl_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("cl_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)
    t1 = K.text("2x + 5 = 13", (0.0, Y1 - 0.5, 6.9), 1.25, "#1d4ed8", rot=(math.radians(90), 0, 0))
    t2 = K.text("x = ?", (0.0, Y1 - 0.5, 5.1), 1.0, "#dc2626", rot=(math.radians(90), 0, 0))
    cutaway([t1, t2], (0, Y1, 0), (0, -1, 0))

    top = R.photo("cl_desk_top", "desk", tile=3.0, tint="#d8b48a", tint_mix=0.15, rough=0.3, normal=0.6, var=0.1)
    leg = R.metal("cl_desk_leg", "#8b95a3", rough=0.3)
    seat_m = mat("cl_chair", "#2563eb", 0.22)
    D = Batch("cl_desks")
    for y in SEAT_YS:
        for x in SEAT_XS:
            dy = y + 1.7
            D.box((x, dy, 2.9), (3.2, 2.0, 0.2), top)                 # desk top
            D.box((x, dy - 0.2, 2.1), (3.0, 1.4, 0.12), leg)          # book shelf
            for sx in (-1.4, 1.4):
                for sy in (-0.85, 0.85):
                    D.box((x + sx, dy + sy, 1.4), (0.14, 0.14, 2.8), leg)
            D.box((x, y, 1.45), (2.0, 1.9, 0.2), seat_m)              # chair seat
            D.box((x, y - 0.95, 2.7), (2.0, 0.18, 2.3), seat_m)       # chair back
            for sx in (-0.85, 0.85):
                for sy in (-0.8, 0.8):
                    D.box((x + sx, y + sy, 0.7), (0.12, 0.12, 1.4), leg)
            D.box((x - 0.6, dy + 0.2, 3.05), (1.0, 1.3, 0.08), mat("cl_book", "#f1f5f9", 0.7))
    D.build()
    _details(rng)
    C = Batch("cl_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), R.ceiling_tiles("cl_ceil"))
    for (x, y) in ((-7, -6), (7, -6), (-7, 4), (7, 4)):
        C.box((x, y, H - 0.1), (5.0, 1.6, 0.15), emit_mat("cl_panel", "#f7fbff", 1.2))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -2.0, H - 0.4), (14.0, 14.0), 380.0, "#fff8ee", shadow=True, square=True)
    K.area_light((X0 + 1.0, -1.0, 6.5), (4.0, 12.0), 220.0, "#dff0ff", shadow=False, rot=(0.0, math.radians(90), 0.0))


def _details(rng):
    """The lived-in bits (2026-12-07): teacher's desk with books, mug and apple, a full bookshelf, globe, radiators
    and blinds under the windows, backpacks by the chairs, a bin, a flag, papers on the floor, pencil cups."""
    wood = R.photo("cl_teacher_wood", "desk", tile=2.5, tint="#8a5a35", tint_mix=0.3, rough=0.35, normal=0.7)
    metal = R.metal("cl_metal", "#cbd5e1", rough=0.25)
    B = Batch("cl_details")
    B.box((7.5, 8.0, 3.1), (6.5, 3.0, 0.3), wood)                                   # teacher's desk + chair
    for sx in (-3.0, 3.0):
        B.box((7.5 + sx, 8.0, 1.5), (0.4, 2.8, 3.0), wood)
    B.box((7.5, 9.3, 1.9), (6.0, 0.2, 2.2), wood)
    B.box((7.5, 10.2, 1.6), (2.0, 2.0, 0.3), mat("cl_tchair", "#1f2937", 0.3))
    B.box((7.5, 11.0, 3.0), (2.0, 0.3, 2.6), mat("cl_tchair", "#1f2937", 0.3))
    for i, c in enumerate(("#b91c1c", "#1d4ed8", "#15803d", "#a16207")):           # book stack
        B.box((5.4, 8.2, 3.35 + i * 0.3), (1.6 - i * 0.1, 1.1, 0.28), mat("cl_bk_" + c[1:], c, 0.5), rng.uniform(-8, 8))
    B.cone((9.5, 8.0, 3.25), 0.35, 0.35, 0.7, mat("cl_mug", "#f8fafc", 0.15), 16)       # mug
    B.cone((8.4, 7.6, 3.25), 0.32, 0.25, 0.55, mat("cl_apple", "#c81e1e", 0.25), 12)    # apple
    B.box((7.0, 7.4, 3.27), (1.8, 1.3, 0.04), mat("cl_paper", "#f8fafc", 0.6), 12)
    sh = R.photo("cl_shelf", "desk", tile=2.0, tint="#6b4226", tint_mix=0.35, rough=0.45)   # bookshelf, right wall
    B.box((15.2, -4.0, 4.0), (1.4, 7.0, 8.0), sh)
    for z in (1.2, 3.2, 5.2, 7.2):
        B.box((14.6, -4.0, z - 0.85), (1.3, 6.6, 0.15), sh)
        y = -7.2
        while y < -0.9:
            w = rng.uniform(0.25, 0.5)
            c = rng.choice(("#b91c1c", "#1d4ed8", "#15803d", "#a16207", "#7c3aed", "#0f766e", "#f8fafc", "#374151"))
            h = rng.uniform(1.0, 1.55)
            B.box((14.6, y + w / 2, z - 0.78 + h / 2), (1.0, w, h), mat("cl_bk_" + c[1:], c, 0.45))
            y += w + 0.03
    B.cone((12.5, -10.0, 0.0), 0.15, 0.15, 3.0, metal, 12)                          # globe on a stand
    B.box((12.5, -10.0, 0.05), (1.4, 1.4, 0.1), metal)
    rad = mat("cl_radiator", "#e5e7eb", 0.25)                                         # radiators + blinds
    for y in (-8.0, -1.0, 6.0):
        for k in range(9):
            B.box((-15.4, y - 2.0 + k * 0.5, 1.6), (0.35, 0.22, 1.8), rad)
        for k in range(10):
            B.box((-15.55, y, 8.6 - k * 0.22), (0.06, 4.4, 0.12), mat("cl_blind", "#f1f5f9", 0.4))
    for (x, y, c) in ((-10.6, -1.2, "#dc2626"), (-1.4, -7.2, "#2563eb"), (4.6, -1.3, "#16a34a"), (10.6, -7.4, "#9333ea")):
        bag = R.fabric("cl_bag_" + c[1:], c)                                           # backpacks
        B.box((x, y, 0.7), (1.0, 0.7, 1.4), bag, 10)
        B.box((x, y + 0.42, 0.6), (0.8, 0.2, 0.7), bag, 10)
    B.cone((-13.5, 9.5, 0.0), 0.8, 0.95, 1.8, mat("cl_bin", "#475569", 0.35), 16)    # bin
    B.cone((13.8, 10.0, 0.0), 0.06, 0.06, 8.5, metal, 8)                              # flag
    B.box((14.9, 10.0, 7.4), (2.2, 0.05, 1.4), R.fabric("cl_flag", "#1d4ed8"))
    for i in range(7):                                                                 # papers on the floor
        B.box((rng.uniform(-12, 12), rng.uniform(-11, 4), 0.02), (0.9, 1.2, 0.02), mat("cl_paper", "#f8fafc", 0.6),
              rng.uniform(0, 180))
    for x in (-9.0, 3.0):                                                              # pencil cups
        B.cone((x + 1.0, 0.4, 3.0), 0.25, 0.25, 0.5, metal, 10)
        for k in range(3):
            B.box((x + 1.0 + (k - 1) * 0.08, 0.4, 3.75), (0.06, 0.06, 0.9), mat("cl_pencil", "#facc15", 0.4))
    B.cone((12.5, -10.0, 3.4), 0.9, 0.9, 1.6, mat("cl_globe", "#2563eb", 0.2), 20)    # globe ball (squat)
    B.build()
