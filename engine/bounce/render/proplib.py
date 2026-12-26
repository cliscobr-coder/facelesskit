"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


# ------------------------------------------------------------------ pigs fly (2026-12-04)

def _line(k, a, b, color="#5b4636", w=0.07):
    """Thin straight rope/string (box) from point a to point b."""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(max(-1.0, min(1.0, -dy / ln))))
    ry = math.degrees(math.atan2(dx, dz))
    k.box((w, w, ln), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), color, rot=(rx, ry, 0), bevel=0.0)


def tomato_bed(k):
    """Mom's raised tomato bed: wooden frame, soil, leafy plants on stakes, red tomatoes (Gary lands in it)."""
    wood, soil, leaf, leaf2 = "#9a6a3f", "#4a2f1f", "#2f9e44", "#3fb950"
    k.box((6.0, 3.0, 0.9), (0, 0, 0.45), wood, rough=0.85, bevel=0.06)
    k.box((5.6, 2.6, 0.1), (0, 0, 0.88), soil, rough=0.95, bevel=0.0)
    r = random.Random(12)
    for i, x in enumerate((-2.1, -0.7, 0.7, 2.1)):
        for y in (-0.6, 0.6):
            k.box((0.1, 0.1, 2.6), (x, y, 2.1), "#c8a26a", bevel=0.02)                             # stake
            for j in range(4):
                k.sphere(r.uniform(0.45, 0.6), (x + r.uniform(-0.3, 0.3), y + r.uniform(-0.25, 0.25),
                                                1.4 + j * 0.45), r.choice((leaf, leaf2)), scale=(1, 1, 0.7), rough=0.7)
            for j in range(3):
                k.sphere(0.24, (x + r.uniform(-0.45, 0.45), y + r.uniform(-0.1, 0.45), 1.3 + r.uniform(0, 1.3)),
                         "#e5322d", rough=0.25)


def tomato_splat(k):
    """Squashed tomatoes: red splats, seeds and flattened leaves on the soil and lawn around the bed."""
    r = random.Random(5)
    for _ in range(14):
        x, y = r.uniform(-3.4, 3.4), r.uniform(-2.2, 2.2)
        s = r.uniform(0.35, 0.8)
        k.sphere(s, (x, y, 0.95 if abs(x) < 2.8 and abs(y) < 1.3 else 0.05), "#d7261e", scale=(1.3, 1, 0.15), rough=0.2)


def leaf_blower(k):
    """Grandpa's backpack-style leaf blower, held: orange motor housing at the fist, long nozzle forward (+y)."""
    k.box((0.8, 0.9, 0.8), (0, -0.1, 0.4), "#f97316", rough=0.45, bevel=0.12)
    k.box((0.82, 0.3, 0.3), (0, -0.1, 0.75), "#1f2937", bevel=0.05)                               # handle
    k.cyl(0.24, 2.8, (0, 1.6, 0.45), "#f97316", rot=(90, 0, 0), r2=0.18, rough=0.45)               # nozzle
    k.cyl(0.2, 0.25, (0, 3.0, 0.45), "#1f2937", rot=(90, 0, 0))                                    # tip


def mail_crate(k):
    """A cardboard shipping box with air holes, a big stamp and RETURN TO SENDER tape (Gary arrives in it)."""
    k.box((2.8, 2.8, 2.2), (0, 0, 1.1), "#c9a26b", rough=0.9, bevel=0.05)
    k.box((2.85, 0.6, 2.25), (0, 0, 1.1), "#d9d2c3", rough=0.6, bevel=0.0)                        # tape band
    k.box((0.9, 0.06, 0.7), (0.8, 1.42, 1.6), "#2563eb", bevel=0.02)                              # stamp
    k.box((0.7, 0.07, 0.5), (0.8, 1.43, 1.6), "#f8fafc", bevel=0.0)
    for x in (-0.9, -0.4):
        for z in (0.7, 1.2):
            k.cyl(0.12, 0.1, (x, 1.41, z), "#3f2a17", rot=(90, 0, 0))                             # air holes
    for sx in (-1, 1):                                                                             # open flaps
        k.box((1.4, 2.8, 0.08), (sx * 2.0, 0, 2.45), "#c9a26b", rot=(0, sx * 30, 0), rough=0.9, bevel=0.02)


def _envelope(k, cz, R, cols, stripes=12):
    """A hot-air-balloon envelope: vertical gore stripes (alternating colours) round a tall sphere + skirt."""
    for i in range(stripes):
        a = 2 * math.pi * (i + 0.5) / stripes
        k.sphere(R * 0.62, (math.cos(a) * R * 0.42, math.sin(a) * R * 0.42, cz), cols[i % len(cols)],
                 scale=(0.75, 0.75, 1.55), rough=0.45)
    k.sphere(R * 0.86, (0, 0, cz + R * 0.12), cols[0], scale=(1, 1, 1.12), rough=0.45)
    k.cyl(R * 0.36, R * 0.5, (0, 0, cz - R * 1.05), cols[1 % len(cols)], r2=R * 0.62, rough=0.5)       # skirt


def _basket(k, w=4.4, h=2.0, z=0.0):
    k.box((w, w, h), (0, 0, z + h / 2), "#a0703f", rough=0.9, bevel=0.12)
    k.box((w + 0.25, w + 0.25, 0.35), (0, 0, z + h), "#7a4f2a", rough=0.85, bevel=0.1)              # rim
    for i in range(4):
        k.box((w + 0.04, w + 0.04, 0.08), (0, 0, z + 0.35 + i * 0.42), "#8a5d33", rough=0.95, bevel=0.0)   # weave


def hot_air_balloon(k):
    """A classic striped hot air balloon on the ground, tethered (her dad's sales lot). ~11 wide, 21 tall."""
    _basket(k, w=3.6, h=1.8)
    cz = 13.0
    _envelope(k, cz, 6.0, ("#ef4444", "#facc15", "#3b82f6", "#facc15"))
    for sx in (-1, 1):
        for sy in (-1, 1):
            _line(k, (sx * 1.7, sy * 1.7, 1.9), (sx * 2.3, sy * 2.3, cz - 6.3))
    k.cyl(0.5, 1.0, (0, 0, 3.4), "#334155", rough=0.4)                                             # burner


