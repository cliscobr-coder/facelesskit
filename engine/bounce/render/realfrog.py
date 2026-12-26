"""The user's own Tree Frog (exported from their Roblox Studio scene, 2026-12-05) as a reusable mesh.

assets/frog/frog.obj + Bodygeom1_diff.png. Imported once per Blender run; every frog after that is a linked copy that
shares the mesh, so a pond of 60 costs little. add(parent, loc, yaw, size) puts one under `parent`, base at z = 0,
face towards +y at yaw 0, `size` = width in metres.
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "frog"))
OBJ = os.path.join(DIR, "frog.obj")
TEX = os.path.join(DIR, "Bodygeom1_diff.png")
FACE_YAW = 0.0          # extra turn so the face looks at +y (set after the test render)

_MESH = None
_DIMS = None


def available():
    return os.path.exists(OBJ) and os.path.exists(TEX)


def _material():
    m = bpy.data.materials.get("real_frog")
    if m:
        return m
    m = bpy.data.materials.new("real_frog")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(TEX, check_existing=True)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 1.12
    hsv.inputs["Value"].default_value = 1.05
    nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    return m


def _mesh():
    """Import the OBJ once, recentre it (base centre at the origin) and keep only its mesh data."""
    global _MESH, _DIMS
    if _MESH is not None:
        return _MESH, _DIMS
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=OBJ, forward_axis="NEGATIVE_Z", up_axis="Y")
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    ob = new[0]
    me = ob.data
    for v in me.vertices:                       # the export lies on its back, head down: stand it up, head to +y
        x, y, z = v.co
        v.co = (x, -z, y)
    xs =[v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    cx, cy, z0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
    c, s = math.cos(math.radians(FACE_YAW)), math.sin(math.radians(FACE_YAW))
    for v in me.vertices:
        x, y = v.co.x - cx, v.co.y - cy
        v.co = (x * c - y * s, x * s + y * c, v.co.z - z0)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.clear()
    me.materials.append(_material())
    w = max(max(xs) - min(xs), max(ys) - min(ys))
    _DIMS = (w, max(zs) - min(zs))
    for o in new:
        bpy.data.objects.remove(o)
    me.use_fake_user = True
    _MESH = me
    return _MESH, _DIMS


def add(parent, loc=(0, 0, 0), yaw=0.0, size=1.7, name="real_frog"):
    """One frog under `parent`. Returns (object, height in metres)."""
    me, (w, h) = _mesh()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    k = size / w
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    ob.scale = (k, k, k)
    return ob, h * k
