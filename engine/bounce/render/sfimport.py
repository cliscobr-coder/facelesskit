"""Sketchfab models (assets/sketchfab/<name>/<name>.glb, credits in assets/sketchfab/CREDITS.txt) -> the scene.

load(name, ...)      import a model, normalise it (scale / fit, turn, move) and return its objects (world transforms
                     baked in, so cutaways and occluders work on real bounds).
room(name, ...)      the same for a whole room: every loose part that lies flat against a wall or the ceiling becomes
                     its own object with a cutaway, so the camera can look in from outside (sets.cutaway).
Added 2026-12-07 (juno_shadow): the user wants real Sketchfab assets instead of hand-built props.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sketchfab")


def path(name):
    return os.path.join(DIR, name, name + ".glb")


def have(name):
    return os.path.exists(path(name))


def _bounds(objs):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def _tint_dark(objs, value=0.22):
    """Make every material near-black (keeps the texture's shading detail): a yellow scan -> a black umbrella."""
    done = set()
    for o in objs:
        for slot in getattr(o, "material_slots", []):
            m = slot.material
            if m is None or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None:
                continue
            inp = bsdf.inputs["Base Color"]
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Saturation"].default_value = 0.0
            hs.inputs["Value"].default_value = value
            if inp.is_linked:
                nt.links.new(inp.links[0].from_socket, hs.inputs["Color"])
            else:
                hs.inputs["Color"].default_value = inp.default_value
            nt.links.new(hs.outputs["Color"], inp)


def _dye_black(objs, col=(0.018, 0.018, 0.02, 1.0), rough=0.82):
    """Solid matte black fabric: drop the colour/print texture and the shine, keep the normal map (stitches, weave).
    sticky_notes 2026-12-07: the user's cap pick, dyed black."""
    done = set()
    for o in objs:
        for slot in getattr(o, "material_slots", []):
            m = slot.material
            if m is None or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None:
                continue
            for key, val in (("Base Color", col), ("Roughness", rough), ("Metallic", 0.0)):
                inp = bsdf.inputs[key]
                for l in list(inp.links):
                    nt.links.remove(l)
                inp.default_value = val
            for key in ("Specular IOR Level", "Coat Weight", "Sheen Weight"):
                if key in bsdf.inputs and not bsdf.inputs[key].is_linked:
                    bsdf.inputs[key].default_value = {"Specular IOR Level": 0.25, "Coat Weight": 0.0,
                                                      "Sheen Weight": 0.35}[key]


def load(name, scale=None, fit=None, fit_axis="max", rot=(0.0, 0.0, 0.0), loc=(0.0, 0.0, 0.0), anchor="base",
         parent=None, tint=None, shadows=True, skip=()):
    """Import assets/sketchfab/<name>.glb. Size: `scale` (multiplier) or `fit` (the size along fit_axis:
    "max" | "x" | "y" | "z" after `rot`). anchor: "base" = bottom centre at loc, "top" = top centre at loc,
    "center" = box centre, "raw" = model origin. rot in degrees (applied before measuring). Returns the mesh objects
    (transforms baked; parented to `parent` if given)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path(name))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    others = [o for o in new if o.type != "MESH"]
    for o in [o for o in meshes if o.name.split(".")[0] in skip]:     # parts we do not want (e.g. a big plinth)
        meshes.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
    for o in meshes:                                          # bake world transforms into single-user meshes
        if o.data.users > 1:
            o.data = o.data.copy()
        mw = o.matrix_world.copy()
        o.parent = None
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
    for o in others:
        bpy.data.objects.remove(o, do_unlink=True)
    R = (Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y")
         @ Matrix.Rotation(math.radians(rot[0]), 4, "X"))
    for o in meshes:
        o.data.transform(R)
    bpy.context.view_layer.update()
    lo, hi = _bounds(meshes)
    size = hi - lo
    if fit is not None:
        ref = {"x": size.x, "y": size.y, "z": size.z}.get(fit_axis, max(size))
        s = fit / max(ref, 1e-6)
    else:
        s = scale or 1.0
    if anchor == "base":
        a = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    elif anchor == "top":
        a = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z))
    elif anchor == "center":
        a = (lo + hi) / 2
    else:
        a = Vector((0, 0, 0))
    M = Matrix.Translation(Vector(loc)) @ Matrix.Scale(s, 4) @ Matrix.Translation(-a)
    for o in meshes:
        o.data.transform(M)
        o.data.update()
        if parent is not None:
            o.parent = parent
        if not shadows:
            o.visible_shadow = False
    if tint == "dark":
        _tint_dark(meshes)
    elif tint == "black":
        _dye_black(meshes)
    bpy.context.view_layer.update()
    return meshes


def room(name, scale, rot_z=0.0, loc=(0.0, 0.0, 0.0), skin=1.6, hide_above=None):
    """A whole room model on the floor: returns (objects, (lo, hi)). Loose parts lying in a wall slab (within `skin`
    studs of a side wall) or under the ceiling become cutaways; hide_above drops roof parts above that height."""
    cache = _cache(name)
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(__file__):   # prepared once, reused
        with bpy.data.libraries.load(cache, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith("sfroom_")]
        walls = {"x0": [], "x1": [], "y0": [], "y1": [], "top": []}
        keep = []
        for o in dst.objects:
            bpy.context.scene.collection.objects.link(o)
            g = o.name[len("sfroom_"):].split(".")[0]
            (walls[g] if g in walls else keep).append(o)
        lo, hi = _bounds(keep + sum(walls.values(), []))
        return _room_cuts(walls, keep, lo, hi, skin)
    objs = load(name, scale=scale, rot=(0, 0, rot_z), loc=loc, anchor="raw")
    import bmesh
    lo, hi = _bounds(objs)
    span = hi - lo

    def slab(plo, phi):
        if plo.z > hi.z - skin * 2.5:
            return "top"
        if phi.x < lo.x + skin:
            return "x0"
        if plo.x > hi.x - skin:
            return "x1"
        if phi.y < lo.y + skin:
            return "y0"
        if plo.y > hi.y - skin:
            return "y1"
        return "keep"

    pieces = {}                                   # group -> [objects], at most one per source object and group
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        group = [None] * len(bm.faces)
        seen = [False] * len(bm.faces)
        for f0 in bm.faces:                       # loose parts = face islands sharing vertices (bmesh, no ops)
            if seen[f0.index]:
                continue
            seen[f0.index] = True
            stack, comp = [f0], []
            while stack:
                f = stack.pop()
                comp.append(f)
                for v in f.verts:
                    for g in v.link_faces:
                        if not seen[g.index]:
                            seen[g.index] = True
                            stack.append(g)
            cs = [v.co for f in comp for v in f.verts]
            plo = Vector([min(c[i] for c in cs) for i in range(3)])
            phi = Vector([max(c[i] for c in cs) for i in range(3)])
            if hide_above is not None and plo.z > hide_above:
                gname = "drop"
                for f in comp:
                    group[f.index] = gname
                continue
            sz = phi - plo
            if sum(1 for q in range(3) if sz[q] > 0.7 * span[q]) >= 2:    # connected shell: per face
                for f in comp:
                    c = f.calc_center_median()
                    group[f.index] = slab(c, c)
            else:
                gname = slab(plo, phi)
                for f in comp:
                    group[f.index] = gname
        for gname in set(group):
            if gname == "drop":
                continue
            me = o.data.copy()
            b2 = bmesh.new()
            b2.from_mesh(me)
            b2.faces.ensure_lookup_table()
            bmesh.ops.delete(b2, geom=[f for f in b2.faces if group[f.index] != gname], context="FACES")
            b2.to_mesh(me)
            b2.free()
            ob = bpy.data.objects.new("sfpart_%s" % gname, me)
            bpy.context.scene.collection.objects.link(ob)
            pieces.setdefault(gname, []).append(ob)
        bm.free()
        bpy.data.objects.remove(o, do_unlink=True)
    joined = {}
    for gname, objs_g in pieces.items():           # one object per group
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs_g:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs_g[0]
        if len(objs_g) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = "sfroom_%s" % gname
        joined[gname] = ob
    bpy.ops.object.select_all(action="DESELECT")
    walls = {g: ([joined[g]] if g in joined else []) for g in ("x0", "x1", "y0", "y1", "top")}
    keep = [joined["keep"]] if "keep" in joined else []
    for img in bpy.data.images:                    # textures travel inside the cache
        if img.source == "FILE" and not img.packed_file and img.has_data:
            img.pack()
    bpy.data.libraries.write(_cache(name), set(joined.values()), fake_user=True)
    return _room_cuts(walls, keep, lo, hi, skin)


def _cache(name):
    return os.path.join(DIR, name, name + "_room.blend")


def _room_cuts(walls, keep, lo, hi, skin):
    import sets as S
    S.cutaway(walls["x0"], (lo.x + skin * 0.5, 0, 0), (1, 0, 0))
    S.cutaway(walls["x1"], (hi.x - skin * 0.5, 0, 0), (-1, 0, 0))
    S.cutaway(walls["y0"], (0, lo.y + skin * 0.5, 0), (0, 1, 0))
    S.cutaway(walls["y1"], (0, hi.y - skin * 0.5, 0), (0, -1, 0))
    S.cutaway(walls["top"], (0, 0, hi.z - skin), (0, 0, -1))
    return keep + sum(walls.values(), []), (lo, hi)