def pig_balloon(k, gary=True):
    """THE hot air balloon shaped like a pig: pink envelope with snout, ears, eyes, curly tail; a big basket with
    Gary in goggles peeking over the rim (front, +y side). Basket floor at z 0, rim z 2.3, envelope centre z 15."""
    import creatures
    W = 5.6
    _basket(k, w=W, h=2.3)
    cz, R = 15.0, 7.5
    pink, dk = creatures.PIG, creatures.PIG_DK
    k.sphere(R, (0, 0, cz), pink, scale=(1.05, 1.0, 0.95), rough=0.45)
    k.cyl(2.6, 1.6, (0, R * 1.02, cz - 0.6), dk, rot=(90, 0, 0), rough=0.45)                       # snout
    for sx in (-1, 1):
        k.box((0.5, 0.2, 1.0), (sx * 0.9, R * 1.02 + 0.8, cz - 0.6), "#7f2d45", bevel=0.06)          # nostrils
        k.sphere(0.95, (sx * 2.6, R * 0.86, cz + 2.3), "#ffffff", scale=(1, 0.5, 1.2), rough=0.3)   # eyes
        k.sphere(0.5, (sx * 2.5, R * 0.86 + 0.45, cz + 2.1), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.box((2.6, 0.5, 2.8), (sx * 4.6, 2.0, cz + R * 0.85), dk, rot=(-30, sx * 30, 0), bevel=0.2)  # ears
        for sy in (-1, 1):
            _line(k, (sx * (W / 2 - 0.2), sy * (W / 2 - 0.2), 2.3), (sx * 2.9, sy * 2.9, cz - R * 0.82))
    k.torus(1.0, 0.3, (0, -R * 1.0, cz + 0.8), dk, rot=(0, 90, 0))                                 # tail
    k.cyl(2.8, 1.2, (0, 0, cz - R * 0.98), dk, r2=3.6, rough=0.5)                                  # skirt
    k.cyl(0.55, 1.0, (0, 0, 4.4), "#334155", rough=0.4)                                            # burner
    k.sphere(0.6, (0, 0, 5.1), "#fb923c", emit=4.0, scale=(1, 1, 1.4))                             # flame
    if gary:                                                                                       # Gary, goggles on
        sub = Kit("gary_in_basket")
        creatures.pig(sub, opts=("goggles",))
        sub.root.parent = k.root
        sub.root.location = (-1.3, 0.9, 0.9)
        sub.root.scale = (0.95, 0.95, 0.95)


def pig_balloon_empty(k):
    pig_balloon(k, gary=False)


def news_mic(k):
    """A reporter's handheld microphone with a square red PIG TV flag (held; the head points away, +y)."""
    k.cyl(0.13, 1.3, (0, 0, 0.35), "#1f2937", rough=0.4)                                         # handle
    k.box((0.7, 0.7, 0.55), (0, 0, 1.05), "#dc2626", rough=0.4, bevel=0.06)                       # flag cube
    k.box((0.72, 0.5, 0.2), (0, 0.11, 1.05), "#ffffff", rough=0.4, bevel=0.02)                    # white stripe
    k.sphere(0.32, (0, 0, 1.55), "#4b5563", rough=0.35)                                           # mesh head


def wear_helmets(k):
    """Two bike helmets stacked on a head (worn: parented to the Head, origin = top of the head)."""
    for z, col in ((0.08, "#3b82f6"), (0.72, "#facc15")):
        k.sphere(0.86, (0, 0, z), col, scale=(1.0, 1.05, 0.66), rough=0.25)
        k.box((0.18, 1.6, 0.1), (0, 0, z + 0.53), "#ffffff", rough=0.3, bevel=0.03)
    for sx in (-1, 1):
        k.box((0.07, 0.1, 0.9), (sx * 0.7, 0, -0.4), "#111111", bevel=0.0)                        # chin straps


def wear_goggles(k):
    """Aviator goggles across the eyes (worn; origin = top of the head, front = the face side)."""
    k.box((1.32, 1.32, 0.22), (0, 0, -0.42), "#3b2a1a", rough=0.6, bevel=0.05)
    for sx in (-1, 1):
        k.torus(0.24, 0.07, (sx * 0.28, 0.68, -0.42), "#b45309", rot=(90, 0, 0), rough=0.4)
        k.cyl(0.22, 0.06, (sx * 0.28, 0.7, -0.42), "#7dd3fc", rot=(90, 0, 0), emit=0.3, rough=0.1)


# ------------------------------------------------------------------ frog pond (2026-12-04)
GOLDC, GOLDD = "#f6c43e", "#c98e1e"


def _crown(k, z, r, h, col=GOLDC, points=6, gems=("#e5322d", "#2563eb", "#16a34a")):
    k.cyl(r, h, (0, 0, z + h / 2), col, sides=28, rough=0.22, bevel=0.03)
    for i in range(points):
        a = 2 * math.pi * i / points
        k.box((r * 0.42, r * 0.22, h * 1.1), (math.cos(a) * r * 0.92, math.sin(a) * r * 0.92, z + h * 1.25), col,
              rot=(0, 0, math.degrees(a) + 90), rough=0.22, bevel=0.03)
        k.sphere(r * 0.11, (math.cos(a) * r * 0.92, math.sin(a) * r * 0.92, z + h * 1.85), col, rough=0.2)
    for i, g in enumerate(gems):
        a = math.radians(90 + (i - 1) * 40)
        k.sphere(r * 0.13, (math.cos(a) * r * 1.0, math.sin(a) * r * 1.0, z + h * 0.5), g, rough=0.1, emit=0.15)


def wear_tiara(k):
    """The princess's tiara: a thin gold band with a tall centre point and a pink gem (worn; front = +y)."""
    k.torus(0.62, 0.06, (0, 0.05, 0.3), GOLDC, rough=0.2)
    for (x, hgt) in ((-0.42, 0.22), (-0.22, 0.34), (0, 0.5), (0.22, 0.34), (0.42, 0.22)):
        y = 0.05 + math.sqrt(max(0.0, 0.62 ** 2 - x * x))
        k.box((0.1, 0.08, hgt), (x, y, 0.3 + hgt / 2), GOLDC, rough=0.2, bevel=0.02)
        k.sphere(0.07, (x, y, 0.3 + hgt), GOLDC, rough=0.2)
    k.sphere(0.13, (0, 0.72, 0.52), "#ff4fa3", rough=0.08, emit=0.3)


def wear_crown(k):
    """A prince's gold crown with a red velvet top and gems (worn; sits on the hair)."""
    k.sphere(0.5, (0, 0, 0.5), "#b91c1c", scale=(1, 1, 0.55), rough=0.8)
    _crown(k, 0.22, 0.58, 0.32)


def wear_knight_helm(k):
    """A full knight's great helm: steel, eye slit, breathing holes, red plume (worn; covers the whole head)."""
    st, dk = "#c3cad4", "#4b5563"
    k.box((1.45, 1.45, 1.5), (0, 0.02, -0.55), st, rough=0.28, bevel=0.3)
    k.box((1.5, 0.1, 0.12), (0, 0.76, -0.38), "#111827", bevel=0.0)                                # eye slit
    k.box((0.12, 0.1, 0.9), (0, 0.76, -0.85), dk, bevel=0.0)
    for x in (-0.36, -0.2, 0.2, 0.36):
        for z in (-0.8, -0.95):
            k.cyl(0.035, 0.08, (x, 0.77, z), "#111827", rot=(90, 0, 0))
    k.box((1.55, 1.55, 0.14), (0, 0.02, 0.15), dk, rough=0.3, bevel=0.05)
    k.box((0.22, 1.1, 0.55), (0, -0.1, 0.45), "#dc2626", rough=0.8, bevel=0.1)                     # plume
    k.sphere(0.32, (0, -0.55, 0.6), "#dc2626", scale=(0.7, 1.3, 1.0), rough=0.8)


def wear_shades(k):
    """Pop-star sunglasses: big black lenses, gold bridge (worn)."""
    for sx in (-1, 1):
        k.box((0.5, 0.08, 0.34), (sx * 0.3, 0.66, -0.45), "#0b0b10", rough=0.08, bevel=0.07)
    k.box((0.24, 0.06, 0.06), (0, 0.67, -0.38), GOLDC, bevel=0.0)
    k.box((1.32, 1.3, 0.06), (0, 0, -0.38), "#0b0b10", bevel=0.0)


def smoke_bomb(k):
    """A cartoon smoke bomb: purple ball with a white band and a lit fuse (held)."""
    k.sphere(0.42, (0, 0, 0.42), "#7c3aed", rough=0.3)
    k.torus(0.42, 0.05, (0, 0, 0.42), "#f5f3ff", rot=(90, 0, 0))
    k.cyl(0.06, 0.35, (0, 0, 0.95), "#a8a29e")
    k.sphere(0.1, (0, 0, 1.15), "#ffb02e", emit=4.0)


def receipt(k):
    """A long shop receipt: white paper, printed lines, a pink PAID stamp (held up to read)."""
    k.box((0.75, 0.03, 1.5), (0, 0, 0.75), "#fbfbf7", rough=0.7, bevel=0.0)
    for i in range(9):
        w = 0.55 if i % 3 else 0.38
        k.box((w, 0.035, 0.035), (-0.05, 0.01, 1.32 - i * 0.12), "#6b7280", bevel=0.0)
    k.box((0.5, 0.04, 0.2), (0.05, 0.02, 0.28), "#ec4899", rough=0.5, bevel=0.0)                   # PAID stamp
    k.box((0.75, 0.03, 0.3), (0, -0.08, 0.02), "#fbfbf7", rot=(35, 0, 0), rough=0.7, bevel=0.0)    # curl


def folding_chair(k):
    """A white folding chair carried in one hand (folded flat)."""
    k.box((1.2, 0.12, 2.2), (0, 0, 1.1), "#f8fafc", rough=0.5, bevel=0.03)
    k.box((1.2, 0.2, 0.12), (0, 0.06, 1.0), "#cbd5e1", bevel=0.02)


def _chair(k, x, y, yaw=0, col="#f8fafc"):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(dx, dy):
        return (x + dx * c - dy * s, y + dx * s + dy * c)
    k.box((1.3, 1.2, 0.14), P(0, 0) + (1.45,), col, rot=(0, 0, yaw), rough=0.5, bevel=0.04)
    k.box((1.3, 0.14, 1.3), P(0, -0.6) + (2.2,), col, rot=(0, 0, yaw), rough=0.5, bevel=0.04)
    for dx in (-0.55, 0.55):
        for dy in (-0.5, 0.5):
            k.box((0.1, 0.1, 1.45), P(dx, dy) + (0.72,), "#94a3b8", rot=(0, 0, yaw), bevel=0.0)


def chair_rows(k):
    """Rows of white folding chairs (4 rows x 10, centre aisle), facing -y (toward the pond)."""
    r = random.Random(4)
    for row in range(4):
        for i in range(-5, 6):
            if i == 0:
                continue
            _chair(k, i * 2.1 + r.uniform(-0.15, 0.15), row * 2.6, 180 + r.uniform(-6, 6))


def pond_net(k):
    """A long-handled pond skimmer net (held; pole points forward)."""
    k.cyl(0.08, 5.0, (0, 2.4, 0.3), "#b45309", rot=(90, 0, 0))
    k.torus(0.55, 0.06, (0, 5.2, 0.3), "#374151")
    k.sphere(0.52, (0, 5.2, 0.0), "#d1fae5", scale=(1, 1, 0.6), rough=0.9)


def armor_empty(k):
    """An empty suit of armour coming apart: helm, breastplate, arms, legs (it tumbles into the pond)."""
    st, dk = "#c3cad4", "#4b5563"
    k.box((1.45, 1.45, 1.5), (0, 0.2, 4.4), st, rough=0.28, bevel=0.3)                             # helm
    k.box((1.5, 0.1, 0.12), (0, 0.95, 4.55), "#111827", bevel=0.0)
    k.sphere(0.32, (0, -0.2, 5.4), "#dc2626", scale=(0.7, 1.3, 1.0), rough=0.8)
    k.box((2.1, 1.2, 2.0), (0, 0, 2.6), st, rough=0.3, bevel=0.25)                                 # breastplate
    k.box((0.9, 0.12, 0.9), (0, 0.62, 2.8), "#d92b3a", bevel=0.05)                                 # crest
    for sx in (-1, 1):
        k.box((0.8, 0.9, 1.9), (sx * 1.5, 0.1, 2.5), st, rot=(0, sx * 12, 0), rough=0.3, bevel=0.2)   # arms
        k.box((0.85, 0.95, 1.9), (sx * 0.52, 0, 0.95), st, rough=0.3, bevel=0.2)                    # legs
        k.box((0.9, 1.3, 0.3), (sx * 0.52, 0.25, 0.15), dk, bevel=0.08)


def pond_frogs(k):
    """The princess's pond crowd: ~60 small frogs on lily pads, a third with tiny gold crowns (spread over a 14 x 10
    oval centred on the origin; place it at water level)."""
    r = random.Random(9)
    pads, tries = [], 0
    while len(pads) < 60 and tries < 3000:
        tries += 1
        x, y = r.uniform(-7.0, 7.0), r.uniform(-5.0, 5.0)
        if (x / 7.2) ** 2 + (y / 5.2) ** 2 > 1:
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 1.5 for a, b in pads):
            continue
        pads.append((x, y))
    for (x, y) in pads:
        k.cyl(0.62, 0.06, (x, y, 0.04), "#2f9e44", sides=16, rough=0.6, bevel=0.0)
        yaw = r.uniform(0, 360)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        sc = r.uniform(0.32, 0.42)

        def P(dx, dy, dz):
            return (x + (dx * c - dy * s) * sc, y + (dx * s + dy * c) * sc, 0.07 + dz * sc)
        import realfrog
        if realfrog.available():                                                                     # the user's frog
            _, h = realfrog.add(k.root, P(0, 0, 0), yaw, size=2.0 * sc)
            if r.random() < 0.35:
                k.cyl(0.36 * sc, 0.3 * sc, P(0, 0.05, h / sc + 0.12), GOLDC, sides=12, rough=0.25, bevel=0.0)
            continue
        k.box((1.6, 1.8, 1.1), P(0, 0, 0.6), "#57c23a", rot=(0, 0, yaw), bevel=0.3 * sc)
        for sx in (-1, 1):
            k.sphere(0.3 * sc, P(sx * 0.45, 0.6, 1.35), "#ffffff", rough=0.2)
            k.sphere(0.16 * sc, P(sx * 0.45, 0.8, 1.38), "#111111", rough=0.15)
        if r.random() < 0.35:
            k.cyl(0.4 * sc, 0.35 * sc, P(0, 0.1, 1.45), GOLDC, sides=12, rough=0.25, bevel=0.0)
    for _ in range(14):                                                                            # water lilies
        x, y = r.uniform(-6, 6), r.uniform(-4, 4)
        if (x / 7.2) ** 2 + (y / 5.2) ** 2 > 0.9:
            continue
        k.sphere(0.22, (x, y, 0.12), "#f9a8d4", scale=(1, 1, 0.6), rough=0.5)


def pet_van(k):
    """The pet-shop delivery van: white body, teal stripe and side panel with a frog logo and paw prints (front = +x)."""
    import realvan
    if realvan.available():                          # the user's own white van from their Roblox scene
        realvan.add(k.root, length=13.5)
        return
    wht, teal, dark, glass = "#f8fafc", "#14b8a6", "#1f2937", "#7dd3fc"
    k.box((9.0, 4.2, 4.2), (-0.6, 0, 2.9), wht, rough=0.35, bevel=0.35)                           # box body
    k.box((2.6, 4.0, 2.8), (4.9, 0, 2.2), wht, rough=0.35, bevel=0.4)                              # cab
    k.box((0.1, 3.4, 1.3), (6.15, 0, 2.9), glass, rot=(0, -20, 0), rough=0.05, bevel=0.0)          # windscreen
    for sy in (-1, 1):
        k.box((9.0, 0.06, 0.6), (-0.6, sy * 2.12, 2.0), teal, bevel=0.0)                            # stripe
        k.box((4.6, 0.06, 2.0), (-1.0, sy * 2.13, 3.5), teal, rough=0.4, bevel=0.05)              # sign panel
        k.box((1.6, 0.06, 1.2), (4.9, sy * 2.02, 3.0), glass, rough=0.05, bevel=0.0)                # side window
        for x in (-3.4, 4.2):
            k.cyl(0.85, 0.6, (x, sy * 1.95, 0.85), dark, rot=(90, 0, 0), rough=0.8)                 # wheels
            k.cyl(0.4, 0.62, (x, sy * 1.95, 0.85), "#cbd5e1", rot=(90, 0, 0), rough=0.3)
        for (px, pz) in ((-2.6, 3.9), (-2.0, 3.2), (0.2, 3.9), (0.8, 3.1)):
            k.sphere(0.2, (px, sy * 2.18, pz), wht, scale=(1, 0.3, 1))                              # paw prints
        k.sphere(0.55, (-1.0, sy * 2.2, 3.5), "#57c23a", scale=(1.2, 0.3, 0.9))                     # frog logo
        for ex in (-0.3, 0.3):
            k.sphere(0.16, (-1.0 + ex, sy * 2.26, 3.85), "#ffffff", scale=(1, 0.4, 1))
    k.box((0.3, 3.0, 0.5), (6.2, 0, 1.2), "#9ca3af", bevel=0.1)                                     # bumper
    for sy in (-1, 1):
        k.sphere(0.25, (6.25, sy * 1.3, 2.0), "#fef9c3", emit=1.5)                                  # headlights


