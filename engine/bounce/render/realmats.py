"""Realistic materials (frog_pond, 2026-12-05): photo grass, cut-stone blocks, slate roofs, leafy hedges, pebble gravel,
wood grain, metals, fabric and animated pond water. All procedural except the CC0 photo textures already in
assets/textures (grass), so nothing is downloaded. Textures are triplanar (object space = world space for Batches),
so walls, cones and floors all get the pattern the right way up.

sets.REAL = True (set by a set's build) also gives every plain sets.mat() surface a light micro-detail layer.
"""
import os

import bpy

import sets as S

TEX = S.TEX


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def _n(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _mix(nt, a, b, fac, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    n.blend_type = blend
    if isinstance(fac, (int, float)):
        n.inputs[0].default_value = fac
    else:
        nt.links.new(fac, n.inputs[0])
    for idx, v in ((6, a), (7, b)):                 # the RGBA A / B sockets (names repeat per data type)
        if isinstance(v, tuple):
            n.inputs[idx].default_value = tuple(v)[:4] if len(v) == 4 else tuple(v) + (1.0,)
        else:
            nt.links.new(v, n.inputs[idx])
    return n.outputs[2]


def _pos(nt, scale=1.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if scale == 1.0:
        return tc.outputs["Object"]
    v = nt.nodes.new("ShaderNodeVectorMath")
    v.operation = "SCALE"
    nt.links.new(tc.outputs["Object"], v.inputs[0])
    v.inputs["Scale"].default_value = scale
    return v.outputs[0]


def _tri(nt, pos, sample):
    """Triplanar: sample(vec2d_socket) -> (color, fac); blended by the surface normal. Returns (color, fac)."""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(pos, sep.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], nsep.inputs[0])
    ws = []
    for ax in ("X", "Y", "Z"):
        a = _math(nt, "ABSOLUTE", nsep.outputs[ax])
        ws.append(_math(nt, "POWER", a, 4.0))
    tot = _math(nt, "ADD", _math(nt, "ADD", ws[0], ws[1]), ws[2])
    planes = (("Y", "Z"), ("X", "Z"), ("X", "Y"))   # plane seen by a face whose normal is X / Y / Z
    col, fac = None, None
    for w, (u, v) in zip(ws, planes):
        c = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep.outputs[u], c.inputs["X"])
        nt.links.new(sep.outputs[v], c.inputs["Y"])
        sc, sf = sample(c.outputs[0])
        wn = _math(nt, "DIVIDE", w, tot)
        if col is None:
            col = _mix(nt, (0, 0, 0, 1), sc, wn, "ADD")
            fac = _math(nt, "MULTIPLY", sf, wn)
        else:
            col = _mix(nt, col, _mix(nt, (0, 0, 0, 1), sc, wn, "ADD"), 1.0, "ADD")
            fac = _math(nt, "ADD", fac, _math(nt, "MULTIPLY", sf, wn))
    return col, fac


def _bump(nt, b, height, strength=0.3, dist=0.05):
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(height, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp


def _variation(nt, col, pos, scale=0.08, amount=0.18):
    """Large soft light/dark patches so big surfaces never look flat."""
    nz = _n(nt, "ShaderNodeTexNoise", Scale=scale, Detail=3.0)
    nt.links.new(pos, nz.inputs["Vector"])
    f = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", nz.outputs["Fac"], 0.5), amount * 2), 1.0)
    fc = nt.nodes.new("ShaderNodeCombineXYZ")
    for k in ("X", "Y", "Z"):
        nt.links.new(f, fc.inputs[k])
    return _mix(nt, col, fc.outputs[0], 1.0, "MULTIPLY")


def stone_blocks(name, c1="#ddd3bf", c2="#c9bea7", mortar="#a79c88", block=(2.0, 0.9), rough=0.88, dirt=True):
    """Cut-stone (ashlar) masonry: staggered blocks with recessed mortar, per-block tint, weathering."""
    m, nt, b = _new(name)
    pos = _pos(nt)

    def sample(v):
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Color1"].default_value = S.hexcol(c1)
        br.inputs["Color2"].default_value = S.hexcol(c2)
        br.inputs["Mortar"].default_value = S.hexcol(mortar)
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.035
        br.inputs["Mortar Smooth"].default_value = 0.3
        br.inputs["Bias"].default_value = 0.0
        br.inputs["Brick Width"].default_value = block[0]
        br.inputs["Row Height"].default_value = block[1]
        nt.links.new(v, br.inputs["Vector"])
        return br.outputs["Color"], br.outputs["Fac"]
    col, fac = _tri(nt, pos, sample)
    fine = _n(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=8.0, Roughness=0.6)
    nt.links.new(pos, fine.inputs["Vector"])
    col = _mix(nt, col, fine.outputs["Color"], 0.12, "OVERLAY")
    col = _variation(nt, col, pos, 0.05, 0.12)
    if dirt:                                                   # darker grime low down and in the joints
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(pos, sep.inputs[0])
        low = _math(nt, "SUBTRACT", 1.0, _math(nt, "DIVIDE", sep.outputs["Z"], 3.0), clamp=True)
        col = _mix(nt, col, (0.42, 0.38, 0.30, 1), _math(nt, "MULTIPLY", low, 0.35), "MULTIPLY")
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    h = _math(nt, "ADD", _math(nt, "SUBTRACT", 1.0, fac), _math(nt, "MULTIPLY", fine.outputs["Fac"], 0.25))
    _bump(nt, b, h, 0.45, 0.06)
    return m


def slate_roof(name, c1="#33589e", c2="#2a4a86", mortar="#1c2f55"):
    m, nt, b = _new(name)
    pos = _pos(nt)

    def sample(v):
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Color1"].default_value = S.hexcol(c1)
        br.inputs["Color2"].default_value = S.hexcol(c2)
        br.inputs["Mortar"].default_value = S.hexcol(mortar)
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.03
        br.inputs["Brick Width"].default_value = 0.9
        br.inputs["Row Height"].default_value = 0.45
        nt.links.new(v, br.inputs["Vector"])
        return br.outputs["Color"], br.outputs["Fac"]
    col, fac = _tri(nt, pos, sample)
    col = _variation(nt, col, pos, 0.2, 0.15)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, fac), 0.5, 0.05)
    return m


