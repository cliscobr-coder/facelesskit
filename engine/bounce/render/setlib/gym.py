"""gym: the school gym, set up for the talent show (saved set 2026-12-07 for juno_shadow; metadata in gym.json).

Wood court with lines around the origin (dodgeball). The STAGE is at the back (-y): platform top z = 2.8
(STAGE_Z: stand someone on it with place [x, y, yaw, 0, 2.8]) from y -30 to the front edge at y -14, x -18..18,
red back curtain and side drapes, a lighting truss at z 15 (its front bar over y -19). Audience: folding-chair rows
facing the stage at y -10 (front row), -7, -4 (x -12..12). Bleachers on both side walls. A storage CLOSET is set
into the left wall (x -32), its door open: inside x -37..-32, y 2..10 (dark, shelves with dodgeballs, a mop bucket).
Basketball hoop on the +y wall. Indoor: every wall and the ceiling are cutaways.
"""
import math

import proplib as PL
import realmats as R
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

STAGE_Z = 2.8
STAGE_FRONT = -14.0


def _lib(name, loc, yaw=0.0, scale=1.0):
    r = PL.build(name)
    r.location = loc
    r.rotation_euler = (0, 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def build(rng, lk):
    S.REAL = True
    X0, X1, Y0, Y1, H = -32.0, 32.0, -34.0, 24.0, 24.0
    floor = R.roblox_wood("gy_floor", "#d9a86c", "#c99858", "#8a5a30", plank=(9.0, 0.7))
    plane("gy_floor", X0 - 40, Y0 - 40, X1 + 40, Y1 + 40, 0.0, floor)
    line = mat("gy_line", "#f8fafc", 0.4)
    L = Batch("gy_lines")
    for (cx, cy, sx, sy) in ((0, 5, 40, 0.25), (0, -11, 40, 0.25), (-20, -3, 0.25, 16), (20, -3, 0.25, 16),
                             (0, -3, 40, 0.25)):
        L.box((cx, cy, 0.03), (sx, sy, 0.04), line)
    L.cone((0, -3, 0.02), 4.2, 4.2, 0.03, mat("gy_blue", "#1d4ed8", 0.5), sides=40)
    L.cone((0, -3, 0.035), 3.8, 3.8, 0.03, mat("gy_wood_c", "#e0b07a", 0.5), sides=40)
    L.build(shadows=False)

    wall = R.plaster("gy_wall", "#e9e4da")
    low = R.wall_tiles("gy_low", "#2f5fae", "#dfe7f2", tile=(2.0, 1.0))
    frame_m = mat("gy_frame", "#d4d4d8", 0.4)
    win = emit_mat("gy_win", "#dbeeff", 2.0)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 3.0), (size[0], size[1], 6.0), low)
        B.box((cx, cy, 6.0 + (H - 6.0) / 2), (size[0], size[1], H - 6.0), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def left(B):
        B.box((X0 + 0.35, 1.7, 4.0), (0.3, 0.6, 8.0), frame_m)
        for y in (-16.0, -6.0):
            B.box((X0 + 0.35, y, 15.0), (0.2, 7.0, 5.0), win)

    def left_b(B):
        B.box((X0 + 0.35, 10.3, 4.0), (0.3, 0.6, 8.0), frame_m)
        B.box((X0 + 1.6, 11.8, 3.6), (2.8, 0.2, 7.0), mat("gy_door", "#9a6b3f", 0.6))   # open door leaf

    def front(B):
        B.box((0, Y1 - 1.2, 13.0), (7.0, 0.3, 4.2), mat("gy_board", "#f8fafc", 0.3))
        B.box((0, Y1 - 1.3, 12.0), (2.4, 0.2, 1.8), mat("gy_board_sq", "#dc2626", 0.4))
        B.box((0, Y1 - 2.4, 10.4), (2.0, 2.0, 0.15), mat("gy_rim", "#f97316", 0.3))

    def right(B):
        for y in (-16.0, -6.0, 4.0):
            B.box((X1 - 0.35, y, 15.0), (0.2, 7.0, 5.0), win)

    wall_group("gy_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0))
    wall_group("gy_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0), front)
    wall_group("gy_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)
    wall_group("gy_left_a", (X0 - 0.25, (Y0 + 2.0) / 2), (0.5, 2.0 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("gy_left_b", (X0 - 0.25, (10.0 + Y1) / 2), (0.5, Y1 - 10.0), (X0, 0, 0), (1, 0, 0), left_b)
    Bt = Batch("gy_lintel")
    Bt.box((X0 - 0.25, 6.0, 8.0 + (H - 8.0) / 2), (0.5, 8.0, H - 8.0), wall)
    cutaway(Bt.build(), (X0, 0, 0), (1, 0, 0))
    cutaway([K.text("GO TIGERS!", (0, Y1 - 0.5, 18.5), 2.4, "#f59e0b", rot=(math.radians(90), 0, 0))],
            (0, Y1, 0), (0, -1, 0))

    # closet: dark recess, shelves with balls, mop bucket
    CL = Batch("gy_closet")
    cl_w = mat("gy_closet_wall", "#5b5f6b", 0.9)
    CL.box((X0 - 5.25, 6.0, 4.0), (0.5, 8.0, 8.0), cl_w)
    CL.box((X0 - 2.5, 1.75, 4.0), (5.5, 0.5, 8.0), cl_w)
    CL.box((X0 - 2.5, 10.25, 4.0), (5.5, 0.5, 8.0), cl_w)
    CL.box((X0 - 2.5, 6.0, 8.1), (5.5, 8.0, 0.3), cl_w)
    shelf = mat("gy_shelf", "#8b6b4a", 0.7)
    for z in (2.0, 4.0, 6.0):
        CL.box((X0 - 4.4, 6.0, z), (1.4, 7.0, 0.15), shelf)
    CL.box((X0 - 1.5, 8.5, 0.8), (1.4, 1.4, 1.6), mat("gy_bucket", "#facc15", 0.5))
    CL.box((X0 - 1.3, 8.6, 3.0), (0.15, 0.15, 4.0), mat("gy_mop", "#9ca3af", 0.4))
    CL.build()
    for z in (2.1, 4.1):
        for j in range(3):
            _lib("dodgeball", (X0 - 4.4, 3.8 + j * 2.2, z), scale=0.7)
    S.point((X0 - 2.5, 6.0, 7.0), "#ffe9c2", 60.0, 0.4)

    # stage
    ST = Batch("gy_stage")
    ST.box((0, (Y0 + STAGE_FRONT) / 2, STAGE_Z / 2), (36.0, STAGE_FRONT - Y0, STAGE_Z),
           R.roblox_wood("gy_stage_floor", "#5b3a24", "#4a2f1d", "#2a1a10", plank=(8.0, 0.8)))
    ST.box((0, STAGE_FRONT + 0.1, STAGE_Z / 2), (36.2, 0.4, STAGE_Z), mat("gy_stage_skirt", "#111827", 0.8))
    ST.box((-15.0, STAGE_FRONT + 1.6, 0.7), (4.0, 3.0, 1.4), mat("gy_step", "#4a2f1d", 0.7))
    curtain = R.fabric("gy_curtain", "#a3122a")
    for i in range(24):
        ST.box((-17.25 + i * 1.5, -30.5 + (0.35 if i % 2 else 0.0), STAGE_Z + 8.5), (1.6, 0.6, 17.0), curtain)
    for sx in (-1, 1):
        for i in range(4):
            ST.box((sx * (16.0 + i * 0.9), STAGE_FRONT - 2.5 + (0.4 if i % 2 else 0), STAGE_Z + 8.5),
                   (1.0, 1.2, 17.0), curtain)
    ST.box((0, STAGE_FRONT - 2.5, STAGE_Z + 16.0), (36.0, 1.4, 2.4), curtain)
    ST.build()
    K.text("TALENT SHOW", (0, -29.9, STAGE_Z + 12.5), 2.6, "#fde68a", emit=1.5)
    TR = Batch("gy_truss")
    tm = mat("gy_truss", "#1f2937", 0.4)
    TR.box((0, -19.0, 15.0), (34.0, 0.8, 0.8), tm)
    TR.box((0, -24.0, 15.0), (34.0, 0.8, 0.8), tm)
    for x in (-16.0, 16.0):
        TR.box((x, -21.5, 15.0), (0.8, 5.8, 0.8), tm)
    TR.build()
    for x in (-12.0, -6.0, 6.0, 12.0):
        _lib("stage_light", (x, -24.0, 14.6), scale=0.45)
    K.area_light((0, -18.0, 14.0), (20.0, 6.0), 700.0, "#fff1d6", shadow=True)

    # audience chairs (front row y -10) + bleachers
    CH = Batch("gy_chairs")                                                   # open chairs facing the stage
    cm, lm = mat("gy_chair", "#374151", 0.45), mat("gy_chair_leg", "#9ca3af", 0.3)
    for y in (-10.0, -7.0, -4.0):
        for x in range(-12, 13, 3):
            cy = y + 0.6
            CH.box((x, cy, 1.5), (1.9, 1.8, 0.18), cm)                      # seat
            CH.box((x, cy + 0.85, 2.7), (1.9, 0.16, 2.2), cm)               # back (audience side, +y)
            for sx in (-0.8, 0.8):
                for sy in (-0.75, 0.75):
                    CH.box((x + sx, cy + sy, 0.72), (0.12, 0.12, 1.45), lm)
    CH.build()
    for sx in (-1, 1):                     # left stand pushed back so the closet (x -37..-32, y 2..10) is clear
        _lib("bleachers", (sx * 27.0, 17.0 if sx < 0 else 0.0, 0.0), yaw=-90 * sx, scale=1.6)

    C = Batch("gy_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 80, Y1 - Y0 + 80, 0.4), mat("gy_ceil", "#cbd5e1", 0.8))
    for x in (-18, 0, 18):
        for y in (-22, -6, 10):
            C.box((x, y, H - 0.3), (3.0, 3.0, 0.4), emit_mat("gy_lamp", "#fffaf0", 1.4))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -2.0, H - 0.6), (40.0, 40.0), 900.0, "#fff8ee", shadow=True, square=True)