def pet_box(k):
    """The pet-shop delivery box: cardboard, air holes, a green frog sticker, taped shut."""
    k.box((2.2, 2.2, 1.8), (0, 0, 0.9), "#c9a26b", rough=0.9, bevel=0.05)
    k.box((2.25, 0.5, 1.85), (0, 0, 0.9), "#d9d2c3", rough=0.6, bevel=0.0)
    for x in (-0.65, 0.65):
        for z in (0.55, 1.05):
            k.cyl(0.1, 0.1, (x, 1.11, z), "#3f2a17", rot=(90, 0, 0))
    k.sphere(0.3, (0, 1.14, 1.3), "#57c23a", scale=(1.1, 0.25, 0.8))
    for ex in (-0.12, 0.12):
        k.sphere(0.08, (ex, 1.17, 1.5), "#ffffff", scale=(1, 0.4, 1))


def pet_box_open(k):
    """The same box with the flaps open (a frog creature can sit inside; a receipt sticks out)."""
    k.box((2.2, 2.2, 1.6), (0, 0, 0.8), "#c9a26b", rough=0.9, bevel=0.05)
    k.box((2.0, 2.0, 0.05), (0, 0, 1.55), "#4a3726", rough=0.9, bevel=0.0)
    for sx in (-1, 1):
        k.box((0.06, 2.2, 1.0), (sx * 1.45, 0, 1.9), "#c9a26b", rot=(0, sx * 35, 0), rough=0.9, bevel=0.0)
        k.box((2.2, 0.06, 1.0), (0, sx * 1.45, 1.9), "#c9a26b", rot=(sx * -35, 0, 0), rough=0.9, bevel=0.0)
    k.box((0.6, 0.03, 1.0), (0.55, 0.6, 1.95), "#fbfbf7", rot=(-12, 8, 0), rough=0.7, bevel=0.0)  # receipt


def tv_rig(k):
    """A TV camera on a tripod with a red LIVE light (lens toward +y)."""
    for a in (0, 120, 240):
        k.box((0.12, 0.12, 3.6), (math.sin(math.radians(a)) * 0.6, math.cos(math.radians(a)) * 0.6, 1.7), "#111827",
              rot=(math.cos(math.radians(a)) * 12, -math.sin(math.radians(a)) * 12, 0), bevel=0.0)
    k.box((1.0, 2.0, 1.1), (0, 0, 3.9), "#1f2937", rough=0.4, bevel=0.15)
    k.cyl(0.38, 0.7, (0, 1.25, 3.9), "#0f172a", rot=(90, 0, 0))
    k.cyl(0.3, 0.05, (0, 1.61, 3.9), "#60a5fa", rot=(90, 0, 0), rough=0.05, emit=0.2)
    k.sphere(0.13, (0.35, 0.9, 4.55), "#ef4444", emit=3.0)
    k.box((0.7, 0.06, 0.25), (0, 1.0, 4.6), "#ef4444", emit=1.0, bevel=0.0)


def stage_spot(k):
    """A small pop-star stage: pink riser with bulbs along the front edge (TV performance)."""
    k.box((8.0, 5.0, 0.8), (0, 0, 0.4), "#ec4899", rough=0.4, bevel=0.1)
    for i in range(8):
        k.sphere(0.16, (-3.5 + i, 2.52, 0.55), "#fde68a", emit=3.0)


# frozen minute (2026-12-05)
def lunch_table(k):
    """Cafeteria lunch table (top 10 x 3, z 3.1) with one long bench behind it (seat top 1.6, at y -2.4)."""
    top = k.box((10.0, 3.0, 0.2), (0, 0, 3.0), "#f8fafc", rough=0.4, bevel=0.08)      # white top
    k.box((10.1, 3.1, 0.12), (0, 0, 2.86), "#3b82f6", rough=0.5, bevel=0.03)           # blue edge band
    for sx in (-1, 1):
        k.box((0.3, 2.2, 2.8), (sx * 4.2, 0, 1.45), "#94a3b8", rough=0.3, bevel=0.06)  # steel legs
    seat = k.box((10.0, 1.3, 0.22), (0, -2.4, 1.5), "#3b82f6", rough=0.45, bevel=0.08)  # bench seat
    if getattr(S, "REAL", False):                                     # realistic look: Roblox wood-plank top + bench
        import realmats
        wood_m = realmats.roblox_wood("lunch_wood", plank=(5.0, 0.75))
        for ob in (top, seat):
            ob.data.materials[0] = wood_m
    for sx in (-1, 1):
        k.box((0.25, 0.9, 1.45), (sx * 4.2, -2.4, 0.72), "#94a3b8", rough=0.3, bevel=0.05)


def fries(k):
    k.box((0.62, 0.42, 0.62), (0, 0, 0.31), "#e5322d", rough=0.45, bevel=0.06)         # red carton
    k.box((0.3, 0.05, 0.22), (0, 0.22, 0.34), "#facc15", rough=0.5, bevel=0.02)        # logo
    import random
    rng = random.Random(5)
    for i in range(11):
        x, y = rng.uniform(-0.22, 0.22), rng.uniform(-0.13, 0.13)
        k.box((0.09, 0.09, 0.55), (x, y, 0.72 + rng.uniform(-0.06, 0.06)), "#fbbf24",
              rot=(rng.uniform(-12, 12), rng.uniform(-12, 12), 0), rough=0.6, bevel=0.02)


# wall clocks (frozen_minute insert shot, 2026-12-06): back against the wall at y = 0, face toward +y, centre at
# z = R (place the prop with pos z = height of the clock's bottom). Time shown: CLOCK_TIME (h, m, s).
CLOCK_TIME = (12, 40, 0)


def _clock_hands(k, R, y, cols, widths=(0.16, 0.11, 0.045), lens=(0.5, 0.78, 0.86), bevel=0.02):
    h, m, s = CLOCK_TIME
    angs = ((h % 12) * 30 + m * 0.5, m * 6 + s * 0.1, s * 6)
    for i, (a, w, L, c) in enumerate(zip(angs, widths, lens, cols)):
        L = L * R
        tail = 0.18 * R if i == 2 else 0.08 * R
        r = math.radians(a)
        mid = (L - tail) / 2
        k.box((w, 0.05, L + tail), (-math.sin(r) * mid, y + 0.06 * i, R + math.cos(r) * mid), c,
              rot=(0, -a, 0), rough=0.35, bevel=min(bevel, w * 0.3))
    k.cyl(0.11, 0.24, (0, y + 0.1, R), cols[2], rot=(90, 0, 0), rough=0.3)


def _clock_ticks(k, R, y, r_out, color, major=(0.11, 0.36), minor=(0.035, 0.12), minors=True):
    for i in range(60):
        if i % 5 and not minors:
            continue
        w, L = major if i % 5 == 0 else minor
        a = i * 6
        r = math.radians(a)
        d = r_out - L / 2
        k.box((w, 0.03, L), (-math.sin(r) * d, y, R + math.cos(r) * d), color, rot=(0, -a, 0), rough=0.5, bevel=0.0)


def _clock_text(k, body, loc, size, color, emit=0.0, rough=0.4):
    cu = bpy.data.curves.new(k.name + "_txt", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.015
    try:
        cu.font = bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf", check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new(k.name + "_txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(_m(color, rough, emit))
    ob.parent = k.root
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(180))
    return ob


def _clock_numerals(k, R, y, r_num, size, color, which=range(1, 13)):
    for n in which:
        r = math.radians(n * 30)
        _clock_text(k, str(n), (-math.sin(r) * r_num, y, R + math.cos(r) * r_num), size, color)


def clock_classic(k):
    """School wall clock: white face, thick black rim, black numbers and hands, red second hand."""
    R = 1.2
    k.cyl(R, 0.32, (0, 0.16, R), "#16181d", rot=(90, 0, 0), sides=48, rough=0.35, bevel=0.06)      # rim
    k.cyl(R * 0.88, 0.06, (0, 0.33, R), "#fbfaf6", rot=(90, 0, 0), sides=48, rough=0.6, bevel=0.0)  # face
    _clock_ticks(k, R, 0.37, R * 0.84, "#16181d", major=(0.09, 0.2), minor=(0.03, 0.08))
    _clock_numerals(k, R, 0.38, R * 0.56, 0.24, "#16181d")
    _clock_hands(k, R, 0.42, ("#16181d", "#16181d", "#e5322d"))


def clock_roblox(k):
    """Chunky Roblox-style clock: rounded orange block frame, cream face, block ticks, navy hands."""
    R = 1.2
    k.box((2.7, 0.36, 2.7), (0, 0.18, R), "#ff8a2a", rough=0.45, bevel=0.32)                       # frame
    k.box((2.1, 0.06, 2.1), (0, 0.37, R), "#fff4de", rough=0.6, bevel=0.12)                        # face
    _clock_ticks(k, R, 0.42, R * 0.84, "#1e3a5f", major=(0.16, 0.3), minors=False)
    _clock_hands(k, R, 0.46, ("#1e3a5f", "#1e3a5f", "#e5322d"), widths=(0.22, 0.16, 0.06), bevel=0.05)


def clock_wood(k):
    """Round clock in a Roblox-wood frame: cream face, brass hands, big 12 / 3 / 6 / 9."""
    R = 1.2
    rim = k.cyl(R, 0.34, (0, 0.17, R), "#9c6a3c", rot=(90, 0, 0), sides=48, rough=0.55, bevel=0.08)
    if getattr(S, "REAL", False):
        import realmats
        rim.data.materials[0] = realmats.roblox_wood("clock_wood", plank=(1.2, 0.3))
    k.cyl(R * 0.84, 0.06, (0, 0.35, R), "#f6ecd6", rot=(90, 0, 0), sides=48, rough=0.6, bevel=0.0)
    _clock_ticks(k, R, 0.39, R * 0.8, "#4a3423", major=(0.09, 0.18), minor=(0.03, 0.07))
    _clock_numerals(k, R, 0.4, R * 0.55, 0.3, "#4a3423", which=(12, 3, 6, 9))
    _clock_hands(k, R, 0.44, ("#3b2a1c", "#3b2a1c", "#c99a2e"))


def clock_digital(k):
    """Digital wall clock: black box, glowing red 12:40 and :00 seconds."""
    R = 0.75
    k.box((3.4, 0.36, 1.5), (0, 0.18, R), "#111318", rough=0.25, bevel=0.12)
    k.box((3.0, 0.04, 1.1), (0, 0.37, R), "#1b0a0a", rough=0.1, bevel=0.0)
    h, m, s = CLOCK_TIME
    _clock_text(k, "%d:%02d" % (h, m), (0.25, 0.4, R + 0.02), 0.78, "#ff2a1f", emit=4.0)
    _clock_text(k, "%02d" % s, (-1.1, 0.4, R - 0.2), 0.32, "#ff2a1f", emit=4.0)


# juno_shadow (2026-12-07)
UMB_OFF = (-2.7, -1.9)        # canopy centre from the grip (prop x, y): over the holder's head, not the fist


def _shaft(k, top, color="#2b2b30", r=0.07):
    """Straight pole from the grip (origin) to `top` (x, y, z)."""
    L = math.sqrt(sum(c * c for c in top))
    a = -math.asin(top[1] / L)
    b = math.asin(max(-1.0, min(1.0, top[0] / (L * math.cos(a)))))
    k.cyl(r, L, (top[0] / 2, top[1] / 2, top[2] / 2), color, rot=(math.degrees(a), math.degrees(b), 0),
          sides=10, rough=0.3, bevel=0.0)


def _sf(name, k, **kw):
    """Sketchfab model under the kit root (render/sfimport.py); False if it is not downloaded."""
    import sfimport as SF
    if not SF.have(name):
        return False
    SF.load(name, parent=k.root, **kw)
    return True


