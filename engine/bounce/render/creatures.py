"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z")
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8)
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "pig", "frog")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k):
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                         # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50"):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                         # snout
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                        # mouth
    k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                         # tongue
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


PIG, PIG_DK, HOOF = "#f6a5b8", "#e27f99", "#6b3a2a"


def _cardboard_wings(k, x0=0.7, y=0.1, z=2.0, L=2.4, W=1.3):
    """Two flat cardboard wings with tape, on flapping pivots (bugwing_L / bugwing_R, see sets.prop)."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        parts = ((k.box((L, W, 0.1), (0, 0, 0), "#c9a26b", rough=0.9, bevel=0.02), (sx * L / 2, -0.2, 0)),   # board
                 (k.box((L * 0.9, 0.22, 0.12), (0, 0, 0), "#a07a45", rough=0.9, bevel=0.0),
                  (sx * L / 2, W * 0.18 - 0.2, 0)),                                                  # fold line
                 (k.box((0.5, W * 0.9, 0.13), (0, 0, 0), "#d9d2c3", rough=0.6, bevel=0.0),
                  (sx * L * 0.12, -0.2, 0)))                                                         # duct tape
        for o, loc in parts:
            o.parent = piv
            o.location = loc
            o.rotation_euler = (math.radians(60), 0, 0)      # tilted toward the camera: reads from front and side


def _pig_helmet(k, z=2.45, y=1.45, r=0.82, color="#ef4444"):
    k.sphere(r, (0, y, z), color, scale=(1.0, 1.0, 0.78), rough=0.25)
    k.box((0.22, r * 2.02, 0.2), (0, y, z + r * 0.62), "#ffffff", rough=0.3, bevel=0.06)          # racing stripe
    for sx in (-1, 1):
        k.box((0.08, 0.12, 0.75), (sx * 0.72, y + 0.15, z - 0.55), "#111111", bevel=0.02)        # chin strap


def _pig_goggles(k, z=2.05, y=1.45):
    k.box((1.5, 1.3, 0.2), (0, y, z), "#3b2a1a", rough=0.6, bevel=0.05)                         # strap
    for sx in (-1, 1):
        k.torus(0.26, 0.07, (sx * 0.3, y + 0.67, z + 0.02), "#b45309", rot=(90, 0, 0), rough=0.4)
        k.cyl(0.24, 0.06, (sx * 0.3, y + 0.69, z + 0.02), "#7dd3fc", rot=(90, 0, 0), emit=0.3, rough=0.1)


def _balloon_bunch(k, top=9.5, n=40, seed=3):
    """A big round bunch of party balloons on strings above the body ("300 balloons" reads as a lot)."""
    import random
    r = random.Random(seed)
    cols = ("#ef4444", "#f59e0b", "#facc15", "#22c55e", "#3b82f6", "#a855f7", "#ec4899", "#06b6d4", "#ffffff")
    cz = top - 2.6
    pts = []
    for i in range(n):
        a, e = r.uniform(0, 2 * math.pi), r.uniform(-0.6, 1.2)
        rr = r.uniform(1.2, 2.7)
        p = (rr * math.cos(a) * math.cos(e), rr * math.sin(a) * math.cos(e) * 0.8, cz + rr * math.sin(e) * 0.8)
        pts.append(p)
        k.sphere(r.uniform(0.55, 0.72), p, r.choice(cols), scale=(1, 1, 1.15), rough=0.18)
    anchor = (0.0, -0.2, 2.2)                                                                    # on his back
    for p in sorted(pts, key=lambda q: q[2])[:10]:                                               # strings
        _string(k, anchor, p)


def _string(k, a, b, color="#f8fafc", w=0.05):
    """A thin straight line (box) from point a to point b."""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(max(-1.0, min(1.0, -dy / ln))))
    ry = math.degrees(math.atan2(dx, dz))
    k.box((w, w, ln), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), color, rot=(rx, ry, 0), bevel=0.0)


def pig(k, opts=()):
    """Gary the pig: chunky pink pig, big snout, floppy ears, curly tail. Options (any mix, "pig:wings:helmet"):
    wings (cardboard, flapping), helmet, goggles, balloons (a bunch tied to his back)."""
    k.box((1.6, 2.5, 1.45), (0, -0.05, 1.42), PIG, bevel=0.35)                                     # body
    k.box((1.45, 1.25, 1.3), (0, 1.45, 1.78), PIG, bevel=0.32)                                      # head
    k.cyl(0.42, 0.4, (0, 2.2, 1.62), PIG_DK, rot=(90, 0, 0), bevel=0.06)                            # snout
    for sx in (-1, 1):
        k.box((0.1, 0.06, 0.2), (sx * 0.14, 2.41, 1.62), "#7f2d45", bevel=0.02)                     # nostrils
        k.sphere(0.15, (sx * 0.36, 2.07, 2.08), "#111111", rough=0.2)                               # eyes
        k.sphere(0.05, (sx * 0.33, 2.19, 2.14), "#ffffff", rough=0.2)
        k.box((0.5, 0.14, 0.55), (sx * 0.5, 1.25, 2.55), PIG_DK, rot=(-35, sx * 25, 0), bevel=0.05)  # ears
        for y in (0.75, -0.8):
            k.box((0.42, 0.42, 0.72), (sx * 0.45, y, 0.36), PIG, bevel=0.1)                        # legs
            k.box((0.44, 0.46, 0.16), (sx * 0.45, y + 0.02, 0.08), HOOF, bevel=0.04)               # hooves
    k.box((0.5, 0.06, 0.1), (0, 2.12, 1.25), "#7f2d45", bevel=0.02)                                 # smile
    k.torus(0.2, 0.07, (0, -1.38, 1.85), PIG_DK, rot=(0, 90, 0), rough=0.5)                        # curly tail
    if "wings" in opts:
        _cardboard_wings(k)
    if "helmet" in opts:
        _pig_helmet(k)
    if "goggles" in opts:
        _pig_goggles(k)
    if "balloons" in opts:
        _balloon_bunch(k)


FROG, FROG_DK, FROG_BELLY = "#57c23a", "#3a8f26", "#d8f0a0"


def _tiny_crown(k, z, s=1.0, col="#f6c43e"):
    k.cyl(0.42 * s, 0.22 * s, (0, 0.05, z), col, rough=0.25, bevel=0.03)
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.box((0.14 * s, 0.14 * s, 0.26 * s), (math.cos(a) * 0.36 * s, 0.05 + math.sin(a) * 0.36 * s, z + 0.2 * s),
              col, rot=(0, 0, math.degrees(a) + 45), rough=0.25, bevel=0.03)
    k.sphere(0.08 * s, (0, 0.05 + 0.42 * s, z + 0.02), "#e5322d", rough=0.15)


# the user's own Tree Frog from their Roblox scene (2026-12-05): used for every frog when assets/frog/ has it
REAL_FROG_SIZE = 2.0                 # length nose-to-tail in metres (about the old frog's size)


def real_frog(k, opts=()):
    import realfrog
    D = REAL_FROG_SIZE
    _, H = realfrog.add(k.root, size=D)
    top = H * 0.86                    # top of the head between the eyes
    ez = H * 0.79                     # eye height
    if "crown" in opts:
        _tiny_crown(k, top + 0.06, s=0.85)
    if "beret" in opts:
        k.cyl(0.48, 0.16, (0.08, 0.2, top + 0.05), "#1f2a44", rot=(0, -12, 0), r2=0.54, rough=0.8, bevel=0.07)
        k.cyl(0.06, 0.14, (0.08, 0.2, top + 0.18), "#1f2a44")
    if "shades" in opts:
        for sx in (-1, 1):
            k.box((0.36, 0.07, 0.26), (sx * 0.43, 0.78, ez), "#111111", rough=0.15, bevel=0.05)
        k.box((0.4, 0.05, 0.05), (0, 0.76, ez + 0.05), "#111111", bevel=0.0)
    if "helm" in opts:
        k.box((1.05, 0.95, 0.55), (0, 0.3, top + 0.08), "#b8c0cc", rough=0.3, bevel=0.22)
        k.box((0.7, 0.06, 0.07), (0, 0.78, top + 0.04), "#333a44", bevel=0.0)
        k.box((0.12, 0.45, 0.42), (0, 0.15, top + 0.52), "#d92b3a", bevel=0.05)


def frog(k, opts=()):
    """A chunky cartoon frog (sits ~1.5 tall at scale 1): big round eyes on top, wide smile, cream belly, folded back
    legs. Options: crown (a tiny gold crown: he used to be a prince), beret, shades (pop-star sunglasses),
    helm (a tiny knight helmet)."""
    k.box((1.7, 1.9, 1.0), (0, 0, 0.62), FROG, bevel=0.42)                                         # body
    k.box((1.5, 1.2, 0.95), (0, 0.55, 1.05), FROG, bevel=0.42)                                     # head
    k.box((1.3, 0.5, 0.7), (0, 0.72, 0.5), FROG_BELLY, bevel=0.25)                                  # belly
    for sx in (-1, 1):
        k.sphere(0.36, (sx * 0.46, 0.55, 1.62), FROG, rough=0.45)                                   # eye bumps
        k.sphere(0.27, (sx * 0.46, 0.73, 1.68), "#ffffff", rough=0.2)
        k.sphere(0.15, (sx * 0.46, 0.93, 1.70), "#111111", rough=0.15)
        k.sphere(0.05, (sx * 0.42, 1.04, 1.76), "#ffffff", rough=0.15)
        k.box((0.5, 1.2, 0.5), (sx * 0.85, -0.25, 0.28), FROG_DK, rot=(0, 0, sx * 10), bevel=0.22)  # back thigh
        k.box((0.55, 0.75, 0.14), (sx * 0.95, 0.35, 0.07), FROG_DK, bevel=0.06)                     # back foot
        k.box((0.26, 0.26, 0.6), (sx * 0.55, 0.95, 0.3), FROG, bevel=0.1)                           # front leg
        k.box((0.42, 0.42, 0.1), (sx * 0.58, 1.1, 0.05), FROG_DK, bevel=0.04)                       # front foot
        k.sphere(0.12, (sx * 0.35, 1.08, 1.0), "#f39ab4", scale=(1.2, 0.4, 0.8), rough=0.6)        # cheeks
    k.box((0.95, 0.08, 0.1), (0, 1.16, 0.92), "#1f5f14", bevel=0.03)                                # smile
    for (x, y) in ((-0.4, -0.4), (0.35, -0.1), (0.1, -0.7)):
        k.sphere(0.13, (x, y, 1.12), FROG_DK, scale=(1, 1, 0.3), rough=0.7)                         # spots
    if "crown" in opts:
        _tiny_crown(k, 2.0)
    if "beret" in opts:
        k.cyl(0.55, 0.2, (0.1, 0.45, 1.95), "#1f2a44", rot=(0, -12, 0), r2=0.62, rough=0.8, bevel=0.08)
        k.cyl(0.06, 0.16, (0.1, 0.45, 2.1), "#1f2a44")
    if "shades" in opts:
        for sx in (-1, 1):
            k.box((0.52, 0.08, 0.34), (sx * 0.46, 1.05, 1.7), "#111111", rough=0.15, bevel=0.06)
        k.box((0.3, 0.06, 0.06), (0, 1.06, 1.78), "#111111", bevel=0.0)
    if "helm" in opts:
        k.box((1.3, 1.1, 0.7), (0, 0.5, 2.0), "#b8c0cc", rough=0.3, bevel=0.25)
        k.box((0.9, 0.06, 0.08), (0, 1.06, 1.95), "#333a44", bevel=0.0)
        k.box((0.14, 0.5, 0.55), (0, 0.35, 2.55), "#d92b3a", bevel=0.05)


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = proplib.Kit("bug_" + style)
    if style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":
        firefly(k)
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":
        dog(k)
    elif style == "frog":                            # "frog", "frog:crown", "frog:beret", "frog:shades", "frog:helm"
        import realfrog
        (real_frog if realfrog.available() else frog)(k, opts=tuple(arg.split(":")) if arg else ())
    elif style == "pig":                             # "pig", "pig:wings", "pig:helmet:goggles", "pig:balloons"
        pig(k, opts=tuple(arg.split(":")) if arg else ())
    elif style == "gatekeeper":                      # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
