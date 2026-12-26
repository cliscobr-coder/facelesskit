"""hush_street: The Hush's night street (saved set, 2026-12-11; metadata in hush_street.json).

The road runs along x (y -4..4), sidewalks at y -5.5 and +5.5, a row of blocky family houses behind the actors (-y,
fronts at y -12, facing the camera) and a second row far behind the camera (+y, fronts at y +24). Street lamps
along the back sidewalk every 16 studs with warm pools of light. The page post (Grell's notice) stands at
(-9, -5.5) under a lamp. Named houses: Capboy's at x 0 (lit upstairs window at (0, -12, 11)), Pip's at x 22,
Grell's at x -22. Variant hush_street_lit: every window glowing (the laughing town).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat


def build(rng, lk, lit=False):
    S.plane("hs_ground", -900, -900, 900, 900, -0.02, S.grass_mat("hs_grass"))
    G = Batch("hs_ground")
    G.box((0, 0, 0.02), (400, 8.0, 0.04), S.asphalt_mat("hs_road"))
    for y in (-5.6, 5.6):
        G.box((0, y, 0.12), (400, 3.2, 0.24), S.concrete_mat("hs_walk"))
        G.box((0, y + (1.7 if y < 0 else -1.7), 0.14), (400, 0.3, 0.28), mat("hs_curb", "#8f8d95", 0.8))
    for x in range(-200, 200, 8):
        G.box((x, 0, 0.05), (3.6, 0.25, 0.02), mat("hs_line", "#d9d3a8", 0.7))
    G.build()
    walls = [S._brick_mat("hs_brick"), mat("hs_sand", "#b9a27a", 0.9), mat("hs_sage", "#8d9b8c", 0.9),
             mat("hs_blue", "#7f8fa8", 0.9), mat("hs_cream", "#d8ccb0", 0.9)]
    roof = mat("hs_roof", "#4a3b39", 0.8)
    trim = mat("hs_trim", "#e9e6dd", 0.5)
    door = mat("hs_door", "#4a2d20", 0.6)
    dark = mat("hs_win_dark", "#141a28", 0.08)
    glow = emit_mat("hs_win_lit", "#ffc77a", 3.0)
    B = Batch("hs_houses")

    def house(x, yf, face, w, h, wall, lit_all, named=None):
        d = 12.0
        cy = yf - face * d / 2
        B.box((x, cy, h / 2), (w, d, h), wall)
        for k in range(6):                                   # stepped gable roof (Roblox blocks)
            B.box((x, cy, h + 0.6 + k * 1.0), (w + 1.0 - k * (w / 6.2), d + 1.0, 1.0), roof)
        B.box((x - w * 0.22, yf + face * 0.1, 3.4), (3.0, 0.3, 6.8), trim)
        B.box((x - w * 0.22, yf + face * 0.25, 3.3), (2.4, 0.2, 6.4), door)
        B.box((x - w * 0.22, yf + face * 1.2, 0.3), (4.0, 2.2, 0.6), trim)          # step
        for (wx, wz) in ((x + w * 0.22, 4.2), (x - w * 0.22, 10.8), (x + w * 0.22, 10.8)):
            on = lit_all or (named == "capboy" and wz > 9 and wx > x)
            B.box((wx, yf + face * 0.1, wz), (4.2, 0.3, 3.8), trim)
            B.box((wx, yf + face * 0.22, wz), (3.6, 0.2, 3.2), glow if on else dark)
            B.box((wx, yf + face * 0.3, wz), (0.25, 0.2, 3.2), trim)
            if on:
                S.point((wx, yf + face * 2.0, wz), "#ffc77a", energy=900.0, radius=1.5)
        return x

    xs = list(range(-66, 70, 22))
    for k, x in enumerate(xs):
        named = {0: "capboy", 22: "pip", -22: "grell"}.get(x)
        house(x, -12.0, 1, rng.uniform(15.0, 17.0), rng.choice([13.0, 14.0, 15.0]), walls[k % len(walls)], lit, named)
        house(x + 11, 24.0, -1, rng.uniform(15.0, 17.0), rng.choice([13.0, 14.0]), walls[(k + 2) % len(walls)], lit)
    B.build()
    if lit:
        for x in xs:
            S.point((x, -6.0, 14.0), "#ffd9a0", energy=600.0, radius=3.0)
    # street lamps on the back sidewalk, warm pools of light
    pole, head = mat("hs_pole", "#2b2d33", 0.4), emit_mat("hs_lamp", "#ffe2a8", 6.0)
    L = Batch("hs_lamps")
    for x in range(-56, 60, 16):
        L.box((x, -6.4, 7.0), (0.5, 0.5, 14.0), pole)
        L.box((x, -5.2, 13.9), (0.35, 2.6, 0.35), pole)
        L.box((x, -4.1, 13.5), (1.4, 1.4, 0.9), head)
        S.point((x, -4.1, 12.4), "#ffcf8a", energy=4200.0, radius=0.6)
    L.build()
    # the page post: a plain wooden notice post under the lamp at x -8
    P = Batch("hs_post")
    P.box((-9.0, -5.2, 3.5), (0.6, 0.6, 7.0), mat("hs_post_wood", "#5b4330", 0.8))
    P.build()
    # dark trees between the houses, far back
    for x in range(-77, 80, 22):
        K.place("2620742046", (x, -30.0, 0.0), yaw=rng.uniform(0, 360), scale=0.55, shadows=False)