def photo(name, kind="grass", tile=5.0, tint="#6f9a3c", tint_mix=0.15, bright=1.0, rough=0.95, normal=1.0,
          tri=False, var=0.22):
    """CC0 photo texture (assets/textures/<kind>_col/_nrm.jpg) with big-scale colour variation; tri: triplanar."""
    m, nt, b = _new(name)
    pos = _pos(nt, 1.0 / tile)
    img = bpy.data.images.load(os.path.join(TEX, kind + "_col.jpg"), check_existing=True)
    nimg_p = os.path.join(TEX, kind + "_nrm.jpg")

    def sample(v, box=False):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        if box:                                                 # Blender's own triplanar
            t.projection = "BOX"
            t.projection_blend = 0.35
        nt.links.new(v, t.inputs["Vector"])
        return t.outputs["Color"], t.outputs["Alpha"]
    col, _ = sample(pos, box=tri)
    if tint_mix:
        col = _mix(nt, col, S.hexcol(tint), tint_mix, "COLOR")
    if abs(bright - 1) > 1e-3:
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = bright - 1
        nt.links.new(col, bc.inputs["Color"])
        col = bc.outputs["Color"]
    col = _variation(nt, col, pos, 0.25, var)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.3
    except KeyError:
        pass
    if tri:                                                     # foliage: clumps of leaves (voronoi), soft shading
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vo = _n(nt, "ShaderNodeTexVoronoi", Scale=5.0, Randomness=1.0)
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        dk = _math(nt, "POWER", vo.outputs["Distance"], 0.6)
        col2 = _mix(nt, (0.0, 0.0, 0.0, 1), col, _math(nt, "ADD", 0.45, _math(nt, "MULTIPLY", dk, -0.55)), "MIX")
        nt.links.new(_mix(nt, col, col2, 0.6, "MIX"), b.inputs["Base Color"])
        _bump(nt, b, _math(nt, "SUBTRACT", 1.0, vo.outputs["Distance"]), 0.35 * normal, 0.1)
        try:
            b.inputs["Subsurface Weight"].default_value = 0.15
        except KeyError:
            pass
    elif normal and os.path.exists(nimg_p):
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = bpy.data.images.load(nimg_p, check_existing=True)
        nm.image.colorspace_settings.name = "Non-Color"
        nt.links.new(pos, nm.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    return m


def gravel(name, c1="#cfc3a8", c2="#9d927c"):
    """Small pebbles: voronoi cells, each its own shade, rounded tops."""
    m, nt, b = _new(name)
    pos = _pos(nt)
    vo = _n(nt, "ShaderNodeTexVoronoi", Scale=11.0, Randomness=1.0)
    nt.links.new(pos, vo.inputs["Vector"])
    vd = _n(nt, "ShaderNodeTexVoronoi", Scale=11.0, Randomness=1.0)
    vd.feature = "DISTANCE_TO_EDGE"
    nt.links.new(pos, vd.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = S.hexcol(c2)
    ramp.color_ramp.elements[1].color = S.hexcol(c1)
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(vo.outputs["Color"], bw.inputs[0])
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    gap = _math(nt, "SMOOTH_MIN", vd.outputs["Distance"], 0.12) if False else vd.outputs["Distance"]
    edge = _math(nt, "MULTIPLY", gap, 14.0, clamp=True)
    col = _mix(nt, (0.30, 0.27, 0.22, 1), ramp.outputs[0], edge, "MIX")
    col = _variation(nt, col, pos, 0.1, 0.12)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    _bump(nt, b, _math(nt, "POWER", edge, 0.5), 0.6, 0.04)
    return m


def wood(name, c1="#6b3f24", c2="#4a2a17"):
    m, nt, b = _new(name)
    pos = _pos(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(pos, sep.inputs[0])
    c = nt.nodes.new("ShaderNodeCombineXYZ")                      # grain runs up (z): stretch along z
    nt.links.new(sep.outputs["X"], c.inputs["X"])
    nt.links.new(sep.outputs["Y"], c.inputs["Y"])
    nt.links.new(_math(nt, "MULTIPLY", sep.outputs["Z"], 0.08), c.inputs["Z"])
    wv = _n(nt, "ShaderNodeTexWave", Scale=1.2, Distortion=6.0, Detail=4.0)
    wv.wave_type = "RINGS"
    nt.links.new(c.outputs[0], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = S.hexcol(c2)
    ramp.color_ramp.elements[1].color = S.hexcol(c1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    _bump(nt, b, wv.outputs["Fac"], 0.25, 0.02)
    return m


def metal(name, color, rough=0.4, scratches=True):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = S.hexcol(color)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    if scratches:
        pos = _pos(nt)
        nz = _n(nt, "ShaderNodeTexNoise", Scale=6.0, Detail=10.0)
        nt.links.new(pos, nz.inputs["Vector"])
        r = _math(nt, "ADD", rough - 0.08, _math(nt, "MULTIPLY", nz.outputs["Fac"], 0.16))
        nt.links.new(r, b.inputs["Roughness"])
    return m


def fabric(name, color):
    m, nt, b = _new(name)
    pos = _pos(nt)
    wv = _n(nt, "ShaderNodeTexWave", Scale=40.0, Distortion=0.5)
    nt.links.new(pos, wv.inputs["Vector"])
    nz = _n(nt, "ShaderNodeTexNoise", Scale=0.6, Detail=2.0)
    nt.links.new(pos, nz.inputs["Vector"])
    col = _mix(nt, S.hexcol(color), (0.0, 0.0, 0.0, 1), _math(nt, "MULTIPLY", nz.outputs["Fac"], 0.25), "MIX")
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    try:
        b.inputs["Sheen Weight"].default_value = 0.4
    except KeyError:
        pass
    _bump(nt, b, wv.outputs["Fac"], 0.08, 0.01)
    return m


def glass(name, color="#22344f"):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = S.hexcol(color)
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["Metallic"].default_value = 0.2
    try:
        b.inputs["Coat Weight"].default_value = 1.0
    except KeyError:
        pass
    return m


def water(name, deep="#06272b", shallow="#1f5546"):
    """Pond water: dark, clear-looking, mirror-glossy, with gently moving ripples (animated by frame)."""
    m, nt, b = _new(name)
    pos = _pos(nt)
    nz = _n(nt, "ShaderNodeTexNoise", Scale=0.9, Detail=6.0, Roughness=0.55)
    nz.noise_dimensions = "4D"
    nt.links.new(pos, nz.inputs["Vector"])
    fc = nz.inputs["W"].driver_add("default_value")
    fc.driver.expression = "frame / 70"
    wv = _n(nt, "ShaderNodeTexWave", Scale=0.35, Distortion=3.0, Detail=3.0)
    wv.wave_type = "RINGS"
    nt.links.new(pos, wv.inputs["Vector"])
    fc2 = wv.inputs["Phase Offset"].driver_add("default_value")
    fc2.driver.expression = "-frame / 12"
    h = _math(nt, "ADD", nz.outputs["Fac"], _math(nt, "MULTIPLY", wv.outputs["Fac"], 0.25))
    fres = nt.nodes.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = 0.35
    col = _mix(nt, S.hexcol(shallow), S.hexcol(deep), fres.outputs["Facing"], "MIX")
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.333
    try:
        b.inputs["Specular IOR Level"].default_value = 0.9
        b.inputs["Coat Weight"].default_value = 0.6
        b.inputs["Coat Roughness"].default_value = 0.0
    except KeyError:
        pass
    _bump(nt, b, h, 0.18, 0.1)
    return m



def pool_water(name, tint="#7fd3ea"):
    """Swimming-pool water (cursed_chair 2026-12-08, user: water must ALWAYS look realistic, with reflections and
    waves): clear glass-like water (you see the tiled floor through it, refracted), mirror reflections of the sky
    and building, a faint aqua tint, plus fine animated ripples on top of the real wave geometry (Ocean modifier)."""
    m, nt, b = _new(name)
    pos = _pos(nt)
    nz = _n(nt, "ShaderNodeTexNoise", Scale=1.6, Detail=8.0, Roughness=0.6)
    nz.noise_dimensions = "4D"
    nt.links.new(pos, nz.inputs["Vector"])
    fc = nz.inputs["W"].driver_add("default_value")
    fc.driver.expression = "frame / 40"
    b.inputs["Base Color"].default_value = S.hexcol(tint)
    b.inputs["Roughness"].default_value = 0.01
    b.inputs["IOR"].default_value = 1.333
    for k, v in (("Transmission Weight", 1.0), ("Specular IOR Level", 1.0), ("Coat Weight", 0.0)):
        try:
            b.inputs[k].default_value = v
        except KeyError:
            pass
    _bump(nt, b, nz.outputs["Fac"], 0.12, 0.05)
    try:
        m.use_raytrace_refraction = True
        m.use_screen_refraction = True
    except AttributeError:
        pass
    return m


def ocean_surface(name, x0, y0, x1, y1, z, material, wave=0.22, choppy=0.6, res=12, fps=24):
    """A real animated wave surface (Blender Ocean modifier) filling the rectangle at height z."""
    import bpy
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    w, h = x1 - x0, y1 - y0
    md = ob.modifiers.new("ocean", "OCEAN")
    md.geometry_mode = "GENERATE"
    md.spatial_size = int(round(max(w, h)))
    md.resolution = res
    md.wave_scale = wave
    md.choppiness = choppy
    md.wind_velocity = 6.0
    md.wave_scale_min = 0.01
    md.random_seed = 7
    md.use_normals = True
    fc = md.driver_add("time")
    fc.driver.expression = "frame / %d" % fps
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, z)
    ob.scale = (w / md.spatial_size, h / md.spatial_size, 1.0)
    me.materials.append(material)
    try:
        ob.visible_shadow = False
    except AttributeError:
        pass
    return ob


# ------------------------------------------------------------------ realistic school interior (frozen_minute, 2026-12-05)

def _grid(nt, v, w, h, mortar=0.03, offset=0.0, c1=(1, 1, 1, 1), c2=(0.9, 0.9, 0.9, 1)):
    """Brick node used as a tile grid: returns (per-tile shade colour, grout fac 1 = grout)."""
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Color1"].default_value = c1
    br.inputs["Color2"].default_value = c2
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = mortar
    br.inputs["Mortar Smooth"].default_value = 0.4
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = w
    br.inputs["Row Height"].default_value = h
    nt.links.new(v, br.inputs["Vector"])
    return br.outputs["Color"], br.outputs["Fac"]


def _coat(b, weight, rough):
    for k, v in (("Coat Weight", weight), ("Coat Roughness", rough), ("Specular IOR Level", 0.6)):
        try:
            b.inputs[k].default_value = v
        except KeyError:
            pass


def ceramic_floor(name, c1="#f6efe2", c2="#f2b880", tile=4.0, grout="#bdb3a3", rough=0.07):
    """Glazed ceramic floor tiles: two-colour checker, recessed grout, tiny per-tile shade, mirror-like glaze
    (reflects in final quality, which ray traces). Horizontal surfaces (floors)."""
    m, nt, b = _new(name)
    pos = _pos(nt)
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = S.hexcol(c1)
    ck.inputs["Color2"].default_value = S.hexcol(c2)
    ck.inputs["Scale"].default_value = 1.0 / tile / 2.0
    nt.links.new(pos, ck.inputs["Vector"])
    shade, g = _grid(nt, pos, tile, tile, mortar=0.012, c1=(1, 1, 1, 1), c2=(0.92, 0.92, 0.92, 1))
    col = _mix(nt, ck.outputs["Color"], shade, 1.0, "MULTIPLY")
    fine = _n(nt, "ShaderNodeTexNoise", Scale=1.4, Detail=6.0)
    nt.links.new(pos, fine.inputs["Vector"])
    col = _mix(nt, col, fine.outputs["Color"], 0.04, "OVERLAY")
    col = _variation(nt, col, pos, 0.04, 0.06)
    col = _mix(nt, col, S.hexcol(grout), g, "MIX")
    nt.links.new(col, b.inputs["Base Color"])
    smudge = _n(nt, "ShaderNodeTexNoise", Scale=0.35, Detail=4.0)          # glaze is not perfectly even
    nt.links.new(pos, smudge.inputs["Vector"])
    r = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", smudge.outputs["Fac"], 0.08))
    nt.links.new(_math(nt, "ADD", r, _math(nt, "MULTIPLY", g, 0.75)), b.inputs["Roughness"])
    _coat(b, 0.5, 0.02)
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, g), 0.35, 0.03)
    return m


def wall_tiles(name, color="#ff9a3c", grout="#f3e6d6", tile=(1.6, 0.8), rough=0.12):
    """Glazed wall tiles (wainscot band): staggered rows, light grout, glossy with soft per-tile shade."""
    m, nt, b = _new(name)
    pos = _pos(nt)

    def sample(v):
        return _grid(nt, v, tile[0], tile[1], mortar=0.03, offset=0.5,
                     c1=S.hexcol(color), c2=tuple(x * 0.9 for x in S.hexcol(color)[:3]) + (1,))
    col, g = _tri(nt, pos, sample)
    col = _variation(nt, col, pos, 0.1, 0.05)
    col = _mix(nt, col, S.hexcol(grout), g, "MIX")
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_math(nt, "ADD", rough, _math(nt, "MULTIPLY", g, 0.7)), b.inputs["Roughness"])
    _coat(b, 0.35, 0.05)
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, g), 0.4, 0.03)
    return m


