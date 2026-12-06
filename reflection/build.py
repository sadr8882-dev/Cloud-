# REFLECTION — builds the whole film as one Blender scene (street, character, double, lights, rain, cameras, timeline).
# usage: blender -b -P build.py -- [out.blend]
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Euler, Matrix
D = os.path.dirname(os.path.abspath(__file__)); A = D + '/assets'
FPS = 30
R = random.Random(7)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.fps = FPS; return s

# ---------------------------------------------------------------- materials
def nodes(m):
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return nt
def node(nt, t, loc=(0, 0), **kw):
    n = nt.nodes.new(t); n.location = loc
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n
def link(nt, a, b): nt.links.new(a, b)

def img(nt, path, coord, non_color=False, loc=(-600, 0)):
    n = node(nt, 'ShaderNodeTexImage', loc); n.image = bpy.data.images.load(path, check_existing=True)
    if non_color: n.image.colorspace_settings.name = 'Non-Color'
    link(nt, coord, n.inputs['Vector']); return n

def planar(nt, axes, tile, offset=(0, 0, 0)):
    """object-space planar mapping: axes like 'yz' for a wall facing x; tile = metres per texture"""
    tc = node(nt, 'ShaderNodeTexCoord', (-1400, 0)); sep = node(nt, 'ShaderNodeSeparateXYZ', (-1250, 0)); link(nt, tc.outputs['Object'], sep.inputs[0])
    com = node(nt, 'ShaderNodeCombineXYZ', (-1100, 0)); link(nt, sep.outputs[axes[0].upper()], com.inputs[0]); link(nt, sep.outputs[axes[1].upper()], com.inputs[1])
    mp = node(nt, 'ShaderNodeMapping', (-950, 0)); mp.inputs['Scale'].default_value = (1 / tile, 1 / tile, 1); mp.inputs['Location'].default_value = offset
    link(nt, com.outputs[0], mp.inputs[0]); return mp.outputs[0], tc

