# THE GATE — scene library: floating island village at night, blocky (Roblox-style) characters, VFX objects.
# shots.py execs this file, builds the scene and drives everything per frame.
import bpy, bmesh, math, random, os
from mathutils import Vector, Euler, Matrix, Quaternion
D = os.path.dirname(os.path.abspath(__file__)); A = D + '/assets'
FPS = 30
R = random.Random(11)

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
    if coord is not None: link(nt, coord, n.inputs['Vector'])
    return n

def pbr(name, tex, tile, tint=(1, 1, 1), rough_mul=1.0, bump=.5, box_blend=.25, sat=1.0):
    """Poly Haven texture set, box-projected in object space (no UVs needed); tile = metres per repeat"""
    m = bpy.data.materials.new(name); nt = nodes(m); T = f'{A}/tex/{tex}'
    out = node(nt, 'ShaderNodeOutputMaterial', (700, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (400, 0)); link(nt, bs.outputs[0], out.inputs[0])
    tc = node(nt, 'ShaderNodeTexCoord', (-1200, 0)); mp = node(nt, 'ShaderNodeMapping', (-1000, 0)); mp.inputs['Scale'].default_value = (1 / tile,) * 3
    link(nt, tc.outputs['Object'], mp.inputs[0]); uv = mp.outputs[0]
    ims = []
    for f, nc, y in (('diff', False, 300), ('rough', True, 0), ('nor', True, -300)):
        n = img(nt, f'{T}/{f}.jpg', uv, nc, (-600, y)); n.projection = 'BOX'; n.projection_blend = box_blend; ims.append(n)
    hsv = node(nt, 'ShaderNodeHueSaturation', (-250, 300)); hsv.inputs['Saturation'].default_value = sat
    link(nt, ims[0].outputs[0], hsv.inputs['Color'])
    mul = node(nt, 'ShaderNodeMix', (0, 300), data_type='RGBA', blend_type='MULTIPLY'); mul.inputs['Factor'].default_value = 1
    link(nt, hsv.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1); link(nt, mul.outputs[2], bs.inputs['Base Color'])
    rm = node(nt, 'ShaderNodeMath', (0, 0), operation='MULTIPLY'); rm.inputs[1].default_value = rough_mul
    link(nt, ims[1].outputs[0], rm.inputs[0]); link(nt, rm.outputs[0], bs.inputs['Roughness'])
    nm = node(nt, 'ShaderNodeNormalMap', (0, -300)); nm.inputs['Strength'].default_value = bump
    link(nt, ims[2].outputs[0], nm.inputs['Color']); link(nt, nm.outputs[0], bs.inputs['Normal'])
    return m

def plastic(name, col, rough=.42, metal=0., emit=None, estr=0., coat=.15, noise=.06):
    """smooth Roblox plastic with a faint surface noise so it doesn't look like flat CG"""
    m = bpy.data.materials.new(name); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (500, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (200, 0)); link(nt, bs.outputs[0], out.inputs[0])
    bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    bs.inputs['Coat Weight'].default_value = coat; bs.inputs['Coat Roughness'].default_value = .25
    if emit: bs.inputs['Emission Color'].default_value = (*emit, 1); bs.inputs['Emission Strength'].default_value = estr
    if noise:
        nz = node(nt, 'ShaderNodeTexNoise', (-400, -200)); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 4
        bp = node(nt, 'ShaderNodeBump', (-100, -200)); bp.inputs['Strength'].default_value = noise; bp.inputs['Distance'].default_value = .01
        link(nt, nz.outputs['Fac'], bp.inputs['Height']); link(nt, bp.outputs[0], bs.inputs['Normal'])
    return m

def emission(name, col, strength):
    m = bpy.data.materials.new(name); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (300, 0)); e = node(nt, 'ShaderNodeEmission', (0, 0))
    e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    link(nt, e.outputs[0], out.inputs[0]); return m

def fade_emission(name, col, strength):
    """emission mixed with transparency; node 'fade' (Mix Shader) factor 0..1 = invisible..full"""
    m = bpy.data.materials.new(name); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (500, 0)); e = node(nt, 'ShaderNodeEmission', (0, 0)); tr = node(nt, 'ShaderNodeBsdfTransparent', (0, 150))
    e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    mx = node(nt, 'ShaderNodeMixShader', (250, 0)); mx.name = 'fade'; mx.inputs[0].default_value = 1
    link(nt, tr.outputs[0], mx.inputs[1]); link(nt, e.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0]); return m