def plaster(name, color="#fff4e2", rough=0.72):
    """Painted plaster / drywall: orange-peel bump, faint roller marks, soft scuffs low down."""
    m, nt, b = _new(name)
    pos = _pos(nt)
    peel = _n(nt, "ShaderNodeTexNoise", Scale=9.0, Detail=10.0, Roughness=0.7)
    nt.links.new(pos, peel.inputs["Vector"])
    roll = _n(nt, "ShaderNodeTexNoise", Scale=0.6, Detail=2.0)
    nt.links.new(pos, roll.inputs["Vector"])
    col = _mix(nt, S.hexcol(color), roll.outputs["Color"], 0.06, "OVERLAY")
    col = _variation(nt, col, pos, 0.06, 0.07)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(pos, sep.inputs[0])
    low = _math(nt, "SUBTRACT", 1.0, _math(nt, "DIVIDE", sep.outputs["Z"], 2.5), clamp=True)
    col = _mix(nt, col, (0.78, 0.74, 0.68, 1), _math(nt, "MULTIPLY", low, 0.25), "MULTIPLY")
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_math(nt, "ADD", rough - 0.05, _math(nt, "MULTIPLY", roll.outputs["Fac"], 0.1)), b.inputs["Roughness"])
    _bump(nt, b, peel.outputs["Fac"], 0.12, 0.01)
    return m