def pbr(name, tex, axes, tile, rough_mul=1.0, wet=0.0, tint=(1, 1, 1, 1), bump=0.6):
    """PBR material from a Poly Haven texture set; wet darkens and adds a clear-coat sheen"""
    m = bpy.data.materials.new(name); nt = nodes(m); T = f'{A}/tex/{tex}'
    out = node(nt, 'ShaderNodeOutputMaterial', (600, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (300, 0)); link(nt, bs.outputs[0], out.inputs[0])
    uv, tc = planar(nt, axes, tile)
    d = img(nt, f'{T}/diff.jpg', uv, loc=(-600, 300)); r = img(nt, f'{T}/rough.jpg', uv, True, (-600, 0)); n = img(nt, f'{T}/nor.jpg', uv, True, (-600, -300))
    mul = node(nt, 'ShaderNodeMix', (-200, 300), data_type='RGBA', blend_type='MULTIPLY'); mul.inputs['Factor'].default_value = 1
    link(nt, d.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (tint[0] * (1 - .45 * wet), tint[1] * (1 - .45 * wet), tint[2] * (1 - .45 * wet), 1)
    link(nt, mul.outputs[2], bs.inputs['Base Color'])
    rm = node(nt, 'ShaderNodeMath', (-200, 0), operation='MULTIPLY'); rm.inputs[1].default_value = rough_mul * (1 - .5 * wet); link(nt, r.outputs[0], rm.inputs[0]); link(nt, rm.outputs[0], bs.inputs['Roughness'])
    nm = node(nt, 'ShaderNodeNormalMap', (-200, -300)); nm.inputs['Strength'].default_value = bump; link(nt, n.outputs[0], nm.inputs['Color']); link(nt, nm.outputs[0], bs.inputs['Normal'])
    if wet > 0: bs.inputs['Coat Weight'].default_value = wet * .6; bs.inputs['Coat Roughness'].default_value = .08
    return m

def simple(name, col, rough=.5, metal=0., emit=None, estr=0., alpha=1.):
    m = bpy.data.materials.new(name); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (300, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (0, 0)); link(nt, bs.outputs[0], out.inputs[0])
    bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if emit: bs.inputs['Emission Color'].default_value = (*emit, 1); bs.inputs['Emission Strength'].default_value = estr
    if alpha < 1: bs.inputs['Alpha'].default_value = alpha
    return m

def emission(name, col, strength):
    m = bpy.data.materials.new(name); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (300, 0)); e = node(nt, 'ShaderNodeEmission', (0, 0)); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    link(nt, e.outputs[0], out.inputs[0]); return m, e

# ---------------------------------------------------------------- geometry helpers
def box(name, size, loc, mat=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    return o
def plane(name, size, loc, rot=(0, 0, 0), mat=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    return o

_lib = {}
def prop(name, loc, rot_z=0, scale=1.0):
    """instance a Poly Haven glTF model (imported once, then linked duplicates)"""
    if name not in _lib:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/mod/{name}/{name}.gltf')
        new = [o for o in bpy.data.objects if o not in before]
        col = bpy.data.collections.new('LIB_' + name)
        for o in new:
            for c in o.users_collection: c.objects.unlink(o)
            col.objects.link(o)
        _lib[name] = col
    inst = bpy.data.objects.new(name, None); inst.instance_type = 'COLLECTION'; inst.instance_collection = _lib[name]
    inst.location = loc; inst.rotation_euler = (0, 0, rot_z); inst.scale = (scale,) * 3
    bpy.context.scene.collection.objects.link(inst); return inst

# ---------------------------------------------------------------- the street
W = 3.0          # half width of the street (building faces at x = ±W)
L0, L1 = -12, 52  # street extent along y
HB = 15          # building height

def ground_material():
    """wet asphalt with puddles; puddles are near-mirror water with animated rain ripples"""
    m = bpy.data.materials.new('asphalt_wet'); nt = nodes(m); T = f'{A}/tex/asphalt_03'
    out = node(nt, 'ShaderNodeOutputMaterial', (900, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (600, 0)); link(nt, bs.outputs[0], out.inputs[0])
    uv, tc = planar(nt, 'xy', 1.8)
    d = img(nt, f'{T}/diff.jpg', uv, loc=(-600, 400)); r = img(nt, f'{T}/rough.jpg', uv, True, (-600, 100)); n = img(nt, f'{T}/nor.jpg', uv, True, (-600, -200))
    # puddle mask from large-scale noise
    sep = tc.outputs['Object']
    nz = node(nt, 'ShaderNodeTexNoise', (-600, -600)); nz.inputs['Scale'].default_value = .22; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = .6
    link(nt, sep, nz.inputs['Vector'])
    cr = node(nt, 'ShaderNodeValToRGB', (-350, -600)); cr.color_ramp.elements[0].position = .5; cr.color_ramp.elements[1].position = .56
    link(nt, nz.outputs['Fac'], cr.inputs['Fac']); mask = cr.outputs['Color']
    m.node_tree['puddle_ramp'] = 1
    # base colour: dark wet asphalt, puddles even darker
    dk = node(nt, 'ShaderNodeMix', (-200, 400), data_type='RGBA', blend_type='MULTIPLY'); dk.inputs['Factor'].default_value = 1; dk.inputs[7].default_value = (.09, .09, .1, 1)
    link(nt, d.outputs[0], dk.inputs[6])
    pc = node(nt, 'ShaderNodeMix', (100, 400), data_type='RGBA'); link(nt, mask, pc.inputs['Factor']); link(nt, dk.outputs[2], pc.inputs[6]); pc.inputs[7].default_value = (.01, .01, .012, 1)
    link(nt, pc.outputs[2], bs.inputs['Base Color'])
    rm = node(nt, 'ShaderNodeMath', (-200, 100), operation='MULTIPLY'); rm.inputs[1].default_value = 1.15; link(nt, r.outputs[0], rm.inputs[0])
    pr = node(nt, 'ShaderNodeMix', (100, 100)); link(nt, mask, pr.inputs['Factor']); link(nt, rm.outputs[0], pr.inputs[2]); pr.inputs[3].default_value = .015
    link(nt, pr.outputs[0], bs.inputs['Roughness'])
    # rain ripples: voronoi cells, each with its own phase -> expanding rings (time driven by the frame)
    rip_uv = node(nt, 'ShaderNodeMapping', (-900, -900)); rip_uv.inputs['Scale'].default_value = (2.2, 2.2, 1); link(nt, sep, rip_uv.inputs[0])
    vor = node(nt, 'ShaderNodeTexVoronoi', (-650, -900)); vor.voronoi_dimensions = '2D'; link(nt, rip_uv.outputs[0], vor.inputs['Vector'])
    tval = node(nt, 'ShaderNodeValue', (-900, -1150)); tval.name = 'TIME'
    drv = tval.outputs[0].driver_add('default_value'); drv.driver.expression = 'frame/30'
    sepc = node(nt, 'ShaderNodeSeparateColor', (-650, -1150)); link(nt, vor.outputs['Color'], sepc.inputs[0])
    ph = node(nt, 'ShaderNodeMath', (-450, -1150), operation='MULTIPLY_ADD'); link(nt, tval.outputs[0], ph.inputs[0]); ph.inputs[1].default_value = 1.6; link(nt, sepc.outputs[0], ph.inputs[2])
    fr = node(nt, 'ShaderNodeMath', (-300, -1150), operation='FRACT'); link(nt, ph.outputs[0], fr.inputs[0])
    rad = node(nt, 'ShaderNodeMath', (-150, -1150), operation='MULTIPLY'); rad.inputs[1].default_value = .55; link(nt, fr.outputs[0], rad.inputs[0])
    dif = node(nt, 'ShaderNodeMath', (-150, -950), operation='SUBTRACT'); link(nt, vor.outputs['Distance'], dif.inputs[0]); link(nt, rad.outputs[0], dif.inputs[1])
    wav = node(nt, 'ShaderNodeMath', (0, -950), operation='MULTIPLY'); wav.inputs[1].default_value = 60; link(nt, dif.outputs[0], wav.inputs[0])
    sn = node(nt, 'ShaderNodeMath', (150, -950), operation='COSINE'); link(nt, wav.outputs[0], sn.inputs[0])
    win = node(nt, 'ShaderNodeMath', (150, -1100), operation='ABSOLUTE'); link(nt, wav.outputs[0], win.inputs[0])
    wl = node(nt, 'ShaderNodeMath', (300, -1100), operation='LESS_THAN'); wl.inputs[1].default_value = 3.14; link(nt, win.outputs[0], wl.inputs[0])
    fade = node(nt, 'ShaderNodeMath', (300, -1250), operation='SUBTRACT'); fade.inputs[0].default_value = 1; link(nt, fr.outputs[0], fade.inputs[1])
    a1 = node(nt, 'ShaderNodeMath', (450, -950), operation='MULTIPLY'); link(nt, sn.outputs[0], a1.inputs[0]); link(nt, wl.outputs[0], a1.inputs[1])
    a2 = node(nt, 'ShaderNodeMath', (600, -950), operation='MULTIPLY'); link(nt, a1.outputs[0], a2.inputs[0]); link(nt, fade.outputs[0], a2.inputs[1])
    a3 = node(nt, 'ShaderNodeMath', (750, -950), operation='MULTIPLY'); link(nt, a2.outputs[0], a3.inputs[0]); link(nt, mask, a3.inputs[1])
    nm = node(nt, 'ShaderNodeNormalMap', (-200, -200)); nm.inputs['Strength'].default_value = 1.2; link(nt, n.outputs[0], nm.inputs['Color'])
    nflat = node(nt, 'ShaderNodeMix', (100, -200), data_type='VECTOR'); link(nt, mask, nflat.inputs['Factor']); link(nt, nm.outputs[0], nflat.inputs[4])
    geo = node(nt, 'ShaderNodeNewGeometry', (-200, -400)); link(nt, geo.outputs['Normal'], nflat.inputs[5])
    bump = node(nt, 'ShaderNodeBump', (400, -300)); bump.inputs['Strength'].default_value = .35; bump.inputs['Distance'].default_value = .004
    link(nt, a3.outputs[0], bump.inputs['Height']); link(nt, nflat.outputs[1], bump.inputs['Normal']); link(nt, bump.outputs[0], bs.inputs['Normal'])
    return m

def window(wall_x, side, y, z, w=1.3, h=1.8, lit=None, strength=6):
    """window on a building face: frame, glossy glass, optional lit room behind"""
    s = side  # +1 for the right building (face at +W looking to -x), -1 for the left
    x = wall_x - s * .02
    frame = box('win_frame', (.08, w + .16, h + .16), (x, y, z), MAT['frame'])
    glass = box('win_glass', (.02, w, h), (x - s * .03, y, z), MAT['glass_dark'])
    sill = box('win_sill', (.18, w + .3, .08), (x - s * .06, y, z - h / 2 - .1), MAT['concrete'])
    if lit:
        m = bpy.data.materials.new(f'lit_{len(MAT)}'); MAT[m.name] = m; nt = nodes(m)
        out = node(nt, 'ShaderNodeOutputMaterial', (600, 0)); e = node(nt, 'ShaderNodeEmission', (400, 0)); link(nt, e.outputs[0], out.inputs[0])
        tc = node(nt, 'ShaderNodeTexCoord', (-400, 0)); wv = node(nt, 'ShaderNodeTexWave', (-200, 0), wave_type='BANDS', bands_direction='Y')
        wv.inputs['Scale'].default_value = 3 + R.random() * 3; wv.inputs['Distortion'].default_value = 2; link(nt, tc.outputs['Object'], wv.inputs['Vector'])
        cr = node(nt, 'ShaderNodeValToRGB', (0, 0)); cr.color_ramp.elements[0].color = (*[c * .35 for c in lit], 1); cr.color_ramp.elements[1].color = (*lit, 1)
        link(nt, wv.outputs['Fac'], cr.inputs['Fac']); link(nt, cr.outputs['Color'], e.inputs['Color']); e.inputs['Strength'].default_value = strength
        glass.data.materials[0] = m
        return glass
    return glass

def build_street():
    s = bpy.context.scene
    g = plane('ground', (2 * W + 6, L1 - L0), (0, (L0 + L1) / 2, 0), mat=ground_material())
    # sidewalk kerbs
    for sx in (-1, 1):
        box('kerb', (.9, L1 - L0, .14), (sx * (W - .45), (L0 + L1) / 2, .07), MAT['sidewalk'])
    # building faces
    walls = {}
    for sx, mat, (g0, g1) in ((-1, 'brick_left', (GLASS2['y0'] - .2, GLASS2['y1'] + .2)), (1, 'brick_right', (SHOP['y0'] - .2, SHOP['y1'] + .2))):
        x = sx * (W + .5)
        box('building', (1.0, g0 - L0, HB), (x, (L0 + g0) / 2, HB / 2), MAT[mat]); box('building', (1.0, L1 - g1, HB), (x, (g1 + L1) / 2, HB / 2), MAT[mat])
        box('building', (1.0, g1 - g0, HB - 3.3), (x, (g0 + g1) / 2, 3.3 + (HB - 3.3) / 2), MAT[mat])
        # the empty shop behind the glass: floor, ceiling, side walls (back wall is added with the storefront)
        xi = sx * (W + 1.6)
        box('shop_floor', (3.4, g1 - g0, .1), (xi, (g0 + g1) / 2, .02), MAT['concrete']); box('shop_ceil', (3.4, g1 - g0, .1), (xi, (g0 + g1) / 2, 3.3), MAT['concrete'])
        for yy in (g0 - .05, g1 + .05): box('shop_side', (3.4, .1, 3.3), (xi, yy, 1.65), MAT['concrete'])
    # far end: a building across the street, and the near end left open
    box('building_end', (2 * W + 2, 1, HB), (0, L1 + .5, HB / 2), MAT['brick_end'])
    return walls

MAT = {}
def make_materials():
    MAT['brick_left'] = pbr('brick_left', 'dark_brick_wall', 'yz', 2.6, wet=.6)
    MAT['brick_right'] = pbr('brick_right', 'red_brick_03', 'yz', 2.2, wet=.6, tint=(.8, .75, .72, 1))
    MAT['brick_end'] = pbr('brick_end', 'brick_wall_08', 'xz', 2.4, wet=.5)
    MAT['sidewalk'] = pbr('sidewalk', 'concrete_pavement', 'xy', 1.6, wet=.8, rough_mul=.7)
    MAT['concrete'] = pbr('concrete', 'concrete_wall_006', 'yz', 1.5, wet=.5)
    MAT['frame'] = simple('frame', (.03, .03, .032), .45, .3)
    MAT['glass_dark'] = simple('glass_dark', (.004, .005, .006), .03, .4)
    MAT['glass_lit'] = simple('glass_lit', (.3, .3, .3), .05, 0., alpha=.25)
    # the shop window: a dark, nearly mirror-like glass so reflections read clearly at night
    MAT['shop_glass'] = simple('shop_glass', (.42, .44, .47), .03, 1.0)
    MAT['sign'] = pbr('sign', 'rusty_metal_02', 'yz', 1.2)

# ---------------------------------------------------------------- dressing: shop, windows, lamps, props
LAMPS = []   # (light, emissive node, base energy)
SHOP = dict(y0=14.0, y1=20.0)
GLASS2 = dict(y0=5.5, y1=9.5)   # shop window on the right building, ground floor

def build_shop():
    y0, y1 = SHOP['y0'], SHOP['y1']; x = W - .02; yc = (y0 + y1) / 2; ln = y1 - y0
    box('shop_frame_top', (.25, ln + .4, .5), (x, yc, 3.05), MAT['frame']); box('shop_frame_bot', (.25, ln + .4, .45), (x, yc, .3), MAT['frame'])
    for yy in (y0 - .1, yc, y1 + .1): box('shop_mullion', (.25, .14, 2.8), (x, yy, 1.65), MAT['frame'])
    g = box('shop_glass', (.03, ln, 2.35), (x - .02, yc, 1.7), MAT['shop_glass'])
    # a dim, empty interior behind the glass, with one faint fluorescent tube far back
    box('shop_back', (.1, ln, 3.0), (x + 3.0, yc, 1.6), MAT['concrete'])
    m, _ = emission('shop_tube', (.7, .85, 1.0), 2.0); box('shop_tube', (.08, 1.6, .05), (x + 2.9, yc + 1.5, 2.8), m)
    # sign above the shop (unlit, rusty)
    box('shop_sign', (.12, 4.0, .7), (x - .1, yc, 3.75), MAT['sign'])
    # second storefront, left side: an empty dark shop with a mirror-like window
    y0, y1 = GLASS2['y0'], GLASS2['y1']; x = -W + .02; yc = (y0 + y1) / 2; ln = y1 - y0
    box('glass2_top', (.25, ln + .4, .5), (x, yc, 3.05), MAT['frame']); box('glass2_bot', (.25, ln + .4, .45), (x, yc, .3), MAT['frame'])
    for yy in (y0 - .1, y1 + .1): box('glass2_mullion', (.25, .14, 2.8), (x, yy, 1.65), MAT['frame'])
    g2 = box('glass2', (.03, ln, 2.35), (x + .02, yc, 1.7), MAT['shop_glass'])
    box('glass2_back', (.1, ln, 3.0), (x - 3.0, yc, 1.6), MAT['concrete'])
    SHOP['glass'] = g; SHOP['glass2'] = g2
    return g

def build_windows():
    lit = {(-1, 3): (1.0, .62, .3), (1, 5): (.25, .45, 1.0), (-1, 7): (1.0, .7, .4), (1, 9): (1.0, .6, .3), (-1, 11): (.3, .5, 1.0)}
    rooms = []
    for sx in (-1, 1):
        for i, y in enumerate(range(-8, 50, 4)):
            for fl, z in enumerate((4.8, 8.2, 11.6)):
                if fl == 0 and ((sx == 1 and SHOP['y0'] - 2 < y < SHOP['y1'] + 2) or (sx == -1 and GLASS2['y0'] - 2 < y < GLASS2['y1'] + 2)): continue
                key = (sx, i) if fl == 0 else None
                col = lit.get((sx, i)) if fl == 0 else ((1.0, .66, .35) if R.random() < .12 else None)
                rooms.append(window(sx * W, sx, y + (.6 if sx > 0 else 0), z, lit=col, strength=.28 if col else 0))
    # one cold blue window close to the street, the light that spills on the wet asphalt
    return rooms

def street_lamp(y, x=-W + .45, energy=800):
    p = prop('street_lamp_01', (x, y, .14), rot_z=math.pi / 2)
    l = bpy.data.lights.new(f'lamp_{y}', 'POINT'); l.energy = energy; l.color = (1.0, .62, .32); l.shadow_soft_size = .12
    lo = bpy.data.objects.new(f'lamp_{y}', l); lo.location = (x, y, 3.32); bpy.context.scene.collection.objects.link(lo)
    m, e = emission(f'bulb_{y}', (1.0, .7, .4), 40); b = box(f'bulb_{y}', (.12, .12, .16), (x, y, 3.5), m); b.visible_shadow = False
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=1.9, radius2=.15, depth=3.3, location=(x + .35, y, 3.32 - 1.65)); c = bpy.context.object; c.name = f'haze_{y}'
    c.data.materials.append(MAT['haze']); c.visible_shadow = False
    LAMPS.append((l, e, energy, c)); return lo

def build_props():
    P = [('metal_trash_can', (-W + .5, 1.5, .14), math.pi / 2), ('trashbag', (-W + .55, 2.6, .14), .4), ('trashbag', (-W + .4, 3.0, .14), 2.0),
         ('cardboard_box_01', (-W + .4, 3.6, .14), .3), ('wooden_crate_01', (W - .45, 21.5, .14), 1.7), ('plastic_crate_01', (W - .4, 22.4, .14), .2),
         ('utility_box_01', (W - .32, 12.5, .14), -math.pi / 2), ('power_box_01', (-W + .02, 11.2, 1.6), -math.pi / 2), 
         ('barrel_03', (-W + .5, 22.0, .14), 0), ('trashbag', (-W + .5, 22.8, .14), 1.0), ('old_tyre', (-W + .35, 23.6, .44), math.pi / 2),
         ('metal_trash_can', (W - .5, 28.0, .14), -math.pi / 2), ('cardboard_box_01', (W - .4, 29.3, .14), 2.3), ('street_rat', (-W + .9, 2.4, .14), 2.2),
         ('rollershutter_door', (-W + .01, 13.0, 0), -math.pi / 2), ('rollershutter_window_01', (W - .01, 24.0, .3), math.pi / 2),
         ('modular_pipes', (-W + .01, 30.0, 4.5), -math.pi / 2), ('industrial_wall_lamp', (W - .01, 23.0, 3.2), math.pi / 2)]
    for n, loc, rz in P: prop(n, loc, rz, 2.0 if n == 'street_rat' else 1.0)

PUDDLES = {}
def puddle(name, cx, cy, r, seed):
    rr = random.Random(seed); n = 40; bm = bmesh.new()
    vs = [bm.verts.new((cx + math.cos(a) * r * (1 + .25 * math.sin(3 * a + seed) + .12 * rr.random()), cy + math.sin(a) * r * .8 * (1 + .2 * math.cos(2 * a + seed)), .004)) for a in [i / n * 2 * math.pi for i in range(n)]]
    bm.faces.new(vs); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new('water_' + name); nt = nodes(m); out = node(nt, 'ShaderNodeOutputMaterial', (900, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (600, 0)); link(nt, bs.outputs[0], out.inputs[0])
    bs.inputs['Base Color'].default_value = (.006, .006, .008, 1); bs.inputs['Roughness'].default_value = .01
    tc = node(nt, 'ShaderNodeTexCoord', (-900, 0)); sep = node(nt, 'ShaderNodeSeparateXYZ', (-700, 0)); link(nt, tc.outputs['Object'], sep.inputs[0])
    # concentric disturbance rings from the centre (strength keyed per frame) + light rain rings
    dx = node(nt, 'ShaderNodeMath', (-500, 100), operation='SUBTRACT'); link(nt, sep.outputs['X'], dx.inputs[0]); dx.inputs[1].default_value = cx
    dy = node(nt, 'ShaderNodeMath', (-500, -100), operation='SUBTRACT'); link(nt, sep.outputs['Y'], dy.inputs[0]); dy.inputs[1].default_value = cy
    ln = node(nt, 'ShaderNodeVectorMath', (-300, 0), operation='LENGTH'); cmb = node(nt, 'ShaderNodeCombineXYZ', (-400, 0)); link(nt, dx.outputs[0], cmb.inputs[0]); link(nt, dy.outputs[0], cmb.inputs[1]); link(nt, cmb.outputs[0], ln.inputs[0])
    tv = node(nt, 'ShaderNodeValue', (-500, -300)); tv.name = 'TIME'; d = tv.outputs[0].driver_add('default_value'); d.driver.expression = 'frame/30'
    ph = node(nt, 'ShaderNodeMath', (-150, 0), operation='MULTIPLY_ADD'); link(nt, ln.outputs['Value'], ph.inputs[0]); ph.inputs[1].default_value = 40; link(nt, tv.outputs[0], ph.inputs[2])
    tvm = node(nt, 'ShaderNodeMath', (-300, -300), operation='MULTIPLY'); tvm.inputs[1].default_value = -14; link(nt, tv.outputs[0], tvm.inputs[0]); link(nt, tvm.outputs[0], ph.inputs[2])
    sn = node(nt, 'ShaderNodeMath', (0, 0), operation='SINE'); link(nt, ph.outputs[0], sn.inputs[0])
    st = node(nt, 'ShaderNodeValue', (0, -250)); st.name = 'DISTURB'; st.outputs[0].default_value = 0.0
    fall = node(nt, 'ShaderNodeMath', (0, -150), operation='EXPONENT'); ng = node(nt, 'ShaderNodeMath', (-150, -150), operation='MULTIPLY'); ng.inputs[1].default_value = -1.6; link(nt, ln.outputs['Value'], ng.inputs[0]); link(nt, ng.outputs[0], fall.inputs[0])
    a1 = node(nt, 'ShaderNodeMath', (150, 0), operation='MULTIPLY'); link(nt, sn.outputs[0], a1.inputs[0]); link(nt, fall.outputs[0], a1.inputs[1])
    a2 = node(nt, 'ShaderNodeMath', (300, 0), operation='MULTIPLY'); link(nt, a1.outputs[0], a2.inputs[0]); link(nt, st.outputs[0], a2.inputs[1])
    # rain rings
    mp = node(nt, 'ShaderNodeMapping', (-700, -500)); mp.inputs['Scale'].default_value = (3, 3, 1); link(nt, tc.outputs['Object'], mp.inputs[0])
    vor = node(nt, 'ShaderNodeTexVoronoi', (-500, -500)); vor.voronoi_dimensions = '2D'; link(nt, mp.outputs[0], vor.inputs['Vector'])
    sc = node(nt, 'ShaderNodeSeparateColor', (-300, -600)); link(nt, vor.outputs['Color'], sc.inputs[0])
    p2 = node(nt, 'ShaderNodeMath', (-150, -600), operation='MULTIPLY_ADD'); link(nt, tv.outputs[0], p2.inputs[0]); p2.inputs[1].default_value = 1.7; link(nt, sc.outputs[0], p2.inputs[2])
    fr = node(nt, 'ShaderNodeMath', (0, -600), operation='FRACT'); link(nt, p2.outputs[0], fr.inputs[0])
    rad = node(nt, 'ShaderNodeMath', (150, -600), operation='MULTIPLY'); rad.inputs[1].default_value = .5; link(nt, fr.outputs[0], rad.inputs[0])
    df = node(nt, 'ShaderNodeMath', (300, -500), operation='SUBTRACT'); link(nt, vor.outputs['Distance'], df.inputs[0]); link(nt, rad.outputs[0], df.inputs[1])
    wv = node(nt, 'ShaderNodeMath', (450, -500), operation='MULTIPLY'); wv.inputs[1].default_value = 70; link(nt, df.outputs[0], wv.inputs[0])
    cs = node(nt, 'ShaderNodeMath', (600, -500), operation='COSINE'); link(nt, wv.outputs[0], cs.inputs[0])
    ab = node(nt, 'ShaderNodeMath', (600, -650), operation='ABSOLUTE'); link(nt, wv.outputs[0], ab.inputs[0]); lt = node(nt, 'ShaderNodeMath', (750, -650), operation='LESS_THAN'); lt.inputs[1].default_value = 3.14; link(nt, ab.outputs[0], lt.inputs[0])
    fd = node(nt, 'ShaderNodeMath', (750, -800), operation='SUBTRACT'); fd.inputs[0].default_value = 1; link(nt, fr.outputs[0], fd.inputs[1])
    r1 = node(nt, 'ShaderNodeMath', (900, -500), operation='MULTIPLY'); link(nt, cs.outputs[0], r1.inputs[0]); link(nt, lt.outputs[0], r1.inputs[1])
    r2 = node(nt, 'ShaderNodeMath', (1050, -500), operation='MULTIPLY'); link(nt, r1.outputs[0], r2.inputs[0]); link(nt, fd.outputs[0], r2.inputs[1])
    r3 = node(nt, 'ShaderNodeMath', (1200, -500), operation='MULTIPLY'); r3.inputs[1].default_value = .25; link(nt, r2.outputs[0], r3.inputs[0])
    sm = node(nt, 'ShaderNodeMath', (450, 0), operation='ADD'); link(nt, a2.outputs[0], sm.inputs[0]); link(nt, r3.outputs[0], sm.inputs[1])
    bp = node(nt, 'ShaderNodeBump', (600, -250)); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .005; link(nt, sm.outputs[0], bp.inputs['Height']); link(nt, bp.outputs[0], bs.inputs['Normal'])
    o.data.materials.append(m); PUDDLES[name] = dict(obj=o, mat=m, disturb=st, c=(cx, cy), r=r); return o

def build_world():
    s = bpy.context.scene; w = bpy.data.worlds.new('night'); s.world = w; nt = nodes(w)
    out = node(nt, 'ShaderNodeOutputWorld', (600, 0)); bg = node(nt, 'ShaderNodeBackground', (300, 0)); link(nt, bg.outputs[0], out.inputs['Surface'])
    env = node(nt, 'ShaderNodeTexEnvironment', (0, 0)); env.image = bpy.data.images.load(f'{A}/hdri/modern_buildings_night.hdr'); link(nt, env.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = .1
    s.world.mist_settings.start = 3; s.world.mist_settings.depth = 45; s.world.mist_settings.falloff = 'QUADRATIC'
    m = bpy.data.materials.new('lamp_haze'); nt2 = nodes(m); o2 = node(nt2, 'ShaderNodeOutputMaterial', (300, 0)); v = node(nt2, 'ShaderNodeVolumePrincipled', (0, 0))
    v.inputs['Density'].default_value = .06; v.inputs['Anisotropy'].default_value = .5; v.inputs['Color'].default_value = (.8, .82, .9, 1); link(nt2, v.outputs[0], o2.inputs['Volume']); MAT['haze'] = m

def build_rain(n=7000):
    """falling streaks: a particle system over the street, rendered as thin glowing planes"""
    s = bpy.context.scene
    em = plane('rain_emitter', (2 * W + 2, 40), (0, 14, 9), mat=None); em.hide_render = False
    drop = plane('raindrop', (.011, .38), (0, -50, -50), (math.pi / 2, 0, 0))
    m = bpy.data.materials.new('rain'); nt = nodes(m); out = node(nt, 'ShaderNodeOutputMaterial', (400, 0))
    mix = node(nt, 'ShaderNodeMixShader', (200, 0)); tr = node(nt, 'ShaderNodeBsdfTransparent', (0, 100)); e = node(nt, 'ShaderNodeEmission', (0, -100)); e.inputs['Strength'].default_value = 2.0
    e.inputs['Color'].default_value = (.8, .85, 1, 1); mix.inputs['Fac'].default_value = .35
    link(nt, tr.outputs[0], mix.inputs[1]); link(nt, e.outputs[0], mix.inputs[2]); link(nt, mix.outputs[0], out.inputs[0]); drop.data.materials.append(m)
    drop.visible_shadow = False
    ps = em.modifiers.new('rain', 'PARTICLE_SYSTEM').particle_system; st = ps.settings
    st.count = n; st.frame_start = -60; st.frame_end = 2400; st.lifetime = 30; st.emit_from = 'FACE'; st.normal_factor = 0
    st.object_align_factor = (0, 0, -9.0); st.effector_weights.gravity = 0; st.render_type = 'OBJECT'; st.instance_object = drop
    st.particle_size = 1.0; st.size_random = .4; st.use_rotations = True; st.rotation_mode = 'VEL'; st.factor_random = .2
    em.show_instancer_for_render = False; ps.seed = 3
    return em

def build_lights():
    # cold moonlight from above to separate silhouettes, and a blue spill from the open end of the street
    sun = bpy.data.lights.new('moon', 'SUN'); sun.energy = .06; sun.color = (.55, .65, 1.0); sun.angle = .05
    so = bpy.data.objects.new('moon', sun); so.rotation_euler = (math.radians(35), math.radians(-25), math.radians(20)); bpy.context.scene.collection.objects.link(so)
    blue = bpy.data.lights.new('blue_window', 'AREA'); blue.energy = 120; blue.color = (.25, .45, 1.0); blue.size = 1.4
    bo = bpy.data.objects.new('blue_window', blue); bo.location = (W - .4, 4.6, 4.8); bo.rotation_euler = (0, math.radians(-70), 0); bpy.context.scene.collection.objects.link(bo)
    for y in (2, 16, 30, 44): street_lamp(y)

def render_settings(s, res=(720, 1280), samples=64):
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 4; c.volume_bounces = 0; c.transparent_max_bounces = 8
    c.caustics_reflective = False; c.caustics_refractive = False; c.volume_step_rate = 4; c.volume_max_steps = 64; c.sample_clamp_indirect = 4
    c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = 2.0
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    s.view_layers[0].use_pass_mist = True; s.use_nodes = True; nt = s.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); comp = nt.nodes.new('CompositorNodeComposite')
    fog = nt.nodes.new('CompositorNodeMixRGB'); fog.inputs[2].default_value = (.035, .04, .05, 1)
    mul = nt.nodes.new('CompositorNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .75; nt.links.new(rl.outputs['Mist'], mul.inputs[0]); nt.links.new(mul.outputs[0], fog.inputs[0])
    nt.links.new(rl.outputs['Image'], fog.inputs[1])
    gl = nt.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.threshold = .6; gl.size = 8
    try: gl.mix = .1
    except Exception: pass
    nt.links.new(fog.outputs[0], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], comp.inputs['Image'])

# ---------------------------------------------------------------- the character
HEIGHT = 1.68
WALK_SPEED = .71           # m/s when the walk cycle plays at rate 1 (measured from foot contacts)
WALK_PERIOD = 45           # frames per full cycle (two steps) at rate 1
HAND = ('Hand', 'Thumb', 'Index', 'Mid', 'Ring', 'Pinky')
FOOT = ('Foot', 'Toe')

def load_woman(tag):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{A}/woman.glb')
    new = [o for o in bpy.data.objects if o not in before]
    col = bpy.data.collections.new('WOMAN_' + tag); bpy.context.scene.collection.children.link(col)
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
    top = [o for o in new if o.parent is None and o.name.startswith('Sketchfab_model')][0]
    for o in new:
        if o.parent is None and o is not top: o.parent = top
    top.scale = (1.936 * HEIGHT / 3.26,) * 3
    ctrl = bpy.data.objects.new(f'{tag}_ctrl', None); col.objects.link(ctrl); top.parent = ctrl
    arm = [o for o in new if o.type == 'ARMATURE' and len(o.data.bones) > 50][0]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        if o.name.startswith('Icosphere'): o.hide_render = True; o.hide_viewport = True
    mat = lambda o: o.data.materials[0].name.split('.')[0] if o.data.materials else ''
    face = [o for o in meshes if mat(o) in ('Std_Skin_Head', 'Std_Eyelash')]
    W = dict(tag=tag, col=col, ctrl=ctrl, top=top, arm=arm, meshes=meshes, face=face, src=arm.animation_data.action)
    dress(W)
    return W

def cloth_mat(name, col, rough, coat=0., noise=0.):
    m = bpy.data.materials.new(name); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (400, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (100, 0)); link(nt, bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Coat Weight'].default_value = coat; bs.inputs['Coat Roughness'].default_value = .15
    if noise:
        tc = node(nt, 'ShaderNodeTexCoord', (-600, 0)); nz = node(nt, 'ShaderNodeTexNoise', (-400, 0)); nz.inputs['Scale'].default_value = 180; nz.inputs['Detail'].default_value = 4
        link(nt, tc.outputs['Object'], nz.inputs['Vector']); cr = node(nt, 'ShaderNodeValToRGB', (-200, 0))
        cr.color_ramp.elements[0].color = (*[c * (1 - noise) for c in col], 1); cr.color_ramp.elements[1].color = (*col, 1)
        link(nt, nz.outputs['Fac'], cr.inputs['Fac']); link(nt, cr.outputs['Color'], bs.inputs['Base Color'])
        bp = node(nt, 'ShaderNodeBump', (-100, -250)); bp.inputs['Strength'].default_value = .25; link(nt, nz.outputs['Fac'], bp.inputs['Height']); link(nt, bp.outputs[0], bs.inputs['Normal'])
    else: bs.inputs['Base Color'].default_value = (*col, 1)
    return m

def rows_of(me, step=2.0):
    """per height bin: (ymin, ymax, |x|max) of a mesh in its local cm space"""
    R = {}
    for v in me.vertices:
        k = int(v.co.z // step); a = R.get(k, [1e9, -1e9, 0.]); a[0] = min(a[0], v.co.y); a[1] = max(a[1], v.co.y); a[2] = max(a[2], abs(v.co.x)); R[k] = a
    return R

def coat_tube(body, leg, name, mat, off=3.4):
    """a long rain coat as one smooth procedural tube (chest to mid-thigh): no body detail can show through.
    Upper rings take their skin weights from the nearest body vertices, the hem follows the pelvis and a little of each thigh."""
    from mathutils import kdtree
    R = rows_of(body.data); RL = rows_of(leg.data); st = 2.0
    def rowB(z): return R.get(int(z // st)) or R[min(R, key=lambda k: abs(k - z / st))]
    bust = min(R[k][0] for k in R if 108 / st <= k <= 130 / st); back = max(R[k][1] for k in R if 76 / st <= k <= 125 / st)
    def prof(z):
        if z >= 76:
            ymin, ymax, xw = rowB(z)
            if z < 120: ymin += (bust - ymin) * .75
            if z < 125: ymax += (back - ymax) * .8
            return ymin, ymax, xw
        ks = [k for k in RL if abs(k * st - z) <= 3]
        a = (min(RL[k][0] for k in ks), max(RL[k][1] for k in ks), max(RL[k][2] for k in ks)) if ks else (-12, 12, 18)
        g = (76 - z) * .08
        return min(a[0], bust * .97) - g, max(a[1], back * .97) + g * .6, max(a[2], 16.5) + g
    zs = list(range(64, 131, 3)) + [131]
    P = [prof(z) for z in zs]
    def sm(i, k):  # smooth the profile along the height
        w = [P[j][k] for j in range(max(0, i - 2), min(len(P), i + 3))]; return sum(w) / len(w)
    seg = 40; verts = []
    for i, z in enumerate(zs):
        fy, by, ax = sm(i, 0) - off, sm(i, 1) + off, sm(i, 2) + off
        if z > 124: ax *= 1 - (z - 124) * .012  # round in toward the shoulders
        for j in range(seg):
            a = 2 * math.pi * j / seg; c, sn = math.cos(a), math.sin(a)
            sx = math.copysign(abs(sn) ** .8, sn); cy = math.copysign(abs(c) ** .8, c)
            verts.append((ax * sx, fy * cy if c > 0 else -by * cy, z))
    faces = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(zs) - 1) for j in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    for c in body.users_collection: c.objects.link(o)
    o.parent = body.parent; o.matrix_parent_inverse = body.matrix_parent_inverse.copy(); o.matrix_basis = body.matrix_basis.copy()
    # weights
    gn = {g.index: g.name for g in body.vertex_groups}
    kd = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd.insert(v.co, v.index)
    kd.balance()
    G = {}
    def grp(n):
        if 'Breast' in n: n = 'CC_Base_Spine02_035'
        if n not in G: G[n] = o.vertex_groups.new(name=n)
        return G[n]
    for idx, co in enumerate(verts):
        z = co[2]
        if z >= 76:
            acc = {}
            for (p, vi, d) in kd.find_n(co, 8):
                wt = 1 / (d + .5)
                for e in body.data.vertices[vi].groups:
                    acc[gn[e.group]] = acc.get(gn[e.group], 0) + e.weight * wt
            tot = sum(acc.values()) or 1
            for n, w in acc.items():
                if w / tot > .01: grp(n).add([idx], w / tot, 'ADD')
        else:
            f = min(1, (76 - z) / 12) * (.25 + .25 * (co[1] < 0)) * min(1, abs(co[0]) / 8)
            side = 'L' if co[0] > 0 else 'R'
            grp('CC_Base_Pelvis_03').add([idx], 1 - f, 'REPLACE')
            if f > 0: grp('CC_Base_L_Thigh_04' if side == 'L' else 'CC_Base_R_Thigh_018').add([idx], f, 'REPLACE')
    me.materials.append(mat)
    am = [m for m in body.modifiers if m.type == 'ARMATURE'][0]
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = am.object
    so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = .8; so.offset = -1
    return o

def clothing_piece(src, name, mat, offset, keep, shape=None):
    """copy a skin mesh, keep vertices where keep(weights, co) is true, push it out along the normals; it stays skinned"""
    o = src.copy(); o.data = src.data.copy(); o.name = name
    for c in src.users_collection: c.objects.link(o)
    if o.data.shape_keys:
        o.active_shape_key_index = 0; o.shape_key_clear()
    gn = {g.index: g.name for g in o.vertex_groups}
    bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active
    kill = [v for v in bm.verts if not keep({gn[k]: w for k, w in v[dl].items()}, v.co)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    if shape:
        shape(bm, src); bm.normal_update()
        for v in bm.verts: v.co += v.normal * offset  # push out in rest pose, after the drape
    bm.to_mesh(o.data); bm.free()
    if shape:  # breast bones would bend the flat sheet back into anatomy: give their weight to the chest
        sp = o.vertex_groups.get('CC_Base_Spine02_035')
        for g in [g for g in o.vertex_groups if 'Breast' in g.name]:
            for v in o.data.vertices:
                for e in v.groups:
                    if e.group == g.index and e.weight > 0: sp.add([v.index], e.weight, 'ADD')
            o.vertex_groups.remove(g)
    for an in ('custom_normal',):  # the body's baked normals would still shade the anatomy
        if an in o.data.attributes: o.data.attributes.remove(o.data.attributes[an])
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    if not shape:
        d = o.modifiers.new('push', 'DISPLACE'); d.strength = offset; d.mid_level = 0; d.direction = 'NORMAL'
        o.modifiers.move(o.modifiers.find('push'), 0)
        sm = o.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); sm.factor = .5; sm.iterations = 3
    return o

def dress(Wm):
    """rain jacket, jeans and boots built from the body itself (no extra assets); hide the T-shirt and shorts"""
    mats = {m: o for o in Wm['meshes'] for m in [o.data.materials[0].name.split('.')[0] if o.data.materials else '']}
    J = MAT.get('jacket') or cloth_mat('jacket', (.075, .08, .055), .62, coat=.12, noise=.35); MAT['jacket'] = J
    N = MAT.get('jeans') or cloth_mat('jeans', (.035, .05, .095), .8, noise=.5); MAT['jeans'] = N
    B = MAT.get('boots') or cloth_mat('boots', (.012, .01, .01), .28, coat=.4); MAT['boots'] = B
    isin = lambda ws, keys: sum(w for g, w in ws.items() if any(k in g for k in keys)) > .35
    body, armm, leg = mats['Std_Skin_Body'], mats['Std_Skin_Arm'], mats['Std_Skin_Leg']
    Wm['clothes'] = [
        coat_tube(body, leg, f"{Wm['tag']}_coat", J),
        clothing_piece(body, f"{Wm['tag']}_jacket", J, 3.0, lambda ws, co: co.z > 127.0),
        clothing_piece(body, f"{Wm['tag']}_jeans_top", N, 1.2, lambda ws, co: co.z < 93.0),
        clothing_piece(armm, f"{Wm['tag']}_sleeves", J, 2.6, lambda ws, co: not isin(ws, HAND)),
        clothing_piece(leg, f"{Wm['tag']}_jeans", N, 1.1, lambda ws, co: not isin(ws, FOOT) and co.z > 9.0),
        clothing_piece(leg, f"{Wm['tag']}_boots", B, 1.6, lambda ws, co: isin(ws, FOOT) or co.z <= 10.0),
    ]
    # the skin under the coat is masked out, so it can never poke through
    vg = body.vertex_groups.new(name='under_coat'); vg.add([v.index for v in body.data.vertices if v.co.z < 127.0], 1.0, 'REPLACE')
    mk = body.modifiers.new('under_coat', 'MASK'); mk.vertex_group = 'under_coat'; mk.invert_vertex_group = True
    vl = leg.vertex_groups.new(name='under_coat'); vl.add([v.index for v in leg.data.vertices if v.co.z > 62.0], 1.0, 'REPLACE')
    ml = leg.modifiers.new('under_coat', 'MASK'); ml.vertex_group = 'under_coat'; ml.invert_vertex_group = True
    for o in Wm['meshes']:
        if o.data.materials and o.data.materials[0].name.split('.')[0] in ('Shirt', 'Trim', 'Trim_Arms', 'Trim_Neck', 'Trim_Hip', 'Pants', 'Waistband', 'Std_Nails'):
            o.hide_render = True; o.hide_viewport = True
    # wet hair and skin: a little more sheen
    for o in Wm['meshes']:
        for m in o.data.materials:
            if m and m.name.startswith('Std_Skin') and m.use_nodes:
                b = m.node_tree.nodes.get('Principled BSDF')
                if b: b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .3

def set_visibility(Wm, camera=True, glossy=True, shadow=True):
    for o in Wm['meshes'] + Wm.get('clothes', []):
        o.visible_camera = camera; o.visible_glossy = glossy; o.visible_shadow = shadow; o.visible_diffuse = camera; o.visible_transmission = glossy

# ----- baking animation: everything is computed per frame in python and written as keyframes
def channelbag(idb, name):
    from bpy_extras import anim_utils
    act = bpy.data.actions.new(name); idb.animation_data_create(); idb.animation_data.action = act
    slot = act.slots.new(id_type=idb.id_type, name=idb.name); idb.animation_data.action_slot = slot
    layer = act.layers.new('L'); strip = layer.strips.new(type='KEYFRAME'); return strip.channelbag(slot, ensure=True)

def write_fc(cb, path, index, frames, values, group=None):
    fc = cb.fcurves.new(path, index=index)
    fc.keyframe_points.add(len(frames)); co = [0.0] * (2 * len(frames))
    co[0::2] = frames; co[1::2] = values; fc.keyframe_points.foreach_set('co', co)
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    fc.update(); return fc

def src_curves(Wm):
    from bpy_extras import anim_utils
    a = Wm['src']; slot = Wm['arm'].animation_data.action_slot
    try: cb = anim_utils.action_get_channelbag_for_slot(a, slot); fcs = list(cb.fcurves)
    except Exception: fcs = list(a.fcurves)
    return {(f.data_path, f.array_index): f for f in fcs}

def bone(Wm, key):
    return [b.name for b in Wm['arm'].pose.bones if key in b.name][0]

def bake_body(Wm, frames, phase, tweaks):
    """phase[f]: frame in the source walk cycle; tweaks[f]: {bone_key: Quaternion} extra local rotations (multiplied on)"""
    from mathutils import Quaternion
    src = src_curves(Wm); arm = Wm['arm']
    cb = channelbag(arm, f"bake_{Wm['tag']}")
    names = {k: bone(Wm, k) for t in tweaks for k in t}
    paths = sorted(set(p for p, i in src))
    for p in paths:
        bn = p.split('"')[1]; n = 4 if p.endswith('rotation_quaternion') else 3
        cols = [[src[(p, i)].evaluate(phase[j]) if (p, i) in src else (1.0 if (n == 4 and i == 0) else (1.0 if p.endswith('scale') else 0.0)) for j in range(len(frames))] for i in range(n)]
        if p.endswith('rotation_quaternion'):
            for j in range(len(frames)):
                extra = [q for k, q in tweaks[j].items() if names[k] == bn]
                if extra:
                    q = Quaternion((cols[0][j], cols[1][j], cols[2][j], cols[3][j]))
                    for e in extra: q = q @ e
                    for i in range(4): cols[i][j] = q[i]
        for i in range(n): write_fc(cb, p, i, frames, cols[i], bn)
    arm.animation_data.action_extrapolation = 'HOLD'

def bake_face(Wm, frames, expr):
    """expr[f]: {shape key name: value}"""
    names = sorted(set(k for e in expr for k in e))
    for o in Wm['face']:
        key = o.data.shape_keys
        if not key: continue
        for kb in key.key_blocks: kb.slider_max = 2.5
        cb = channelbag(key, f"face_{Wm['tag']}_{o.name}")
        for n in names:
            if n in key.key_blocks: write_fc(cb, f'key_blocks["{n}"].value', 0, frames, [e.get(n, 0.0) for e in expr])

def bake_object(o, frames, locs=None, rots=None, extra=None):
    cb = channelbag(o, f'anim_{o.name}')
    if locs:
        for i in range(3): write_fc(cb, 'location', i, frames, [l[i] for l in locs])
    if rots:
        o.rotation_mode = 'XYZ'
        for i in range(3): write_fc(cb, 'rotation_euler', i, frames, [r[i] for r in rots])
    for path, idx, vals in (extra or []): write_fc(cb, path, idx, frames, vals)
    return cb

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else D + '/film.blend'
    s = reset(); make_materials(); build_street(); build_shop(); build_windows(); build_props(); build_world(); build_lights(); build_rain(); render_settings(s)
    puddle('P1', .5, 12.0, 1.1, 1); puddle('P2', .2, -2.0, 1.3, 2)
    bpy.ops.wm.save_as_mainfile(filepath=out)