def decal(name, png, glow=0.0):
    m = bpy.data.materials.new(name); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (600, 0)); im = img(nt, png, None, loc=(-400, 0)); im.extension = 'CLIP'
    bs = node(nt, 'ShaderNodeBsdfPrincipled', (0, 0)); bs.inputs['Roughness'].default_value = .5
    link(nt, im.outputs['Color'], bs.inputs['Base Color'])
    if glow: link(nt, im.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = glow
    tr = node(nt, 'ShaderNodeBsdfTransparent', (0, 200)); mx = node(nt, 'ShaderNodeMixShader', (300, 0))
    link(nt, im.outputs['Alpha'], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, bs.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
    return m

# ---------------------------------------------------------------- geometry
COL = None
def put(o):
    (COL or bpy.context.scene.collection).objects.link(o); return o
def mesh_obj(name, verts, faces, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = put(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    if smooth: me.shade_smooth()
    return o
def cube_data(sx, sy, sz, c=(0, 0, 0)):
    v = [(c[0] + x * sx / 2, c[1] + y * sy / 2, c[2] + z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, f
def rbox(name, size, loc=(0, 0, 0), mat=None, parent=None, bev=None, rot=(0, 0, 0), seg=3):
    """rounded box (bevel modifier) — the basic Roblox part"""
    v, f = cube_data(*size); o = mesh_obj(name, v, f, mat)
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    b = min(size) * .18 if bev is None else bev
    if b > 0:
        m = o.modifiers.new('bev', 'BEVEL'); m.width = b; m.segments = seg; m.limit_method = 'NONE'; m.harden_normals = False
        o.data.shade_smooth()
        ws = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); ws.keep_sharp = False
    return o
def wedge(name, w, d, h, loc, mat, parent=None, rot=(0, 0, 0)):
    """triangular prism (roof): ridge along x"""
    v = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, 0, h), (w / 2, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    o = mesh_obj(name, v, f, mat); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o
def cyl(name, r, h, loc, mat, verts=16, parent=None, rot=(0, 0, 0), r2=None):
    r2 = r if r2 is None else r2
    v = [(math.cos(a) * r, math.sin(a) * r, 0) for a in (i / verts * 2 * math.pi for i in range(verts))] + \
        [(math.cos(a) * r2, math.sin(a) * r2, h) for a in (i / verts * 2 * math.pi for i in range(verts))]
    f = [(i, (i + 1) % verts, verts + (i + 1) % verts, verts + i) for i in range(verts)] + [tuple(range(verts))[::-1], tuple(range(verts, 2 * verts))]
    o = mesh_obj(name, v, f, mat); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    for p in o.data.polygons[:verts]: p.use_smooth = True
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    o = put(bpy.data.objects.new(name, None)); o.empty_display_size = .1; o.location = loc
    if parent: o.parent = parent
    o.rotation_mode = 'XYZ'; return o

# ---------------------------------------------------------------- blocky characters
class Char:
    """R15-style rig of empties; every part is a rounded box parented to a joint. Forward = -Y."""
    def __init__(s, tag, sc, skin, shirt, pants, shoes, faces, face_glow=None):
        s.tag = tag; s.sc = sc; s.J = {}; s.faces = {}; s.parts = []
        k = sc; M = lambda n, c, **kw: plastic(f'{tag}_{n}', c, **kw)
        s.mskin, s.mshirt, s.mpants, s.mshoe = M('skin', skin, rough=.5), M('shirt', shirt, rough=.6, coat=0, noise=.25), M('pants', pants, rough=.65, coat=0, noise=.25), M('shoe', shoes, rough=.35)
        s.root = empty(f'{tag}_root')
        J = s.J
        J['hips'] = empty(f'{tag}_hips', (0, 0, 1.08 * k), s.root)
        J['waist'] = empty(f'{tag}_waist', (0, 0, .16 * k), J['hips'])
        J['neck'] = empty(f'{tag}_neck', (0, 0, .66 * k), J['waist'])
        for side, sx in (('L', 1), ('R', -1)):
            J['sh' + side] = empty(f'{tag}_sh{side}', (sx * .62 * k, 0, .56 * k), J['waist'])
            J['el' + side] = empty(f'{tag}_el{side}', (0, 0, -.42 * k), J['sh' + side])
            J['wr' + side] = empty(f'{tag}_wr{side}', (0, 0, -.38 * k), J['el' + side])
            J['hp' + side] = empty(f'{tag}_hp{side}', (sx * .24 * k, 0, -.04 * k), J['hips'])
            J['kn' + side] = empty(f'{tag}_kn{side}', (0, 0, -.46 * k), J['hp' + side])
            J['an' + side] = empty(f'{tag}_an{side}', (0, 0, -.42 * k), J['kn' + side])
        P = s.part
        P('ltorso', (.86, .46, .34), (0, 0, .0), 'hips', s.mpants)
        P('utorso', (.98, .5, .62), (0, 0, .33), 'waist', s.mshirt)
        P('head', (.66, .62, .62), (0, 0, .36), 'neck', s.mskin, bev=.2)
        P('neckp', (.26, .26, .12), (0, 0, .03), 'neck', s.mskin, bev=.03)
        for side, sx in (('L', 1), ('R', -1)):
            P('uarm' + side, (.34, .36, .44), (sx * .04, 0, -.18), 'sh' + side, s.mshirt)
            P('larm' + side, (.3, .32, .38), (sx * .04, 0, -.18), 'el' + side, s.mshirt)
            P('hand' + side, (.28, .3, .22), (sx * .04, 0, -.13), 'wr' + side, s.mskin)
            P('uleg' + side, (.4, .42, .48), (0, 0, -.22), 'hp' + side, s.mpants)
            P('lleg' + side, (.37, .4, .42), (0, 0, -.2), 'kn' + side, s.mpants)
            P('foot' + side, (.4, .54, .2), (0, -.06, -.1), 'an' + side, s.mshoe)
        # faces: one decal plane per expression, toggled per frame
        hd = s.J['neck']
        for fname in faces:
            mat = decal(f'{tag}_face_{fname}', f'{D}/faces/{fname}.png', glow=face_glow if fname == 'evil' else 0)
            v = [(-.27 * k, 0, -.27 * k), (.27 * k, 0, -.27 * k), (.27 * k, 0, .27 * k), (-.27 * k, 0, .27 * k)]
            o = mesh_obj(f'{tag}_face_{fname}', v, [(0, 1, 2, 3)], mat); o.parent = hd; o.location = (0, -.318 * k, .36 * k)
            uvl = o.data.uv_layers.new(); [setattr(uvl.data[i], 'uv', c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
            o.visible_shadow = False
            s.faces[fname] = o
        s.face = None; s.set_face(faces[0])

    def part(s, n, size, loc, joint, mat, bev=None, rot=(0, 0, 0)):
        k = s.sc
        o = rbox(f'{s.tag}_{n}', tuple(x * k for x in size), tuple(x * k for x in loc), mat, s.J[joint], None if bev is None else bev * k, rot)
        s.parts.append(o); return o

    def set_face(s, name):
        if name == s.face: return
        for k, o in s.faces.items(): o.hide_render = (k != name)
        s.face = name

    def hide(s, h):
        for o in s.all_objs(): o.hide_render = h
        if not h:
            for k, o in s.faces.items(): o.hide_render = (k != s.face)
    def all_objs(s):
        out = []
        def rec(o):
            out.append(o)
            for c in o.children: rec(c)
        rec(s.root); return [o for o in out if o.type != 'EMPTY']

    def pose(s, pos, heading, P, hips_z=0.0, scale=1.0):
        """P: joint -> (x, y, z) euler; pos in world, heading 0 = facing -Y"""
        s.root.location = pos; s.root.rotation_euler = (P.get('root', (0, 0, 0))[0], P.get('root', (0, 0, 0))[1], heading)
        s.root.scale = (scale,) * 3
        s.J['hips'].location.z = 1.08 * s.sc + hips_z
        for j, o in s.J.items():
            o.rotation_euler = P.get(j, (0, 0, 0))

def scarf_mat():
    """knitted blue scarf: stripes along the tail (UV v), a fine knit bump"""
    m = bpy.data.materials.new('kai_scarf'); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (700, 0)); bs = node(nt, 'ShaderNodeBsdfPrincipled', (400, 0)); link(nt, bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = .85; bs.inputs['Sheen Weight'].default_value = .6
    uv = node(nt, 'ShaderNodeUVMap', (-900, 0)); sp = node(nt, 'ShaderNodeSeparateXYZ', (-700, 0)); link(nt, uv.outputs[0], sp.inputs[0])
    mu = node(nt, 'ShaderNodeMath', (-500, 0), operation='MULTIPLY'); mu.inputs[1].default_value = 6.0; link(nt, sp.outputs['Y'], mu.inputs[0])
    fr = node(nt, 'ShaderNodeMath', (-300, 0), operation='FRACT'); link(nt, mu.outputs[0], fr.inputs[0])
    gt = node(nt, 'ShaderNodeMath', (-100, 0), operation='GREATER_THAN'); gt.inputs[1].default_value = .8; link(nt, fr.outputs[0], gt.inputs[0])
    mx = node(nt, 'ShaderNodeMix', (150, 0)); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (.07, .22, .58, 1); mx.inputs[7].default_value = (.75, .8, .9, 1)
    link(nt, gt.outputs[0], mx.inputs[0]); link(nt, mx.outputs[2], bs.inputs['Base Color'])
    wv = node(nt, 'ShaderNodeTexWave', (-300, -300)); wv.inputs['Scale'].default_value = 40; wv.inputs['Distortion'].default_value = 2
    tc = node(nt, 'ShaderNodeTexCoord', (-600, -300)); link(nt, tc.outputs['Object'], wv.inputs['Vector'])
    bp = node(nt, 'ShaderNodeBump', (150, -300)); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .01
    link(nt, wv.outputs['Fac'], bp.inputs['Height']); link(nt, bp.outputs[0], bs.inputs['Normal'])
    return m

def kai_build():
    c = Char('kai', .86, skin=(.93, .72, .55), shirt=(.13, .3, .12), pants=(.22, .15, .1), shoes=(.12, .08, .06),
             faces=['neutral', 'blink', 'worried', 'shock', 'scared', 'determined', 'grit', 'yell', 'hurt', 'evil'], face_glow=8)
    k = c.sc; P = c.part
    hair = plastic('kai_hair', (.24, .13, .06), rough=.5, noise=.2)
    leather = plastic('kai_leather', (.32, .18, .08), rough=.45)
    gold = plastic('kai_gold', (.9, .62, .2), rough=.25, metal=1)
    # hair: a cap plus chunky spikes / fringe
    P('hair_cap', (.72, .68, .24), (0, .03, .66), 'neck', hair, bev=.08)
    P('hair_back', (.7, .2, .5), (0, .27, .42), 'neck', hair, bev=.07)
    for i, (x, z, rx, ry) in enumerate([(-.24, .58, .3, -.25), (-.08, .6, .35, 0), (.1, .6, .3, .2), (.25, .57, .25, .35)]):
        P(f'fringe{i}', (.2, .16, .2), (x, -.27, z), 'neck', hair, bev=.05, rot=(rx, ry, 0))
    for i, (x, y, rx, ry) in enumerate([(-.1, .1, -.5, -.2), (.1, .12, -.6, .2), (0, -.12, .3, 0)]):
        P(f'spike{i}', (.18, .18, .26), (x, y, .78), 'neck', hair, bev=.05, rot=(rx, ry, 0))
    # clothes details: tunic hem, belt with buckle, collar, sleeves cuffs, boots, scarf
    P('hem', (.92, .5, .14), (0, 0, -.12), 'hips', c.mshirt)
    P('belt', (.9, .52, .09), (0, 0, .08), 'hips', leather, bev=.02)
    P('buckle', (.16, .04, .1), (0, -.27, .08), 'hips', gold, bev=.01)
    P('pouch', (.18, .12, .16), (.34, -.2, 0), 'hips', leather, bev=.03)
    for side, sx in (('L', 1), ('R', -1)):
        P('cuff' + side, (.33, .35, .08), (sx * .04, 0, -.35), 'el' + side, leather, bev=.02)
        P('boot' + side, (.4, .43, .2), (0, 0, -.32), 'kn' + side, c.mshoe, bev=.04)
        P('pad' + side, (.38, .4, .14), (sx * .03, 0, .02), 'sh' + side, leather, bev=.04)
    # scarf: a knitted, striped wrap (two layers + knot) and two cloth tails rebuilt per frame (shots.scarf_geo)
    sm = scarf_mat()
    P('scarf', (.84, .58, .14), (0, 0, .69), 'waist', sm, bev=.06)
    P('scarf2', (.8, .55, .12), (0, .01, .6), 'waist', sm, bev=.055, rot=(0, .06, 0))
    P('scarf_knot', (.2, .14, .18), (.2, .3, .6), 'waist', sm, bev=.06, rot=(.3, 0, .2))
    c.tails = []
    for i in range(2):
        o = mesh_obj(f'kai_scarf_tail{i}', [], [], sm); o.parent = c.J['waist']
        sd = o.modifiers.new('sd', 'SOLIDIFY'); sd.thickness = .022 * k; sd.offset = 0
        c.tails.append(o); c.parts.append(o)
    # lantern in the left hand (shown only in the opening)
    c.lantern = empty('kai_lantern', (0, -.05 * k, -.22 * k), c.J['wrL'])
    rbox('lant_frame', (.18 * k, .18 * k, .26 * k), (0, 0, -.18 * k), plastic('lant_metal', (.15, .13, .1), metal=1, rough=.4), c.lantern, bev=.02)
    lg = rbox('lant_glass', (.15 * k, .15 * k, .2 * k), (0, 0, -.18 * k), emission('lant_glow', (1, .55, .2), 25), c.lantern, bev=.01)
    lg.scale = (1.06, 1.06, 1)
    l = bpy.data.lights.new('lant_light', 'POINT'); l.energy = 25; l.color = (1, .6, .3); l.shadow_soft_size = .05
    c.lant_light = put(bpy.data.objects.new('lant_light', l)); c.lant_light.parent = c.lantern; c.lant_light.location = (0, -.12 * k, -.18 * k)
    # the glowing sword (in the right hand, hidden until he pulls it from the stone)
    c.sword = empty('kai_sword', (0, 0, -.16 * k), c.J['wrR']); c.sword.rotation_euler = (math.pi / 2, 0, 0)
    sw = sword_build('kai', c.sword, (.25, .6, 1.0), gold, length=1.35 * k)
    c.blade_mat = sw
    return c

def sword_build(tag, parent, glow, metal_mat, length=1.3, width=.13, dark=False):
    """hilt at the parent origin, blade along +Z"""
    steel = plastic(f'{tag}_steel', (.08, .08, .1) if dark else (.75, .8, .88), rough=.18, metal=1, coat=.4)
    edge = bpy.data.materials.new(f'{tag}_edge'); nt = nodes(edge)
    out = node(nt, 'ShaderNodeOutputMaterial', (300, 0)); e = node(nt, 'ShaderNodeEmission', (0, 0)); e.name = 'em'
    e.inputs['Color'].default_value = (*glow, 1); e.inputs['Strength'].default_value = 6; link(nt, e.outputs[0], out.inputs[0])
    rbox(f'{tag}_grip', (.06, .06, .3), (0, 0, -.12), plastic(f'{tag}_wrap', (.15, .07, .04), rough=.8), parent, bev=.015)
    rbox(f'{tag}_pommel', (.11, .11, .09), (0, 0, -.29), metal_mat, parent, bev=.03)
    rbox(f'{tag}_guard', (.42, .1, .07), (0, 0, .05), metal_mat, parent, bev=.025)
    rbox(f'{tag}_blade', (width, .035, length), (0, 0, .08 + length / 2), steel, parent, bev=.012)
    rbox(f'{tag}_glowline', (width * .35, .045, length * .9), (0, 0, .1 + length * .47), edge, parent, bev=.008)
    tip = mesh_obj(f'{tag}_tip', [(-width / 2, -.017, 0), (width / 2, -.017, 0), (0, 0, width * 1.1), (-width / 2, .017, 0), (width / 2, .017, 0)],
                   [(0, 1, 2), (4, 3, 2), (0, 2, 3), (1, 4, 2), (0, 3, 4, 1)], steel)
    tip.parent = parent; tip.location = (0, 0, .08 + length)
    return edge

def knight_build(tag='knight', sc=1.22, faces=('old_tired', 'old_pain', 'old_smile')):
    c = Char(tag, sc, skin=(.86, .66, .5), shirt=(.06, .06, .07), pants=(.05, .05, .06), shoes=(.05, .05, .06),
             faces=list(faces))
    k = c.sc; P = c.part
    armor = plastic(f'{tag}_armor', (.09, .09, .1), rough=.3, metal=1, coat=.5, noise=.12)
    trim = plastic(f'{tag}_trim', (.35, .12, .1), rough=.3, metal=1)
    rune = emission(f'{tag}_rune', (1, .12, .05), 8)
    cape = plastic(f'{tag}_cape', (.25, .02, .03), rough=.8, coat=0, noise=.3)
    for n in ('utorso', 'ltorso'): pass
    P('chest', (1.06, .58, .5), (0, -.01, .4), 'waist', armor, bev=.08)
    P('chest_rune', (.07, .04, .34), (-.1, -.3, .42), 'waist', rune, bev=.01, rot=(0, .5, 0))
    P('chest_rune2', (.07, .04, .34), (.1, -.3, .42), 'waist', rune, bev=.01, rot=(0, -.5, 0))
    P('chest_rune3', (.06, .04, .14), (0, -.3, .27), 'waist', rune, bev=.01)
    P('skirt', (.94, .54, .3), (0, 0, -.12), 'hips', armor, bev=.06)
    P('belt', (.98, .58, .1), (0, 0, .1), 'hips', trim, bev=.03)
    for side, sx in (('L', 1), ('R', -1)):
        P('pauld' + side, (.52, .6, .3), (sx * .1, 0, .08), 'sh' + side, armor, bev=.1, rot=(0, sx * .25, 0))
        P('pauld_sp' + side, (.12, .12, .3), (sx * .18, 0, .28), 'sh' + side, trim, bev=.03, rot=(0, sx * .5, 0))
        P('gaunt' + side, (.36, .38, .26), (sx * .04, 0, -.26), 'el' + side, armor, bev=.06)
        P('greave' + side, (.42, .45, .3), (0, -.01, -.26), 'kn' + side, armor, bev=.06)
        P('kneeg' + side, (.3, .2, .2), (0, -.2, 0), 'kn' + side, trim, bev=.05)
    # helmet: separate pieces so it can crack apart for the reveal
    c.helm = []
    hz = .36
    def H(n, size, loc, mat, rot=(0, 0, 0), bev=None):
        o = P(n, size, (loc[0], loc[1], loc[2] + hz), 'neck', mat, bev=bev, rot=rot); c.helm.append(o); return o
    H('helm_top', (.78, .74, .3), (0, 0, .25), armor, bev=.1)
    H('helm_back', (.78, .3, .62), (0, .23, 0), armor, bev=.08)
    H('helm_L', (.18, .62, .62), (.32, -.02, 0), armor, bev=.06)
    H('helm_R', (.18, .62, .62), (-.32, -.02, 0), armor, bev=.06)
    H('visor_up', (.62, .14, .2), (0, -.33, .12), armor, bev=.05)
    H('visor_dn', (.62, .14, .26), (0, -.33, -.16), armor, bev=.05)
    H('slit', (.5, .06, .05), (0, -.37, -.01), emission(f'{tag}_eyes', (1, .05, .02), 30), bev=.01)
    for sx in (1, -1):
        H(f'horn{sx}a', (.14, .14, .3), (sx * .4, 0, .34), trim, rot=(0, sx * .9, 0), bev=.04)
        H(f'horn{sx}b', (.1, .1, .26), (sx * .58, 0, .52), trim, rot=(0, sx * .2, 0), bev=.03)
    c.helm_rest = [(o.location.copy(), o.rotation_euler.copy()) for o in c.helm]
    # grey hair (only seen after the helmet breaks)
    gh = plastic(f'{tag}_hair', (.55, .55, .56), rough=.6, noise=.2)
    c.hair = [P('ohair_cap', (.72, .68, .24), (0, .03, .66), 'neck', gh, bev=.08), P('ohair_back', (.72, .24, .62), (0, .26, .36), 'neck', gh, bev=.07)]
    for i, (x, z) in enumerate([(-.22, .58), (0, .6), (.2, .58)]): c.hair.append(P(f'ofringe{i}', (.22, .14, .22), (x, -.27, z), 'neck', gh, bev=.05, rot=(.35, x, 0)))
    # cape: a strip of hinged panels behind the shoulders
    c.cape = []; j = empty(f'{tag}_cape0', (0, .32 * k, .62 * k), c.J['waist']); c.J['cape0'] = j
    for i in range(5):
        c.cape.append(P(f'cape{i}', (1.0 - i * .04, .05, .34), (0, 0, -.17), f'cape{i}', cape, bev=.02))
        if i < 4: c.J[f'cape{i + 1}'] = empty(f'{tag}_cape{i + 1}', (0, 0, -.34 * k), c.J[f'cape{i}'])
    # the great sword
    c.sword = empty(f'{tag}_sword', (0, 0, -.16 * k), c.J['wrR']); c.sword.rotation_euler = (math.pi / 2, 0, 0)
    c.blade_mat = sword_build(tag, c.sword, (1, .08, .03), trim, length=1.9 * k, width=.22 * k, dark=True)
    return c

# ---------------------------------------------------------------- the island
def island_top(rad=24.0, n=64, rings=14):
    """disc terrain with a slightly rolling surface; the plaza area stays flat"""
    vs, fs = [(0, 0, 0)], []
    for r in range(1, rings + 1):
        rr = rad * r / rings
        for i in range(n):
            a = i / n * 2 * math.pi
            wob = 1 + .07 * math.sin(a * 3 + 1) + .05 * math.sin(a * 7 + 2) if r == rings else 1
            x, y = math.cos(a) * rr * wob, math.sin(a) * rr * wob
            d = math.hypot(x, y); h = 0 if d < 9 else (.35 * math.sin(x * .3) * math.cos(y * .27) + .25) * min(1, (d - 9) / 5)
            if r == rings: h -= .1
            vs.append((x, y, h))
    for i in range(n): fs.append((0, 1 + i, 1 + (i + 1) % n))
    for r in range(1, rings):
        b0, b1 = 1 + (r - 1) * n, 1 + r * n
        for i in range(n): fs.append((b0 + i, b1 + i, b1 + (i + 1) % n, b0 + (i + 1) % n))
    return vs, fs, 1 + (rings - 1) * n, n

def build_island():
    grass = pbr('grass', 'leafy_grass', 2.5, tint=(.45, .75, .4), bump=.4, sat=1.4)
    cliff = pbr('cliff', 'cliff_side', 6, tint=(.6, .55, .55), bump=.8)
    vs, fs, edge0, n = island_top()
    top = mesh_obj('island_top', vs, fs, grass, smooth=True)
    # underside: rings going down and in, noisy, ending in a point
    rv = [Vector(vs[edge0 + i]) for i in range(n)]
    uv, uf = [tuple(v) for v in rv], []
    levels = [(.98, -1.5), (.9, -4), (.76, -7.5), (.58, -11), (.38, -15), (.18, -19), (.05, -22)]
    for li, (f, z) in enumerate(levels):
        for i in range(n):
            p = rv[i]; a = i / n * 2 * math.pi; j = 1 + .12 * math.sin(a * 5 + li * 1.7) + .08 * math.sin(a * 11 + li)
            uv.append((p.x * f * j, p.y * f * j, z + .8 * math.sin(a * 4 + li)))
    for li in range(len(levels)):
        b0, b1 = li * n, (li + 1) * n
        for i in range(n): uf.append((b0 + (i + 1) % n, b1 + (i + 1) % n, b1 + i, b0 + i))
    uv.append((0, 0, -25)); tip = len(uv) - 1; b = len(levels) * n
    for i in range(n): uf.append((b + (i + 1) % n, tip, b + i))
    und = mesh_obj('island_under', uv, uf, cliff, smooth=True)
    dm = und.modifiers.new('sub', 'SUBSURF'); dm.levels = dm.render_levels = 1
    tx = bpy.data.textures.new('rocknz', 'CLOUDS'); tx.noise_scale = 2.5
    ds = und.modifiers.new('disp', 'DISPLACE'); ds.texture = tx; ds.strength = 1.2; ds.texture_coords = 'GLOBAL'
    # blocky boulders around the rim and hanging rocks below
    rock = pbr('rock', 'dark_rock', 3, tint=(.7, .68, .7))
    for i in range(26):
        a = R.uniform(0, 2 * math.pi); d = R.uniform(19, 23.5); s = R.uniform(.6, 1.8)
        rbox(f'boulder{i}', (s, s * R.uniform(.7, 1.2), s * R.uniform(.5, .9)), (math.cos(a) * d, math.sin(a) * d, .1), rock, bev=s * .15,
             rot=(R.uniform(-.2, .2), R.uniform(-.2, .2), R.uniform(0, 3)))
    for i in range(14):
        a = R.uniform(0, 2 * math.pi); d = R.uniform(14, 22); s = R.uniform(1.5, 3.5)
        rbox(f'hang{i}', (s, s, s * 1.6), (math.cos(a) * d, math.sin(a) * d, -3 - R.uniform(0, 4)), rock, bev=s * .12, rot=(R.uniform(-.4, .4), R.uniform(-.4, .4), R.uniform(0, 3)))
    # plaza: cobblestone disc and a ring of low stones
    cob = pbr('cobble', 'cobblestone_floor_04', 2.2, tint=(.8, .8, .82), bump=.7)
    cyl('plaza', 8.5, .06, (0, 0, -.02), cob, verts=48)
    return grass, rock, cob

def house(name, loc, rot, w=5, d=4.5, h=3.6, roof_h=2.2, mats=None):
    plaster, wood, roof, win = mats[:4]
    g = empty(name, loc); g.rotation_euler = (0, 0, rot)
    rbox(name + '_base', (w + .3, d + .3, .5), (0, 0, .25), mats[4], g, bev=.06)
    rbox(name + '_walls', (w, d, h), (0, 0, .5 + h / 2), plaster, g, bev=.04)
    # timber frame
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2): rbox(name + '_post', (.24, .24, h + .1), (x, y, .5 + h / 2), wood, g, bev=.04)
    for y in (-d / 2, d / 2):
        rbox(name + '_beam', (w + .2, .22, .24), (0, y, .5 + h), wood, g, bev=.04)
        rbox(name + '_beam2', (w + .1, .2, .2), (0, y, .5 + h * .5), wood, g, bev=.04)
    for x in (-w / 4, w / 4): rbox(name + '_brace', (.18, .18, h * .55), (x, -d / 2 - .02, .5 + h * .75), wood, g, bev=.03, rot=(0, .6 if x < 0 else -.6, 0))
    o = wedge(name + '_roof', w + 1.0, d + 1.2, roof_h, (0, 0, .5 + h + .05), roof, g)
    o.modifiers.new('sol', 'SOLIDIFY').thickness = .25
    wedge(name + '_gable', w - .05, d - .05, roof_h - .15, (0, 0, .5 + h), plaster, g)
    # door and lit windows (warm)
    rbox(name + '_door', (1.1, .12, 2.0), (0, -d / 2 - .03, 1.5), wood, g, bev=.05)
    for x in (-w / 2 + 1.0, w / 2 - 1.0):
        rbox(name + '_win', (.9, .1, .9), (x, -d / 2 - .02, .5 + h * .62), win, g, bev=.03)
        rbox(name + '_winf', (1.1, .14, .12), (x, -d / 2 - .04, .5 + h * .62 - .5), wood, g, bev=.03)
        rbox(name + '_winx', (.08, .13, .9), (x, -d / 2 - .04, .5 + h * .62), wood, g, bev=.0)
    rbox(name + '_chim', (.6, .6, 1.6), (w * .28, d * .15, .5 + h + roof_h * .7), mats[4], g, bev=.05)
    l = bpy.data.lights.new(name + '_inl', 'POINT'); l.energy = 60; l.color = (1, .55, .25); l.shadow_soft_size = .4
    li = put(bpy.data.objects.new(name + '_inl', l)); li.parent = g; li.location = (0, -d / 2 - .8, .5 + h * .6)
    return g

def tree(name, loc, s=1.0, leaf=None, bark=None):
    g = empty(name, loc)
    rbox(name + '_trunk', (.5 * s, .5 * s, 2.6 * s), (0, 0, 1.3 * s), bark, g, bev=.08 * s)
    for i, (x, y, z, k) in enumerate([(0, 0, 3.1, 2.4), (.8, .3, 2.7, 1.6), (-.7, -.4, 2.8, 1.7), (.1, -.7, 3.7, 1.5), (-.2, .6, 3.8, 1.4)]):
        rbox(name + f'_leaf{i}', (k * s, k * s, k * .85 * s), (x * s, y * s, z * s), leaf, g, bev=.25 * s, rot=(0, 0, R.uniform(0, 1.5)))
    return g

def lantern_post(name, loc, wood, metal, glow):
    g = empty(name, loc)
    rbox(name + '_pole', (.18, .18, 3.0), (0, 0, 1.5), wood, g, bev=.03)
    rbox(name + '_arm', (.8, .14, .14), (.3, 0, 2.9), wood, g, bev=.03)
    hang = empty(name + '_hang', (.62, 0, 2.82), g)
    rbox(name + '_cage', (.34, .34, .46), (0, 0, -.28), metal, hang, bev=.04)
    rbox(name + '_glass', (.27, .27, .36), (0, 0, -.28), glow, hang, bev=.02).scale = (1.12, 1.12, 1)
    l = bpy.data.lights.new(name + '_l', 'POINT'); l.energy = 90; l.color = (1, .62, .3); l.shadow_soft_size = .15
    li = put(bpy.data.objects.new(name + '_l', l)); li.parent = hang; li.location = (0, 0, -.3)
    return g, hang, li

def crate(name, loc, s, wood, rot=0):
    return rbox(name, (s, s, s), (loc[0], loc[1], s / 2 + loc[2]), wood, bev=s * .1, rot=(0, 0, rot))

def build_village():
    plaster = pbr('plaster', 'plastered_wall_04', 3, tint=(.95, .88, .75))
    wood = pbr('wood', 'brown_planks_05', 1.5, tint=(.75, .6, .5))
    roof = pbr('roof', 'clay_roof_tiles_02', 2.5, tint=(.75, .45, .4), bump=.8)
    win = emission('window', (1, .58, .26), 4)
    stone = pbr('stone', 'castle_wall_slates', 2.0, tint=(.75, .75, .78))
    M = (plaster, wood, roof, win, stone)
    houses = []
    for i, (a, d, rot_off, w) in enumerate([(-2.3, 13, 0, 5.2), (-1.4, 14, 0, 4.6), (-.5, 13.5, 0, 5.0), (.45, 14, 0, 4.4), (2.6, 13, 0, 5.0), (3.5, 14.5, 0, 4.8)]):
        p = (math.cos(a) * d, math.sin(a) * d, 0)
        houses.append(house(f'house{i}', p, a + math.pi / 2, w=w, mats=M))
    leaf = plastic('leaf', (.13, .32, .1), rough=.7, coat=0, noise=.4)
    bark = pbr('bark', 'brown_planks_05', 1.0, tint=(.5, .35, .25))
    for i, (x, y, s) in enumerate([(-15, 7, 1.1), (-17, -4, 1.3), (12, -12, 1.2), (16, 4, 1.0), (-9, -16, 1.2), (7, 17, .9), (-6, 18, 1.1), (18, -6, 1.2)]):
        tree(f'tree{i}', (x, y, 0), s, leaf, bark)
    metal = plastic('iron', (.12, .11, .1), metal=1, rough=.45)
    glow = emission('lamp_glow', (1, .6, .25), 30)
    lamps = [lantern_post(f'lamp{i}', (math.cos(a) * 8.9, math.sin(a) * 8.9, 0), wood, metal, glow) for i, a in enumerate([.6, 2.0, 3.3, 4.4, 5.6])]
    for g, _, _ in lamps: g.rotation_euler.z = math.atan2(g.location.y, g.location.x) + math.pi
    # props: crates, barrels near the houses (some get blasted by the landing)
    crates = []
    for i, (x, y, s, r) in enumerate([(-5.8, -4.6, .9, .3), (-6.5, -3.6, .7, .9), (-6.1, -4.2, .6, 0), (5.2, -5.5, .8, .5), (6.0, -4.8, .7, 1.2), (4.6, 6.0, .9, .2), (-3.5, 7.0, .8, .7)]):
        crates.append(crate(f'crate{i}', (x, y, 0), s, wood, r))
    crates[2].location.z += .9
    # fence along the cliff edge where Kai stands at the start (north)
    for i in range(9):
        a = math.pi / 2 - .35 + i * .085; d = 20.8
        rbox(f'fence{i}', (.16, .16, 1.0), (math.cos(a) * d, math.sin(a) * d, .5), wood, bev=.03)
        if i < 8:
            a2 = a + .0425; rbox(f'rail{i}', (.12, 1.8, .12), (math.cos(a2) * d, math.sin(a2) * d, .8), wood, bev=.02, rot=(0, 0, a2))
    # altar with the sword stone in the plaza centre
    rbox('altar_step', (3.2, 3.2, .3), (0, 0, .15), stone, bev=.06)
    rbox('altar_step2', (2.3, 2.3, .3), (0, 0, .45), stone, bev=.06)
    rbox('altar_stone', (1.3, 1.1, 1.0), (0, 0, 1.1), pbr('mossy', 'rock_face', 1.2, tint=(.65, .7, .62)), bev=.18)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        rbox(f'pillar{i}', (.5, .5, 2.4), (math.cos(a) * 2.6, math.sin(a) * 2.6, 1.2), stone, bev=.08)
        rbox(f'pcap{i}', (.7, .7, .2), (math.cos(a) * 2.6, math.sin(a) * 2.6, 2.5), stone, bev=.05)
        rbox(f'prune{i}', (.08, .06, 1.2), (math.cos(a) * 2.6 - math.cos(a) * .26, math.sin(a) * 2.6 - math.sin(a) * .26, 1.3), emission(f'prune_m{i}', (.25, .6, 1), 2), bev=.01, rot=(0, 0, a))
    return dict(houses=houses, lamps=lamps, crates=crates, wood=wood, stone=stone)

def build_sky():
    """night HDRI + storm cloud deck (procedural), distant islands and a cloud sea below"""
    w = bpy.context.scene.world = bpy.data.worlds.new('sky'); nt = nodes(w)
    out = node(nt, 'ShaderNodeOutputWorld', (600, 0)); bg = node(nt, 'ShaderNodeBackground', (300, 0)); bg.name = 'bg'
    env = node(nt, 'ShaderNodeTexEnvironment', (-200, 0)); env.image = bpy.data.images.load(f'{A}/hdri/kloppenheim_02_puresky.hdr')
    mul = node(nt, 'ShaderNodeMix', (50, 0), data_type='RGBA', blend_type='MULTIPLY'); mul.inputs['Factor'].default_value = 1; mul.inputs[7].default_value = (.55, .6, 1.0, 1)
    link(nt, env.outputs[0], mul.inputs[6]); link(nt, mul.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .12; link(nt, bg.outputs[0], out.inputs[0])
    # cloud deck
    m = bpy.data.materials.new('clouds'); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (900, 0)); tc = node(nt, 'ShaderNodeTexCoord', (-900, 0))
    mp = node(nt, 'ShaderNodeMapping', (-700, 0)); mp.name = 'drift'; link(nt, tc.outputs['Object'], mp.inputs[0])
    nz = node(nt, 'ShaderNodeTexNoise', (-500, 0)); nz.inputs['Scale'].default_value = .025; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = .62
    nz.noise_dimensions = '4D'; nz.name = 'nz'; link(nt, mp.outputs[0], nz.inputs['Vector'])
    cr = node(nt, 'ShaderNodeValToRGB', (-250, 0)); cr.color_ramp.elements[0].position = .4; cr.color_ramp.elements[1].position = .7
    link(nt, nz.outputs['Fac'], cr.inputs['Fac'])
    em = node(nt, 'ShaderNodeEmission', (300, 100)); em.name = 'cem'; em.inputs['Color'].default_value = (.16, .15, .3, 1); em.inputs['Strength'].default_value = .5
    dif = node(nt, 'ShaderNodeBsdfDiffuse', (300, 250)); dif.inputs['Color'].default_value = (.2, .2, .26, 1)
    ad = node(nt, 'ShaderNodeAddShader', (500, 150)); link(nt, em.outputs[0], ad.inputs[0]); link(nt, dif.outputs[0], ad.inputs[1])
    cm = node(nt, 'ShaderNodeMix', (100, 100), data_type='RGBA'); cm.inputs[6].default_value = (.03, .025, .07, 1); cm.inputs[7].default_value = (.2, .16, .36, 1)
    link(nt, nz.outputs['Fac'], cm.inputs['Factor']); link(nt, cm.outputs[2], em.inputs['Color'])
    tr = node(nt, 'ShaderNodeBsdfTransparent', (500, -100)); mx = node(nt, 'ShaderNodeMixShader', (700, 0))
    link(nt, cr.outputs[0], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, ad.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
    deck = mesh_obj('cloud_deck', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], m); deck.location.z = 55
    deck.visible_shadow = False; deck.visible_diffuse = False; deck.visible_glossy = False
    # cloud sea far below
    m2 = bpy.data.materials.new('cloudsea'); nt = nodes(m2)
    out = node(nt, 'ShaderNodeOutputMaterial', (700, 0)); tc = node(nt, 'ShaderNodeTexCoord', (-700, 0))
    nz = node(nt, 'ShaderNodeTexNoise', (-500, 0)); nz.inputs['Scale'].default_value = .02; nz.inputs['Detail'].default_value = 7; link(nt, tc.outputs['Object'], nz.inputs['Vector'])
    cm = node(nt, 'ShaderNodeMix', (-200, 0), data_type='RGBA'); cm.inputs[6].default_value = (.005, .007, .02, 1); cm.inputs[7].default_value = (.06, .07, .14, 1)
    link(nt, nz.outputs['Fac'], cm.inputs['Factor'])
    em = node(nt, 'ShaderNodeEmission', (200, 0)); em.inputs['Strength'].default_value = .6; link(nt, cm.outputs[2], em.inputs['Color']); link(nt, em.outputs[0], out.inputs[0])
    sea = mesh_obj('cloud_sea', [(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [(0, 1, 2, 3)], m2); sea.location.z = -60
    sea.visible_shadow = False; sea.visible_diffuse = False
    # distant floating islands (silhouettes with a few lights)
    rock = bpy.data.materials['rock']; grass = bpy.data.materials['grass']
    for i, (x, y, z, s) in enumerate([(-90, 120, -5, 9), (110, 90, 10, 12), (60, -150, -15, 14), (-140, -60, 5, 10), (20, 170, 25, 7)]):
        g = empty(f'far{i}', (x, y, z)); g.scale = (s, s, s)
        cyl(f'far{i}_top', 1.0, .25, (0, 0, 0), grass, verts=12, parent=g)
        cyl(f'far{i}_bot', 1.0, 2.2, (0, 0, -2.2), rock, verts=12, parent=g, r2=1.0).scale = (1, 1, 1)
        o = bpy.data.objects[f'far{i}_bot']; o.data.vertices.foreach_set('co', [c for v in o.data.vertices for c in ((v.co.x, v.co.y, v.co.z) if v.co.z > 1 else (v.co.x * .1, v.co.y * .1, v.co.z))])
        for j in range(3):
            rbox(f'far{i}_h{j}', (.3, .3, .3), (R.uniform(-.5, .5), R.uniform(-.5, .5), .4), plastic('farh', (.3, .25, .2)), g, bev=.03)
            rbox(f'far{i}_w{j}', (.06, .06, .06), (R.uniform(-.6, .6), R.uniform(-.6, .6), .45), bpy.data.materials['window'], g, bev=0)
    # moon
    mm = emission('moon', (.75, .82, 1), 6)
    mo = cyl('moon', 7, .1, (-120, 200, 80), mm, verts=32, rot=(math.radians(70), 0, math.radians(-30))); mo.visible_shadow = False
    return w

def build_fx():
    """portal, lightning, particles, shockwaves, lights. Geometry of the dynamic ones is rebuilt per frame."""
    F = {}
    # portal: swirling disc in the sky
    m = bpy.data.materials.new('portal'); nt = nodes(m)
    out = node(nt, 'ShaderNodeOutputMaterial', (1200, 0)); tc = node(nt, 'ShaderNodeTexCoord', (-1400, 0))
    sep = node(nt, 'ShaderNodeSeparateXYZ', (-1200, 0)); link(nt, tc.outputs['Object'], sep.inputs[0])
    ln = node(nt, 'ShaderNodeVectorMath', (-1000, 200), operation='LENGTH'); link(nt, tc.outputs['Object'], ln.inputs[0])
    at = node(nt, 'ShaderNodeMath', (-1000, 0), operation='ARCTAN2'); link(nt, sep.outputs['Y'], at.inputs[0]); link(nt, sep.outputs['X'], at.inputs[1])
    # swirl: angle + k / r - time
    inv = node(nt, 'ShaderNodeMath', (-800, 200), operation='DIVIDE'); inv.inputs[0].default_value = 2.5; link(nt, ln.outputs['Value'], inv.inputs[1])
    tm = node(nt, 'ShaderNodeValue', (-1000, -200)); tm.name = 'time'
    a1 = node(nt, 'ShaderNodeMath', (-600, 100), operation='ADD'); link(nt, at.outputs[0], a1.inputs[0]); link(nt, inv.outputs[0], a1.inputs[1])
    a2 = node(nt, 'ShaderNodeMath', (-450, 100), operation='SUBTRACT'); link(nt, a1.outputs[0], a2.inputs[0]); link(nt, tm.outputs[0], a2.inputs[1])
    cmb = node(nt, 'ShaderNodeCombineXYZ', (-300, 100)); link(nt, a2.outputs[0], cmb.inputs[0]); link(nt, ln.outputs['Value'], cmb.inputs[1])
    sc = node(nt, 'ShaderNodeMapping', (-150, 100)); sc.inputs['Scale'].default_value = (1.2, 1.5, 1); link(nt, cmb.outputs[0], sc.inputs[0])
    nz = node(nt, 'ShaderNodeTexNoise', (0, 100)); nz.inputs['Scale'].default_value = 2.0; nz.inputs['Detail'].default_value = 6; link(nt, sc.outputs[0], nz.inputs['Vector'])
    # radial profile: bright rim, dark core, fade outside; 'open' scales the radius
    op = node(nt, 'ShaderNodeValue', (-1000, -350)); op.name = 'open'
    rr = node(nt, 'ShaderNodeMath', (-800, -300), operation='DIVIDE'); link(nt, ln.outputs['Value'], rr.inputs[0]); link(nt, op.outputs[0], rr.inputs[1])
    prof = node(nt, 'ShaderNodeFloatCurve', (-550, -300)); link(nt, rr.outputs[0], prof.inputs['Value'])
    cu = prof.mapping.curves[0]; cu.points[0].location = (0, .35); cu.points[1].location = (1, 0)
    for x, y in ((.55, .7), (.82, 1.0), (.92, .5)): cu.points.new(x, y)
    prof.mapping.clip_max_x = 3; prof.mapping.update()
    mm = node(nt, 'ShaderNodeMath', (250, -100), operation='MULTIPLY'); link(nt, nz.outputs['Fac'], mm.inputs[0]); link(nt, prof.outputs[0], mm.inputs[1])
    pw = node(nt, 'ShaderNodeMath', (400, -100), operation='POWER'); pw.inputs[1].default_value = 1.6; link(nt, mm.outputs[0], pw.inputs[0])
    ramp = node(nt, 'ShaderNodeValToRGB', (550, 100)); link(nt, pw.outputs[0], ramp.inputs['Fac'])
    els = ramp.color_ramp.elements; els[0].position = 0; els[0].color = (.0, .0, .0, 1); els[1].position = .55; els[1].color = (1, .35, .9, 1)
    e2 = els.new(.25); e2.color = (.35, .02, .5, 1); e3 = els.new(.4); e3.color = (.9, .08, .2, 1)
    em = node(nt, 'ShaderNodeEmission', (800, 100)); link(nt, ramp.outputs[0], em.inputs['Color']); em.name = 'pem'; em.inputs['Strength'].default_value = 12
    al = node(nt, 'ShaderNodeMath', (650, -200), operation='MULTIPLY'); al.inputs[1].default_value = 4; link(nt, prof.outputs[0], al.inputs[0])
    cl = node(nt, 'ShaderNodeClamp', (800, -200)); link(nt, al.outputs[0], cl.inputs[0])
    tr = node(nt, 'ShaderNodeBsdfTransparent', (800, -50)); mx = node(nt, 'ShaderNodeMixShader', (1000, 0))
    link(nt, cl.outputs[0], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, em.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
    n = 64; v = [(0, 0, 0)] + [(math.cos(i / n * 6.283) * 12, math.sin(i / n * 6.283) * 12, 0) for i in range(n)]
    F['portal'] = mesh_obj('portal', v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m)
    F['portal'].location = (0, -2, 30); F['portal'].rotation_euler = (math.radians(-40), 0, 0); F['portal'].visible_shadow = False
    F['portal_mat'] = m
    pl = bpy.data.lights.new('portal_light', 'POINT'); pl.color = (.55, .45, 1.0); pl.shadow_soft_size = 4; pl.energy = 0
    F['portal_light'] = put(bpy.data.objects.new('portal_light', pl)); F['portal_light'].location = (0, -2, 24)
    # dynamic meshes
    F['bolt_mat'] = fade_emission('bolt', (.75, .8, 1), 60)
    F['bolt'] = mesh_obj('bolts', [], [], F['bolt_mat']); F['bolt'].visible_shadow = False
    F['spark_mat'] = emission('spark', (1, .5, .1), 5); F['spark'] = mesh_obj('sparks', [], [], F['spark_mat']); F['spark'].visible_shadow = False
    F['bspark_mat'] = emission('bspark', (.2, .55, 1), 5); F['bspark'] = mesh_obj('bsparks', [], [], F['bspark_mat']); F['bspark'].visible_shadow = False
    F['rspark_mat'] = emission('rspark', (1, .1, .03), 5); F['rspark'] = mesh_obj('rsparks', [], [], F['rspark_mat']); F['rspark'].visible_shadow = False
    F['debris'] = mesh_obj('debris', [], [], bpy.data.materials['stone'])
    dm = bpy.data.materials.new('dust'); nt = nodes(dm)
    out = node(nt, 'ShaderNodeOutputMaterial', (500, 0)); dif = node(nt, 'ShaderNodeBsdfDiffuse', (0, 100)); dif.inputs['Color'].default_value = (.45, .42, .4, 1)
    tr = node(nt, 'ShaderNodeBsdfTransparent', (0, -50)); mx = node(nt, 'ShaderNodeMixShader', (250, 0)); mx.inputs[0].default_value = .2
    link(nt, tr.outputs[0], mx.inputs[1]); link(nt, dif.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
    F['dust'] = mesh_obj('dust', [], [], dm, smooth=True); F['dust'].visible_shadow = False
    sm = bpy.data.materials.new('smoke'); nt = nodes(sm)
    out = node(nt, 'ShaderNodeOutputMaterial', (500, 0)); dif = node(nt, 'ShaderNodeBsdfDiffuse', (0, 100)); dif.inputs['Color'].default_value = (.015, .01, .02, 1)
    em = node(nt, 'ShaderNodeEmission', (0, 250)); em.inputs['Color'].default_value = (.5, .04, .12, 1); em.inputs['Strength'].default_value = .12
    ad = node(nt, 'ShaderNodeAddShader', (150, 150)); link(nt, dif.outputs[0], ad.inputs[0]); link(nt, em.outputs[0], ad.inputs[1])
    tr = node(nt, 'ShaderNodeBsdfTransparent', (0, -50)); mx = node(nt, 'ShaderNodeMixShader', (300, 0)); mx.inputs[0].default_value = .45
    link(nt, tr.outputs[0], mx.inputs[1]); link(nt, ad.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
    F['smoke'] = mesh_obj('smoke', [], [], sm, smooth=True); F['smoke'].visible_shadow = False
    # shockwave rings (emissive tori, scaled per frame)
    for nm, col in (('wave_b', (.4, .75, 1)), ('wave_r', (1, .2, .1)), ('wave_w', (1, .9, .8))):
        mat = fade_emission(nm, col, 20)
        v, f = [], []; N, M_ = 64, 8
        for i in range(N):
            a = i / N * 6.283
            for j in range(M_):
                b = j / M_ * 6.283; r = 1 + .06 * math.cos(b)
                v.append((math.cos(a) * r, math.sin(a) * r, .06 * math.sin(b) * 1.0))
        for i in range(N):
            for j in range(M_): f.append((i * M_ + j, ((i + 1) % N) * M_ + j, ((i + 1) % N) * M_ + (j + 1) % M_, i * M_ + (j + 1) % M_))
        F[nm] = mesh_obj(nm, v, f, mat, smooth=True); F[nm].visible_shadow = False; F[nm].hide_render = True; F[nm + '_mat'] = mat
    # energy column (Kai pulls the sword) and lightning flash light
    F['beam_mat'] = fade_emission('beam', (.3, .6, 1), 5)
    F['beam'] = cyl('beam', .5, 40, (0, 0, 1.6), F['beam_mat'], verts=24); F['beam'].visible_shadow = False; F['beam'].hide_render = True
    fl = bpy.data.lights.new('flash', 'SUN'); fl.color = (.8, .85, 1); fl.angle = .3; fl.energy = 0
    F['flash'] = put(bpy.data.objects.new('flash', fl)); F['flash'].rotation_euler = (math.radians(30), 0, math.radians(20))
    for nm, col in (('glow_b', (.35, .65, 1)), ('glow_r', (1, .15, .05)), ('glow_w', (1, .85, .7))):
        l = bpy.data.lights.new(nm, 'POINT'); l.color = col; l.shadow_soft_size = .3; l.energy = 0
        F[nm] = put(bpy.data.objects.new(nm, l))
    # cracks on the plaza (red glowing lines, revealed per frame)
    F['crack_mat'] = fade_emission('crack', (1, .2, .05), 12)
    F['crack'] = mesh_obj('crack', [], [], F['crack_mat']); F['crack'].visible_shadow = False
    # sword trails: emission ribbons, per-vertex 'fade' attribute = opacity
    for nm, col, st in (('trail_b', (.25, .6, 1.0), 3), ('trail_r', (1, .15, .05), 2)):
        m = bpy.data.materials.new(nm); nt = nodes(m)
        out = node(nt, 'ShaderNodeOutputMaterial', (500, 0)); e = node(nt, 'ShaderNodeEmission', (0, 0)); tr = node(nt, 'ShaderNodeBsdfTransparent', (0, 150))
        e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = st
        at = node(nt, 'ShaderNodeAttribute', (-300, 300)); at.attribute_name = 'fade'
        mx = node(nt, 'ShaderNodeMixShader', (250, 0)); link(nt, at.outputs['Fac'], mx.inputs[0])
        link(nt, tr.outputs[0], mx.inputs[1]); link(nt, e.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
        F[nm] = mesh_obj(nm, [], [], m); F[nm].visible_shadow = False
    return F

def lights():
    m = bpy.data.lights.new('moon_key', 'SUN'); m.energy = .9; m.color = (.5, .6, 1); m.angle = .05
    o = put(bpy.data.objects.new('moon_key', m)); o.rotation_euler = (math.radians(55), 0, math.radians(-150))
    r = bpy.data.lights.new('rim', 'SUN'); r.energy = .5; r.color = (.6, .5, 1); r.angle = .1
    ro = put(bpy.data.objects.new('rim', r)); ro.rotation_euler = (math.radians(70), 0, math.radians(20))
    u = bpy.data.lights.new('under', 'SUN'); u.energy = .35; u.color = (.45, .55, 1); u.angle = .2
    uo = put(bpy.data.objects.new('under', u)); uo.rotation_euler = (math.radians(150), 0, math.radians(35))
    return o

def render_setup(s, w=1080, h=1920):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16; s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2
    s.cycles.transparent_max_bounces = 12; s.cycles.transmission_bounces = 2; s.cycles.volume_bounces = 0
    s.cycles.light_sampling_threshold = .02; s.cycles.use_light_tree = True; s.cycles.blur_glossy = 1.0; s.cycles.sample_clamp_indirect = 8
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 40
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 93
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = .3
    s.render.use_persistent_data = True