def ceiling_tiles(name, color="#f1f1ee", grid="#c9ccd1", tile=4.0):
    """Drop ceiling: 4-stud acoustic tiles with speckled perforations in a thin metal grid."""
    m, nt, b = _new(name)
    pos = _pos(nt)

    def sample(v):
        return _grid(nt, v, tile, tile, mortar=0.025, c1=S.hexcol(color),
                     c2=tuple(x * 0.97 for x in S.hexcol(color)[:3]) + (1,))
    col, g = _tri(nt, pos, sample)
    vo = _n(nt, "ShaderNodeTexVoronoi", Scale=14.0, Randomness=1.0)        # fissured speckle
    nt.links.new(pos, vo.inputs["Vector"])
    dots = _math(nt, "LESS_THAN", vo.outputs["Distance"], 0.09)
    col = _mix(nt, col, (0.62, 0.62, 0.62, 1), _math(nt, "MULTIPLY", dots, 0.6), "MULTIPLY")
    col = _mix(nt, col, S.hexcol(grid), g, "MIX")
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_math(nt, "SUBTRACT", 0.92, _math(nt, "MULTIPLY", g, 0.55)), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, _math(nt, "MAXIMUM", g, dots)), 0.3, 0.02)
    return m


def roblox_wood(name, c1="#b07a45", c2="#93603a", seam="#4f321d", plank=(8.0, 1.0)):
    """Roblox "WoodPlanks" look: long staggered planks of slightly different warm browns, dark seams, streaky
    grain along each plank, satin finish. Triplanar, planks run along x (or the long face axis)."""
    m, nt, b = _new(name)
    pos = _pos(nt)

    def sample(v):
        return _grid(nt, v, plank[0], plank[1], mortar=0.018, offset=0.5,
                     c1=S.hexcol(c1), c2=S.hexcol(c2))
    col, g = _tri(nt, pos, sample)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")                             # grain: streaks stretched along x
    nt.links.new(pos, sep.inputs[0])
    gc = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_math(nt, "MULTIPLY", sep.outputs["X"], 0.06), gc.inputs["X"])
    nt.links.new(sep.outputs["Y"], gc.inputs["Y"])
    nt.links.new(sep.outputs["Z"], gc.inputs["Z"])
    gr = _n(nt, "ShaderNodeTexNoise", Scale=6.0, Detail=9.0, Roughness=0.65)
    nt.links.new(gc.outputs[0], gr.inputs["Vector"])
    streak = _math(nt, "POWER", gr.outputs["Fac"], 2.2)
    col = _mix(nt, col, (0.42, 0.25, 0.13, 1), _math(nt, "MULTIPLY", streak, 0.55), "MULTIPLY")
    col = _mix(nt, col, S.hexcol(seam), g, "MIX")
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_math(nt, "ADD", 0.42, _math(nt, "MULTIPLY", g, 0.4)), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "SUBTRACT", _math(nt, "SUBTRACT", 1.0, g), _math(nt, "MULTIPLY", streak, 0.15)), 0.35, 0.02)
    return m


def micro(m, amount=0.06):
    """Light micro-detail on a plain material: tiny colour + roughness variation and a fine bump."""
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None or b.inputs["Base Color"].links or b.inputs["Emission Strength"].default_value > 0.05:
        return m
    base = tuple(b.inputs["Base Color"].default_value)
    pos = _pos(nt)
    nz = _n(nt, "ShaderNodeTexNoise", Scale=2.5, Detail=8.0)
    nt.links.new(pos, nz.inputs["Vector"])
    col = _mix(nt, base, nz.outputs["Color"], amount, "OVERLAY")
    nt.links.new(col, b.inputs["Base Color"])
    r0 = b.inputs["Roughness"].default_value
    nt.links.new(_math(nt, "ADD", r0 - 0.05, _math(nt, "MULTIPLY", nz.outputs["Fac"], 0.1)), b.inputs["Roughness"])
    _bump(nt, b, nz.outputs["Fac"], 0.05, 0.01)
    return m
