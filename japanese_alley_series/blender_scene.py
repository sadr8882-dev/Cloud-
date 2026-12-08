"""Procedural rainy Japanese back-alley at sunset, for Blender 4.2+ (tested on 4.5 LTS).

  blender -b --python blender_scene.py -- --seed 17 --out ./ep017 [--shot all|stages|A|B]

Outputs in --out:
  stage_1.png .. stage_8.png  build stages: Model, Color, Texture, Materials, Sky, Lights, Air, Rain
  frames_A/####.png           main shot: slow dolly down the alley (intro + finale)
  frames_B/####.png           insert shot: tilt toward crows on the wires against the sky
  stats.json                  scene numbers used by the on-screen captions
  scene.blend                 the generated scene
Then run build_video.sh to assemble the 24 s vertical short.
"""
import argparse
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector


def parse_args():
    av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--seed', type=int, default=17)
    p.add_argument('--out', default='./output')
    p.add_argument('--shot', default='all', choices=['all', 'stages', 'A', 'B', 'none'])
    p.add_argument('--frames-a', type=int, default=204, help='main shot length (204 = 8.5 s)')
    p.add_argument('--frames-b', type=int, default=100, help='crow insert length (100 = 4.2 s)')
    p.add_argument('--samples', type=int, default=16)
    p.add_argument('--res', type=int, default=100, help='%% of 1080x1920 for animation frames')
    p.add_argument('--stage-res', type=int, default=100, help='%% of 1080x1920 for stage stills')
    p.add_argument('--device', default='CPU', choices=['CPU', 'GPU'])
    p.add_argument('--font', default='')
    p.add_argument('--volumetric', action='store_true', help='real volumetric haze (slow)')
    p.add_argument('--still', default='', help='test render, e.g. A:120 or B:50 or S:4 -> test.png')
    return p.parse_args(av)


A = parse_args()
rng = random.Random(A.seed)
OUT = os.path.abspath(A.out)
os.makedirs(OUT, exist_ok=True)

# =============================================================== render setup
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
cy = scene.cycles
cy.device = A.device
cy.samples = A.samples
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.05
cy.use_denoising = True
cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 5
cy.diffuse_bounces = 2
cy.glossy_bounces = 2
cy.transmission_bounces = 2
cy.transparent_max_bounces = 6
cy.volume_bounces = 0
cy.volume_step_rate = 4.0
cy.sample_clamp_indirect = 5.0
cy.blur_glossy = 0.6
scene.render.use_persistent_data = True
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.fps = 24
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.5
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = -0.15

if A.device == 'GPU':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type != 'CPU' for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                break
        except TypeError:
            continue

COLS = ['MODEL', 'WET', 'LIGHTS', 'SKY', 'RAIN', 'MATTE', 'CAMERA']
COL = {}
for n in COLS:
    c = bpy.data.collections.new(n)
    scene.collection.children.link(c)
    COL[n] = c

# =============================================================== materials
# shared "emission dimmer" so early build stages can switch every glow off at once
EMIT = bpy.data.node_groups.new('EMIT', 'ShaderNodeTree')
EMIT.interface.new_socket('Value', in_out='OUTPUT', socket_type='NodeSocketFloat')
_ev = EMIT.nodes.new('ShaderNodeValue')
_go = EMIT.nodes.new('NodeGroupOutput')
EMIT.links.new(_ev.outputs[0], _go.inputs[0])


def set_emit(v):
    _ev.outputs[0].default_value = v


WETG = bpy.data.node_groups.new('WET', 'ShaderNodeTree')
WETG.interface.new_socket('Value', in_out='OUTPUT', socket_type='NodeSocketFloat')
_wv = WETG.nodes.new('ShaderNodeValue')
_wv.outputs[0].default_value = 1.0
WETG.links.new(_wv.outputs[0], WETG.nodes.new('NodeGroupOutput').inputs[0])


def mat(name, color, rough=0.7, metal=0.0, emit=None, strength=0.0, alpha=1.0, noise=0.0, nscale=4.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Alpha'].default_value = alpha
    m.diffuse_color = (*(emit if emit and sum(color) < 0.3 else color), 1)
    if noise:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = nscale
        nz.inputs['Detail'].default_value = 8
        nz.inputs['Roughness'].default_value = 0.6
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*[c * (1 - noise) for c in color], 1)
        ramp.color_ramp.elements[1].color = (*color, 1)
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    if emit:
        bs.inputs['Emission Color'].default_value = (*emit, 1)
        g = nt.nodes.new('ShaderNodeGroup')
        g.node_tree = EMIT
        mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = strength
        nt.links.new(g.outputs[0], mul.inputs[0])
        nt.links.new(mul.outputs[0], bs.inputs['Emission Strength'])
    return m


def asphalt():
    m = bpy.data.materials.new('wet asphalt')
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    m.diffuse_color = (0.09, 0.09, 0.095, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')          # big puddle mask
    nz.inputs['Scale'].default_value = 0.35
    nz.inputs['Detail'].default_value = 7
    nz.inputs['Roughness'].default_value = 0.65
    mask = nt.nodes.new('ShaderNodeValToRGB')
    mask.color_ramp.elements[0].position = 0.44
    mask.color_ramp.elements[1].position = 0.56
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mask.inputs['Fac'])
    gr = nt.nodes.new('ShaderNodeTexNoise')          # grain
    gr.inputs['Scale'].default_value = 45
    gr.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    col = nt.nodes.new('ShaderNodeValToRGB')
    col.color_ramp.elements[0].color = (0.035, 0.035, 0.038, 1)
    col.color_ramp.elements[1].color = (0.12, 0.12, 0.125, 1)
    nt.links.new(gr.outputs['Fac'], col.inputs['Fac'])
    dark = nt.nodes.new('ShaderNodeMix')
    dark.data_type = 'RGBA'
    dark.inputs['B'].default_value = (0.015, 0.015, 0.017, 1)
    nt.links.new(mask.outputs['Color'], dark.inputs['Factor'])
    nt.links.new(col.outputs['Color'], dark.inputs['A'])
    nt.links.new(dark.outputs['Result'], bs.inputs['Base Color'])
    rough = nt.nodes.new('ShaderNodeMapRange')
    rough.inputs['To Min'].default_value = 0.38
    rough.inputs['To Max'].default_value = 0.06
    wg = nt.nodes.new('ShaderNodeGroup')
    wg.node_tree = WETG
    wmul = nt.nodes.new('ShaderNodeMath')
    wmul.operation = 'MULTIPLY'
    nt.links.new(nz.outputs['Fac'], wmul.inputs[0])
    nt.links.new(wg.outputs[0], wmul.inputs[1])
    wmask = nt.nodes.new('ShaderNodeValToRGB')
    wmask.color_ramp.elements[0].position = 0.44
    wmask.color_ramp.elements[1].position = 0.56
    nt.links.new(wmul.outputs[0], wmask.inputs['Fac'])
    nt.links.new(wmask.outputs['Color'], rough.inputs['Value'])
    nt.links.new(rough.outputs['Result'], bs.inputs['Roughness'])
    bump = nt.nodes.new('ShaderNodeBump')
    nt.links.new(gr.outputs['Fac'], bump.inputs['Height'])
    inv = nt.nodes.new('ShaderNodeMath')
    inv.operation = 'MULTIPLY_ADD'
    inv.inputs[1].default_value = -0.12
    inv.inputs[2].default_value = 0.12
    nt.links.new(mask.outputs['Color'], inv.inputs[0])
    nt.links.new(inv.outputs[0], bump.inputs['Strength'])
    nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    return m


