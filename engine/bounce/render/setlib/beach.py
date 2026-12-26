"""beach: a sunny town beach (saved set 2026-12-07 for juno_shadow; metadata in beach.json).

Warm sand around the origin; the sea runs along the back (-y) from y -14 to the horizon, with a wet-sand band and
a foam line at y -13; palm trees left and right, striped beach umbrellas, towels, a cooler and a lifeguard tower on
screen-right. Families on towels as set dressing. Day look with a strong sun.
"""
import math

import proplib as PL
import realmats as R
import sets as S
from sets import Batch, mat, emit_mat, plane, _noise_mat


def _palm(B, x, y, h, lean, trunk, leaf, rot):
    n = 7
    px, py = x, y
    for i in range(n):                                          # segmented curved trunk
        z = h * i / n
        dx = math.cos(rot) * lean * (i / n) ** 2
        dy = math.sin(rot) * lean * (i / n) ** 2
        B.cone((x + dx, y + dy, z), 0.55 - 0.03 * i, 0.5 - 0.03 * i, h / n + 0.05, trunk, 8)
        px, py = x + dx, y + dy
    for k in range(7):                                          # fronds
        a = k * 2 * math.pi / 7 + rot
        B.box((px + math.cos(a) * 2.2, py + math.sin(a) * 2.2, h - 0.4), (4.6, 1.1, 0.15), leaf,
              math.degrees(a))
    B.cone((px, py, h - 0.6), 0.8, 0.5, 0.8, trunk, 8)


def _umbrella(x, y, cols, tilt=0.0):
    B = Batch("bc_umb")
    pole = mat("bc_pole", "#f8fafc", 0.4)
    B.cone((x, y, 0), 0.12, 0.12, 6.2, pole, 8)
    for i in range(8):                                          # striped canopy = 8 wedges (cones)
        c = mat("bc_umb_" + cols[i % 2].strip("#"), cols[i % 2], 0.6)
        a0 = i * math.pi / 4
        B.box((x + math.cos(a0 + 0.39) * 1.6, y + math.sin(a0 + 0.39) * 1.6, 5.9), (3.2, 1.3, 0.18), c,
              math.degrees(a0 + 0.39))
    B.cone((x, y, 5.95), 3.4, 0.2, 0.9, mat("bc_umb_top", cols[0], 0.6), 8)
    B.build()


def build(rng, lk):
    """Hand-built realistic beach (2026-12-07): CC0 photo sand (Poly Haven coast_sand_01) and damp sand, glossy
    rippling sea with foam, textured rocks, palms, striped umbrellas, fabric towels, a wooden lifeguard tower."""
    S.REAL = True
    sand = R.photo("bc_sand", "sand", tile=7.0, tint="#f3dcae", tint_mix=0.12, rough=0.92, normal=1.2, var=0.15)
    wet = R.photo("bc_wet", "wetsand", tile=6.0, tint="#b99a6a", tint_mix=0.1, rough=0.32, normal=0.8, var=0.1)
    plane("bc_sand", -400, -11.5, 400, 400, 0.0, sand)
    plane("bc_wet", -400, -14.5, 400, -11.5, -0.02, wet)
    sea = R.water("bc_sea", deep="#04384a", shallow="#2aa6b4")
    plane("bc_sea", -2000, -2000, 2000, -13.8, -0.15, sea)
    F = Batch("bc_foam")
    foam = mat("bc_foam", "#f4fbff", 0.35)
    for i in range(70):                                        # broken foam line + a second wave further out
        x = -140 + i * 4 + rng.uniform(-1.5, 1.5)
        F.box((x, -13.7 + rng.uniform(-0.35, 0.35), -0.06), (rng.uniform(1.5, 4.5), rng.uniform(0.3, 0.7), 0.06), foam)
        F.box((x + 2, -21.0 + rng.uniform(-0.6, 0.6), -0.1), (rng.uniform(2, 6), 0.35, 0.08), foam)
    F.build(shadows=False)
    rock = R.photo("bc_rock", "rock", tile=3.0, tint="#8a8174", tint_mix=0.1, rough=0.85, normal=1.5, tri=False)
    RK = Batch("bc_rocks")
    for (x, y, sc) in ((-26, -12, 2.6), (-22.5, -13.5, 1.6), (24, -12.5, 3.0), (28, -10.5, 1.8), (-34, -9, 2.0)):
        RK.cone((x, y, -0.4), sc, sc * 0.55, sc * 1.1, rock, 7)
    RK.build()
    trunk = R.photo("bc_trunk", "desk", tile=1.2, tint="#7a5a3a", tint_mix=0.35, rough=0.8, normal=1.0)
    leaf = mat("bc_leaf", "#2f8f3a", 0.45)
    P = Batch("bc_palms")
    for (x, y, h, lean, rot) in ((-18.0, -6.0, 15.0, 3.5, 0.6), (-24.0, 4.0, 13.0, 2.5, -0.3),
                                 (19.0, -7.0, 16.0, 4.0, 2.6), (26.0, 6.0, 12.0, 2.0, 3.3),
                                 (-40.0, -4.0, 14.0, 3.0, 0.2), (42.0, -3.0, 15.0, 3.0, 2.9)):
        _palm(P, x, y, h, lean, trunk, leaf, rot)
    P.build()
    for (x, y, cols) in ((-10.0, -6.0, ("#ef4444", "#f8fafc")), (11.0, -5.0, ("#3b82f6", "#facc15")),
                         (-30.0, 0.0, ("#22c55e", "#f8fafc")), (30.0, 1.0, ("#f97316", "#f8fafc"))):
        _umbrella(x, y, cols)
    T = Batch("bc_towels")
    for (x, y, a, c) in ((-10.5, -3.0, 0.1, "#f472b6"), (11.5, -2.0, -0.2, "#60a5fa"), (-29.0, 3.0, 0.3, "#fbbf24"),
                         (5.0, -9.0, 0.0, "#a78bfa")):
        T.box((x, y, 0.04), (3.0, 5.5, 0.06), R.fabric("bc_towel_" + c[1:], c), math.degrees(a))
    T.box((14.0, -1.0, 0.8), (2.4, 1.6, 1.6), mat("bc_cooler", "#2563eb", 0.25))
    T.box((14.0, -1.0, 1.7), (2.5, 1.7, 0.25), mat("bc_cooler_lid", "#f8fafc", 0.2))
    tw = R.photo("bc_tower", "desk", tile=2.0, tint="#e8e2d6", tint_mix=0.6, rough=0.6)
    for sx in (-1.6, 1.6):
        for sy in (-1.6, 1.6):
            T.box((24.0 + sx, -9.0 + sy, 3.5), (0.35, 0.35, 7.0), tw)
    red = mat("bc_tower_red", "#c81e1e", 0.35)
    T.box((24.0, -9.0, 7.2), (4.2, 4.2, 0.4), red)
    T.box((24.0, -9.0, 9.0), (3.0, 0.3, 3.2), red)
    T.build()
