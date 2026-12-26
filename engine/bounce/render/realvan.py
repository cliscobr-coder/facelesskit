"""The user's own white van ("1990 Brawnson Boxy", exported from their Roblox Studio scene, 2026-12-05).

assets/van/van.obj + textures. Imported once per Blender run and recentred: base at z = 0, centre on the origin,
front towards +x (like the old pet_van prop). add(parent, length) puts one under `parent`.
Materials are rebuilt for a realistic look: glossy white paint, chrome, rubber tyres, tinted glass, lit lamps.
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "van"))
OBJ = os.path.join(DIR, "van.obj")
FRONT_YAW = 90.0         # turn (deg) so the front looks at +x (the export faces -y)

_OBJS = None


def available():
    return os.path.exists(OBJ)


def _read_mtl():
    out, cur = {}, None
    for line in open(os.path.join(DIR, "van.mtl"), encoding="utf8", errors="ignore"):
        p = line.split()
        if not p:
            continue
        if p[0] == "newmtl":
            cur = out.setdefault(p[1], {})
        elif cur is not None and p[0] in ("Kd", "d"):
            cur[p[0]] = [float(x) for x in p[1:]]
        elif cur is not None and p[0] in ("map_Kd", "map_Bump"):
            cur[p[0]] = p[-1]
    return out


def _mat(name, info):
    m = bpy.data.materials.new("van_" + name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    kd = info.get("Kd", [1, 1, 1])
    col = nt.nodes.new("ShaderNodeRGB")
    col.outputs[0].default_value = (kd[0], kd[1], kd[2], 1)
    base = col.outputs[0]
    if info.get("map_Kd") == "Rbumper1_diff.png":           # Roblox's generic plastic noise: plain colour instead
        info = dict(info, map_Kd=None, map_Bump=None if name.startswith(("Color", "Chevlon")) else info.get("map_Bump"))
    if name.startswith("Color"):
        col.outputs[0].default_value = (0.92, 0.92, 0.9, 1)  # the white van
    if info.get("map_Kd"):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(DIR, info["map_Kd"]), check_existing=True)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(col.outputs[0], mix.inputs["A"])
        nt.links.new(tex.outputs["Color"], mix.inputs["B"])
        base = mix.outputs["Result"]
        if name.startswith(("Lights", "Overheat")):       # decal-like textures: their own colours, unmultiplied
            base = tex.outputs["Color"]
    nt.links.new(base, b.inputs["Base Color"])
    if info.get("map_Bump"):
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = bpy.data.images.load(os.path.join(DIR, info["map_Bump"]), check_existing=True)
        nm.image.colorspace_settings.name = "Non-Color"
        nmn = nt.nodes.new("ShaderNodeNormalMap")
        nmn.inputs["Strength"].default_value = 0.6
        nt.links.new(nm.outputs["Color"], nmn.inputs["Color"])
        nt.links.new(nmn.outputs["Normal"], b.inputs["Normal"])
    rough, metal, coat = 0.45, 0.0, 0.0
    if name.startswith("Color"):
        rough, coat = 0.22, 1.0                              # glossy white paint with clear coat
    elif name.startswith("Chevlon"):
        rough, metal = 0.12, 1.0                             # chrome badge / trim
    elif name.startswith(("Wheel", "Plastics1", "Wiper")):
        rough = 0.75                                         # rubber, black plastic
    elif name.startswith("Lights"):
        rough = 0.08
        b.inputs["Emission Strength"].default_value = 0.6
        nt.links.new(base, b.inputs["Emission Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    d = info.get("d", [1.0])[0]
    if name.startswith("Plastics2"):                         # windows: dark tinted glass
        b.inputs["Base Color"].default_value = (0.02, 0.03, 0.04, 1)
        for l in list(b.inputs["Base Color"].links):
            nt.links.remove(l)
        b.inputs["Roughness"].default_value = 0.04
        b.inputs["Coat Weight"].default_value = 1.0
        b.inputs["Alpha"].default_value = 0.85
        m.surface_render_method = "BLENDED" if hasattr(m, "surface_render_method") else None
    return m, d


def _load():
    """Import once; returns list of (mesh, name) recentred."""
    global _OBJS
    if _OBJS is not None:
        return _OBJS
    info = _read_mtl()
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=OBJ, forward_axis="NEGATIVE_Z", up_axis="Y")
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    mats = {}
    for mname, mi in info.items():
        mats[mname] = _mat(mname.replace("Mtl", ""), mi)
    # world-space bounds
    pts = []
    for o in new:
        mw = o.matrix_world
        pts += [mw @ v.co for v in o.data.vertices]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    cx, cy, z0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
    c, s = math.cos(math.radians(FRONT_YAW)), math.sin(math.radians(FRONT_YAW))
    out = []
    for o in new:
        me = o.data
        mw = o.matrix_world.copy()
        gone = set()                                  # slots that are invisible in Roblox (Transparency 1)
        for i, slot in enumerate(o.material_slots):
            nm = slot.material.name.split(".")[0] if slot.material else ""
            nm = nm if nm in mats else next((k for k in mats if nm.startswith(k)), None)
            if nm and mats[nm][1] <= 0.01:
                gone.add(i)
            if nm:
                me.materials[i] = mats[nm][0]
        if gone:
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in gone], context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(me)
            bm.free()
        for v in me.vertices:
            p = mw @ v.co
            x, y = p.x - cx, p.y - cy
            v.co = (x * c - y * s, x * s + y * c, p.z - z0)
        for p in me.polygons:
            p.use_smooth = True
        me.use_fake_user = True
        out.append(me)
    for o in new:
        bpy.data.objects.remove(o)
    L = max(max(xs) - min(xs), max(ys) - min(ys))
    _OBJS = (out, L)
    return _OBJS


def add(parent, length=14.0, name="real_van"):
    meshes, L = _load()
    k = length / L
    for me in meshes:
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = parent
        ob.scale = (k, k, k)
    return k