def umbrella(k):
    """Juno's huge black umbrella, open (held; pole leans from the fist so the canopy, r 3.1, sits over her head).
    Sketchfab "Elegant umbrella" (Araon, CC BY) when downloaded."""
    if _sf("umbrella", k, scale=0.045, rot=(17.0, -25.0, 0.0), anchor="raw", loc=(-0.53, -0.38, 1.37)):
        k.cyl(0.07, 1.5, (-0.30, -0.22, 0.85), "#111114", rot=(17.0, -25.0, 0.0), sides=12, rough=0.25, bevel=0.0)
        return                                    # raised 1.2 along its own pole (fix list 7 Dec): pole extension
    ox, oy = UMB_OFF
    _shaft(k, (ox, oy, 3.4))
    k.cyl(0.13, 0.9, (0, 0, 0.1), "#3b2416", sides=12, rough=0.6, bevel=0.03)                 # wood handle
    k.torus(0.28, 0.08, (0.28, 0, -0.35), "#3b2416", rot=(90, 0, 0), rough=0.6)                # J hook
    k.cyl(3.1, 1.2, (ox, oy, 3.75), "#121216", r2=0.18, sides=10, rough=0.55, bevel=0.04)     # canopy
    for i in range(10):                                                                     # rib tips
        a = 2 * math.pi * (i + 0.5) / 10
        k.sphere(0.07, (ox + math.cos(a) * 3.05, oy + math.sin(a) * 3.05, 3.17), "#9ca3af", rough=0.3)
    k.cyl(0.05, 0.5, (ox, oy, 4.55), "#9ca3af", sides=8, bevel=0.0)                           # ferrule


def umbrella_broken(k):
    """The same umbrella after the stage light: half the canopy torn away, bent top, bare ribs sticking out."""
    ox, oy = UMB_OFF
    _shaft(k, (ox * 0.6, oy * 0.6, 2.2))
    _shaft(k, (ox + 0.6, oy, 3.4))
    k.cyl(0.13, 0.9, (0, 0, 0.1), "#3b2416", sides=12, rough=0.6, bevel=0.03)
    k.torus(0.28, 0.08, (0.28, 0, -0.35), "#3b2416", rot=(90, 0, 0), rough=0.6)
    if _sf("umbrella_broken", k, fit=3.4, anchor="center", loc=(ox * 0.8, oy * 0.8, 3.6), tint="dark"):
        return                                    # Sketchfab "Broken Umbrella" (syltrine, CC BY), dyed black
    k.cyl(2.4, 0.95, (ox + 1.0, oy, 3.4), "#121216", r2=0.18, rot=(0, 28, 0), sides=5, rough=0.55)
    for i, (dx, dz, ry) in enumerate(((-1.4, 3.4, -60), (-1.1, 3.8, -35), (-0.5, 4.2, -20))):
        k.box((2.0, 0.06, 0.06), (ox + dx, oy + 0.3 * (i - 1), dz), "#9ca3af", rot=(0, ry, 25 * (i - 1)), bevel=0.0)
    k.box((1.0, 0.04, 0.8), (ox - 1.0, oy + 0.5, 3.0), "#121216", rot=(20, -40, 10), rough=0.6, bevel=0.0)


def stage_light(k):
    """A giant theatre can light hanging from its yoke (origin = where the yoke meets the truss, light below).
    Sketchfab "Stage Light" (Daniyal Malik, CC BY) hung upside down when downloaded."""
    if _sf("stage_light", k, fit=4.6, fit_axis="z", rot=(180.0, 0.0, 0.0), anchor="top"):
        return
    k.box((0.25, 0.25, 1.4), (0, 0, -0.7), "#1f2937", bevel=0.03)                             # hanger
    k.box((3.2, 0.3, 0.3), (0, 0, -1.4), "#111827", bevel=0.05)                               # yoke top
    for sx in (-1, 1):
        k.box((0.3, 0.3, 1.8), (sx * 1.5, 0, -2.2), "#111827", bevel=0.05)
    k.cyl(1.25, 3.2, (0, 0, -3.0), "#1f2937", rot=(70, 0, 0), sides=24, rough=0.35, bevel=0.06)  # can
    k.cyl(1.05, 0.12, (0, 1.55, -3.55), "#fff7d6", rot=(70, 0, 0), sides=24, emit=6.0, bevel=0.0)  # lens


def stage_light_base(k):
    """The same hanging can light, origin at its BOTTOM (so camera framing and checks see its real box);
    plans place it 4.6 lower than a stage_light (juno_shadow, 7 Dec)."""
    if _sf("stage_light", k, fit=4.6, fit_axis="z", rot=(180.0, 0.0, 0.0), anchor="base"):
        return
    k.box((3.2, 2.0, 2.6), (0, 0, 1.3), "#111827", bevel=0.05)


def stage_light_smashed(k):
    """The stage light after the fall: can on its side, cracked lens, yoke bent, glass shards (floor prop)."""
    if _sf("stage_light", k, fit=4.6, rot=(95.0, 0.0, 20.0), anchor="base"):
        for i in range(14):
            a = i * 2.39
            r = 1.6 + (i % 4) * 0.55
            k.box((0.35, 0.25, 0.05), (math.cos(a) * r, math.sin(a) * r + 0.8, 0.03), "#e5edf5",
                  rot=(0, 0, i * 37), rough=0.1, bevel=0.0)
        return
    k.cyl(1.25, 3.2, (0, 0, 1.25), "#1f2937", rot=(90, 0, 20), sides=24, rough=0.35, bevel=0.06)
    k.cyl(1.05, 0.12, (0.55, 1.5, 1.25), "#c9c2a8", rot=(90, 0, 20), sides=24, rough=0.2, bevel=0.0)
    k.box((3.0, 0.3, 0.3), (-0.6, -1.9, 0.3), "#111827", rot=(0, 0, 35), bevel=0.05)
    k.box((0.3, 0.3, 1.6), (-1.9, -1.0, 0.6), "#111827", rot=(50, 0, 30), bevel=0.05)
    for i in range(14):
        a = i * 2.39
        r = 1.6 + (i % 4) * 0.55
        k.box((0.35, 0.25, 0.05), (math.cos(a) * r, math.sin(a) * r + 0.8, 0.03), "#e5edf5",
              rot=(0, 0, i * 37), rough=0.1, bevel=0.0)


def fountain(k):
    """The school fountain (rebuilt 2026-12-07): a round stone basin (r 6.3, rim 1.8 high) holding real-looking
    rippling water (realmats.water, level 1.35), with the Sketchfab "Medieval Fountain" tiers (CC BY) in the middle
    (r 2.6, 8 high) and water falling from its bowls. A kid pushed in stands knee-deep (lift ~0.6)."""
    import realmats as R
    stone = R.stone_blocks("ft_stone", "#cfc6b4", "#bdb3a0", "#8f8676", block=(1.6, 0.8), rough=0.75)
    cap = R.stone_blocks("ft_cap", "#ddd5c4", "#cfc6b4", "#9a917f", block=(2.4, 0.6), rough=0.55)
    n = 40
    for i in range(n):                                       # wall ring + rim cap
        a = 2 * math.pi * (i + 0.5) / n
        w = 2 * math.pi * 6.0 / n + 0.06
        o = k.box((w, 0.6, 1.6), (math.cos(a) * 6.0, math.sin(a) * 6.0, 0.8), "#cfc6b4",
                  rot=(0, 0, math.degrees(a) + 90), bevel=0.02)
        o.data.materials[0] = stone
        o = k.box((w + 0.05, 0.9, 0.22), (math.cos(a) * 6.05, math.sin(a) * 6.05, 1.71), "#ddd5c4",
                  rot=(0, 0, math.degrees(a) + 90), bevel=0.04)
        o.data.materials[0] = cap
    fl = k.cyl(5.75, 0.12, (0, 0, 0.06), "#6b7d74", sides=48, bevel=0.0)              # basin floor
    fl.data.materials[0] = R.stone_blocks("ft_floor", "#5f716a", "#56675f", "#3f4c46", block=(1.2, 1.2), rough=0.6)
    wt = k.cyl(5.78, 0.06, (0, 0, 1.32), "#1f5546", sides=64, rough=0.02, bevel=0.0)   # water surface
    wt.data.materials[0] = R.water("ft_water", deep="#0d3b3f", shallow="#3b8c84")
    import sfimport as SF
    if SF.have("fountain_medieval"):
        SF.load("fountain_medieval", parent=k.root, scale=0.04, anchor="raw", loc=(0.0, 0.0, 0.12 + 75.0 * 0.04),
                skip=("Object_2", "Object_3"))
    else:
        k.cyl(0.6, 3.4, (0, 0, 2.7), "#c9c3b6", sides=16, rough=0.8)
    fall = R.water("ft_fall", deep="#bfe6ee", shallow="#e9fbff")
    for i in range(16):                                      # thin sheets of water falling from the lower tier
        a = 2 * math.pi * i / 16
        o = k.cyl(0.07, 1.6, (math.cos(a) * 2.62, math.sin(a) * 2.62, 1.35 + 0.8), "#e9fbff", sides=6, bevel=0.0)
        o.data.materials[0] = fall
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        o = k.cyl(0.05, 1.5, (math.cos(a) * 1.65, math.sin(a) * 1.65, 4.6), "#e9fbff", sides=6, bevel=0.0)
        o.data.materials[0] = fall


def dodgeball(k):
    """A red rubber playground dodgeball (Sketchfab "Dodgeball" by Laurie Annis, CC BY, when downloaded)."""
    if _sf("dodgeball", k, fit=1.5, anchor="base"):
        return
    k.sphere(0.75, (0, 0, 0.75), "#dc2626", rough=0.45)
    k.torus(0.75, 0.04, (0, 0, 0.75), "#991b1b", rough=0.5)


def wear_hoodie(k):
    """A grey hood pulled up over the head (worn; front = +y: open face, drawstrings)."""
    k.sphere(0.95, (0, -0.12, -0.5), "#6b7280", scale=(1.0, 1.0, 1.15), rough=0.95)
    k.box((1.3, 0.25, 1.25), (0, 0.78, -0.65), "#4b5563", rough=0.95, bevel=0.2)              # face opening rim
    for sx in (-0.25, 0.25):
        k.cyl(0.04, 0.8, (sx, 0.85, -1.55), "#e5e7eb", sides=6, bevel=0.0)


def magic_wand(k):
    """A stage magician's wand, hand-modelled: glossy black lacquer shaft (slight taper), polished ivory tips and a
    thin gold band at the grip (held)."""
    k.cyl(0.075, 1.36, (0, 0, 1.0), "#0b0b0d", r2=0.065, sides=16, rough=0.12, bevel=0.0)
    k.cyl(0.08, 0.32, (0, 0, 0.16), "#f4efe4", sides=16, rough=0.18, bevel=0.02)
    k.cyl(0.07, 0.32, (0, 0, 1.84), "#f4efe4", sides=16, rough=0.18, bevel=0.02)
    k.sphere(0.072, (0, 0, 2.0), "#f4efe4", rough=0.18)
    k.cyl(0.085, 0.05, (0, 0, 0.34), "#d4a72c", sides=16, rough=0.2, bevel=0.0)


def wear_cape(k):
    """A black satin magician's cape with a red lining and a stand-up collar, hung from the neck behind the
    shoulders down to the knees (worn: parented to the head, origin at the head's top centre, front = +y)."""
    blk, red = "#0c0c10", "#8b0d18"
    k.box((2.5, 0.5, 0.75), (0, -0.55, -1.45), blk, rot=(-18, 0, 0), rough=0.25, bevel=0.06)      # collar
    k.box((2.4, 0.08, 0.6), (0, -0.33, -1.45), red, rot=(-18, 0, 0), rough=0.35, bevel=0.0)
    k.box((2.9, 0.12, 3.6), (0, -0.78, -3.55), blk, rot=(-7, 0, 0), rough=0.22, bevel=0.04)      # back panel
    k.box((2.7, 0.04, 3.4), (0, -0.70, -3.5), red, rot=(-7, 0, 0), rough=0.35, bevel=0.0)        # lining
    for sx in (-1, 1):                                                                     # wrap-round side panels
        k.box((1.0, 0.12, 3.4), (sx * 1.55, -0.45, -3.45), blk, rot=(-5, 0, sx * 38), rough=0.22, bevel=0.04)
        k.box((0.9, 0.04, 3.2), (sx * 1.5, -0.38, -3.4), red, rot=(-5, 0, sx * 38), rough=0.35, bevel=0.0)
    k.sphere(0.12, (0.55, 0.1, -1.75), "#d4a72c", rough=0.2)                              # clasp