def striped(name, c1, c2, scale=6.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'DIAGONAL'
    w.inputs['Scale'].default_value = scale
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.interpolation = 'CONSTANT'
    r.color_ramp.elements[0].color = (*c1, 1)
    r.color_ramp.elements[1].position = 0.5
    r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    nt.links.new(w.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.5
    m.diffuse_color = (*c1, 1)
    return m


M = dict(
    road=asphalt(),
    gutter=mat('concrete gutter', (0.16, 0.16, 0.16), 0.65, noise=0.5, nscale=6),
    curb=mat('curb', (0.24, 0.24, 0.23), 0.5, noise=0.4, nscale=8),
    paint=mat('road paint', (0.42, 0.42, 0.4), 0.45, noise=0.25, nscale=30),
    wall_a=mat('wall plaster', (0.36, 0.34, 0.31), 0.85, noise=0.55, nscale=3),
    wall_b=mat('wall concrete', (0.27, 0.27, 0.27), 0.85, noise=0.55, nscale=3),
    wall_c=mat('wall siding', (0.22, 0.23, 0.25), 0.6, noise=0.45, nscale=12),
    wall_d=mat('wall brown tile', (0.2, 0.14, 0.1), 0.6, noise=0.45, nscale=14),
    roof=mat('roof tile', (0.08, 0.085, 0.09), 0.45, noise=0.5, nscale=25),
    wood=mat('dark wood', (0.1, 0.055, 0.03), 0.6, noise=0.5, nscale=18),
    metal=mat('grey metal', (0.18, 0.18, 0.18), 0.45, 0.6),
    darkmetal=mat('dark metal', (0.04, 0.04, 0.045), 0.4, 0.7),
    glass=mat('window glass', (0.02, 0.022, 0.025), 0.04, 0.0),
    puddle=mat('puddle water', (0.01, 0.01, 0.012), 0.015, 0.0),
    pole=mat('pole concrete', (0.42, 0.42, 0.4), 0.7, noise=0.4, nscale=10),
    cable=mat('cable', (0.01, 0.01, 0.01), 0.5),
    ac=mat('ac unit', (0.6, 0.6, 0.57), 0.5, noise=0.2, nscale=10),
    white=mat('white paint', (0.75, 0.75, 0.73), 0.35),
    truck=mat('kei truck white', (0.72, 0.73, 0.74), 0.2, 0.0),
    blue=mat('truck stripe', (0.08, 0.15, 0.45), 0.3),
    tire=mat('tire', (0.02, 0.02, 0.02), 0.8),
    crate_y=mat('yellow crate', (0.75, 0.6, 0.08), 0.5),
    crate_r=mat('red crate', (0.55, 0.05, 0.04), 0.5),
    leaf=mat('pine needles', (0.03, 0.07, 0.035), 0.8, noise=0.6, nscale=15),
    plant=mat('plant', (0.05, 0.12, 0.04), 0.8, noise=0.5, nscale=10),
    bird=mat('crow', (0.008, 0.008, 0.01), 0.45),
    mirror=mat('road mirror orange', (0.8, 0.25, 0.05), 0.4),
    chrome=mat('chrome', (0.8, 0.8, 0.8), 0.05, 1.0),
    hazard=striped('hazard post', (0.8, 0.6, 0.02), (0.02, 0.02, 0.02)),
    shop_in=mat('shop interior glow', (0.2, 0.15, 0.1), 0.5, emit=(1.0, 0.68, 0.38), strength=3.0),
    win_warm=mat('window warm', (0.05, 0.04, 0.03), 0.1, emit=(1.0, 0.6, 0.3), strength=1.6),
    lamp=mat('lamp bulb', (1, 0.9, 0.8), 0.3, emit=(1.0, 0.82, 0.62), strength=30),
    vend=mat('vending glow', (0.9, 0.95, 1), 0.3, emit=(0.9, 0.95, 1.0), strength=6),
    lantern_w=mat('paper lantern white', (0.9, 0.85, 0.75), 0.6, emit=(1.0, 0.72, 0.45), strength=3.5),
    lantern_r=mat('paper lantern red', (0.6, 0.05, 0.03), 0.6, emit=(1.0, 0.12, 0.05), strength=3.0),
    sign_w=mat('lit sign white', (0.85, 0.84, 0.8), 0.4, emit=(1.0, 0.95, 0.88), strength=2.2),
    sign_y=mat('lit sign yellow', (0.8, 0.65, 0.1), 0.4, emit=(1.0, 0.78, 0.15), strength=1.6),
    sign_dk=mat('sign dark board', (0.03, 0.03, 0.035), 0.5),
    sign_purple=mat('sign purple board', (0.12, 0.08, 0.2), 0.5),
    ink=mat('sign ink', (0.02, 0.02, 0.02), 0.5),
    ink_lit=mat('sign lit letters', (1, 0.9, 0.7), 0.5, emit=(1.0, 0.88, 0.62), strength=5),
    ink_violet=mat('sign violet letters', (0.6, 0.6, 1), 0.5, emit=(0.6, 0.62, 1.0), strength=4),
    green_sig=mat('signal green', (0.1, 1, 0.3), 0.3, emit=(0.15, 1.0, 0.35), strength=40),
    head=mat('headlight', (1, 1, 1), 0.2, emit=(0.95, 0.97, 1.0), strength=60),
    rain=mat('rain streaks', (0.8, 0.82, 0.85), 0.1, emit=(0.7, 0.72, 0.78), strength=0.35, alpha=0.13),
)
CLAY = mat('clay override', (0.55, 0.55, 0.55), 0.75)
FLAT = bpy.data.materials.new('flat color override')
FLAT.use_nodes = True
_oi = FLAT.node_tree.nodes.new('ShaderNodeObjectInfo')
FLAT.node_tree.links.new(_oi.outputs['Color'], FLAT.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
FLAT.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8


# =============================================================== geometry helpers
def _finish(ob, me, material, cname):
    COL[cname].objects.link(ob)
    if material:
        me.materials.append(material)
    return ob


def box(name, loc, dims, material, cname='MODEL', rot=None, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0], v.co.y * dims[1], v.co.z * dims[2]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    if bevel:
        md = ob.modifiers.new('bevel', 'BEVEL')
        md.width = bevel
        md.segments = 2
    return _finish(ob, me, material, cname)


def cyl(name, loc, r, h, material, cname='MODEL', rot=None, seg=12):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    return _finish(ob, me, material, cname)


def sphere(name, loc, scale, material, cname='MODEL', seg=16):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    return _finish(ob, me, material, cname)


def wire(name, a, b, sag, material=None, r=0.011, n=10, cname='MODEL'):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 0
    sp = cu.splines.new('POLY')
    sp.points.add(n)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = Vector(a).lerp(Vector(b), t)
        p.z -= sag * 4 * t * (1 - t)
        sp.points[i].co = (*p, 1)
        pts.append(p)
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(material or M['cable'])
    COL[cname].objects.link(ob)
    return ob, pts


def find_font():
    if A.font and os.path.exists(A.font):
        return A.font
    for p in ['/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',
              '/usr/share/fonts/truetype/fonts-japanese-gothic.ttf',
              '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
              '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
              'C:/Windows/Fonts/YuGothB.ttc', 'C:/Windows/Fonts/msgothic.ttc',
              '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc']:
        if os.path.exists(p):
            return p
    print('[alley] WARNING: no Japanese font found; pass --font')
    return None


_fp = find_font()
FONT = bpy.data.fonts.load(_fp) if _fp else None


def text(body, loc, size, material, rot, vertical=True, scale=(1, 1, 1), cname='MODEL'):
    cu = bpy.data.curves.new('text', 'FONT')
    cu.body = '\n'.join(body) if vertical else body
    cu.size = size
    cu.space_line = 0.95
    cu.extrude = 0.003
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    if FONT:
        cu.font = FONT
    ob = bpy.data.objects.new('text ' + body, cu)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    cu.materials.append(material)
    COL[cname].objects.link(ob)
    return ob


LIGHTS = []


def light(name, loc, energy, color, kind='POINT', radius=0.3, rot=None, spot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    if spot:
        ld.spot_size = spot
        ld.spot_blend = 0.6
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    COL['LIGHTS'].objects.link(ob)
    LIGHTS.append(ob)
    return ob


def aim(vec):
    return Vector(vec).to_track_quat('-Z', 'Y').to_euler()


WORDS_V = ['うみ寿し', 'ラーメン', '居酒屋', 'やきとり', '喫茶', '酒処', 'そば', '定食', 'たばこ', '理容',
           '銭湯', '餃子', 'おでん', '麺', '薬', '湯', '酒', '食堂', 'カラオケ', '珈琲']
WORDS_H = ['ゆず', 'あさひ', 'みどり', '麺処', 'さくら', '家', '和食']

# =============================================================== street
ROAD_HALF = 2.4
GUTTER = 0.45
FX = ROAD_HALF + GUTTER + 0.45            # facade plane
Y0, Y1 = -34.0, 34.0
L = Y1 - Y0

box('road', (0, 0, -0.1), (2 * ROAD_HALF, L + 30, 0.2), M['road'])
box('road seam', (0.05, 0, 0.002), (0.04, L + 30, 0.004), M['darkmetal'])
for s in (-1, 1):
    box('gutter', (s * (ROAD_HALF + GUTTER / 2), 0, -0.07), (GUTTER, L + 30, 0.2), M['gutter'])
    box('curb', (s * (ROAD_HALF + GUTTER + 0.22), 0, 0.02), (0.45, L + 30, 0.18), M['curb'])
    box('edge line', (s * (ROAD_HALF - 0.12), 0, 0.003), (0.12, L + 30, 0.006), M['paint'])
# 止まれ painted for oncoming traffic (reads upside-down from our camera, like real back streets)
for yc in (-11.0, 7.0):
    text('止まれ', (0.75, yc, 0.012), 1.5, M['paint'], (0, 0, math.pi), True, (1.0, 2.0, 1))
    box('stop line', (0, yc - 5.3, 0.004), (2 * ROAD_HALF - 0.4, 0.35, 0.008), M['paint'])
for my in (-15.5, -3.0, 13.0):
    cyl('manhole', (-0.9 + rng.uniform(-0.4, 0.4), my, 0.004), 0.32, 0.01, M['darkmetal'])

# =============================================================== buildings
FAR_Y = 36.0


def building(side, y0, width):
    out = -side
    face = side * FX
    depth = rng.uniform(6, 9)
    floors = rng.choice([2, 2, 3, 3, 3, 4])
    fh = 2.9
    height = 3.4 + (floors - 1) * fh
    cx = side * (FX + depth / 2)
    cyy = y0 + width / 2
    wall = rng.choice([M['wall_a'], M['wall_b'], M['wall_c'], M['wall_d'], M['wall_b']])
    box('building', (cx, cyy, height / 2), (depth, width - 0.04, height), wall)
    box('parapet', (cx + out * 0.05, cyy, height + 0.12), (depth + 0.1, width, 0.24), M['metal'])
    # ground floor: shop with glowing interior, or a shutter
    if rng.random() < 0.72:
        box('shop interior', (face + side * 0.25, cyy, 1.25), (0.1, width * 0.82, 2.3), M['shop_in'])
        box('shop header', (face + out * 0.02, cyy, 2.45), (0.12, width * 0.9, 0.18), M['wood'])
        for k in range(4):
            yy = cyy - width * 0.4 + (k + 0.5) * width * 0.8 / 4
            box('mullion', (face + out * 0.02, yy, 1.2), (0.05, 0.05, 2.3), M['darkmetal'])
        light('shop spill', (face + out * 0.7, cyy, 1.4), 70, (1.0, 0.7, 0.42), radius=0.8)
        if rng.random() < 0.5:                       # noren curtain
            nm = rng.choice([M['sign_dk'], M['crate_r'], M['sign_purple']])
            for k in range(4):
                box('noren', (face + out * 0.08, cyy - 0.6 + k * 0.4, 2.1), (0.02, 0.37, 0.6), nm)
    else:
        box('shutter', (face + out * 0.02, cyy, 1.2), (0.06, width * 0.86, 2.4), M['metal'])
    # tiled eave over the ground floor
    if rng.random() < 0.6:
        box('eave', (face + out * 0.45, cyy, 2.85), (1.0, width, 0.1), M['roof'],
            rot=(0, side * math.radians(-18), 0))
    else:
        box('awning', (face + out * 0.4, cyy, 2.75), (0.8, width * 0.95, 0.06), M['metal'])
    # upper floors
    for f in range(1, floors):
        z = 3.4 + (f - 1) * fh + 1.4
        n = 2 if width < 4 else 3
        balcony = rng.random() < 0.35
        for c in range(n):
            wy = cyy + (c - (n - 1) / 2) * (width / n)
            g = M['win_warm'] if rng.random() < 0.3 else M['glass']
            box('window frame', (face + out * 0.03, wy, z), (0.06, 0.95, 1.25), M['metal'])
            box('window', (face + out * 0.065, wy, z), (0.02, 0.85, 1.12), g)
            if rng.random() < 0.3 and not balcony:
                box('ac unit', (face + out * 0.25, wy + 0.6, z - 0.45), (0.4, 0.7, 0.5), M['ac'], bevel=0.02)
        if balcony:
            box('balcony slab', (face + out * 0.55, cyy, z - 0.8), (1.1, width * 0.92, 0.1), M['wall_b'])
            box('balcony rail', (face + out * 1.08, cyy, z - 0.3), (0.04, width * 0.92, 0.04), M['darkmetal'])
            for k in range(int(width * 5)):
                box('baluster', (face + out * 1.08, cyy - width * 0.45 + k * 0.2, z - 0.55),
                    (0.02, 0.02, 0.5), M['darkmetal'])
    box('drain pipe', (face + out * 0.08, y0 + 0.15, height / 2), (0.08, 0.08, height), M['metal'])
    # projecting vertical sign, facing the camera
    if rng.random() < 0.75:
        word = rng.choice(WORDS_V)
        sh = 0.5 * len(word) + 0.5
        sz = min(rng.uniform(3.6, 6.5), height - sh / 2 - 0.2) if height > sh + 3.5 else 3.5 + sh / 2
        sx = face + out * 0.55
        sy = cyy + rng.uniform(-0.6, 0.6)
        kind = rng.random()
        board, ink = ((M['sign_w'], M['ink']) if kind < 0.45 else
                      (M['sign_y'], M['ink']) if kind < 0.65 else (M['sign_dk'], M['ink_lit']))
        box('blade sign', (sx, sy, sz), (0.62, 0.12, sh), board, bevel=0.01)
        box('sign bracket', (face + out * 0.12, sy, sz + sh / 2 - 0.1), (0.25, 0.04, 0.04), M['darkmetal'])
        for dy, rz in ((-0.065, 0), (0.065, math.pi)):
            text(word, (sx, sy + dy, sz), 0.42, ink, (math.pi / 2, 0, rz))
    # big wall sign facing the road (purple board, glowing letters)
    if rng.random() < 0.35 and floors >= 3:
        word = rng.choice(WORDS_H)
        wz = 3.4 + 1.6
        box('wall sign', (face + out * 0.05, cyy, wz), (0.06, width * 0.85, 1.5), M['sign_purple'])
        text(word, (face + out * 0.09, cyy, wz), 0.9, M['ink_violet'],
             (math.pi / 2, 0, -side * math.pi / 2), False)
    if rng.random() < 0.5:
        cyl('water tank', (cx, cyy, height + 0.9), 0.55, 1.4, M['metal'])
    return height


for side in (-1, 1):
    y = Y0
    while y < Y1:
        w = rng.uniform(3.2, 5.2)
        building(side, y, w)
        y += w + rng.choice([0, 0, 0, 0.6])
# distant city at the end of the alley: silhouettes against the sunset
for i in range(14):
    bh = rng.uniform(6, 17)
    box('distant block', (rng.uniform(-14, 14), rng.uniform(46, 80), bh / 2),
        (rng.uniform(5, 10), rng.uniform(5, 9), bh), M['wall_b'])
cyl('chimney', (-1.8, 66, 11), 0.9, 22, M['wall_b'])
for s in (-1, 1):
    box('corner block', (s * 9.5, FAR_Y + 7, 7), (11, 8, 14), M['wall_c'])


# =============================================================== props
def crate_stack(x, y, n, material, rot=0):
    for i in range(n):
        box('beer crate', (x, y, 0.13 + i * 0.3), (0.45, 0.35, 0.28), material, rot=(0, 0, rot), bevel=0.01)


def kei_truck(x, y):
    box('truck cab', (x, y - 1.0, 0.95), (1.45, 1.3, 1.2), M['truck'], bevel=0.08)
    box('truck windshield', (x, y - 1.66, 1.25), (1.25, 0.03, 0.5), M['glass'])
    box('truck side window', (x - 0.73, y - 1.0, 1.25), (0.02, 0.9, 0.45), M['glass'])
    box('truck stripe', (x - 0.73, y - 1.0, 0.75), (0.02, 1.2, 0.08), M['blue'])
    box('truck bed', (x, y + 0.75, 0.62), (1.45, 2.0, 0.08), M['truck'])
    for dy in (-0.1, 1.7):
        box('bed wall', (x, y + 0.75 + (dy - 0.8), 0.85), (1.45, 0.05, 0.4), M['truck'])
    for sx in (-0.73, 0.73):
        box('bed side', (x + sx, y + 0.75, 0.85), (0.05, 2.0, 0.4), M['truck'])
    box('truck bumper', (x, y - 1.7, 0.45), (1.45, 0.1, 0.2), M['metal'])
    for wx in (-0.6, 0.6):
        for wy in (-1.0, 1.2):
            cyl('wheel', (x + wx, y + wy, 0.27), 0.27, 0.18, M['tire'], rot=(0, math.pi / 2, 0))
    for hx in (-0.5, 0.5):
        box('truck headlight', (x + hx, y - 1.66, 0.75), (0.2, 0.02, 0.12), M['white'])
    crate_stack(x - 0.3, y + 0.5, 3, M['crate_y'])
    crate_stack(x + 0.25, y + 0.5, 3, M['crate_y'])
    crate_stack(x - 0.3, y + 1.0, 2, M['crate_y'])


def bicycle(x, y, rot):
    for dy in (-0.5, 0.5):
        me_o = bpy.data.meshes.new('wheel')
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, segments=24, radius=0.33)
        bm.to_mesh(me_o)
        bm.free()
        ob = bpy.data.objects.new('bike wheel', me_o)
        ob.location = (x, y + dy, 0.35)
        ob.rotation_euler = (0, math.pi / 2, rot)
        md = ob.modifiers.new('wire', 'WIREFRAME')
        md.thickness = 0.03
        _finish(ob, me_o, M['darkmetal'], 'MODEL')
    box('bike frame', (x, y, 0.62), (0.03, 0.95, 0.03), M['darkmetal'], rot=(0.25, 0, 0))
    box('bike seat post', (x, y + 0.2, 0.6), (0.03, 0.03, 0.5), M['darkmetal'])
    box('bike basket', (x, y - 0.55, 0.85), (0.35, 0.3, 0.22), M['darkmetal'])


def vending(x, y, side):
    box('vending body', (x, y, 0.95), (0.75, 1.0, 1.9), M['white'], bevel=0.02)
    box('vending panel', (x - side * 0.38, y, 1.15), (0.02, 0.85, 1.2), M['vend'])
    for r in range(3):
        for c in range(5):
            box('can', (x - side * 0.395, y - 0.32 + c * 0.16, 0.85 + r * 0.3), (0.01, 0.08, 0.16),
                rng.choice([M['crate_r'], M['blue'], M['crate_y'], M['plant']]))
    light('vending spill', (x - side * 0.9, y, 1.2), 45, (0.85, 0.92, 1.0), radius=0.6)


def lantern_row(x, y, n, side):
    for i in range(n):
        for j in range(2):
            m = M['lantern_w'] if (i + j) % 3 else M['lantern_r']
            sphere('lantern', (x, y - n * 0.2 + i * 0.42, 2.35 - j * 0.45), (0.2, 0.2, 0.22), m, 'LIGHTS', seg=12)
    light('lantern glow', (x - side * 0.4, y, 2.1), 90, (1.0, 0.6, 0.35), radius=0.8)


def pine(x, y, h):
    cyl('pine trunk', (x, y, h / 2), 0.12, h, M['wood'])
    for i in range(9):
        sphere('pine foliage', (x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), h * 0.55 + i * h * 0.06),
               (rng.uniform(0.6, 1.1), rng.uniform(0.6, 1.1), rng.uniform(0.25, 0.4)), M['leaf'], seg=10)


def road_mirror(x, y, side):
    cyl('mirror pole', (x, y, 1.4), 0.04, 2.8, M['mirror'])
    cyl('mirror rim', (x - side * 0.05, y - 0.05, 2.8), 0.3, 0.05, M['mirror'], rot=(math.pi / 2, 0, side * 0.6), seg=20)
    cyl('mirror', (x - side * 0.08, y - 0.08, 2.8), 0.27, 0.02, M['chrome'], rot=(math.pi / 2, 0, side * 0.6), seg=20)


SW = FX - 0.35
kei_truck(SW - 0.55, -6.5)
crate_stack(SW - 0.3, -10.5, 4, M['crate_y'])
crate_stack(SW - 0.3, -10.1, 2, M['crate_r'])
crate_stack(-SW + 0.3, -9.0, 4, M['crate_r'])
crate_stack(-SW + 0.3, -8.6, 3, M['crate_r'])
vending(-SW + 0.1, -12.0, -1)
vending(SW - 0.1, 9.0, 1)
lantern_row(-FX + 0.45, -14.5, 4, -1)
bicycle(-SW + 0.5, -5.5, 0.2)
bicycle(-SW + 0.5, 2.0, -0.1)
bicycle(SW - 0.4, 14.0, 0.1)
pine(FX + 0.6, -12.0, 6.5)
pine(-FX - 0.4, 18.0, 5.0)
road_mirror(SW + 0.1, 3.5, 1)
for hy in (-4.0, -3.4):
    cyl('hazard post', (SW - 0.2, hy, 0.5), 0.07, 1.0, M['hazard'])
for py_ in (-9.5, 4.5, 12.0):
    sphere('potted plant', (-SW + 0.1, py_, 0.35), (0.3, 0.3, 0.35), M['plant'], seg=10)
for cx_, cy_ in ((-0.9, 30.0), (1.0, 38.0)):      # cars at the end, headlights toward us
    box('car body', (cx_, cy_, 0.75), (1.6, 3.6, 0.9), M['darkmetal'], bevel=0.12)
    box('car cabin', (cx_, cy_ + 0.3, 1.4), (1.4, 1.9, 0.6), M['glass'], bevel=0.1)
    for hx in (-0.55, 0.55):
        box('car headlight', (cx_ + hx, cy_ - 1.81, 0.8), (0.3, 0.02, 0.12), M['head'], 'LIGHTS')
    light('headlights', (cx_, cy_ - 2.0, 0.8), 600, (0.92, 0.95, 1.0), 'SPOT', 0.15,
          rot=aim((0, -1, -0.04)), spot=math.radians(55))

# =============================================================== poles, lamps, wires
POLES = {-1: [], 1: []}
for side in (-1, 1):
    py = Y0 + 4 + (4 if side > 0 else 0)
    while py < Y1 + 6:
        px = side * (ROAD_HALF + GUTTER + 0.25)
        h = rng.uniform(10, 11.5)
        cyl('utility pole', (px, py, h / 2), 0.14, h, M['pole'])
        for z in (h - 0.6, h - 1.4):
            box('crossarm', (px, py, z), (1.5, 0.1, 0.1), M['darkmetal'])
            for k in (-0.6, 0, 0.6):
                cyl('insulator', (px + k, py, z + 0.12), 0.04, 0.14, M['white'])
        cyl('transformer', (px + side * 0.35, py, h - 3.0), 0.28, 0.9, M['metal'])
        box('pole sign', (px - side * 0.15, py, 2.2), (0.02, 0.35, 0.7), M['white'])
        box('pole guard', (px, py, 0.9), (0.3, 0.3, 1.2), M['hazard'])
        POLES[side].append((px, py, h))
        if rng.random() < 0.65:
            lx = px - side * 1.1
            box('lamp arm', (px - side * 0.55, py, 6.3), (1.1, 0.06, 0.06), M['darkmetal'])
            box('lamp head', (lx, py, 6.24), (0.45, 0.2, 0.1), M['lamp'], 'LIGHTS')
            light('street lamp', (lx, py, 6.05), 380, (1.0, 0.82, 0.62), radius=0.2)
        py += rng.uniform(8, 11)

for side in (-1, 1):
    ps = POLES[side]
    for (ax, ay, ah), (bx, by, bh) in zip(ps, ps[1:]):
        for k, dz in enumerate((-0.48, -0.5, -1.28, -1.3, -2.2)):
            off = (k - 2) * 0.3 * -side
            wire('line wire', (ax + off, ay, ah + dz), (bx + off, by, bh + dz), rng.uniform(0.3, 0.8))
BIRD_WIRES = []
for (ax, ay, ah), (bx, by, bh) in zip(POLES[-1], POLES[1]):
    for dz in (-0.5, -1.3):
        _, pts = wire('cross wire', (ax, ay, ah + dz), (bx, by, bh + dz), rng.uniform(0.5, 1.1))
        BIRD_WIRES.append(pts)
for side in (-1, 1):
    for (px, py, h) in POLES[side][::2]:
        wire('service drop', (px, py, h - 2.2), (side * FX, py + rng.uniform(-3, 3), rng.uniform(4.5, 7)), 0.3)

cyl('signal pole', (ROAD_HALF + 0.6, 27, 2.6), 0.07, 5.2, M['metal'])
box('signal housing', (ROAD_HALF + 0.2, 27, 4.9), (0.9, 0.3, 0.32), M['darkmetal'])
sphere('signal green', (ROAD_HALF - 0.1, 26.83, 4.9), (0.1, 0.03, 0.1), M['green_sig'], 'LIGHTS')
light('signal glow', (ROAD_HALF - 0.1, 26.5, 4.9), 15, (0.2, 1.0, 0.4), radius=0.1)


def crow(p, facing):
    me = bpy.data.meshes.new('crow')
    bm = bmesh.new()
    for (ox, oy, oz), (sx, sy, sz) in [((0, 0, 0.12), (0.17, 0.075, 0.085)), ((0.15, 0, 0.2), (0.06, 0.05, 0.055))]:
        ret = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1)
        for v in ret['verts']:
            v.co = Vector((v.co.x * sx + ox, v.co.y * sy + oy, v.co.z * sz + oz))
    ret = bmesh.ops.create_cube(bm, size=1)
    for v in ret['verts']:
        v.co = Vector((v.co.x * 0.18 - 0.22, v.co.y * 0.05, v.co.z * 0.02 + 0.07))
    ret = bmesh.ops.create_cone(bm, segments=6, radius1=0.025, radius2=0.0, depth=0.08, cap_ends=True)
    for v in ret['verts']:
        v.co = Vector((v.co.z + 0.24, v.co.y, v.co.x + 0.19))
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new('crow', me)
    ob.location = p
    ob.rotation_euler = (0, rng.uniform(-0.25, 0.1), facing)
    ob.scale = (1.15, 1.15, 1.15)
    return _finish(ob, me, M['bird'], 'MODEL')


BIRD_POS = []
mid_wires = [w for w in BIRD_WIRES if 6 < w[0].y < 22] or BIRD_WIRES
for pts in mid_wires[:2]:
    for i in rng.sample(range(2, len(pts) - 2), 3):
        p = pts[i] + Vector((rng.uniform(-0.1, 0.1), 0, 0.02))
        crow(p, rng.choice([0, math.pi]) + rng.uniform(-0.4, 0.4))
        BIRD_POS.append(p)


# =============================================================== worlds
def studio_world():
    w = bpy.data.worlds.new('studio')
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    bg.inputs[0].default_value = (0.42, 0.43, 0.45, 1)
    bg.inputs[1].default_value = 2.4
    lp = nt.nodes.new('ShaderNodeLightPath')        # camera sees a dark viewport-like backdrop
    bg2 = nt.nodes.new('ShaderNodeBackground')
    bg2.inputs[0].default_value = (0.06, 0.06, 0.065, 1)
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(bg2.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes['World Output'].inputs['Surface'])
    return w


SUN_DIR = Vector((0.05, 1.0, 0.11)).normalized()     # sun sits low at the far end of the alley


def sunset_world():
    w = bpy.data.worlds.new('sunset sky')
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    grad = nt.nodes.new('ShaderNodeValToRGB')
    els = grad.color_ramp.elements
    els[0].position, els[0].color = 0.0, (1.4, 0.62, 0.45, 1)
    els[1].position, els[1].color = 0.5, (0.16, 0.08, 0.17, 1)
    els.new(0.08).color = (1.1, 0.42, 0.45, 1)
    els.new(0.25).color = (0.62, 0.26, 0.36, 1)
    clampz = nt.nodes.new('ShaderNodeMath')
    clampz.operation = 'MAXIMUM'
    clampz.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs['Z'], clampz.inputs[0])
    nt.links.new(clampz.outputs[0], grad.inputs['Fac'])
    addz = nt.nodes.new('ShaderNodeMath')               # clouds on a plane above the city
    addz.operation = 'ADD'
    addz.inputs[1].default_value = 0.08
    nt.links.new(clampz.outputs[0], addz.inputs[0])
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    for axis in 'XY':
        dv = nt.nodes.new('ShaderNodeMath')
        dv.operation = 'DIVIDE'
        nt.links.new(sep.outputs[axis], dv.inputs[0])
        nt.links.new(addz.outputs[0], dv.inputs[1])
        nt.links.new(dv.outputs[0], comb.inputs[axis])
    mapn = nt.nodes.new('ShaderNodeMapping')
    mapn.inputs['Scale'].default_value = (1.0, 0.45, 1)
    mapn.inputs['Location'].default_value = (rng.uniform(0, 50), rng.uniform(0, 50), 0)
    nt.links.new(comb.outputs[0], mapn.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.2
    nz.inputs['Detail'].default_value = 12
    nz.inputs['Roughness'].default_value = 0.62
    nt.links.new(mapn.outputs[0], nz.inputs['Vector'])
    cm = nt.nodes.new('ShaderNodeValToRGB')
    cm.color_ramp.elements[0].position = 0.44
    cm.color_ramp.elements[1].position = 0.58
    nt.links.new(nz.outputs['Fac'], cm.inputs['Fac'])
    ccol = nt.nodes.new('ShaderNodeValToRGB')
    ce = ccol.color_ramp.elements
    ce[0].position, ce[0].color = 0.0, (0.75, 0.38, 0.42, 1)
    ce[1].position, ce[1].color = 0.35, (0.06, 0.045, 0.09, 1)
    ce.new(0.1).color = (0.3, 0.17, 0.27, 1)
    nt.links.new(clampz.outputs[0], ccol.inputs['Fac'])
    mixc = nt.nodes.new('ShaderNodeMix')
    mixc.data_type = 'RGBA'
    nt.links.new(cm.outputs['Color'], mixc.inputs['Factor'])
    nt.links.new(grad.outputs['Color'], mixc.inputs['A'])
    nt.links.new(ccol.outputs['Color'], mixc.inputs['B'])
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = SUN_DIR
    nt.links.new(tc.outputs['Generated'], dot.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 40.0
    pw.use_clamp = True
    nt.links.new(dot.outputs['Value'], pw.inputs[0])
    glow = nt.nodes.new('ShaderNodeMix')
    glow.data_type = 'RGBA'
    glow.blend_type = 'ADD'
    glow.inputs['B'].default_value = (2.5, 1.2, 0.7, 1)
    nt.links.new(pw.outputs[0], glow.inputs['Factor'])
    nt.links.new(mixc.outputs['Result'], glow.inputs['A'])
    nt.links.new(glow.outputs['Result'], bg.inputs['Color'])
    bg.inputs[1].default_value = 1.0
    lp = nt.nodes.new('ShaderNodeLightPath')
    strength = nt.nodes.new('ShaderNodeMapRange')
    strength.inputs['To Min'].default_value = 0.3
    strength.inputs['To Max'].default_value = 1.0
    nt.links.new(lp.outputs['Is Camera Ray'], strength.inputs['Value'])
    nt.links.new(strength.outputs['Result'], bg.inputs['Strength'])
    return w


W_STUDIO = studio_world()
W_SKY = sunset_world()

sun_d = bpy.data.lights.new('low sun', 'SUN')
sun_d.energy = 2.2
sun_d.color = (1.0, 0.55, 0.4)
sun_d.angle = math.radians(1.5)
sun = bpy.data.objects.new('low sun', sun_d)
sun.rotation_euler = aim(-SUN_DIR)
COL['SKY'].objects.link(sun)

if A.volumetric:
    fog = bpy.data.materials.new('haze')
    fog.use_nodes = True
    nt = fog.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Density'].default_value = 0.02
    v.inputs['Anisotropy'].default_value = 0.6
    v.inputs['Color'].default_value = (1.0, 0.85, 0.75, 1)
    nt.links.new(v.outputs['Volume'], o.inputs['Volume'])
    box('haze volume', (0, 5, 8), (2 * FX + 4, 80, 16), fog, 'SKY')

# =============================================================== rain + puddles
RAIN_H = 10.0
me = bpy.data.meshes.new('rain')
verts, faces = [], []
for i in range(3600):
    x = rng.uniform(-FX, FX)
    y = rng.uniform(-24, 6)
    z = rng.uniform(0, 2 * RAIN_H)
    ln = rng.uniform(0.25, 0.55)
    b = len(verts)
    verts += [(x - 0.003, y, z), (x + 0.003, y, z), (x + 0.04, y, z + ln), (x + 0.034, y, z + ln)]
    faces.append((b, b + 1, b + 2, b + 3))
me.from_pydata(verts, [], faces)
me.materials.append(M['rain'])
rain = bpy.data.objects.new('rain sheet', me)
rain.visible_shadow = False
COL['RAIN'].objects.link(rain)
for fr, z in ((0, 0.0), (25, -RAIN_H)):
    rain.location.z = z
    rain.keyframe_insert('location', index=2, frame=fr)


def fcurves(obj):
    act = obj.animation_data.action
    fcs = getattr(act, 'fcurves', None)
    if fcs is None:
        fcs = [fc for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    return fcs


for fc in fcurves(rain):
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
    fc.modifiers.new('CYCLES')
for i in range(0):
    pm = bpy.data.meshes.new('puddle')
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=20, radius=1.0)
    for v in bm.verts:
        v.co.x *= rng.uniform(0.35, 1.0)
        v.co.y *= rng.uniform(0.8, 2.2)
    bm.to_mesh(pm)
    bm.free()
    ob = bpy.data.objects.new('puddle', pm)
    ob.location = (rng.uniform(-2.0, 2.0), rng.uniform(-17, 25), 0.003)
    pm.materials.append(M['puddle'])
    COL['WET'].objects.link(ob)


# =============================================================== cameras
def make_camera(name, lens, keys, sway):
    tgt = bpy.data.objects.new(name + ' target', None)
    COL['CAMERA'].objects.link(tgt)
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 24
    cd.clip_end = 400
    cd.dof.use_dof = True
    cd.dof.focus_object = tgt
    cd.dof.aperture_fstop = 11.0
    ob = bpy.data.objects.new(name, cd)
    COL['CAMERA'].objects.link(ob)
    tc = ob.constraints.new('TRACK_TO')
    tc.target = tgt
    tc.track_axis = 'TRACK_NEGATIVE_Z'
    tc.up_axis = 'UP_Y'
    for frame, cl, tl in keys:
        ob.location = cl
        tgt.location = tl
        ob.keyframe_insert('location', frame=frame)
        tgt.keyframe_insert('location', frame=frame)
    for o, st in ((ob, sway), (tgt, sway * 2)):
        for fc in fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.easing = 'EASE_IN_OUT'
            n = fc.modifiers.new('NOISE')
            n.scale = 70
            n.strength = st
            n.phase = rng.uniform(0, 100)
    return ob, tgt


FA, FB = A.frames_a, A.frames_b
CAM_A, TGT_A = make_camera('cam A dolly', 17, [
    (1, (0.35, -21.5, 1.35), (-0.1, 30, 5.6)),
    (FA, (0.1, -14.5, 1.5), (-0.2, 30, 5.3)),
], 0.012)
bp = BIRD_POS[len(BIRD_POS) // 2] if BIRD_POS else Vector((0, 14, 9))
CAM_B, TGT_B = make_camera('cam B crows', 30, [
    (1, (1.4, bp.y - 11.0, 2.0), (bp.x - 0.6, bp.y + 4, bp.z - 3.0)),
    (FB, (1.2, bp.y - 10.0, 2.2), (bp.x - 0.4, bp.y + 4, bp.z - 1.6)),
], 0.01)
CAM_A.data.dof.focus_object = None
CAM_A.data.dof.focus_distance = 9.0
CAM_B.data.dof.focus_object = None
CAM_B.data.dof.focus_distance = 10.0
CAM_B.data.dof.aperture_fstop = 8.0

# =============================================================== compositor: haze, sun rays, glow
scene.view_layers[0].name = 'main'
VL_MAIN = scene.view_layers[0]
VL_MAIN.use_pass_mist = True
VL_RAIN = scene.view_layers.new('rain')
sphere('rain matte dome', (0, 0, 0), (300, 300, 300), None, 'MATTE', seg=24)
for lc in VL_MAIN.layer_collection.children:
    if lc.name in ('RAIN', 'MATTE'):
        lc.exclude = True
for lc in VL_RAIN.layer_collection.children:
    if lc.name not in ('RAIN', 'CAMERA'):
        lc.holdout = True
VL_RAIN.samples = 8
for w in (W_SKY, W_STUDIO):
    w.mist_settings.start = 2
    w.mist_settings.depth = 140
    w.mist_settings.falloff = 'LINEAR'
scene.use_nodes = True
ct = scene.node_tree
ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers')
rl.layer = 'main'
rl_rain = ct.nodes.new('CompositorNodeRLayers')
rl_rain.layer = 'rain'
comp = ct.nodes.new('CompositorNodeComposite')
def cmath(op, a, b):
    n = ct.nodes.new('CompositorNodeMath')
    n.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            ct.links.new(v, n.inputs[i])
    return n


sky_mask = cmath('GREATER_THAN', rl.outputs['Mist'], 0.999)          # 1 where camera sees sky
not_sky = cmath('LESS_THAN', rl.outputs['Mist'], 0.999)
_skyf = cmath('SUBTRACT', 1.0, cmath('MULTIPLY', sky_mask.outputs[0], 0.7).outputs[0])
haze_amt = cmath('MULTIPLY', cmath('MULTIPLY', rl.outputs['Mist'], _skyf.outputs[0]).outputs[0], 0.0)
haze = ct.nodes.new('CompositorNodeMixRGB')
haze.inputs[2].default_value = (0.95, 0.62, 0.55, 1)
ct.links.new(haze_amt.outputs[0], haze.inputs['Fac'])
ct.links.new(rl.outputs['Image'], haze.inputs[1])
sky_only = ct.nodes.new('CompositorNodeMixRGB')                      # rays come only from the sky
sky_only.blend_type = 'MULTIPLY'
sky_only.inputs['Fac'].default_value = 1.0
ct.links.new(rl.outputs['Image'], sky_only.inputs[1])
ct.links.new(sky_mask.outputs[0], sky_only.inputs[2])
beams = ct.nodes.new('CompositorNodeSunBeams')
try:
    beams.source = (0.5, 0.6)
    beams.ray_length = 0.28
except AttributeError:
    pass
ct.links.new(sky_only.outputs['Image'], beams.inputs['Image'])
add = ct.nodes.new('CompositorNodeMixRGB')
add.blend_type = 'SCREEN'
add.inputs['Fac'].default_value = 0.0
ct.links.new(haze.outputs['Image'], add.inputs[1])
ct.links.new(beams.outputs['Image'], add.inputs[2])
glare = ct.nodes.new('CompositorNodeGlare')
glare.glare_type = 'FOG_GLOW'
glare.quality = 'HIGH'
glare.size = 8
try:
    glare.threshold = 1.0
except AttributeError:
    pass
glare.mix = -1.0
ct.links.new(add.outputs['Image'], glare.inputs['Image'])
over = ct.nodes.new('CompositorNodeAlphaOver')
ct.links.new(glare.outputs['Image'], over.inputs[1])
ct.links.new(rl_rain.outputs['Image'], over.inputs[2])
ct.links.new(over.outputs['Image'], comp.inputs['Image'])

# =============================================================== stats for captions
mesh_objs = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT') and 'matte' not in o.name]
dg = bpy.context.evaluated_depsgraph_get()
tris = 0
for o in mesh_objs:
    try:
        ev = o.evaluated_get(dg)
        m_ = ev.to_mesh()
        m_.calc_loop_triangles()
        tris += len(m_.loop_triangles)
        ev.to_mesh_clear()
    except RuntimeError:
        pass
shader_nodes = sum(len(m_.node_tree.nodes) for m_ in bpy.data.materials if m_.use_nodes) + len(W_SKY.node_tree.nodes)
STATS = dict(seed=A.seed, objects=len(mesh_objs), triangles=tris, materials=len(bpy.data.materials) - 2,
             shader_nodes=shader_nodes, lights=len(LIGHTS) + 1, rain_streaks=len(faces), crows=len(BIRD_POS),
             wires=len([o for o in bpy.data.objects if o.type == 'CURVE']))
json.dump(STATS, open(os.path.join(OUT, 'stats.json'), 'w'), indent=1)
print('[alley] stats', STATS)

for o in mesh_objs:                       # flat-colour stage reads object colour
    ms = o.data.materials if o.data else []
    if ms and ms[0]:
        o.color = ms[0].diffuse_color

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'scene.blend'))

# =============================================================== stages
vl = VL_MAIN
STAGES = [
    # name,      collections,                                world,    override, emit, haze, rays
    ('Model',     ['MODEL'],                                  W_STUDIO, CLAY, 0.0, 0.0, 0.0, 0.0, 0.3),
    ('Color',     ['MODEL'],                                  W_STUDIO, FLAT, 0.0, 0.0, 0.0, 0.0, 0.3),
    ('Texture',   ['MODEL'],                                  W_STUDIO, None, 0.0, 0.0, 0.0, 0.0, 0.3),
    ('Materials', ['MODEL', 'WET'],                           W_STUDIO, None, 0.0, 0.0, 0.0, 1.0, 0.3),
    ('Sky',       ['MODEL', 'WET', 'SKY'],                    W_SKY,    None, 0.0, 0.0, 0.0, 1.0, 1.3),
    ('Lights',    ['MODEL', 'WET', 'SKY', 'LIGHTS'],          W_SKY,    None, 1.0, 0.0, 0.0, 1.0, -0.15),
    ('Air',       ['MODEL', 'WET', 'SKY', 'LIGHTS'],          W_SKY,    None, 1.0, 0.4, 0.45, 1.0, -0.15),
    ('Rain',      ['MODEL', 'WET', 'SKY', 'LIGHTS', 'RAIN'],  W_SKY,    None, 1.0, 0.4, 0.45, 1.0, -0.15),
]
FINAL = STAGES[-1]


def apply_stage(st):
    _, cols, world, override, emit, hz, rays, wet, expo = st
    _wv.outputs[0].default_value = wet
    scene.view_settings.exposure = expo
    for n, c in COL.items():
        on = n in cols or n in ('CAMERA', 'MATTE')
        for o in c.objects:
            o.hide_render = not on
    for o in COL['LIGHTS'].objects:       # lanterns/lamp heads are geometry too: always visible
        if o.type == 'MESH':
            o.hide_render = False
    scene.world = world
    vl.material_override = override
    set_emit(emit)
    haze_amt.inputs[1].default_value = hz
    add.inputs['Fac'].default_value = rays
    glare.mix = -0.75 if emit else -1.0


scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'


def render_still(path, cam, frame, res):
    scene.camera = cam
    scene.render.resolution_percentage = res
    scene.frame_set(frame)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_anim(cam, frames, folder):
    scene.camera = cam
    scene.render.resolution_percentage = A.res
    scene.frame_start, scene.frame_end = 1, frames
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    scene.render.filepath = os.path.join(OUT, folder, '####')
    scene.render.use_overwrite = False
    scene.render.use_placeholder = True
    bpy.ops.render.render(animation=True)


if A.still:
    kind, fr = A.still.split(':')
    fr = int(fr)
    if kind == 'S':
        apply_stage(STAGES[fr - 1])
        render_still(os.path.join(OUT, 'test.png'), CAM_A, 1, A.stage_res)
    else:
        apply_stage(FINAL)
        render_still(os.path.join(OUT, 'test.png'), CAM_A if kind == 'A' else CAM_B, fr, A.res)
    sys.exit(0)

if A.shot in ('all', 'stages'):
    for i, st in enumerate(STAGES, 1):
        path = os.path.join(OUT, f'stage_{i}.png')
        if not os.path.exists(path):
            apply_stage(st)
            render_still(path, CAM_A, 1, A.stage_res)
            print('[alley] stage', i, st[0])
apply_stage(FINAL)
if A.shot in ('all', 'A'):
    render_anim(CAM_A, FA, 'frames_A')
if A.shot in ('all', 'B'):
    render_anim(CAM_B, FB, 'frames_B')
print('[alley] DONE', OUT)