def shadow_tendril(k):
    """Juno's stretched shadow (fixed layout for the gym): from her seat (origin) along -y over the floor 4.6 studs
    to the stage front, up the 2.8 skirt, 6 studs along the stage to a shadow HAND wrapped round an ankle at
    (0, -10.6, 3.2). Wavy dark ribbon, slightly raised so it never z-fights."""
    col = "#15153a"
    pts = []
    for i in range(24):                                       # floor run
        y = -4.6 * i / 23
        pts.append((0.35 * math.sin(i * 0.9), y, 0.06))
    for i in range(1, 7):                                     # up the stage skirt
        pts.append((0.35 * math.sin((24 + i) * 0.9), -4.6 - 0.15, 0.06 + 2.8 * i / 6))
    for i in range(1, 22):                                    # along the stage floor
        y = -4.75 - 5.8 * i / 21
        pts.append((0.3 * math.sin((30 + i) * 0.9) * (1 - i / 22), y, 2.86))
    for a, b in zip(pts, pts[1:]):
        mx, my, mz = ((a[j] + b[j]) / 2 for j in range(3))
        dx, dy, dz = (b[j] - a[j] for j in range(3))
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        yaw = math.degrees(math.atan2(-dx, dy))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        k.box((0.55, L + 0.12, 0.1), (mx, my, mz), col, rot=(pitch, 0, yaw), rough=0.9, bevel=0.03)
    k.torus(0.62, 0.17, (0, -10.6, 3.25), col, rough=0.9)                       # fingers round the ankle
    for i in range(4):
        a = math.radians(-60 + i * 40)
        k.box((0.18, 0.7, 0.16), (math.cos(a) * 0.6, -10.6 + math.sin(a) * 0.6, 3.5), col, rot=(0, 0, math.degrees(a)),
              rough=0.9, bevel=0.05)


# ------------------------------------------------------------------ sticky notes (2026-12-07)
LIE_COLS = ("#ff8fc8", "#7fd6ff", "#9df58a", "#ffb056", "#c6a2ff", "#ff6f6f", "#5eead4")
NOTE_YEL = "#ffe14d"


def _note_text(k, body, loc, size, color="#1f2937", rot=(90, 0, 180)):
    """Handwritten words (Ink Free) on a note; default faces +y."""
    cu = bpy.data.curves.new(k.name + "_ntxt", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.004
    cu.space_line = 0.85
    for f in ("C:/Windows/Fonts/Inkfree.ttf", "C:/Windows/Fonts/segoeprb.ttf", "C:/Windows/Fonts/comicbd.ttf"):
        try:
            cu.font = bpy.data.fonts.load(f, check_existing=True)
            break
        except Exception:
            pass
    ob = bpy.data.objects.new(k.name + "_ntxt", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(_m(color, 0.6))
    ob.parent = k.root
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def _forehead_notes(k, n, seed=43):
    """n lie notes stuck on and round the forehead, layered outward like feathers; the first n are always the same
    notes (seeded), so 43 -> 44 adds exactly one new note. Head space: origin = top centre, face = +y at ~0.66,
    eyes ~z -0.45, so notes stay above z -0.3 on the front and spill over the top and the temples."""
    import random as _r
    rng = _r.Random(seed)
    for i in range(n):
        lay = i // 12
        zone = rng.random()
        s = 0.24 + rng.uniform(-0.03, 0.03)
        col = rng.choice(LIE_COLS)
        spin = rng.uniform(-28, 28)
        if zone < 0.6 or i >= 40:                           # forehead band; every new note (41+) lands here
            x = rng.uniform(-0.52, 0.52)
            z = rng.uniform(-0.03, 0.13) + lay * 0.02
            y = 0.69 + lay * 0.03 + rng.uniform(0, 0.015)
            k.box((s, 0.012, s), (x, y, z), col, rot=(rng.uniform(-14, -3), spin, 0), rough=0.7, bevel=0.0)
        elif zone < 0.85:                                   # over the top edge, sticking up
            x = rng.uniform(-0.55, 0.55)
            y = rng.uniform(0.25, 0.62)
            k.box((s, s, 0.012), (x, y, 0.03 + lay * 0.03), col, rot=(rng.uniform(-35, -10), 0, spin), rough=0.7,
                  bevel=0.0)
        else:                                               # temples
            sx = rng.choice((-1, 1))
            k.box((0.012, s, s), (sx * (0.69 + lay * 0.03), rng.uniform(0.15, 0.55), rng.uniform(-0.12, 0.08)), col,
                  rot=(spin, sx * rng.uniform(5, 25), 0), rough=0.7, bevel=0.0)


def _mk_notes(n):
    def fn(k):
        _forehead_notes(k, n)
    fn.__name__ = "wear_notes%d" % n
    fn.__doc__ = "Wren's %d lie notes on her forehead (worn)." % n
    return fn


for _n in range(43, 48):
    globals()["wear_notes%d" % _n] = _mk_notes(_n)


def wear_note_yellow(k):
    """THE yellow note: one bright square dead centre on the forehead, in front of everything (worn)."""
    k.box((0.42, 0.014, 0.42), (0, 0.9, -0.02), NOTE_YEL, rot=(-5, 4, 0), rough=0.6, bevel=0.0, emit=0.08)


def wear_note_yellow_me(k):
    """A yellow note on the narrator's forehead, under the backwards cap's strap (worn)."""
    k.box((0.36, 0.014, 0.36), (0.12, 0.93, -0.2), NOTE_YEL, rot=(-6, -8, 0), rough=0.6, bevel=0.0, emit=0.08)


CAP_MODEL = "cap_flo"   # user pick 7 Dec: Sketchfab "Baseball Cap" by FLO_wav (CC BY); file comes tipped back 25 deg
CAP_FIT = dict(fit=1.3, fit_axis="x", anchor="base", rot=(25.0, 0.0, 0.0), loc=(0.0, -0.27, -0.37), tint="black")


def wear_cap_back(k):
    """The narrator's black cap worn BACKWARDS: dome on the head, brim sticking out the back, the snapback strap and
    a silver buckle over the forehead (worn; front = +y).
    Real model first (7 Dec, user: "a real cap", then picked FLO_wav's cap): dyed black. In the file the brim points
    -y and the snapback strap +y, so (after levelling) it is already backwards on our heads."""
    if _sf(CAP_MODEL, k, **CAP_FIT):
        return
    blk = "#121214"
    k.sphere(0.74, (0, -0.02, -0.12), blk, scale=(1.0, 1.0, 0.62), rough=0.7)
    k.box((1.42, 1.36, 0.28), (0, -0.02, -0.2), blk, rough=0.7, bevel=0.1)          # band round the head
    k.box((1.05, 0.75, 0.06), (0, -0.98, -0.22), blk, rot=(-8, 0, 0), rough=0.7, bevel=0.15)   # brim, behind
    k.box((0.78, 0.06, 0.16), (0, 0.69, -0.16), "#3a3a40", rough=0.5, bevel=0.02)    # strap opening
    k.box((0.5, 0.05, 0.08), (0, 0.72, -0.13), "#9aa0a8", rough=0.35, bevel=0.01)    # strap
    k.box((0.2, 0.07, 0.11), (0.14, 0.74, -0.13), "#e5e7eb", rough=0.15, bevel=0.01)  # buckle
    k.sphere(0.06, (0, 0.0, 0.33), blk, rough=0.7)                                     # top button


def wear_beanie(k):
    """A knitted beanie yanked down low over the forehead to just above the eyes (worn)."""
    col, rib = "#2b2f45", "#22263a"
    k.sphere(0.8, (0, 0, -0.08), col, scale=(1.0, 1.0, 0.72), rough=0.95)
    k.box((1.46, 1.46, 0.36), (0, 0, -0.3), rib, rough=0.95, bevel=0.14)           # cuff, down to z -0.48
    for i in range(9):
        k.box((0.05, 0.02, 0.34), (-0.6 + i * 0.15, 0.74, -0.3), "#1b1e2e", rough=0.95, bevel=0.0)   # ribs
    k.sphere(0.2, (0, 0, 0.55), "#d6d9e6", rough=0.95)                              # pom


def ruler(k):
    """A wooden school ruler (held; long axis forward +y), with tick marks."""
    k.box((0.32, 3.2, 0.05), (0, 1.5, 0), "#e8c37a", rough=0.5, bevel=0.01)
    for i in range(16):
        L = 0.14 if i % 2 else 0.22
        k.box((L, 0.025, 0.012), (0.16 - L / 2, 0.05 + i * 0.19, 0.03), "#3b2a1a", bevel=0.0)


def _held_note(k, text, col=NOTE_YEL, s=1.05):
    """A big readable sticky note held up toward the camera (+y), words in black marker."""
    k.box((s, 0.03, s), (0, 0.05, 0.25), col, rough=0.65, bevel=0.0)
    _note_text(k, text, (0, 0.075, 0.25), 0.2)


def note_window(k):
    """Held note: I BROKE THE WINDOW (pink)."""
    _held_note(k, "I broke\nthe\nwindow", "#ff8fc8")


def note_cake(k):
    """Held note: I ATE THE CLASS CAKE (blue)."""
    _held_note(k, "I ate\nthe class\ncake", "#7fd6ff")


def note_hamster(k):
    """Held note: I LOST THE HAMSTER (green)."""
    _held_note(k, "I lost\nthe\nhamster", "#9df58a")


def note_dontlike(k):
    """Held note: I DON'T LIKE HIM (yellow)."""
    _held_note(k, "I don't\nlike\nhim", NOTE_YEL)


def report_card(k):
    """Held report card (sticky_notes b11, user 8 Dec): HISTORY  F in red, "See me!" (faces +y, the camera)."""
    k.box((1.0, 0.03, 1.3), (0, 0.05, 0.35), "#fbfbf5", rough=0.8, bevel=0.0)
    k.box((1.0, 0.034, 0.22), (0, 0.052, 0.89), "#2b4c9b", rough=0.6, bevel=0.0)
    _note_text(k, "REPORT CARD", (0, 0.075, 0.89), 0.12, color="#ffffff")
    _note_text(k, "History", (-0.2, 0.075, 0.5), 0.17)
    _note_text(k, "F", (0.3, 0.075, 0.45), 0.6, color="#d1161b")
    _note_text(k, "See me!", (0, 0.075, 0.0), 0.15, color="#d1161b")


def note_me(k):
    """Held note: ME (orange), the trophy case lie."""
    _held_note(k, "Me.", "#ffb056")


def yellow_notes(k):
    """A fat fistful of crumpled yellow notes, a few smoothed flat ones showing I don't like him (held)."""
    import random as _r
    rng = _r.Random(7)
    for i in range(14):
        k.sphere(0.2, (rng.uniform(-0.35, 0.35), rng.uniform(-0.1, 0.25), rng.uniform(0.0, 0.5)), NOTE_YEL,
                 scale=(1, rng.uniform(0.6, 1.0), rng.uniform(0.7, 1.1)), rough=0.8)
    for i in range(3):
        k.box((0.6, 0.02, 0.6), (rng.uniform(-0.2, 0.2), 0.32 + i * 0.03, 0.35 + i * 0.05), NOTE_YEL,
              rot=(0, rng.uniform(-15, 15), 0), rough=0.65, bevel=0.0)
    _note_text(k, "I don't\nlike him", (0.0, 0.39, 0.45), 0.11)


def desk_notes(k):
    """Wren's desk, lid up and stuffed: a heap of flat and crumpled lie notes (all colours) spilling over, and under
    them hundreds of yellow ones. Sits ON a classroom desk top (origin = desk top centre, 3.2 x 2.0)."""
    import random as _r
    rng = _r.Random(11)
    k.box((3.0, 0.12, 1.6), (0, -0.98, 0.8), "#c9a274", rot=(-14, 0, 0), rough=0.4, bevel=0.03)   # lid propped up
    def note(x, y, z, col, s=0.42):
        k.box((s, s, 0.012), (x, y, z), col, rot=(rng.uniform(-35, 35), rng.uniform(-35, 35), rng.uniform(0, 90)),
              rough=0.65, bevel=0.0)
    def ball(x, y, z, col):                                # a crumpled note: lumpy, flattened, faceted
        r = rng.uniform(0.13, 0.2)
        k.box((r * 2, r * 1.7, r * 1.4), (x, y, z), col, rot=(rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90)),
              rough=0.85, bevel=r * 0.6)
    for i in range(140):                                  # yellow layer underneath
        note(rng.uniform(-1.4, 1.4), rng.uniform(-0.8, 0.8), rng.uniform(0.02, 0.3), NOTE_YEL)
    for i in range(110):                                  # coloured lie notes on top, some crumpled
        x, y, z = rng.uniform(-1.4, 1.4), rng.uniform(-0.85, 0.9), rng.uniform(0.25, 0.65)
        (ball if rng.random() < 0.35 else note)(x, y, z, rng.choice(LIE_COLS))
    for i in range(18):                                   # spilling over the front edge and onto the floor
        note(rng.uniform(-1.5, 1.5), rng.uniform(0.9, 1.3), rng.uniform(-0.1, 0.3), rng.choice(LIE_COLS + (NOTE_YEL,)))
    for i in range(14):
        note(rng.uniform(-1.8, 1.8), rng.uniform(1.2, 2.6), -2.98, rng.choice(LIE_COLS + (NOTE_YEL,)))


def glass_shards(k):
    """The smashed trophy case: glass shards and fallen trophies all over the hallway floor (origin = floor at the
    case front centre; spreads toward -y), plus the skateboard upside down."""
    import random as _r
    rng = _r.Random(5)
    glass = "#d9f1ff"
    for i in range(60):
        s = rng.uniform(0.15, 0.6)
        k.box((s, s * rng.uniform(0.4, 1.0), 0.03), (rng.uniform(-5.0, 5.0), rng.uniform(-6.0, 0.5), 0.03), glass,
              rot=(0, 0, rng.uniform(0, 180)), rough=0.03, bevel=0.0, emit=0.15)
    for (x, y, rz) in ((-1.5, -2.0, 30), (1.8, -3.2, 110), (0.2, -1.2, 75)):      # knocked-over trophies
        k.cyl(0.35, 0.3, (x, y, 0.35), "#3b2a1a", rot=(90, 0, rz), rough=0.4)
        k.cyl(0.18, 1.0, (x + 0.6 * math.cos(math.radians(rz)), y + 0.6 * math.sin(math.radians(rz)), 0.35),
              "#f6c43e", rot=(90, 0, rz), rough=0.2)
    k.box((1.0, 3.0, 0.12), (3.2, -1.5, 0.55), "#1f2937", rot=(0, 180, 20), rough=0.4, bevel=0.05)   # skateboard
    for sy in (-1, 1):
        for sx in (-1, 1):
            k.cyl(0.18, 0.2, (3.2 + sx * 0.4 + sy * 0.35, -1.5 + sy * 1.05, 0.8), "#f8fafc", rot=(0, 90, 20))


def case_broken(k):
    """Jagged glass left in the trophy case frame (8 wide): four teeth of glass (front = -y face)."""
    glass = "#d9f1ff"
    for (x, w, h, tilt) in ((-3.3, 1.3, 1.6, 8), (-2.2, 0.8, 0.8, -10), (2.6, 1.6, 1.2, 12), (3.5, 0.8, 2.0, -6)):
        k.box((w, 0.05, h), (x, 0, h / 2), glass, rot=(0, tilt, 0), rough=0.03, bevel=0.0, emit=0.1)


def book_open(k):
    """cursed_chair 2026-12-08: an open hardback held up to read (pages face the reader, -y)."""
    for sx in (-1, 1):
        k.box((0.62, 0.06, 0.85), (sx * 0.33, 0.0, 0.4), "#7f1d1d", rot=(0, sx * 0.25, 0), rough=0.6, bevel=0.01)
        k.box((0.56, 0.08, 0.78), (sx * 0.31, -0.04, 0.4), "#f5efe0", rot=(0, sx * 0.25, 0), rough=0.9, bevel=0.0)


def book_closed(k):
    """The same book shut (cursed_chair: "She closed her book")."""
    k.box((0.66, 0.22, 0.88), (0, 0, 0.42), "#7f1d1d", rough=0.6, bevel=0.02)
    k.box((0.6, 0.18, 0.82), (0.04, 0, 0.42), "#f5efe0", rough=0.9, bevel=0.0)
    k.box((0.5, 0.235, 0.08), (0, 0, 0.62), "#d4a017", rough=0.4, bevel=0.0)


def football(k):
    """American football (held)."""
    k.sphere(0.42, (0, 0.3, 0.1), "#7a3b1a", scale=(0.62, 1.0, 0.62), rough=0.6)
    k.box((0.05, 0.36, 0.03), (0, 0.3, 0.36), "#ffffff", rough=0.5, bevel=0.0)


def clipboard(k):
    """Principal's clipboard (held, faces +y)."""
    k.box((0.9, 0.05, 1.2), (0, 0.05, 0.4), "#a16207", rough=0.6, bevel=0.01)
    k.box((0.8, 0.06, 1.0), (0, 0.06, 0.35), "#fbfbf5", rough=0.9, bevel=0.0)
    k.box((0.4, 0.1, 0.15), (0, 0.07, 0.97), "#9ca3af", rough=0.2, bevel=0.0)


# ------------------------------------------------------------------ giant_crush props (10 Dec 2026)

def wear_witch_hat(k):
    """Tall pointed witch hat (worn): wide brim at the forehead line, crooked purple cone, gold band + buckle."""
    k.cyl(1.35, 0.08, (0, 0, -0.32), "#1d1426", sides=32, rough=0.9, bevel=0.02)           # brim
    k.cyl(0.72, 1.1, (0, 0, 0.25), "#2a1a3a", r2=0.5, sides=24, rough=0.9, bevel=0.02)     # crown
    k.cyl(0.74, 0.18, (0, 0, -0.18), "#d4a017", sides=24, rough=0.4, bevel=0.01)          # band
    k.box((0.3, 0.06, 0.26), (0, 0.74, -0.18), "#facc15", rough=0.3, bevel=0.01)          # buckle
    k.cyl(0.5, 0.9, (0, -0.08, 1.2), "#2a1a3a", r2=0.24, rot=(-10, 0, 0), sides=20, rough=0.9, bevel=0.0)
    k.cyl(0.24, 0.7, (0, -0.32, 1.9), "#2a1a3a", r2=0.02, rot=(-32, 0, 0), sides=16, rough=0.9, bevel=0.0)


def wear_army_helmet(k):
    """Olive army helmet (worn), low over the brow, chin-strap hints."""
    k.sphere(0.86, (0, 0, -0.2), "#4b5a33", scale=(1.0, 1.05, 0.72), rough=0.85)
    k.cyl(0.98, 0.07, (0, 0, -0.5), "#3f4b2a", sides=28, rough=0.85, bevel=0.02)
    k.box((0.1, 0.06, 0.7), (0.78, 0.0, -0.8), "#2f2a22", rough=0.9, bevel=0.0)
    k.box((0.1, 0.06, 0.7), (-0.78, 0.0, -0.8), "#2f2a22", rough=0.9, bevel=0.0)


def megaphone(k):
    """Principal's megaphone (held, horn points along +y = out of the fist)."""
    k.cyl(0.14, 0.7, (0, 0.2, 0), "#e5e7eb", rot=(-90, 0, 0), sides=14, rough=0.4)          # handle tube
    k.cyl(0.2, 1.5, (0, 1.1, 0), "#f8fafc", r2=0.62, rot=(-90, 0, 0), sides=24, rough=0.35)  # horn
    k.cyl(0.64, 0.12, (0, 1.88, 0), "#dc2626", rot=(-90, 0, 0), sides=24, rough=0.4)         # red rim
    k.box((0.16, 0.22, 0.5), (0, 0.45, -0.32), "#111827", rough=0.5, bevel=0.03)          # pistol grip
    k.cyl(0.45, 0.04, (0, 1.95, 0), "#1f2937", rot=(-90, 0, 0), sides=24, rough=0.6)         # dark mouth


def scroll_curse(k):
    """Old parchment scroll held open in front (faces +y and -y), wooden rollers top and bottom, red ink lines."""
    k.box((1.5, 0.03, 1.9), (0, 0.15, 0.55), "#efdcab", rough=0.95, bevel=0.0)
    for z in (1.55, -0.45):
        k.cyl(0.11, 1.8, (0, 0.15, z), "#6b3f24", rot=(0, 90, 0), sides=12, rough=0.7)
        for x in (-0.95, 0.95):
            k.sphere(0.13, (x, 0.15, z), "#4a2a17", rough=0.6)
    for i in range(7):
        w = 1.1 if i % 3 else 0.8
        for yy in (0.12, 0.18):
            k.box((w, 0.01, 0.06), (0, yy, 1.2 - i * 0.2), "#7f1d1d", rough=0.9, bevel=0.0)


def net_roll(k):
    """Rolled army cargo net carried over the arm (held)."""
    k.cyl(0.42, 2.4, (0, 0.6, 0), "#5b6b3a", rot=(0, 90, 0), sides=14, rough=0.95)
    for x in (-0.9, -0.3, 0.3, 0.9):
        k.cyl(0.45, 0.08, (x, 0.6, 0), "#2f3a1f", rot=(0, 90, 0), sides=14, rough=0.95)


def net_big(k):
    """Big army cargo net draped flat-ish (scenery), 16 x 16 studs, rope grid with a slight sag, weights at corners."""
    rope = "#3f4a28"
    n, L = 13, 16.0
    for i in range(n):
        u = -L / 2 + L * i / (n - 1)
        sag = 0.6 * (1 - (2 * i / (n - 1) - 1) ** 2)
        k.box((L, 0.12, 0.12), (0, u, 0.5 + sag), rope, rough=0.95, bevel=0.0)
        k.box((0.12, L, 0.12), (u, 0, 0.5 + sag), rope, rough=0.95, bevel=0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.sphere(0.35, (sx * L / 2, sy * L / 2, 0.35), "#1f2937", rough=0.6)


def news_heli(k):
    """TV news helicopter (scenery / moving prop): white + blue body, glass bubble, tail boom, motion-blurred
    rotor disc, skids, NEWS stripe. Nose points +y. ~11 long."""
    k.sphere(1.8, (0, 1.0, 2.6), "#f8fafc", scale=(1.0, 1.7, 1.0), rough=0.25)
    k.sphere(1.25, (0, 2.6, 2.75), "#1e3a5f", scale=(1.0, 1.0, 0.85), rough=0.05)           # glass nose
    k.box((3.62, 3.0, 0.5), (0, 0.7, 2.2), "#2563eb", rough=0.3, bevel=0.2)                # blue stripe
    k.cyl(0.42, 6.5, (0, -4.0, 3.0), "#f8fafc", r2=0.2, rot=(90, 0, 0), sides=14, rough=0.3)
    k.box((0.15, 1.3, 1.9), (0, -7.0, 3.8), "#2563eb", rough=0.3, bevel=0.05)              # tail fin
    k.cyl(0.65, 0.05, (0.2, -7.1, 3.6), "#cbd5e1", rot=(0, 90, 0), sides=20, rough=0.2)
    k.cyl(0.12, 0.6, (0, 1.0, 4.65), "#374151", sides=10)                                   # mast
    k.cyl(5.6, 0.04, (0, 1.0, 4.95), "#9ca3af", sides=40, rough=0.4)                        # rotor blur disc
    for a in (0, 90):
        k.box((11.0, 0.35, 0.06), (0, 1.0, 5.0), "#1f2937", rot=(0, 0, a), rough=0.4, bevel=0.0)
    for x in (-1.3, 1.3):
        k.box((0.18, 4.6, 0.18), (x, 1.0, 0.1), "#4b5563", rough=0.4, bevel=0.05)
        for y in (-0.2, 2.2):
            k.box((0.12, 0.12, 0.9), (x * 0.85, y, 0.6), "#4b5563", rough=0.4, bevel=0.0)
    k.box((0.04, 0.9, 0.35), (1.81, 0.6, 2.95), "#dc2626", rough=0.4, emit=0.4, bevel=0.0)  # red NEWS tag


def goalpost(k):
    """Yellow American-football goalpost: base post, crossbar 3.5 up, two uprights 11 tall (scenery)."""
    y = "#facc15"
    k.cyl(0.22, 3.5, (0, -1.2, 1.75), y, sides=14, rough=0.4)
    k.box((0.3, 1.4, 0.3), (0, -0.6, 3.5), y, rough=0.4, bevel=0.05)
    k.cyl(0.18, 9.2, (0, 0, 3.5), y, rot=(0, 90, 0), sides=14, rough=0.4)
    for x in (-4.5, 4.5):
        k.cyl(0.16, 11.0, (x, 0, 9.0), y, sides=14, rough=0.4)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "tomato_bed tomato_splat leaf_blower mail_crate hot_air_balloon pig_balloon pig_balloon_empty wear_helmets news_mic "
    "wear_goggles wear_tiara wear_crown wear_knight_helm wear_shades smoke_bomb receipt folding_chair chair_rows "
    "pond_net armor_empty pond_frogs pet_van pet_box pet_box_open tv_rig stage_spot lunch_table fries clock_classic clock_roblox clock_wood clock_digital "
    "umbrella umbrella_broken stage_light stage_light_smashed fountain dodgeball wear_hoodie shadow_tendril magic_wand "
    "wear_cape stage_light_base wear_note_yellow wear_note_yellow_me wear_cap_back wear_beanie ruler "
    "report_card note_window note_cake note_hamster note_dontlike note_me yellow_notes desk_notes glass_shards case_broken "
    "wear_notes43 wear_notes44 wear_notes45 wear_notes46 wear_notes47 book_open book_closed football clipboard "
    "wear_witch_hat wear_army_helmet megaphone scroll_curse net_roll net_big news_heli goalpost").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root


# ------------------------------------------------------------------ The Hush (2026-12-11)

def balloons(k):
    """A bunch of five party balloons on strings, tied to a little weight (about 9 studs tall)."""
    k.cyl(0.35, 0.3, (0, 0, 0.15), "#f8fafc", sides=12)
    cols = ("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#ec4899")
    offs = ((0, 0, 8.2), (-1.0, 0.3, 7.4), (1.0, -0.2, 7.6), (-0.4, -0.8, 6.8), (0.6, 0.8, 7.0))
    for c, (x, y, z) in zip(cols, offs):
        k.sphere(0.85, (x, y, z), c, scale=(1, 1, 1.2), rough=0.25)
        k.cyl(0.12, 0.25, (x, y, z - 1.05), c, r2=0.05, sides=8, bevel=0.0)          # knot
        L = ((x * x + y * y + (z - 1.2) ** 2) ** 0.5)
        tilt = math.degrees(math.atan2((x * x + y * y) ** 0.5, z - 1.2))
        k.cyl(0.02, L, (x / 2, y / 2, 0.3 + (z - 1.2) / 2), "#e5e7eb",
              rot=(0, tilt, math.degrees(math.atan2(y, x))) if (x or y) else (0, 0, 0), sides=6, bevel=0.0)


def party_banner(k):
    """A string of triangle flags (12 studs wide), hung at z 9."""
    cols = ("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#ec4899", "#a855f7")
    k.box((12.4, 0.05, 0.05), (0, 0, 9.0), "#f8fafc", bevel=0.0)
    for i in range(11):
        x = -5.5 + i * 1.1
        k.cyl(0.42, 0.06, (x, 0, 8.55), cols[i % 6], rot=(90, 0, 0), r2=0.42, sides=3, bevel=0.0)


def cake(k):
    k.cyl(1.1, 0.12, (0, 0, 0.06), "#f8fafc", sides=28)                                   # plate
    k.cyl(0.9, 0.7, (0, 0, 0.45), "#f9a8d4", sides=28, bevel=0.06)
    k.cyl(0.92, 0.12, (0, 0, 0.78), "#f8fafc", sides=28, bevel=0.04)                     # icing
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.cyl(0.05, 0.45, (0.5 * math.cos(a), 0.5 * math.sin(a), 1.05), ("#60a5fa", "#facc15")[i % 2], sides=8, bevel=0.0)
        k.sphere(0.07, (0.5 * math.cos(a), 0.5 * math.sin(a), 1.33), "#fde047", emit=3.0)


def party_table(k):
    k.box((6.0, 3.0, 0.25), (0, 0, 2.9), "#f8fafc", rough=0.8, bevel=0.06)             # tablecloth top
    k.box((6.05, 3.05, 0.9), (0, 0, 2.4), "#fca5a5", rough=0.9, bevel=0.04)            # skirt
    for x in (-2.7, 2.7):
        for y in (-1.2, 1.2):
            k.box((0.25, 0.25, 2.0), (x, y, 1.0), "#9ca3af", bevel=0.04)


def stroller(k):
    """Baby stroller: canopy, basket and four wheels; the seat top is at z ~2.4 (a baby sits in it)."""
    for x in (-1.0, 1.0):
        for y in (-1.1, 1.1):
            k.cyl(0.42, 0.2, (x, y, 0.42), "#111827", rot=(0, 90, 0), sides=16)
            k.cyl(0.18, 0.22, (x, y, 0.42), "#9ca3af", rot=(0, 90, 0), sides=12)
    k.box((2.2, 2.6, 0.18), (0, 0, 1.1), "#9ca3af", bevel=0.05)                          # chassis
    k.box((2.1, 2.2, 1.3), (0, 0.1, 1.9), "#60a5fa", rough=0.8, bevel=0.25)            # tub
    k.box((1.6, 1.6, 0.2), (0, 0.15, 2.45), "#bfdbfe", rough=0.9, bevel=0.06)          # seat
    k.box((2.2, 1.3, 1.6), (0, -0.75, 3.2), "#2563eb", rot=(-25, 0, 0), rough=0.8, bevel=0.3)  # canopy
    for x in (-0.95, 0.95):
        k.box((0.12, 0.12, 2.6), (x, -1.6, 2.6), "#6b7280", rot=(-25, 0, 0), bevel=0.03)
    k.cyl(0.11, 2.1, (0, -2.15, 3.75), "#111827", rot=(0, 90, 0), sides=10)            # handle


def bread_loaf(k):
    """Dad's loaf of bread (hand): fat round-topped loaf, crust slashes."""
    k.box((1.0, 2.2, 0.8), (0, 0, 0.4), "#c2853f", rough=0.8, bevel=0.32)
    k.box((0.92, 2.1, 0.35), (0, 0, 0.72), "#a96a2c", rough=0.8, bevel=0.17)
    for y in (-0.6, 0.0, 0.6):
        k.box((0.7, 0.1, 0.06), (0, y, 0.9), "#f5deb3", rot=(0, 0, 20), rough=0.9, bevel=0.0)


def calendar_wall(k):
    """Wall calendar (hangs: base z ~5); days crossed off in red."""
    k.box((2.4, 0.12, 2.8), (0, 0, 1.4), "#f8fafc", rough=0.7, bevel=0.03)
    k.box((2.4, 0.13, 0.6), (0, 0.01, 2.55), "#dc2626", rough=0.6, bevel=0.02)          # header
    for r in range(4):
        for c in range(7):
            x, z = -0.95 + c * 0.32, 2.0 - r * 0.45
            k.box((0.24, 0.02, 0.3), (x, 0.07, z), "#e5e7eb", bevel=0.0)
            if r * 7 + c < 13:
                k.box((0.3, 0.02, 0.05), (x, 0.09, z), "#dc2626", rot=(0, 45, 0), bevel=0.0)
                k.box((0.3, 0.02, 0.05), (x, 0.09, z), "#dc2626", rot=(0, -45, 0), bevel=0.0)


def cricket(k):
    """A cartoon cricket, about 0.8 studs long (sits on a windowsill)."""
    k.sphere(0.18, (0, 0.15, 0.22), "#3f6212", scale=(1, 1.9, 0.9), rough=0.4)
    k.sphere(0.13, (0, 0.5, 0.26), "#4d7c0f", rough=0.4)
    for s in (-1, 1):
        k.box((0.05, 0.5, 0.05), (s * 0.18, -0.1, 0.32), "#365314", rot=(0, s * 35, 0), bevel=0.0)   # hind legs
        k.cyl(0.012, 0.7, (s * 0.06, 0.8, 0.45), "#1a2e05", rot=(-60, s * 15, 0), sides=5, bevel=0.0)  # antennae
        k.sphere(0.035, (s * 0.07, 0.6, 0.32), "#111827")


def windowsill(k):
    """A kitchen window: frame, glass, sill (base at z 3.5 so it sits above a counter)."""
    k.box((4.0, 0.3, 0.25), (0, 0.15, 3.6), "#f8fafc", bevel=0.05)                     # sill
    k.box((3.6, 0.12, 3.0), (0, -0.1, 5.2), "#bfdbfe", emit=0.12, rough=0.1, bevel=0.0)  # glass (daylight)
    for x in (-1.85, 1.85, 0):
        k.box((0.2, 0.2, 3.2), (x, 0, 5.2), "#f8fafc", bevel=0.04)
    k.box((3.9, 0.2, 0.2), (0, 0, 6.75), "#f8fafc", bevel=0.04)


def kitchen_counter(k):
    """Kitchen counter run (10 wide) with cabinets, worktop and a stove."""
    k.box((10.0, 2.4, 3.0), (0, 0, 1.5), "#f8fafc", rough=0.6, bevel=0.06)
    for i in range(5):
        k.box((1.8, 0.06, 2.4), (-4.0 + i * 2.0, 1.22, 1.4), "#e5e7eb", bevel=0.02)
        k.box((0.5, 0.1, 0.12), (-4.0 + i * 2.0, 1.28, 2.3), "#9ca3af", bevel=0.02)
    k.box((10.2, 2.6, 0.25), (0, 0, 3.12), "#57534e", rough=0.3, bevel=0.05)           # worktop
    for x in (2.6, 3.8):
        for y in (-0.5, 0.5):
            k.cyl(0.4, 0.06, (x, y, 3.27), "#111827", sides=20, bevel=0.0)


def wear_clown_nose(k):
    """A round red clown nose (worn, on the face)."""
    k.sphere(0.2, (0, 0.95, 0.0), "#ef4444", rough=0.25)


def wear_clown_hair(k):
    """Two big orange clown tufts over the ears (worn)."""
    for s in (-1, 1):
        k.sphere(0.55, (s * 0.95, 0.0, 0.35), "#f97316", scale=(0.8, 1, 1), rough=0.9)


BUILDERS.update({n: globals()[n] for n in (
    "balloons party_banner cake party_table stroller bread_loaf calendar_wall cricket windowsill kitchen_counter "
    "wear_clown_nose wear_clown_hair").split()})


# ------------------------------------------------------------------ The Hush creature (roblox-shorts-study/blender/hush_model.py)
_HUSH_N = [0]


def _hush(k, pose="stand", wisps=True):
    """The Hush, 4.3 m in Blender = 15.4 studs here (about 3x a kid). Faces +y. Poses: stand, lean, reach, look_up,
    sit, open (every pocket flap up, voices out)."""
    import os
    import sys
    from mathutils import Vector
    here = os.path.dirname(os.path.abspath(__file__))
    hm_dir = os.path.normpath(os.path.join(here, "..", "..", "..", "roblox-shorts-study", "blender"))
    if hm_dir not in sys.path:
        sys.path.insert(0, hm_dir)
    import hush_model as HM
    _HUSH_N[0] += 1
    r = HM.build(name="HUSH_%d" % _HUSH_N[0], wisps=wisps)
    rig = r["armature"]
    rig.location = (0, 0, 0)
    rig.rotation_euler = (0, 0, 0)
    rig.parent = k.root
    rig.scale = (1 / 0.28,) * 3
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
    bpy.context.view_layer.update()

    def aim(bone, want, amount):
        """Rotate a bone by `amount` rad about whichever local axis (x or z, either sign) moves its tail most
        along the world direction `want`."""
        pb = rig.pose.bones[bone]
        best, base = None, (rig.matrix_world @ pb.tail)
        for ax in (0, 2):
            for sg in (1, -1):
                e = [0.0, 0.0, 0.0]
                e[ax] = sg * amount
                pb.rotation_euler = e
                bpy.context.view_layer.update()
                gain = ((rig.matrix_world @ pb.tail) - base).dot(Vector(want))
                if best is None or gain > best[0]:
                    best = (gain, tuple(e))
                pb.rotation_euler = (0, 0, 0)
                bpy.context.view_layer.update()
        pb.rotation_euler = best[1]
        bpy.context.view_layer.update()

    fwd, up, down = (0, 1, 0), (0, 0, 1), (0, 0, -1)
    if pose in ("lean", "reach"):
        aim("spine", fwd, 0.18)
        aim("neck", fwd, 0.45)
        aim("head", fwd, 0.15)
    if pose == "reach":
        aim("upperarm.R", fwd, 1.15)
        aim("forearm.R", fwd, 0.35)
        aim("upperarm.L", fwd, 0.25)
    if pose == "look_up":
        aim("neck", (0, -0.3, 1), 0.35)
        aim("head", (0, -0.3, 1), 0.35)
    if pose == "sit":
        rig.location.z = -0.42 * HM.H / 0.28 * 0.0        # set below via the root bone
        aim("thigh.L", fwd, 1.45)
        aim("thigh.R", fwd, 1.45)
        aim("shin.L", down, 1.3)
        aim("shin.R", down, 1.3)
        aim("spine", fwd, 0.12)
        aim("neck", fwd, 0.35)
        rig.pose.bones["root"].location = (0, 0, 0)
        bpy.context.view_layer.update()
        rig.location = (0, 0, -1.55 / 0.28)               # hips drop to sitting height (coat folds under the road)
    if pose == "open":
        for o in r["collection"].objects:
            if o.name.startswith("Hush_Pocket") and "Flap" in o.name:
                o.rotation_euler.x += math.radians(-80)
        for w in r["wisps"]:
            w.scale = tuple(v * 1.6 for v in w.scale)
    return rig


def hush(k):
    _hush(k, "stand")


def hush_lean(k):
    _hush(k, "lean")


def hush_reach(k):
    _hush(k, "reach")


def hush_look_up(k):
    _hush(k, "look_up")


def hush_sit(k):
    _hush(k, "sit")


def hush_open(k):
    _hush(k, "open")


def hush_flashback(k):
    """Last winter: the Hush walking away, only Grandpa's gold voice in a pocket."""
    rig = _hush(k, "stand", wisps=True)
    for o in list(rig.children_recursive):
        if o.name.startswith("Hush_Voice") and "_Grandpa" not in o.name:
            o.hide_render = True
            o.hide_viewport = True


BUILDERS.update({n: globals()[n] for n in "hush hush_lean hush_reach hush_look_up hush_sit hush_open hush_flashback".split()})


# ------------------------------------------------------------------ The Hush, batch 2+ props (2026-12-11)

def brass_bell(k):
    """Grell's brass hand bell (hand)."""
    k.cyl(0.12, 0.9, (0, 0, 0.45), "#3b2a1c", sides=12, bevel=0.03)                     # wooden handle
    k.cyl(0.18, 0.5, (0, 0, 1.15), "#d4a640", r2=0.55, sides=24, rough=0.25, bevel=0.03)  # bell (mouth up the arm)
    k.sphere(0.1, (0, 0, 1.45), "#b8860b", rough=0.3)


def black_book(k):
    """Grell's little black book, open, names and tally marks (hand)."""
    k.box((1.3, 0.12, 0.9), (0, 0, 0.45), "#111114", rough=0.5, bevel=0.04)
    k.box((1.2, 0.14, 0.8), (0, 0.02, 0.45), "#f3ecd8", rough=0.8, bevel=0.0)
    for r in range(5):
        k.box((0.45, 0.16, 0.04), (-0.3, 0.03, 0.72 - r * 0.13), "#1f2937", bevel=0.0)
        for c in range(1 + r % 3):
            k.box((0.03, 0.16, 0.09), (0.15 + c * 0.08, 0.03, 0.72 - r * 0.13), "#1f2937", bevel=0.0)


def notice_page(k):
    """Grell's torn page pinned to the post (front +y), names in neat ink, a nail at the top."""
    k.box((1.6, 0.05, 2.1), (0, 0, 1.05), "#f3ecd8", rough=0.85, bevel=0.0)
    k.cyl(0.07, 0.2, (0, 0.08, 1.95), "#6b7280", rot=(90, 0, 0), sides=8, bevel=0.0)
    for r in range(7):
        k.box((0.9 - (r % 3) * 0.15, 0.06, 0.05), (-0.2, 0.03, 1.7 - r * 0.22), "#1f2937", bevel=0.0)


def notice_page_scribbled(k):
    """The page with the top name scribbled out so hard it can't be read, PIP huge underneath (see signs)."""
    notice_page(k)
    for j in range(9):
        k.box((1.0, 0.07, 0.05), (-0.15, 0.05, 1.72 + (j % 3 - 1) * 0.04), "#111827", rot=(0, (j - 4) * 9, 0), bevel=0.0)


def bathtub(k):
    """White clawfoot bathtub (inside top at z ~3.2, a kid can sit in it)."""
    k.box((7.0, 3.6, 2.8), (0, 0, 1.9), "#f8fafc", rough=0.25, bevel=0.6)
    k.box((6.2, 2.8, 1.0), (0, 0, 3.0), "#dbeafe", rough=0.2, bevel=0.3)                 # inside shadow
    for x in (-2.8, 2.8):
        for y in (-1.3, 1.3):
            k.sphere(0.35, (x, y, 0.35), "#d4a640", rough=0.3)
    k.cyl(0.12, 1.0, (3.2, 0, 3.8), "#c0c4cc", rot=(0, 0, 0), sides=10, rough=0.2)      # tap


def blanket_pile(k):
    """A mountain of blankets heaped in the tub (fits over the bathtub prop)."""
    cols = ("#ef4444", "#3b82f6", "#facc15", "#a855f7", "#22c55e", "#f97316", "#ec4899", "#14b8a6")
    for i in range(14):
        x = ((i * 37) % 9 - 4) * 0.7
        y = ((i * 17) % 5 - 2) * 0.5
        z = 3.0 + (i // 4) * 1.1
        k.box((3.4 - (i // 4) * 0.5, 2.8, 0.9), (x * 0.8, y, z), cols[i % len(cols)], rot=(0, (i % 5 - 2) * 8, (i % 7 - 3) * 12),
              rough=0.95, bevel=0.35)


def pillow(k):
    """Bed pillow (hand)."""
    k.box((2.0, 0.6, 1.3), (0, 0, 0.65), "#f1f5f9", rough=0.9, bevel=0.28)


def flashlight(k):
    """Pip's flashlight (hand) with a glowing lens."""
    k.cyl(0.18, 1.2, (0, 0, 0.6), "#1d4ed8", sides=14, bevel=0.04)
    k.cyl(0.26, 0.35, (0, 0, 1.3), "#1e3a8a", r2=0.3, sides=14, bevel=0.04)
    k.cyl(0.25, 0.04, (0, 0, 1.49), "#fef9c3", sides=14, emit=6.0, bevel=0.0)


def photo_frame(k):
    """Framed photo of young Grandpa (hand): the back of his hand with exactly one line."""
    k.box((1.5, 0.12, 1.9), (0, 0, 0.95), "#8b5a2b", bevel=0.08)
    k.box((1.25, 0.14, 1.6), (0, 0.01, 0.95), "#d6c8a8", bevel=0.0)                      # sepia photo
    k.box((0.5, 0.16, 0.5), (0, 0.02, 1.3), "#8d5534", bevel=0.05)                        # head
    k.box((0.75, 0.16, 0.6), (0, 0.02, 0.75), "#5c4632", bevel=0.05)                      # body
    k.box((0.3, 0.17, 0.3), (0.42, 0.03, 1.05), "#8d5534", bevel=0.03)                    # raised hand
    k.box((0.04, 0.18, 0.22), (0.42, 0.04, 1.05), "#111111", bevel=0.0)                   # its one line


def hammer(k):
    k.box((0.2, 0.2, 1.6), (0, 0, 0.8), "#8b5a2b", bevel=0.05)
    k.box((0.9, 0.3, 0.3), (0.1, 0, 1.7), "#4b5563", rough=0.3, bevel=0.06)


def clock_tower(k):
    """A town clock tower (about 34 studs tall) with a glowing face at 12:00 and a bell in the open belfry."""
    stone = "#8a8794"
    k.box((7.0, 7.0, 24.0), (0, 0, 12.0), stone, rough=0.85, bevel=0.2)
    k.box((7.6, 7.6, 1.0), (0, 0, 24.5), "#6b6875", bevel=0.1)
    for x in (-3.0, 3.0):
        for y in (-3.0, 3.0):
            k.box((1.0, 1.0, 5.0), (x, y, 27.5), stone, bevel=0.1)
    k.box((7.6, 7.6, 0.8), (0, 0, 30.3), "#6b6875", bevel=0.1)
    k.cyl(4.2, 4.0, (0, 0, 32.6), "#3f3a48", r2=0.2, sides=4, rot=(0, 0, 45), bevel=0.0)  # spire
    k.cyl(1.3, 1.8, (0, 0, 27.6), "#d4a640", r2=0.6, sides=20, rough=0.25)              # bell
    k.cyl(2.6, 0.3, (0, 3.6, 19.0), "#fff3c4", rot=(90, 0, 0), sides=40, emit=2.0, bevel=0.0)
    k.cyl(2.8, 0.25, (0, 3.55, 19.0), "#1f2937", rot=(90, 0, 0), sides=40, bevel=0.0)
    k.box((0.25, 0.1, 2.0), (0, 3.8, 19.9), "#111827", bevel=0.0)                        # both hands on 12
    k.box((0.35, 0.1, 1.4), (0, 3.82, 19.6), "#111827", bevel=0.0)


def tv_set(k):
    """Old TV on a stand, screen glowing blue."""
    k.box((3.0, 1.6, 2.4), (0, 0, 1.2), "#7c5a3c", bevel=0.1)
    k.box((3.6, 2.4, 2.8), (0, 0, 3.8), "#2b2b2b", bevel=0.25)
    k.box((2.9, 0.1, 2.1), (0, 1.22, 3.85), "#7fb3ff", emit=2.5, bevel=0.0)


def wisp_gold(k):
    """Grandpa's voice: a glowing gold wisp (floats; z set by the path)."""
    k.sphere(0.45, (0, 0, 0.5), "#ffb020", scale=(1, 1, 1.3), emit=8.0)
    k.sphere(0.25, (0, -0.5, 0.4), "#ffcf5a", emit=6.0)
    k.sphere(0.15, (0, -0.85, 0.35), "#ffe08a", emit=5.0)


def wisp_blue(k):
    k.sphere(0.4, (0, 0, 0.5), "#7ea2ff", scale=(1, 1, 1.3), emit=6.0)
    k.sphere(0.22, (0, -0.45, 0.4), "#a8c0ff", emit=5.0)


def _tally(k, n):
    """Ink tally lines on the back of a fist (hand item: sits on the fist's back, facing the lens)."""
    for i in range(n):
        x = -0.36 + 0.72 * (i + 0.5) / max(1, n)
        k.box((0.06, 0.04, 0.62), (x, 0.55, 0.6), "#0b0b10", rot=(0, (i % 3 - 1) * 5, 0), bevel=0.0)


def tally_1(k):
    _tally(k, 1)


def tally_2(k):
    _tally(k, 2)


def tally_3(k):
    _tally(k, 3)


def tally_many(k):
    for r in range(4):
        for i in range(8):
            k.box((0.04, 0.04, 0.34), (-0.36 + i * 0.1, 0.55, 0.45 - r * 0.38), "#0b0b10", rot=(0, (i % 3 - 1) * 6, 0), bevel=0.0)


BUILDERS.update({n: globals()[n] for n in (
    "brass_bell black_book notice_page notice_page_scribbled bathtub blanket_pile pillow flashlight photo_frame hammer "
    "clock_tower tv_set wisp_gold wisp_blue tally_1 tally_2 tally_3 tally_many").split()})
